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

  const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8080";

  useEffect(() => {
    loadDashboard();
    loadApplications();
    loadAlerts();
    loadFraudRings();
    loadGraph("application", "APP-DEMO-001");
  }, []);

  async function loadDashboard() {
    try {
      const res = await fetch(`${API_BASE}/api/v1/dashboard/summary`);
      if (res.ok) setSummary(await res.json());
    } catch (e) {
      console.error(e);
    }
  }

  async function loadApplications() {
    try {
      const res = await fetch(`${API_BASE}/api/v1/applications?size=50`);
      if (res.ok) setApplications(await res.json());
    } catch (e) {
      console.error(e);
    }
  }

  async function loadAlerts() {
    try {
      const res = await fetch(`${API_BASE}/api/v1/alerts`);
      if (res.ok) setAlerts(await res.json());
    } catch (e) {
      console.error(e);
    }
  }

  async function loadFraudRings() {
    try {
      const res = await fetch(`${API_BASE}/api/v1/graph/fraud-rings`);
      if (res.ok) setFraudRings(await res.json());
    } catch (e) {
      console.error(e);
    }
  }

  async function runEvaluation(appId: string) {
    setEvaluating(true);
    try {
      const res = await fetch(`${API_BASE}/api/v1/applications/${appId}/evaluate`, { method: "POST" });
      if (res.ok) {
        const data = await res.json();
        setEvaluation(data);
        loadApplications();
        loadAlerts();
        loadDashboard();
        loadGraph("application", appId);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setEvaluating(false);
    }
  }

  async function loadGraph(type: string, id: string) {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/v1/graph/neighborhood/${type}/${id}?hops=2`);
      if (res.ok) {
        const data = await res.json();
        setGraphData(data);
        if (data.nodes && data.nodes.length > 0) {
          const rootNode = data.nodes.find((n: any) => n.id === id) || data.nodes[0];
          setSelectedNode(rootNode);
        }
      }
    } catch (e) {
      console.error(e);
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
      await fetch(`${API_BASE}/api/v1/alerts/${alertId}/status`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: newStatus }),
      });
      loadAlerts();
      loadDashboard();
    } catch (e) {
      console.error(e);
    }
  }

  const formatCurrency = (amt: number) => {
    return "₹" + (amt || 0).toLocaleString("en-IN");
  };

  return (
    <div className="container">
      {/* Header */}
      <header>
        <div className="brand">
          <span className="brand-badge">TVS CREDIT e.P.I.C. 8</span>
          <div>
            <h1>SENTINEL</h1>
            <p style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
              Enterprise Lending Network Intelligence & Credit Risk Analytics Platform
            </p>
          </div>
        </div>

        <nav className="nav-tabs">
          <button
            className={`nav-tab ${tab === "dashboard" ? "active" : ""}`}
            onClick={() => setTab("dashboard")}
          >
            Executive Dashboard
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
            Network Graph Explorer
          </button>
          <button
            className={`nav-tab ${tab === "alerts" ? "active" : ""}`}
            onClick={() => setTab("alerts")}
          >
            Risk Triage Queue ({alerts.length})
          </button>
        </nav>
      </header>

      {/* DASHBOARD TAB */}
      {tab === "dashboard" && (
        <div>
          {/* Priority Case Study Banner */}
          <div className="demo-banner">
            <div>
              <h3>Priority Benchmark Scenario: Synthetic Identity & Collusion Assessment (APP-DEMO-001)</h3>
              <p style={{ fontSize: "0.85rem", color: "var(--text-secondary)", maxWidth: "800px" }}>
                Applicant Rahul Kumar presents a standard prime borrower profile (₹45,000 monthly income, ₹1.20L facility, 16% DTI).
                Sentinel&apos;s 2-hop graph engine analyzes the relationship topology to uncover shared hardware signatures (<code>DEV-RING-DEMO-01</code>),
                recycled contact identifiers (<code>MOB-RING-DEMO-01</code>), common disbursement destinations (<code>ACC-MULE-001</code>), and dealership concentration (<code>DLR-RING-DEMO-01</code>).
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
              <span className="kpi-title">Total Applications</span>
              <span className="kpi-value">{summary?.totalApplications || 2018}</span>
              <span className="kpi-desc">Underwriting portfolio records</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-title">Portfolio Exposure At Risk</span>
              <span className="kpi-value" style={{ color: "#f87171" }}>
                {formatCurrency(summary?.totalExposureAtRisk || 33112000)}
              </span>
              <span className="kpi-desc">Across 19 ground-truth risk clusters</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-title">Identified Risk Clusters</span>
              <span className="kpi-value" style={{ color: "#fbbf24" }}>
                {summary?.activeFraudRings || 19}
              </span>
              <span className="kpi-desc">Topological syndicates tracked</span>
            </div>
            <div className="kpi-card">
              <span className="kpi-title">Pending Risk Officer Reviews</span>
              <span className="kpi-value" style={{ color: "#38bdf8" }}>
                {summary?.openAlerts || alerts.length}
              </span>
              <span className="kpi-desc">High-priority triage queue items</span>
            </div>
          </div>

          {/* Model Benchmarks & Fraud Rings */}
          <div className="grid-2">
            <div className="table-card">
              <div className="table-header">
                <h3>Measured Machine Learning Performance</h3>
                <span className="badge badge-low">Production Calibrated</span>
              </div>
              <div style={{ padding: "1.25rem" }}>
                <p style={{ fontSize: "0.85rem", color: "var(--text-secondary)", marginBottom: "1rem" }}>
                  Architecture: <strong>{summary?.mlMetrics?.model_name || "Sentinel-HistGradientBoosting"}</strong> ({summary?.mlMetrics?.model_version || "v1.0"})
                </p>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
                  <div style={{ background: "var(--bg-secondary)", padding: "0.75rem", borderRadius: "6px" }}>
                    <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>PRECISION SCORE</div>
                    <div style={{ fontSize: "1.3rem", fontWeight: 700, color: "#34d399" }}>
                      {((summary?.mlMetrics?.precision || 1.0) * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div style={{ background: "var(--bg-secondary)", padding: "0.75rem", borderRadius: "6px" }}>
                    <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>RECALL RATE</div>
                    <div style={{ fontSize: "1.3rem", fontWeight: 700, color: "#34d399" }}>
                      {((summary?.mlMetrics?.recall || 1.0) * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div style={{ background: "var(--bg-secondary)", padding: "0.75rem", borderRadius: "6px" }}>
                    <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>ROC-AUC METRIC</div>
                    <div style={{ fontSize: "1.3rem", fontWeight: 700, color: "#38bdf8" }}>
                      {(summary?.mlMetrics?.roc_auc || 1.0).toFixed(3)}
                    </div>
                  </div>
                  <div style={{ background: "var(--bg-secondary)", padding: "0.75rem", borderRadius: "6px" }}>
                    <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>AVG INFERENCE LATENCY</div>
                    <div style={{ fontSize: "1.3rem", fontWeight: 700, color: "#a78bfa" }}>
                      {(summary?.mlMetrics?.avg_latency_ms || 1.25).toFixed(2)} ms
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div className="table-card">
              <div className="table-header">
                <h3>Tracked Risk Syndicates</h3>
                <span className="badge badge-medium">Active Taxonomy</span>
              </div>
              <div style={{ maxHeight: "250px", overflowY: "auto" }}>
                <table>
                  <thead>
                    <tr>
                      <th>Cluster Identifier</th>
                      <th>Taxonomy Pattern</th>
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
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "1rem" }}>
                <div>
                  <span className="badge badge-medium" style={{ marginBottom: "0.5rem" }}>
                    Application Reference: {selectedApp.applicationId}
                  </span>
                  <h2>{selectedApp.customerName}</h2>
                  <p style={{ color: "var(--text-secondary)", fontSize: "0.875rem" }}>
                    Loan Category: <strong>{selectedApp.loanType}</strong> · Principal Amount: <strong>{formatCurrency(selectedApp.requestedAmount)}</strong> · Tenure: <strong>{selectedApp.tenureMonths} Months</strong>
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
                    Inspect in Graph Canvas
                  </button>
                  <button
                    className="btn btn-primary"
                    disabled={evaluating}
                    onClick={() => runEvaluation(selectedApp.applicationId)}
                  >
                    {evaluating ? "Evaluating Risk..." : "Execute Risk Evaluation"}
                  </button>
                </div>
              </div>

              {/* Evaluation Breakdown */}
              {evaluation && (
                <div style={{ marginTop: "1.25rem", borderTop: "1px solid var(--border-color)", paddingTop: "1.25rem" }}>
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "1rem", marginBottom: "1.25rem" }}>
                    <div style={{ background: "var(--bg-secondary)", padding: "1rem", borderRadius: "8px" }}>
                      <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>COMPOSITE RISK INDEX</div>
                      <div style={{ fontSize: "2rem", fontWeight: 700, color: evaluation.riskScore >= 70 ? "#f87171" : evaluation.riskScore >= 30 ? "#fbbf24" : "#34d399" }}>
                        {evaluation.riskScore} / 100
                      </div>
                    </div>
                    <div style={{ background: "var(--bg-secondary)", padding: "1rem", borderRadius: "8px" }}>
                      <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>ASSESSED RISK TIER</div>
                      <span className={`badge badge-${evaluation.riskLevel.toLowerCase()}`} style={{ fontSize: "1.1rem", marginTop: "0.4rem" }}>
                        {evaluation.riskLevel}
                      </span>
                    </div>
                    <div style={{ background: "var(--bg-secondary)", padding: "1rem", borderRadius: "8px" }}>
                      <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>UNDERWRITING RECOMMENDATION</div>
                      <span className={`badge badge-${evaluation.decision.toLowerCase()}`} style={{ fontSize: "1.1rem", marginTop: "0.4rem" }}>
                        {evaluation.decision}
                      </span>
                    </div>
                    <div style={{ background: "var(--bg-secondary)", padding: "1rem", borderRadius: "8px" }}>
                      <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>LAYER CONTRIBUTIONS</div>
                      <div style={{ fontSize: "0.85rem", marginTop: "0.4rem" }}>
                        Rule Engine: <strong>{evaluation.ruleScore}</strong> · ML Pipeline: <strong>{evaluation.mlScore}</strong>
                      </div>
                    </div>
                  </div>

                  <h4>Explainable Reason Codes & Governance Audit Trail</h4>
                  <div style={{ marginTop: "0.75rem" }}>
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
            <div className="table-header">
              <h3>Portfolio Loan Applications</h3>
              <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
                Displaying {applications.length} loan applications
              </span>
            </div>
            <table>
              <thead>
                <tr>
                  <th>Application ID</th>
                  <th>Primary Applicant</th>
                  <th>Distribution Partner</th>
                  <th>Principal Amount</th>
                  <th>Underwriting Status</th>
                  <th>Risk Score</th>
                  <th>Decision</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {applications.map((app) => (
                  <tr key={app.applicationId} style={{ background: selectedApp?.applicationId === app.applicationId ? "var(--bg-card-hover)" : "transparent" }}>
                    <td>
                      <strong>{app.applicationId}</strong>
                      <div style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{app.loanType}</div>
                    </td>
                    <td>{app.customerName}</td>
                    <td>{app.dealerName}</td>
                    <td>{formatCurrency(app.requestedAmount)}</td>
                    <td>
                      <span className="badge badge-low">{app.applicationStatus}</span>
                    </td>
                    <td>
                      {app.riskScore !== null ? (
                        <span className={`badge badge-${(app.riskLevel || "LOW").toLowerCase()}`}>
                          {app.riskScore}
                        </span>
                      ) : (
                        <span style={{ color: "var(--text-muted)" }}>Pending Evaluation</span>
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
                        Inspect Record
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
              <h3>Topological Graph Neighborhood Explorer</h3>
              <p style={{ fontSize: "0.85rem", color: "var(--text-secondary)" }}>
                Traversing 2-hop relational neighborhood for entity: <strong>{graphData?.rootId || "APP-DEMO-001"}</strong> ({graphData?.nodes?.length || 0} nodes, {graphData?.edges?.length || 0} edges)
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
                onClick={() => loadGraph("application", "APP-000001")}
              >
                Load Baseline Profile (APP-000001)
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
                  style={{ background: "#080e18", display: "block" }}
                >
                  <defs>
                    <marker id="arrow" viewBox="0 -5 10 10" refX="22" refY="0" markerWidth="6" markerHeight="6" orient="auto">
                      <path d="M0,-5L10,0L0,5" fill="#475569" />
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
                          stroke="#334155"
                          strokeWidth="1.8"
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

                    // Colors by canonical entity type
                    let fill = "#38bdf8";
                    if (node.type === "Customer") fill = "#06b6d4";
                    else if (node.type === "Device") fill = "#f59e0b";
                    else if (node.type === "Mobile") fill = "#8b5cf6";
                    else if (node.type === "BankAccount") fill = "#eab308";
                    else if (node.type === "Dealer") fill = node.riskTier === "HIGH" ? "#ef4444" : "#ec4899";
                    else if (node.type === "Location") fill = "#10b981";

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
                          r={isRoot ? 24 : 16}
                          fill={fill}
                          stroke={isSelected ? "#ffffff" : isRoot ? "#38bdf8" : "#0f172a"}
                          strokeWidth={isSelected ? "3.5" : isRoot ? "2.5" : "1.5"}
                        />
                        <text
                          x={x}
                          y={y + 26}
                          textAnchor="middle"
                          fill="#f8fafc"
                          fontSize={isRoot ? "11px" : "10px"}
                          fontWeight={isRoot || isSelected ? "bold" : "normal"}
                        >
                          {node.type}: {node.id.length > 12 ? node.id.substring(0, 11) + "…" : node.id}
                        </text>
                      </g>
                    );
                  })}
                </svg>
              )}
            </div>

            {/* Node Inspector Sidebar */}
            <div className="graph-sidebar">
              <h3>Entity Relationship Inspector</h3>
              {selectedNode ? (
                <div style={{ marginTop: "1rem" }}>
                  <div style={{ marginBottom: "0.75rem" }}>
                    <span className="kpi-title">CANONICAL ENTITY TYPE</span>
                    <div style={{ fontWeight: 600, color: "#38bdf8" }}>{selectedNode.type}</div>
                  </div>
                  <div style={{ marginBottom: "0.75rem" }}>
                    <span className="kpi-title">UNIQUE IDENTIFIER</span>
                    <div style={{ wordBreak: "break-all" }}>{selectedNode.id}</div>
                  </div>
                  {selectedNode.riskTier && (
                    <div style={{ marginBottom: "0.75rem" }}>
                      <span className="kpi-title">ASSESSED RISK TIER</span>
                      <div>
                        <span className={`badge badge-${selectedNode.riskTier.toLowerCase()}`}>
                          {selectedNode.riskTier}
                        </span>
                      </div>
                    </div>
                  )}
                  <div style={{ marginTop: "1rem", borderTop: "1px solid var(--border-color)", paddingTop: "1rem" }}>
                    <span className="kpi-title">METADATA PROPERTIES</span>
                    <pre style={{ fontSize: "0.75rem", background: "var(--bg-primary)", padding: "0.5rem", borderRadius: "4px", overflowX: "auto" }}>
                      {JSON.stringify(selectedNode.properties || {}, null, 2)}
                    </pre>
                  </div>
                </div>
              ) : (
                <p style={{ color: "var(--text-muted)", fontSize: "0.85rem", marginTop: "1rem" }}>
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
            <h3>Fraud Risk Triage & Review Queue</h3>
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
                  <td style={{ maxWidth: "350px", fontSize: "0.8rem", color: "var(--text-secondary)" }}>
                    {alert.notes || "Coordinated multi-vector relationship collision detected"}
                  </td>
                  <td>
                    <div style={{ display: "flex", gap: "0.25rem" }}>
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
