import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import FeedbackForm from './components/FeedbackForm';
import FeedbackList from './components/FeedbackList';

const API_BASE_URL = 'http://localhost:5000';
const API_KEY = 'c6ri5cm9BgOvfacVm0KvUnKEVMJhcf_MbGSZrvkeZ3E';

function App() {
  const [feedbacks, setFeedbacks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const fetchedRef = useRef(false);

  // Fetch all feedback on component mount
  useEffect(() => {
    if (!fetchedRef.current) {
      fetchedRef.current = true;
      fetchFeedbacks();
    }
  }, []);

  const fetchFeedbacks = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_BASE_URL}/feedback`, {
        method: 'GET',
        headers: {
          'X-API-Key': API_KEY,
          'Content-Type': 'application/json',
        },
      });

      const data = await response.json();
      
      if (data.success) {
        setFeedbacks(data.data);
        setError('');
      } else {
        setError(data.error || 'Failed to fetch feedback');
      }
    } catch (err) {
      setError('Failed to connect to server. Please make sure the backend is running.');
      console.error('Fetch error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleFeedbackSubmitted = (newFeedback) => {
    // Add new feedback to the top of the list
    setFeedbacks(prevFeedbacks => [newFeedback, ...prevFeedbacks]);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🌟 Feedback App</h1>
        <p>Share your thoughts and see what others are saying!</p>
      </header>

      <main className="App-main">
        <div className="container">
          {/* Feedback Form Section */}
          <section className="feedback-form-section">
            <h2>Submit Your Feedback</h2>
            <FeedbackForm 
              onFeedbackSubmitted={handleFeedbackSubmitted}
              apiBaseUrl={API_BASE_URL}
              apiKey={API_KEY}
            />
          </section>

          {/* Feedback List Section */}
          <section className="feedback-list-section">
            <h2>All Feedback ({feedbacks.length})</h2>
            
            {error && (
              <div className="error-message">
                <p>⚠️ {error}</p>
                <button onClick={fetchFeedbacks} className="retry-btn">
                  Try Again
                </button>
              </div>
            )}

            {loading ? (
              <div className="loading">
                <p>Loading feedback...</p>
              </div>
            ) : (
              <FeedbackList feedbacks={feedbacks} />
            )}
          </section>
        </div>
      </main>
    </div>
  );
}

export default App;
