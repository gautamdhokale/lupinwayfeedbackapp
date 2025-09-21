import React from 'react';
import ReactStars from 'react-stars';
import './FeedbackList.css';

const FeedbackList = ({ feedbacks }) => {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getInitials = (name) => {
    return name
      .split(' ')
      .map(word => word[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  };

  const getRatingColor = (rating) => {
    if (rating >= 4) return '#4CAF50'; // Green
    if (rating >= 3) return '#FF9800'; // Orange
    return '#f44336'; // Red
  };

  if (feedbacks.length === 0) {
    return (
      <div className="no-feedback">
        <div className="no-feedback-icon">💭</div>
        <h3>No feedback yet</h3>
        <p>Be the first to share your thoughts!</p>
      </div>
    );
  }

  return (
    <div className="feedback-list">
      {feedbacks.map((feedback) => (
        <div key={feedback.id} className="feedback-card">
          <div className="feedback-header">
            <div className="user-info">
              <div className="user-avatar">
                {getInitials(feedback.name)}
              </div>
              <div className="user-details">
                <h4 className="user-name">{feedback.name}</h4>
                <p className="user-email">{feedback.email}</p>
              </div>
            </div>
            
            <div className="feedback-meta">
              <div className="rating-display">
                <ReactStars
                  count={5}
                  value={feedback.rating}
                  size={20}
                  color2={'#ffd700'}
                  edit={false}
                />
                <span 
                  className="rating-badge"
                  style={{ backgroundColor: getRatingColor(feedback.rating) }}
                >
                  {feedback.rating}
                </span>
              </div>
              <span className="feedback-date">
                {formatDate(feedback.created_at)}
              </span>
            </div>
          </div>

          <div className="feedback-content">
            <p className="feedback-message">{feedback.message}</p>
          </div>

          <div className="feedback-footer">
            <div className="feedback-id"></div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default FeedbackList; 