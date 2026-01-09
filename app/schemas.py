from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime, date
from typing import Optional, List, Union

# User schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    user_id: Optional[str] = None  # Optional, will be auto-generated if not provided
    # Optional health and fitness data
    age: Optional[int] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    target_weight_kg: Optional[float] = None  # target weight for fitness goals
    fitness_level: Optional[str] = None  # beginner, intermediate, advanced
    goal: Optional[str] = None  # weight loss, muscle gain, endurance, general fitness
    # Optional diet preferences
    diet_type: Optional[str] = None  # vegetarian, vegan, pescatarian, keto, paleo, mediterranean, none
    preferred_meal_type: Optional[str] = None  # breakfast, lunch, dinner, snack, any
    allergies: Optional[str] = None  # comma-separated allergies/restrictions

class User(BaseModel):
    id: int
    user_id: str
    username: str
    email: EmailStr
    registration_date: datetime
    # Health and fitness data
    age: Optional[int] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    target_weight_kg: Optional[float] = None
    fitness_level: Optional[str] = None
    goal: Optional[str] = None
    # Diet preferences
    diet_type: Optional[str] = None
    preferred_meal_type: Optional[str] = None
    allergies: Optional[str] = None
    
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    age: Optional[int] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    target_weight_kg: Optional[float] = None
    fitness_level: Optional[str] = None
    goal: Optional[str] = None
    # Diet preferences
    diet_type: Optional[str] = None
    preferred_meal_type: Optional[str] = None
    allergies: Optional[str] = None

# Health Record schemas
class HealthRecordBase(BaseModel):
    record_type: str
    value: Optional[str] = None
    unit: Optional[str] = None
    notes: Optional[str] = None

class HealthRecordCreate(HealthRecordBase):
    user_id: int
    recorded_at: Optional[datetime] = None

class HealthRecordUpdate(BaseModel):
    record_type: Optional[str] = None
    value: Optional[str] = None
    unit: Optional[str] = None
    notes: Optional[str] = None
    recorded_at: Optional[datetime] = None

class PreferenceSetRequest(BaseModel):
    goal_mode: str = Field(..., description="Training mode: weight_loss / muscle_gain / general_fitness")
    target_weight_kg: Optional[float] = Field(None, description="Target body weight in kg if applicable")
    notes: Optional[str] = Field(None, description="Additional preference notes")

class PreferenceResponse(BaseModel):
    goal_mode: str
    target_weight_kg: Optional[float]
    notes: Optional[str]
    updated_at: str

class HealthRecord(HealthRecordBase):
    id: int
    user_id: int
    recorded_at: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True

# Token schemas
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

    
class DietRecordCreate(BaseModel):
    meal_type: str = Field(..., description="Meal category, e.g. breakfast / lunch / dinner / snack")
    food_item: str = Field(..., description="What you ate, e.g. Oatmeal")
    calories: float = Field(..., ge=0, description="Calories for this item, e.g. 300")

class ExerciseRecordCreate(BaseModel):
    exercise_type: str = Field(..., description="Type of exercise, e.g. Running, Cycling, Yoga")
    duration_min: float = Field(..., ge=0, description="Duration in minutes")
    calories_burned: float = Field(..., ge=0, description="Calories burned")

class ExerciseRecordResponse(BaseModel):
    exercise_type: str
    duration_min: float
    calories_burned: float
    created_at: str

# Exercise Plan Item Schema
class ExercisePlanItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    daily_plan_id: int
    exercise_name: str
    sets: Optional[int] = None
    reps: Optional[str] = None
    duration_min: Optional[float] = None
    weight: Optional[float] = None
    rest_seconds: Optional[int] = None
    notes: Optional[str] = None
    completed: bool
    completed_at: Optional[datetime] = None
    order_index: int
    created_at: datetime


# Daily Exercise Plan Schema
class DailyExercisePlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)
    
    id: int
    weekly_plan_id: int
    day_of_week: str
    date: Optional[date] = None
    day_number: int
    workout_type: Optional[str] = None
    is_rest_day: bool
    estimated_time: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    exercise_items: List[ExercisePlanItemResponse] = []


# Weekly Exercise Plan Schema
class WeeklyExercisePlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, arbitrary_types_allowed=True)
    
    id: int
    user_id: int
    plan_content: Optional[str] = None  # Optional now, kept for backward compatibility
    age: Optional[int] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    target_weight_kg: Optional[float] = None
    fitness_level: Optional[str] = None
    goal: Optional[str] = None
    week_start_date: Optional[date] = None
    created_at: datetime
    is_active: int
    daily_plans: List[DailyExercisePlanResponse] = []  # Structured daily plans


# For updating exercise item completion status
class ExercisePlanItemUpdate(BaseModel):
    completed: bool
