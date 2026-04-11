# Prompt Arena - Frontend

React frontend for the Prompt Arena AI battle system.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Start development server:
```bash
npm run dev
```

The frontend will run on `http://localhost:3000` with API proxy to `http://localhost:8000/api`.

## Build for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

## Components

### Pages
- `Landing.jsx` - Landing page with feature overview
- `Leaderboard.jsx` - Global rankings display
- `BattleArena.jsx` - Main battle arena interface

### Components
- `Button.jsx` - Reusable button component
- `Card.jsx` - Card component with glow effects
- `PromptBox.jsx` - Prompt input for battles
- `Timer.jsx` - Countdown timer for battles
- `ResultPanel.jsx` - Battle results display
- `ScoreBar.jsx` - Score visualization
- `Loader.jsx` - Loading indicator

### API Service
`services/api.js` - API client for backend communication

## Backend API

The frontend connects to the backend API at `http://localhost:8000/api` with the following endpoints:

- `GET /health` - Health check
- `GET /leaderboard` - Get leaderboard
- `POST /evaluate` - Evaluate submission
- `POST /battles` - Create battle
- `GET /battles/{id}` - Get battle details
- And more... see backend API documentation
