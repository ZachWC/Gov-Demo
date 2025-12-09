import { useState } from 'react';
import { askQuestion } from '../lib/api';

interface QuestionFormProps {
  documentId: string;
}

export default function QuestionForm({ documentId }: QuestionFormProps) {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!question.trim()) {
      setError('Please enter a question');
      return;
    }

    setLoading(true);
    setError('');
    setAnswer('');

    try {
      const response = await askQuestion(documentId, question);
      setAnswer(response);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to get answer. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="question-form">
      <h2>Ask a Question</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="question">Your Question</label>
          <textarea
            id="question"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g., What deadlines are mentioned in this document?"
            rows={3}
            required
          />
        </div>
        {error && <div className="error-message">{error}</div>}
        <button type="submit" disabled={loading} className="btn-primary">
          {loading ? 'Processing...' : 'Ask Question'}
        </button>
      </form>
      
      {answer && (
        <div className="answer-section">
          <h3>Answer</h3>
          <div className="answer-content">{answer}</div>
        </div>
      )}
    </div>
  );
}

