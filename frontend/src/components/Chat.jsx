import { useState, useRef, useEffect } from 'react';
import { agentAPI } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import Navbar from './Navbar';
import './Chat.css';

const Chat = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [selectedAgent, setSelectedAgent] = useState('chat');
  const messagesEndRef = useRef(null);
  const { isAuthenticated, user } = useAuth(); // ✅ 添加：获取 user 对象

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage = {
      id: Date.now(),
      text: input,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      let response;
      const query = input.trim();

      switch (selectedAgent) {
        case 'diet':
          response = await agentAPI.diet(query);
          break;
        case 'exercise':
          response = await agentAPI.exercise(query);
          break;
        case 'chat':
        default:
          // ✅ 修改：如果用户已登录，传递 user_id
          if (isAuthenticated && user?.user_id) {
            console.log('[Chat] Sending with user_id:', user.user_id);
            response = await agentAPI.chat(query, user.user_id);
          } else {
            console.log('[Chat] Sending without user_id (not authenticated)');
            response = await agentAPI.chat(query);
          }
          break;
      }

      const botMessage = {
        id: Date.now() + 1,
        text: response.response || response.message || 'No response received',
        sender: 'bot',
        agentType: selectedAgent,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      const errorMessage = {
        id: Date.now() + 1,
        text: error.response?.data?.detail || 'Failed to get response. Please try again.',
        sender: 'bot',
        agentType: 'error',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  const agentInfo = {
    chat: {
      name: 'Unified Chat',
      icon: '💬',
      description: 'General health and fitness assistant',
    },
    diet: {
      name: 'Diet Agent',
      icon: '🥗',
      description: 'Recipe search and nutrition information',
    },
    exercise: {
      name: 'Exercise Agent',
      icon: '🏋️',
      description: 'Workout plans and exercise recommendations',
    },
  };

  return (
      <div className="chat-container">
        <Navbar />
        <div className="chat-header">
          <div className="agent-selector">
            <h2>AI Health Assistant</h2>
            <div className="agent-tabs">
              {Object.entries(agentInfo).map(([key, info]) => (
                  <button
                      key={key}
                      className={`agent-tab ${selectedAgent === key ? 'active' : ''}`}
                      onClick={() => setSelectedAgent(key)}
                  >
                    <span className="agent-icon">{info.icon}</span>
                    <span className="agent-name">{info.name}</span>
                  </button>
              ))}
            </div>
          </div>
          <div className="chat-header-actions">
            <button onClick={clearChat} className="clear-button">
              Clear Chat
            </button>
          </div>
        </div>

        <div className="agent-info">
          <p>
            <strong>{agentInfo[selectedAgent].name}</strong>: {agentInfo[selectedAgent].description}
            {/* ✅ 修改：为所有 agent 显示认证状态 */}
            {isAuthenticated && (
                <span className="info-badge">
              ✓ Using your profile data from database
            </span>
            )}
          </p>
        </div>

        <div className="messages-container">
          {messages.length === 0 ? (
              <div className="empty-state">
                <div className="empty-icon">💬</div>
                <h3>Start a conversation</h3>
                <p>Ask me anything about health, fitness, diet, or exercise!</p>
                {/* ✅ 添加：显示登录状态提示 */}
                {!isAuthenticated && (
                    <div className="example-queries">
                      <p className="example-title">💡 Tip:</p>
                      <p>Login to get personalized recommendations based on your profile!</p>
                    </div>
                )}
                {selectedAgent === 'exercise' && (
                    <div className="example-queries">
                      <p className="example-title">Try asking:</p>
                      <ul>
                        <li>"Create a workout plan for me"</li>
                        <li>"What's the best exercise for beginners?"</li>
                        <li>"Help me build muscle"</li>
                      </ul>
                    </div>
                )}
                {selectedAgent === 'diet' && (
                    <div className="example-queries">
                      <p className="example-title">Try asking:</p>
                      <ul>
                        <li>"Give me a healthy breakfast recipe"</li>
                        <li>"What are good sources of protein?"</li>
                        <li>"Plan my meals for weight loss"</li>
                      </ul>
                    </div>
                )}
                {selectedAgent === 'chat' && (
                    <div className="example-queries">
                      <p className="example-title">Try asking:</p>
                      <ul>
                        <li>"Show me my exercise history"</li>
                        <li>"What did I eat this week?"</li>
                        <li>"Create a personalized plan for me"</li>
                      </ul>
                    </div>
                )}
              </div>
          ) : (
              messages.map((message) => (
                  <div
                      key={message.id}
                      className={`message ${message.sender === 'user' ? 'user-message' : 'bot-message'}`}
                  >
                    <div className="message-content">
                      {message.sender === 'bot' && (
                          <span className="message-icon">
                    {agentInfo[message.agentType]?.icon || '🤖'}
                  </span>
                      )}
                      <div className="message-text">
                        <pre>{message.text}</pre>
                      </div>
                      {message.sender === 'user' && (
                          <span className="message-icon">👤</span>
                      )}
                    </div>
                    <div className="message-time">
                      {new Date(message.timestamp).toLocaleTimeString()}
                    </div>
                  </div>
              ))
          )}
          {loading && (
              <div className="message bot-message loading">
                <div className="message-content">
                  <span className="message-icon">🤖</span>
                  <div className="message-text">
                    <div className="typing-indicator">
                      <span></span>
                      <span></span>
                      <span></span>
                    </div>
                  </div>
                </div>
              </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="input-container">
        <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message... (Press Enter to send, Shift+Enter for new line)"
            rows={3}
            disabled={loading}
        />
          <button
              onClick={handleSend}
              disabled={loading || !input.trim()}
              className="send-button"
          >
            {loading ? 'Sending...' : 'Send'}
          </button>
        </div>
      </div>
  );
};

export default Chat;