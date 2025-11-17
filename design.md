# MindSpeak - Technical Design Document

## System Overview

Aurelia is a voice-first journaling application that processes audio recordings through an AI pipeline to create structured journal entries with mood analysis and actionable insights.

## Technical Architecture

### Tech Stack (MVP)

**Frontend:**
- React 18 with JavaScript/TypeScript
- Tailwind CSS with Shadcn/ui components
- React Router for navigation
- Axios for API calls
- WaveSurfer.js for audio visualization

**Backend:**
- Python 3.11+ with Flask
- SQLAlchemy ORM
- Flask-JWT-Extended for authentication
- Celery for async task processing *(Post-MVP)*
- Gunicorn for production server

**Infrastructure:**
- SQLite for database *(PostgreSQL post-MVP)*
- Local file storage for audio *(AWS S3 post-MVP)*
- OpenAI Whisper API for speech-to-text
- Claude 3.7 Sonnet for text processing
- Heroku for deployment *(AWS/GCP post-MVP)*

### System Architecture Diagram

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   React App     │────▶│  Flask API      │────▶│   Database      │
│   (Frontend)    │     │  (Backend)      │     │   (SQLite)      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                               │                          │
                               ▼                          ▼
                        ┌─────────────────┐     ┌─────────────────┐
                        │  Whisper API    │     │  Local Storage  │
                        │  (Transcription)│     │  (Audio Files)  │
                        └─────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌─────────────────┐
                        │  Claude API     │
                        │  (AI Processing)│
                        └─────────────────┘
```

## Database Design

### MVP Schema (SQLite)

```sql
-- Users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1,
    subscription_tier VARCHAR(20) DEFAULT 'free'
);

-- Journal entries table
CREATE TABLE entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title VARCHAR(255),
    raw_transcript TEXT,
    formatted_content TEXT,
    mood_score INTEGER CHECK (mood_score >= 1 AND mood_score <= 10),
    emotions JSON, -- JSON string for SQLite
    insights TEXT,
    audio_filename VARCHAR(255),
    duration_seconds INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- User preferences table
CREATE TABLE user_preferences (
    user_id INTEGER PRIMARY KEY,
    ai_tone VARCHAR(50) DEFAULT 'supportive',
    focus_areas JSON, -- JSON string: ["productivity", "relationships"]
    reminder_enabled BOOLEAN DEFAULT 0,
    reminder_time TIME,
    theme VARCHAR(20) DEFAULT 'light',
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Usage tracking (for free tier limits)
CREATE TABLE usage_tracking (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    entry_count INTEGER DEFAULT 0,
    month_year VARCHAR(7), -- Format: "2024-01"
    last_entry_at TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id),
    UNIQUE(user_id, month_year)
);
```

### Future Schema Additions (PostgreSQL)
```sql
-- Post-MVP additions
-- Insights table for pattern tracking
-- Entry versions for edit history  
-- Tags table for categorization
-- Sharing tokens for therapist access
```

## API Design

### Authentication Endpoints

```python
POST /api/auth/register
Body: { email, password, name }
Response: { token, user: { id, email, name } }

POST /api/auth/login
Body: { email, password }
Response: { token, user: { id, email, name } }

POST /api/auth/refresh
Headers: { Authorization: "Bearer <refresh_token>" }
Response: { token }

POST /api/auth/logout
Headers: { Authorization: "Bearer <token>" }
Response: { message: "Logged out successfully" }
```

### Journal Entry Endpoints

```python
POST /api/entries/upload-audio
Headers: { Authorization: "Bearer <token>" }
Body: FormData { audio: File, duration: number }
Response: { entry_id, status: "processing" }

GET /api/entries
Headers: { Authorization: "Bearer <token>" }
Query: { page, limit, start_date, end_date }
Response: { entries: [...], total, page, limit }

GET /api/entries/:id
Headers: { Authorization: "Bearer <token>" }
Response: { entry object }

PUT /api/entries/:id
Headers: { Authorization: "Bearer <token>" }
Body: { title, formatted_content, mood_score }
Response: { entry object }

DELETE /api/entries/:id
Headers: { Authorization: "Bearer <token>" }
Response: { message: "Entry deleted" }

POST /api/entries/:id/regenerate
Headers: { Authorization: "Bearer <token>" }
Body: { section: "insights" | "formatting", custom_prompt? }
Response: { entry object }
```

### User Management Endpoints

```python
GET /api/user/profile
Headers: { Authorization: "Bearer <token>" }
Response: { user object with preferences }

PUT /api/user/preferences
Headers: { Authorization: "Bearer <token>" }
Body: { ai_tone, focus_areas, theme }
Response: { preferences object }

GET /api/user/usage
Headers: { Authorization: "Bearer <token>" }
Response: { entries_this_month, limit, subscription_tier }
```

## Core Features Implementation

### 1. Voice Recording Flow (Updated)

#### Entry Creation Flow
1. **New Entry Button** - Prominent button on dashboard/nav
2. **Entry Type Selection** - Modal/dropdown with options:
   - 🎙️ Voice Recording (default)
   - ✍️ Written Entry
3. **Recording Interface**:
   - Large record button with visual feedback
   - Real-time audio waveform visualization
   - Timer display (0:00 / 2:00 limit)
   - Stop button (appears during recording)
   - Cancel option

#### Recording States
```typescript
interface RecordingState {
  status: 'idle' | 'recording' | 'processing' | 'transcribing' | 'analyzing' | 'complete' | 'error';
  duration: number;
  audioBlob?: Blob;
  transcription?: string;
  processedEntry?: JournalEntry;
}
```

#### Audio Recording Component
```javascript
// Audio recording manager with visualization
class AudioRecorder {
    constructor(maxDuration = 120) { // 2 minutes
        this.maxDuration = maxDuration;
        this.mediaRecorder = null;
        this.audioChunks = [];
        this.visualizer = null;
        this.startTime = null;
    }

    async startRecording() {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        this.mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm' });
        this.audioChunks = [];
        this.startTime = Date.now();
        
        this.mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                this.audioChunks.push(event.data);
            }
        };
        
        this.mediaRecorder.start(100); // Collect data every 100ms
        this.startTimer();
        this.initializeVisualizer(stream);
    }

    stopRecording() {
        return new Promise((resolve) => {
            this.mediaRecorder.onstop = () => {
                const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' });
                const duration = (Date.now() - this.startTime) / 1000;
                resolve({ audioBlob, duration });
            };
            this.mediaRecorder.stop();
            this.cleanup();
        });
    }
    
    cleanup() {
        if (this.mediaRecorder && this.mediaRecorder.stream) {
            this.mediaRecorder.stream.getTracks().forEach(track => track.stop());
        }
    }
}
```

### 2. AI Processing Pipeline (Backend)

#### Processing Flow
1. **Audio Upload** → Save to local storage
2. **Transcription** → OpenAI Whisper API
3. **Restructuring** → Claude API for formatting
4. **Analysis** → Extract mood, emotions, insights
5. **User Review** → Allow editing before final save

```python
# AI processing service with detailed stages
class JournalProcessor:
    def __init__(self):
        self.whisper_client = WhisperClient()
        self.claude_client = ClaudeClient()
    
    def process_audio_pipeline(self, audio_file_path, user_id):
        """Complete AI processing pipeline with status updates"""
        try:
            # Get user preferences and goals
            user = User.query.get(user_id)
            preferences = user.preferences
            
            # Step 1: Transcribe audio
            yield {'status': 'transcribing', 'progress': 25}
            transcript = self.whisper_client.transcribe(audio_file_path)
            
            # Step 2: Restructure with Claude
            yield {'status': 'restructuring', 'progress': 50}
            restructured = self._restructure_transcript(
                transcript, 
                preferences.custom_ai_instructions,
                preferences.goals
            )
            
            # Step 3: Analyze for mood and insights
            yield {'status': 'analyzing', 'progress': 75}
            analysis = self._analyze_entry(restructured['content'], transcript)
            
            # Step 4: Combine results
            yield {
                'status': 'complete',
                'progress': 100,
                'result': {
                    'raw_transcript': transcript,
                    'formatted_content': restructured['content'],
                    'title': restructured['title'],
                    'mood_score': analysis['mood_score'],
                    'emotions': analysis['emotions'],
                    'insights': analysis['insights']
                }
            }
            
        except Exception as e:
            yield {'status': 'error', 'error': str(e)}
    
    def _restructure_transcript(self, transcript, custom_instructions, goals):
        """Restructure raw transcript into coherent journal entry"""
        prompt = f"""
        Transform this voice journal transcript into a well-structured journal entry.
        
        TRANSCRIPT:
        {transcript}
        
        USER GOALS:
        {self._format_goals(goals)}
        
        {f"CUSTOM INSTRUCTIONS: {custom_instructions}" if custom_instructions else ""}
        
        REQUIREMENTS:
        1. Create a concise, descriptive title (max 50 chars)
        2. Rewrite the transcript as a coherent journal entry:
           - Fix grammar and flow while preserving the user's voice
           - Organize thoughts logically
           - Keep the personal tone and emotions
           - DO NOT add content that wasn't in the original
        3. Keep the entry authentic - this is their journal, not an essay
        
        Return as JSON:
        {{
            "title": "...",
            "content": "..."
        }}
        """
        
        response = self.claude_client.process(prompt)
        return json.loads(response)
    
    def _analyze_entry(self, formatted_content, original_transcript):
        """Analyze entry for mood, emotions, and insights"""
        prompt = f"""
        Analyze this journal entry for emotional content and insights.
        
        JOURNAL ENTRY:
        {formatted_content}
        
        ORIGINAL THOUGHTS:
        {original_transcript}
        
        Provide:
        1. Mood score (1-10, where 1=very negative, 10=very positive)
        2. Top 3 emotions with confidence (0-1)
        3. 2-3 actionable insights based on what they shared
        
        Return as JSON:
        {{
            "mood_score": 7,
            "emotions": [
                {{"name": "hopeful", "confidence": 0.8}},
                {{"name": "anxious", "confidence": 0.6}},
                {{"name": "determined", "confidence": 0.5}}
            ],
            "insights": [
                "You seem to be processing work stress through physical activity, which is a healthy coping mechanism.",
                "Consider scheduling dedicated worry time to prevent anxiety from spreading throughout your day."
            ]
        }}
        """
        
        response = self.claude_client.process(prompt)
        return json.loads(response)
```

### 3. Entry Editor Component (Frontend)

```javascript
// Rich text editor for journal entries
const JournalEditor = ({ entry, onSave, onCancel }) => {
    const [isEditing, setIsEditing] = useState(false);
    const [editedEntry, setEditedEntry] = useState(entry);
    
    const handleSectionEdit = (section, newContent) => {
        setEditedEntry({
            ...editedEntry,
            [section]: newContent
        });
    };
    
    const handleAIRegenerate = async (section) => {
        const response = await api.regenerateSection(entry.id, section);
        setEditedEntry({
            ...editedEntry,
            [section]: response.data[section]
        });
    };
    
    return (
        <div className="journal-entry-editor">
            <div className="entry-header">
                <EditableField
                    value={editedEntry.title}
                    onChange={(val) => handleSectionEdit('title', val)}
                    className="text-2xl font-bold"
                />
                <MoodSelector
                    value={editedEntry.mood_score}
                    onChange={(val) => handleSectionEdit('mood_score', val)}
                />
            </div>
            
            <div className="entry-content">
                <RichTextEditor
                    content={editedEntry.formatted_content}
                    onChange={(val) => handleSectionEdit('formatted_content', val)}
                />
            </div>
            
            <div className="entry-insights">
                <h3>AI Insights</h3>
                <EditableInsights
                    insights={editedEntry.insights}
                    onRegenerate={() => handleAIRegenerate('insights')}
                />
            </div>
        </div>
    );
};
```

### 4. Calendar View Implementation

```javascript
// Calendar component for entry browsing
const JournalCalendar = ({ entries, onDateSelect }) => {
    const [currentMonth, setCurrentMonth] = useState(new Date());
    
    const getEntriesForDate = (date) => {
        return entries.filter(entry => 
            isSameDay(new Date(entry.created_at), date)
        );
    };
    
    const getDayMoodColor = (date) => {
        const dayEntries = getEntriesForDate(date);
        if (dayEntries.length === 0) return 'transparent';
        
        const avgMood = dayEntries.reduce((sum, e) => sum + e.mood_score, 0) / dayEntries.length;
        
        // Mood color gradient
        if (avgMood >= 8) return '#22c55e'; // green
        if (avgMood >= 6) return '#3b82f6'; // blue
        if (avgMood >= 4) return '#f59e0b'; // amber
        return '#ef4444'; // red
    };
    
    return (
        <div className="calendar-container">
            {/* Calendar implementation */}
        </div>
    );
};
```

## Security & Privacy (MVP)

### MVP Security Measures
1. **Authentication:** JWT tokens with 24-hour expiration
2. **Password Security:** Bcrypt hashing with salt rounds = 12
3. **API Rate Limiting:** 100 requests per minute per user
4. **File Upload Validation:** Max 10MB, audio formats only
5. **SQL Injection Prevention:** Parameterized queries via SQLAlchemy

### Future Security Enhancements *(Post-MVP)*
- End-to-end encryption for journal entries
- 2FA authentication
- HIPAA compliance for healthcare partnerships
- Zero-knowledge architecture option
- Audit logging for all data access

## Performance Optimization

### MVP Optimizations
1. **Lazy Loading:** Paginate entries list (20 per page)
2. **Audio Compression:** Convert to MP3 before storage
3. **Caching:** Browser cache for static assets
4. **Database Indexing:** Index on user_id and created_at

### Future Optimizations *(Post-MVP)*
- CDN for static assets
- Redis caching for frequently accessed data
- Background job processing with Celery
- Database read replicas

## Development Roadmap

### Phase 1: Foundation (Week 1-2) ✅ COMPLETE
**Goal:** Basic authentication and project structure

- [x] Set up React project with Tailwind and Shadcn/ui
- [x] Set up Flask backend with SQLAlchemy
- [x] Implement user registration/login endpoints
- [x] Create JWT authentication middleware
- [x] Build basic UI layout and navigation
- [x] Set up development database (SQLite)

### Phase 2: Core Recording (Week 3-4) ✅ COMPLETE
**Goal:** Voice recording and storage

- [x] Implement audio recording component
- [x] Add audio visualization during recording
- [x] Create file upload endpoint
- [x] Implement local file storage
- [x] Add recording duration limit (2 minutes)
- [x] Build recording UI with controls

### Phase 3: AI Integration (Week 5-6) ✅ COMPLETE
**Goal:** Transcription and AI processing

- [x] Integrate Whisper API for transcription
- [x] Implement Claude API integration
- [x] Create AI prompt templates
- [x] Build processing pipeline
- [x] Add job status tracking
- [x] Create loading states in UI

### Phase 4: Entry Management (Week 7-8)
**Goal:** CRUD operations for journal entries

- [ ] Build entry list view
- [ ] Create entry detail view
- [ ] Implement entry editing
- [ ] Add mood visualization
- [ ] Build search functionality
- [ ] Create entry deletion with soft delete

### Phase 5: User Experience (Week 9-10)
**Goal:** Polish core features

- [ ] Implement calendar view
- [ ] Add user preferences
- [ ] Create onboarding flow
- [ ] Build usage tracking for free tier
- [ ] Add export functionality (JSON/PDF)
- [ ] Implement error handling and feedback

### Phase 6: MVP Polish (Week 11-12)
**Goal:** Production readiness

- [ ] Add comprehensive error handling
- [ ] Implement rate limiting
- [ ] Create admin dashboard (basic)
- [ ] Write API documentation
- [ ] Set up production deployment
- [ ] Conduct security audit
- [ ] Performance testing

### Post-MVP Features
1. **Month 4:** Mobile responsive design, advanced analytics
2. **Month 5:** Subscription billing, email notifications
3. **Month 6:** Therapist sharing, data export API
4. **Month 7:** Mobile app development
5. **Month 8:** Voice commands, offline mode

## Testing Strategy

### MVP Testing
1. **Unit Tests:** Core business logic (80% coverage)
2. **Integration Tests:** API endpoints
3. **Manual Testing:** UI flows and edge cases
4. **Performance Testing:** 100 concurrent users

### Test Data
- Mock audio files for development
- Synthetic journal entries for UI testing
- Multiple user accounts with various subscription tiers

## Deployment Strategy

### MVP Deployment
1. **Frontend:** Vercel or Netlify
2. **Backend:** Heroku with Gunicorn
3. **Database:** Heroku Postgres addon
4. **Monitoring:** Basic error logging

### Production Deployment *(Post-MVP)*
1. **Frontend:** CloudFlare + S3
2. **Backend:** AWS ECS or Google Cloud Run
3. **Database:** AWS RDS or Google Cloud SQL
4. **Monitoring:** Sentry, DataDog, CloudWatch

## Conclusion

This technical design provides a solid foundation for building Aurelia's MVP while maintaining flexibility for future enhancements. The focus is on delivering core value quickly while maintaining code quality and user experience standards.