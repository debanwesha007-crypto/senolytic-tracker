import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "./api";
import {
  BiomarkerChart,
  CheckInChart,
  PhaseLegend,
} from "./components/PhaseChart";
import {
  BiomarkerForm,
  CheckInForm,
  DoseForm,
} from "./components/Forms";
import "./App.css";

export default function App() {
  const [data, setData] = useState({
    protocols: [],
    doses: [],
    biomarkers: [],
    checkIns: [],
    phases: [],
    adherence: null,
  });

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [metric, setMetric] = useState("energy");
  const [marker, setMarker] = useState("");

  const load = useCallback(async () => {
    try {
      const [
        protocols,
        doses,
        biomarkers,
        checkIns,
        phases,
        adherence,
      ] = await Promise.all([
        api.protocols(),
        api.doses(),
        api.biomarkers(),
        api.checkIns(),
        api.phases(),
        api.adherence(),
      ]);

      setData({
        protocols,
        doses,
        biomarkers,
        checkIns,
        phases,
        adherence,
      });

      setError("");
    } catch (e) {
      setError(
        `Could not reach the backend (${e.message}). Is uvicorn running on port 8000?`
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const phaseByDay = useMemo(
    () =>
      Object.fromEntries(
        data.phases.map((p) => [p.day, p.phase])
      ),
    [data.phases]
  );

  const checkInData = useMemo(
    () =>
      data.checkIns.map((c) => ({
        ...c,
        phase: phaseByDay[c.day] || "baseline",
      })),
    [data.checkIns, phaseByDay]
  );

  const markerNames = useMemo(
    () => [...new Set(data.biomarkers.map((b) => b.name))],
    [data.biomarkers]
  );

  const activeMarker = marker || markerNames[0] || "";

  const markerRows = useMemo(
    () =>
      data.biomarkers
        .filter((b) => b.name === activeMarker)
        .map((b) => ({
          ...b,
          phase:
            phaseByDay[b.measured_on] || "baseline",
        })),
    [data.biomarkers, activeMarker, phaseByDay]
  );

  const currentPhase = data.phases.length
    ? data.phases[data.phases.length - 1].phase
    : "-";

  const latest = checkInData[checkInData.length - 1];

  const phaseLabel =
    currentPhase === "on"
      ? "On window"
      : currentPhase === "post"
      ? "Post-window"
      : currentPhase === "baseline"
      ? "Baseline"
      : currentPhase;

  return (
    <div className="app-shell">

      {/* TOP NAV */}
      <nav className="topbar">
        <div className="brand">
          <div className="brand-mark">
            S+
          </div>

          <div className="brand-copy">
            <strong>Senolytic+</strong>
            <span>Protocol Tracker</span>
          </div>
        </div>

        <div className="topbar-status">
          <span className="status-dot" />
          <span>Tracking workspace</span>
        </div>
      </nav>

      <main className="page">

        {/* HERO */}
        <header className="hero">

          <div className="hero-kicker">
            PERSONAL LONGEVITY LOG
          </div>

          <div className="hero-grid">

            <div>
              <h1>
                Track the protocol.
                <br />
                <em>Understand the pattern.</em>
              </h1>

              <p className="sub">
                A structured space for recording protocol activity,
                daily experience and laboratory measurements over time.
              </p>
            </div>

            <div className="hero-meta">
              <span>Current phase</span>

              <strong>
                {phaseLabel}
              </strong>

              <small>
                Data is logged chronologically
              </small>
            </div>

          </div>

          <div className="notice">
            <span className="notice-icon">i</span>

            <p>
              Tracking and reflection tool only — not medical advice.
              It never suggests doses or protocol changes. Consult a
              qualified healthcare professional before starting or
              changing any protocol. Demo data is synthetic.
            </p>
          </div>

        </header>

        {error && (
          <div className="error">
            {error}
          </div>
        )}

        {loading && (
          <div className="loading">
            Loading your tracking data…
          </div>
        )}

        {/* OVERVIEW */}
        <section className="overview-section">

          <div className="section-heading">
            <div>
              <span>01 / OVERVIEW</span>
              <h2>Protocol at a glance</h2>
            </div>

            <p>
              A quick read of your current tracking history.
            </p>
          </div>

          <div className="stats">

            {/* ADHERENCE */}
            <div className="stat stat-accent">
              <span>Adherence</span>

              <strong>
                {data.adherence
                  ? `${data.adherence.adherence}%`
                  : "-"}
              </strong>

              <small>
                {data.adherence
                  ? `${data.adherence.logged} of ${data.adherence.expected} scheduled`
                  : "Calculating..."}
              </small>
            </div>

            {/* DOSES */}
            <div className="stat">
              <span>Doses logged</span>

              <strong>
                {data.doses.length}
              </strong>

              <small>
                Total recorded entries
              </small>
            </div>

            {/* CURRENT PHASE */}
            <div className="stat stat-phase">
              <span>Current phase</span>

              <strong>
                {phaseLabel}
              </strong>

              <small>
                Based on your logged activity
              </small>
            </div>

            {/* CURRENT STREAK */}
            <div className="stat">
              <span>Current streak</span>

              <strong>
                {data.adherence
                  ? `${data.adherence.streak}d`
                  : "-"}
              </strong>

              <small>
                Consecutive scheduled days
              </small>
            </div>

          </div>
        </section>

        {/* CHECK INS */}
        <section className="dashboard-card">

          <div className="card-heading">

            <div>
              <span className="eyebrow">
                02 / DAILY EXPERIENCE
              </span>

              <h2>
                How you've been feeling
              </h2>

              <p>
                Compare energy, sleep and mood against protocol phases.
              </p>
            </div>

            <select
              value={metric}
              onChange={(e) => setMetric(e.target.value)}
            >
              <option value="energy">
                Energy
              </option>

              <option value="sleep">
                Sleep
              </option>

              <option value="mood">
                Mood
              </option>
            </select>

          </div>

          <PhaseLegend />

          <CheckInChart
            data={checkInData}
            metric={metric}
          />

        </section>

        {/* BIOMARKERS */}
        <section className="dashboard-card">

          <div className="card-heading">

            <div>
              <span className="eyebrow">
                03 / LAB DATA
              </span>

              <h2>
                Biomarker history
              </h2>

              <p>
                Review recorded laboratory values across your timeline.
              </p>
            </div>

            <select
              value={activeMarker}
              onChange={(e) => setMarker(e.target.value)}
            >
              {markerNames.map((name) => (
                <option key={name}>
                  {name}
                </option>
              ))}
            </select>

          </div>

          <div className="chart-note">
            <span className="note-line" />

            Dot colour indicates the protocol phase on the test date.
          </div>

          <BiomarkerChart
            rows={markerRows}
          />

        </section>

        {/* LOGGING */}
        <section className="logging-section">

          <div className="section-heading">

            <div>
              <span>
                04 / LOGGING
              </span>

              <h2>
                Keep the record current
              </h2>
            </div>

            <p>
              Add observations as they happen.
            </p>

          </div>

          <div className="forms">

            <div className="form-card">
              <div className="form-number">
                01
              </div>

              <DoseForm
                protocols={data.protocols}
                onSaved={load}
              />
            </div>

            <div className="form-card">
              <div className="form-number">
                02
              </div>

              <CheckInForm
                onSaved={load}
              />
            </div>

            <div className="form-card">
              <div className="form-number">
                03
              </div>

              <BiomarkerForm
                onSaved={load}
              />
            </div>

          </div>
        </section>

        {/* FOOTER */}
        <footer>
          <div>
            <strong>
              Senolytic+
            </strong>

            <span>
              Protocol Tracker
            </span>
          </div>

          <p>
            Personal tracking • Synthetic demo data •
            No medical recommendations
          </p>
        </footer>

      </main>
    </div>
  );
}