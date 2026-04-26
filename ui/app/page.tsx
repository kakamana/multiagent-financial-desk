"use client";

import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

type AgentView = {
  role: string;
  view: string;
  confidence: number;
  rationale: string;
  sources: { id: string; ticker: string; score: number; text: string }[];
};

type DebateRound = {
  round: number;
  views: Record<string, { view: string; confidence: number; rationale: string }>;
};

type ResearchResponse = {
  analyst_view: AgentView;
  risk_view: AgentView;
  compliance_check: AgentView;
  final_call: string;
  final_reason: string;
  debate_trace: DebateRound[];
  audit_id: string;
  ticker: string;
  question: string;
  decision_aid_disclaimer: string;
};

const DEMO = [
  { question: "Should we increase exposure to ACM this quarter?", ticker: "ACM" },
  { question: "What are the key risks for FXT right now?", ticker: "FXT" },
  { question: "Are there any compliance flags on PLR?", ticker: "PLR" },
];

const TONE: Record<string, string> = {
  buy: "bg-emerald-100 text-emerald-800",
  hold: "bg-slate-100 text-slate-800",
  trim: "bg-amber-100 text-amber-800",
  block: "bg-rose-100 text-rose-800",
  ok: "bg-emerald-100 text-emerald-800",
  warn: "bg-amber-100 text-amber-800",
  pass: "bg-emerald-100 text-emerald-800",
  review: "bg-amber-100 text-amber-800",
};

export default function Home() {
  const [question, setQuestion] = useState(DEMO[0].question);
  const [ticker, setTicker] = useState(DEMO[0].ticker);
  const [resp, setResp] = useState<ResearchResponse | null>(null);
  const [loading, setLoading] = useState(false);

  async function run() {
    setLoading(true);
    try {
      const r = await fetch(`${API}/research`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, ticker }),
      });
      setResp(await r.json());
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen p-8 max-w-6xl mx-auto">
      <h1 className="text-3xl font-bold">Multi-Agent Research Desk</h1>
      <p className="opacity-70 mb-6">
        Analyst + risk + compliance agents debate a ticker question. Compliance can veto.
      </p>

      <div className="flex gap-2 mb-3">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          className="flex-1 rounded-xl border px-3 py-2"
          placeholder="Ask a research question..."
        />
        <input
          value={ticker}
          onChange={(e) => setTicker(e.target.value)}
          className="w-24 rounded-xl border px-3 py-2 uppercase"
          placeholder="Ticker"
        />
        <button
          onClick={run}
          disabled={loading}
          className="rounded-xl px-4 py-2 bg-black text-white disabled:opacity-50"
        >
          {loading ? "Debating..." : "Run debate"}
        </button>
      </div>
      <div className="flex flex-wrap gap-2 text-xs opacity-70 mb-6">
        {DEMO.map((d) => (
          <button
            key={d.question}
            onClick={() => { setQuestion(d.question); setTicker(d.ticker); }}
            className="rounded-full border px-2 py-1 hover:bg-gray-50"
          >
            {d.ticker} · {d.question}
          </button>
        ))}
      </div>

      {resp && (
        <>
          <div className="rounded-2xl border p-4 mb-6">
            <div className="flex items-center gap-3">
              <div className="text-xs uppercase opacity-60">Final call</div>
              <span className={"px-3 py-1 rounded-full text-sm font-semibold " + (TONE[resp.final_call] ?? "")}>
                {resp.final_call.toUpperCase()}
              </span>
              {resp.final_call === "block" && (
                <span className="text-xs text-rose-700 font-semibold">COMPLIANCE VETO</span>
              )}
            </div>
            <div className="mt-2 text-sm opacity-80">{resp.final_reason}</div>
          </div>

          <div className="grid grid-cols-3 gap-4">
            {[
              { v: resp.analyst_view, label: "Analyst" },
              { v: resp.risk_view, label: "Risk" },
              { v: resp.compliance_check, label: "Compliance" },
            ].map(({ v, label }) => (
              <div key={label} className="rounded-2xl border p-4">
                <div className="flex items-center justify-between">
                  <div className="text-xs uppercase opacity-60">{label}</div>
                  <span className={"px-2 py-0.5 text-xs rounded " + (TONE[v.view] ?? "bg-slate-100 text-slate-800")}>
                    {v.view}
                  </span>
                </div>
                <div className="mt-1 text-xs opacity-60">conf {(v.confidence * 100).toFixed(0)}%</div>
                <div className="mt-2 text-sm">{v.rationale}</div>
                <div className="mt-3 text-[11px] opacity-70 max-h-40 overflow-auto">
                  <div className="uppercase opacity-60 mb-1">Top sources</div>
                  {v.sources.slice(0, 3).map((s, i) => (
                    <div key={i} className="border-t py-1">
                      <span className="font-mono">{s.id}</span>{" "}
                      <span className="opacity-60">({s.score.toFixed(2)})</span>
                      <div className="opacity-80">{s.text}</div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>

          <div className="mt-6 rounded-2xl border p-4">
            <div className="text-xs uppercase opacity-60">Debate trace ({resp.debate_trace.length} rounds)</div>
            <ul className="mt-2 text-xs">
              {resp.debate_trace.map((r) => (
                <li key={r.round} className="py-2 border-t first:border-t-0">
                  <div className="font-semibold">Round {r.round}</div>
                  {Object.entries(r.views).map(([role, info]) => (
                    <div key={role} className="ml-2">
                      <span className="font-mono">{role}</span>:{" "}
                      <span className={"px-1.5 py-0.5 rounded " + (TONE[info.view] ?? "")}>{info.view}</span>{" "}
                      <span className="opacity-60">({(info.confidence * 100).toFixed(0)}%)</span>{" "}
                      <span className="opacity-70">— {info.rationale}</span>
                    </div>
                  ))}
                </li>
              ))}
            </ul>
          </div>

          <p className="mt-6 text-xs opacity-60 italic">{resp.decision_aid_disclaimer}</p>
        </>
      )}
    </main>
  );
}
