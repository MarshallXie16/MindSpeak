# Development Setup Guide

## Prerequisites

- **Python 3.11+** - Backend runtime
- **Node.js 18+** - Frontend build tools
- **npm** - Package manager
- **Git** - Version control
- **OpenAI API Key** - For Whisper transcription
- **Anthropic API Key** - For Claude processing

## Quick Start

### 1. Clone Repository

```bash
git clone https://github.com/your-org/mindspeak.git
cd mindspeak
```

### 2. Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# macOS/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env
# Edit .env with your API keys (see below)

# Initialize database
flask db upgrade

# Start development server
python app.py
```

Backend runs at `http://localhost:5000`

### 3. Frontend Setup

```bash
# Open new terminal, navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend runs at `http://localhost:3000`

---

## Environment Configuration

### Backend (.env)

Create `backend/.env` with:

```bash
# Flask
FLASK_ENV=development
SECRET_KEY=your-random-secret-key-here
JWT_SECRET_KEY=your-random-jwt-secret-here

# Database
DATABASE_URL=sqlite:///mindspeak.db

# AI Services (REQUIRED)
OPENAI_API_KEY=sk-your-openai-key
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key

# File Upload
UPLOAD_FOLDER=uploads
MAX_CONTENT_LENGTH=10485760

# JWT
JWT_ACCESS_TOKEN_EXPIRES=86400
```

**Getting API Keys:**

1. **OpenAI**: https://platform.openai.com/api-keys
2. **Anthropic**: https://console.anthropic.com/settings/keys

### Frontend (.env)

Create `frontend/.env` with:

```bash
REACT_APP_API_URL=http://localhost:5000/api
```

---

## Database Management

### Initialize Database

```bash
cd backend
source venv/bin/activate
flask db upgrade
```

### Reset Database (Development Only)

```bash
# Delete existing database
rm instance/mindspeak.db

# Recreate tables
flask db upgrade
```

### Create Migration

After modifying models:

```bash
flask db migrate -m "Description of changes"
flask db upgrade
```

---

## Running Tests

### Backend Tests

```bash
cd backend
source venv/bin/activate
pytest                    # Run all tests
pytest -v                 # Verbose output
pytest tests/test_auth.py # Specific file
pytest --cov=app          # With coverage
```

### Frontend Tests

```bash
cd frontend
npm test                  # Watch mode
npm test -- --coverage    # With coverage
npm test -- --watchAll=false  # CI mode
```

---

## Common Development Tasks

### Create New API Endpoint

1. Add route in appropriate blueprint (`backend/app/routes/`)
2. Update API reference documentation
3. Add frontend API function (`frontend/src/services/api.ts`)
4. Write tests

### Add New Page

1. Create page component (`frontend/src/pages/NewPage.tsx`)
2. Add route in `App.tsx`
3. Add navigation link in `Layout.tsx` if needed
4. Wrap with `ProtectedRoute` if authentication required

### Modify Database Schema

1. Update model in `backend/app/models/`
2. Create migration: `flask db migrate -m "Description"`
3. Apply migration: `flask db upgrade`
4. Update database documentation
5. Write model tests

---

## Troubleshooting

### Backend Won't Start

**Error: "ModuleNotFoundError"**
```bash
# Ensure venv is activated
source venv/bin/activate
pip install -r requirements.txt
```

**Error: "No module named 'config'"**
```bash
# Run from backend directory
cd backend
python app.py
```

**Error: "OPENAI_API_KEY not set"**
```bash
# Check .env file exists and has correct key
cat .env | grep OPENAI
```

### Frontend Won't Start

**Error: "Module not found"**
```bash
# Clean install
rm -rf node_modules package-lock.json
npm install
```

**Error: "Cannot connect to API"**
```bash
# Ensure backend is running on port 5000
# Check REACT_APP_API_URL in .env
```

### CORS Errors

Backend CORS is configured for:
- `http://localhost:3000`
- `http://localhost:3001`
- `http://127.0.0.1:3000`
- `http://127.0.0.1:3001`

If frontend runs on different port, update `app/__init__.py`:
```python
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:YOUR_PORT"]}})
```

### Database Errors

**Error: "Table doesn't exist"**
```bash
flask db upgrade
```

**Error: "Can't connect to database"**
```bash
# Check DATABASE_URL in .env
# For SQLite, ensure directory exists
```

### AI Processing Fails

**Error: "Invalid API key"**
- Verify API keys in .env
- Check for extra spaces or quotes

**Error: "Rate limit exceeded"**
- Wait and retry
- Check API dashboard for usage limits

---

## IDE Setup

### VS Code (Recommended)

**Extensions:**
- Python (Microsoft)
- Pylance
- ES7+ React/Redux/React-Native snippets
- Tailwind CSS IntelliSense
- Prettier

**settings.json:**
```json
{
  "python.defaultInterpreterPath": "./backend/venv/bin/python",
  "python.formatting.provider": "black",
  "editor.formatOnSave": true,
  "[python]": {
    "editor.defaultFormatter": "ms-python.python"
  },
  "[typescript]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  },
  "[typescriptreact]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode"
  }
}
```

### PyCharm

1. Set Python interpreter to `backend/venv/bin/python`
2. Mark `backend` as Sources Root
3. Configure Flask run configuration

---

## Code Style

### Python

- Line length: 120 characters
- Formatter: Black
- Linter: Flake8
- Type hints recommended

```bash
# Format code
pip install black
black backend/

# Lint code
pip install flake8
flake8 backend/
```

### TypeScript/React

- Line length: 100 characters
- Formatter: Prettier
- Linter: ESLint

```bash
# Format code
npm run format  # if configured
npx prettier --write src/

# Lint code
npm run lint    # if configured
```

---

## Deployment Checklist

Before deploying to production:

- [ ] Set `FLASK_ENV=production`
- [ ] Generate secure `SECRET_KEY` and `JWT_SECRET_KEY`
- [ ] Configure PostgreSQL database
- [ ] Set up HTTPS
- [ ] Configure CORS for production domain
- [ ] Set up logging and monitoring
- [ ] Run full test suite
- [ ] Build frontend: `npm run build`
- [ ] Set environment variables on hosting platform

---

## Getting Help

- Check existing documentation in `/docs`
- Review `memory.md` for project context
- Check `lessons.md` for known issues
- Consult `backlog.md` for planned features

For bugs or questions:
1. Check if issue exists in backlog
2. Create detailed bug report if new
3. Include steps to reproduce, expected vs actual behavior
