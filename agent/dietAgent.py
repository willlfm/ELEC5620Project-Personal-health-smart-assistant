from langchain.agents import create_react_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from threading import Lock
from langchain_core.tools import tool


@tool
def recipe_search(query: str) -> str:
    """
    Search for food recipes based on query.
    TODO: 
    1. Integrate with real recipe API (e.g., Spoonacular, Edamam)
    2. Add recipe filtering by:
       - Dietary restrictions (vegetarian, vegan, gluten-free)
       - Meal type (breakfast, lunch, dinner, snack)
       - Calorie range
       - Cooking time
    3. Include multiple recipe options
    4. Add recipe ratings and reviews
    """
    # Current simplified implementation
    # Parse query intent
    query = query.lower()
    meal_type = "standard meal"
    if "breakfast" in query:
        meal_type = "breakfast"
    elif "lunch" in query:
        meal_type = "lunch"
    elif "dinner" in query:
        meal_type = "dinner"
    elif "snack" in query:
        meal_type = "snack"

    # Parse special requirements
    features = []
    if "healthy" in query:
        features.append("healthy")
    if "quick" in query or "fast" in query:
        features.append("quick")
    if "protein" in query:
        features.append("high-protein")
    

    return f"""Recipe suggestion for your query '{query}':
Type: {meal_type.title()}
Features: {', '.join(features) if features else 'Standard'}

Chicken and Vegetable Bowl
- Preparation time: 15 minutes
- Cooking time: 20 minutes
- Calories: 300kcal

Ingredients:
- 150g chicken breast
- 2 cups mixed vegetables
- 1 tbsp olive oil
- Seasonings to taste

Instructions:
1. Dice chicken and season
2. Sauté vegetables
3. Cook chicken until done
4. Combine and serve

Nutrition Facts:
- Calories: 300kcal
- Protein: 30g
- Carbs: 15g
- Fat: 12g

Note: This is a sample recipe. Future versions will provide real-time recipe search."""


@tool
def nutrition_info(food_name: str) -> str:
    """
    Get nutrition information for food items.
    TODO:
    1. Integrate with USDA Food Database API
    2. Add more detailed nutrition information:
       - Vitamins and minerals
       - Fiber content
       - Sugar content
       - Sodium levels
    3. Support portion size conversion
    4. Add allergen information
    5. Include food alternatives suggestions
    """
    # Current simplified implementation
    food_name = food_name.lower()
    
    # Base nutrition analysis
    base_nutrition = {
        "calories": 250,
        "protein": 30,
        "carbs": 10,
        "fat": 8
    }
    
    # Adjust values based on food name (simple example)
    if "salad" in food_name:
        base_nutrition.update({"calories": 150, "carbs": 15, "fat": 5})
    elif "meat" in food_name or "chicken" in food_name:
        base_nutrition.update({"protein": 35, "carbs": 0, "fat": 10})
    elif "fish" in food_name:
        base_nutrition.update({"calories": 200, "protein": 25, "fat": 12})
    
    return f"""Nutrition Analysis for '{food_name}':

Standard Portion (100g):
- Calories: {base_nutrition['calories']}kcal
- Protein: {base_nutrition['protein']}g
- Carbohydrates: {base_nutrition['carbs']}g
- Fat: {base_nutrition['fat']}g

Note: This is an estimated analysis. Future versions will provide accurate data from USDA database."""


class DietAgent:
    """
    AI Agent for diet plan service using Singleton pattern.
    Ensures only one instance exists throughout the application lifecycle.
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
        if not DietAgent._initialized:
            with DietAgent._lock:
                if not DietAgent._initialized:
                    print("[DietAgent] Initializing agent for the first time...")
                    
                    # Create LLM
                    llm = ChatOpenAI(model="gpt-4-turbo", temperature=0)
                    
                    # Create tools
                    tools = [recipe_search, nutrition_info]
                    
                    # Create prompt template
                    prompt = PromptTemplate.from_template("""
You are a professional nutrition consultant AI assistant helping with diet plans.
Use the provided tools to give accurate and useful answers to user questions.

You have access to the following tools:
{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought: {agent_scratchpad}
""")
                    
                    # Create agent
                    self.agent = create_react_agent(llm, tools, prompt)
                    
                    DietAgent._initialized = True
                    print("[DietAgent] Initialization complete!")

    def run(self, query: str) -> str:
        """
        Execute agent to respond to user query.
        
        Args:
            query: User's question
            
        Returns:
            Agent's response string
        """
        try:
            response = self.agent.invoke({"input": query})
            return response["output"]
        except Exception as e:
            return f"Error processing query: {str(e)}"


def get_agent() -> DietAgent:
    """
    Returns the singleton instance of DietAgent.
    
    Returns:
        DietAgent singleton instance
    """
    return DietAgent()
