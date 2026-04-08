import time
import uuid
from collections import OrderedDict
from typing import List


class ConversationStore:
    """In-memory conversation history store with auto-cleanup."""

    def __init__(self, max_conversations: int = 100, ttl_seconds: int = 3600):
        self.conversations = OrderedDict()  # {conv_id: {"messages": [...], "last_access": float}}
        self.max_conversations = max_conversations
        self.ttl_seconds = ttl_seconds

    def create(self) -> str:
        """Create a new conversation and return its ID."""
        conv_id = str(uuid.uuid4())
        self.conversations[conv_id] = {"messages": [], "last_access": time.time()}
        self._cleanup()
        return conv_id

    def get_messages(self, conversation_id: str) -> List[dict]:
        """Get message history for a conversation."""
        conv = self.conversations.get(conversation_id)
        if conv is None:
            return []
        conv["last_access"] = time.time()
        return conv["messages"]

    def add_turn(self, conversation_id: str, user_message: str, assistant_message: str) -> None:
        """Add a user-assistant turn to the conversation."""
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = {"messages": [], "last_access": time.time()}

        conv = self.conversations[conversation_id]
        conv["messages"].append({"role": "user", "content": user_message})
        conv["messages"].append({"role": "assistant", "content": assistant_message})
        conv["last_access"] = time.time()

    def _cleanup(self) -> None:
        """Remove expired or excess conversations."""
        now = time.time()
        expired = [
            cid for cid, conv in self.conversations.items()
            if now - conv["last_access"] > self.ttl_seconds
        ]
        for cid in expired:
            del self.conversations[cid]

        while len(self.conversations) > self.max_conversations:
            self.conversations.popitem(last=False)
