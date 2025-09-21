# 🌟 Mini Feedback App

A full-stack feedback application built with React (frontend) and Flask (backend) that allows users to submit and view feedback with ratings.

## ✨ Features

- **User-friendly feedback form** with validation
- **5-star rating system** with interactive stars
- **Real-time feedback display** with beautiful card layout
- **Input validation** (name: alphabets & spaces only, email validation)
- **API authentication** using API keys
- **Responsive design** for mobile and desktop
- **MySQL database** with raw queries
- **Modern UI** with gradients and animations

## 🏗️ Project Structure

```
feedback_app/
├── backend/                 # Flask API server
│   ├── app.py              # Main Flask application
│   ├── config.py           # Configuration settings
│   ├── database.py         # Database manager with raw queries
│   └── requirements.txt    # Python dependencies
├── frontend/               # React application
│   ├── src/
│   │   ├── components/
│   │   │   ├── FeedbackForm.js    # Feedback submission form
│   │   │   ├── FeedbackForm.css   # Form styling
│   │   │   ├── FeedbackList.js    # Feedback display component
│   │   │   └── FeedbackList.css   # List styling
│   │   ├── App.js          # Main React component
│   │   └── App.css         # Main application styling
│   └── package.json        # Node.js dependencies
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+**
- **Node.js 14+**
- **MySQL Server**
- **npm or yarn**

### Automated Setup (Recommended)

Run the setup script for automatic installation and secure configuration:

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Create Python virtual environment
- Install all dependencies
- Generate secure API keys
- Create `.env` file with secure defaults
- Update frontend with the generated API key

### Manual Setup

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment:**
   - Make sure MySQL server is running
   - The setup script will create a `.env` file with secure keys
   - Update database password in `.env` if needed:
     ```env
     DB_PASSWORD=your_mysql_password
     ```

5. **Start the Flask server:**
   ```bash
   python app.py
   ```
   
   The server will:
   - Create the database `feedback_mini_app` if it doesn't exist
   - Create the `tbl_feedback` table automatically
   - Start running on `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the React development server:**
   ```bash
   npm start
   ```
   
   The app will open at `http://localhost:3000`

## 📊 Database Schema

### Table: `tbl_feedback`

| Column      | Type         | Description                    |
|-------------|--------------|--------------------------------|
| id          | INT          | Primary key (auto-increment)   |
| name        | VARCHAR(255) | User's name (alphabets & spaces only) |
| email       | VARCHAR(255) | User's email address           |
| message     | TEXT         | Feedback message               |
| rating      | INT          | Rating from 1 to 5             |
| created_at  | TIMESTAMP    | Auto-generated timestamp       |

## 🔌 API Documentation

### Base URL
```
http://localhost:5000
```

### Authentication
All API endpoints require an API key in the header:
```
X-API-Key: feedback_api_key_2024
```

### Endpoints

#### 1. Submit Feedback
- **URL:** `POST /feedback`
- **Headers:** 
  ```
  Content-Type: application/json
  X-API-Key: feedback_api_key_2024
  ```
- **Body:**
  ```json
  {
    "name": "John Doe",
    "email": "john@example.com",
    "message": "Great service!",
    "rating": 5
  }
  ```
- **Success Response (201):**
  ```json
  {
    "success": true,
    "message": "Feedback submitted successfully!",
    "data": {
      "name": "John Doe",
      "email": "john@example.com",
      "message": "Great service!",
      "rating": 5,
      "created_at": "2024-01-15T10:30:00"
    }
  }
  ```

#### 2. Get All Feedback
- **URL:** `GET /feedback`
- **Headers:** 
  ```
  X-API-Key: feedback_api_key_2024
  ```
- **Success Response (200):**
  ```json
  {
    "success": true,
    "data": [
      {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com",
        "message": "Great service!",
        "rating": 5,
        "created_at": "2024-01-15T10:30:00"
      }
    ],
    "count": 1
  }
  ```

#### 3. Health Check
- **URL:** `GET /health`
- **Response (200):**
  ```json
  {
    "status": "healthy",
    "timestamp": "2024-01-15T10:30:00"
  }
  ```

## ✅ Validation Rules

### Frontend & Backend Validation

1. **Name:** 
   - Required field
   - Must contain only alphabets and spaces
   - Example: "John Doe" ✅, "John123" ❌

2. **Email:**
   - Required field
   - Must be valid email format
   - Example: "user@example.com" ✅, "invalid-email" ❌

3. **Message:**
   - Required field
   - Any text content allowed

4. **Rating:**
   - Required field
   - Must be integer between 1 and 5

## 🎨 UI Features

- **Modern gradient background**
- **Interactive star rating system**
- **Real-time form validation**
- **Responsive card-based layout**
- **User avatars with initials**
- **Color-coded rating badges**
- **Smooth animations and transitions**
- **Mobile-friendly design**

## 🔧 Configuration

### Environment Variables

You can set these environment variables or modify `config.py`:

```bash
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=feedback_mini_app
JWT_SECRET_KEY=your_secret_key
API_KEY=your_api_key
```

### API Key

The setup script will generate a secure API key automatically. You can also generate one manually:

```python
import secrets
api_key = secrets.token_urlsafe(32)
print(f"API_KEY={api_key}")
```

⚠️ **Security Note:** Never use default API keys in production! The setup script generates secure keys automatically.

## 🚀 Production Deployment

### Backend (Flask)
1. Use a production WSGI server like Gunicorn:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. Set environment variables for production database

### Frontend (React)
1. Build the production version:
   ```bash
   npm run build
   ```

2. Serve the built files using a web server (nginx, Apache, etc.)

## 🛠️ Development

### Adding New Features

1. **Backend:** Add new routes in `app.py`
2. **Database:** Modify queries in `database.py`
3. **Frontend:** Create new components in `src/components/`

### Testing API with curl

```bash
# Submit feedback
curl -X POST http://localhost:5000/feedback \
  -H "Content-Type: application/json" \
  -H "X-API-Key: feedback_api_key_2024" \
  -d '{
    "name": "Test User",
    "email": "test@example.com", 
    "message": "This is a test feedback",
    "rating": 4
  }'

# Get all feedback
curl -X GET http://localhost:5000/feedback \
  -H "X-API-Key: feedback_api_key_2024"
```

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

If you encounter any issues:

1. Check that MySQL server is running
2. Verify database credentials in `config.py`
3. Ensure both frontend and backend servers are running
4. Check browser console for any JavaScript errors
5. Verify API key is correct

---

**Happy coding!** 🚀 