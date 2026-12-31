# API Reference

Base URL: `http://localhost:5000/api`

## Authentication

All protected endpoints require a JWT token in the Authorization header:
```
Authorization: Bearer <token>
```

---

## Auth Endpoints

### POST /auth/register

Create a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "minimum8chars",
  "username": "optional_username"
}
```

**Validation:**
- Email: Valid email format, unique
- Password: Minimum 8 characters
- Username: Optional, unique if provided

**Response (201):**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "optional_username",
    "display_name": "optional_username",
    "subscription_tier": "free",
    "is_active": true,
    "is_verified": false
  }
}
```

**Errors:**
- 400: Invalid email or password format
- 409: Email or username already exists

---

### POST /auth/login

Authenticate an existing user.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response (200):**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "username",
    "display_name": "Display Name",
    "subscription_tier": "free",
    "is_active": true,
    "is_verified": false
  }
}
```

**Errors:**
- 400: Missing email or password
- 401: Invalid credentials
- 403: Account deactivated

---

### GET /auth/me

Get current authenticated user.

**Headers:** Authorization required

**Response (200):**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "username",
    "display_name": "Display Name",
    "subscription_tier": "free",
    "is_active": true,
    "is_verified": false,
    "avatar_url": null,
    "timezone": "UTC",
    "locale": "en"
  }
}
```

**Errors:**
- 401: Invalid or missing token

---

### POST /auth/logout

Logout (placeholder for JWT blacklist).

**Headers:** Authorization required

**Response (200):**
```json
{
  "message": "Logged out successfully"
}
```

---

## Entries Endpoints

### POST /entries/upload-audio

Upload audio file to create a new journal entry.

**Headers:**
- Authorization required
- Content-Type: multipart/form-data

**Form Data:**
- `audio`: Audio file (webm, mp3, wav, m4a, ogg)
- `duration`: Recording duration in seconds

**Validation:**
- File format: wav, mp3, webm, m4a, ogg
- Duration: 5-120 seconds
- Size: Max 10MB
- Free tier: Max 5 entries/month

**Response (201):**
```json
{
  "entry_id": 123,
  "status": "processing",
  "message": "Audio uploaded successfully"
}
```

**Errors:**
- 400: No file, invalid format, too short/long
- 403: Monthly limit reached (free tier)

---

### POST /entries/:id/process

Trigger AI processing for a pending entry.

**Headers:** Authorization required

**Response (200):**
```json
{
  "entry_id": 123,
  "status": "completed",
  "message": "Processing completed successfully",
  "result": {
    "raw_transcript": "Um so today I was thinking about...",
    "title": "Reflecting on Work Stress",
    "formatted_content": "Today I found myself thinking about...",
    "mood_score": 6,
    "emotions": [
      {"name": "anxious", "confidence": 0.8},
      {"name": "hopeful", "confidence": 0.6}
    ],
    "insights": [
      "Consider scheduling breaks during work.",
      "Your stress patterns seem tied to deadlines."
    ]
  }
}
```

**Errors:**
- 404: Entry not found
- 400: Already processed
- 500: AI processing failed

---

### GET /entries

Get paginated list of user's entries.

**Headers:** Authorization required

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 20, max: 100)

**Response (200):**
```json
{
  "entries": [
    {
      "id": 123,
      "user_id": 1,
      "title": "Morning Reflection",
      "mood_score": 7,
      "mood_emoji": "😄",
      "emotions": [...],
      "top_emotions": [...],
      "created_at": "2024-12-14T10:30:00",
      "updated_at": "2024-12-14T10:35:00",
      "entry_date": "2024-12-14T10:30:00",
      "has_audio": true,
      "word_count": 150
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 45,
    "pages": 3
  }
}
```

---

### GET /entries/:id

Get a single entry with full content.

**Headers:** Authorization required

**Response (200):**
```json
{
  "entry": {
    "id": 123,
    "user_id": 1,
    "title": "Morning Reflection",
    "raw_transcript": "...",
    "formatted_content": "...",
    "insights": "...",
    "mood_score": 7,
    "mood_emoji": "😄",
    "emotions": [...],
    "top_emotions": [...],
    "created_at": "2024-12-14T10:30:00",
    "updated_at": "2024-12-14T10:35:00",
    "entry_date": "2024-12-14T10:30:00",
    "has_audio": true,
    "word_count": 150
  }
}
```

**Errors:**
- 404: Entry not found

---

### PUT /entries/:id

Update an entry's content.

**Headers:** Authorization required

**Request Body:**
```json
{
  "title": "Updated Title",
  "formatted_content": "Updated content...",
  "mood_score": 8,
  "emotions": [...],
  "insights": "..."
}
```

All fields are optional.

**Response (200):**
```json
{
  "message": "Entry updated successfully",
  "entry": {...}
}
```

**Errors:**
- 404: Entry not found

---

### DELETE /entries/:id

Soft delete an entry.

**Headers:** Authorization required

**Response (200):**
```json
{
  "message": "Entry deleted successfully"
}
```

**Errors:**
- 404: Entry not found

---

### GET /entries/stats

Get dashboard statistics.

**Headers:** Authorization required

**Response (200):**
```json
{
  "stats": {
    "total_entries": 45,
    "current_streak": 7,
    "this_month": 12,
    "mood_average": 6.5
  },
  "recent_entries": [
    {...}, {...}, {...}, {...}, {...}
  ]
}
```

---

### GET /entries/trash

Get soft-deleted entries.

**Headers:** Authorization required

**Response (200):**
```json
{
  "entries": [...],
  "count": 3
}
```

---

### DELETE /entries/hard-delete-all

Permanently delete all soft-deleted entries.

**Headers:** Authorization required

**Response (200):**
```json
{
  "message": "Successfully hard deleted 3 entries",
  "deleted_count": 3
}
```

---

### POST /entries/fix-streaks

Recalculate streak tracking from entry history.

**Headers:** Authorization required

**Response (200):**
```json
{
  "message": "Streak recalculated successfully",
  "current_streak": 7,
  "longest_streak": 14,
  "total_entries": 45
}
```

---

## User Endpoints

### GET /user/profile

Get user profile.

**Headers:** Authorization required

**Response (200):**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "username",
    "display_name": "Display Name",
    "first_name": "First",
    "last_name": "Last",
    "bio": "About me...",
    "avatar_url": null,
    "timezone": "UTC",
    "locale": "en",
    "subscription_tier": "free"
  }
}
```

---

### PUT /user/profile

Update user profile.

**Headers:** Authorization required

**Request Body:**
```json
{
  "display_name": "New Name",
  "timezone": "America/New_York",
  "locale": "en"
}
```

---

### GET /user/preferences

Get user preferences.

**Headers:** Authorization required

**Response (200):**
```json
{
  "preferences": {
    "custom_ai_instructions": "Keep it brief",
    "goals": [
      {"id": 1, "text": "Be more mindful", "created_at": "..."}
    ],
    "reminder_enabled": false,
    "reminder_time": "09:00",
    "reminder_days": ["monday", "wednesday", "friday"],
    "theme": "light",
    "current_streak": 7,
    "longest_streak": 14
  }
}
```

---

### PUT /user/preferences

Update user preferences.

**Headers:** Authorization required

**Request Body:**
```json
{
  "custom_ai_instructions": "Focus on work-life balance",
  "reminder_enabled": true,
  "reminder_time": "09:00",
  "theme": "dark"
}
```

---

### POST /user/preferences/goals

Add a new goal.

**Headers:** Authorization required

**Request Body:**
```json
{
  "text": "Practice gratitude daily"
}
```

**Response (201):**
```json
{
  "message": "Goal added successfully",
  "goal": {
    "id": 2,
    "text": "Practice gratitude daily",
    "created_at": "2024-12-14T10:30:00"
  }
}
```

---

### DELETE /user/preferences/goals/:id

Remove a goal.

**Headers:** Authorization required

**Response (200):**
```json
{
  "message": "Goal removed successfully"
}
```

---

## Analytics Endpoints

### GET /analytics/mood-history

Get mood trends over time.

**Headers:** Authorization required

**Query Parameters:**
- `days`: Time range - 7, 30, or 90 (default: 30)

**Response (200):**
```json
{
  "data": [
    {
      "date": "2024-12-01",
      "avg_mood": 6.5,
      "entry_count": 2,
      "min_mood": 5,
      "max_mood": 8
    },
    ...
  ],
  "summary": {
    "overall_avg": 6.8,
    "total_entries": 25,
    "days_with_entries": 18,
    "trend": "improving"
  }
}
```

Trend values: `improving`, `declining`, `stable`, `insufficient_data`, `no_data`

---

### GET /analytics/emotion-trends

Get emotion frequency distribution.

**Headers:** Authorization required

**Query Parameters:**
- `days`: Time range (default: 30)

**Response (200):**
```json
{
  "emotions": [
    {
      "name": "anxious",
      "count": 15,
      "percentage": 25.5,
      "avg_confidence": 0.75
    },
    {
      "name": "hopeful",
      "count": 12,
      "percentage": 20.3,
      "avg_confidence": 0.68
    },
    ...
  ],
  "total_emotion_mentions": 59,
  "unique_emotions": 8
}
```

---

### GET /analytics/mood-by-weekday

Get average mood by day of week.

**Headers:** Authorization required

**Query Parameters:**
- `days`: Time range for analysis (default: 90)

**Response (200):**
```json
{
  "data": [
    {
      "weekday": "Monday",
      "weekday_num": 0,
      "avg_mood": 5.8,
      "entry_count": 8
    },
    ...
  ],
  "insights": [
    "Your mood is highest on Saturdays (7.2/10)",
    "Your mood tends to dip on Mondays (5.8/10)"
  ]
}
```

---

### GET /analytics/word-frequency

Get common words with mood correlation.

**Headers:** Authorization required

**Query Parameters:**
- `days`: Time range (default: 30)
- `limit`: Max words to return (default: 50, max: 100)

**Response (200):**
```json
{
  "words": [
    {
      "word": "work",
      "count": 25,
      "avg_mood_when_mentioned": 5.2
    },
    {
      "word": "family",
      "count": 18,
      "avg_mood_when_mentioned": 7.8
    },
    ...
  ],
  "total_words": 2500,
  "unique_words": 450
}
```

Note: Common stopwords are filtered out.

---

## Error Response Format

All errors follow this format:

```json
{
  "error": "Human-readable error message"
}
```

Or for validation errors:

```json
{
  "errors": {
    "email": ["Invalid email address"],
    "password": ["Minimum 8 characters required"]
  }
}
```

## HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request (invalid input) |
| 401 | Unauthorized (invalid/missing token) |
| 403 | Forbidden (access denied) |
| 404 | Not Found |
| 409 | Conflict (duplicate resource) |
| 500 | Internal Server Error |
