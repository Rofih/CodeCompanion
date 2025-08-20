import './App.css';
import { useDescope, useSession } from '@descope/react-sdk';
import { useCallback, useState, useEffect } from 'react';
import Results from './Results';
// Note: npm install react-syntax-highlighter for syntax highlighting if desired
// import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
// For editable code, consider react-codemirror2

function App() {
  const { authenticated, session } = useSession();
  const { login, logout } = useDescope();
  const [query, setQuery] = useState('');
  const [results, setResults] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [repos, setRepos] = useState([]);
  const [selectedRepos, setSelectedRepos] = useState([]);

  const handleLogin = useCallback(() => {
    login({ flow: 'oauth', provider: 'github' });
  }, [login]);

  useEffect(() => {
    if (authenticated && session) {
      fetchRepos();
    }
  }, [authenticated, session]);

  const fetchRepos = async () => {
    try {
      const response = await fetch(`http://localhost:8000/repos`, {
        headers: {
          Authorization: `Bearer ${session.sessionToken}`,
        },
      });
      const data = await response.json();
      setRepos(data.map(repo => repo.full_name));
    } catch (error) {
      console.error("Failed to fetch repos:", error);
    }
  };

  const handleSearch = async () => {
    if (!session || !query) {
      return;
    }
    setIsLoading(true);
    setResults(null);
    try {
      const response = await fetch(`http://localhost:8000/analyze-code`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${session.sessionToken}`,
        },
        body: JSON.stringify({ code: query, selected_repos: selectedRepos }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'An error occurred');
      }
      setResults(data);
    } catch (error) {
      setResults({ error: error.message });
    } finally {
      setIsLoading(false);
    }
  };

  const handleQuickHelp = async () => {
    if (!session || !query) {
      return;
    }
    setIsLoading(true);
    setResults(null);
    try {
      const response = await fetch(`http://localhost:8000/quick-help`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${session.sessionToken}`,
        },
        body: JSON.stringify({ query }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'An error occurred');
      }
      setResults(data);
    } catch (error) {
      setResults({ error: error.message });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Code Companion</h1>
        {!authenticated ? (
          <button onClick={handleLogin}>Connect with GitHub</button>
        ) : (
          <button onClick={logout}>Logout</button>
        )}
      </header>
      <div className="container">
        {authenticated ? (
          <>
            <p>We only access repositories you select for code search. Your data is not stored beyond the session.</p>
            <select multiple value={selectedRepos} onChange={(e) => setSelectedRepos(Array.from(e.target.selectedOptions, option => option.value))}>
              {repos.map(repo => (
                <option key={repo} value={repo}>{repo}</option>
              ))}
            </select>
            <textarea
              placeholder="Enter your code or query here..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            ></textarea>
            <button onClick={handleSearch} disabled={isLoading}>
              {isLoading ? 'Analyzing...' : 'Analyze Code'}
            </button>
            <button onClick={handleQuickHelp} disabled={isLoading}>
              {isLoading ? 'Loading...' : 'Quick Help'}
            </button>
            <div className="results">
              {isLoading && <p>Loading...</p>}
              {results && <Results results={results} sessionToken={session.sessionToken} query={query} />}
            </div>
          </>
        ) : (
          <p>Please connect with GitHub to continue.</p>
        )}
      </div>
    </div>
  );
}

export default App;