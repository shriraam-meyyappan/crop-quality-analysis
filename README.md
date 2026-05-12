# Agri Quality Intelligence Platform

A modern, AI-powered agricultural quality assessment web application.

This platform allows inspectors or sampling agents to upload images of agricultural product samples (bags/crops) and use Google Gemini AI to classify quality attributes automatically. It features a dashboard with data-driven insights for farmers using historical grading data.

## System Architecture

The application is split into two parts:
1. **Frontend**: A React application built with Vite, Tailwind CSS, Recharts, and Lucide Icons.
2. **Backend**: A Python FastAPI backend with SQLAlchemy (SQLite by default, ready for PostgreSQL).

## Getting Started

### Prerequisites
- Node.js & npm (for frontend)
- Python 3.9+ (for backend)
- Google Gemini API Key

### 1. Backend Setup

1. Navigate to the root directory.
2. Ensure you have the `GEMINI_API_KEY` environment variable set.
   ```bash
   export GEMINI_API_KEY="your_api_key_here"
   ```
   *(On Windows Command Prompt: `set GEMINI_API_KEY="your_api_key"`, PowerShell: `$env:GEMINI_API_KEY="your_api_key"`)*
3. Install dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
4. Seed the database with mock data and the admin/inspector users:
   ```bash
   python seed.py
   ```
5. Run the FastAPI development server:
   ```bash
   uvicorn main:app --reload
   ```
   The backend will be available at `http://localhost:8000`. You can view the API documentation at `http://localhost:8000/docs`.

### 2. Frontend Setup

1. Open a new terminal and navigate to the `frontend` folder.
2. Install the Node modules:
   ```bash
   npm install
   ```
3. Run the Vite development server:
   ```bash
   npm run dev
   ```
4. Open the provided local URL (usually `http://localhost:5173`) in your browser.

## Default Credentials
- **Username:** `inspector`
- **Password:** `inspector123`

- **Username:** `admin`
- **Password:** `admin123`

## Features

- **AI-Assisted Image Tagging**: Upload an image, and Gemini Vision automatically extracts Grade, Variety, Quality Notes, and Defects, providing a confidence score.
- **Manual Review**: Operators can review and manually adjust the AI's suggestions before persisting to the database.
- **Traceability**: All assessments are stored in a relational database mapping back to the inspector and the uploaded lot sample.
- **Data-Driven Insights Dashboard**: Visualizes the grade distributions, variety trends, and overall metrics using Recharts.

## Folder Structure
```
/backend
  ├── main.py              # FastAPI app setup and routing
  ├── models.py            # SQLAlchemy database schemas
  ├── schemas.py           # Pydantic validation schemas
  ├── database.py          # Database connection
  ├── seed.py              # Script to add test users and sample data
  ├── /routers             # API route controllers
  └── /services            # AI integration logic (vision_service.py)
/frontend
  ├── /src
  │   ├── /components      # Reusable UI elements (Layout)
  │   ├── /pages           # App screens (Dashboard, AssessmentNew, History)
  │   ├── App.tsx          # Router configuration
  │   └── api.ts           # Axios instance with interceptors
  ├── package.json
  └── tailwind.config.js   # Tailwind theme customization
```

## Security Best Practices Implemented
- JWT Authentication for API endpoints.
- Password hashing using bcrypt via `passlib`.
- Role-based models (Admin, Inspector, Farmer).
- Input validation using FastAPI and Pydantic schemas.
