# AI Health Assistant - React Frontend

React frontend application for the AI Health & Fitness Agent system.

## Features

- 🔐 **Authentication**: Login and registration with JWT
- 📝 **Registration**: Health data collection during registration
- 💬 **Chat Interface**: Interactive chat with multiple AI agents
  - Unified Chat Agent
  - Diet Agent
  - Exercise Agent (uses database user data when authenticated)
- 📱 **Responsive Design**: Works on desktop and mobile devices

## Installation

1. Install dependencies:
```bash
npm install
```

## Development

1. Start the development server:
```bash
npm run dev
```

2. The app will be available at `http://localhost:5173` (default Vite port)

3. Make sure your backend server is running on `http://localhost:8000`

## Environment Variables

Create a `.env` file in the frontend directory (optional):

```env
VITE_API_URL=http://localhost:8000
```

If not set, it defaults to `http://localhost:8000`.

## Build for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

## Project Structure

```
frontend/
├── src/
│   ├── components/      # React components
│   │   ├── Login.jsx
│   │   ├── Register.jsx
│   │   ├── Chat.jsx
│   │   ├── Navbar.jsx
│   │   └── *.css
│   ├── contexts/         # React contexts
│   │   └── AuthContext.jsx
│   ├── services/        # API services
│   │   └── api.js
│   ├── App.jsx          # Main app component with routing
│   ├── App.css
│   ├── index.jsx        # Entry point
│   └── index.css
├── public/              # Static assets
└── package.json
```

## Usage

1. **Register**: Create a new account with optional health data (age, height, weight, fitness level, goal)
2. **Login**: Access your account
3. **Chat**: Select an agent (Chat, Diet, or Exercise) and start chatting
4. **Exercise Agent**: If logged in, automatically uses your profile data from the database

## API Integration

The frontend communicates with the backend API at the configured URL. All API calls include JWT tokens automatically when the user is authenticated.