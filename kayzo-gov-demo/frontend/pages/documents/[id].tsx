import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import { getDocument, Document } from '../../lib/api';
import QuestionForm from '../../components/QuestionForm';

export default function DocumentDetailPage() {
  const router = useRouter();
  const { id } = router.query;
  const [document, setDocument] = useState<Document | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }

    if (id && typeof id === 'string') {
      loadDocument(id);
    }
  }, [id, router]);

  const loadDocument = async (documentId: string) => {
    try {
      setLoading(true);
      const doc = await getDocument(documentId);
      setDocument(doc);
    } catch (err: any) {
      if (err.response?.status === 401) {
        router.push('/login');
      } else if (err.response?.status === 404) {
        setError('Document not found');
      } else if (err.response?.status === 403) {
        setError('Access denied');
      } else {
        setError('Failed to load document. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  if (loading) {
    return (
      <div className="document-detail-container">
        <div className="loading">Loading document...</div>
      </div>
    );
  }

  if (error || !document) {
    return (
      <div className="document-detail-container">
        <div className="error-message">{error || 'Document not found'}</div>
        <a href="/dashboard" className="btn-link">Back to Dashboard</a>
      </div>
    );
  }

  return (
    <div className="document-detail-container">
      <header className="document-header">
        <div className="header-content">
          <h1>{document.filename}</h1>
          <a href="/dashboard" className="btn-secondary">
            ← Back to Dashboard
          </a>
        </div>
        <div className="document-meta">
          <p><strong>Uploaded by:</strong> {document.uploaded_by}</p>
          <p><strong>Uploaded at:</strong> {formatDate(document.uploaded_at)}</p>
        </div>
      </header>

      <main className="document-main">
        <section className="document-content-section">
          <h2>Document Content</h2>
          <div className="document-text">
            {document.text_content.split('\n').map((line, index) => (
              <p key={index}>{line || '\u00A0'}</p>
            ))}
          </div>
        </section>

        <section className="question-section">
          <QuestionForm documentId={document.id} />
        </section>
      </main>
    </div>
  );
}

