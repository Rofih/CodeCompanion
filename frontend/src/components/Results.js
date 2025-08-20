import React from 'react';
import './Results.css';

const Results = ({ results, sessionToken, query }) => {
  if (!results) {
    return null;
  }

  if (results.error) {
    return <div className="error">Error: {results.error}. Please check your input and try again or wait if rate limit reached.</div>;
  }

  const handleFeedback = async (rating) => {
    try {
      await fetch('http://localhost:8000/feedback', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${sessionToken}`,
        },
        body: JSON.stringify({ query, results, rating }),
      });
    } catch (error) {
      console.error("Feedback failed:", error);
    }
  };

  const {
    code_context,
    search_results,
    recommendations,
    ai_recommendations,
    documentation_links,
    related_concepts,
  } = results;

  return (
    <div className="results-container">
      <h2>Analysis Results</h2>
      <button onClick={() => handleFeedback('positive')}>Thumbs Up</button>
      <button onClick={() => handleFeedback('negative')}>Thumbs Down</button>

      <div className="results-section">
        <h3>Code Context</h3>
        <p><strong>Language:</strong> {code_context.language}</p>
        <p><strong>Purpose:</strong> {code_context.purpose}</p>
        <p><strong>Complexity:</strong> {code_context.complexity_level}</p>
        <p><strong>Libraries:</strong> {code_context.detected_libraries.join(', ')}</p>
        <p><strong>Imports:</strong> {code_context.imports.join(', ')}</p>
        <p><strong>Functions/Classes:</strong> {code_context.functions_classes.join(', ')}</p>
        <p><strong>Key Concepts:</strong> {code_context.key_concepts.join(', ')}</p>
      </div>

      <div className="results-section">
        <h3>Search Results</h3>
        <ul>
          {search_results.map((result, index) => (
            <li key={index}>
              <a href={result.url} target="_blank" rel="noopener noreferrer">
                {result.title}
              </a>
              <p>{result.snippet}</p>
            </li>
          ))}
        </ul>
      </div>

      <div className="results-section">
        <h3>Recommendations</h3>
        <ul>
          {recommendations.map((rec, index) => (
            <li key={index}>{rec}</li>
          ))}
        </ul>
      </div>

      <div className="results-section">
        <h3>AI Recommendations</h3>
        <ul>
          {ai_recommendations?.map((rec, index) => (
            <li key={index}>{rec}</li>
          )) || <li>No AI recommendations available</li>}
        </ul>
      </div>

      <div className="results-section">
        <h3>Documentation Links</h3>
        <ul>
          {documentation_links.map((link, index) => (
            <li key={index}>
              <a href={link} target="_blank" rel="noopener noreferrer">
                {link}
              </a>
            </li>
          ))}
        </ul>
      </div>

      <div className="results-section">
        <h3>Related Concepts</h3>
        <ul>
          {related_concepts.map((concept, index) => (
            <li key={index}>{concept}</li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default Results;