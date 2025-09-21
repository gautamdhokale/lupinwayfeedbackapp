from flask import Flask, request, jsonify
from flask_cors import CORS
# from flask_limiter import Limiter
# from flask_limiter.util import get_remote_address
import re
import bleach
import validators
from datetime import datetime
from database import db_manager
from config import Config
import secrets
import logging
from werkzeug.exceptions import RequestEntityTooLarge

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
config = Config()

# Validate configuration on startup
if not config.validate_config():
    logger.warning("Configuration validation failed. Please check your environment variables.")

# Flask configuration
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH
app.config['SESSION_COOKIE_SECURE'] = config.SESSION_COOKIE_SECURE
app.config['SESSION_COOKIE_HTTPONLY'] = config.SESSION_COOKIE_HTTPONLY
app.config['SESSION_COOKIE_SAMESITE'] = config.SESSION_COOKIE_SAMESITE

# CORS configuration - allow frontend access
CORS(app, 
     origins=['http://localhost:3000', 'http://127.0.0.1:3000'],
     allow_headers=['Content-Type', 'X-API-Key', 'Authorization'],
     methods=['GET', 'POST', 'OPTIONS'],
     supports_credentials=True)

# Rate limiting
# limiter = Limiter(
#     app,
#     key_func=get_remote_address,
#     default_limits=[f"{config.RATE_LIMIT_PER_HOUR} per hour"]
# )


def get_remote_address():
    """Simple replacement for flask_limiter's get_remote_address"""
    return request.environ.get('REMOTE_ADDR', 'unknown')

def generate_secure_api_key():
    """Generate a secure API key"""
    return secrets.token_urlsafe(32)

def authenticate_request():
    """Enhanced API key authentication with logging"""
    api_key = request.headers.get('X-API-Key')
    
    if not api_key:
        logger.warning(f"Missing API key from {get_remote_address()}")
        return False
    
    if api_key != config.API_KEY:
        logger.warning(f"Invalid API key attempt from {get_remote_address()}")
        return False
    
    return True

def sanitize_input(text, max_length=1000):
    """Sanitize user input to prevent XSS and limit length"""
    if not text:
        return ""
    
    # Limit length
    text = str(text)[:max_length]
    
    # Remove HTML tags and potentially dangerous content
    sanitized = bleach.clean(text, tags=[], strip=True)
    
    # Remove extra whitespace
    sanitized = ' '.join(sanitized.split())
    
    return sanitized

def validate_name(name):
    """Enhanced name validation with sanitization"""
    if not name or not name.strip():
        return False, "Name is required"
    
    name = sanitize_input(name, 255)
    
    # Check length
    if len(name) < 2:
        return False, "Name must be at least 2 characters long"
    
    if len(name) > 255:
        return False, "Name is too long (maximum 255 characters)"
    
    # Check if name contains only alphabets and spaces
    pattern = r'^[a-zA-Z\s]+$'
    if not re.match(pattern, name):
        return False, "Name must contain only alphabets and spaces"
    
    return True, name

def validate_email(email):
    """Enhanced email validation"""
    if not email or not email.strip():
        return False, "Email is required"
    
    email = sanitize_input(email, 255).lower()
    
    # Check length
    if len(email) > 255:
        return False, "Email is too long"
    
    # Use validators library for robust email validation
    if not validators.email(email):
        return False, "Please provide a valid email address"
    
    return True, email

def validate_message(message):
    """Enhanced message validation with sanitization"""
    if not message or not message.strip():
        return False, "Message is required"
    
    message = sanitize_input(message, 2000)
    
    # Check length
    if len(message) < 10:
        return False, "Message must be at least 10 characters long"
    
    if len(message) > 2000:
        return False, "Message is too long (maximum 2000 characters)"
    
    return True, message

def validate_rating(rating):
    """Enhanced rating validation"""
    try:
        rating_int = int(rating)
        if 1 <= rating_int <= 5:
            return True, rating_int
        else:
            return False, "Rating must be between 1 and 5"
    except (ValueError, TypeError):
        return False, "Rating must be a valid number"

@app.errorhandler(RequestEntityTooLarge)
def handle_file_too_large(e):
    return jsonify({
        'success': False,
        'error': 'Request too large. Maximum size is 16MB.'
    }), 413

# @app.errorhandler(429)
# def ratelimit_handler(e):
#     return jsonify({
        # 'success': False,
        # 'error': 'Rate limit exceeded. Please try again later.'
#     }), 429

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({
        'success': False,
        'error': 'Internal server error. Please try again later.'
    }), 500

@app.route('/feedback', methods=['POST'])
# @limiter.limit(f"{config.RATE_LIMIT_PER_MINUTE} per minute")
def create_feedback():
    """Store new feedback with enhanced security"""
    # Check authentication
    if not authenticate_request():
        return jsonify({
            'success': False,
            'error': 'Unauthorized. Please provide valid API key in X-API-Key header.'
        }), 401
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        # Extract and validate required fields with enhanced validation
        errors = []
        
        # Validate name
        name_valid, name_result = validate_name(data.get('name', ''))
        if not name_valid:
            errors.append(name_result)
        else:
            name = name_result
        
        # Validate email
        email_valid, email_result = validate_email(data.get('email', ''))
        if not email_valid:
            errors.append(email_result)
        else:
            email = email_result
        
        # Validate message
        message_valid, message_result = validate_message(data.get('message', ''))
        if not message_valid:
            errors.append(message_result)
        else:
            message = message_result
        
        # Validate rating
        rating_valid, rating_result = validate_rating(data.get('rating'))
        if not rating_valid:
            errors.append(rating_result)
        else:
            rating = rating_result
        
        if errors:
            logger.warning(f"Validation errors from {get_remote_address()}: {errors}")
            return jsonify({
                'success': False,
                'errors': errors
            }), 400
        
        # Insert feedback into database using parameterized query
        insert_query = """
        INSERT INTO tbl_feedback (name, email, message, rating, created_at) 
        VALUES (%s, %s, %s, %s, %s)
        """
        
        current_time = datetime.now()
        params = (name, email, message, rating, current_time)
        
        result = db_manager.execute_query(insert_query, params)
        
        if result is None:
            logger.error(f"Database error when inserting feedback from {get_remote_address()}")
            return jsonify({
                'success': False,
                'error': 'Failed to save feedback. Please try again.'
            }), 500
        
        logger.info(f"Feedback submitted successfully from {get_remote_address()}")
        return jsonify({
            'success': True,
            'message': 'Feedback submitted successfully!',
            'data': {
                'name': name,
                'email': email,
                'message': message,
                'rating': rating,
                'created_at': current_time.isoformat()
            }
        }), 201
        
    except Exception as e:
        logger.error(f"Unexpected error in create_feedback: {e}")
        return jsonify({
            'success': False,
            'error': 'Server error occurred. Please try again later.'
        }), 500

@app.route('/feedback', methods=['GET'])
# @limiter.limit(f"{config.RATE_LIMIT_PER_MINUTE} per minute")
def get_all_feedback():
    """Get all submitted feedback with enhanced security"""
    # Check authentication
    if not authenticate_request():
        return jsonify({
            'success': False,
            'error': 'Unauthorized. Please provide valid API key in X-API-Key header.'
        }), 401
    
    try:
        # Get pagination parameters
        page = max(1, int(request.args.get('page', 1)))
        limit = min(100, max(1, int(request.args.get('limit', 50))))  # Max 100 items per page
        offset = (page - 1) * limit
        
        # Get feedback with pagination using parameterized query
        select_query = """
        SELECT id, name, email, message, rating, created_at 
        FROM tbl_feedback 
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
        """
        
        feedback_list = db_manager.execute_query(select_query, (limit, offset))
        
        if feedback_list is None:
            logger.error(f"Database error when fetching feedback for {get_remote_address()}")
            return jsonify({
                'success': False,
                'error': 'Failed to retrieve feedback'
            }), 500
        
        # Get total count
        count_query = "SELECT COUNT(*) as total FROM tbl_feedback"
        count_result = db_manager.execute_query(count_query)
        total_count = count_result[0]['total'] if count_result else 0
        
        # Convert datetime objects to ISO format for JSON serialization
        for feedback in feedback_list:
            if feedback['created_at']:
                feedback['created_at'] = feedback['created_at'].isoformat()
        
        logger.info(f"Feedback retrieved successfully for {get_remote_address()}")
        return jsonify({
            'success': True,
            'data': feedback_list,
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total_count,
                'pages': (total_count + limit - 1) // limit
            }
        }), 200
        
    except ValueError:
        return jsonify({
            'success': False,
            'error': 'Invalid pagination parameters'
        }), 400
    except Exception as e:
        logger.error(f"Unexpected error in get_all_feedback: {e}")
        return jsonify({
            'success': False,
            'error': 'Server error occurred. Please try again later.'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    }), 200

@app.route('/generate-api-key', methods=['POST'])
# @limiter.limit("5 per hour")  # Very restrictive for key generation
def generate_api_key():
    """Generate a new API key (for development/testing)"""
    # This is a development endpoint - remove in production
    if config.FLASK_ENV != 'development':
        return jsonify({
            'success': False,
            'error': 'This endpoint is only available in development mode'
        }), 403
    
    new_key = generate_secure_api_key()
    logger.info(f"New API key generated for {get_remote_address()}")
    
    return jsonify({
        'success': True,
        'api_key': new_key,
        'message': 'New API key generated. Update your .env file with this key.'
    }), 200

@app.after_request
def after_request(response):
    origin = request.headers.get('Origin')
    if origin:
        response.headers.add('Access-Control-Allow-Origin', origin)
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization,X-API-Key')
        response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
        response.headers.add('Access-Control-Allow-Credentials', 'true')
    return response

if __name__ == '__main__':
    # Initialize database on startup
    print("🔧 Initializing database...")
    if db_manager.init_database():
        print("✅ Database initialized successfully!")
        print("🚀 Starting Flask application...")
        print(f"🔑 API Key: {config.API_KEY}")
        print(f"🌐 CORS Origins: {config.CORS_ORIGINS}")
        print(f"⚡ Rate Limits: {config.RATE_LIMIT_PER_MINUTE}/min, {config.RATE_LIMIT_PER_HOUR}/hour")
        
        if config.FLASK_ENV == 'development':
            print("🔧 Development mode - generate new API key at POST /generate-api-key")
        
        app.run(
            debug=config.DEBUG, 
            host='0.0.0.0', 
            port=5000,
            threaded=True
        )
    else:
        print("❌ Failed to initialize database. Please check your MySQL connection.")
        exit(1) 