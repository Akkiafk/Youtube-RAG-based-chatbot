import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000",
});

export async function ingestVideo(url) {
  const response = await api.post("/ingest", { url });
  return response.data;
}

export async function chatWithVideo(sessionId, question) {
  const response = await api.post("/chat", {
    session_id: sessionId,
    question,
  });

  return response.data;
}

export async function summarizeVideo(sessionId) {
  const response = await api.post("/summarize", {
    session_id: sessionId,
  });

  return response.data;
}

export async function clearHistory(sessionId) {
  const response = await api.post("/clear-history", {
    session_id: sessionId,
  });

  return response.data;
}