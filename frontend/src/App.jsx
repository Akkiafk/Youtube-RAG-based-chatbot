
import { useState, useEffect, useRef } from "react";

import {
  Play,
  LoaderCircle,
  Link,
  Send,
  Bot,
  User,
  Plus,
  MessageSquare,
  FileText,
  Trash2,
  Copy,
  Check,
} from "lucide-react";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  ingestVideo,
  chatWithVideo,
  summarizeVideo,
  clearHistory,
} from "./api";

function App() {
  const [url, setUrl] = useState("");
  const [sessionId, setSessionId] = useState(null);
  const [videoId, setVideoId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [chatLoading, setChatLoading] = useState(false);
  const [chatError, setChatError] = useState("");

  const [summary, setSummary] = useState("");
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [summaryError, setSummaryError] = useState("");

  const [clearingHistory, setClearingHistory] = useState(false);
  const [copied, setCopied] = useState(false);

  const messagesEndRef = useRef(null);

  const busy = chatLoading || summaryLoading || clearingHistory;

  const markdownStyles =
    "break-words [&_p]:mb-3 [&_ul]:list-disc [&_ul]:pl-5 [&_ol]:list-decimal [&_ol]:pl-5 [&_li]:mb-1 [&_a]:text-blue-400 [&_a]:underline [&_pre]:overflow-x-auto [&_h1]:font-bold [&_h2]:font-bold [&_h3]:font-bold [&_h2]:my-3 [&_h3]:my-2";

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "nearest",
    });
  }, [messages, chatLoading, chatError]);

  function getError(err, fallback) {
    const detail = err.response?.data?.detail;

    return typeof detail === "string"
      ? detail
      : fallback;
  }

  // Video ingestion

  async function handleIngest(e) {
    e.preventDefault();

    if (!url.trim() || loading) return;

    setLoading(true);
    setError("");

    try {
      const data = await ingestVideo(url.trim());

      setSessionId(data.session_id);
      setVideoId(data.video_id);
      setMessages([]);
      setChatError("");
      setSummary("");
      setSummaryError("");
      setCopied(false);
    } catch (err) {
      setError(
        getError(err, "Failed to process video.")
      );
    } finally {
      setLoading(false);
    }
  }

  // Conversational chat

  async function handleChat(e) {
    e.preventDefault();

    if (!question.trim() || busy || !sessionId) return;

    const userQuestion = question.trim();

    setMessages((prev) => [
      ...prev,
      { role: "user", content: userQuestion },
    ]);

    setQuestion("");
    setChatLoading(true);
    setChatError("");

    try {
      const data = await chatWithVideo(
        sessionId,
        userQuestion
      );

      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.answer },
      ]);
    } catch (err) {
      setChatError(
        getError(err, "Failed to generate an answer.")
      );
    } finally {
      setChatLoading(false);
    }
  }

  // Video summarization

  async function handleSummarize() {
    if (!sessionId || busy) return;

    setSummaryLoading(true);
    setSummaryError("");
    setCopied(false);

    try {
      const data = await summarizeVideo(sessionId);

      setSummary(data.summary);
    } catch (err) {
      setSummaryError(
        getError(err, "Failed to summarize video.")
      );
    } finally {
      setSummaryLoading(false);
    }
  }

  // Clear conversation history

  async function handleClearHistory() {
    if (!sessionId || busy) return;

    const confirmed = window.confirm(
      "Are you sure you want to clear the conversation?"
    );

    if (!confirmed) return;

    setClearingHistory(true);
    setChatError("");

    try {
      await clearHistory(sessionId);

      setMessages([]);
      setQuestion("");
    } catch (err) {
      setChatError(
        getError(err, "Failed to clear chat history.")
      );
    } finally {
      setClearingHistory(false);
    }
  }

  // Copy summary

  async function handleCopySummary() {
    try {
      await navigator.clipboard.writeText(summary);
      setCopied(true);
    } catch {
      setSummaryError("Failed to copy summary.");
    }
  }

  // Reset workspace

  function handleNewVideo() {
    if (busy) return;

    setUrl("");
    setSessionId(null);
    setVideoId(null);
    setMessages([]);
    setQuestion("");
    setError("");
    setChatError("");
    setSummary("");
    setSummaryError("");
    setCopied(false);
  }

  return (
    <div className="min-h-screen bg-zinc-950 text-white">

      {/* Header */}

      <header className="border-b border-zinc-800 px-6 py-5 flex items-center justify-between gap-4">

        <div className="flex items-center gap-3">
          <Play className="text-red-500 shrink-0" size={28} />

          <h1 className="text-xl font-bold">
            YouTube RAG Chatbot
          </h1>
        </div>

        {sessionId && (
          <button
            onClick={handleNewVideo}
            disabled={busy}
            className="flex items-center gap-2 border border-zinc-700 hover:bg-zinc-800 px-4 py-2 rounded-lg disabled:opacity-50"
          >
            <Plus size={18} />
            New Video
          </button>
        )}

      </header>

      {/* Landing Page */}

      {!sessionId && (
        <main className="max-w-3xl mx-auto px-6 py-20">

          <h2 className="text-4xl font-bold text-center">
            Chat with your videos.
          </h2>

          <p className="text-zinc-400 text-center mt-4">
            Paste a YouTube link to ask questions,
            generate summaries and explore video content.
          </p>

          <form
            onSubmit={handleIngest}
            className="flex flex-col sm:flex-row gap-3 mt-10"
          >

            <div className="flex flex-1 items-center gap-3 bg-zinc-900 border border-zinc-700 rounded-xl px-4">

              <Link
                size={20}
                className="text-zinc-500 shrink-0"
              />

              <input
                type="text"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="Paste YouTube video URL..."
                className="w-full py-4 outline-none bg-transparent"
                disabled={loading}
              />

            </div>

            <button
              type="submit"
              disabled={loading || !url.trim()}
              className="bg-red-600 hover:bg-red-700 disabled:opacity-50 px-6 py-4 rounded-xl font-medium flex items-center justify-center gap-2"
            >
              {loading ? (
                <>
                  <LoaderCircle
                    size={18}
                    className="animate-spin"
                  />
                  Processing...
                </>
              ) : (
                "Process Video"
              )}
            </button>

          </form>

          {error && (
            <p className="text-red-400 mt-4">
              {error}
            </p>
          )}

        </main>
      )}

      {/* Main Workspace */}

      {sessionId && videoId && (
        <main className="grid grid-cols-1 lg:grid-cols-2 gap-6 max-w-[1600px] mx-auto p-6">

          {/* Left Panel */}

          <section className="min-w-0">

            <h2 className="text-lg font-semibold mb-4">
              Video Workspace
            </h2>

            <iframe
              className="w-full aspect-video rounded-xl border border-zinc-800"
              src={`https://www.youtube.com/embed/${videoId}`}
              title="YouTube video"
              allowFullScreen
            />

            <div className="mt-4 flex items-center gap-2 text-sm text-green-400">
              <span className="w-2 h-2 rounded-full bg-green-400" />
              Video processed successfully
            </div>

            {/* Video Tools */}

            <div className="mt-6 bg-zinc-900 border border-zinc-800 rounded-xl p-5">

              <h3 className="font-semibold mb-4">
                Video Tools
              </h3>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">

                <button
                  onClick={handleSummarize}
                  disabled={busy}
                  className="flex items-center justify-center gap-2 bg-red-600 hover:bg-red-700 disabled:opacity-50 rounded-lg px-4 py-3 text-sm font-medium"
                >

                  {summaryLoading ? (
                    <LoaderCircle
                      size={18}
                      className="animate-spin"
                    />
                  ) : (
                    <FileText size={18} />
                  )}

                  {summaryLoading
                    ? "Summarizing..."
                    : summary
                    ? "Regenerate Summary"
                    : "Generate Summary"}

                </button>

                <button
                  onClick={handleClearHistory}
                  disabled={busy}
                  className="flex items-center justify-center gap-2 border border-zinc-700 hover:bg-zinc-800 disabled:opacity-50 rounded-lg px-4 py-3 text-sm font-medium"
                >

                  {clearingHistory ? (
                    <LoaderCircle
                      size={18}
                      className="animate-spin"
                    />
                  ) : (
                    <Trash2 size={18} />
                  )}

                  Clear Chat History

                </button>

              </div>

              {summaryError && (
                <p className="text-red-400 text-sm mt-4">
                  {summaryError}
                </p>
              )}

            </div>

            {/* Summary Loading State */}

            {summaryLoading && (
              <div className="mt-5 bg-zinc-900 border border-zinc-800 rounded-xl p-6 flex items-center gap-3">

                <LoaderCircle
                  size={22}
                  className="animate-spin text-red-500"
                />

                <div>
                  <p className="font-medium">
                    Generating video summary...
                  </p>

                  <p className="text-sm text-zinc-400 mt-1">
                    Longer videos may take more time.
                  </p>
                </div>

              </div>
            )}

            {/* Summary Output */}

            {summary && !summaryLoading && (
              <div className="mt-5 bg-zinc-900 border border-zinc-800 rounded-xl">

                <div className="flex items-center justify-between border-b border-zinc-800 p-5">

                  <div className="flex items-center gap-2">
                    <FileText
                      size={20}
                      className="text-red-500"
                    />

                    <h3 className="font-semibold">
                      Video Summary
                    </h3>
                  </div>

                  <button
                    onClick={handleCopySummary}
                    className="flex items-center gap-2 text-sm text-zinc-400 hover:text-white"
                  >
                    {copied ? (
                      <Check size={16} className="text-green-400" />
                    ) : (
                      <Copy size={16} />
                    )}

                    {copied ? "Copied" : "Copy"}
                  </button>

                </div>

                <div className={`p-5 max-h-[500px] overflow-y-auto text-sm leading-relaxed text-zinc-300 ${markdownStyles}`}>

                  <ReactMarkdown
                    remarkPlugins={[remarkGfm]}
                  >
                    {summary}
                  </ReactMarkdown>

                </div>

              </div>
            )}

          </section>

          {/* Right Panel */}

          <section className="min-w-0 bg-zinc-900 border border-zinc-800 rounded-xl flex flex-col h-[75vh] lg:sticky lg:top-6">

            {/* Chat Header */}

            <div className="flex items-center gap-3 border-b border-zinc-800 p-5">

              <MessageSquare
                size={21}
                className="text-red-500"
              />

              <h2 className="font-semibold">
                Chat with Video
              </h2>

            </div>

            {/* Chat Messages */}

            <div className="flex-1 overflow-y-auto p-5 space-y-6">

              {messages.length === 0 && (
                <div className="h-full flex flex-col items-center justify-center text-center">

                  <Bot
                    size={48}
                    className="text-zinc-600 mb-4"
                  />

                  <h3 className="text-lg font-medium">
                    Start a conversation
                  </h3>

                  <p className="text-sm text-zinc-500 mt-2">
                    Ask anything about this video.
                  </p>

                </div>
              )}

              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`flex items-start gap-3 ${
                    message.role === "user"
                      ? "flex-row-reverse"
                      : ""
                  }`}
                >

                  <div
                    className={`shrink-0 p-2 rounded-lg ${
                      message.role === "user"
                        ? "bg-zinc-700"
                        : "bg-red-600/15 text-red-500"
                    }`}
                  >

                    {message.role === "user" ? (
                      <User size={20} />
                    ) : (
                      <Bot size={20} />
                    )}

                  </div>

                  <div
                    className={`max-w-[85%] min-w-0 break-words rounded-xl px-4 py-3 text-sm leading-relaxed ${
                      message.role === "user"
                        ? "bg-zinc-800"
                        : "bg-zinc-950 border border-zinc-800"
                    }`}
                  >

                    {message.role === "assistant" ? (
                      <div className={markdownStyles}>

                        <ReactMarkdown
                          remarkPlugins={[remarkGfm]}
                        >
                          {message.content}
                        </ReactMarkdown>

                      </div>
                    ) : (
                      message.content
                    )}

                  </div>

                </div>
              ))}

              {chatLoading && (
                <div className="flex items-center gap-3 text-zinc-400">

                  <Bot
                    size={22}
                    className="text-red-500"
                  />

                  <LoaderCircle
                    size={18}
                    className="animate-spin"
                  />

                  <span className="text-sm">
                    Generating answer...
                  </span>

                </div>
              )}

              {chatError && (
                <p className="text-red-400 text-sm">
                  {chatError}
                </p>
              )}

              <div ref={messagesEndRef} />

            </div>

            {/* Question Input */}

            <form
              onSubmit={handleChat}
              className="border-t border-zinc-800 p-4 flex gap-3"
            >

              <input
                type="text"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Ask anything about the video..."
                disabled={busy}
                className="flex-1 min-w-0 bg-zinc-950 border border-zinc-700 rounded-xl px-4 py-3 outline-none focus:border-red-500"
              />

              <button
                type="submit"
                disabled={busy || !question.trim()}
                className="bg-red-600 hover:bg-red-700 disabled:opacity-40 rounded-xl px-4 flex items-center justify-center"
                aria-label="Send question"
              >

                {chatLoading ? (
                  <LoaderCircle
                    size={20}
                    className="animate-spin"
                  />
                ) : (
                  <Send size={20} />
                )}

              </button>

            </form>

          </section>

        </main>
      )}

    </div>
  );
}

export default App;
