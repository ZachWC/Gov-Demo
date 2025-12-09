import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import { getDocuments, Document } from '../lib/api';
import UploadForm from '../components/UploadForm';
import { getUserFromToken } from '../lib/jwt';

export default function DashboardPage() {
  const router = useRouter();
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [userRole, setUserRole] = useState('');

  useEffect(() => {
    // Check authentication
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }

    // Get user role from token
    const user = getUserFromToken(token);
    if (user) {
      setUserRole(user.role);
      localStorage.setItem('user', JSON.stringify(user));
    }

    loadDocuments();
  }, [router]);

  const loadDocuments = async () => {
    try {
      setLoading(true);
      const docs = await getDocuments();
      setDocuments(docs);
    } catch (err: any) {
      if (err.response?.status === 401) {
        router.push('/login');
      } else {
        setError('Failed to load documents. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    router.push('/login');
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  return (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <h1>KayzoGov Document Intelligence</h1>
        <div className="header-actions">
          <span className="user-info">Role: {userRole || 'N/A'}</span>
          <button onClick={handleLogout} className="btn-secondary">
            Logout
          </button>
        </div>
      </header>

      <main className="dashboard-main">
        <UploadForm onUploadSuccess={loadDocuments} userRole={userRole} />

        <div className="documents-section">
          <h2>Documents</h2>
          {loading ? (
            <div className="loading">Loading documents...</div>
          ) : error ? (
            <div className="error-message">{error}</div>
          ) : documents.length === 0 ? (
            <div className="empty-state">No documents uploaded yet.</div>
          ) : (
            <div className="documents-table">
              <table>
                <thead>
                  <tr>
                    <th>Filename</th>
                    <th>Uploaded By</th>
                    <th>Uploaded At</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {documents.map((doc) => (
                    <tr key={doc.id}>
                      <td>{doc.filename}</td>
                      <td>{doc.uploaded_by}</td>
                      <td>{formatDate(doc.uploaded_at)}</td>
                      <td>
                        <a
                          href={`/documents/${doc.id}`}
                          className="btn-link"
                        >
                          View
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

