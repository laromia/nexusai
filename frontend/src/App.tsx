import { useState } from "react";
import "./App.css";
import UsagePanel from "./UsagePanel";

type Message = {
  role: "user" | "assistant";
  content: string;
};

function App() {
  const [provider, setProvider] = useState("auto");
  const [strategy, setStrategy] = useState("balanced");
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function sendMessage(event: React.FormEvent) {
    event.preventDefault();
    if (!input.trim() || loading) return;

    const conversation: Message[] = [
      ...messages,
      { role: "user", content: input.trim() },
    ];

    setLoading(true);
    setError("");

    try {
      const response = await fetch("/api/v1/chat/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          provider,
          strategy,
          fallback: true,
          messages: conversation,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Request failed");
      }

      setMessages([
        ...conversation,
        { role: "assistant", content: data.content },
      ]);
      setInput("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Connection failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="logo">N</span>
          NexusAI
        </div>

        <p className="rail-label">WORKSPACE / 01</p>

        <a className="nav-active" href="#playground">
          ◈ Chat playground
        </a>
        <a className="nav-link" href="#configuration">
          ▤ Configuration
        </a>
        <a className="nav-link" href="#usage">▥ Usage history</a>

        <div className="rail-footer">NEXUS SYSTEM · V1.0</div>
      
      </aside>
      
      <main>
        <header className="masthead">
          <span>AI ORCHESTRATION CONSOLE</span>
          <span>WORKSPACE / 001</span>
        </header>

        <section className="intro">
          <p className="eyebrow">THE NEXUS WORKSPACE</p>
          <h1>Model console<span>.</span></h1>
          <p>One workspace for your AI providers.</p>
        </section>

        <div className="workspace">
          <section className="panel" id="playground">
            <div className="panel-heading">
              <h2>Chat playground</h2>
              <button
                className="quiet"
                disabled={loading}
                onClick={() => {
                  setMessages([]);
                  setError("");
                }}
              >
                Clear
              </button>
            </div>
         

            <div className="conversation">
              {messages.length === 0 && (
                <p className="empty">
                  Your conversation starts here.
                </p>
              )}

              {messages.map((message, index) => (
                <article className={`message ${message.role}`} key={index}>
                  <small>{message.role.toUpperCase()}</small>
                  <p>{message.content}</p>
                </article>
              ))}

              {loading && <p className="empty">Generating…</p>}
            </div>

            <form onSubmit={sendMessage}>
              <textarea
                value={input}
                onChange={(event) => setInput(event.target.value)}
                placeholder="Write your message..."
                disabled={loading}
              />
              {error && <p role="alert" className="error">{error}</p>}
              <button disabled={loading || !input.trim()}>
                {loading ? "Sending…" : "Send message ↗"}
              </button>
            </form>
          </section>

          <section className="panel settings" id="configuration">
            <p className="eyebrow">CONTROL PANEL</p>
            <h2>Configuration</h2>

            <label>
              Provider
              <select value={provider} onChange={(e) => setProvider(e.target.value)}>
                <option value="auto">Automatic</option>
                <option value="gemini">Gemini</option>
                <option value="openai">OpenAI</option>
              </select>
            </label>

            <label>
              Strategy
              <select
                value={strategy}
                onChange={(e) => setStrategy(e.target.value)}
                disabled={provider !== "auto"}
              >
                <option value="balanced">Balanced</option>
                <option value="cost">Cost</option>
                <option value="speed">Speed</option>
                <option value="quality">Quality</option>
              </select>
            </label>

            <div className="note">
              <small>ROUTING</small>
              <p>Automatic fallback is enabled for timeouts and rate limits.</p>
            </div>
          </section>
        </div>
        <UsagePanel refreshKey={messages.length} />
      </main>
    </div>
  );
}

export default App;