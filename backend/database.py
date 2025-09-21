import pymysql
from config import Config
import sys
import logging
from contextlib import contextmanager
import time
from threading import Lock

# Configure logging
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.config = Config()
        self._connection_lock = Lock()
        self._connection_pool = []
        self._max_connections = 5
        self._connection_timeout = 30
        
    def _create_connection(self):
        """Create a new database connection with security settings"""
        try:
            connection = pymysql.connect(
                host=self.config.DB_HOST,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD,
                database=self.config.DB_NAME,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=False,  # Changed to False for transaction control
                connect_timeout=self._connection_timeout,
                read_timeout=self._connection_timeout,
                write_timeout=self._connection_timeout,
                # Security settings
                ssl_disabled=False,
                sql_mode="STRICT_TRANS_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,ERROR_FOR_DIVISION_BY_ZERO"
            )
            return connection
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            return None
    
    @contextmanager
    def get_connection(self):
        """Get database connection with proper resource management"""
        connection = None
        try:
            with self._connection_lock:
                if self._connection_pool:
                    connection = self._connection_pool.pop()
                    # Test connection
                    try:
                        connection.ping(reconnect=True)
                    except:
                        connection = self._create_connection()
                else:
                    connection = self._create_connection()
            
            if not connection:
                raise Exception("Failed to establish database connection")
            
            yield connection
            
        except Exception as e:
            if connection:
                try:
                    connection.rollback()
                except:
                    pass
            raise e
        finally:
            if connection:
                try:
                    # Return connection to pool if it's still good
                    with self._connection_lock:
                        if len(self._connection_pool) < self._max_connections:
                            self._connection_pool.append(connection)
                        else:
                            connection.close()
                except:
                    pass
    
    def init_database(self):
        """Initialize database and create tables with enhanced security"""
        try:
            # Connect without database to create it
            connection = pymysql.connect(
                host=self.config.DB_HOST,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=True,
                connect_timeout=self._connection_timeout
            )
            
            with connection.cursor() as cursor:
                # Create database if not exists
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.config.DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                cursor.execute(f"USE {self.config.DB_NAME}")
                
                # Create feedback table with enhanced constraints
                create_table_query = """
                CREATE TABLE IF NOT EXISTS tbl_feedback (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) NOT NULL,
                    message TEXT NOT NULL,
                    rating TINYINT NOT NULL CHECK (rating >= 1 AND rating <= 5),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_created_at (created_at),
                    INDEX idx_rating (rating),
                    INDEX idx_email (email)
                ) ENGINE=InnoDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                """
                cursor.execute(create_table_query)
                
                # Create a simple audit log table
                create_audit_table_query = """
                CREATE TABLE IF NOT EXISTS tbl_audit_log (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    table_name VARCHAR(100) NOT NULL,
                    operation VARCHAR(20) NOT NULL,
                    record_id INT,
                    ip_address VARCHAR(45),
                    user_agent TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_created_at (created_at),
                    INDEX idx_table_operation (table_name, operation)
                ) ENGINE=InnoDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci
                """
                cursor.execute(create_audit_table_query)
                
                logger.info("Database and tables created successfully!")
                
            connection.close()
            return True
        except Exception as e:
            logger.error(f"Database initialization error: {e}")
            return False
    
    def execute_query(self, query, params=None, fetch_one=False):
        """Execute a query with enhanced security and error handling"""
        start_time = time.time()
        
        try:
            with self.get_connection() as connection:
                with connection.cursor() as cursor:
                    # Log query execution (without sensitive data)
                    query_type = query.strip().split()[0].upper()
                    logger.debug(f"Executing {query_type} query")
                    
                    cursor.execute(query, params)
                    
                    if query_type == 'SELECT':
                        result = cursor.fetchone() if fetch_one else cursor.fetchall()
                        connection.commit()  # Even for SELECT, commit to release locks
                    else:
                        result = cursor.rowcount
                        connection.commit()
                        
                        # Log modification operations
                        if query_type in ['INSERT', 'UPDATE', 'DELETE']:
                            logger.info(f"{query_type} operation completed, affected rows: {result}")
                    
                    execution_time = time.time() - start_time
                    if execution_time > 1.0:  # Log slow queries
                        logger.warning(f"Slow query detected: {execution_time:.2f}s for {query_type}")
                    
                    return result
                    
        except pymysql.Error as e:
            logger.error(f"Database error: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected database error: {e}")
            return None
    
    def log_audit(self, table_name, operation, record_id=None, ip_address=None, user_agent=None):
        """Log audit information for security tracking"""
        try:
            audit_query = """
            INSERT INTO tbl_audit_log (table_name, operation, record_id, ip_address, user_agent)
            VALUES (%s, %s, %s, %s, %s)
            """
            params = (table_name, operation, record_id, ip_address, user_agent)
            self.execute_query(audit_query, params)
        except Exception as e:
            logger.error(f"Failed to log audit: {e}")
    
    def get_feedback_stats(self):
        """Get feedback statistics"""
        try:
            stats_query = """
            SELECT 
                COUNT(*) as total_feedback,
                AVG(rating) as average_rating,
                MIN(created_at) as first_feedback,
                MAX(created_at) as latest_feedback,
                COUNT(DISTINCT email) as unique_users
            FROM tbl_feedback
            """
            result = self.execute_query(stats_query, fetch_one=True)
            return result
        except Exception as e:
            logger.error(f"Failed to get feedback stats: {e}")
            return None
    
    def cleanup_old_audit_logs(self, days_to_keep=90):
        """Clean up old audit logs to prevent table bloat"""
        try:
            cleanup_query = """
            DELETE FROM tbl_audit_log 
            WHERE created_at < DATE_SUB(NOW(), INTERVAL %s DAY)
            """
            result = self.execute_query(cleanup_query, (days_to_keep,))
            if result:
                logger.info(f"Cleaned up {result} old audit log entries")
            return result
        except Exception as e:
            logger.error(f"Failed to cleanup audit logs: {e}")
            return None
    
    def test_connection(self):
        """Test database connection"""
        try:
            with self.get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    result = cursor.fetchone()
                    return result is not None
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def close_all_connections(self):
        """Close all pooled connections"""
        with self._connection_lock:
            for connection in self._connection_pool:
                try:
                    connection.close()
                except:
                    pass
            self._connection_pool.clear()

# Global database manager instance
db_manager = DatabaseManager() 