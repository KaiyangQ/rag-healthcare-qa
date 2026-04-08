import { useState, useEffect } from 'react';
import { getHealth } from './api';
import Header from './components/Header';
import ChatWindow from './components/ChatWindow';
import IngestPanel from './components/IngestPanel';

function App() {
  const [docCount, setDocCount] = useState(0);
  const [conversationId, setConversationId] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const refreshHealth = async () => {
    try {
      const data = await getHealth();
      setDocCount(data.documents_count);
    } catch (e) {
      console.error('Health check failed:', e);
    }
  };

  useEffect(() => {
    refreshHealth();
  }, []);

  const handleNewConversation = () => {
    setConversationId(null);
  };

  return (
    <div className="h-screen flex flex-col bg-gray-50">
      <Header
        docCount={docCount}
        onNewConversation={handleNewConversation}
        onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
      />

      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar */}
        <div
          className={`${
            sidebarOpen ? 'w-80' : 'w-0'
          } transition-all duration-300 overflow-hidden border-r border-gray-200 bg-white`}
        >
          <IngestPanel onIngested={refreshHealth} />
        </div>

        {/* Main chat area */}
        <div className="flex-1 flex flex-col">
          <ChatWindow
            conversationId={conversationId}
            onConversationId={setConversationId}
          />
        </div>
      </div>
    </div>
  );
}

export default App;
