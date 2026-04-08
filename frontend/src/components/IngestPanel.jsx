import { useState } from 'react';
import { ingestDocuments } from '../api';

export default function IngestPanel({ onIngested }) {
  const [query, setQuery] = useState("Parkinson's Disease");
  const [maxResults, setMaxResults] = useState(50);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleIngest = async () => {
    setLoading(true);
    setResult(null);
    try {
      const data = await ingestDocuments(query, maxResults);
      setResult(data);
      onIngested();
    } catch (err) {
      setResult({ error: err.message });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-4 h-full overflow-y-auto">
      <h2 className="text-sm font-semibold text-gray-700 mb-4">Ingest Documents</h2>

      <div className="space-y-3">
        <div>
          <label className="block text-xs text-gray-500 mb-1">PubMed Query</label>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </div>

        <div>
          <label className="block text-xs text-gray-500 mb-1">Max Results</label>
          <input
            type="number"
            value={maxResults}
            onChange={(e) => setMaxResults(parseInt(e.target.value) || 10)}
            className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </div>

        <button
          onClick={handleIngest}
          disabled={loading}
          className="w-full py-2 text-sm bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50"
        >
          {loading ? 'Ingesting...' : 'Fetch & Ingest'}
        </button>

        {result && !result.error && (
          <div className="text-xs text-green-700 bg-green-50 rounded-lg p-2.5">
            Ingested {result.documents_ingested} articles ({result.total_chunks} chunks)
          </div>
        )}
        {result && result.error && (
          <div className="text-xs text-red-700 bg-red-50 rounded-lg p-2.5">
            Error: {result.error}
          </div>
        )}
      </div>
    </div>
  );
}
