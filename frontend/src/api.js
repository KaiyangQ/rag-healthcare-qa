const BASE = '/api';

export async function askQuestion(question, conversationId = null, topK = 5) {
  const body = { question, top_k: topK };
  if (conversationId) body.conversation_id = conversationId;

  const res = await fetch(`${BASE}/ask`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export async function getHealth() {
  const res = await fetch(`${BASE}/health`);
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export async function ingestDocuments(query = "Parkinson's Disease", maxResults = 50) {
  const res = await fetch(`${BASE}/ingest`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, max_results: maxResults }),
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}
