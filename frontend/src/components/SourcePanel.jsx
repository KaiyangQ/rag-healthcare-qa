import { useState } from 'react';

export default function SourcePanel({ sources }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="mt-3 pt-2 border-t border-gray-100">
      <button
        onClick={() => setExpanded(!expanded)}
        className="text-xs text-blue-600 hover:text-blue-800 flex items-center gap-1"
      >
        <svg
          className={`w-3 h-3 transition-transform ${expanded ? 'rotate-90' : ''}`}
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
        </svg>
        {sources.length} source{sources.length !== 1 ? 's' : ''} cited
      </button>

      {expanded && (
        <div className="mt-2 space-y-2">
          {sources.map((source, i) => (
            <div key={i} className="text-xs bg-gray-50 rounded-lg p-2.5 border border-gray-100">
              <div className="flex items-start justify-between gap-2">
                <span className="font-medium text-gray-700 leading-tight">
                  {source.title}
                </span>
                <span className="shrink-0 text-gray-400">
                  {(source.relevance_score * 100).toFixed(0)}%
                </span>
              </div>
              {source.pmid && (
                <a
                  href={`https://pubmed.ncbi.nlm.nih.gov/${source.pmid}/`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-500 hover:underline mt-1 inline-block"
                >
                  PMID: {source.pmid}
                </a>
              )}
              <p className="text-gray-500 mt-1 leading-relaxed">{source.chunk_text}...</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
