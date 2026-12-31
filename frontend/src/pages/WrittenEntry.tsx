import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Loader2, Save, ArrowLeft, FileText, AlertCircle } from 'lucide-react';
import { entriesAPI } from '../services/api';
import { Button } from '../components/ui/Button';
import { Textarea } from '../components/ui/Textarea';

/**
 * Written Entry Page
 * Allows users to create text-based journal entries
 */
export function WrittenEntry() {
  const navigate = useNavigate();
  const [content, setContent] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const wordCount = content.trim().split(/\s+/).filter(word => word.length > 0).length;
  const charCount = content.length;
  const minChars = 10;
  const maxChars = 50000;

  const handleSubmit = async () => {
    if (content.trim().length < minChars) {
      setError(`Please write at least ${minChars} characters`);
      return;
    }

    if (content.length > maxChars) {
      setError(`Content exceeds maximum length of ${maxChars} characters`);
      return;
    }

    setIsSubmitting(true);
    setError(null);

    try {
      const response = await entriesAPI.createTextEntry(content.trim());
      const entry = response.data.entry;
      navigate(`/entries/${entry.id}/edit`);
    } catch (err: any) {
      console.error('Error creating text entry:', err);
      setError(err.response?.data?.error || 'Failed to create entry. Please try again.');
      setIsSubmitting(false);
    }
  };

  const handleCancel = () => {
    if (content.trim().length > 0) {
      if (window.confirm('Are you sure you want to discard your entry?')) {
        navigate('/dashboard');
      }
    } else {
      navigate('/dashboard');
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <Button
            variant="ghost"
            size="sm"
            onClick={handleCancel}
            disabled={isSubmitting}
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back
          </Button>
          <div>
            <h1 className="text-2xl font-bold flex items-center">
              <FileText className="h-6 w-6 mr-2 text-primary" />
              Write Entry
            </h1>
            <p className="text-sm text-muted-foreground">
              Type your thoughts and feelings
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-4">
          {/* Word/Char Count */}
          <div className="text-sm text-muted-foreground">
            <span className={charCount < minChars ? 'text-destructive' : ''}>
              {wordCount} words
            </span>
            <span className="mx-2">|</span>
            <span className={charCount > maxChars ? 'text-destructive' : ''}>
              {charCount.toLocaleString()} / {maxChars.toLocaleString()} chars
            </span>
          </div>

          <Button
            onClick={handleSubmit}
            disabled={isSubmitting || charCount < minChars || charCount > maxChars}
          >
            {isSubmitting ? (
              <>
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                Processing...
              </>
            ) : (
              <>
                <Save className="h-4 w-4 mr-2" />
                Save & Process
              </>
            )}
          </Button>
        </div>
      </div>

      {/* Error Message */}
      {error && (
        <div className="flex items-center space-x-2 p-4 bg-destructive/10 border border-destructive/20 text-destructive rounded-lg">
          <AlertCircle className="h-5 w-5 flex-shrink-0" />
          <p>{error}</p>
        </div>
      )}

      {/* Editor */}
      <div className="bg-card border rounded-lg p-6">
        <Textarea
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="What's on your mind today? Write freely about your thoughts, feelings, experiences, or anything else you'd like to reflect on..."
          className="min-h-[400px] text-lg leading-relaxed resize-none border-none focus:ring-0 p-0"
          disabled={isSubmitting}
          autoFocus
        />
      </div>

      {/* Tips */}
      <div className="bg-muted/50 rounded-lg p-4">
        <h3 className="font-medium mb-2">Writing Tips</h3>
        <ul className="text-sm text-muted-foreground space-y-1">
          <li>• Write naturally, as if you're talking to a friend</li>
          <li>• Include how you're feeling and why</li>
          <li>• Mention specific people, places, or events that matter to you</li>
          <li>• Don't worry about grammar or structure - the AI will help organize your thoughts</li>
        </ul>
      </div>

      {/* Processing Info */}
      {isSubmitting && (
        <div className="bg-primary/5 border border-primary/20 rounded-lg p-6 text-center">
          <Loader2 className="h-8 w-8 animate-spin mx-auto mb-3 text-primary" />
          <h3 className="font-medium mb-1">Processing Your Entry</h3>
          <p className="text-sm text-muted-foreground">
            The AI is analyzing your text, extracting insights, and formatting your entry.
            This usually takes about 5-10 seconds.
          </p>
        </div>
      )}
    </div>
  );
}
