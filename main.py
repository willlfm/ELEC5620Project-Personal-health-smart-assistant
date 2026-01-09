"""
Unified startup entry - integrates AI Agent and user authentication features
"""
from fastapi import FastAPI, Depends, HTTPException, status, Form, Header
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, List
import os
import re
from pathlib import Path
from contextlib import asynccontextmanager
from datetime import date, timedelta, datetime
from jose import JWTError, jwt
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import create_engine, text, inspect

from sqlalchemy import create_engine, text
from app.routers import diet_records
from app.routers import preferences
from app.routers import exercise_records
# Import database and models
from app.database import engine, get_db
from app import models, schemas
from app.hashing import Hash, create_access_token
from app.auth import get_current_user, get_current_user_optional

# Import agents
from agent.dietAgent import get_agent as get_diet_agent
from agent.exerciseAgent import get_exercise_agent
from agent.chatAgent import get_agent

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler to initialize agents and database on startup.
    """
    print("\n" + "=" * 70)
    print("Starting AI Health & Fitness Agent API...")
    print("=" * 70)
    
    # Step 1: Database initialization
    print("\n[1/4] Initializing database...")
    try:
        db_url = os.getenv("DATABASE_URL", "mysql+pymysql://root:YOUR_PASSWORD@127.0.0.1:3306/health_assistant_db?charset=utf8mb4")
        if "mysql" in db_url:
            parts = db_url.split("/")
            base_url = "/".join(parts[:-1])
            db_name = parts[-1].split("?")[0] if "?" in parts[-1] else parts[-1]
            
            temp_engine = create_engine(base_url, pool_pre_ping=True)
            
            with temp_engine.connect() as conn:
                conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
                conn.commit()
                print(f"    [OK] Database '{db_name}' ready")
    except Exception as e:
        print(f"    [WARNING] Database warning: {e}")
        print("    Please check your MySQL connection")
    
    # Step 2: Create tables
    print("\n[2/4] Creating database tables...")
    try:
        models.Base.metadata.create_all(bind=engine)
        print("    [OK] Database tables created")

        # Step 2.5: Migrate existing tables (add new columns if needed)
        print("\n[2.5/4] Checking for schema migrations...")
        try:
            inspector = inspect(engine)
            if 'users' in inspector.get_table_names():
                columns = [col['name'] for col in inspector.get_columns('users')]

                # Columns that should exist (MySQL syntax)
                required_columns = {
                    'age': 'INTEGER NULL',
                    'height_cm': 'FLOAT NULL',
                    'weight_kg': 'FLOAT NULL',
                    'target_weight_kg': 'FLOAT NULL',
                    'fitness_level': 'VARCHAR(20) NULL',
                    'goal': 'VARCHAR(50) NULL',
                    # Diet preferences
                    'diet_type': 'VARCHAR(50) NULL',
                    'preferred_meal_type': 'VARCHAR(50) NULL',
                    'allergies': 'TEXT NULL',
                }

                added_columns = []
                with engine.connect() as conn:
                    for col_name, col_definition in required_columns.items():
                        if col_name not in columns:
                            try:
                                alter_sql = f"ALTER TABLE users ADD COLUMN {col_name} {col_definition}"
                                conn.execute(text(alter_sql))
                                conn.commit()
                                added_columns.append(col_name)
                            except Exception as e:
                                print(f"    [WARNING] Could not add column {col_name}: {e}")

                if added_columns:
                    print(f"    [OK] Added columns: {', '.join(added_columns)}")
                else:
                    print("    [OK] Database schema is up to date")
            else:
                print("    [OK] Tables will be created on first use")
                
            # Migrate weekly_exercise_plans table
            if 'weekly_exercise_plans' in inspector.get_table_names():
                plan_columns = [col['name'] for col in inspector.get_columns('weekly_exercise_plans')]
                
                required_plan_columns = {
                    'week_start_date': 'DATE NULL',
                }
                
                added_plan_columns = []
                with engine.connect() as conn:
                    for col_name, col_definition in required_plan_columns.items():
                        if col_name not in plan_columns:
                            try:
                                alter_sql = f"ALTER TABLE weekly_exercise_plans ADD COLUMN {col_name} {col_definition}"
                                conn.execute(text(alter_sql))
                                conn.commit()
                                added_plan_columns.append(col_name)
                            except Exception as e:
                                print(f"    [WARNING] Could not add column {col_name} to weekly_exercise_plans: {e}")
                
                if added_plan_columns:
                    print(f"    [OK] Added columns to weekly_exercise_plans: {', '.join(added_plan_columns)}")
        except Exception as e:
            print(f"    [WARNING] Migration check warning: {e}")

    except Exception as e:
        print(f"    [WARNING] Table creation warning: {e}")
    
    # Step 3: Initialize agents (this takes the longest time)
    print("\n[3/4] Initializing AI agents...")
    print("    This may take 30-60 seconds for first-time setup...")
    
    try:
        print("    • Loading Diet Agent...")
        diet_agent = get_diet_agent()
        print("    [OK] Diet Agent ready")
        
        print("    • Loading Exercise Agent...")
        exercise_agent = get_exercise_agent()
        print("    [OK] Exercise Agent ready")

        print("    • Loading Chat Agent with tool support...")
        chat_agent = get_agent()
        print("    [OK] Chat Agent ready")
    except Exception as e:
        print(f"    [WARNING] Agent initialization warning: {e}")
        print("    Please check your OPENAI_API_KEY")

    # Step 4: Final setup
    print("\n[4/4] Finalizing setup...")
    print("    [OK] All systems ready")

    print("=" * 70)
    print("Server is ready to accept requests at http://127.0.0.1:8000")
    print("=" * 70 + "\n")

    yield

    # Cleanup (if needed)
    print("\n[Shutdown] Shutting down agents...")


# Create FastAPI app
app = FastAPI(
    title="AI Health & Fitness Agent API",
    description="A comprehensive health assistant with AI-powered diet and exercise recommendations",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(diet_records.router)
app.include_router(preferences.router)
app.include_router(exercise_records.router)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Mount static files
static_path = Path(__file__).parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# OAuth2 password flow
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

# Request models

class DietQuery(BaseModel):
    query: str

class ExerciseQuery(BaseModel):
    query: str
    user_data: Optional[Dict] = None

class ChatQuery(BaseModel):
    """
    Simplified chat query model - frontend only needs to send query and user_id
    Backend will automatically fetch user profile from database
    """
    query: Optional[str] = None
    message: Optional[str] = None  # Support alternative naming
    user_id: Optional[str] = None  # Optional: if provided, will use this instead of JWT token

# Response models
class AgentResponse(BaseModel):
    response: str
    agent_type: str


# ==================== BASIC ROUTES ====================

@app.get("/")
def read_root():
    """Serve the HTML interface or API info"""
    html_file = Path(__file__).parent / "static" / "index.html"
    if html_file.exists():
        return FileResponse(html_file)
    return {
        "message": "AI Health & Fitness Agent API",
        "version": "1.0.0",
        "endpoints": {
            "diet": "/api/diet",
            "exercise": "/api/exercise",
            "chat": "/api/chat",
            "register": "/register",
            "login": "/login",
            "health": "/health"
        }
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "version": "1.0.0"}


# ==================== AI AGENT ROUTES ====================

@app.post("/api/diet", response_model=AgentResponse)
async def diet_consultation(query: DietQuery):
    """
    Diet consultation endpoint using DietAgent

    Example request:
    {
        "query": "Give me a healthy breakfast recipe with eggs"
    }
    """
    try:
        diet_agent = get_diet_agent()
        response = diet_agent.run(query.query)

        return AgentResponse(
            response=response,
            agent_type="diet"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing diet query: {str(e)}")

@app.post("/api/exercise", response_model=AgentResponse)
async def exercise_consultation(
    query: ExerciseQuery,
    current_user: Optional[models.User] = Depends(get_current_user_optional)
):
    """
    Exercise consultation endpoint using ExerciseAgent

    If user is authenticated (JWT token provided), user data will be automatically
    loaded from database. Otherwise, user_data can be provided in the request.

    Example request (authenticated):
    Headers: Authorization: Bearer <token>
    {
        "query": "Create a workout plan for me"
    }

    Example request (unauthenticated):
    {
        "query": "Create a workout plan for me",
        "user_data": {
            "age": 28,
            "height_cm": 175,
            "weight_kg": 75,
            "fitness_level": "intermediate",
            "goal": "muscle gain"
        }
    }
    """
    try:
        exercise_agent = get_exercise_agent()

        # Use database user data if authenticated, otherwise use provided user_data
        user_data = None
        if current_user:
            # Build user_data from database if user has health data
            if any([current_user.age, current_user.height_cm, current_user.weight_kg]):
                user_data = {
                    "age": current_user.age,
                    "height_cm": current_user.height_cm,
                    "weight_kg": current_user.weight_kg,
                    "fitness_level": current_user.fitness_level or "beginner",
                    "goal": current_user.goal or "general fitness"
                }

        # Override with provided user_data if exists (for unauthenticated or custom data)
        if query.user_data:
            user_data = query.user_data

        response = exercise_agent.run(query.query, user_data)

        return AgentResponse(
            response=response,
            agent_type="exercise"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing exercise query: {str(e)}")


@app.post("/api/chat", response_model=AgentResponse)
async def unified_chat(
    query: ChatQuery,
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(get_current_user_optional)
):
    """
    Unified chat endpoint with intelligent tool usage.

    Frontend only needs to send query (and optionally user_id). Backend will:
    1. Use JWT token to identify user (if authenticated)
    2. Or use provided user_id to look up user
    3. Automatically fetch user profile from database using tools
    4. Agent will call appropriate tools based on query

    The agent automatically uses tools to retrieve:
    - User profile (age, height, weight, fitness level, goals)
    - Exercise history
    - Diet/meal records
    - Fitness preferences

    Example request (authenticated with JWT):
    Headers: Authorization: Bearer <token>
    {
        "query": "Create a workout plan for me"
    }

    Example request (with user_id):
    {
        "query": "Show me my exercise history",
        "user_id": "user_abc123"
    }

    Example request (unauthenticated):
    {
        "query": "What are some good exercises for beginners?"
    }

    The agent will automatically determine when to use tools based on the query.
    """
    try:
        # Support both 'query' and 'message' field names
        user_query = query.query or query.message

        if not user_query:
            raise HTTPException(
                status_code=400,
                detail="Please provide 'query' or 'message' field"
            )

        print(f"\n[API /api/chat] ==================== NEW REQUEST ====================")
        print(f"[API /api/chat] Received query: {user_query}")
        print(f"[API /api/chat] JWT authenticated: {current_user is not None}")
        print(f"[API /api/chat] user_id provided: {query.user_id}")

        # Determine which user to use
        target_user = None
        target_user_id = None

        # Priority 1: Use JWT authenticated user
        if current_user:
            target_user = current_user
            target_user_id = current_user.id
            print(f"[API /api/chat] Using JWT authenticated user (id={target_user_id})")

        # Priority 2: Use provided user_id
        elif query.user_id:
            try:
                target_user = db.query(models.User).filter(
                    models.User.user_id == query.user_id
                ).first()

                if target_user:
                    target_user_id = target_user.id
                    print(f"[API /api/chat] Found user by user_id (id={target_user_id})")
                else:
                    print(f"[API /api/chat] User with user_id={query.user_id} not found")
            except Exception as e:
                print(f"[API /api/chat] Error looking up user: {e}")

        # Get the agent
        agent = get_agent()

        # Pass db and user_id if user is identified
        if target_user_id:
            print(f"[API /api/chat] Calling agent WITH user context (user_id={target_user_id})")
            response = agent.run(
                query=user_query,
                db=db,
                id=target_user_id
            )
        else:
            print("[API /api/chat] Calling agent WITHOUT user context (general mode)")
            response = agent.run(query=user_query)

        print(f"[API /api/chat] Response generated successfully")
        print(f"[API /api/chat] ==================== REQUEST COMPLETE ====================\n")

        return AgentResponse(
            response=response,
            agent_type="chat_with_tools"
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"[API ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error in chat: {str(e)}"
        )


# ==================== USER AUTHENTICATION ROUTES ====================

@app.post("/register", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
async def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.

    Args:
        user: User registration data
        db: Database session

    Returns:
        schemas.User: The newly created user data

    Raises:
        HTTPException: If user with email already exists
    """
    try:
        # Check if user with the same email already exists
        existing_user = db.query(models.User).filter(models.User.email == user.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )

        # Generate user_id if not provided or empty
        if user.user_id and user.user_id.strip():
            final_user_id = user.user_id.strip()
        else:
            import uuid
            final_user_id = f"user_{uuid.uuid4().hex[:12]}"

        # Check if generated user_id already exists (unlikely but possible)
        existing_user_id = db.query(models.User).filter(models.User.user_id == final_user_id).first()
        if existing_user_id:
            import uuid
            final_user_id = f"user_{uuid.uuid4().hex[:12]}"

        # Hash the password using our Hash utility
        hashed_password = Hash.bcrypt(user.password)

        # Normalize fitness_level to lowercase
        fitness_level = user.fitness_level.lower() if user.fitness_level else None

        # Normalize goal: convert to lowercase and replace spaces with underscores
        # Map common variations
        goal = user.goal.lower().strip() if user.goal else None
        if goal:
            goal = goal.replace(" ", "_")
            # Map common goal variations
            goal_mapping = {
                "general_fitness": "general_fitness",
                "general": "general_fitness",
                "weight_loss": "weight_loss",
                "muscle_gain": "muscle_gain",
                "muscle_building": "muscle_gain",
                "endurance": "endurance",
            }
            goal = goal_mapping.get(goal, goal)

        # Create new User model instance
        new_user = models.User(
            user_id=final_user_id,
            username=user.username,
            email=user.email,
            password_hash=hashed_password,
            age=user.age,
            height_cm=user.height_cm,
            weight_kg=user.weight_kg,
            fitness_level=fitness_level,
            goal=goal
        )

        # Add, commit, and refresh the new user to the database
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        # Return the newly created user data using the User schema
        return new_user

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating user: {str(e)}"
        )

@app.post("/login")
async def login_user(
    email: str = Form(..., description="User's email address"),
    password: str = Form(..., description="User's password"),
    db: Session = Depends(get_db)
):
    """
    Login a user with email and password.

    Args:
        email: The email address of the user
        password: The plain text password
        db: Database session

    Returns:
        dict: JWT token if login is successful

    Raises:
        HTTPException: If user not found or password is incorrect
    """
    # Find the user in the database by their email
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Verify the provided password using our Hash utility
    if not Hash.verify(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password"
        )

    # Issue JWT access token (valid 60 minutes by default)
    access_token = create_access_token({"sub": str(user.id), "email": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/me", response_model=schemas.User)
async def read_current_user(current_user: models.User = Depends(get_current_user)):
    """Get current user information"""
    return current_user

@app.put("/me", response_model=schemas.User)
async def update_current_user(
    user_update: schemas.UserUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update current user information.
    
    Args:
        user_update: User data to update
        current_user: The authenticated user
        db: Database session
        
    Returns:
        Updated user information
    """
    # Update fields if provided
    if user_update.username is not None:
        # Check if username is already taken by another user
        existing = db.query(models.User).filter(
            models.User.username == user_update.username,
            models.User.id != current_user.id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        current_user.username = user_update.username
    
    if user_update.email is not None:
        # Check if email is already taken by another user
        existing = db.query(models.User).filter(
            models.User.email == user_update.email,
            models.User.id != current_user.id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already taken"
            )
        current_user.email = user_update.email
    
    if user_update.age is not None:
        current_user.age = user_update.age
    
    if user_update.height_cm is not None:
        current_user.height_cm = user_update.height_cm
    
    if user_update.weight_kg is not None:
        current_user.weight_kg = user_update.weight_kg
    
    if user_update.target_weight_kg is not None:
        current_user.target_weight_kg = user_update.target_weight_kg
    
    if user_update.fitness_level is not None:
        current_user.fitness_level = user_update.fitness_level
    
    if user_update.goal is not None:
        current_user.goal = user_update.goal
    
    if user_update.diet_type is not None:
        current_user.diet_type = user_update.diet_type
    
    if user_update.preferred_meal_type is not None:
        current_user.preferred_meal_type = user_update.preferred_meal_type
    
    if user_update.allergies is not None:
        current_user.allergies = user_update.allergies
    
    db.commit()
    db.refresh(current_user)
    
    return current_user


@app.post("/api/chat", response_model=AgentResponse)
async def unified_chat(request: Dict):
    try:
        # Support both naming conventions
        query = request.get("query") or request.get("message")
        user_data = request.get("user_data") or request.get("context")

        agent = get_agent()
        response = agent.run(query, user_data)
        return AgentResponse(response=response, agent_type="unified")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in chat: {str(e)}")

def parse_plan_content(plan_text: str) -> List[Dict]:
    """
    Parse AI-generated plan text into structured daily plans.
    Returns a list of daily plan dictionaries.
    """
    days = []
    # Match "Day 1" at start of line
    day_pattern = re.compile(r'^Day\s+(\d+)\s*$', re.MULTILINE | re.IGNORECASE)
    
    # Find all day matches with their positions
    matches = list(day_pattern.finditer(plan_text))
    
    if not matches:
        return days
    
    for i, match in enumerate(matches):
        day_num = int(match.group(1))
        day_name = f"Day {day_num}"
        
        # Get content until next day or end
        start_pos = match.end()
        end_pos = matches[i + 1].start() if i + 1 < len(matches) else len(plan_text)
        day_content = plan_text[start_pos:end_pos]
        
        # Check if rest day
        is_rest_day = 'rest day' in day_content.lower()
        
        # Parse workout type from "- Workout type: ..." line
        workout_type = None
        workout_type_match = re.search(r'-\s*Workout\s+type:\s*([^\n]+)', day_content, re.IGNORECASE)
        if workout_type_match:
            workout_type = workout_type_match.group(1).strip()
        
        if is_rest_day:
            workout_type = 'Rest Day'
        
        # Parse estimated time (with or without dash)
        estimated_time = None
        time_match = re.search(r'(?:-\s*)?Estimated\s+time\s+commitment:\s*([^\n]+)', day_content, re.IGNORECASE)
        if time_match:
            estimated_time = time_match.group(1).strip()
        
        # Parse exercises
        exercises = []
        
        # Skip parsing exercises for rest days
        if is_rest_day:
            exercises = []
        else:
            # Match numbered exercise lines (e.g., "2. Squats: 3 sets of 12 reps")
            exercise_lines = re.findall(r'^\d+\.\s+([^\n]+)$', day_content, re.MULTILINE)
            
            # Filter out non-exercise lines (warm-up, cool-down, special sections)
            filtered_exercises = []
            for ex_text in exercise_lines:
                ex_text = ex_text.strip()
                
                # Skip warm-up, cool-down, and special sections
                if any(keyword in ex_text.lower() for keyword in [
                    'warm-up', 'cool-down', 'warm up', 'cool down',
                    'progressive difficulty', 'recommendations', 'this 7-day'
                ]):
                    continue
                
                if len(ex_text) >= 3:
                    filtered_exercises.append(ex_text)
            
            for idx, ex_text in enumerate(filtered_exercises):
                # Try to extract sets, reps, duration
                sets = None
                reps = None
                duration_min = None
                weight = None
                rest_seconds = None
                
                # Pattern: "Exercise Name - 3 sets of 10-12 reps"
                sets_reps_match = re.search(r'(\d+)\s*sets?\s*(?:of|x)\s*(\d+(?:-\d+)?)\s*reps?', ex_text, re.IGNORECASE)
                if sets_reps_match:
                    sets = int(sets_reps_match.group(1))
                    reps = sets_reps_match.group(2)
                
                # Pattern: "20 minutes" or "30 seconds"
                duration_match = re.search(r'(\d+(?:\.\d+)?)\s*(min|minutes?|sec|seconds?)', ex_text, re.IGNORECASE)
                if duration_match:
                    val = float(duration_match.group(1))
                    unit = duration_match.group(2).lower()
                    if 'sec' in unit:
                        duration_min = val / 60  # Convert to minutes
                    else:
                        duration_min = val
                
                # Extract exercise name (before dash or dash+space)
                exercise_name = re.split(r'\s*-\s*', ex_text)[0].strip()
                # Remove any trailing punctuation
                exercise_name = re.sub(r'[,\.]$', '', exercise_name)
                
                if exercise_name:
                    exercises.append({
                        'exercise_name': exercise_name,
                        'sets': sets,
                        'reps': reps,
                        'duration_min': duration_min,
                        'weight': weight,
                        'rest_seconds': rest_seconds,
                        'order_index': idx
                    })
        
        days.append({
            'day_name': day_name,
            'day_number': day_num,
            'workout_type': workout_type or ('Rest' if is_rest_day else 'Workout'),
            'is_rest_day': is_rest_day,
            'estimated_time': estimated_time,
            'exercises': exercises
        })
    
    return days


@app.post("/api/generate-weekly-plan")
async def generate_weekly_plan(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate a 7-day exercise plan based on user's profile and preferences.
    Saves the plan to the database in structured format and returns it.
    """
    try:
        # Prepare user data for the exercise agent
        user_data = {
            "age": current_user.age,
            "height_cm": current_user.height_cm,
            "weight_kg": current_user.weight_kg,
            "target_weight_kg": current_user.target_weight_kg,
            "fitness_level": current_user.fitness_level,
            "goal": current_user.goal,
        }
        
        # Create detailed query for 7-day plan with STRICT format requirements
        query = f"""Create a comprehensive 7-day exercise plan for me.

My Profile:
- Age: {user_data['age']} years
- Height: {user_data['height_cm']} cm
- Current Weight: {user_data['weight_kg']} kg
- Target Weight: {user_data['target_weight_kg']} kg
- Fitness Level: {user_data['fitness_level']}
- Goal: {user_data['goal']}

IMPORTANT: You MUST follow this EXACT format for each day:

Day 1
- Workout type: [Type Name]
1. Warm-up: [description with duration]
2. [Exercise Name]: [X sets of Y reps] or [X minutes]
3. [Exercise Name]: [X sets of Y reps] or [X minutes]
4. [Exercise Name]: [X sets of Y reps] or [X minutes]
5. Cool-down: [description with duration]
Estimated time commitment: [X minutes]

Day 2
- Workout type: [Type Name]
...

For Rest Days use this format:
Day X
- Workout type: Rest

Requirements:
1. Use numbered list (1., 2., 3., etc.) for ALL items including warm-up and cool-down
2. Always include "Warm-up" as item 1 and "Cool-down" as the last item
3. Write exercise details after colon (e.g., "Squats: 3 sets of 12 reps")
4. Include "Estimated time commitment" at the end of each workout day
5. Provide 7 days total (Day 1 through Day 7)
6. Include appropriate rest days

Generate the plan now:"""
        
        # Generate plan directly with LLM (faster than using agent for simple text generation)
        # Lower temperature for more consistent formatting
        from langchain_openai import ChatOpenAI
        llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.3)
        plan_content = llm.invoke(query).content
        
        print(f"\n[DEBUG] AI Generated Plan Content:")
        print(f"{'='*80}")
        print(plan_content)
        print(f"{'='*80}\n")
        
        # Archive old active plans (set is_active = 0)
        db.query(models.WeeklyExercisePlan).filter(
            models.WeeklyExercisePlan.user_id == current_user.id,
            models.WeeklyExercisePlan.is_active == 1
        ).update({"is_active": 0})
        
        # Calculate week start date (next Monday or today if Monday)
        today = date.today()
        days_until_monday = (today.weekday() - 0) % 7
        week_start_date = today - timedelta(days=days_until_monday)
        
        # Save new plan to database
        # Check if week_start_date column exists in the table
        try:
            inspector = inspect(engine)
            if 'weekly_exercise_plans' in inspector.get_table_names():
                plan_columns = [col['name'] for col in inspector.get_columns('weekly_exercise_plans')]
                has_week_start_date = 'week_start_date' in plan_columns
            else:
                has_week_start_date = False
        except:
            has_week_start_date = False
        
        new_plan = models.WeeklyExercisePlan(
            user_id=current_user.id,
            plan_content=plan_content,  # Keep as backup
            age=current_user.age,
            height_cm=current_user.height_cm,
            weight_kg=current_user.weight_kg,
            target_weight_kg=current_user.target_weight_kg,
            fitness_level=current_user.fitness_level,
            goal=current_user.goal,
            week_start_date=week_start_date if has_week_start_date else None,
            is_active=1
        )
        
        db.add(new_plan)
        db.flush()  # Flush to get the ID
        
        # Parse plan content and create structured daily plans
        parsed_days = parse_plan_content(plan_content)
        
        print(f"[DEBUG] Parsed days count: {len(parsed_days)}")
        if parsed_days:
            for day in parsed_days:
                print(f"  - {day['day_name']}: {day['workout_type']} ({len(day['exercises'])} exercises)")
        
        # If parsing fails, create empty structure but keep plan_content
        if not parsed_days:
            print(f"[WARNING] Could not parse plan content, creating default structure")
            print(f"[WARNING] Plan content preview: {plan_content[:500]}...")
            parsed_days = [
                {'day_name': f'Day {i+1}', 'day_number': i+1, 'workout_type': 'TBD', 'is_rest_day': False, 
                 'estimated_time': None, 'exercises': []}
                for i in range(7)
            ]
        
        # Create daily plans and exercise items
        for day_data in parsed_days:
            # Calculate date for this day
            day_date = week_start_date + timedelta(days=day_data['day_number'] - 1)
            
            daily_plan = models.DailyExercisePlan(
                weekly_plan_id=new_plan.id,
                day_of_week=day_data['day_name'],
                date=day_date,
                day_number=day_data['day_number'],
                workout_type=day_data.get('workout_type'),
                is_rest_day=day_data.get('is_rest_day', False),
                estimated_time=day_data.get('estimated_time')
            )
            
            db.add(daily_plan)
            db.flush()  # Flush to get the ID
            
            # Add exercise items
            for ex_data in day_data.get('exercises', []):
                exercise_item = models.ExercisePlanItem(
                    daily_plan_id=daily_plan.id,
                    exercise_name=ex_data.get('exercise_name', 'Exercise'),
                    sets=ex_data.get('sets'),
                    reps=ex_data.get('reps'),
                    duration_min=ex_data.get('duration_min'),
                    weight=ex_data.get('weight'),
                    rest_seconds=ex_data.get('rest_seconds'),
                    order_index=ex_data.get('order_index', 0),
                    completed=False
                )
                db.add(exercise_item)
        
        db.commit()
        db.refresh(new_plan)
        
        # Convert to dict manually to handle date serialization
        return {
            "id": new_plan.id,
            "user_id": new_plan.user_id,
            "plan_content": new_plan.plan_content,
            "age": new_plan.age,
            "height_cm": new_plan.height_cm,
            "weight_kg": new_plan.weight_kg,
            "target_weight_kg": new_plan.target_weight_kg,
            "fitness_level": new_plan.fitness_level,
            "goal": new_plan.goal,
            "week_start_date": new_plan.week_start_date.isoformat() if new_plan.week_start_date else None,
            "created_at": new_plan.created_at.isoformat(),
            "is_active": new_plan.is_active,
            "daily_plans": [
                {
                    "id": day.id,
                    "weekly_plan_id": day.weekly_plan_id,
                    "day_of_week": day.day_of_week,
                    "date": day.date.isoformat() if day.date else None,
                    "day_number": day.day_number,
                    "workout_type": day.workout_type,
                    "is_rest_day": day.is_rest_day,
                    "estimated_time": day.estimated_time,
                    "notes": day.notes,
                    "created_at": day.created_at.isoformat(),
                    "exercise_items": [
                        {
                            "id": item.id,
                            "daily_plan_id": item.daily_plan_id,
                            "exercise_name": item.exercise_name,
                            "sets": item.sets,
                            "reps": item.reps,
                            "duration_min": item.duration_min,
                            "weight": item.weight,
                            "rest_seconds": item.rest_seconds,
                            "notes": item.notes,
                            "completed": item.completed,
                            "completed_at": item.completed_at.isoformat() if item.completed_at else None,
                            "order_index": item.order_index,
                            "created_at": item.created_at.isoformat()
                        }
                        for item in day.exercise_items
                    ]
                }
                for day in sorted(new_plan.daily_plans, key=lambda d: d.day_number)
            ]
        }
        
    except Exception as e:
        db.rollback()
        import traceback
        traceback.print_exc()
        
        # Provide clearer error messages
        error_msg = str(e)
        if 'Table' in error_msg and 'does not exist' in error_msg:
            detail = "Database tables not found. Please run database migrations. The new tables (daily_exercise_plans, exercise_plan_items) need to be created."
        elif 'relation' in error_msg.lower() or 'table' in error_msg.lower():
            detail = f"Database error: {error_msg}. Please ensure all database tables are created."
        else:
            detail = f"Error generating exercise plan: {error_msg}"
        
        raise HTTPException(
            status_code=500,
            detail=detail
        )

@app.get("/api/weekly-plan/current")
async def get_current_weekly_plan(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get the user's current active weekly exercise plan with all daily plans and exercise items.
    """
    plan = db.query(models.WeeklyExercisePlan).options(
        joinedload(models.WeeklyExercisePlan.daily_plans).joinedload(models.DailyExercisePlan.exercise_items)
    ).filter(
        models.WeeklyExercisePlan.user_id == current_user.id,
        models.WeeklyExercisePlan.is_active == 1
    ).order_by(models.WeeklyExercisePlan.created_at.desc()).first()
    
    if not plan:
        raise HTTPException(
            status_code=404,
            detail="No active exercise plan found. Generate a new plan first."
        )
    
    # Convert to dict manually to handle date serialization
    return {
        "id": plan.id,
        "user_id": plan.user_id,
        "plan_content": plan.plan_content,
        "age": plan.age,
        "height_cm": plan.height_cm,
        "weight_kg": plan.weight_kg,
        "target_weight_kg": plan.target_weight_kg,
        "fitness_level": plan.fitness_level,
        "goal": plan.goal,
        "week_start_date": plan.week_start_date.isoformat() if plan.week_start_date else None,
        "created_at": plan.created_at.isoformat(),
        "is_active": plan.is_active,
        "daily_plans": [
            {
                "id": day.id,
                "weekly_plan_id": day.weekly_plan_id,
                "day_of_week": day.day_of_week,
                "date": day.date.isoformat() if day.date else None,
                "day_number": day.day_number,
                "workout_type": day.workout_type,
                "is_rest_day": day.is_rest_day,
                "estimated_time": day.estimated_time,
                "notes": day.notes,
                "created_at": day.created_at.isoformat(),
                "exercise_items": [
                    {
                        "id": item.id,
                        "daily_plan_id": item.daily_plan_id,
                        "exercise_name": item.exercise_name,
                        "sets": item.sets,
                        "reps": item.reps,
                        "duration_min": item.duration_min,
                        "weight": item.weight,
                        "rest_seconds": item.rest_seconds,
                        "notes": item.notes,
                        "completed": item.completed,
                        "completed_at": item.completed_at.isoformat() if item.completed_at else None,
                        "order_index": item.order_index,
                        "created_at": item.created_at.isoformat()
                    }
                    for item in day.exercise_items
                ]
            }
            for day in sorted(plan.daily_plans, key=lambda d: d.day_number)
        ]
    }

@app.get("/api/weekly-plan/history")
async def get_weekly_plan_history(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 10
):
    """
    Get the user's exercise plan history.
    """
    plans = db.query(models.WeeklyExercisePlan).filter(
        models.WeeklyExercisePlan.user_id == current_user.id
    ).order_by(models.WeeklyExercisePlan.created_at.desc()).limit(limit).all()
    
    return {
        "total": len(plans),
        "plans": [
            {
                "id": plan.id,
                "created_at": plan.created_at.isoformat(),
                "is_active": plan.is_active,
                "fitness_level": plan.fitness_level,
                "goal": plan.goal,
                "preview": (plan.plan_content[:200] + "..." if plan.plan_content and len(plan.plan_content) > 200 else plan.plan_content) if plan.plan_content else "No preview available"
            }
            for plan in plans
        ]
    }

@app.get("/api/weekly-plan/{plan_id}", response_model=schemas.WeeklyExercisePlanResponse)
async def get_weekly_plan_by_id(
    plan_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific weekly exercise plan by ID with all daily plans and exercise items.
    """
    plan = db.query(models.WeeklyExercisePlan).options(
        joinedload(models.WeeklyExercisePlan.daily_plans).joinedload(models.DailyExercisePlan.exercise_items)
    ).filter(
        models.WeeklyExercisePlan.id == plan_id,
        models.WeeklyExercisePlan.user_id == current_user.id
    ).first()
    
    if not plan:
        raise HTTPException(
            status_code=404,
            detail="Exercise plan not found"
        )
    
    return plan


@app.patch("/api/exercise-item/{item_id}/complete", response_model=schemas.ExercisePlanItemResponse)
async def update_exercise_item_completion(
    item_id: int,
    update_data: schemas.ExercisePlanItemUpdate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update the completion status of an exercise plan item.
    """
    # Get the exercise item and verify it belongs to the user
    exercise_item = db.query(models.ExercisePlanItem).join(
        models.DailyExercisePlan
    ).join(
        models.WeeklyExercisePlan
    ).filter(
        models.ExercisePlanItem.id == item_id,
        models.WeeklyExercisePlan.user_id == current_user.id
    ).first()
    
    if not exercise_item:
        raise HTTPException(
            status_code=404,
            detail="Exercise item not found"
        )
    
    # Update completion status
    exercise_item.completed = update_data.completed
    if update_data.completed:
        exercise_item.completed_at = datetime.now()
    else:
        exercise_item.completed_at = None
    
    db.commit()
    db.refresh(exercise_item)
    
    return exercise_item



# ==================== STARTUP CONFIGURATION ====================

if __name__ == "__main__":
    import uvicorn
    from dotenv import load_dotenv

    # Load environment variables
    load_dotenv()

    # Get configuration from environment variables
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("ENVIRONMENT", "development") == "development"

    print(f"Starting server on {host}:{port}")
    print(f"Environment: {'development' if reload else 'production'}")

    uvicorn.run(
        "main:app",  # Import string format for reload support
        host=host,
        port=port,
        reload=reload
    )