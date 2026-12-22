import { useEffect, useState } from "react";

type UsageRecord = {
  id: number;
  created_at: string;
  provider: string;
  model: string;
  strategy: string;
  fallback_used: number;
  total_tokens: number;
};

export default function UsagePanel({ refreshKey }: { refreshKey: number }) {
  const [records, setRecords] = useState<UsageRecord[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();

    async function loadUsage() {
      try {
        const response = await fetch("/api/v1/usage/?limit=10", {
          signal: controller.signal,
        });

        if (!response.ok) throw new Error("Unable to load usage.");

        setRecords(await response.json());
        setError("");
      } catch {
        if (!controller.signal.aborted) {
          setError("Unable to load usage.");
        }
      }
    }

    void loadUsage();
    return () => controller.abort();
  }, [refreshKey]);

  const tokens = records.reduce((sum, row) => sum + row.total_tokens, 0);

  return (
    <section className="panel usage-panel" id="usage">
      <p className="eyebrow">ACTIVITY / LAST 10 REQUESTS</p>
      <h2>Usage history</h2>

      <div className="usage-stats">
        <div>
          <small>REQUESTS</small>
          <strong>{records.length}</strong>
        </div>
        <div>
          <small>TOKENS</small>
          <strong>{tokens.toLocaleString()}</strong>
        </div>
      </div>

      {error && <p role="alert" className="error">{error}</p>}

      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Provider</th>
              <th>Model</th>
              <th>Strategy</th>
              <th>Tokens</th>
              <th>Date</th>
            </tr>
          </thead>
          <tbody>
            {records.map((row) => (
              <tr key={row.id}>
                <td>{row.provider}</td>
                <td>{row.model}</td>
                <td>{row.strategy}</td>
                <td>{row.total_tokens}</td>
                <td>{new Date(row.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!error && records.length === 0 && <p>No usage recorded yet.</p>}
    </section>
  );
}