# AI Health & Fitness Agent

AI-powered health and fitness consultation system with personalized diet and exercise recommendations using LangChain agents.

## Features

- 🥗 **Diet Agent**: Recipe search, nutrition information, and personalized meal recommendations
- 🏋️ **Exercise Agent**: Custom workout plans, BMI calculation, and heart rate zone analysis
- ⚡ **High Performance**: Singleton pattern for fast response times
- 🎨 **Modern UI**: Beautiful, responsive interface
- 🔄 **Real-time**: Instant AI-powered responses
- ✅ **Tested**: Comprehensive test suite with 45 automated tests

This guide explains how to set up and run the project.

## Testing & CI/CD

This project includes comprehensive automated testing with pytest and GitHub Actions.

### Quick Test Commands

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_main.py

# Generate coverage report
pytest --cov=app --cov=agent --cov-report=html
```

### Test Coverage
- ✅ **45 tests** covering API endpoints, authentication, database models, and schemas
- ✅ **GitHub Actions** automatically runs tests on every push/PR
- ✅ **Code quality checks** with Black, isort, and flake8

For detailed testing documentation, see:
- [TESTING_SUMMARY.md](./TESTING_SUMMARY.md) - Quick overview
- [README_TEST.md](./README_TEST.md) - Comprehensive testing guide

## 1. Install UV

If you don't have `uv` installed, run one of the following commands in your terminal.

**macOS / Linux:**
```shell
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**
```shell
irm https://astral.sh/uv/install.ps1 | iex
```

After installation, restart your terminal and verify the installation:
```shell
uv --version
```

## 2. Running the Project

1.  **Create and activate the virtual environment:**
    This command creates a virtual environment named `.venv` using Python 3.12 and activates it.

    ```shell
    # Create the environment
    uv venv -p 3.12
    
    # Activate on macOS / Linux
    source .venv/bin/activate
    
    # Activate on Windows
    .\.venv\Scripts\activate
    ```

2.  **Install dependencies:**
    Once the environment is activated, install the required packages from `requirements.txt`.
    ```shell
    # On windows, you have to remove uvloop from requirements.txt
    uv pip sync requirements.txt
    ```

## 3. Set Up Environment Variables

Before running the backend, you need to set up your environment variables.

### Quick Setup

Copy the example environment file and edit it with your settings:

```shell
cp .env.example .env
# Then edit .env with your actual values
```

1. **Add your OpenAI API key in your terminal** (temporary for current session):
   
   **macOS / Linux:**
   ```shell
   export OPENAI_API_KEY=your_api_key_here
   ```
   
   **Windows (PowerShell):**
   ```shell
   $env:OPENAI_API_KEY = "your_api_key_here"
   ```

2. **Check OpenAI API Key:**
   ```shell
   # macOS / Linux
   echo $OPENAI_API_KEY
   
   # Windows (PowerShell)
   echo $env:OPENAI_API_KEY
   ```
## 4. Running the Backend Server

After installing the dependencies and setting up environment variables, you can start the FastAPI server.

### Option 1: Using Python directly (Recommended)

The simplest way to start the server:

```shell
python main.py
```

This will:
- Load environment variables from .env file
- Start the server with full functionality
- Enable auto-reload in development mode

### Option 2: Using uvicorn command

For more control over server options:

```shell
# Development mode with auto-reload
uvicorn main:app --host 127.0.0.1 --port 8000 --reload

# Production mode with multiple workers
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Startup Time

- **Startup Time**: 30-60 seconds (first time)
- **Subsequent startups**: 10-20 seconds
- **Features**: Full functionality including AI Agents, User Auth, Database

**Note**: First-time startup may take longer due to model loading and initialization.

## 5. API Endpoints

### Basic Endpoints
- `GET /` - Web UI interface
- `GET /health` - Health check endpoint

### AI Agent Endpoints
- `POST /api/diet` - Diet consultation
  ```json
  {
    "query": "Give me a healthy breakfast recipe"
  }
  ```
- `POST /api/exercise` - Exercise consultation
  ```json
  {
    "query": "Create a workout plan",
    "user_data": {
      "age": 28,
      "height_cm": 175,
      "weight_kg": 75,
      "fitness_level": "intermediate",
      "goal": "muscle gain"
    }
  }
  ```

### User Authentication Endpoints
- `POST /register` - User registration
  ```json
  {
    "username": "john_doe",
    "email": "john@example.com",
    "password": "secure_password",
    "user_id": "unique_user_id"
  }
  ```
- `POST /login` - User login (form data)
  ```
  email: john@example.com
  password: secure_password
  ```
- `GET /me` - Get current user info (requires JWT token)

## 6. Project Structure

```
ELEC5620_Group-60/
├── agent/                  # AI agent implementations
│   ├── dietAgent.py       # Diet consultation agent
│   ├── exerciseAgent.py   # Exercise prescription agent
│   └── chatAgent.py       # General chat agent
├── app/                    # Core application modules
│   ├── __init__.py
│   ├── database.py        # Database configuration
│   ├── hashing.py         # Password hashing utilities
│   ├── models.py          # SQLAlchemy models
│   └── schemas.py         # Pydantic schemas
├── static/                 # Frontend files
│   └── index.html         # Web UI
├── docs/                   # Documentation
│   ├── TESTING_SUMMARY.md # Test summary
│   └── README_TEST.md     # Test guide
├── tests/                  # Test files
│   ├── test_main.py
│   ├── test_hashing.py
│   └── ...
├── fronend/                # React frontend (under development)
├── main.py                 # Main FastAPI server entry point
├── .env.example            # Environment configuration template
├── requirements.txt        # Python dependencies
├── pytest.ini             # Pytest configuration
└── README.md              # This file
```

