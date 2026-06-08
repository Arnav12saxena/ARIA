import React, { useState, useRef, useEffect, useCallback } from "react";
import SyntaxHighlighter from "react-syntax-highlighter";
import { atomOneDark } from "react-syntax-highlighter/dist/esm/styles/hljs";
import "./App.css";

const API = "http://127.0.0.1:8000";

interface Message {
  role: "user" | "assistant";
  content: string;
  agent_used?: string;
  code?: string;
  language?: string;
  key_points?: string[];
  follow_up_questions?: string[];
  message_id?: string;
}

interface Session {
  session_id: string;
  timestamp: string;
  preview: string;
}

interface FeedbackState {
  message_id: string;
  wrong_output: string;
  agent: string;
}

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [uploadedFile, setUploadedFile] = useState<{ name: string; text: string } | null>(null);
  const [sessions, setSessions] = useState<Session[]>([]);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [isTemporary, setIsTemporary] = useState(false);
  const [feedback, setFeedback] = useState<FeedbackState | null>(null);
  const [correction, setCorrection] = useState("");
  const [feedbackSent, setFeedbackSent] = useState<Set<string>>(new Set());
  const bottomRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const loadSessions = useCallback(async () => {
    try {
      const res = await fetch(`${API}/sessions`);
      const data = await res.json();
      setSessions(data.sessions || []);
    } catch {}
  }, []);

  useEffect(() => { loadSessions(); }, [loadSessions]);

  const loadSession = async (sid: string) => {
    try {
      const res = await fetch(`${API}/history/${sid}`);
      const data = await res.json();
      const msgs: Message[] = data.messages.map((m: any) => ({
        role: m.role,
        content: m.content,
      }));
      setMessages(msgs);
      setSessionId(sid);
      setIsTemporary(false);
    } catch {}
  };

  const deleteSession = async (sid: string, e: React.MouseEvent) => {
    e.stopPropagation();
    await fetch(`${API}/history/${sid}`, { method: "DELETE" });
    if (sessionId === sid) newChat();
    loadSessions();
  };

  const sendMessage = async (text?: string) => {
    const messageText = text || input.trim();
    if (!messageText || loading) return;

    const userMsg: Message = { role: "user", content: messageText };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);
    setFeedback(null);

    try {
      const res = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          message: messageText,
          document: uploadedFile?.text || null,
          temporary: isTemporary,
        }),
      });

      const data = await res.json();
      if (!sessionId) {
        setSessionId(data.session_id);
        if (!isTemporary) loadSessions();
      }

      const msgId = `${Date.now()}`;
      setMessages((prev) => [...prev, {
        role: "assistant",
        content: data.content,
        agent_used: data.agent_used,
        code: data.code,
        language: data.language,
        key_points: data.key_points,
        follow_up_questions: data.follow_up_questions,
        message_id: msgId,
      }]);
      setUploadedFile(null);
    } catch {
      setMessages((prev) => [...prev, {
        role: "assistant",
        content: "Error: Could not reach ARIA backend. Is the server running?",
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    try {
      const res = await fetch(`${API}/upload`, { method: "POST", body: formData });
      const data = await res.json();
      setUploadedFile({ name: data.filename, text: data.text });
    } catch { alert("File upload failed."); }
  };

  const newChat = (temporary = false) => {
    setMessages([]);
    setSessionId(null);
    setUploadedFile(null);
    setInput("");
    setFeedback(null);
    setCorrection("");
    setIsTemporary(temporary);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const openFeedback = (msg: Message) => {
    if (!msg.message_id) return;
    setFeedback({
      message_id: msg.message_id,
      wrong_output: msg.content,
      agent: msg.agent_used || "chat",
    });
    setCorrection("");
  };

  const submitFeedback = async () => {
    if (!feedback || !correction.trim() || !sessionId) return;
    try {
      await fetch(`${API}/feedback`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: sessionId,
          agent: feedback.agent,
          wrong_output: feedback.wrong_output,
          correction: correction.trim(),
          context: messages.slice(-4).map(m => `${m.role}: ${m.content}`).join("\n"),
        }),
      });
      setFeedbackSent((prev) => new Set(prev).add(feedback.message_id));
      setFeedback(null);
      setCorrection("");
    } catch {
      alert("Failed to submit feedback.");
    }
  };

  const formatTime = (ts: string) => {
    try { return new Date(ts).toLocaleDateString(); } catch { return ""; }
  };

  return (
    <div className="app">
      <div className={`sidebar ${sidebarOpen ? "open" : "closed"}`}>
        <div className="sidebar-header">
          <span className="sidebar-title">Chats</span>
          <button className="icon-btn" onClick={() => setSidebarOpen(false)}>?</button>
        </div>
        <div className="sidebar-actions">
          <button className="new-chat-btn full" onClick={() => newChat(false)}>+ New Chat</button>
          <button className="temp-chat-btn full" onClick={() => newChat(true)}>? Temporary</button>
        </div>
        <div className="session-list">
          {sessions.length === 0 && <div className="no-sessions">No saved chats yet</div>}
          {sessions.map((s) => (
            <div
              key={s.session_id}
              className={`session-item ${sessionId === s.session_id ? "active" : ""}`}
              onClick={() => loadSession(s.session_id)}
            >
              <div className="session-preview">{s.preview || "New conversation"}</div>
              <div className="session-meta">
                <span>{formatTime(s.timestamp)}</span>
                <button className="delete-btn" onClick={(e) => deleteSession(s.session_id, e)}>??</button>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="main">
        <div className="header">
          {!sidebarOpen && (
            <button className="icon-btn" onClick={() => setSidebarOpen(true)}>?</button>
          )}
          <h1>ARIA {isTemporary && <span className="temp-badge">TEMPORARY</span>}</h1>
          <span className="subtitle">Adaptive Research & Intelligence Assistant</span>
        </div>

        <div className="messages">
          {messages.length === 0 && (
            <div className="welcome">
              <h2>ARIA</h2>
              <p>Ask me anything. Upload a PDF to summarize or critique it.</p>
              {isTemporary && <p className="temp-notice">? Temporary mode — this chat will not be saved</p>}
            </div>
          )}

          {messages.map((msg, i) => (
            <div key={i} className={`message ${msg.role}`}>
              {msg.role === "assistant" && (
                <div className="agent-badge">{msg.agent_used || "aria"}</div>
              )}
              <div className="bubble">{msg.content}</div>

              {msg.code && (
                <div className="code-block">
                  <div className="code-header">
                    <span>{msg.language || "code"}</span>
                    <button
                      className="copy-btn"
                      onClick={() => navigator.clipboard.writeText(msg.code || "")}
                    >copy</button>
                  </div>
                  <SyntaxHighlighter
                    language={msg.language?.toLowerCase() || "python"}
                    style={atomOneDark}
                  >
                    {msg.code}
                  </SyntaxHighlighter>
                </div>
              )}

              {msg.key_points && msg.key_points.length > 0 && (
                <div className="key-points">
                  <strong>Key Points:</strong>
                  <ul>{msg.key_points.map((pt, j) => <li key={j}>{pt}</li>)}</ul>
                </div>
              )}

              {msg.follow_up_questions && msg.follow_up_questions.length > 0 && (
                <div className="follow-ups">
                  {msg.follow_up_questions.map((q, j) => (
                    <button key={j} className="follow-up-chip" onClick={() => sendMessage(q)}>{q}</button>
                  ))}
                </div>
              )}

              {msg.role === "assistant" && msg.message_id && !isTemporary && (
                <div className="feedback-row">
                  {feedbackSent.has(msg.message_id) ? (
                    <span className="feedback-thanks">? Feedback saved — ARIA will improve</span>
                  ) : (
                    <button
                      className="thumbs-down"
                      onClick={() => openFeedback(msg)}
                      title="This answer was wrong"
                    >?? Wrong answer</button>
                  )}
                </div>
              )}

              {feedback?.message_id === msg.message_id && (
                <div className="feedback-box">
                  <p>What was the correct answer?</p>
                  <textarea
                    value={correction}
                    onChange={(e) => setCorrection(e.target.value)}
                    placeholder="Type the correct answer here..."
                    rows={3}
                  />
                  <div className="feedback-actions">
                    <button className="send-btn small" onClick={submitFeedback} disabled={!correction.trim()}>
                      Submit
                    </button>
                    <button className="cancel-btn" onClick={() => setFeedback(null)}>Cancel</button>
                  </div>
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div className="message assistant">
              <div className="agent-badge">aria</div>
              <div className="typing"><span /><span /><span /></div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div className="input-area">
          {uploadedFile && (
            <div className="file-preview">
              <span>?? {uploadedFile.name}</span>
              <button onClick={() => setUploadedFile(null)}>?</button>
            </div>
          )}
          <div className="input-row">
            <input
              type="file"
              ref={fileInputRef}
              style={{ display: "none" }}
              accept=".pdf,.txt"
              onChange={handleUpload}
            />
            <button className="upload-btn" onClick={() => fileInputRef.current?.click()}>??</button>
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask ARIA anything... (Shift+Enter for new line)"
              rows={1}
            />
            <button className="send-btn" onClick={() => sendMessage()} disabled={loading || !input.trim()}>
              {loading ? "..." : "Send"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
