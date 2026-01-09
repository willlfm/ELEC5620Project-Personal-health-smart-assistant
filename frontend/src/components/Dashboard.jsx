import { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import Navbar from './Navbar';
import { agentAPI } from '../services/api';
import './Dashboard.css';

const Dashboard = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState({
    currentWeight: 0,
    targetWeight: 0,
    height: 0,
    bmi: 0,
    bmiCategory: '',
    weightDifference: 0,
    progressPercentage: 0,
  });
  const [weeklyPlan, setWeeklyPlan] = useState(null);
  const [weeklyPlanData, setWeeklyPlanData] = useState(null); // Structured plan data
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (user) {
      calculateStats();
      loadCurrentPlan();
    }
  }, [user]);

  const loadCurrentPlan = async () => {
    try {
      const response = await agentAPI.getCurrentWeeklyPlan();
      // Support both old format (plan_content) and new format (daily_plans)
      if (response.daily_plans && response.daily_plans.length > 0) {
        setWeeklyPlanData(response); // New structured format
        // Also set plan_content if available for backward compatibility
        if (response.plan_content) {
          setWeeklyPlan(response.plan_content);
        }
      } else if (response.plan_content) {
        // Old format - just text content
        setWeeklyPlan(response.plan_content);
        setWeeklyPlanData(null);
      }
    } catch (err) {
      // No active plan found - that's okay, user hasn't generated one yet
      console.log('No active plan found:', err);
    }
  };

  const calculateStats = () => {
    const currentWeight = user.weight_kg || 0;
    const targetWeight = user.target_weight_kg || 0;
    const height = user.height_cm || 0;

    // Calculate BMI
    let bmi = 0;
    if (height > 0 && currentWeight > 0) {
      const heightInMeters = height / 100;
      bmi = currentWeight / (heightInMeters * heightInMeters);
    }

    // Get BMI category
    const bmiCategory = getBMICategory(bmi);

    // Calculate weight difference and progress
    let weightDifference = 0;
    let progressPercentage = 0;

    if (targetWeight > 0 && currentWeight > 0) {
      weightDifference = currentWeight - targetWeight;
      
      // Calculate progress (if losing weight or gaining weight)
      // This is a simple calculation - can be enhanced with initial weight tracking
      if (weightDifference !== 0) {
        progressPercentage = Math.min(100, Math.abs((targetWeight / currentWeight) * 100));
      }
    }

    setStats({
      currentWeight,
      targetWeight,
      height,
      bmi: bmi.toFixed(1),
      bmiCategory,
      weightDifference: Math.abs(weightDifference).toFixed(1),
      progressPercentage: progressPercentage.toFixed(0),
    });
  };

  const getBMICategory = (bmi) => {
    if (bmi === 0) return 'N/A';
    if (bmi < 18.5) return 'Underweight';
    if (bmi < 25) return 'Normal';
    if (bmi < 30) return 'Overweight';
    return 'Obese';
  };

  const getBMICategoryClass = (category) => {
    switch (category) {
      case 'Underweight':
        return 'underweight';
      case 'Normal':
        return 'normal';
      case 'Overweight':
        return 'overweight';
      case 'Obese':
        return 'obese';
      default:
        return '';
    }
  };

  const getWeightGoalText = () => {
    const diff = parseFloat(stats.weightDifference);
    if (diff === 0 || !stats.targetWeight) return 'No goal set';
    if (stats.currentWeight > stats.targetWeight) {
      return `${stats.weightDifference} kg to lose`;
    } else {
      return `${stats.weightDifference} kg to gain`;
    }
  };

  const handleEditSettings = () => {
    navigate('/settings');
  };

  const handleGeneratePlan = async () => {
    setLoading(true);
    setError('');
    
    try {
      const response = await agentAPI.generateWeeklyPlan();
      console.log('Generated plan response:', response);
      
      // Support both old format (plan_content) and new format (daily_plans)
      if (response.daily_plans && response.daily_plans.length > 0) {
        setWeeklyPlanData(response); // New structured format
        // Also set plan_content if available for display
        if (response.plan_content) {
          setWeeklyPlan(response.plan_content);
        }
      } else if (response.plan_content) {
        // Old format - just text content
        setWeeklyPlan(response.plan_content);
        setWeeklyPlanData(null);
      } else {
        throw new Error('Invalid plan response format');
      }
    } catch (err) {
      console.error('Error generating plan:', err);
      const errorMessage = err.response?.data?.detail || err.message || 'Failed to generate exercise plan. Please try again.';
      setError(errorMessage);
      
      // If database table doesn't exist, provide helpful message
      if (errorMessage.includes('Table') || errorMessage.includes('table') || errorMessage.includes('does not exist')) {
        setError('Database tables not found. Please run database migrations first.');
      }
    } finally {
      setLoading(false);
    }
  };

  const parsePlanContent = (planText) => {
    if (!planText) return [];
    
    const days = [];
    
    // Split by day headers (Day 1, Day 2, etc.)
    for (let i = 1; i <= 7; i++) {
      const dayRegex = new RegExp(`#+\\s*Day\\s*${i}[:\\s][^#]*`, 'i');
      const match = planText.match(dayRegex);
      
      if (match) {
        const dayContent = match[0];
        const day = {
          name: `Day ${i}`,
          workoutType: '',
          time: '',
          exercises: [],
          isRestDay: false
        };
        
        // Extract workout type
        const typeMatch = dayContent.match(/Workout Type[:\s]+([^\n]+)/i);
        if (typeMatch) {
          day.workoutType = typeMatch[1].replace(/\*\*/g, '').trim();
          day.isRestDay = day.workoutType.toLowerCase().includes('rest');
        }
        
        // Extract estimated time
        const timeMatch = dayContent.match(/Estimated Time[:\s]+([^\n]+)/i);
        if (timeMatch) {
          day.time = timeMatch[1].replace(/\*\*/g, '').trim();
        }
        
        // Extract exercises (lines that start with - or are numbered)
        const exerciseLines = dayContent.split('\n').filter(line => {
          const trimmed = line.trim();
          return (trimmed.startsWith('-') || /^\d+\./.test(trimmed)) && 
                 !trimmed.toLowerCase().includes('workout type') &&
                 !trimmed.toLowerCase().includes('estimated time') &&
                 !trimmed.toLowerCase().includes('activities:') &&
                 trimmed.length > 3;
        });
        
        day.exercises = exerciseLines.map(line => 
          line.trim().replace(/^[-\d.]+\s*/, '').replace(/\*\*/g, '').trim()
        ).filter(ex => ex.length > 0);
        
        days.push(day);
      }
    }
    
    return days.length > 0 ? days : null;
  };

  const hasHealthData = stats.currentWeight > 0 || stats.height > 0;

  return (
    <div className="dashboard-page">
      <Navbar />
      <div className="dashboard-container">
        <div className="dashboard-header">
          <h1>Health Dashboard</h1>
          <p className="dashboard-subtitle">Track your health and fitness progress</p>
        </div>

        {!hasHealthData ? (
          <div className="no-data-message">
            <div className="no-data-card">
              <span className="no-data-icon">📊</span>
              <h2>No Health Data Yet</h2>
              <p>Add your health information to see your personalized dashboard</p>
              <button onClick={handleEditSettings} className="settings-button">
                Add Health Data
              </button>
            </div>
          </div>
        ) : (
          <>
            <div className="stats-grid">
              {/* Weight & Height Card */}
              <div className="stat-card weight-height-card">
                <div className="stat-icon">⚖️</div>
                <div className="stat-content">
                  <h3 className="stat-label">Weight & Height</h3>
                  <div className="dual-stats">
                    <div className="dual-stat-item">
                      <div className="stat-value">
                        {stats.currentWeight > 0 ? (
                          <>
                            <span className="value-number">{stats.currentWeight}</span>
                            <span className="value-unit">kg</span>
                          </>
                        ) : (
                          <span className="no-value">Not set</span>
                        )}
                      </div>
                      <div className="stat-sublabel">Weight</div>
                    </div>
                    <div className="dual-stat-divider"></div>
                    <div className="dual-stat-item">
                      <div className="stat-value">
                        {stats.height > 0 ? (
                          <>
                            <span className="value-number">{stats.height}</span>
                            <span className="value-unit">cm</span>
                          </>
                        ) : (
                          <span className="no-value">Not set</span>
                        )}
                      </div>
                      <div className="stat-sublabel">Height</div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Target Weight Card */}
              <div className="stat-card target-card">
                <div className="stat-icon">🎯</div>
                <div className="stat-content">
                  <h3 className="stat-label">Target Weight</h3>
                  <div className="stat-value">
                    {stats.targetWeight > 0 ? (
                      <>
                        <span className="value-number">{stats.targetWeight}</span>
                        <span className="value-unit">kg</span>
                      </>
                    ) : (
                      <span className="no-value">Not set</span>
                    )}
                  </div>
                  {stats.targetWeight > 0 && (
                    <div className="stat-subtitle">{getWeightGoalText()}</div>
                  )}
                </div>
              </div>

              {/* BMI Card */}
              <div className={`stat-card bmi-card bmi-${getBMICategoryClass(stats.bmiCategory)}`}>
                <div className="stat-icon">💪</div>
                <div className="stat-content">
                  <h3 className="stat-label">BMI</h3>
                  <div className="stat-value">
                    {stats.bmi > 0 ? (
                      <span className="value-number">{stats.bmi}</span>
                    ) : (
                      <span className="no-value">N/A</span>
                    )}
                  </div>
                  {stats.bmi > 0 && (
                    <div className={`stat-badge badge-${getBMICategoryClass(stats.bmiCategory)}`}>
                      {stats.bmiCategory}
                    </div>
                  )}
                </div>
              </div>

              {/* Weekly Progress Card */}
              {weeklyPlanData && weeklyPlanData.daily_plans && weeklyPlanData.daily_plans.length > 0 && (() => {
                // Calculate total exercises and completed exercises
                const totalExercises = weeklyPlanData.daily_plans.reduce((total, day) => 
                  total + (day.exercise_items ? day.exercise_items.length : 0), 0
                );
                const completedExercises = weeklyPlanData.daily_plans.reduce((total, day) => 
                  total + (day.exercise_items ? day.exercise_items.filter(ex => ex.completed).length : 0), 0
                );
                const progressPercent = totalExercises > 0 ? Math.round((completedExercises / totalExercises) * 100) : 0;

                return (
                  <div className="stat-card progress-card">
                    <div className="stat-icon">📊</div>
                    <div className="stat-content">
                      <h3 className="stat-label">Weekly Progress</h3>
                      <div className="stat-value">
                        <span className="value-number">{progressPercent}</span>
                        <span className="value-unit">%</span>
                      </div>
                      <div className="progress-bar-container">
                        <div className="progress-bar" style={{ width: `${progressPercent}%` }}></div>
                      </div>
                      <div className="stat-subtitle">
                        {completedExercises} of {totalExercises} exercises
                      </div>
                    </div>
                  </div>
                );
              })()}
            </div>

            {/* Exercise Plans Section */}
            <div className="additional-info">
              <div className="info-card exercise-plan-card">
                <div className="plan-header">
                  <h3>7-Day Exercise Plan</h3>
                  <button 
                    onClick={handleGeneratePlan} 
                    className="generate-button"
                    disabled={loading}
                  >
                    {loading ? (
                      <>
                        <span className="spinner-small"></span>
                        Generating...
                      </>
                    ) : (
                      <>
                        <span>✨</span>
                        Generate Plan
                      </>
                    )}
                  </button>
                </div>
                
                {error && (
                  <div className="plan-error">
                    <span>⚠️</span>
                    {error}
                  </div>
                )}
                
                {!weeklyPlan && !weeklyPlanData && !loading && !error && (
                  <div className="plan-placeholder">
                    <span className="placeholder-icon">💪</span>
                    <p>Click "Generate Plan" to create your personalized 7-day exercise routine</p>
                    <small>Based on your profile: {user.fitness_level || 'beginner'} level, {user.goal || 'general fitness'}</small>
                  </div>
                )}
                
                {(weeklyPlan || weeklyPlanData) && (
                  <div className="plan-content">
                    {(() => {
                      // Use structured data if available, otherwise parse text
                      if (weeklyPlanData && weeklyPlanData.daily_plans && weeklyPlanData.daily_plans.length > 0) {
                        // Sort daily plans by day_number to ensure Day 1-7 order
                        const sortedDays = [...weeklyPlanData.daily_plans].sort((a, b) => a.day_number - b.day_number);
                        
                        return (
                          <div className="weekly-calendar">
                            {sortedDays.map((day) => (
                              <div 
                                key={day.id} 
                                className={`day-card ${day.is_rest_day || (!day.exercise_items || day.exercise_items.length === 0) || !day.workout_type ? 'rest-day' : ''}`}
                              >
                                <div className="day-card-header">
                                  <div className="day-number">
                                    {day.day_of_week} - {day.workout_type && day.workout_type.trim() !== '' ? day.workout_type : 'Rest Day'}
                                  </div>
                                </div>
                                
                                <div className="day-card-body">
                                  {/* Show Rest Day message if no workout */}
                                  {(!day.exercise_items || day.exercise_items.length === 0 || !day.workout_type || day.workout_type.trim() === '') && (
                                    <div className="rest-day-message">
                                      <span className="rest-icon">😴</span>
                                      <span className="rest-text">Take a rest and recover!</span>
                                    </div>
                                  )}
                                  
                                  {day.estimated_time && day.exercise_items && day.exercise_items.length > 0 && (
                                    <div className="workout-time">
                                      <span className="time-icon">⏱️</span>
                                      <span>{day.estimated_time}</span>
                                    </div>
                                  )}
                                  
                                  {day.exercise_items && day.exercise_items.length > 0 && (
                                    <div className="exercises-list">
                                      {day.exercise_items.map((exercise) => (
                                        <label key={exercise.id} className="exercise-checkbox">
                                          <input 
                                            type="checkbox" 
                                            checked={exercise.completed}
                                            onChange={async (e) => {
                                              try {
                                                await agentAPI.updateExerciseItemCompletion(exercise.id, e.target.checked);
                                                // Reload plan to reflect changes
                                                await loadCurrentPlan();
                                              } catch (err) {
                                                console.error('Error updating exercise completion:', err);
                                              }
                                            }}
                                          />
                                          <span className="checkbox-custom"></span>
                                          <span className={`exercise-text ${exercise.completed ? 'completed' : ''}`}>
                                            {exercise.exercise_name}
                                            {exercise.sets && exercise.reps && ` - ${exercise.sets} sets x ${exercise.reps} reps`}
                                            {exercise.duration_min && !exercise.sets && ` - ${exercise.duration_min} min`}
                                          </span>
                                        </label>
                                      ))}
                                    </div>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        );
                      }
                      
                      // Fallback to parsing text content
                      const parsedDays = weeklyPlan ? parsePlanContent(weeklyPlan) : null;
                      
                      if (parsedDays) {
                        return (
                          <div className="weekly-calendar">
                            {parsedDays.map((day, index) => (
                              <div 
                                key={index} 
                                className={`day-card ${day.isRestDay || day.exercises.length === 0 ? 'rest-day' : ''}`}
                              >
                                <div className="day-card-header">
                                  <div className="day-number">
                                    {day.name} - {day.workoutType || 'Rest Day'}
                                  </div>
                                </div>
                                
                                <div className="day-card-body">
                                  
                                  {day.time && day.exercises.length > 0 && (
                                    <div className="workout-time">
                                      <span className="time-icon">⏱️</span>
                                      <span>{day.time}</span>
                                    </div>
                                  )}
                                  
                                  {day.exercises.length > 0 && (
                                    <div className="exercises-list">
                                      {day.exercises.map((exercise, exIndex) => (
                                        <label key={exIndex} className="exercise-checkbox">
                                          <input type="checkbox" />
                                          <span className="checkbox-custom"></span>
                                          <span className="exercise-text">{exercise}</span>
                                        </label>
                                      ))}
                                    </div>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        );
                      } else {
                        // Fallback to original text display
                        return (
                          <div className="plan-text">
                            {weeklyPlan.split('\n').map((line, index) => {
                              if (line.trim().match(/^Day\s+\d+/i)) {
                                return <h4 key={index} className="day-header">{line}</h4>;
                              } else if (line.trim().match(/^\d+\./)) {
                                return <p key={index} className="exercise-item">{line}</p>;
                              } else if (line.trim().startsWith('-')) {
                                return <p key={index} className="tip-item">{line}</p>;
                              } else if (line.trim() === '') {
                                return <br key={index} />;
                              } else {
                                return <p key={index} className="plan-line">{line}</p>;
                              }
                            })}
                          </div>
                        );
                      }
                    })()}
                    
                    <button 
                      onClick={handleGeneratePlan} 
                      className="regenerate-button"
                      disabled={loading}
                    >
                      🔄 Regenerate Plan
                    </button>
                  </div>
                )}
              </div>
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export default Dashboard;

