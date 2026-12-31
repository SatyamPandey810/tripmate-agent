import { useState } from "react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";

const TABS = [
  ["answer", "Trip plan"],
  ["flight_results", "Flights"],
  ["hotel_results", "Hotels"],
  ["itinerary", "Itinerary draft"],
];

const PRESETS = [
  { from: "Bangladesh", to: "India", days: 7, budget: "200000", currency: "BDT" },
  { from: "Delhi", to: "Dubai", days: 5, budget: "100000", currency: "INR" },
  { from: "Mumbai", to: "Singapore", days: 4, budget: "90000", currency: "INR" },
];

// turns the flight tool's text blocks into objects
function parseFlights(text = "") {
  return text.split("\n---\n").map((block) => {
    const [head, arrival = ""] = block.split("Arrival:");
    const get = (s, k) => s.match(new RegExp(`${k}: (.*)`))?.[1] ?? "N/A";
    const end = (s) => ({ code: get(s, "IATA"), airport: get(s, "Airport"), time: get(s, "Scheduled") });
    return {
      airline: get(head, "Airline"),
      number: get(head, "Flight"),
      status: get(head, "Status"),
      dep: end(head),
      arr: end(arrival),
    };
  }).filter((f) => f.airline !== "N/A");
}

// keeps the airport's local time exactly as the API sent it
const when = (t) => (t.includes("T") ? `${t.slice(0, 10)}, ${t.slice(11, 16)}` : t);

function Flights({ text }) {
  const flights = parseFlights(text);
  if (!flights.length) return <p className="card pre">{text || "No flight data."}</p>;
  return flights.map((f, i) => (
    <div className="card flight" key={i}>
      <div className="meta">
        <strong>{f.airline}</strong> {f.number}
        <span className="badge">{f.status}</span>
      </div>
      <div className="route">
        {[f.dep, f.arr].map((p, j) => (
          <div key={j}>
            <b>{p.code}</b>
            <span>{p.airport}</span>
            <span>{when(p.time)}</span>
          </div>
        ))}
      </div>
    </div>
  ));
}

export default function App() {
  const [form, setForm] = useState({ from: "", to: "", days: 7, budget: "", currency: "INR", notes: "" });
  const [result, setResult] = useState(null);
  const [tab, setTab] = useState("answer");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });
  const ready = form.from.trim() && form.to.trim() && Number(form.days) > 0 && !loading;

  async function planTrip() {
    if (!ready) return;
    const budget = form.budget ? ` Budget under ${form.budget} ${form.currency}.` : "";
    const query = `Plan a trip from ${form.from} to ${form.to}. Duration: ${form.days} days, with flights, hotels and sightseeing.${budget} ${form.notes}`.trim();
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch("/api/travel", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(typeof data.detail === "string" ? data.detail : "Request failed. Check that the API is running on port 8000.");
      }
      setResult(data);
      setTab("answer");
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  async function copy() {
    await navigator.clipboard.writeText(result.answer);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  const field = (key, label, props) => (
    <label>
      {label}
      <input value={form[key]} onChange={set(key)} {...props} />
    </label>
  );

  return (
    <>
      <header>
        <div className="wrap">
          <div className="brand">TripMate</div>
          <h1>Your next trip, planned end to end</h1>
          <p>Flights, hotel ideas and a day-by-day itinerary from one request.</p>
        </div>
      </header>

      <main className="wrap">
        <form className="card search" onSubmit={(e) => { e.preventDefault(); planTrip(); }}>
          <div className="grid">
            {field("from", "From", { placeholder: "Delhi" })}
            {field("to", "To", { placeholder: "Dubai" })}
            {field("days", "Days", { type: "number", min: 1, max: 30 })}
            {field("budget", "Budget", { type: "number", min: 0, placeholder: "Optional" })}
            <label>
              Currency
              <select value={form.currency} onChange={set("currency")}>
                {["INR", "BDT", "USD", "EUR"].map((c) => <option key={c}>{c}</option>)}
              </select>
            </label>
          </div>
          {field("notes", "Anything else?", { placeholder: "Vegetarian food, fewer early mornings", maxLength: 500 })}
          <div className="actions">
            <div className="chips">
              {PRESETS.map((p) => (
                <button type="button" key={p.to} onClick={() => setForm({ ...form, ...p })}>
                  {p.from} to {p.to}
                </button>
              ))}
            </div>
            <button className="go" disabled={!ready}>{loading ? "Planning…" : "Plan my trip"}</button>
          </div>
        </form>

        {loading && (
          <div role="status" className="card">
            <p><strong>Building your plan.</strong> This can take a minute.</p>
            {[90, 75, 82, 60].map((w) => <div className="bone" style={{ width: `${w}%` }} key={w} />)}
          </div>
        )}
        {error && <p role="alert" className="card error">{error}</p>}

        {result && (
          <section>
            <div className="toolbar">
              <nav>
                {TABS.map(([key, label]) => (
                  <button key={key} aria-pressed={tab === key} onClick={() => setTab(key)}>{label}</button>
                ))}
              </nav>
              <button className="ghost" onClick={copy}>{copied ? "Copied" : "Copy plan"}</button>
            </div>
            {tab === "flight_results" ? (
              <Flights text={result.flight_results} />
            ) : (
              <article className="card">
                <Markdown remarkPlugins={[remarkGfm]}>{result[tab] || "Nothing came back for this section."}</Markdown>
              </article>
            )}
          </section>
        )}
      </main>
    </>
  );
}
