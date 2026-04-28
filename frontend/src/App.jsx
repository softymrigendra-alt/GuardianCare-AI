import React, { useEffect, useMemo, useState } from "react";
import { Activity, AlertTriangle, HeartPulse, ShieldCheck, Wifi, WifiOff } from "lucide-react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import "./styles.css";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";
const WS_URL = import.meta.env.VITE_WS_URL ?? "ws://localhost:8000/ws/vitals";

const riskOrder = { critical: 3, medium: 2, low: 1, normal: 0 };

function App() {
  const [patient, setPatient] = useState(null);
  const [vitals, setVitals] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    fetch(`${API_BASE}/api/patients/P-1001`)
      .then((response) => response.json())
      .then(setPatient)
      .catch(() => setPatient(null));

    fetch(`${API_BASE}/api/alerts?limit=10`)
      .then((response) => response.json())
      .then(setAlerts)
      .catch(() => setAlerts([]));
  }, []);

  useEffect(() => {
    const socket = new WebSocket(WS_URL);

    socket.onopen = () => {
      setConnected(true);
      socket.send("dashboard-ready");
    };
    socket.onclose = () => setConnected(false);
    socket.onerror = () => setConnected(false);
    socket.onmessage = (event) => {
      const payload = JSON.parse(event.data);
      if (payload.type === "vitals") {
        setVitals((current) => [...current.slice(-39), formatVital(payload)]);
      }
      if (payload.type === "alert") {
        setAlerts((current) => [payload, ...current].slice(0, 20));
      }
    };

    return () => socket.close();
  }, []);

  const latest = vitals[vitals.length - 1];
  const activeRisk = useMemo(() => {
    if (!alerts.length) return "normal";
    return alerts.reduce((highest, alert) => {
      return riskOrder[alert.risk_level] > riskOrder[highest] ? alert.risk_level : highest;
    }, "normal");
  }, [alerts]);

  return (
    <main className="app-shell">
      <section className="topbar">
        <div>
          <p className="eyebrow">Omate</p>
          <h1>Digital Guardian</h1>
        </div>
        <div className={`connection ${connected ? "online" : "offline"}`}>
          {connected ? <Wifi size={18} /> : <WifiOff size={18} />}
          {connected ? "Live" : "Disconnected"}
        </div>
      </section>

      <section className="summary-grid">
        <PatientCard patient={patient} risk={activeRisk} />
        <MetricCard icon={<HeartPulse />} label="Heart Rate" value={latest?.heart_rate ?? "--"} unit="bpm" />
        <MetricCard icon={<Activity />} label="Glucose" value={latest?.glucose ?? "--"} unit="mg/dL" />
        <MetricCard icon={<ShieldCheck />} label="Risk State" value={activeRisk} unit="" className={activeRisk} />
      </section>

      <section className="workspace">
        <div className="chart-panel">
          <div className="panel-title">
            <h2>Live Vitals</h2>
            <span>{vitals.length ? "Streaming every 1.5s" : "Waiting for wearable stream"}</span>
          </div>
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={vitals}>
                <CartesianGrid strokeDasharray="3 3" stroke="#d6dde6" />
                <XAxis dataKey="time" tick={{ fontSize: 12 }} minTickGap={22} />
                <YAxis yAxisId="left" domain={[40, 160]} tick={{ fontSize: 12 }} />
                <YAxis yAxisId="right" orientation="right" domain={[40, 180]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Line yAxisId="left" type="monotone" dataKey="heart_rate" name="Heart rate" stroke="#d9485f" strokeWidth={2} dot={false} />
                <Line yAxisId="right" type="monotone" dataKey="glucose" name="Glucose" stroke="#277da1" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
        <AlertsPanel alerts={alerts} />
      </section>
    </main>
  );
}

function PatientCard({ patient, risk }) {
  return (
    <article className="patient-card">
      <div className="panel-title">
        <h2>{patient?.name ?? "Loading patient"}</h2>
        <span className={`risk-badge ${risk}`}>{risk}</span>
      </div>
      <p>{patient ? `${patient.age} years old` : "Fetching summary"}</p>
      <div className="chips">
        {(patient?.conditions ?? []).map((condition) => (
          <span key={condition}>{condition}</span>
        ))}
      </div>
      <p className="notes">{patient?.notes ?? "Patient history will appear here."}</p>
    </article>
  );
}

function MetricCard({ icon, label, value, unit, className = "" }) {
  return (
    <article className={`metric-card ${className}`}>
      <div className="metric-icon">{icon}</div>
      <span>{label}</span>
      <strong>{value}</strong>
      {unit && <small>{unit}</small>}
    </article>
  );
}

function AlertsPanel({ alerts }) {
  return (
    <aside className="alerts-panel">
      <div className="panel-title">
        <h2>Alerts</h2>
        <span>{alerts.length} recent</span>
      </div>
      <div className="alerts-list">
        {alerts.length === 0 && <p className="empty">No active alerts. Monitoring continues.</p>}
        {alerts.map((alert) => (
          <article className={`alert ${alert.risk_level}`} key={alert.id ?? `${alert.timestamp}-${alert.anomaly_type}`}>
            <div className="alert-heading">
              <AlertTriangle size={18} />
              <strong>{titleCase(alert.anomaly_type)}</strong>
              <span>{alert.risk_level}</span>
            </div>
            <p>{alert.explanation}</p>
            <small>{alert.suggested_action}</small>
          </article>
        ))}
      </div>
    </aside>
  );
}

function formatVital(payload) {
  return {
    ...payload,
    time: new Date(payload.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" }),
  };
}

function titleCase(value) {
  return value.replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}

export default App;
