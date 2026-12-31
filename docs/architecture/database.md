# Database Schema

## Overview

MindSpeak uses SQLAlchemy ORM with SQLite for development and PostgreSQL for production.

## Entity Relationship Diagram

```
┌─────────────────────────┐
│         users           │
├─────────────────────────┤
│ id (PK)                 │
│ email                   │
│ username                │
│ password_hash           │
│ ...                     │
└───────────┬─────────────┘
            │ 1
            │
            │ has many
            │
    ┌───────┼───────┬─────────────────────┐
    │       │       │                     │
    ▼ *     ▼ 1     ▼ *                   ▼ *
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ journal_entries │ │user_preferences │ │ usage_tracking  │
├─────────────────┤ ├─────────────────┤ ├─────────────────┤
│ id (PK)         │ │ user_id (PK,FK) │ │ id (PK)         │
│ user_id (FK)    │ │ goals           │ │ user_id (FK)    │
│ title           │ │ theme           │ │ month_year      │
│ raw_transcript  │ │ ...             │ │ entry_count     │
│ ...             │ └─────────────────┘ │ ...             │
└─────────────────┘                     └─────────────────┘
```

## Tables

### users

Stores user accounts and profile information.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PK, AUTO | Primary key |
| email | VARCHAR(255) | UNIQUE, NOT NULL | Login email |
| username | VARCHAR(100) | UNIQUE | Optional username |
| password_hash | VARCHAR(255) | NOT NULL | Bcrypt hash |
| created_at | TIMESTAMP | DEFAULT NOW | Account creation |
| updated_at | TIMESTAMP | AUTO UPDATE | Last modification |
| last_login_at | TIMESTAMP | | Last login time |
| is_active | BOOLEAN | DEFAULT TRUE | Account enabled |
| is_verified | BOOLEAN | DEFAULT FALSE | Email verified |
| verification_token | VARCHAR(255) | | Email verification |
| verification_sent_at | TIMESTAMP | | Token sent time |
| subscription_tier | VARCHAR(20) | DEFAULT 'free' | Plan level |
| subscription_expires_at | TIMESTAMP | | Premium expiry |
| first_name | VARCHAR(100) | | Profile |
| last_name | VARCHAR(100) | | Profile |
| display_name | VARCHAR(100) | | Shown in UI |
| avatar_url | VARCHAR(500) | | Profile picture |
| bio | TEXT | | About me |
| timezone | VARCHAR(50) | DEFAULT 'UTC' | User timezone |
| locale | VARCHAR(10) | DEFAULT 'en' | Language |
| is_public | BOOLEAN | DEFAULT FALSE | Public profile |
| share_token | VARCHAR(255) | UNIQUE | Therapist sharing |
| email_notifications | BOOLEAN | DEFAULT TRUE | Email prefs |
| push_notifications | BOOLEAN | DEFAULT FALSE | Push prefs |
| beta_features | BOOLEAN | DEFAULT FALSE | Beta access |
| two_factor_enabled | BOOLEAN | DEFAULT FALSE | 2FA status |
| two_factor_secret | VARCHAR(255) | | 2FA secret |
| failed_login_attempts | INTEGER | DEFAULT 0 | Security |
| locked_until | TIMESTAMP | | Account lock |

**Indexes:**
- Primary key on `id`
- Unique index on `email`
- Unique index on `username`
- Unique index on `share_token`

**Relationships:**
- Has many `journal_entries`
- Has one `user_preferences`
- Has many `usage_tracking`

---

### journal_entries

Stores voice journal entries with AI-processed content.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PK, AUTO | Primary key |
| user_id | INTEGER | FK, NOT NULL | Owner user |
| title | VARCHAR(255) | | Entry title |
| raw_transcript | TEXT | | Whisper output |
| formatted_content | TEXT | | Claude output |
| mood_score | INTEGER | CHECK 1-10 | Mood rating |
| emotions | JSON | | Emotion array |
| insights | TEXT | | AI insights |
| audio_filename | VARCHAR(255) | | Audio file reference |
| processing_status | VARCHAR(20) | DEFAULT 'pending' | Processing state |
| created_at | TIMESTAMP | DEFAULT NOW | Creation time |
| updated_at | TIMESTAMP | AUTO UPDATE | Last edit |
| entry_date | TIMESTAMP | DEFAULT NOW | Entry date |
| is_deleted | BOOLEAN | DEFAULT FALSE | Soft delete |
| deleted_at | TIMESTAMP | | Deletion time |

**Processing Status Values:**
- `pending` - Uploaded, awaiting processing
- `processing` - AI pipeline running
- `completed` - Successfully processed
- `error` - Processing failed

**Emotions JSON Format:**
```json
[
  {"name": "anxious", "confidence": 0.8},
  {"name": "hopeful", "confidence": 0.6},
  {"name": "determined", "confidence": 0.5}
]
```

**Indexes:**
- Primary key on `id`
- Index on `user_id`
- Index on `created_at`
- Index on `entry_date`

**Relationships:**
- Belongs to `users` (via user_id)

---

### user_preferences

Stores user settings and personalization options.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| user_id | INTEGER | PK, FK | User ID (1:1) |
| custom_ai_instructions | TEXT | | AI personality |
| goals | JSON | | Personal goals |
| reminder_enabled | BOOLEAN | DEFAULT FALSE | Daily reminders |
| reminder_time | TIME | | Reminder time |
| reminder_days | JSON | | Days of week |
| theme | VARCHAR(20) | DEFAULT 'light' | UI theme |
| current_streak | INTEGER | DEFAULT 0 | Current streak |
| longest_streak | INTEGER | DEFAULT 0 | Best streak |
| last_entry_date | DATE | | Last journal date |

**Goals JSON Format:**
```json
[
  {"id": 1, "text": "Practice mindfulness", "created_at": "2024-12-01T10:00:00"},
  {"id": 2, "text": "Improve work-life balance", "created_at": "2024-12-05T15:30:00"}
]
```

**Reminder Days JSON Format:**
```json
["monday", "tuesday", "wednesday", "thursday", "friday"]
```

**Relationships:**
- Belongs to `users` (via user_id, 1:1)

---

### usage_tracking

Tracks monthly usage for subscription limits.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PK, AUTO | Primary key |
| user_id | INTEGER | FK, NOT NULL | User ID |
| entry_count | INTEGER | DEFAULT 0 | Entries this month |
| month_year | VARCHAR(7) | | Format: YYYY-MM |
| last_entry_at | TIMESTAMP | | Last entry time |

**Constraints:**
- Unique constraint on `(user_id, month_year)`

**Usage Limits by Tier:**
- Free: 5 entries/month
- Premium: Unlimited
- Pro: Unlimited

**Relationships:**
- Belongs to `users` (via user_id)

---

## Model Methods

### User Model

```python
user.set_password(password)     # Hash and set password
user.check_password(password)   # Verify password
user.get_display_name()         # Returns display_name or fallbacks
user.to_dict()                  # Serialize for API response
```

### JournalEntry Model

```python
entry.soft_delete()                              # Soft delete
entry.restore()                                  # Restore from trash
entry.get_mood_emoji()                           # Returns emoji for mood
entry.get_word_count()                           # Word count of content
entry.get_top_emotions(limit=3)                  # Top N emotions
entry.to_dict(include_content=True)              # Serialize
JournalEntry.get_active_entries(user_id, ...)    # Query non-deleted
JournalEntry.get_entries_by_date_range(...)      # Date range query
```

### UserPreferences Model

```python
preferences.update_streak(entry_date)    # Update streak counters
```

### UsageTracking Model

```python
UsageTracking.get_or_create_current_month(user_id)  # Get/create record
usage.can_create_entry(subscription_tier)            # Check limits
usage.increment_usage()                              # Increment counter
```

---

## Migrations

Migrations are managed with Flask-Migrate (Alembic).

### Commands

```bash
# Create migration after model changes
flask db migrate -m "Description of changes"

# Apply pending migrations
flask db upgrade

# Rollback last migration
flask db downgrade

# Show migration history
flask db history
```

### Existing Migrations

1. `680d84a1fd26_initial_migration.py` - Initial schema
2. `de18d050a90f_add_processing_status.py` - Add processing_status column

---

## Query Examples

### Get user's recent entries

```python
entries = JournalEntry.query.filter_by(
    user_id=user_id,
    is_deleted=False
).order_by(JournalEntry.created_at.desc()).limit(10).all()
```

### Get mood average

```python
from sqlalchemy import func

avg_mood = db.session.query(func.avg(JournalEntry.mood_score)).filter(
    JournalEntry.user_id == user_id,
    JournalEntry.is_deleted == False,
    JournalEntry.mood_score.isnot(None)
).scalar()
```

### Get entries by date range

```python
entries = JournalEntry.query.filter(
    JournalEntry.user_id == user_id,
    JournalEntry.is_deleted == False,
    JournalEntry.entry_date >= start_date,
    JournalEntry.entry_date <= end_date
).all()
```

### Check usage limits

```python
from app.models import UsageTracking, User

usage = UsageTracking.get_or_create_current_month(user_id)
user = User.query.get(user_id)

if usage.can_create_entry(user.subscription_tier):
    # Allow entry creation
    usage.increment_usage()
```
