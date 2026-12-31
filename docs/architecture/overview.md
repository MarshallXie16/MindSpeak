# Architecture Overview

## System Design Philosophy

MindSpeak follows these architectural principles:

1. **Separation of Concerns** - Clear boundaries between frontend, backend, and AI services
2. **Service Layer Pattern** - Business logic abstracted into services, not in routes
3. **Application Factory** - Flask app created via factory for testing flexibility
4. **Stateless API** - JWT authentication, no server-side sessions

## Technology Stack

### Backend (Python/Flask)

| Component | Technology | Purpose |
|-----------|------------|---------|
| Framework | Flask 3.x | Web framework with blueprints |
| ORM | SQLAlchemy + Flask-SQLAlchemy | Database abstraction |
| Auth | Flask-JWT-Extended | Token-based authentication |
| CORS | Flask-CORS | Cross-origin request handling |
| Migrations | Flask-Migrate (Alembic) | Database versioning |
| Validation | Marshmallow | Request/response schemas |

### Frontend (React/TypeScript)

| Component | Technology | Purpose |
|-----------|------------|---------|
| Framework | React 19 | UI library |
| Language | TypeScript | Type safety |
| Routing | React Router v7 | Client-side navigation |
| HTTP Client | Axios | API requests with interceptors |
| Styling | TailwindCSS | Utility-first CSS |
| Icons | Lucide React | SVG icons |
| Charts | Recharts | Data visualization |
| Audio | Web Audio API | Recording and visualization |

### External Services

| Service | Provider | Purpose |
|---------|----------|---------|
| Speech-to-Text | OpenAI Whisper | Audio transcription |
| AI Processing | Anthropic Claude | Journal analysis |

## Directory Structure

### Backend

```
backend/
├── app.py                      # Entry point
├── config/
│   └── config.py               # Environment configs
├── app/
│   ├── __init__.py             # App factory
│   ├── models/                 # SQLAlchemy models
│   │   ├── __init__.py         # Exports all models
│   │   ├── user.py             # User model + db instance
│   │   ├── entry.py            # JournalEntry model
│   │   ├── user_preferences.py # Preferences model
│   │   └── usage_tracking.py   # Usage limits model
│   ├── routes/                 # API blueprints
│   │   ├── auth.py             # /api/auth/*
│   │   ├── entries.py          # /api/entries/*
│   │   ├── user.py             # /api/user/*
│   │   └── analytics.py        # /api/analytics/*
│   └── services/               # Business logic
│       ├── base.py             # Abstract base classes
│       ├── whisper_transcriber.py
│       ├── claude_processor.py
│       └── journal_ai_service.py
├── migrations/                 # Alembic migrations
├── tests/                      # Pytest tests
└── uploads/                    # Audio file storage
```

### Frontend

```
frontend/
├── public/
├── src/
│   ├── App.tsx                 # Router configuration
│   ├── index.tsx               # Entry point
│   ├── contexts/
│   │   └── AuthContext.tsx     # Global auth state
│   ├── services/
│   │   └── api.ts              # Axios client
│   ├── utils/
│   │   └── audioRecorder.ts    # Recording utilities
│   ├── pages/                  # Route components
│   │   ├── Login.tsx
│   │   ├── Register.tsx
│   │   ├── Dashboard.tsx
│   │   ├── Recording.tsx
│   │   ├── ProcessingEntry.tsx
│   │   ├── EntryEditor.tsx
│   │   ├── EntriesList.tsx
│   │   ├── Profile.tsx
│   │   └── Analytics.tsx
│   ├── components/             # Reusable components
│   │   ├── Layout.tsx
│   │   ├── ProtectedRoute.tsx
│   │   ├── EntryCard.tsx
│   │   ├── AudioVisualizer.tsx
│   │   └── ui/                 # UI primitives
│   └── lib/
│       └── utils.ts            # Helper functions
└── tailwind.config.js
```

## Design Patterns

### Backend Patterns

#### Application Factory Pattern
```python
# app/__init__.py
def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)

    # Register blueprints
    app.register_blueprint(auth.bp, url_prefix='/api/auth')

    return app
```

Allows creating multiple app instances with different configs for testing.

#### Blueprint Pattern
Each route module is a Flask Blueprint, enabling modular code organization:
- `auth.bp` - Authentication endpoints
- `entries.bp` - Journal CRUD
- `user.bp` - Profile management
- `analytics.bp` - Data visualization

#### Service Layer Pattern
Business logic lives in services, not routes:
```python
# routes/entries.py
from app.services.journal_ai_service import get_ai_service

ai_service = get_ai_service()
result = await ai_service.process_audio_entry(audio_path, context)
```

#### Facade Pattern
`JournalAIService` provides a simple interface to complex AI processing:
```python
class JournalAIService:
    def __init__(self):
        self.transcriber = WhisperTranscriber()
        self.processor = ClaudeProcessor()

    async def process_audio_entry(self, audio_path, context):
        # Orchestrates transcription + processing
        pass
```

### Frontend Patterns

#### Context Pattern for Auth
```typescript
// contexts/AuthContext.tsx
const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }) {
  const [user, setUser] = useState<User | null>(null);
  // ... auth logic
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within AuthProvider');
  return context;
}
```

#### Protected Route Pattern
```typescript
// components/ProtectedRoute.tsx
export function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();

  if (loading) return <Loading />;
  if (!user) return <Navigate to="/login" />;

  return children;
}
```

#### Axios Interceptors
```typescript
// services/api.ts
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

## Data Flow

### Authentication Flow

```
1. User submits credentials
2. Backend validates, creates JWT
3. Frontend stores token in localStorage
4. AuthContext updates user state
5. Protected routes become accessible
6. All API requests include Bearer token
7. 401 response triggers logout
```

### Journal Entry Flow

```
1. User clicks "Record" on Dashboard
2. Recording page captures audio (max 2 min)
3. Audio blob uploaded to /api/entries/upload-audio
4. Backend saves file, creates entry (status=pending)
5. Frontend calls /api/entries/:id/process
6. Backend runs AI pipeline:
   a. Whisper transcribes audio
   b. Claude restructures content
   c. Claude extracts mood/emotions/insights
7. Entry updated (status=completed)
8. Frontend displays processed entry
9. User can edit and save changes
```

### Analytics Flow

```
1. User navigates to /analytics
2. Frontend requests all analytics endpoints
3. Backend aggregates data from entries table
4. Charts rendered with Recharts
5. User selects time range (7/30/90 days)
6. Data refetched for selected range
```

## Security Considerations

### Implemented

- Bcrypt password hashing (salt rounds = 12)
- JWT tokens with 24-hour expiration
- CORS restricted to localhost:3000/3001
- Input validation with Marshmallow
- SQLAlchemy ORM prevents SQL injection
- File upload validation (type, size)
- Soft delete preserves user data

### Needed for Production

- Rate limiting (Flask-Limiter)
- HTTPS enforcement
- JWT refresh tokens
- JWT blacklist for logout
- Content Security Policy
- CSRF protection
- Audit logging

## Performance Considerations

### Current Optimizations

- Pagination on entry lists (20/page)
- Database indexes on foreign keys
- JSON responses (no templating)
- Async AI processing (thread pool)

### Future Optimizations

- Redis caching for sessions
- Celery for background jobs
- CDN for static assets
- Database connection pooling
- Audio compression

## Configuration

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| FLASK_ENV | Environment mode | development |
| SECRET_KEY | Flask secret | dev-secret-key |
| JWT_SECRET_KEY | JWT signing key | dev-jwt-secret |
| DATABASE_URL | Database connection | sqlite:///mindspeak.db |
| OPENAI_API_KEY | Whisper API | Required |
| ANTHROPIC_API_KEY | Claude API | Required |
| UPLOAD_FOLDER | Audio storage path | uploads |
| MAX_CONTENT_LENGTH | Max upload size | 10MB |
| JWT_ACCESS_TOKEN_EXPIRES | Token lifetime | 86400 (24h) |

### Configuration Classes

```python
class Config:
    # Base config shared by all environments
    pass

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_ECHO = False

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
```
