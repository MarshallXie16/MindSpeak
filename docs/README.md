# MindSpeak Documentation

> Voice-first AI journaling application that transforms spoken thoughts into structured journal entries with mood analysis and actionable insights.

## Quick Navigation

| Document | Description |
|----------|-------------|
| [Architecture Overview](./architecture/overview.md) | System design, tech stack, and component interactions |
| [API Reference](./api/reference.md) | Complete REST API documentation |
| [Database Schema](./architecture/database.md) | Data models and relationships |
| [AI Pipeline](./architecture/ai-pipeline.md) | Speech-to-text and AI processing details |
| [Frontend Guide](./architecture/frontend.md) | React application structure and patterns |
| [Development Setup](./setup.md) | Getting started for new developers |

## Project Overview

### What is MindSpeak?

MindSpeak (product name: Aurelia) is an AI-powered voice journaling application that helps users:

1. **Record thoughts naturally** - Press record and speak for up to 2 minutes
2. **Get AI-processed entries** - Raw audio becomes polished journal entries
3. **Track mood patterns** - Visualize emotional trends over time
4. **Gain insights** - AI generates actionable suggestions based on journal content

### Core User Flow

```
User records audio → Upload to backend → Whisper transcribes → Claude processes →
User reviews/edits → Entry saved → Analytics updated
```

### Tech Stack Summary

| Layer | Technology |
|-------|------------|
| Frontend | React 19, TypeScript, TailwindCSS, React Router v7 |
| Backend | Flask (Python 3.11+), SQLAlchemy, Flask-JWT-Extended |
| Database | SQLite (dev) / PostgreSQL (prod) |
| AI Services | OpenAI Whisper (STT), Anthropic Claude (processing) |
| Charts | Recharts |

## Development Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API key
- Anthropic API key

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # Configure API keys
flask db upgrade
python app.py
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

The app runs at `http://localhost:3000` (frontend) and `http://localhost:5000` (API).

## Architecture at a Glance

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React)                          │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐  │
│  │ Login   │ │Dashboard│ │Recording│ │ Editor  │ │ Analytics│  │
│  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘ └────┬─────┘  │
│       │           │           │           │           │         │
│  ┌────┴───────────┴───────────┴───────────┴───────────┴────┐   │
│  │                    AuthContext + API Service             │   │
│  └──────────────────────────┬───────────────────────────────┘   │
└─────────────────────────────┼───────────────────────────────────┘
                              │ HTTP/REST
┌─────────────────────────────┼───────────────────────────────────┐
│                        BACKEND (Flask)                          │
│  ┌──────────────────────────┴───────────────────────────────┐   │
│  │                    Flask Routes (Blueprints)              │   │
│  │  /api/auth  │  /api/entries  │  /api/user  │  /api/analytics │
│  └─────────────┬────────────────┬─────────────┬─────────────┘   │
│                │                │             │                  │
│  ┌─────────────┴────────────────┴─────────────┴─────────────┐   │
│  │                    Services Layer                         │   │
│  │  WhisperTranscriber  │  ClaudeProcessor  │  JournalAIService │
│  └─────────────┬────────────────┬─────────────┬─────────────┘   │
│                │                │             │                  │
│  ┌─────────────┴────────────────┴─────────────┴─────────────┐   │
│  │                    SQLAlchemy Models                      │   │
│  │  User  │  JournalEntry  │  UserPreferences  │  UsageTracking │
│  └──────────────────────────┬───────────────────────────────┘   │
└─────────────────────────────┼───────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │  SQLite/PostgreSQL │
                    └───────────────────┘
```

## Key Features

### Implemented (MVP Complete)

- User authentication (JWT-based)
- Voice recording with visualization
- AI transcription (Whisper)
- AI content processing (Claude)
- Mood and emotion extraction
- Entry management (CRUD)
- Analytics dashboard with charts
- Streak tracking
- Free tier usage limits

### Planned (see backlog.md)

- Entity extraction and correlation
- Goal setting with action loops
- Text-based journaling
- Calendar integration
- Therapist dashboard (B2B)
- Long-term memory (vector DB)

## Documentation Updates

This documentation should be updated when:

- New API endpoints are added
- Database schema changes
- Architecture decisions are made
- New features are implemented

---

*Last updated: December 2024*
