# Appian Assistant - Web Application

This document describes the web application interface for the Appian Assistant.

## Overview

The web application provides a modern, user-friendly interface for interacting with the Appian Assistant. It includes:

- **Task Submission:** Submit natural language tasks via a web form
- **Real-Time Status:** Watch task processing with live progress updates
- **Dashboard:** View architecture summary and object listing
- **Approval Workflow:** Approve/reject tasks awaiting review (coming soon)

## Architecture

### Backend (FastAPI)

**Location:** `src/appian_assistant/api/`

**Tech Stack:**
- FastAPI for REST API
- Uvicorn as ASGI server
- Pydantic for data validation
- Background tasks for async processing

**API Endpoints:**

```
# Tasks
POST   /api/tasks              # Submit new task
GET    /api/tasks/{job_id}    # Get task status
POST   /api/tasks/{job_id}/approve  # Approve/reject
DELETE /api/tasks/{job_id}    # Delete task

# Objects
GET    /api/objects            # List all objects
GET    /api/objects/{id}       # Get object details
GET    /api/objects/{id}/impact  # Impact analysis
GET    /api/objects/{id}/dependencies  # Dependencies
GET    /api/objects/{id}/dependents    # Dependents

# Architecture
GET    /api/architecture/summary       # Architecture summary
GET    /api/architecture/stats         # Detailed stats
GET    /api/architecture/object-types  # Supported types
GET    /api/architecture/patterns      # Available patterns

# Health
GET    /health                 # Health check
GET    /                       # API info
```

### Frontend (React + TypeScript)

**Location:** `frontend/`

**Tech Stack:**
- React 18 with TypeScript
- Axios for API calls
- Monaco Editor for code display (planned)
- CSS-in-JS for styling

**Components:**
- `TaskSubmission` - Form for submitting tasks
- `TaskStatus` - Real-time status display
- `Dashboard` - Architecture overview
- `App` - Main application shell

## Installation & Setup

### Prerequisites

- Python 3.9+ (backend)
- Node.js 16+ and npm (frontend)
- API keys (Anthropic Claude, OpenAI, or Google Gemini)

### Backend Setup

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements-web.txt
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Add your API keys to .env
   ```

3. **Start the backend server:**
   ```bash
   # Option 1: Using uvicorn directly
   uvicorn appian_assistant.api.main:app --reload --host 0.0.0.0 --port 8000

   # Option 2: Using Python
   python -m appian_assistant.api.main

   # Option 3: Using the CLI (planned)
   appian-assistant web
   ```

   The API will be available at `http://localhost:8000`

   **API Documentation:** `http://localhost:8000/docs` (Swagger UI)

### Frontend Setup

1. **Install Node dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Start the development server:**
   ```bash
   npm start
   ```

   The frontend will be available at `http://localhost:3000`

3. **Build for production:**
   ```bash
   npm run build
   ```

   Builds the app to the `frontend/build/` folder.

## Usage

### Starting Both Services

#### Option 1: Single Terminal (Recommended)

From the project root, run:

```bash
npm start
```

This will start both the backend and frontend services concurrently in a single terminal with colored output.

**Note:** Make sure you have:
1. Installed dependencies: `npm install` (root) and `cd frontend && npm install`
2. Activated your Python virtual environment before running `npm start`
3. Configured your `.env` file with API keys

#### Option 2: Separate Terminals

**Terminal 1 (Backend):**
```bash
uvicorn appian_assistant.api.main:app --reload --port 8000
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm start
```

#### Option 3: Quick Start Scripts

**Windows:**
```bash
.\start-web.bat
```

**Linux/Mac:**
```bash
./start-web.sh
```

**Access:** Open your browser to `http://localhost:3000`

### Using the Web Interface

#### 1. Submit a Task

1. Navigate to the "Submit Task" page (home)
2. Enter your task description in natural language
3. Optional: Choose example tasks to get started
4. Configure options:
   - **Dry Run Mode:** Simulate deployment without actual changes
   - **Auto-Approve:** Skip human review (for testing)
5. Click "Submit Task"

**Example Tasks:**
```
Create an interface called "Customer Dashboard" with KPI cards

Create a multi-step onboarding form with 3 steps

Create an expression rule called "CalculateDiscount"
```

#### 2. Monitor Progress

After submission, the task status appears automatically:
- **Progress Bar:** Shows overall completion (0-100%)
- **Step Indicators:** 6 steps from analysis to deployment
- **Live Updates:** Status refreshes every 2 seconds

**Statuses:**
- `PENDING` - Task queued
- `PROCESSING` - Currently executing
- `AWAITING_APPROVAL` - Needs human review
- `COMPLETED` - Successfully finished
- `FAILED` - Encountered an error
- `REJECTED` - Human reviewer rejected

#### 3. View Results

When complete, results include:
- **Task Intent:** What the system understood
- **Generated Code:** SAIL/expression code preview
- **Deployment Message:** Success/failure details
- **Errors/Warnings:** Any issues encountered

#### 4. Browse Architecture

Navigate to the "Dashboard" tab to see:
- **Total Objects:** Count of all Appian objects
- **Objects by Type:** Breakdown by type
- **Recent Objects:** List of created objects with details

### API Usage (Programmatic)

You can also interact with the API programmatically:

```python
import requests

# Submit a task
response = requests.post('http://localhost:8000/api/tasks', json={
    'task_description': 'Create a KPI dashboard',
    'auto_approve': False,
    'dry_run': True
})
job_id = response.json()['job_id']

# Poll for status
while True:
    status = requests.get(f'http://localhost:8000/api/tasks/{job_id}').json()
    print(f"Status: {status['status']}")

    if status['status'] in ['completed', 'failed']:
        break

    time.sleep(2)

# Get result
result = status['result']
print(f"Generated code: {result['generated_code']}")
```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# LLM Configuration (choose one provider)
ANTHROPIC_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
GEMINI_API_KEY=your_key_here
DEFAULT_LLM_PROVIDER=anthropic  # Options: anthropic, openai, gemini
DEFAULT_MODEL=claude-sonnet-4.0  # Models: claude-sonnet-4.0, gpt-4, gemini-1.5-pro, gemini-1.5-flash

# Appian Configuration
APPIAN_BASE_URL=https://your-instance.appiancloud.com
APPIAN_API_KEY=your_appian_key
APPIAN_VERSION=25.3

# Application Settings
DRY_RUN_MODE=true
REQUIRE_HUMAN_REVIEW=true
MAX_TOKENS=4096
TEMPERATURE=0.7

# Paths
ARCHITECTURE_INDEX_PATH=./data/architecture_index.json
TEMPLATES_PATH=./templates
COMPONENT_LIBRARY_PATH=./component-library
OUTPUT_PATH=./output
```

### Frontend Configuration

Create `frontend/.env`:

```bash
REACT_APP_API_URL=http://localhost:8000/api
```

## Development

### Backend Development

**File Structure:**
```
src/appian_assistant/api/
├── main.py              # FastAPI app
├── models.py            # Pydantic models
├── dependencies.py      # Dependency injection
└── routes/
    ├── tasks.py         # Task endpoints
    ├── objects.py       # Object endpoints
    └── architecture.py  # Architecture endpoints
```

**Adding a New Endpoint:**

1. Add route handler in appropriate file:
   ```python
   @router.get("/my-endpoint")
   async def my_endpoint(assistant: AppianAssistant = Depends(get_assistant)):
       # Implementation
       return {"result": "data"}
   ```

2. Add request/response models in `models.py`

3. Test at `http://localhost:8000/docs`

### Frontend Development

**File Structure:**
```
frontend/src/
├── components/
│   ├── TaskSubmission.tsx
│   ├── TaskStatus.tsx
│   └── Dashboard.tsx
├── services/
│   └── api.ts           # API client
├── types/
│   └── index.ts         # TypeScript types
├── App.tsx              # Main app
└── index.tsx            # Entry point
```

**Adding a New Component:**

1. Create component file:
   ```tsx
   import React from 'react';

   const MyComponent: React.FC = () => {
       return <div>My Component</div>;
   };

   export default MyComponent;
   ```

2. Import in `App.tsx`

3. Add styling (inline or CSS)

## Deployment

### Production Deployment

**Backend (FastAPI):**

```bash
# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn appian_assistant.api.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
```

**Frontend (React):**

```bash
cd frontend
npm run build

# Serve static files with nginx, Apache, or a CDN
```

### Docker Deployment (Coming Soon)

```yaml
# docker-compose.yml
version: '3.8'
services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}

  frontend:
    build: ./frontend
    ports:
      - "3000:80"
```

## Troubleshooting

### Backend Issues

**"Module not found" errors:**
```bash
# Make sure you're in the project root
pip install -e .
```

**"No LLM API key configured":**
- Check `.env` file exists
- Verify API key is set
- Restart the server

**CORS errors:**
- Check `CORSMiddleware` configuration in `main.py`
- Ensure frontend URL is in `allow_origins`

### Frontend Issues

**"Cannot connect to API":**
- Verify backend is running on port 8000
- Check `REACT_APP_API_URL` in `.env`
- Check browser console for errors

**Build errors:**
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

**Type errors:**
```bash
# Ensure types are in sync with backend
# Check frontend/src/types/index.ts
```

## Features Roadmap

### Current (v0.1.0)
- ✅ Task submission via web
- ✅ Real-time status polling
- ✅ Architecture dashboard
- ✅ Object browsing

### Coming Soon
- [ ] WebSocket for live progress streaming
- [ ] Approval workflow UI
- [ ] Code editor with syntax highlighting
- [ ] XML preview and download
- [ ] Task history and search
- [ ] User authentication
- [ ] Multi-user support
- [ ] Redis job queue (replace in-memory)
- [ ] Database persistence (PostgreSQL)

## API Documentation

Full API documentation is available at:
- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

## Security Considerations

⚠️ **Important for Production:**

1. **API Keys:** Store securely, never commit to git
2. **CORS:** Configure specific origins (not `["*"]`)
3. **Authentication:** Add JWT or OAuth
4. **HTTPS:** Use TLS in production
5. **Rate Limiting:** Implement rate limits
6. **Input Validation:** Already handled by Pydantic
7. **Dry-Run Default:** Keep dry-run enabled by default

## Support

For issues or questions:
- Check [PROTOTYPE_README.md](PROTOTYPE_README.md) for general docs
- Review API docs at `/docs`
- Check console logs (browser & server)
- File issues on GitHub

---

**Happy Building! 🚀**
