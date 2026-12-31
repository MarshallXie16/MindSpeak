# AI Processing Pipeline

## Overview

MindSpeak uses a two-stage AI pipeline to transform voice recordings into structured journal entries:

1. **Speech-to-Text**: OpenAI Whisper API transcribes audio
2. **Content Processing**: Anthropic Claude analyzes and restructures content

## Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│ Audio File  │ ──▶ │ WhisperTranscriber│ ──▶ │ Raw Transcript  │
│ (webm/mp3)  │     │   (OpenAI API)    │     │                 │
└─────────────┘     └──────────────────┘     └────────┬────────┘
                                                      │
                                                      ▼
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐
│ Processed   │ ◀── │  ClaudeProcessor │ ◀── │ User Context    │
│   Entry     │     │  (Anthropic API) │     │ (goals, prefs)  │
└─────────────┘     └──────────────────┘     └─────────────────┘
```

## Service Layer

### JournalAIService (Facade)

Location: `backend/app/services/journal_ai_service.py`

The main orchestration service that coordinates the AI pipeline.

```python
class JournalAIService:
    def __init__(self):
        self.transcriber = WhisperTranscriber()
        self.processor = ClaudeProcessor()

    async def process_audio_entry(self, audio_file_path, user_context):
        # Yields progress updates as processing proceeds
        pass
```

**Usage:**
```python
from app.services.journal_ai_service import get_ai_service

ai_service = get_ai_service()  # Singleton instance

async for update in ai_service.process_audio_entry(audio_path, context):
    if update['status'] == 'complete':
        result = update['result']
    elif update['status'] == 'error':
        handle_error(update['error'])
```

### Progress Updates

The pipeline yields progress updates during processing:

| Status | Progress | Message |
|--------|----------|---------|
| transcribing | 10% | Converting speech to text... |
| transcribing | 25% | Transcription complete |
| restructuring | 40% | Analyzing and restructuring content... |
| analyzing | 75% | Generating insights and mood analysis... |
| complete | 100% | Processing complete! |
| error | 0% | Processing failed: {error} |

---

## Stage 1: Whisper Transcription

### WhisperTranscriber

Location: `backend/app/services/whisper_transcriber.py`

Handles audio-to-text conversion using OpenAI's Whisper API.

**Configuration:**
- Model: `whisper-1`
- Max file size: 25MB
- Response format: `verbose_json`

**Supported Formats:**
- flac, m4a, mp3, mp4, mpeg, mpga, oga, ogg, wav, webm

### Implementation

```python
class WhisperTranscriber(TranscriptionService):
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.client = OpenAI(api_key=self.api_key)
        self.model = "whisper-1"

    async def transcribe(self, audio_file_path):
        # Runs in thread pool to avoid blocking
        result = await asyncio.get_event_loop().run_in_executor(
            None, self._transcribe_sync, audio_file_path
        )
        return result
```

### Output: TranscriptionResult

```python
@dataclass
class TranscriptionResult:
    text: str           # Transcribed text
    confidence: float   # Estimated confidence (0-1)
    language: str       # Detected language (e.g., "en")
    duration: float     # Audio duration in seconds
```

### Error Handling

| Error | Cause | Response |
|-------|-------|----------|
| TranscriptionError | File not found | "Audio file not found: {path}" |
| TranscriptionError | File too large | "Audio file too large (max 25MB)" |
| TranscriptionError | No speech | "No speech detected in audio" |
| TranscriptionError | Invalid format | "Invalid audio format: {error}" |

---

## Stage 2: Claude Processing

### ClaudeProcessor

Location: `backend/app/services/claude_processor.py`

Analyzes transcripts and generates structured journal entries.

**Configuration:**
- Model: `claude-haiku-4-5-20251001` (fast and cost-effective)
- Max tokens: 4000

### Processing Prompt

The prompt is designed to:
1. Preserve the user's authentic voice
2. Organize thoughts logically
3. Extract mood and emotions
4. Generate actionable insights

```python
prompt = f"""Transform this voice journal transcript into a structured, insightful journal entry.

VOICE TRANSCRIPT:
{transcript}

CONTEXT:
This is a personal voice journal entry. The user spoke naturally and may have:
- Used filler words (um, uh, like)
- Had incomplete thoughts or tangents
- Mentioned various topics spontaneously

YOUR TASK:
Create a well-structured journal entry that:
1. **PRESERVES THE USER'S AUTHENTIC VOICE**
2. **ORGANIZES THOUGHTS LOGICALLY**
3. **FIXES GRAMMAR & FLOW**
4. **MAINTAINS EMOTIONAL AUTHENTICITY**

{goals_text if goals else ""}
{f"CUSTOM INSTRUCTIONS: {custom_instructions}" if custom_instructions else ""}

OUTPUT FORMAT (JSON):
{{
    "title": "Engaging title that captures the essence (max 50 chars)",
    "formatted_content": "Well-structured journal entry",
    "mood_score": 7,
    "emotions": [
        {{"name": "hopeful", "confidence": 0.8}},
        {{"name": "anxious", "confidence": 0.6}}
    ],
    "insights": [
        "Specific observation about patterns",
        "Actionable suggestion based on content"
    ]
}}
"""
```

### Output: JournalAnalysis

```python
@dataclass
class JournalAnalysis:
    title: str                    # 50 char max
    formatted_content: str        # Restructured journal text
    mood_score: int               # 1-10 scale
    emotions: List[EmotionAnalysis]  # Top emotions
    insights: List[str]           # AI-generated insights

@dataclass
class EmotionAnalysis:
    name: str        # e.g., "anxious", "hopeful"
    confidence: float  # 0.0 - 1.0
```

### JSON Parsing

Claude responses require robust parsing due to potential formatting issues:

1. **Primary**: Standard `json.loads()`
2. **Fallback 1**: `ast.literal_eval()` for simple cases
3. **Fallback 2**: Manual regex extraction
4. **Final Fallback**: Minimal valid structure

```python
def _parse_claude_response(self, response_text):
    # Extract JSON from response
    json_start = response_text.find('{')
    json_end = response_text.rfind('}') + 1
    json_text = response_text[json_start:json_end]

    # Clean control characters
    json_text = self._clean_json_text(json_text)

    try:
        data = json.loads(json_text)
    except json.JSONDecodeError:
        # Try fallback methods
        data = self._extract_data_manually(response_text)

    return JournalAnalysis(...)
```

---

## User Context

Processing can be personalized using user context:

### Custom AI Instructions

Users can set instructions like:
- "Keep entries brief and to the point"
- "Focus on gratitude and positive aspects"
- "Use a more formal tone"

### Personal Goals

Goals are included in the prompt to make insights relevant:
```json
[
  {"id": 1, "text": "Practice mindfulness", "created_at": "..."},
  {"id": 2, "text": "Improve work-life balance", "created_at": "..."}
]
```

---

## Integration with Routes

### Audio Upload Flow

```python
# routes/entries.py - POST /entries/upload-audio

@bp.route('/upload-audio', methods=['POST'])
@jwt_required()
def upload_audio():
    # 1. Validate file
    # 2. Check usage limits
    # 3. Save audio file
    # 4. Create entry with status='pending'
    # 5. Return entry_id for client to call /process
```

### Processing Flow

```python
# routes/entries.py - POST /entries/:id/process

@bp.route('/<int:entry_id>/process', methods=['POST'])
@jwt_required()
def process_entry(entry_id):
    # 1. Get entry, validate ownership
    # 2. Set status='processing'
    # 3. Get user context (instructions, goals)
    # 4. Run AI pipeline
    # 5. Update entry with results
    # 6. Update streak tracking
    # 7. Return processed entry
```

### Current Limitation: Synchronous Processing

Currently, processing runs synchronously with an event loop hack:

```python
loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)
try:
    final_result = loop.run_until_complete(get_final_result())
finally:
    loop.close()
```

**TODO**: Migrate to Celery for proper async background processing.

---

## Cost Considerations

### Whisper API

- Pricing: ~$0.006 per minute of audio
- 2-minute recording ≈ $0.012

### Claude API (Haiku)

- Pricing: ~$0.25 / 1M input tokens, ~$1.25 / 1M output tokens
- Average entry: ~500 input tokens, ~800 output tokens
- Per entry: ~$0.0001 + ~$0.001 = $0.0011

### Total per Entry

- ~$0.013 per voice entry
- At 1000 entries/month: ~$13/month AI cost

---

## Health Check

```python
ai_service = get_ai_service()
status = ai_service.health_check()

# Returns:
{
    "transcription_service": "configured",  # or "missing_api_key"
    "processing_service": "configured",
    "overall_status": "ready"  # or "configuration_error"
}
```

---

## Future Improvements

1. **Background Processing**: Celery queue for AI tasks
2. **Streaming Progress**: WebSocket updates during processing
3. **Model Selection**: Allow users to choose quality vs speed
4. **Caching**: Cache similar prompts/responses
5. **Vector Storage**: Store embeddings for semantic search
6. **Fallback Models**: Use backup models if primary fails
