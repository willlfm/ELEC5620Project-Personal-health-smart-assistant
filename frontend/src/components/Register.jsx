import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Auth.css';

const Register = () => {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    user_id: '',
    // Health data fields
    age: '',
    height_cm: '',
    weight_kg: '',
    target_weight_kg: '',
    fitness_level: 'beginner',
    goal: 'general fitness',
    // Diet preferences
    diet_type: 'none',
    preferred_meal_type: 'any',
    allergies: '',
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      // Prepare data, converting empty strings to null for optional fields
      const registrationData = {
        username: formData.username.trim(),
        email: formData.email.trim(),
        password: formData.password,
        user_id: formData.user_id.trim() || undefined,  // 如果为空字符串，则设为 undefined
        age: formData.age ? parseInt(formData.age) : undefined,
        height_cm: formData.height_cm ? parseFloat(formData.height_cm) : undefined,
        weight_kg: formData.weight_kg ? parseFloat(formData.weight_kg) : undefined,
        target_weight_kg: formData.target_weight_kg ? parseFloat(formData.target_weight_kg) : undefined,
        fitness_level: formData.fitness_level === 'beginner' ? formData.fitness_level : undefined,
        goal: formData.goal === 'general fitness' ? formData.goal : undefined,
        // Diet preferences
        diet_type: formData.diet_type || undefined,
        preferred_meal_type: formData.preferred_meal_type || undefined,
        allergies: formData.allergies.trim() || undefined,
      };

      await register(registrationData);
      navigate('/');
    } catch (err) {
      console.error('Registration error:', err);
      // 详细的错误信息记录
      if (err.response) {
        // 服务器响应了请求，但状态码不是 2xx
        console.log('Response status:', err.response.status);
        console.log('Response data:', err.response.data);
        console.log('Response headers:', err.response.headers);
        
        if (err.response.data?.detail) {
          setError(err.response.data.detail);
        } else if (err.response.status === 422) {
          setError('数据格式无效，请检查输入。');
        } else if (err.response.status === 400) {
          setError('该邮箱已被注册，请使用其他邮箱。');
        } else {
          setError(`服务器错误 (${err.response.status})，请稍后重试。`);
        }
      } else if (err.request) {
        // 请求已发出，但没有收到响应
        console.log('No response received:', err.request);
        setError('无法连接到服务器，请检查后端服务是否运行。');
      } else {
        // 发送请求时出现问题
        console.log('Error details:', err.message);
        setError('请求发送失败，请检查网络连接。');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card register-card">
        <h2>Register</h2>
        <form onSubmit={handleSubmit}>
          <div className="form-section">
            <h3>Account Information</h3>
            <div className="form-group">
              <label htmlFor="username">Username *</label>
              <input
                type="text"
                id="register-username"
                name="username"
                autoComplete="username"
                value={formData.username}
                onChange={handleChange}
                required
                placeholder="Enter your username"
              />
            </div>
            <div className="form-group">
              <label htmlFor="email">Email *</label>
              <input
                type="email"
                id="register-email"
                name="email"
                autoComplete="email"
                value={formData.email}
                onChange={handleChange}
                required
                placeholder="Enter your email"
              />
            </div>
            <div className="form-group">
              <label htmlFor="password">Password *</label>
              <input
                type="password"
                id="register-password"
                name="password"
                autoComplete="new-password"
                value={formData.password}
                onChange={handleChange}
                required
                placeholder="Enter your password"
              />
            </div>
            <div className="form-group">
              <label htmlFor="user_id">User ID (optional)</label>
              <input
                type="text"
                id="user_id"
                name="user_id"
                value={formData.user_id}
                onChange={handleChange}
                placeholder="Leave empty to auto-generate"
              />
            </div>
          </div>

          <div className="form-section">
            <h3>Health & Fitness Data (Optional)</h3>
            <p className="section-description">
              Fill in this information to get personalized exercise and diet recommendations
            </p>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="age">Age</label>
                <input
                  type="number"
                  id="age"
                  name="age"
                  value={formData.age}
                  onChange={handleChange}
                  min="1"
                  max="120"
                  placeholder="e.g., 28"
                />
              </div>
              <div className="form-group">
                <label htmlFor="height_cm">Height (cm)</label>
                <input
                  type="number"
                  id="height_cm"
                  name="height_cm"
                  value={formData.height_cm}
                  onChange={handleChange}
                  min="50"
                  max="250"
                  step="0.1"
                  placeholder="e.g., 175"
                />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="weight_kg">Current Weight (kg)</label>
                <input
                  type="number"
                  id="weight_kg"
                  name="weight_kg"
                  value={formData.weight_kg}
                  onChange={handleChange}
                  min="20"
                  max="300"
                  step="0.1"
                  placeholder="e.g., 75"
                />
              </div>
              <div className="form-group">
                <label htmlFor="target_weight_kg">Target Weight (kg)</label>
                <input
                  type="number"
                  id="target_weight_kg"
                  name="target_weight_kg"
                  value={formData.target_weight_kg}
                  onChange={handleChange}
                  min="20"
                  max="300"
                  step="0.1"
                  placeholder="e.g., 70"
                />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="fitness_level">Fitness Level</label>
                <select
                  id="fitness_level"
                  name="fitness_level"
                  value={formData.fitness_level}
                  onChange={handleChange}
                >
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="goal">Fitness Goal</label>
                <select
                  id="goal"
                  name="goal"
                  value={formData.goal}
                  onChange={handleChange}
                >
                  <option value="general fitness">General Fitness</option>
                  <option value="weight loss">Weight Loss</option>
                  <option value="muscle gain">Muscle Gain</option>
                  <option value="endurance">Endurance</option>
                </select>
              </div>
            </div>
          </div>

          <div className="form-section">
            <h3>Dietary Preferences (Optional)</h3>
            <p className="section-description">
              Set your dietary preferences for personalized meal recommendations
            </p>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="diet_type">Diet Type</label>
                <select
                  id="diet_type"
                  name="diet_type"
                  value={formData.diet_type}
                  onChange={handleChange}
                >
                  <option value="none">No Preference</option>
                  <option value="vegetarian">Vegetarian</option>
                  <option value="vegan">Vegan</option>
                  <option value="pescatarian">Pescatarian</option>
                  <option value="keto">Keto</option>
                  <option value="paleo">Paleo</option>
                  <option value="mediterranean">Mediterranean</option>
                </select>
              </div>
              <div className="form-group">
                <label htmlFor="preferred_meal_type">Preferred Meal Type</label>
                <select
                  id="preferred_meal_type"
                  name="preferred_meal_type"
                  value={formData.preferred_meal_type}
                  onChange={handleChange}
                >
                  <option value="any">Any</option>
                  <option value="breakfast">Breakfast</option>
                  <option value="lunch">Lunch</option>
                  <option value="dinner">Dinner</option>
                  <option value="snack">Snack</option>
                </select>
              </div>
            </div>
            <div className="form-group">
              <label htmlFor="allergies">Allergies / Restrictions</label>
              <input
                type="text"
                id="allergies"
                name="allergies"
                value={formData.allergies}
                onChange={handleChange}
                placeholder="e.g., nuts, dairy, gluten (comma-separated)"
              />
            </div>
          </div>

          {error && <div className="error-message">{error}</div>}
          <button type="submit" className="auth-button" disabled={loading}>
            {loading ? 'Registering...' : 'Register'}
          </button>
        </form>
        <p className="auth-link">
          Already have an account? <Link to="/login">Login here</Link>
        </p>
      </div>
    </div>
  );
};

export default Register;
