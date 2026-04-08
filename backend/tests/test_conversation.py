from app.conversation import ConversationStore


def test_create_conversation():
    store = ConversationStore()
    conv_id = store.create()
    assert conv_id
    assert store.get_messages(conv_id) == []


def test_add_and_get_messages():
    store = ConversationStore()
    conv_id = store.create()
    store.add_turn(conv_id, "What is PD?", "PD is a neurodegenerative disorder.")

    messages = store.get_messages(conv_id)
    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"


def test_multiple_turns():
    store = ConversationStore()
    conv_id = store.create()
    store.add_turn(conv_id, "Q1", "A1")
    store.add_turn(conv_id, "Q2", "A2")

    messages = store.get_messages(conv_id)
    assert len(messages) == 4


def test_nonexistent_conversation():
    store = ConversationStore()
    messages = store.get_messages("nonexistent-id")
    assert messages == []


def test_max_conversations_cleanup():
    store = ConversationStore(max_conversations=2)
    id1 = store.create()
    id2 = store.create()
    id3 = store.create()  # should evict id1

    assert store.get_messages(id1) == []  # evicted
    assert id2 in store.conversations
    assert id3 in store.conversations
