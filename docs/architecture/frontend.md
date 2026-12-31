# Frontend Architecture

## Overview

The frontend is a React 19 application with TypeScript, using React Router v7 for navigation and TailwindCSS for styling.

## Tech Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19.x | UI library |
| TypeScript | 5.x | Type safety |
| React Router | 7.x | Client-side routing |
| Axios | 1.x | HTTP requests |
| TailwindCSS | 3.x | Utility CSS |
| Lucide React | - | SVG icons |
| Recharts | 2.x | Data visualization |
| class-variance-authority | - | Component variants |

## Project Structure

```
frontend/src/
├── App.tsx                 # Root component with routing
├── index.tsx               # Entry point
├── index.css               # Global styles (Tailwind imports)
│
├── contexts/
│   └── AuthContext.tsx     # Authentication state
│
├── services/
│   └── api.ts              # Axios client and API functions
│
├── utils/
│   └── audioRecorder.ts    # Audio recording class
│
├── lib/
│   └── utils.ts            # Helper functions (cn, etc.)
│
├── pages/                  # Route components
│   ├── Login.tsx
│   ├── Register.tsx
│   ├── Dashboard.tsx
│   ├── Recording.tsx
│   ├── ProcessingEntry.tsx
│   ├── EntryEditor.tsx
│   ├── EntriesList.tsx
│   ├── Profile.tsx
│   └── Analytics.tsx
│
└── components/             # Reusable components
    ├── Layout.tsx          # App shell
    ├── ProtectedRoute.tsx  # Auth guard
    ├── EntryCard.tsx       # Entry display
    ├── AudioVisualizer.tsx # Recording viz
    ├── NewEntryModal.tsx   # Entry creation
    └── ui/                 # UI primitives
        ├── Button.tsx
        ├── Input.tsx
        ├── Textarea.tsx
        ├── Modal.tsx
        └── ConfirmationModal.tsx
```

## Routing

### Route Configuration

```tsx
// App.tsx
<Routes>
  {/* Public routes */}
  <Route path="/login" element={<Login />} />
  <Route path="/register" element={<Register />} />

  {/* Protected routes */}
  <Route path="/dashboard" element={
    <ProtectedRoute><Layout><Dashboard /></Layout></ProtectedRoute>
  } />
  <Route path="/record" element={
    <ProtectedRoute><Layout><Recording /></Layout></ProtectedRoute>
  } />
  <Route path="/entries/:entryId/process" element={
    <ProtectedRoute><Layout><ProcessingEntry /></Layout></ProtectedRoute>
  } />
  <Route path="/entries/:entryId/edit" element={
    <ProtectedRoute><Layout><EntryEditor /></Layout></ProtectedRoute>
  } />
  <Route path="/entries" element={
    <ProtectedRoute><Layout><EntriesList /></Layout></ProtectedRoute>
  } />
  <Route path="/profile" element={
    <ProtectedRoute><Layout><Profile /></Layout></ProtectedRoute>
  } />
  <Route path="/analytics" element={
    <ProtectedRoute><Layout><Analytics /></Layout></ProtectedRoute>
  } />

  {/* Default redirect */}
  <Route path="/" element={<Navigate to="/dashboard" replace />} />
</Routes>
```

### Route Guards

```tsx
// components/ProtectedRoute.tsx
export function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();

  if (loading) {
    return <div>Loading...</div>;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return children;
}
```

---

## State Management

### AuthContext

Global authentication state using React Context.

```tsx
// contexts/AuthContext.tsx
interface AuthContextType {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, username?: string) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check for existing token on mount
    const initAuth = async () => {
      const token = localStorage.getItem('auth_token');
      if (token) {
        try {
          const response = await authAPI.getMe();
          setUser(response.data.user);
        } catch {
          localStorage.removeItem('auth_token');
        }
      }
      setLoading(false);
    };
    initAuth();
  }, []);

  // ... login, register, logout methods

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

// Custom hook
export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
}
```

### Local State

Component-level state uses `useState` and `useEffect`:

```tsx
function Dashboard() {
  const [stats, setStats] = useState<DashboardStats>(initialState);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setIsLoading(true);
      const response = await entriesAPI.getStats();
      setStats(response.data.stats);
    } finally {
      setIsLoading(false);
    }
  };
}
```

---

## API Integration

### Axios Client

```typescript
// services/api.ts
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
});

// Request interceptor - add auth token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor - handle 401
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

### API Modules

```typescript
// Auth endpoints
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  logout: () => api.post('/auth/logout'),
  getMe: () => api.get('/auth/me'),
};

// Entries endpoints
export const entriesAPI = {
  uploadAudio: (formData) => api.post('/entries/upload-audio', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  getEntries: (params) => api.get('/entries', { params }),
  getEntry: (id) => api.get(`/entries/${id}`),
  updateEntry: (id, data) => api.put(`/entries/${id}`, data),
  deleteEntry: (id) => api.delete(`/entries/${id}`),
  processEntry: (id) => api.post(`/entries/${id}/process`),
  getStats: () => api.get('/entries/stats'),
};

// Analytics endpoints
export const analyticsAPI = {
  getMoodHistory: (days) => api.get('/analytics/mood-history', { params: { days } }),
  getEmotionTrends: (days) => api.get('/analytics/emotion-trends', { params: { days } }),
  getMoodByWeekday: (days) => api.get('/analytics/mood-by-weekday', { params: { days } }),
  getWordFrequency: (days, limit) => api.get('/analytics/word-frequency', { params: { days, limit } }),
};
```

---

## Audio Recording

### AudioRecorder Class

```typescript
// utils/audioRecorder.ts
export class AudioRecorder {
  private mediaRecorder: MediaRecorder | null = null;
  private audioChunks: Blob[] = [];
  private stream: MediaStream | null = null;
  private startTime: number = 0;
  private maxDuration: number;

  constructor(maxDuration = 120) {
    this.maxDuration = maxDuration;
  }

  async startRecording() {
    this.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    this.mediaRecorder = new MediaRecorder(this.stream, { mimeType: 'audio/webm' });
    this.audioChunks = [];
    this.startTime = Date.now();

    this.mediaRecorder.ondataavailable = (event) => {
      if (event.data.size > 0) {
        this.audioChunks.push(event.data);
      }
    };

    this.mediaRecorder.start(100); // Collect data every 100ms
  }

  async stopRecording(): Promise<{ audioBlob: Blob; duration: number }> {
    return new Promise((resolve) => {
      this.mediaRecorder!.onstop = () => {
        const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' });
        const duration = (Date.now() - this.startTime) / 1000;
        this.cleanup();
        resolve({ audioBlob, duration });
      };
      this.mediaRecorder!.stop();
    });
  }

  cleanup() {
    this.stream?.getTracks().forEach(track => track.stop());
  }

  getStream() { return this.stream; }
  isRecording() { return this.mediaRecorder?.state === 'recording'; }
  getCurrentDuration() { return (Date.now() - this.startTime) / 1000; }
}
```

### Audio Visualizer

```tsx
// components/AudioVisualizer.tsx
export function AudioVisualizer({ stream, isRecording }) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (!stream || !isRecording) return;

    const audioContext = new AudioContext();
    const analyser = audioContext.createAnalyser();
    const source = audioContext.createMediaStreamSource(stream);
    source.connect(analyser);

    // Animation loop drawing waveform
    const draw = () => {
      // ... canvas drawing logic
      requestAnimationFrame(draw);
    };
    draw();

    return () => audioContext.close();
  }, [stream, isRecording]);

  return <canvas ref={canvasRef} />;
}
```

---

## Component Patterns

### UI Components with Variants

Using `class-variance-authority` for component variants:

```tsx
// components/ui/Button.tsx
import { cva, type VariantProps } from 'class-variance-authority';

const buttonVariants = cva(
  'inline-flex items-center justify-center rounded-md font-medium transition-colors',
  {
    variants: {
      variant: {
        default: 'bg-primary text-primary-foreground hover:bg-primary/90',
        destructive: 'bg-destructive text-destructive-foreground hover:bg-destructive/90',
        outline: 'border border-input bg-background hover:bg-accent',
        ghost: 'hover:bg-accent hover:text-accent-foreground',
      },
      size: {
        default: 'h-10 px-4 py-2',
        sm: 'h-9 px-3',
        lg: 'h-11 px-8',
      },
    },
    defaultVariants: {
      variant: 'default',
      size: 'default',
    },
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {}

export function Button({ className, variant, size, ...props }: ButtonProps) {
  return (
    <button className={cn(buttonVariants({ variant, size }), className)} {...props} />
  );
}
```

### Utility Function

```typescript
// lib/utils.ts
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
```

---

## Pages Overview

### Dashboard

- Shows quick stats (total entries, streak, mood average)
- Primary action: Start Recording button
- Recent entries list
- Free tier usage indicator

### Recording

- Audio recording interface
- Real-time audio visualization
- 2-minute timer with auto-stop
- Upload on stop → navigate to processing

### ProcessingEntry

- Shows AI processing progress
- Progress bar with status messages
- Auto-navigates to editor on complete
- Error handling with retry option

### EntryEditor

- View/edit processed entry
- Mood score adjustment
- Save changes
- Delete functionality

### EntriesList

- Paginated entry list
- Entry cards with mood emoji
- Navigation to individual entries

### Analytics

- Time range selector (7/30/90 days)
- Mood over time (line chart)
- Emotion breakdown (pie chart)
- Mood by weekday (bar chart)
- Word frequency grid

### Profile

- User info display
- Preferences editing
- Goal management
- Theme selection (future)

---

## Styling

### TailwindCSS Configuration

```javascript
// tailwind.config.js
module.exports = {
  content: ['./src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        border: 'hsl(var(--border))',
        background: 'hsl(var(--background))',
        foreground: 'hsl(var(--foreground))',
        primary: {
          DEFAULT: 'hsl(var(--primary))',
          foreground: 'hsl(var(--primary-foreground))',
        },
        // ... more semantic colors
      },
    },
  },
  plugins: [],
};
```

### CSS Variables

```css
/* index.css */
@layer base {
  :root {
    --background: 0 0% 100%;
    --foreground: 222.2 84% 4.9%;
    --primary: 222.2 47.4% 11.2%;
    --primary-foreground: 210 40% 98%;
    /* ... */
  }

  .dark {
    --background: 222.2 84% 4.9%;
    --foreground: 210 40% 98%;
    /* ... */
  }
}
```

---

## Testing

### Current Setup

- Jest for test runner
- React Testing Library for component tests
- Basic App.test.tsx exists

### Running Tests

```bash
npm test           # Watch mode
npm test -- --coverage  # With coverage
```

### Recommended Tests (TODO)

1. **Unit Tests**
   - AuthContext login/logout
   - API interceptors
   - Utility functions

2. **Component Tests**
   - Button variants render correctly
   - ProtectedRoute redirects when not authenticated
   - EntryCard displays data correctly

3. **Integration Tests**
   - Login flow
   - Recording flow
   - Entry editing

4. **E2E Tests**
   - Full user journey (signup → record → view)
