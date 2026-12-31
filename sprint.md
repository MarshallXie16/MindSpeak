# Sprint 1: Core Feature Enhancements

> **Goal**: Enable users to find, reuse, and act on their journal insights
> **Started**: 2024-12-14
> **Target End**: 2024-12-21
> **Status**: ✅ Complete

---

## Sprint Summary

| Status | Count |
|--------|-------|
| ✅ Complete | 5 |
| 🚧 In Progress | 0 |
| ⏳ Not Started | 0 |
| ❌ Blocked | 0 |
| **Total** | 5 |

**Velocity Target**: 5 tasks
**Completed**: 5 tasks

---

## Tasks

### ✅ Complete

#### BUG-001: Fix Admin Endpoint Security Vulnerability
- **Type**: Bug
- **Size**: XS (1-2 hours)
- **Priority**: Critical (Security)
- **Completed**: 2024-12-14

**Changes Made**:
- Added `is_admin` field to User model
- Protected `/hard-delete-all` endpoint with admin check
- Returns 403 if non-admin attempts access
- Created database migration for is_admin column
- Fixed existing bug: `audio_file_path` → `audio_filename`
- Added 2 tests for admin authorization

---

#### T001: Implement Search & Filtering for Entries
- **Type**: Feature
- **Size**: M (4-6 hours)
- **Priority**: Critical
- **Completed**: 2024-12-14

**Changes Made**:
- Backend: Added `/api/entries/search` endpoint with filters
- Full-text search across titles and content
- Date range filtering (start_date, end_date)
- Mood range filtering (mood_min, mood_max)
- Emotion filtering (comma-separated list)
- Pagination support with filters
- Search match info for highlighting
- Frontend: Added `searchEntries` API function
- Frontend: Enhanced EntriesList with filter UI panel
- Added 8 comprehensive tests for search functionality

---

#### T002: Add Text-Based Journaling Entry Creation
- **Type**: Feature
- **Size**: S (3-4 hours)
- **Priority**: High
- **Completed**: 2024-12-14

**Changes Made**:
- Added `entry_type` field to JournalEntry model ('voice' or 'text')
- Created database migration for `entry_type` column
- Added `/api/entries/create-text` endpoint
- Text entries skip Whisper, go directly to Claude for processing
- Added `processing_status` to entry `to_dict()` response
- Created WrittenEntry page (`frontend/src/pages/WrittenEntry.tsx`)
- Word/character count display with validation (10-50,000 chars)
- Added `createTextEntry` function to API service
- Added `/write` route to App.tsx
- Added 5 comprehensive tests for text entry creation
- Fixed SQLAlchemy legacy `Query.get()` warnings

---

#### T003: Implement Basic Entity Extraction (People & Places)
- **Type**: Feature
- **Size**: L (6-8 hours)
- **Priority**: High
- **Completed**: 2024-12-14

**Changes Made**:
- Created Entity and EntryEntity models (`backend/app/models/entity.py`)
- Entity model includes: name, type, normalized_name, mention_count, first/last_mentioned
- EntryEntity junction table links entries to entities with context and sentiment
- Database migration for entities and entry_entities tables
- Added EntityInfo dataclass to base.py service layer
- Enhanced Claude prompt to extract people and places with context/sentiment
- Updated JournalAnalysis to include entities
- Updated AI service to return entities in results
- Added `save_entities_for_entry()` helper in entries route
- Entity saving integrated into both text and audio processing
- Created `/api/entities` endpoints:
  - GET / - List entities (filter by type)
  - GET /:id - Get entity with related entries
  - PUT /:id - Update entity description
  - DELETE /:id - Delete entity
  - GET /summary - Entity counts and top entities
  - GET /entry/:id - Get entities for a specific entry
- Added frontend `entitiesAPI` functions
- 14 comprehensive tests for entity extraction
- Updated conftest.py to clean entity tables between tests

---

#### T004: Add Password Reset Flow
- **Type**: Feature
- **Size**: M (4-5 hours)
- **Priority**: High (Production Blocker)
- **Completed**: 2024-12-14

**Changes Made**:
- Added `reset_token` and `reset_token_expires` fields to User model
- Added methods: `generate_reset_token()`, `verify_reset_token()`, `clear_reset_token()`
- Created database migration for password reset columns
- Added `/api/auth/forgot-password` endpoint (prevents email enumeration)
- Added `/api/auth/reset-password` endpoint (validates token, updates password)
- Added `/api/auth/validate-reset-token` endpoint (frontend token validation)
- Created `ForgotPassword.tsx` page with email input and success state
- Created `ResetPassword.tsx` page with token validation, password form
- Added "Forgot Password" link to Login page
- Added routes in App.tsx for `/forgot-password` and `/reset-password`
- Frontend API functions: `forgotPassword`, `resetPassword`, `validateResetToken`
- 9 comprehensive tests for password reset flow
- Fixed marshmallow validation using `validate.Length(min=8)`

---

### 🚧 In Progress

*No tasks in progress*

---

### ⏳ Not Started

*All tasks complete*

---

### ❌ Blocked

*No blocked tasks*

---

## Stories in Sprint

### US-001: Entry Search & Filtering
**Status**: ✅ Complete
**Tasks**: T001

**User Story**: As a user with many entries, I want to search and filter my journal so I can find specific entries quickly.

---

### US-002: Text Journaling
**Status**: ✅ Complete
**Tasks**: T002

**User Story**: As a user, I want to type entries when I can't record audio, so I can journal in any situation.

---

### US-003: Entity Tracking
**Status**: ✅ Complete
**Tasks**: T003

**User Story**: As a user, I want to see which people and places appear in my journal, so I can discover patterns in my life.

---

### US-004: Account Recovery
**Status**: ✅ Complete
**Tasks**: T004

**User Story**: As a user who forgot my password, I want to reset it via email, so I can regain access to my account.

---

### US-005: Security Fix
**Status**: ✅ Complete
**Tasks**: BUG-001

**User Story**: As an admin, I want destructive endpoints protected, so regular users can't delete all data.

---

## Daily Log

### 2024-12-14

**Completed**:
- Project documentation created in /docs
- Planner analysis completed
- Sprint planned with 5 prioritized tasks

**In Progress**:
- Beginning implementation

**Blockers**:
- None

**Notes**:
- Sprint focuses on user-facing features that provide immediate value
- Entity extraction is the key differentiator feature
- Security bug should be fixed early

---

## Sprint Retrospective

*Fill out at sprint end*

### What Went Well
-

### What Could Improve
-

### Action Items for Next Sprint
- [ ]

### Lessons to Add
-

---

## Next Sprint Preview

Tasks deferred for Sprint 2:
- T005: Async Processing with Celery (Tech Debt - L)
- TECH-002: Rate Limiting (Tech Debt - S)
- Calendar View completion
- Email Verification flow
