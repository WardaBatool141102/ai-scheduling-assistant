import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  // Updated the initial greeting to be more general and professional
  const [messages, setMessages] = useState([
    { sender: 'bot', text: 'Hello! I am your AI Assistant. How can I help you today? You can ask me general questions or schedule an appointment.' }
  ]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  
  const [threadId] = useState('user_' + Math.floor(Math.random() * 10000));
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage = { sender: 'user', text: input };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsTyping(true);

    try {
      const response = await axios.post('http://127.0.0.1:5000/api/chat', {
        message: input,
        thread_id: threadId
      });

      const botMessage = { sender: 'bot', text: response.data.response };
      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = { sender: 'bot', text: 'Sorry, I am having trouble connecting to the server. Please try again later.' };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="app-container">
      <div className="chat-wrapper">
        
        {/* Header Section */}
        <div className="chat-header">
          <div className="header-info">
            <span className="status-dot"></span>
            <h2>Virtual Assistant</h2>
          </div>
          <p className="header-subtitle">We typically reply instantly</p>
        </div>

        {/* Chat Body Section */}
        <div className="chat-body">
          {messages.map((msg, index) => (
            <div key={index} className={`message-row ${msg.sender}`}>
              {msg.sender === 'bot' && (
                <div className="avatar bot-avatar">AI</div>
              )}
              <div className={`message-bubble ${msg.sender}`}>
                {msg.text}
              </div>
              {msg.sender === 'user' && (
                <div className="avatar user-avatar">U</div>
              )}
            </div>
          ))}
          
          {isTyping && (
            <div className="message-row bot">
              <div className="avatar bot-avatar">AI</div>
              <div className="typing-indicator">
                <span></span><span></span><span></span>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        {/* Chat Footer Section */}
        <div className="chat-footer">
          <input 
            className="chat-input"
            value={input} 
            onChange={(e) => setInput(e.target.value)} 
            onKeyPress={(e) => e.key === 'Enter' ? sendMessage() : null}
            placeholder="Write a reply..." 
            disabled={isTyping}
          />
          <button 
            className="send-button" 
            onClick={sendMessage}
            disabled={isTyping || !input.trim()}
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="send-icon">
              <line x1="22" y1="2" x2="11" y2="13"></line>
              <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
          </button>
        </div>

      </div>
    </div>
  );
}

export default App;