from fastapi import FastAPI, Request, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Optional, List
from sqlalchemy.orm import Session
from functools import partial
import json
from threading import Lock

from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool


# Database imports will be injected from main.py
# We'll use dependency injection pattern


# ============================================================
# =============== Tool Functions =============================
# ============================================================

def create_tools_for_user(db: Session, id: int):
    """
    Create tool instances bound to a specific user and database session.
    This allows the agent to access user-specific data.

    Args:
        db: SQLAlchemy database session
        id: Current user's ID (integer primary key)

    Returns:
        List of LangChain tools
    """

    @tool
    def get_user_profile() -> str:
        """
        Get the user's personal profile information including age, height, weight,
        fitness level, and goals.
        Use this tool as soon as conversation starts, and use the information from this tool all the time.

        Returns:
            JSON string containing user's profile data.
        """
        try:
            print(f"[Tool] Fetching profile for user id={id}")

            # Import here to avoid circular imports
            from app.models import User

            user = db.query(User).filter(User.id == id).first()

            if not user:
                return "User profile not found."

            print(f"[Tool] Found user: {user.username}")

            profile_data = {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "age": user.age,
                "height_cm": user.height_cm,
                "weight_kg": user.weight_kg,
                "fitness_level": user.fitness_level,
                "goal": user.goal,
                "registration_date": user.registration_date.isoformat() if user.registration_date else None
            }

            return json.dumps(profile_data, indent=2)

        except Exception as e:
            error_msg = f"Error retrieving user profile: {str(e)}"
            print(f"[Tool ERROR] {error_msg}")
            import traceback
            traceback.print_exc()
            return error_msg

    @tool
    def get_user_exercise_records() -> str:
        """
        Get all exercise records for the current user.
        Use this tool when user asks about their workout history, exercise logs,
        training records, or wants to review their fitness activities.

        Returns:
            JSON string containing list of exercise records with type, duration,
            calories burned, and timestamp.
        """
        try:
            print(f"[Tool] Fetching exercise records for user id={id}")

            # Import here to avoid circular imports
            from app.models import ExerciseRecord

            exercises = (
                db.query(ExerciseRecord)
                .filter(ExerciseRecord.user_id == id)
                .order_by(ExerciseRecord.created_at.desc())
                .all()
            )

            print(f"[Tool] Found {len(exercises)} exercise records")

            if not exercises:
                return "No exercise records found for this user."

            records = [
                {
                    "exercise_type": e.exercise_type,
                    "duration_min": e.duration_min,
                    "calories_burned": e.calories_burned,
                    "created_at": e.created_at.isoformat()
                }
                for e in exercises
            ]

            return json.dumps(records, indent=2)

        except Exception as e:
            error_msg = f"Error retrieving exercise records: {str(e)}"
            print(f"[Tool ERROR] {error_msg}")
            import traceback
            traceback.print_exc()
            return error_msg

    @tool
    def get_user_diet_records() -> str:
        """
        Get all diet/meal records for the current user.
        Use this tool when user asks about their eating history, meal logs,
        food intake, nutrition records, or dietary habits.

        Returns:
            JSON string containing list of diet records with meal type, food items,
            calories, and timestamp.
        """
        try:
            print(f"[Tool] Fetching diet records for user id={id}")

            # Import here to avoid circular imports
            from app.models import DietRecord

            records = (
                db.query(DietRecord)
                .filter(DietRecord.user_id == id)
                .order_by(DietRecord.created_at.desc())
                .all()
            )

            print(f"[Tool] Found {len(records)} diet records")

            if not records:
                return "No diet records found for this user."

            meals = [
                {
                    "meal_type": r.meal_type,
                    "food_item": r.food_item,
                    "calories": r.calories,
                    "created_at": r.created_at.isoformat()
                }
                for r in records
            ]

            return json.dumps(meals, indent=2)

        except Exception as e:
            error_msg = f"Error retrieving diet records: {str(e)}"
            print(f"[Tool ERROR] {error_msg}")
            import traceback
            traceback.print_exc()
            return error_msg

    @tool
    def get_user_preferences() -> str:
        """
        Get user's health and fitness preferences/goals.
        Use this tool when user asks about their fitness goals, target weight,
        preferences, settings, or personal health objectives.

        Returns:
            JSON string containing user's goal mode, target weight, notes,
            and last update time.
        """
        try:
            print(f"[Tool] Fetching preferences for user id={id}")

            # Import here to avoid circular imports
            from app.models import UserPreference
            from datetime import datetime

            pref = (
                db.query(UserPreference)
                .filter(UserPreference.user_id == id)
                .first()
            )

            if not pref:
                print("[Tool] No preferences found, returning default")
                return json.dumps({
                    "goal_mode": "not_set",
                    "target_weight_kg": None,
                    "notes": "No preference saved yet",
                    "updated_at": datetime.utcnow().isoformat()
                })

            print(f"[Tool] Found preferences: goal_mode={pref.goal_mode}")

            preference_data = {
                "goal_mode": pref.goal_mode,
                "target_weight_kg": pref.target_weight_kg,
                "notes": pref.notes,
                "updated_at": pref.updated_at.isoformat() if pref.updated_at else ""
            }

            return json.dumps(preference_data, indent=2)

        except Exception as e:
            error_msg = f"Error retrieving user preferences: {str(e)}"
            print(f"[Tool ERROR] {error_msg}")
            import traceback
            traceback.print_exc()
            return error_msg

    # Return list of all tools (now including user profile tool)
    return [
        get_user_profile,
        get_user_exercise_records,
        get_user_diet_records,
        get_user_preferences
    ]


# ============================================================
# =============== ChatAgent Class ============================
# ============================================================

class ChatAgent:
    """
    Intelligent chat agent with access to user's health data.
    Uses OpenAI's function calling to automatically retrieve relevant
    user information when needed.

    Note: This agent recreates the AgentExecutor on each request to avoid
    database session issues. The LLM and prompt template are cached as singletons.
    """

    _instance = None
    _lock = Lock()
    _initialized = False

    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not ChatAgent._initialized:
            with ChatAgent._lock:
                if not ChatAgent._initialized:
                    print("[ChatAgent] Initializing AI agent with tool support...")

                    # Initialize the LLM (this is cached and reused)
                    self.llm = ChatOpenAI(
                        model="gpt-3.5-turbo",
                        temperature=0.7,
                        streaming=False
                    )

                    # Define the agent prompt (this is cached and reused)
                    self.prompt = ChatPromptTemplate.from_messages([
                        ("system", """You are an expert AI Health Assistant specializing in personalized diet and exercise recommendations.

Your capabilities:
1. Access to user's profile (age, height, weight, fitness level, goals)
2. Access to user's exercise history (workouts, duration, calories)
3. Access to user's diet records (meals, food items, calories)
4. Access to user's fitness preferences and target goals
5. Ability to provide personalized health advice

When a user asks for personalized recommendations or asks about "my" data, 
you should use the available tools to retrieve this information and provide detailed, 
personalized responses.

Guidelines:
- ALWAYS use get_user_profile tool first when you need basic user information (age, height, weight, fitness level, goal)
- Use get_user_exercise_records when user asks about their workout history
- Use get_user_diet_records when user asks about their meal logs
- Use get_user_preferences when user asks about their fitness goals or targets
- Provide specific, actionable advice based on retrieved data
- Be encouraging and supportive
- Calculate statistics (totals, averages, BMI) when relevant
- If no user data is available, provide general advice but mention the benefits of tracking

Format your responses clearly with:
- Bullet points for lists
- Clear sections for different topics
- Specific numbers and metrics when available
- Actionable next steps"""),
                        MessagesPlaceholder(variable_name="chat_history", optional=True),
                        ("human", "{input}"),
                        MessagesPlaceholder(variable_name="agent_scratchpad")
                    ])

                    ChatAgent._initialized = True
                    print("[ChatAgent] Initialization complete!")

    def run(self, query: str, db: Session = None, id: int = None) -> str:
        """
        Process user query with optional database access for personalized responses.

        This method creates a fresh AgentExecutor for each request to prevent
        database session issues. The LLM and prompt are reused across requests.

        Args:
            query: User's question or request
            db: Database session (optional, for authenticated users)
            id: User ID (integer primary key, optional, for authenticated users)

        Returns:
            str: AI-generated personalized response
        """
        try:
            print(f"\n[ChatAgent] ==================== NEW REQUEST ====================")
            print(f"[ChatAgent] Processing query: {query}")
            print(f"[ChatAgent] User ID: {id}")
            print(f"[ChatAgent] DB session provided: {db is not None}")

            if db is not None:
                print(f"[ChatAgent] DB session is active: {db.is_active if hasattr(db, 'is_active') else 'N/A'}")

            # Create tools if user is authenticated
            # IMPORTANT: Tools are created fresh for each request with current db session
            tools = []
            if db is not None and id is not None:
                print("[ChatAgent] Creating user-specific tools for this request...")
                tools = create_tools_for_user(db, id)
                print(f"[ChatAgent] Created {len(tools)} tools (including profile tool)")
            else:
                print("[ChatAgent] No authentication, proceeding without tools")

            # Create agent with or without tools
            if tools:
                # Create fresh agent and executor for each request
                # This prevents stale database session issues
                print("[ChatAgent] Creating new agent and executor with tools...")

                agent = create_openai_tools_agent(
                    llm=self.llm,
                    tools=tools,
                    prompt=self.prompt
                )

                agent_executor = AgentExecutor(
                    agent=agent,
                    tools=tools,
                    verbose=True,
                    handle_parsing_errors=True,
                    max_iterations=5
                )

                print("[ChatAgent] Running agent with tools...")
                result = agent_executor.invoke({
                    "input": query,
                    "chat_history": []
                })
                response = result["output"]
                print(f"[ChatAgent] Agent completed successfully")

            else:
                # Fallback: direct LLM call without tools for unauthenticated users
                print("[ChatAgent] Running without tools (no user authentication)...")
                messages = [
                    ("system", "You are a helpful AI Health Assistant. Provide general health and fitness advice."),
                    ("human", query)
                ]
                response = self.llm.invoke(messages).content
                print(f"[ChatAgent] Direct LLM call completed")

            print(f"[ChatAgent] Response generated (length: {len(response)} characters)")
            print(f"[ChatAgent] ==================== REQUEST COMPLETE ====================\n")
            return response

        except Exception as e:
            error_msg = f"Error processing query: {str(e)}"
            print(f"[ChatAgent ERROR] {error_msg}")
            import traceback
            traceback.print_exc()
            return error_msg


def get_agent() -> ChatAgent:
    """Get or create the singleton ChatAgent instance"""
    return ChatAgent()


# ============================================================
# =============== FastAPI App (for testing) ==================
# ============================================================

if __name__ == "__main__":
    # This section is for standalone testing only
    # In production, this agent will be imported by main.py

    print("[Test] ChatAgent module loaded successfully")
    print("[Test] To test the agent, import it from main.py")
    print("\n[Info] Key features:")
    print("  - Agent and executor are recreated on each request")
    print("  - This prevents database session staleness issues")
    print("  - LLM and prompt template are cached for performance")
    print("  - Now includes get_user_profile tool for basic user info")