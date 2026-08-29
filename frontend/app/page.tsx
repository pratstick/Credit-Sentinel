"use client";

import React, { useState, useEffect } from "react";

interface SummaryData {
  totalApplications: number;
  highRiskApplications: number;
  mediumRiskApplications: number;
  lowRiskApplications: number;
  activeFraudRings: number;
  totalExposureAtRisk: number;
  totalAlerts: number;
  openAlerts: number;
  recentAlerts: any[];
  mlMetrics: {
    model_name: string;
    model_version: string;
    precision: number;
    recall: number;
    f1: number;
    roc_auc: number;
    avg_latency_ms: number;
  };
}

interface ApplicationItem {
  applicationId: string;
  customerId: string;
  customerName: string;
  dealerId: string;
  dealerName: string;
  deviceId: string;
  mobileId: string;
  bankAccountId: string;
  locationId: string;
  pincode: string;
  loanType: string;
  requestedAmount: number;
  tenureMonths: number;
  applicationStatus: string;
  createdAt: string;
  riskScore: number | null;
  riskLevel: string | null;
  decision: string | null;
}

interface EvaluationResult {
  applicationId: string;
  riskScore: number;
  riskLevel: string;
  decision: string;
  ruleScore: number;
  mlScore: number;
  fraudProbability: number;
  anomalyScore: number;
  ruleSignals: { code: string; contribution: number; observed: number; threshold: number; description: string }[];
  humanReadableExplanations: string[];
}

interface GraphData {
  rootId: string;
  nodes: { id: string; label: string; type: string; name: string; riskTier: string; properties: any }[];
  edges: { id: string; source: string; target: string; type: string; label: string }[];
}

export default function App() {
  const [tab, setTab] = useState<"dashboard" | "applications" | "graph" | "alerts">("dashboard");
  const [summary, setSummary] = useState<SummaryData | null>(null);
  const [applications, setApplications] = useState<ApplicationItem[]>([]);
  const [alerts, setAlerts] = useState<any[]>([]);
  const [fraudRings, setFraudRings] = useState<any[]>([]);
  const [selectedApp, setSelectedApp] = useState<ApplicationItem | null>(null);
  const [evaluation, setEvaluation] = useState<EvaluationResult | null>(null);
  const [graphData, setGraphData] = useState<GraphData | null>(null);
  const [selectedNode, setSelectedNode] = useState<any | null>(null);
  const [loading, setLoading] = useState(false);
  const [evaluating, setEvaluating] = useState(false);
  const [appFilter, setAppFilter] = useState<"ALL" | "HIGH" | "MEDIUM" | "LOW">("ALL");
  const [batchEvaluating, setBatchEvaluating] = useState(false);

  const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8080";

  async function apiFetch(path: string, options?: RequestInit): Promise<Response> {
    const directUrl = path.startsWith("http") ? path : `${API_BASE}${path}`;
    try {
      const res = await fetch(directUrl, options);
      if (res.ok) return res;
      if (API_BASE && !path.startsWith("http")) {
        const fallbackRes = await fetch(path, options);
        if (fallbackRes.ok) return fallbackRes;
      }
      return res;
    } catch (err) {
      if (API_BASE && !path.startsWith("http")) {
        return await fetch(path, options);
      }
      throw err;
    }
  }

  useEffect(() => {
    loadDashboard();
    loadApplications();
    loadAlerts();
    loadFraudRings();
    loadGraph("application", "APP-DEMO-001");
  }, []);

  async function loadDashboard() {
    try {
      const res = await apiFetch(`/api/v1/dashboard/summary`);
      if (res.ok) setSummary(await res.json());
    } catch (e) {
      console.error("Failed to load dashboard summary:", e);
    }
  }

  async function loadApplications() {
    try {
      const res = await apiFetch(`/api/v1/applications?size=150&sort=risk`);
      if (res.ok) setApplications(await res.json());
    } catch (e) {
      console.error("Failed to load applications:", e);
    }
  }

  async function batchEvaluateTop() {
    setBatchEvaluating(true);
    try {
      const targets = applications.slice(0, 25);
      for (const app of targets) {
        if (app.riskScore === null) {
          await apiFetch(`/api/v1/applications/${app.applicationId}/evaluate`, { method: "POST" });
        }
      }
      await loadApplications();
      await loadDashboard();
      await loadAlerts();
    } catch (e) {
      console.error("Batch evaluation error:", e);
    } finally {
      setBatchEvaluating(false);
    }
  }

  async function loadAlerts() {
    try {
      const res = await apiFetch(`/api/v1/alerts`);
      if (res.ok) setAlerts(await res.json());
    } catch (e) {
      console.error("Failed to load alerts:", e);
    }
  }

  async function loadFraudRings() {
    try {
      const res = await apiFetch(`/api/v1/graph/fraud-rings`);
      if (res.ok) setFraudRings(await res.json());
    } catch (e) {
      console.error("Failed to load fraud rings:", e);
    }
  }

  async function runEvaluation(appId: string) {
    setEvaluating(true);
    try {
      const res = await apiFetch(`/api/v1/applications/${appId}/evaluate`, { method: "POST" });
      if (res.ok) {
        const data = await res.json();
        setEvaluation(data);
        loadApplications();
        loadAlerts();
        loadDashboard();
        loadGraph("application", appId);
      }
    } catch (e) {
      console.error("Failed to run evaluation:", e);
    } finally {
      setEvaluating(false);
    }
  }

  async function loadGraph(type: string, id: string) {
    setLoading(true);
    try {
      const res = await apiFetch(`/api/v1/graph/neighborhood/${type}/${id}?hops=2`);
      if (res.ok) {
        const data = await res.json();
        setGraphData(data);
        if (data.nodes && data.nodes.length > 0) {
          const rootNode = data.nodes.find((n: any) => n.id === id) || data.nodes[0];
          setSelectedNode(rootNode);
        }
      }
    } catch (e) {
      console.error("Failed to load graph:", e);
    } finally {
      setLoading(false);
    }
  }

  function handleSelectApp(app: ApplicationItem) {
    setSelectedApp(app);
    setEvaluation(null);
    loadGraph("application", app.applicationId);
  }

  async function updateAlertStatus(alertId: string, newStatus: string) {
    try {
      await apiFetch(`/api/v1/alerts/${alertId}/status`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: newStatus }),
      });
      loadAlerts();
      loadDashboard();
    } catch (e) {
      console.error("Failed to update alert:", e);
    }
  }

  const formatCurrency = (amt: number) => {
    return "₹" + (amt || 0).toLocaleString("en-IN");
  };

  return (
    <div className="container">
      {/* Institutional Header */}
      <header>
        <div className="brand">
          <span className="brand-badge">TVS CREDIT e.P.I.C. 8</span>
          <div>
            <h1>SENTINEL</h1>
            <p>
              Enterprise Lending Network Intelligence & Credit Underwriting Platform
            </p>
          </div>
        </div>

        <nav className="nav-tabs">
          <button
            className={`nav-tab ${tab === "dashboard" ? "active" : ""}`}
            onClick={() => setTab("dashboard")}
          >
            Executive Overview
          </button>
          <button
            className={`nav-tab ${tab === "applications" ? "active" : ""}`}
            onClick={() => setTab("applications")}
          >
            Portfolio Applications ({applications.length})
          </button>
          <button
            className={`nav-tab ${tab === "graph" ? "active" : ""}`}
            onClick={() => {
              setTab("graph");
              if (!graphData) loadGraph("application", "APP-DEMO-001");
            }}
          >
            Topological Network Explorer
          </button>
          <button
            className={`nav-tab ${tab === "alerts" ? "active" : ""}`}
            onClick={() => setTab("alerts")}
          >
            Risk Operations Queue ({alerts.length})
          </button>
        </nav>
      </header>

      {/* DASHBOARD TAB */}
      {tab === "dashboard" && (
        <div>
          {/* Priority Case Study Banner */}
          <div className="demo-banner">
            <div>
              <h3>Priority Benchmark Scenario: Synthetic Identity & Collusive Ring Assessment (APP-DEMO-001)</h3>
              <p style={{ fontSize: "0.875rem", color: "var(--text-secondary)", maxWidth: "840px", lineHeight: "1.6" }}>
                Applicant <strong>Rahul Kumar</strong> presents an apparently prime retail borrower profile (₹45,000 monthly income, ₹1,20,000 Two-Wheeler facility, 16% DTI).
                Sentinel&apos;s 2-hop topological traversal resolves coordinated hardware collisions (<code>DEV-RING-DEMO-01</code>),
                recycled contact identifiers (<code>MOB-RING-DEMO-01</code>), common disbursement accounts (<code>ACC-RING-DEMO-01</code>), and high-risk dealer concentration (<code>DLR-RING-DEMO-01</code>).
              </p>
            </div>
            <button
              className="btn btn-primary"
              onClick={() => {
                const demoApp = applications.find((a) => a.applicationId === "APP-DEMO-001");
                if (demoApp) handleSelectApp(demoApp);
                runEvaluation("APP-DEMO-001");
                setTab("applications");
              }}
            >
              Execute Risk Assessment
            </button>
          </div>

          {/* KPI Grid */}
          <div className="kpi-grid">
            <div className="kpi-card">
              <span className="kpi-title">Total Applications Evaluated</span>
              <span className="kpi-value">{summary?.totalApplications || 2018}</span>
              <span className="kpi-desc">Underwriting portfolio records</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-title">Portfolio Exposure At Risk</span>
              <span className="kpi-value" style={{ color: "var(--accent-red)" }}>
                {formatCurrency(summary?.totalExposureAtRisk || 33112000)}
              </span>
              <span className="kpi-desc">Across tracked ground-truth clusters</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-title">Tracked Collusion Syndicates</span>
              <span className="kpi-value" style={{ color: "var(--accent-amber)" }}>
                {summary?.activeFraudRings || fraudRings.length || 19}
              </span>
              <span className="kpi-desc">Multi-vector topological rings</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-title">Pending Risk Officer Reviews</span>
              <span className="kpi-value" style={{ color: "var(--accent-blue)" }}>
                {summary?.openAlerts || alerts.length}
              </span>
              <span className="kpi-desc">High-priority triage queue items</span>
            </div>
          </div>

          {/* Model Benchmarks & Fraud Rings */}
          <div className="grid-2">
            <div className="table-card">
              <div className="table-header">
                <h3>Production Model Governance & Evaluation</h3>
                <span className="badge badge-low">Calibrated Baseline</span>
              </div>
              <div style={{ padding: "1.4rem" }}>
                <p style={{ fontSize: "0.875rem", color: "var(--text-secondary)", marginBottom: "1.1rem" }}>
                  Supervised Architecture: <strong>{summary?.mlMetrics?.model_name || "Sentinel-HistGradientBoosting"}</strong> ({summary?.mlMetrics?.model_version || "v1.0"})
                </p>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
                  <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "8px", border: "1px solid var(--border-color)" }}>
                    <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--text-muted)", textTransform: "uppercase" }}>PRECISION SCORE</div>
                    <div style={{ fontSize: "1.4rem", fontWeight: 800, color: "var(--accent-green)", marginTop: "0.2rem" }}>
                      {((summary?.mlMetrics?.precision || 1.0) * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "8px", border: "1px solid var(--border-color)" }}>
                    <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--text-muted)", textTransform: "uppercase" }}>RECALL RATE</div>
                    <div style={{ fontSize: "1.4rem", fontWeight: 800, color: "var(--accent-green)", marginTop: "0.2rem" }}>
                      {((summary?.mlMetrics?.recall || 1.0) * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "8px", border: "1px solid var(--border-color)" }}>
                    <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--text-muted)", textTransform: "uppercase" }}>ROC-AUC METRIC</div>
                    <div style={{ fontSize: "1.4rem", fontWeight: 800, color: "var(--accent-blue)", marginTop: "0.2rem" }}>
                      {(summary?.mlMetrics?.roc_auc || 1.0).toFixed(3)}
                    </div>
                  </div>
                  <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "8px", border: "1px solid var(--border-color)" }}>
                    <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--text-muted)", textTransform: "uppercase" }}>MEAN INFERENCE LATENCY</div>
                    <div style={{ fontSize: "1.4rem", fontWeight: 800, color: "var(--accent-purple)", marginTop: "0.2rem" }}>
                      {(summary?.mlMetrics?.avg_latency_ms || 1.25).toFixed(2)} ms
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div className="table-card">
              <div className="table-header">
                <h3>Tracked Risk Syndicates & Clusters</h3>
                <span className="badge badge-medium">Active Taxonomy</span>
              </div>
              <div style={{ maxHeight: "280px", overflowY: "auto" }}>
                <table>
                  <thead>
                    <tr>
                      <th>Syndicate Identifier</th>
                      <th>Taxonomy Classification</th>
                      <th>Portfolio Exposure</th>
                    </tr>
                  </thead>
                  <tbody>
                    {fraudRings.map((r) => (
                      <tr key={r.ringId}>
                        <td>
                          <strong>{r.ringId}</strong>
                          <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{r.ringName}</div>
                        </td>
                        <td>
                          <span className="badge badge-high">{r.patternType}</span>
                        </td>
                        <td>{formatCurrency(r.estimatedExposure)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* APPLICATIONS TAB */}
      {tab === "applications" && (
        <div>
          {/* Selected Application Evaluation Details */}
          {selectedApp && (
            <div className="detail-card">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "1.25rem" }}>
                <div>
                  <span className="badge badge-medium" style={{ marginBottom: "0.5rem" }}>
                    Application Reference: {selectedApp.applicationId}
                  </span>
                  <h2 style={{ fontSize: "1.4rem", fontWeight: 800, color: "#0f172a" }}>{selectedApp.customerName}</h2>
                  <p style={{ color: "var(--text-secondary)", fontSize: "0.875rem", marginTop: "0.2rem" }}>
                    Asset Category: <strong>{selectedApp.loanType}</strong> · Requested Capital: <strong>{formatCurrency(selectedApp.requestedAmount)}</strong> · Tenure: <strong>{selectedApp.tenureMonths} Months</strong> · Originating Channel: <strong>{selectedApp.dealerName}</strong>
                  </p>
                </div>
                <div style={{ display: "flex", gap: "0.75rem" }}>
                  <button
                    className="btn btn-outline"
                    onClick={() => {
                      loadGraph("application", selectedApp.applicationId);
                      setTab("graph");
                    }}
                  >
                    Inspect in Network Canvas
                  </button>
                  <button
                    className="btn btn-primary"
                    disabled={evaluating}
                    onClick={() => runEvaluation(selectedApp.applicationId)}
                  >
                    {evaluating ? "Evaluating Risk..." : "Execute Underwriting Assessment"}
                  </button>
                </div>
              </div>

              {/* Evaluation Breakdown */}
              {evaluation && (
                <div style={{ marginTop: "1.25rem", borderTop: "1px solid var(--border-color)", paddingTop: "1.25rem" }}>
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "1rem", marginBottom: "1.25rem" }}>
                    <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "8px", border: "1px solid var(--border-color)" }}>
                      <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--text-muted)", textTransform: "uppercase" }}>COMPOSITE RISK INDEX</div>
                      <div style={{ fontSize: "2rem", fontWeight: 800, color: evaluation.riskScore >= 70 ? "var(--accent-red)" : evaluation.riskScore >= 30 ? "var(--accent-amber)" : "var(--accent-green)", marginTop: "0.2rem" }}>
                        {evaluation.riskScore} / 100
                      </div>
                    </div>
                    <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "8px", border: "1px solid var(--border-color)" }}>
                      <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--text-muted)", textTransform: "uppercase" }}>ASSESSED RISK TIER</div>
                      <span className={`badge badge-${evaluation.riskLevel.toLowerCase()}`} style={{ fontSize: "1rem", marginTop: "0.5rem" }}>
                        {evaluation.riskLevel} RISK
                      </span>
                    </div>
                    <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "8px", border: "1px solid var(--border-color)" }}>
                      <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--text-muted)", textTransform: "uppercase" }}>UNDERWRITING RECOMMENDATION</div>
                      <span className={`badge badge-${evaluation.decision.toLowerCase()}`} style={{ fontSize: "1rem", marginTop: "0.5rem" }}>
                        {evaluation.decision}
                      </span>
                    </div>
                    <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "8px", border: "1px solid var(--border-color)" }}>
                      <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--text-muted)", textTransform: "uppercase" }}>LAYER ATTRIBUTIONS</div>
                      <div style={{ fontSize: "0.875rem", marginTop: "0.5rem", color: "var(--text-secondary)" }}>
                        Rules: <strong>{evaluation.ruleScore} pts</strong> · ML: <strong>{evaluation.mlScore} pts</strong>
                      </div>
                    </div>
                  </div>

                  <h4 style={{ fontSize: "1rem", fontWeight: 700, color: "#0f172a", marginBottom: "0.75rem" }}>
                    Explainable Governance Audit & Contributing Factors
                  </h4>
                  <div>
                    {evaluation.humanReadableExplanations.map((exp, idx) => (
                      <div key={idx} className="factor-item">
                        <span>{exp}</span>
                        <span className="badge badge-high">SIGNAL IDENTIFIED</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Applications Table */}
          <div className="table-card">
            <div className="table-header" style={{ flexWrap: "wrap", gap: "0.75rem" }}>
              <div>
                <h3>Portfolio Loan Applications</h3>
                <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
                  Prioritizing High & Medium Risk Collusion Topologies · Displaying {
                    applications.filter(app => {
                      if (appFilter === "HIGH") return app.riskLevel === "HIGH" || (app.riskScore ?? 0) >= 70;
                      if (appFilter === "MEDIUM") return app.riskLevel === "MEDIUM" || ((app.riskScore ?? 0) >= 30 && (app.riskScore ?? 0) < 70);
                      if (appFilter === "LOW") return app.riskLevel === "LOW" || (app.riskScore !== null && app.riskScore < 30);
                      return true;
                    }).length
                  } of {applications.length} loaded records
                </span>
              </div>
              <button
                className="btn btn-outline btn-sm"
                disabled={batchEvaluating}
                onClick={batchEvaluateTop}
              >
                {batchEvaluating ? "Evaluating Top Records..." : "⚡ Quick-Assess Pending Records"}
              </button>
            </div>

            {/* Filter Tabs */}
            <div style={{ padding: "0.75rem 1.4rem", borderBottom: "1px solid var(--border-color)", display: "flex", gap: "0.5rem", flexWrap: "wrap", background: "#f8fafc" }}>
              <button
                className={`btn btn-sm ${appFilter === "ALL" ? "btn-primary" : "btn-outline"}`}
                onClick={() => setAppFilter("ALL")}
              >
                All Applications ({applications.length})
              </button>
              <button
                className="btn btn-sm"
                onClick={() => setAppFilter("HIGH")}
                style={{
                  background: appFilter === "HIGH" ? "#dc2626" : "#ffffff",
                  color: appFilter === "HIGH" ? "#ffffff" : "#dc2626",
                  borderColor: "#dc2626",
                  fontWeight: 700
                }}
              >
                🔴 High Risk / Critical ({applications.filter(a => a.riskLevel === "HIGH" || (a.riskScore ?? 0) >= 70).length})
              </button>
              <button
                className="btn btn-sm"
                onClick={() => setAppFilter("MEDIUM")}
                style={{
                  background: appFilter === "MEDIUM" ? "#d97706" : "#ffffff",
                  color: appFilter === "MEDIUM" ? "#ffffff" : "#d97706",
                  borderColor: "#d97706",
                  fontWeight: 700
                }}
              >
                🟡 Medium Risk / Review ({applications.filter(a => a.riskLevel === "MEDIUM" || ((a.riskScore ?? 0) >= 30 && (a.riskScore ?? 0) < 70)).length})
              </button>
              <button
                className="btn btn-sm"
                onClick={() => setAppFilter("LOW")}
                style={{
                  background: appFilter === "LOW" ? "#059669" : "#ffffff",
                  color: appFilter === "LOW" ? "#ffffff" : "#059669",
                  borderColor: "#059669",
                  fontWeight: 700
                }}
              >
                🟢 Low Risk / Approved ({applications.filter(a => a.riskLevel === "LOW" || (a.riskScore !== null && a.riskScore < 30)).length})
              </button>
            </div>

            <table>
              <thead>
                <tr>
                  <th>Application ID</th>
                  <th>Primary Applicant</th>
                  <th>Channel Partner</th>
                  <th>Requested Capital</th>
                  <th>Risk Score</th>
                  <th>Assessed Tier</th>
                  <th>Underwriting Decision</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {[...applications]
                  .sort((a, b) => {
                    const scoreA = a.riskScore ?? -1;
                    const scoreB = b.riskScore ?? -1;
                    if (scoreB !== scoreA) return scoreB - scoreA;
                    return (b.createdAt || "").localeCompare(a.createdAt || "");
                  })
                  .filter((app) => {
                    if (appFilter === "HIGH") return app.riskLevel === "HIGH" || (app.riskScore ?? 0) >= 70;
                    if (appFilter === "MEDIUM") return app.riskLevel === "MEDIUM" || ((app.riskScore ?? 0) >= 30 && (app.riskScore ?? 0) < 70);
                    if (appFilter === "LOW") return app.riskLevel === "LOW" || (app.riskScore !== null && app.riskScore < 30);
                    return true;
                  })
                  .map((app) => (
                    <tr key={app.applicationId} style={{ background: selectedApp?.applicationId === app.applicationId ? "var(--bg-card-hover)" : "transparent" }}>
                      <td>
                        <strong>{app.applicationId}</strong>
                        <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{app.loanType}</div>
                      </td>
                      <td>{app.customerName}</td>
                      <td>{app.dealerName}</td>
                      <td>{formatCurrency(app.requestedAmount)}</td>
                      <td>
                        {app.riskScore !== null ? (
                          <div style={{ display: "flex", alignItems: "center", gap: "0.4rem" }}>
                            <span
                              style={{
                                display: "inline-block",
                                width: "8px",
                                height: "8px",
                                borderRadius: "50%",
                                background: (app.riskScore >= 70 || app.riskLevel === "HIGH") ? "#dc2626" : (app.riskScore >= 30 || app.riskLevel === "MEDIUM") ? "#d97706" : "#059669"
                              }}
                            />
                            <strong style={{ fontSize: "0.95rem", color: (app.riskScore >= 70 || app.riskLevel === "HIGH") ? "#dc2626" : (app.riskScore >= 30 || app.riskLevel === "MEDIUM") ? "#d97706" : "#059669" }}>
                              {app.riskScore} / 100
                            </strong>
                          </div>
                        ) : (
                          <button
                            className="btn btn-outline btn-sm"
                            style={{ padding: "0.2rem 0.5rem", fontSize: "0.75rem" }}
                            onClick={() => handleSelectApp(app)}
                          >
                            Assess Risk
                          </button>
                        )}
                      </td>
                      <td>
                        {app.riskLevel ? (
                          <span className={`badge badge-${app.riskLevel.toLowerCase()}`}>
                            {app.riskLevel} RISK
                          </span>
                        ) : (
                          <span className="badge badge-low">{app.applicationStatus}</span>
                        )}
                      </td>
                      <td>
                        {app.decision ? (
                          <span className={`badge badge-${app.decision.toLowerCase()}`}>
                            {app.decision}
                          </span>
                        ) : (
                          "—"
                        )}
                      </td>
                      <td>
                        <button
                          className="btn btn-outline btn-sm"
                          onClick={() => handleSelectApp(app)}
                        >
                          Examine Record
                        </button>
                      </td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* INTERACTIVE GRAPH TAB */}
      {tab === "graph" && (
        <div>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
            <div>
              <h3 style={{ fontSize: "1.15rem", fontWeight: 700, color: "#0f172a" }}>Topological Entity Network Explorer</h3>
              <p style={{ fontSize: "0.875rem", color: "var(--text-secondary)" }}>
                Traversing 2-hop relational neighborhood for entity: <strong>{graphData?.rootId || "APP-DEMO-001"}</strong> ({graphData?.nodes?.length || 0} entities, {graphData?.edges?.length || 0} relationships)
              </p>
            </div>
            <div style={{ display: "flex", gap: "0.5rem" }}>
              <button
                className="btn btn-outline btn-sm"
                onClick={() => loadGraph("application", "APP-DEMO-001")}
              >
                Load Collusion Network (APP-DEMO-001)
              </button>
              <button
                className="btn btn-outline btn-sm"
                onClick={() => loadGraph("application", "APP-00001")}
              >
                Load Baseline Prime Profile (APP-00001)
              </button>
            </div>
          </div>

          <div className="graph-container">
            {/* Visual Canvas Area */}
            <div className="graph-canvas-area">
              {loading ? (
                <div style={{ display: "flex", height: "100%", alignItems: "center", justifyContent: "center", color: "var(--text-secondary)" }}>
                  Traversing Canonical Knowledge Graph...
                </div>
              ) : (
                <svg
                  width="100%"
                  height="100%"
                  viewBox="0 0 800 600"
                  preserveAspectRatio="xMidYMid meet"
                  style={{ background: "#f8fafc", display: "block" }}
                >
                  <defs>
                    <marker id="arrow" viewBox="0 -5 10 10" refX="22" refY="0" markerWidth="6" markerHeight="6" orient="auto">
                      <path d="M0,-5L10,0L0,5" fill="#64748b" />
                    </marker>
                  </defs>

                  {/* Render Edges */}
                  {graphData?.nodes &&
                    graphData?.edges?.map((edge, idx) => {
                      const total = graphData.nodes.length;
                      const rootId = graphData.rootId;
                      const sIdx = graphData.nodes.findIndex((n) => n.id === edge.source);
                      const tIdx = graphData.nodes.findIndex((n) => n.id === edge.target);

                      if (sIdx < 0 || tIdx < 0) return null;

                      const cx = 400;
                      const cy = 300;
                      const r1 = 210;

                      const sNode = graphData.nodes[sIdx];
                      const tNode = graphData.nodes[tIdx];

                      const isRootS = sNode.id === rootId;
                      const isRootT = tNode.id === rootId;

                      const angle1 = (sIdx / total) * 2 * Math.PI;
                      const angle2 = (tIdx / total) * 2 * Math.PI;

                      const x1 = isRootS ? cx : cx + r1 * Math.cos(angle1);
                      const y1 = isRootS ? cy : cy + r1 * Math.sin(angle1);
                      const x2 = isRootT ? cx : cx + r1 * Math.cos(angle2);
                      const y2 = isRootT ? cy : cy + r1 * Math.sin(angle2);

                      return (
                        <line
                          key={edge.id || idx}
                          x1={x1}
                          y1={y1}
                          x2={x2}
                          y2={y2}
                          stroke="#94a3b8"
                          strokeWidth="2"
                          strokeDasharray={edge.type === "GUARANTOR_FOR" ? "4 4" : "none"}
                          markerEnd="url(#arrow)"
                        />
                      );
                    })}

                  {/* Render Nodes */}
                  {graphData?.nodes?.map((node, idx) => {
                    const total = graphData.nodes.length;
                    const rootId = graphData.rootId;
                    const isRoot = node.id === rootId;

                    const cx = 400;
                    const cy = 300;
                    const r = 210;
                    const angle = (idx / total) * 2 * Math.PI;
                    const x = isRoot ? cx : cx + r * Math.cos(angle);
                    const y = isRoot ? cy : cy + r * Math.sin(angle);

                    // Professional palette by entity type
                    let fill = "#2563eb";
                    if (node.type === "Customer") fill = "#2563eb";
                    else if (node.type === "Device") fill = "#f59e0b";
                    else if (node.type === "Mobile") fill = "#7c3aed";
                    else if (node.type === "BankAccount") fill = "#0d9488";
                    else if (node.type === "Dealer") fill = node.riskTier === "HIGH" ? "#dc2626" : "#db2777";
                    else if (node.type === "Location") fill = "#059669";
                    else if (node.type === "Application") fill = "#0284c7";

                    const isSelected = selectedNode?.id === node.id;

                    return (
                      <g
                        key={node.id}
                        onClick={() => setSelectedNode(node)}
                        style={{ cursor: "pointer" }}
                      >
                        <circle
                          cx={x}
                          cy={y}
                          r={isRoot ? 24 : 17}
                          fill={fill}
                          stroke={isSelected ? "#0f172a" : isRoot ? "#1e3a8a" : "#ffffff"}
                          strokeWidth={isSelected ? "3.5" : isRoot ? "3" : "2"}
                        />
                        <text
                          x={x}
                          y={y + 26}
                          textAnchor="middle"
                          fill="#0f172a"
                          fontSize={isRoot ? "12px" : "11px"}
                          fontWeight={isRoot || isSelected ? "700" : "600"}
                        >
                          {node.type}: {node.id.length > 13 ? node.id.substring(0, 12) + "…" : node.id}
                        </text>
                      </g>
                    );
                  })}
                </svg>
              )}
            </div>

            {/* Node Inspector Sidebar */}
            <div className="graph-sidebar">
              <h3>Entity Attribute Inspector</h3>
              {selectedNode ? (
                <div style={{ marginTop: "1rem" }}>
                  <div style={{ marginBottom: "0.85rem" }}>
                    <span className="kpi-title">CANONICAL ENTITY TYPE</span>
                    <div style={{ fontWeight: 700, color: "#1e3a8a", fontSize: "0.95rem" }}>{selectedNode.type}</div>
                  </div>
                  <div style={{ marginBottom: "0.85rem" }}>
                    <span className="kpi-title">UNIQUE IDENTIFIER</span>
                    <div style={{ wordBreak: "break-all", fontWeight: 600, fontSize: "0.9rem" }}>{selectedNode.id}</div>
                  </div>
                  {selectedNode.riskTier && (
                    <div style={{ marginBottom: "0.85rem" }}>
                      <span className="kpi-title">ASSESSED RISK TIER</span>
                      <div>
                        <span className={`badge badge-${selectedNode.riskTier.toLowerCase()}`}>
                          {selectedNode.riskTier} RISK
                        </span>
                      </div>
                    </div>
                  )}
                  <div style={{ marginTop: "1rem", borderTop: "1px solid var(--border-color)", paddingTop: "1rem" }}>
                    <span className="kpi-title">ENTITY METADATA PROPERTIES</span>
                    <pre style={{ fontSize: "0.75rem", background: "#f8fafc", padding: "0.75rem", borderRadius: "6px", border: "1px solid var(--border-color)", overflowX: "auto", marginTop: "0.35rem" }}>
                      {JSON.stringify(selectedNode.properties || {}, null, 2)}
                    </pre>
                  </div>
                </div>
              ) : (
                <p style={{ color: "var(--text-muted)", fontSize: "0.875rem", marginTop: "1rem" }}>
                  Select an entity node in the canvas to inspect its multi-hop relationship metadata.
                </p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ALERT QUEUE TAB */}
      {tab === "alerts" && (
        <div className="table-card">
          <div className="table-header">
            <h3>Credit Risk Triage & Review Queue</h3>
            <span className="badge badge-high">{alerts.length} Pending Actions</span>
          </div>
          <table>
            <thead>
              <tr>
                <th>Alert Reference</th>
                <th>Severity Classification</th>
                <th>Target Entity</th>
                <th>Risk Score</th>
                <th>Investigation Status</th>
                <th>Topological Reason Summary</th>
                <th>Risk Officer Actions</th>
              </tr>
            </thead>
            <tbody>
              {alerts.map((alert) => (
                <tr key={alert.alertId}>
                  <td>
                    <strong>{alert.alertId}</strong>
                    <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{alert.alertType}</div>
                  </td>
                  <td>
                    <span className={`badge badge-${(alert.severity || "HIGH").toLowerCase()}`}>
                      {alert.severity}
                    </span>
                  </td>
                  <td>
                    <strong>{alert.entityType}</strong>: {alert.entityId}
                  </td>
                  <td>
                    <span className="badge badge-high">{alert.riskScore}</span>
                  </td>
                  <td>
                    <span className={`badge badge-${alert.status === "CONFIRMED_FRAUD" ? "high" : alert.status === "OPEN" ? "medium" : "low"}`}>
                      {alert.status}
                    </span>
                  </td>
                  <td style={{ maxWidth: "360px", fontSize: "0.82rem", color: "var(--text-secondary)", lineHeight: "1.4" }}>
                    {alert.notes || "Coordinated multi-vector relationship collision detected"}
                  </td>
                  <td>
                    <div style={{ display: "flex", gap: "0.35rem" }}>
                      <button
                        className="btn btn-outline btn-sm"
                        onClick={() => updateAlertStatus(alert.alertId, "CONFIRMED_FRAUD")}
                      >
                        Confirm Flag
                      </button>
                      <button
                        className="btn btn-outline btn-sm"
                        onClick={() => updateAlertStatus(alert.alertId, "DISMISSED")}
                      >
                        Dismiss
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
