#!/bin/bash

echo "🌟 Mini Feedback App Setup Script 🌟"
echo "====================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 14+ first."
    exit 1
fi

# Check if MySQL is running
if ! command -v mysql &> /dev/null; then
    echo "⚠️  MySQL client not found. Please make sure MySQL server is installed and running."
fi

echo "✅ Prerequisites check passed!"
echo ""

# Setup Backend
echo "🔧 Setting up Backend..."
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "🔐 Creating .env file..."
    
    # Generate secure API key
    API_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    JWT_SECRET=$(python3 -c "import secrets; print(secrets.token_urlsafe(64))")
    
    cat > .env << EOF
# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=feedback_mini_app

# Security Keys - CHANGE THESE IN PRODUCTION!
JWT_SECRET_KEY=${JWT_SECRET}
API_KEY=${API_KEY}

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True

# Security Settings
MAX_CONTENT_LENGTH=16777216
SESSION_COOKIE_SECURE=True
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax

# Rate Limiting (requests per minute)
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000

# CORS Settings
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
EOF
    
    echo "✅ .env file created with secure random keys!"
    echo "🔑 Your API Key: ${API_KEY}"
    echo "📝 Update frontend/src/App.js with this API key"
else
    echo "ℹ️  .env file already exists, skipping creation"
    API_KEY=$(grep "API_KEY=" .env | cut -d'=' -f2)
    echo "🔑 Current API Key: ${API_KEY}"
fi

cd ..

# Setup Frontend
echo "🔧 Setting up Frontend..."
cd frontend

# Install Node.js dependencies
echo "Installing Node.js dependencies..."
npm install

# Update API key in frontend if .env was just created
if [ ! -z "$API_KEY" ] && [ "$API_KEY" != "feedback_api_key_2024" ]; then
    echo "🔄 Updating API key in frontend..."
    sed -i.bak "s/const API_KEY = 'feedback_api_key_2024'/const API_KEY = '${API_KEY}'/" src/App.js
    rm -f src/App.js.bak
fi

cd ..

echo ""
echo "✅ Setup completed successfully!"
echo ""
echo "🔒 Security Notes:"
echo "   - Secure API keys have been generated"
echo "   - Review backend/SECURITY.md for security guidelines"
echo "   - Change default database password in .env file"
echo "   - For production: set FLASK_ENV=production and FLASK_DEBUG=False"
echo ""
echo "🚀 To start the application:"
echo ""
echo "1. Start Backend (in one terminal):"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   python app.py"
echo ""
echo "2. Start Frontend (in another terminal):"
echo "   cd frontend"
echo "   npm start"
echo ""
echo "📝 Important Setup Steps:"
echo "   1. Make sure MySQL server is running"
echo "   2. Update database password in backend/.env if needed"
echo "   3. The backend will create the database automatically on first run"
echo ""
echo "🌐 Access Points:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:5000"
echo "   Health Check: http://localhost:5000/health"
echo ""
echo "🔑 API Key: ${API_KEY}"
echo "   Use this in X-API-Key header for API requests"
echo ""
echo "📚 Documentation:"
echo "   - README.md - General documentation"
echo "   - backend/SECURITY.md - Security guidelines"
echo ""
echo "Happy coding! 🎉" 