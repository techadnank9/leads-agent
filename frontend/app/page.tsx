"use client";

import { useMemo, useState } from "react";

import AccordionPanel from "../components/AccordionPanel";
import type { Lead, LeadsResponse, MetricsResponse } from "../components/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

export default function Page() {
  const [industry, setIndustry] = useState("software");
  const [city, setCity] = useState("san-francisco");
  const [limit, setLimit] = useState(10);
  const [buyerId, setBuyerId] = useState("buyer-001");
  const [paymentProof, setPaymentProof] = useState("");
  const [leads, setLeads] = useState<Lead[]>([]);
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null);
  const [error, setError] = useState<string>("");
  const [loading, setLoading] = useState(false);
  const [steps, setSteps] = useState<Array<{ stage: string; status: string; detail?: string; count?: number; preview?: string }>>([]);

  const avgScore = useMemo(() => {
    if (!leads.length) return 0;
    return Math.round(leads.reduce((s, l) => s + l.score, 0) / leads.length);
  }, [leads]);
  const rankedLeads = useMemo(() => [...leads].sort((a, b) => b.score - a.score), [leads]);

  async function fetchLeads() {
    runLivePipeline();
  }

  async function fetchMetrics() {
    const res = await fetch(`${API_BASE}/metrics`);
    if (!res.ok) return;
    const data: MetricsResponse = await res.json();
    setMetrics(data);
  }

  function runLivePipeline() {
    setLoading(true);
    setError("");
    setSteps([]);
    setLeads([]);

    const url = `${API_BASE}/leads/stream?industry=${encodeURIComponent(industry)}&city=${encodeURIComponent(city)}&limit=${limit}&buyer_id=${encodeURIComponent(buyerId)}&payment_signature=${encodeURIComponent(paymentProof)}`;
    const source = new EventSource(url);

    source.onmessage = (evt) => {
      const payload = JSON.parse(evt.data) as {
        stage: string;
        status: string;
        detail?: string;
        count?: number;
        credits_burned?: number;
        leads?: Lead[];
        raw_apify?: unknown[];
      };
      console.log("[Pipeline Event]", payload.stage, payload);
      if (payload.stage === "lead_finder") {
        console.log("[Apify Raw Results]", payload.raw_apify);
        console.log("[Apify Parsed Leads Sample]", payload.leads);
      }

      let preview = "";
      if (payload.stage === "payment" && payload.credits_burned != null) {
        preview = `Credits burned: ${payload.credits_burned}`;
      }
      if ((payload.stage === "lead_finder" || payload.stage === "lead_enrichment") && payload.leads?.length) {
        const sample = payload.leads
          .slice(0, 3)
          .map((l) => {
            const tags = [];
            if (l.linkedin_url) tags.push("LinkedIn");
            if (l.instagram_url) tags.push("Instagram");
            return `${l.name}${tags.length ? ` [${tags.join("/")}]` : ""}`;
          })
          .join(" | ");
        preview = sample;
      }
      if (payload.stage === "completed" && payload.leads?.length) {
        preview = `Final leads: ${payload.leads.length}`;
      }

      setSteps((prev) => [...prev, { stage: payload.stage, status: payload.status, detail: payload.detail, count: payload.count, preview }]);

      if (payload.stage === "completed" && payload.leads) {
        console.log("[Final Leads]", payload.leads);
        setLeads(payload.leads);
        setLoading(false);
        source.close();
        void fetchMetrics();
      }

      if (payload.stage === "failed") {
        console.error("[Pipeline Failed]", payload.detail);
        setError(payload.detail || "Pipeline failed");
        setLoading(false);
        source.close();
      }
    };

    source.onerror = () => {
      console.error("[Pipeline Error] Stream disconnected");
      setError("Stream disconnected");
      setLoading(false);
      source.close();
    };
  }

  return (
    <main>
      <div className="shell">
        <AccordionPanel title="Lead Search" subtitle="Query real providers" icon="📄" accentClass="accentBlue" defaultOpen>
          <div className="grid">
            <input value={industry} onChange={(e) => setIndustry(e.target.value)} placeholder="Industry" />
            <input value={city} onChange={(e) => setCity(e.target.value)} placeholder="City" />
            <select value={limit} onChange={(e) => setLimit(Number(e.target.value))}>
              <option value={10}>10 leads</option>
              <option value={50}>50 leads</option>
              <option value={100}>100 leads</option>
            </select>
            <input value={buyerId} onChange={(e) => setBuyerId(e.target.value)} placeholder="Buyer ID" />
            <input value={paymentProof} onChange={(e) => setPaymentProof(e.target.value)} placeholder="Nevermined payment proof" />
          </div>
          <div style={{ marginTop: 12 }}>
            <button onClick={fetchLeads} disabled={loading}>{loading ? "Loading..." : "Generate Leads"}</button>
          </div>
          {error ? <p style={{ color: "#c62828" }}>{error}</p> : null}
        </AccordionPanel>

        <AccordionPanel title="Pipeline" subtitle="Live agent execution timeline" icon="⏱️" accentClass="accentMint" defaultOpen>
          {steps.length === 0 ? <p className="small">No run yet.</p> : null}
          <table>
            <thead>
              <tr>
                <th>Stage</th>
                <th>Status</th>
                <th>Count</th>
                <th>Detail</th>
                <th>Data Preview</th>
              </tr>
            </thead>
            <tbody>
              {steps.map((s, idx) => (
                <tr key={`${s.stage}-${idx}`}>
                  <td>{s.stage}</td>
                  <td>{s.status}</td>
                  <td>{s.count ?? "-"}</td>
                  <td>{s.detail ?? "-"}</td>
                  <td>{s.preview || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </AccordionPanel>

        <AccordionPanel title="Results" subtitle="Structured, scored leads" icon="📁" accentClass="accentAmber" defaultOpen>
          <p className="small">{leads.length} leads, average score {avgScore}</p>
          <div className="leadCards">
            {rankedLeads.map((lead, i) => (
              <article key={`${lead.name}-${i}`} className="leadCard">
                <div className="leadTop">
                  <h4>{lead.name}</h4>
                  <div className="scorePill">{lead.score}</div>
                </div>
                <div className="badges">
                  <span className={`badge ${lead.email ? "ok" : ""}`}>Email</span>
                  <span className={`badge ${lead.phone ? "ok" : ""}`}>Phone</span>
                  <span className={`badge ${lead.linkedin_url ? "ok" : ""}`}>LinkedIn</span>
                  <span className={`badge ${lead.instagram_url ? "ok" : ""}`}>Instagram</span>
                </div>
                <p className="small">{lead.social_gap_signal || "No social signal yet"}</p>
                <div className="leadMeta">
                  <span>Website: {lead.website ? <a href={lead.website} target="_blank">{lead.website}</a> : "-"}</span>
                  <span>Email: {lead.email || "-"}</span>
                  <span>Phone: {lead.phone || "-"}</span>
                </div>
                <details className="outreachDetails">
                  <summary>View outreach draft</summary>
                  <pre>{lead.outreach_email || "No outreach draft."}</pre>
                </details>
              </article>
            ))}
          </div>
        </AccordionPanel>

        <AccordionPanel title="Metrics" subtitle="Sales performance" icon="⚙️" accentClass="accentMint">
          <div className="grid">
            <input readOnly value={`Leads Generated: ${metrics?.leads_generated ?? 0}`} />
            <input readOnly value={`Transactions: ${metrics?.transactions ?? 0}`} />
            <input readOnly value={`Revenue: $${metrics?.revenue ?? 0}`} />
            <input readOnly value={`Buyers: ${metrics?.buyers ?? 0}`} />
          </div>
        </AccordionPanel>

        <AccordionPanel title="Agent Wallet" subtitle="Budget and spending controls" icon="👥" accentClass="accentRose">
          <p className="small">
            Backend enforces per-request credit burn and agent budget guard through Nevermined + Privy integration layer.
          </p>
        </AccordionPanel>
      </div>
    </main>
  );
}
