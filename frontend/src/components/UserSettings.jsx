import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import Navbar from './Navbar';
import './Auth.css';
import api from '../services/api';

const UserSettings = () => {
  const { user, updateUser } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  
  const [formData, setFormData] = useState({
    username: '',
    email: '',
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

  useEffect(() => {
    if (user) {
      setFormData({
        username: user.username || '',
        email: user.email || '',
        age: user.age || '',
        height_cm: user.height_cm || '',
        weight_kg: user.weight_kg || '',
        target_weight_kg: user.target_weight_kg || '',
        fitness_level: user.fitness_level || 'beginner',
        goal: user.goal || 'general fitness',
        // Diet preferences
        diet_type: user.diet_type || 'none',
        preferred_meal_type: user.preferred_meal_type || 'any',
        allergies: user.allergies || '',
      });
    }
  }, [user]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
    // Clear messages when user starts typing
    setError('');
    setSuccess('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    setLoading(true);

    try {
      const updateData = {
        username: formData.username.trim(),
        email: formData.email.trim(),
        age: formData.age ? parseInt(formData.age) : null,
        height_cm: formData.height_cm ? parseFloat(formData.height_cm) : null,
        weight_kg: formData.weight_kg ? parseFloat(formData.weight_kg) : null,
        target_weight_kg: formData.target_weight_kg ? parseFloat(formData.target_weight_kg) : null,
        fitness_level: formData.fitness_level,
        goal: formData.goal,
        // Diet preferences
        diet_type: formData.diet_type,
        preferred_meal_type: formData.preferred_meal_type,
        allergies: formData.allergies.trim() || null,
      };

      const response = await api.put('/me', updateData);
      
      // Update user context with new data
      if (updateUser) {
        updateUser(response.data);
      }
      
      setSuccess('Settings updated successfully!');
      
      // Scroll to top to show success message
      window.scrollTo({ top: 0, behavior: 'smooth' });
      
    } catch (err) {
      console.error('Update error:', err);
      
      if (err.response?.data?.detail) {
        setError(err.response.data.detail);
      } else if (err.response?.status === 422) {
        setError('Invalid data format. Please check your inputs.');
      } else if (err.response?.status === 401) {
        setError('Unauthorized. Please login again.');
        setTimeout(() => navigate('/login'), 2000);
      } else {
        setError('Failed to update settings. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = () => {
    navigate('/');
  };

  const calculateBMI = () => {
    if (formData.height_cm && formData.weight_kg) {
      const heightInMeters = parseFloat(formData.height_cm) / 100;
      const weight = parseFloat(formData.weight_kg);
      const bmi = weight / (heightInMeters * heightInMeters);
      return bmi.toFixed(1);
    }
    return null;
  };

  const getBMICategory = (bmi) => {
    if (!bmi) return '';
    const bmiValue = parseFloat(bmi);
    if (bmiValue < 18.5) return 'Underweight';
    if (bmiValue < 25) return 'Normal';
    if (bmiValue < 30) return 'Overweight';
    return 'Obese';
  };

  const bmi = calculateBMI();
  const bmiCategory = getBMICategory(bmi);

  return (
    <div>
      <Navbar />
      <div className="auth-container">
        <div className="auth-card register-card">
          <h2>User Settings</h2>
          <p className="settings-description">
            Update your profile and health information to get personalized recommendations
          </p>

          {success && <div className="success-message">{success}</div>}
          {error && <div className="error-message">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="form-section">
              <h3>Account Information</h3>
              <div className="form-group">
                <label htmlFor="username">Username</label>
                <input
                  type="text"
                  id="username"
                  name="username"
                  value={formData.username}
                  onChange={handleChange}
                  required
                  placeholder="Enter your username"
                />
              </div>
              <div className="form-group">
                <label htmlFor="email">Email</label>
                <input
                  type="email"
                  id="email"
                  name="email"
                  value={formData.email}
                  disabled
                  className="disabled-input"
                />
              </div>
              {user?.user_id && (
                <div className="form-group">
                  <label>User ID</label>
                  <input
                    type="text"
                    value={user.user_id}
                    disabled
                    className="disabled-input"
                  />
                  <small className="form-hint">User ID cannot be changed</small>
                </div>
              )}
            </div>

            <div className="form-section">
              <h3>Health & Fitness Data</h3>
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
                  <small className="form-hint">
                    Your desired weight goal
                  </small>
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
              {bmi && (
                <div className="bmi-info">
                  <h4>Body Mass Index (BMI)</h4>
                  <div className="bmi-result">
                    <span className="bmi-value">{bmi}</span>
                    <span className={`bmi-category bmi-${bmiCategory.toLowerCase()}`}>
                      {bmiCategory}
                    </span>
                  </div>
                  <small className="form-hint">
                    BMI is calculated based on your height and weight
                  </small>
                </div>
              )}
            </div>

            <div className="form-section">
              <h3>Dietary Preferences</h3>
              <p className="section-description">
                Set your dietary preferences to get personalized meal recommendations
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
                <small className="form-hint">
                  Enter any food allergies or dietary restrictions, separated by commas
                </small>
              </div>
            </div>

            <div className="form-actions">
              <button 
                type="button" 
                className="cancel-button" 
                onClick={handleCancel}
                disabled={loading}
              >
                Cancel
              </button>
              <button 
                type="submit" 
                className="auth-button" 
                disabled={loading}
              >
                {loading ? 'Saving...' : 'Save Changes'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default UserSettings;

