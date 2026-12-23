# MechAI – AI-Powered Mechanical Engineering Formula Solver

MechAI is a full-stack web application designed to simplify mechanical engineering calculations through traditional engineering formulas and an AI-powered engineering assistant.

Users can perform engineering calculations using dedicated calculators or describe engineering problems in natural language and receive step-by-step explanations.

## Features

### Engineering Calculators
Includes six engineering calculators:

- **Stress Calculator:** Calculates normal stress using force and cross-sectional area.
- **Strain Calculator:** Calculates strain from changes in length.
- **Young's Modulus Calculator:** Determines Young's modulus from stress and strain.
- **Factor of Safety Calculator:** Calculates the factor of safety using failure strength and working stress.
- **Spring Stiffness Calculator:** Determines spring stiffness using force and deflection.
- **Torsion Calculator:** Calculates polar moment of inertia, maximum shear stress and angle of twist for a solid circular shaft.

### AI Engineering Assistant

- Accepts mechanical engineering questions in natural language.
- Uses an LLM-powered assistant with function calling.
- Executes numerical calculations using Python functions.
- Provides formulas, substitutions and calculation explanations.
- Supports contextual follow-up questions.

### Conversation Management

- Stores conversations using SQLite.
- Retrieves previous conversations.
- Supports creating and deleting conversations.
- Preserves conversation history across page refreshes.

### Additional Features

- Unit conversions.
- Input validation and error handling.
- Responsive React interface.
- Light and dark themes.
- Interactive calculation result displays.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, JavaScript, Vite |
| UI | CSS, Lucide React |
| Backend | Python, FastAPI |
| API Communication | REST APIs, Axios |
| AI Integration | Groq API, OpenAI SDK |
| AI Function Calling | Python calculation functions |
| Database | SQLite |
| Testing | Pytest |

## System Architecture

```text
                 USER
                   |
                   v
          REACT FRONTEND
                   |
             REST API
                   |
                   v
            FASTAPI BACKEND
                   |
          +--------+--------+
          |                 |
          v                 v
   CALCULATOR ROUTES    AI ASSISTANT
          |                 |
          v                 v
   PYTHON CALCULATIONS  GROQ LLM API
          |                 |
          |          Function Calling
          |                 |
          +--------+--------+
                   |
                   v
            CALCULATION RESULTS
                   |
                   v
             REACT FRONTEND

          SQLITE DATABASE
          (Conversation History)
```

## Project Structure

```text
mechanical-formula-solver/
│
├── backend/
│   ├── calculators/
│   │   ├── __init__.py
│   │   └── calculations.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   └── calculators.py
│   │
│   ├── tests/
│   │   └── test_calculators.py
│   │
│   ├── main.py
│   ├── ai_assistant.py
│   ├── database.py
│   ├── requirements.txt
│   ├── .env.example
│   └── .env
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
└── .gitignore
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Git
- Groq API key

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd mechanical-formula-solver
```

### 2. Backend Setup

Open a terminal and navigate to the backend directory.

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` as a reference and configure your API key:

```env
GROQ_API_KEY=your_groq_api_key
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Start the backend:

```bash
uvicorn main:app --reload
```

Backend runs at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal and navigate to the frontend directory.

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the frontend:

```bash
npm run dev
```

Frontend runs at:

`http://localhost:5173`

## API Endpoints

### Engineering Calculators

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/calculate/stress` | Stress calculation |
| POST | `/api/calculate/strain` | Strain calculation |
| POST | `/api/calculate/youngs-modulus` | Young's modulus |
| POST | `/api/calculate/factor-of-safety` | Factor of safety |
| POST | `/api/calculate/spring-stiffness` | Spring stiffness |
| POST | `/api/calculate/torsion` | Shaft torsion |

### AI Assistant

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/assistant/chat` | Process engineering questions |

### Conversation History

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/conversations` | Retrieve all conversations |
| GET | `/api/conversations/{id}` | Retrieve a conversation |
| DELETE | `/api/conversations/{id}` | Delete a conversation |

## Running Tests

The backend uses Pytest for automated testing.

From the backend directory, activate the virtual environment and execute:

```bash
python -m pytest -v
```

The test suite covers:

- Engineering calculator endpoints.
- Unit conversions.
- Invalid and boundary inputs.
- Calculation validation.
- Conversation database operations.
- AI assistant tool execution.
- Mocked AI responses and error handling.

## Engineering Calculation Approach

MechAI separates numerical computation from AI-generated explanations.

The Python calculation functions perform the actual engineering calculations. The AI assistant uses function calling to request these calculations and explain their results.

This approach keeps numerical computation in the application code rather than relying on the language model to generate numerical answers.

## Future Improvements

- PDF export of engineering calculation reports.
- Additional mechanical engineering calculators.
- Expanded automated testing.
- Deployment of the frontend and backend.
- Improved engineering problem-solving capabilities.

## Disclaimer

MechAI is an educational engineering calculation tool. Its results should be independently verified before being used in real-world engineering design or safety-critical applications.


## Application Screenshots

### Dashboard
![MechAI Dashboard](screenshots/dashboard.png)

### Engineering Calculators
![Engineering Calculators](screenshots/calculators.png)

### Torsion Calculator
![Torsion Calculation](screenshots/torsion.png)

### AI Engineering Assistant
![AI Engineering Assistant](screenshots/ai-assistant.png)

### Conversation History
![Conversation History](screenshots/conversation-history.png)
