# Mitra

An AI-powered coding practice platform with companion and interview modes.

## Project Structure

```
mitra/
├── backend/                 # Backend server
│   ├── src/
│   │   ├── config/         # Configuration files
│   │   ├── controllers/    # Request handlers
│   │   ├── models/         # Data models
│   │   ├── routes/         # API routes
│   │   ├── services/       # Business logic
│   │   ├── utils/          # Utility functions
│   │   └── index.js        # Entry point
│   └── tests/              # Backend tests
├── frontend/
│   ├── public/             # Static files
│   └── src/
│       ├── components/     # Reusable components
│       │   ├── companion/  # Companion mode components
│       │   └── interview/  # Interview mode components
│       ├── pages/          # Page components
│       ├── services/       # API services
│       ├── styles/         # CSS styles
│       └── utils/          # Utility functions
├── shared/                 # Shared utilities
├── package.json
└── README.md
```

## Features

### Companion Mode
- Problem search and filtering
- Code editor with multiple language support
- Problem description and examples
- Test case execution
- Progress tracking
- User statistics

### Interview Mode (Coming Soon)
- To be implemented

## Setup

1. Install dependencies:
   ```bash
   npm install
   ```

2. Create .env file in root directory:
   ```
   PORT=3000
   NODE_ENV=development
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

## Tech Stack

- Backend: Node.js, Express
- Frontend: React (Coming Soon)
- Code Editor: Monaco Editor
- Problem Data: LeetCode Query API

## Contributing

Please read CONTRIBUTING.md for details on our code of conduct and the process for submitting pull requests.

## License

This project is licensed under the ISC License - see the LICENSE file for details. 