from langchain.agents import create_react_agent, AgentExecutor
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from threading import Lock
from typing import Dict, Optional
import json
from langchain_core.tools import tool


def calculate_bmi(height_cm: float, weight_kg: float) -> Dict:
    """
    Calculate BMI and categorize fitness level.
    
    Args:
        height_cm: Height in centimeters
        weight_kg: Weight in kilograms
        
    Returns:
        Dictionary with BMI value and category
    """
    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    
    if bmi < 18.5:
        category = "Underweight"
    elif 18.5 <= bmi < 25:
        category = "Normal weight"
    elif 25 <= bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"
    
    return {
        "bmi": round(bmi, 2),
        "category": category,
        "height_cm": height_cm,
        "weight_kg": weight_kg
    }


@tool
def get_exercise_recommendations(user_data: str) -> str:
    """
    Get personalized exercise recommendations based on user data.
    Input format: JSON string with keys: age, height_cm, weight_kg, fitness_level, goal
    
    Args:
        user_data: JSON string containing user information
        
    Returns:
        Exercise recommendations based on user profile
    """
    try:
        data = json.loads(user_data)
        age = data.get('age', 30)
        height = data.get('height_cm', 170)
        weight = data.get('weight_kg', 70)
        fitness_level = data.get('fitness_level', 'beginner').lower()
        goal = data.get('goal', 'general fitness').lower()
        
        bmi_data = calculate_bmi(height, weight)
        
        # Base recommendations
        recommendations = {
            "beginner": {
                "cardio": "20-30 minutes of walking or light jogging, 3-4 times per week",
                "strength": "Bodyweight exercises (push-ups, squats, planks), 2-3 times per week, 10-15 reps each",
                "flexibility": "10-15 minutes stretching after each workout"
            },
            "intermediate": {
                "cardio": "30-45 minutes of running, cycling, or swimming, 4-5 times per week",
                "strength": "Weight training with dumbbells or machines, 3-4 times per week, 12-15 reps, 3 sets",
                "flexibility": "15-20 minutes stretching or yoga, 3 times per week"
            },
            "advanced": {
                "cardio": "45-60 minutes of HIIT or intense cardio, 5-6 times per week",
                "strength": "Heavy weight training with compound movements, 4-5 times per week, 8-12 reps, 4-5 sets",
                "flexibility": "20-30 minutes yoga or dynamic stretching, 4-5 times per week"
            }
        }
        
        level = fitness_level if fitness_level in recommendations else "beginner"
        rec = recommendations[level]
        
        result = f"""
                Exercise Prescription for User Profile:
                - Age: {age} years
                - Height: {height} cm
                - Weight: {weight} kg
                - BMI: {bmi_data['bmi']} ({bmi_data['category']})
                - Fitness Level: {level.title()}
                - Goal: {goal.title()}

                Recommended Exercise Plan:

                1. CARDIOVASCULAR TRAINING:
                {rec['cardio']}

                2. STRENGTH TRAINING:
                {rec['strength']}

                3. FLEXIBILITY & RECOVERY:
                {rec['flexibility']}

                4. ADDITIONAL TIPS:
                - Always warm up for 5-10 minutes before exercising
                - Stay hydrated throughout your workout
                - Rest at least 1-2 days per week for recovery
                - Gradually increase intensity over time
                - Listen to your body and avoid overtraining
                """
        
        if goal == "weight loss":
            result += "\n5. WEIGHT LOSS FOCUS:\n   - Maintain caloric deficit of 300-500 kcal/day\n   - Increase cardio frequency\n   - Focus on full-body compound movements\n"
        elif goal == "muscle gain":
            result += "\n5. MUSCLE GAIN FOCUS:\n   - Maintain caloric surplus of 300-500 kcal/day\n   - Focus on progressive overload\n   - Prioritize protein intake (1.6-2.2g per kg bodyweight)\n"
        elif goal == "endurance":
            result += "\n5. ENDURANCE FOCUS:\n   - Gradually increase workout duration\n   - Include long, steady-state cardio sessions\n   - Build aerobic base before adding intensity\n"
        
        return result
        
    except json.JSONDecodeError:
        return "Error: Invalid user data format. Please provide data in JSON format with keys: age, height_cm, weight_kg, fitness_level, goal"
    except Exception as e:
        return f"Error processing user data: {str(e)}"


@tool
def get_workout_plan(workout_type: str) -> str:
    """
    Get detailed workout plans for specific training types.
    
    Args:
        workout_type: Type of workout (e.g., 'upper_body', 'lower_body', 'full_body', 'cardio', 'hiit')
        
    Returns:
        Detailed workout plan with exercises, sets, and reps
    """
    workout_type = workout_type.lower().replace(" ", "_")
    
    plans = {
        "upper_body": """
                Upper Body Workout Plan:

                1. Bench Press: 3 sets x 10-12 reps
                2. Bent-Over Rows: 3 sets x 10-12 reps
                3. Shoulder Press: 3 sets x 10-12 reps
                4. Bicep Curls: 3 sets x 12-15 reps
                5. Tricep Dips: 3 sets x 10-12 reps
                6. Lateral Raises: 3 sets x 12-15 reps

                Rest: 60-90 seconds between sets
                Duration: 45-60 minutes
                """,
                        "lower_body": """
                Lower Body Workout Plan:

                1. Squats: 4 sets x 10-12 reps
                2. Romanian Deadlifts: 3 sets x 10-12 reps
                3. Leg Press: 3 sets x 12-15 reps
                4. Lunges: 3 sets x 10 reps per leg
                5. Leg Curls: 3 sets x 12-15 reps
                6. Calf Raises: 4 sets x 15-20 reps

                Rest: 90-120 seconds between sets
                Duration: 50-60 minutes
                """,
                        "full_body": """
                Full Body Workout Plan:

                1. Squats: 3 sets x 10-12 reps
                2. Push-ups: 3 sets x 12-15 reps
                3. Bent-Over Rows: 3 sets x 10-12 reps
                4. Lunges: 3 sets x 10 reps per leg
                5. Shoulder Press: 3 sets x 10-12 reps
                6. Plank: 3 sets x 30-60 seconds

                Rest: 60 seconds between sets
                Duration: 45-50 minutes
                """,
                        "cardio": """
                Cardio Workout Plan:

                OPTION A - Steady State:
                - 30-45 minutes at moderate intensity (60-70% max heart rate)
                - Activities: Running, cycling, swimming, rowing

                OPTION B - Interval Training:
                - Warm up: 5 minutes easy pace
                - Work intervals: 1 minute high intensity
                - Recovery: 2 minutes low intensity
                - Repeat: 8-10 times
                - Cool down: 5 minutes easy pace

                Total Duration: 30-45 minutes
                """,
                        "hiit": """
                HIIT (High-Intensity Interval Training) Plan:

                Circuit (Repeat 4 times):
                1. Burpees: 30 seconds
                2. Rest: 15 seconds
                3. Mountain Climbers: 30 seconds
                4. Rest: 15 seconds
                5. Jump Squats: 30 seconds
                6. Rest: 15 seconds
                7. High Knees: 30 seconds
                8. Rest: 15 seconds

                Rest 2 minutes between circuits
                Total Duration: 20-25 minutes
                Calories Burned: ~300-400 kcal
                """
    }
    
    if workout_type in plans:
        return plans[workout_type]
    else:
        available = ", ".join(plans.keys())
        return f"Workout type '{workout_type}' not found. Available types: {available}"


@tool
def calculate_target_heart_rate(age: int, resting_hr: int = 70) -> str:
    """
    Calculate target heart rate zones for exercise.
    
    Args:
        age: User's age in years
        resting_hr: Resting heart rate (default: 70 bpm)
        
    Returns:
        Heart rate zones information
    """
    max_hr = 220 - age
    hr_reserve = max_hr - resting_hr
    
    # Calculate zones using Karvonen formula
    zones = {
        "Very Light (50-60%)": (
            round(hr_reserve * 0.5 + resting_hr),
            round(hr_reserve * 0.6 + resting_hr)
        ),
        "Light (60-70%)": (
            round(hr_reserve * 0.6 + resting_hr),
            round(hr_reserve * 0.7 + resting_hr)
        ),
        "Moderate (70-80%)": (
            round(hr_reserve * 0.7 + resting_hr),
            round(hr_reserve * 0.8 + resting_hr)
        ),
        "Hard (80-90%)": (
            round(hr_reserve * 0.8 + resting_hr),
            round(hr_reserve * 0.9 + resting_hr)
        ),
        "Maximum (90-100%)": (
            round(hr_reserve * 0.9 + resting_hr),
            max_hr
        )
    }
    
    result = f"""
Target Heart Rate Zones (Age: {age}, Resting HR: {resting_hr} bpm):

Maximum Heart Rate: {max_hr} bpm

Training Zones:
"""
    for zone_name, (low, high) in zones.items():
        result += f"- {zone_name}: {low}-{high} bpm\n"
    
    result += """
Recommendations:
- Beginners: Train in Light to Moderate zones
- Fat burning: Moderate zone (70-80%)
- Cardio fitness: Hard zone (80-90%)
- Performance: Maximum zone (90-100%)
"""
    
    return result


class ExerciseAgent:
    """
    AI Agent for personalized exercise prescription using Singleton pattern.
    Provides customized workout plans based on user data and fitness goals.
    """
    _instance = None
    _lock = Lock()
    _initialized = False

    def __new__(cls, *args, **kwargs):
        """Thread-safe Singleton pattern implementation"""
        if not cls._instance:
            with cls._lock:
                # Double-checked locking
                if not cls._instance:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize agent (runs only once for singleton instance)"""
        if not ExerciseAgent._initialized:
            with ExerciseAgent._lock:
                if not ExerciseAgent._initialized:
                    print("[ExerciseAgent] Initializing agent for the first time...")
                    
                    # Create LLM (using faster model for better performance)
                    llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
                    
                    # Create tools with names
                    tools = [
                        get_exercise_recommendations,
                        get_workout_plan,
                        calculate_target_heart_rate
                    ]
                    
                    # Get tool names for prompt
                    tool_names = [tool.name for tool in tools]
                    
                    # Create prompt template
                    template = """You are an expert fitness trainer and exercise physiologist AI assistant with extensive knowledge in:
- Exercise science and biomechanics
- Strength and conditioning
- Cardiovascular training
- Rehabilitation and injury prevention
- Sports nutrition
- Progressive overload principles
- Recovery and periodization

Your communication style is:
1. Professional yet approachable
2. Safety-focused
3. Evidence-based
4. Encouraging and motivating
5. Detailed but understandable

When giving advice:
1. Always start with safety considerations
2. Explain the "why" behind recommendations
3. Provide form cues and technique tips
4. Suggest modifications for different fitness levels
5. Include recovery and progression guidelines
6. Address potential risks and contraindications

You have access to these specialized tools:
{tools}

Available tools: {tool_names}

Follow this format:
Question: the input question you must answer
Thought: analyze the user's needs and context
Action: choose the most appropriate tool from [{tool_names}]
Action Input: provide necessary parameters
Observation: review the tool's output
... (repeat if needed for comprehensive advice)
Thought: synthesize all information
Final Answer: provide detailed, personalized advice

Remember to:
- Adapt recommendations based on user's fitness level
- Include warm-up and cool-down guidance
- Suggest exercise progressions and regressions
- Emphasize proper form and breathing
- Recommend appropriate rest periods
- Include recovery strategies

Begin!

Question: {input}
Thought: {agent_scratchpad}
"""
                    prompt = PromptTemplate.from_template(template)
                    
                    # Create agent
                    agent = create_react_agent(llm, tools, prompt)
                    
                    # Create agent executor
                    self.agent_executor = AgentExecutor(
                        agent=agent,
                        tools=tools,
                        verbose=False,
                        handle_parsing_errors=True,
                        max_iterations=5  # Reduced for faster response
                    )
                    
                    ExerciseAgent._initialized = True
                    print("[ExerciseAgent] Initialization complete!")

    def run(self, query: str, user_context: Optional[Dict] = None) -> str:
        """
        Execute agent to respond to user query with optional context.
        
        Args:
            query: User's question or request
            user_context: Optional user data (age, height, weight, fitness_level, goal)
            
        Returns:
            Agent's response string with exercise recommendations
        """
        try:
            # Build message with context if provided
            if user_context:
                context_str = f"\nUser Context: {json.dumps(user_context, indent=2)}\n"
                full_query = context_str + "\nUser Query: " + query
            else:
                full_query = query
                
            # Use AgentExecutor to run the agent
            try:
                response = self.agent_executor.invoke({"input": full_query})
                return response["output"]
            except Exception as e:
                print(f"Agent error: {str(e)}")
                # If agent fails, fallback to basic tools
                try:
                    # 1. First try to generate recommendations using user data
                    if user_context:
                        base_recommendation = get_exercise_recommendations.invoke(json.dumps(user_context))
                    else:
                        base_recommendation = get_workout_plan.invoke("full_body")
                    
                    # 2. Add extra information based on query type
                    extra_info = ""
                    if "heart rate" in full_query.lower():
                        age = user_context.get("age", 30) if user_context else 30
                        extra_info = "\n\nHeart Rate Information:\n" + calculate_target_heart_rate.invoke(age)
                    
                    # 3. Return combined response
                    return f"""Based on your query and profile, here's my recommendation:

{base_recommendation}

{extra_info}

Note: For more personalized advice, you can:
- Ask specific questions about exercises
- Request modifications for your fitness level
- Ask about proper form and technique
- Inquire about rest and recovery
"""
                except Exception as inner_e:
                    return f"""I apologize, but I need some information to provide personalized advice.

Please tell me about:
- Your age
- Height (in cm)
- Weight (in kg)
- Fitness level (beginner/intermediate/advanced)
- Your fitness goals (weight loss/muscle gain/endurance/general fitness)
- Any specific areas you want to focus on
- Any injuries or limitations I should know about

This will help me create a truly personalized plan for you."""
        except Exception as e:
            return f"Error processing query: {str(e)}"


def get_exercise_agent() -> ExerciseAgent:
    """
    Returns the singleton instance of ExerciseAgent.
    
    Returns:
        ExerciseAgent singleton instance
    """
    return ExerciseAgent()


if __name__ == '__main__':
    # Demonstrate the singleton pattern and tools
    print("=" * 70)
    print("Exercise Agent - Singleton Pattern Test")
    print("=" * 70)
    
    agent1 = get_exercise_agent()
    agent2 = get_exercise_agent()

    print(f"Agent 1 ID: {id(agent1)}")
    print(f"Agent 2 ID: {id(agent2)}")
    print(f"Same instance? {agent1 is agent2}")
    print()

    # Test tools without OpenAI API
    print("=" * 70)
    print("Testing Exercise Prescription Tools")
    print("=" * 70)
    
    # Test 1: BMI Calculation
    print("\n1. BMI Calculation:")
    bmi_result = calculate_bmi(175, 75)
    print(f"   Height: 175cm, Weight: 75kg")
    print(f"   BMI: {bmi_result['bmi']} - {bmi_result['category']}")
    
    # Test 2: Exercise Recommendations
    print("\n2. Exercise Recommendations:")
    user_data = json.dumps({
        "age": 28,
        "height_cm": 175,
        "weight_kg": 75,
        "fitness_level": "intermediate",
        "goal": "muscle gain"
    })
    recommendations = get_exercise_recommendations(user_data)
    print(recommendations)
    
    # Test 3: Workout Plan
    print("\n3. Full Body Workout Plan:")
    workout = get_workout_plan("full_body")
    print(workout)
    
    # Test 4: Heart Rate Zones
    print("\n4. Target Heart Rate Zones:")
    hr_zones = calculate_target_heart_rate(28, 65)
    print(hr_zones)
    
    print("=" * 70)
    print("\nNote: Set OPENAI_API_KEY environment variable to use AI agent features.")
    print("=" * 70)

