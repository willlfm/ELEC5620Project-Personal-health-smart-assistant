import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Navbar.css';

const Navbar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const handleUserClick = () => {
    navigate('/settings');
  };

  const handleLogoClick = () => {
    navigate('/');
  };

  const handleChatClick = () => {
    navigate('/chat');
  };

  return (
    <div className="navbar">
      <div className="navbar-content">
        <div className="navbar-brand" onClick={handleLogoClick}>
          <span className="brand-icon">🏋️</span>
          <span className="brand-text">AI Health Assistant</span>
        </div>
        <div className="navbar-actions">
          {user && (
            <>
              <button onClick={handleChatClick} className="nav-button">
                💬 Chat
              </button>
              <div className="user-menu">
                <span className="user-name" onClick={handleUserClick}>
                  👤 {user.username}
                </span>
                <button onClick={handleLogout} className="logout-button">
                  Logout
                </button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default Navbar;
