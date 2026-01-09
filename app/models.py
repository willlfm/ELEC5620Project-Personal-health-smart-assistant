from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Boolean, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from datetime import datetime


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(64), unique=True, nullable=False, index=True)
    username = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    registration_date = Column(DateTime(timezone=True), server_default=func.now())

    # Health and fitness data fields
    age = Column(Integer, nullable=True)
    height_cm = Column(Float, nullable=True)
    weight_kg = Column(Float, nullable=True)
    target_weight_kg = Column(Float, nullable=True)  # target weight for fitness goals
    fitness_level = Column(String(20), nullable=True)  # beginner, intermediate, advanced
    goal = Column(String(50), nullable=True)  # weight loss, muscle gain, endurance, general fitness
    
    # Diet preferences
    diet_type = Column(String(50), nullable=True)  # vegetarian, vegan, pescatarian, keto, paleo, mediterranean, none
    preferred_meal_type = Column(String(50), nullable=True)  # breakfast, lunch, dinner, snack, any
    allergies = Column(Text, nullable=True)  # comma-separated allergies/restrictions

class HealthRecord(Base):
    __tablename__ = "health_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    record_type = Column(String(50), nullable=False)  # e.g., "blood_pressure", "weight", "exercise"
    value = Column(String(255), nullable=True)
    unit = Column(String(20), nullable=True)
    notes = Column(Text, nullable=True)
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class DietRecord(Base):
    __tablename__ = "diet_record"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, nullable=True)

    meal_type = Column(String(50), nullable=False)
    food_item = Column(String(100), nullable=False)
    calories = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class UserPreference(Base):
    __tablename__ = "user_preference"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, nullable=True)

    goal_mode = Column(String(50), nullable=False)

    target_weight_kg = Column(Float, nullable=True)

    notes = Column(String(255), nullable=True)

    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ExerciseRecord(Base):
    __tablename__ = "exercise_record"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)

    exercise_type = Column(String(50), nullable=False)

    duration_min = Column(Float, nullable=False)


    calories_burned = Column(Float, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

class WeeklyExercisePlan(Base):
    __tablename__ = "weekly_exercise_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    
    # Plan content (optional - kept for backward compatibility and backup)
    plan_content = Column(Text, nullable=True)  # Full AI-generated plan (backup)
    
    # User profile snapshot at the time of generation
    age = Column(Integer, nullable=True)
    height_cm = Column(Float, nullable=True)
    weight_kg = Column(Float, nullable=True)
    target_weight_kg = Column(Float, nullable=True)
    fitness_level = Column(String(20), nullable=True)
    goal = Column(String(50), nullable=True)
    
    # Week start date for this plan
    week_start_date = Column(Date, nullable=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Integer, default=1)  # 1 = active, 0 = archived
    
    # Relationships
    daily_plans = relationship("DailyExercisePlan", back_populates="weekly_plan", cascade="all, delete-orphan")


class DailyExercisePlan(Base):
    __tablename__ = "daily_exercise_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    weekly_plan_id = Column(Integer, ForeignKey("weekly_exercise_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Day information
    day_of_week = Column(String(20), nullable=False)  # Monday, Tuesday, etc.
    date = Column(Date, nullable=True)  # Actual date for this day
    day_number = Column(Integer, nullable=False)  # 1-7 (Day 1, Day 2, etc.)
    
    # Workout details
    workout_type = Column(String(100), nullable=True)  # e.g., "Upper Body", "Cardio", "Rest"
    is_rest_day = Column(Boolean, default=False)
    estimated_time = Column(String(50), nullable=True)  # e.g., "45-60 minutes"
    notes = Column(Text, nullable=True)  # Additional notes for the day
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    weekly_plan = relationship("WeeklyExercisePlan", back_populates="daily_plans")
    exercise_items = relationship("ExercisePlanItem", back_populates="daily_plan", cascade="all, delete-orphan", order_by="ExercisePlanItem.order_index")


class ExercisePlanItem(Base):
    __tablename__ = "exercise_plan_items"
    
    id = Column(Integer, primary_key=True, index=True)
    daily_plan_id = Column(Integer, ForeignKey("daily_exercise_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Exercise details
    exercise_name = Column(String(200), nullable=False)
    sets = Column(Integer, nullable=True)
    reps = Column(String(50), nullable=True)  # e.g., "10-12" or "30 seconds"
    duration_min = Column(Float, nullable=True)  # Duration in minutes if applicable
    weight = Column(Float, nullable=True)  # Weight in kg if applicable
    rest_seconds = Column(Integer, nullable=True)  # Rest time between sets
    notes = Column(Text, nullable=True)  # Form cues, modifications, etc.
    
    # Completion tracking
    completed = Column(Boolean, default=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Ordering within the day
    order_index = Column(Integer, nullable=False, default=0)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    daily_plan = relationship("DailyExercisePlan", back_populates="exercise_items")
