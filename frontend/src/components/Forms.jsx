import { useState } from "react";
import { api } from "../api";

const today = () => new Date().toLocaleDateString("en-CA");

function useSubmit(onSaved) {
  const [msg, setMsg] = useState("");

  const run = async (fn) => {
    try {
      await fn();
      setMsg("Saved");
      await onSaved();
    } catch (e) {
      setMsg(`Error: ${e.message}`);
    }

    setTimeout(() => setMsg(""), 3000);
  };

  return [msg, run];
}

export function DoseForm({ protocols, onSaved }) {
  const [pid, setPid] = useState("");
  const [note, setNote] = useState("");
  const [msg, run] = useSubmit(onSaved);

  const chosen = pid || protocols[0]?.id || "";

  return (
    <form
      className="tracker-form"
      onSubmit={(e) => {
        e.preventDefault();
        if (!chosen) return;

        run(async () => {
          await api.logDose(Number(chosen), note);
          setNote("");
        });
      }}
    >
      <div className="form-topline">
        <span className="form-kicker">01</span>
        <span className="form-status">TRACK</span>
      </div>

      <h3>Log a dose</h3>
      <p className="form-description">
        Record a dose you have taken.
      </p>

      <div className="field">
        <label htmlFor="dose-protocol">Protocol</label>
        <select
          id="dose-protocol"
          value={chosen}
          onChange={(e) => setPid(e.target.value)}
          disabled={!protocols.length}
        >
          {protocols.length ? (
            protocols.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} ({p.compound})
              </option>
            ))
          ) : (
            <option value="">No protocols available</option>
          )}
        </select>
      </div>

      <div className="field">
        <label htmlFor="dose-note">
          Note <span>Optional</span>
        </label>
        <input
          id="dose-note"
          value={note}
          onChange={(e) => setNote(e.target.value)}
          placeholder="Add a note about this dose..."
        />
      </div>

      <div className="form-action">
        <button type="submit" disabled={!chosen}>
          Log dose
          <span>→</span>
        </button>

        {msg && <span className="msg">{msg}</span>}
      </div>
    </form>
  );
}

export function CheckInForm({ onSaved }) {
  const [f, setF] = useState({
    day: today(),
    energy: 6,
    sleep: 6,
    mood: 6,
    side_effects: "",
  });

  const [msg, run] = useSubmit(onSaved);

  const set = (k) => (e) =>
    setF({ ...f, [k]: e.target.value });

  return (
    <form
      className="tracker-form"
      onSubmit={(e) => {
        e.preventDefault();

        run(() =>
          api.saveCheckIn({
            ...f,
            energy: Number(f.energy),
            sleep: Number(f.sleep),
            mood: Number(f.mood),
          })
        );
      }}
    >
      <div className="form-topline">
        <span className="form-kicker">02</span>
        <span className="form-status">REFLECT</span>
      </div>

      <h3>Daily check-in</h3>
      <p className="form-description">
        Capture how you felt today.
      </p>

      <div className="field">
        <label htmlFor="checkin-date">Date</label>
        <input
          id="checkin-date"
          type="date"
          value={f.day}
          onChange={set("day")}
          required
        />
      </div>

      <div className="scale-group">
        {["energy", "sleep", "mood"].map((k) => (
          <div className="scale-row" key={k}>
            <div className="scale-header">
              <label htmlFor={`scale-${k}`}>
                {k[0].toUpperCase() + k.slice(1)}
              </label>

              <strong>{f[k]}/10</strong>
            </div>

            <input
              id={`scale-${k}`}
              type="range"
              min="1"
              max="10"
              value={f[k]}
              onChange={set(k)}
            />

            <div className="scale-labels">
              <span>Low</span>
              <span>High</span>
            </div>
          </div>
        ))}
      </div>

      <div className="field">
        <label htmlFor="side-effects">
          Side effects <span>Optional</span>
        </label>

        <input
          id="side-effects"
          value={f.side_effects}
          onChange={set("side_effects")}
          placeholder="Anything worth noting?"
        />
      </div>

      <div className="form-action">
        <button type="submit">
          Save check-in
          <span>→</span>
        </button>

        {msg && <span className="msg">{msg}</span>}
      </div>
    </form>
  );
}

export function BiomarkerForm({ onSaved }) {
  const [f, setF] = useState({
    name: "hs-CRP",
    value: "",
    unit: "mg/L",
    measured_on: today(),
  });

  const [msg, run] = useSubmit(onSaved);

  const set = (k) => (e) =>
    setF({ ...f, [k]: e.target.value });

  return (
    <form
      className="tracker-form"
      onSubmit={(e) => {
        e.preventDefault();

        run(async () => {
          await api.addBiomarker({
            ...f,
            value: Number(f.value),
          });

          setF({
            ...f,
            value: "",
          });
        });
      }}
    >
      <div className="form-topline">
        <span className="form-kicker">03</span>
        <span className="form-status">LABS</span>
      </div>

      <h3>Add a lab value</h3>
      <p className="form-description">
        Record a measured biomarker result.
      </p>

      <div className="field">
        <label htmlFor="biomarker-name">Biomarker</label>

        <input
          id="biomarker-name"
          list="bm-names"
          value={f.name}
          onChange={set("name")}
          placeholder="e.g. hs-CRP"
          required
        />

        <datalist id="bm-names">
          <option value="hs-CRP" />
          <option value="Fasting glucose" />
        </datalist>
      </div>

      <div className="field-row">
        <div className="field">
          <label htmlFor="biomarker-value">Value</label>

          <input
            id="biomarker-value"
            type="number"
            step="any"
            value={f.value}
            onChange={set("value")}
            placeholder="1.2"
            required
          />
        </div>

        <div className="field">
          <label htmlFor="biomarker-unit">Unit</label>

          <input
            id="biomarker-unit"
            value={f.unit}
            onChange={set("unit")}
            placeholder="mg/L"
            required
          />
        </div>
      </div>

      <div className="field">
        <label htmlFor="biomarker-date">Measured on</label>

        <input
          id="biomarker-date"
          type="date"
          value={f.measured_on}
          onChange={set("measured_on")}
          required
        />
      </div>

      <div className="form-action">
        <button type="submit">
          Add lab value
          <span>→</span>
        </button>

        {msg && <span className="msg">{msg}</span>}
      </div>
    </form>
  );
}