import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const fileInputRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Scroll to bottom of messages
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    // Add user message to chat
    const userMessage = { role: 'user', content: inputValue };
    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      // Send message to backend
      const response = await axios.post('http://localhost:8000/chat', {
        message: inputValue,
        session_id: sessionId
      });

      // Update session ID if not set
      if (!sessionId) {
        // We'll generate a simple session ID here since backend doesn't return one
        setSessionId(Date.now().toString());
      }

      // Add assistant response to chat
      const assistantMessage = { role: 'assistant', content: response.data.response };
      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = { 
        role: 'assistant', 
        content: 'Sorry, I encountered an error. Please try again.' 
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post('http://localhost:8000/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      // Add upload confirmation to chat
      const uploadMessage = { 
        role: 'system', 
        content: `✅ Successfully uploaded and processed: ${file.name} (${response.data.chunks_count} chunks)` 
      };
      setMessages(prev => [...prev, uploadMessage]);
      
      // Add to uploaded files list
      setUploadedFiles(prev => [...prev, {
        name: file.name,
        size: file.size,
        uploadedAt: new Date().toLocaleString()
      }]);
    } catch (error) {
      console.error('Error uploading file:', error);
      const errorMessage = { 
        role: 'system', 
        content: `❌ Error uploading file: ${error.response?.data?.detail || error.message}` 
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      // Reset file input
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  return (
    <div className="app">
      <div className="sidebar">
        <h2>📁 Uploaded Files</h2>
        {uploadedFiles.length === 0 ? (
          <p className="no-files">No files uploaded yet</p>
        ) : (
          <ul className="files-list">
            {uploadedFiles.map((file, index) => (
              <li key={index} className="file-item">
                <span className="file-name">{file.name}</span>
                <span className="file-size">{(file.size / 1024).toFixed(2)} KB</span>
              </li>
            ))}
          </ul>
        )}
        
        <div className="upload-section">
          <button 
            className="upload-btn"
            onClick={() => fileInputRef.current?.click()}
          >
            📄 Upload Document
          </button>
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileUpload}
            accept=".pdf,.txt,.docx"
            style={{ display: 'none' }}
          />
          <p className="upload-hint">Supports PDF, TXT, DOCX</p>
        </div>
      </div>

      <div className="chat-container">
        <div className="chat-header">
          <h1>🤖 Jarvis - Personal AI Assistant</h1>
          <p>Ask me anything about your documents!</p>
        </div>

        <div className="messages">
          {messages.length === 0 ? (
            <div className="welcome-message">
              <h3>Welcome to Jarvis!</h3>
              <p>Upload documents to start asking questions about them.</p>
              <p>You can ask me about the content of your documents, and I'll find relevant information for you.</p>
            </div>
          ) : (
            messages.map((message, index) => (
              <div 
                key={index} 
                className={`message ${message.role}`}
              >
                <div className="message-content">
                  {message.content}
                </div>
              </div>
            ))
          )}
          {isLoading && (
            <div className="message assistant">
              <div className="message-content">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form className="input-form" onSubmit={handleSubmit}>
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Ask something about your documents..."
            disabled={isLoading}
          />
          <button type="submit" disabled={isLoading}>
            {isLoading ? 'Sending...' : 'Send'}
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;