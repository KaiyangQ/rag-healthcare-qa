import Markdown from 'react-markdown';
import SourcePanel from './SourcePanel';

export default function MessageBubble({ message }) {
  const isUser = message.role === 'user';

  return (
    <div className={`mb-4 flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-3xl rounded-2xl px-4 py-3 ${
          isUser
            ? 'bg-blue-600 text-white'
            : 'bg-white border border-gray-200 text-gray-800'
        }`}
      >
        {isUser ? (
          <p>{message.content}</p>
        ) : (
          <div className="prose prose-sm max-w-none">
            <Markdown>{message.content}</Markdown>
          </div>
        )}

        {!isUser && message.sources && message.sources.length > 0 && (
          <SourcePanel sources={message.sources} />
        )}

        {!isUser && message.metrics && (
          <div className="mt-3 pt-2 border-t border-gray-100 flex gap-4 text-xs text-gray-500">
            <span>Faithfulness: {(message.metrics.faithfulness * 100).toFixed(0)}%</span>
            <span>Relevance: {(message.metrics.relevance * 100).toFixed(0)}%</span>
            <span>Coverage: {(message.metrics.coverage * 100).toFixed(0)}%</span>
          </div>
        )}
      </div>
    </div>
  );
}
