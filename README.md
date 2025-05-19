# Mitra - AI Coding Companion

Mitra is an AI-powered coding companion and interview preparation platform designed to help programmers improve their coding skills through interactive problem-solving and real-time AI feedback.

## Features

### Companion Mode
- Browse and solve 15 curated coding problems (5 easy, 5 medium, 5 hard)
- Get real-time AI feedback on your code
- Ask questions and receive AI guidance
- Interactive AI avatar with different emotional states
- Support for Java, Python, C++, and JavaScript
- Voice interaction capabilities using Web Speech API

### Interview Mode (Coming Soon)
- Practice coding interviews with AI interviewer
- Performance evaluation and scoring
- Follow-up questions and discussions

## Project Structure

```
/
├── frontend/               # React frontend (Vite + TypeScript)
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── hooks/          # Custom React hooks
│   │   ├── types/          # TypeScript types
│   │   ├── utils/          # Utility functions
│   │   └── constants/      # Constants and mock data
│   └── ...
│
└── backend/                # Python backend (FastAPI)
    ├── api/                # API routes
    ├── models/             # Data models
    ├── utils/              # Utility functions
    └── ...
```

## Technologies Used

### Frontend
- React (with TypeScript)
- Vite
- Monaco Editor for code editing
- React Rive for avatar animations
- Web Speech API for voice interaction
- Chakra UI for speech components
- Vitest for testing

### Backend
- Python
- FastAPI
- Supabase for database
- Google Gemini API for AI capabilities

## Getting Started

### Prerequisites
- Node.js (v16+)
- Python (v3.9+)
- Supabase account
- Google Gemini API key

### Setup

#### Frontend
1. Navigate to the frontend directory:
   ```
   cd frontend
   ```

2. Install dependencies:
   ```
   npm install
   ```

3. Start the development server:
   ```
   npm run dev
   ```

#### Backend
1. Navigate to the backend directory:
   ```
   cd backend
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   ```

3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Unix/MacOS: `source venv/bin/activate`

4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

5. Copy `.env.example` to `.env` and fill in the required values.

6. Start the server:
   ```
   uvicorn main:app --reload
   ```

## Development Roadmap

This project is being developed in 10 phases:

1. ✅ Project Setup & UI Skeleton
   - Initialized Vite React project with TypeScript
   - Set up folder structure and base components
   - Created basic routing
   - Configured Tailwind CSS for styling

2. ✅ Core UI Components
   - Implemented Monaco editor with language selection
   - Created question display area
   - Built basic AI avatar placeholder
   - Developed difficulty selection UI

3. ✅ Question Management
   - Created question data structure
   - Implemented question browsing and selection
   - Set up search functionality
   - Built categorization by difficulty and topic

4. ✅ Backend API Setup
   - Created Python backend with FastAPI
   - Set up Supabase connection
   - Implemented question CRUD endpoints
   - Added API utilities in frontend

5. ✅ Gemini API Integration
   - Set up Gemini API connection
   - Implemented code analysis functions
   - Created feedback generation system
   - Built test case validation logic

6. Avatar Animation System
7. ✅ Voice Integration
   - Implemented Web Speech API integration
   - Created speech recognition components
   - Added text-to-speech functionality
   - Built UI for controlling speech settings
8. Real-time Feedback System
9. Performance Scoring
10. Integration & Polish

## Voice Integration with Web Speech API

Mitra now uses the Web Speech API for voice interaction, replacing the previous Google Cloud Speech API implementation. This change brings several benefits:

1. No external API keys or credentials required
2. Works directly in modern browsers without additional setup
3. Lower latency for real-time voice interaction
4. Privacy-friendly as processing happens locally in many cases
5. Supports a wide range of voices and languages

### Key Components:

#### Backend:
- `utils/web_speech_api.py`: Backend service that provides a Python interface for Web Speech API
- `api/routes/web_speech.py`: API routes for the frontend to communicate with
- `test_web_speech.py`: Test script for the Web Speech API functionality

#### Frontend:
- `src/services/webSpeechService.js`: JavaScript service that interfaces with browser's Web Speech API
- `src/hooks/useWebSpeech.js`: React hook for using speech recognition and synthesis
- `src/components/SpeechRecognitionComponent.jsx`: UI component for speech recognition
- `src/components/TextToSpeechComponent.jsx`: UI component for text-to-speech
- `src/pages/WebSpeechDemoPage.jsx`: Demo page showcasing the Web Speech API functionality

### Browser Compatibility:

The Web Speech API is best supported in:
- Google Chrome
- Microsoft Edge
- Safari
- Firefox (partial support)

For optimal experience, use Chrome or Edge browsers.
