# Mitra Backend

Backend API for the Mitra coding companion platform, built with FastAPI and integrated with Google's Gemini API.

## Features

The backend implements the following key features:

- Static Question API
- AI-powered code analysis
- Test case validation
- User progress tracking
- AI-assisted question formatting
- Chat functionality for programming assistance

## Setup Instructions

### Prerequisites

- Python 3.9+
- Gemini API key
- (Optional) Supabase account for database integration

### Installation

1. Create a virtual environment:
   ```
   python -m venv venv
   ```

2. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Unix/macOS: `source venv/bin/activate`

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the backend directory with the following content:
   ```
   # API Configuration
   API_PORT=8000
   NODE_ENV=development

   # Gemini API
   GEMINI_API_KEY=your_gemini_api_key_here

   # Supabase Configuration (optional)
   SUPABASE_URL=your_supabase_url_here
   SUPABASE_KEY=your_supabase_key_here
   ```

### Running the Server

Start the development server:

```bash
uvicorn main:app --reload
```

The API will be available at http://localhost:8000

## API Documentation

Once the server is running, you can access the auto-generated API documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Testing

Run the test suite:

```bash
pytest
```

Or test just the Gemini integration:

```bash
python test_gemini.py
```

## Implementation Details

The backend follows a modular structure:

- `api/routes/`: API route handlers
- `models/`: Pydantic models for request/response validation
- `utils/`: Utility services (Gemini, Supabase)
- `data/`: JSON files for local data storage
