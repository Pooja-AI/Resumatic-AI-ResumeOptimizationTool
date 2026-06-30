import React from "react";

export default function KeywordList({ matched = [], missing = [] }) {
  if (matched.length === 0 && missing.length === 0) {
    return (
      <p className="muted">Add a job description above to see keyword match analysis.</p>
    );
  }

  return (
    <div className="keyword-grid">
      <div>
        <h4 className="keyword-heading matched">
          <span className="dot dot-green" /> Matched ({matched.length})
        </h4>
        <div className="chip-row">
          {matched.length === 0 && <span className="muted small">None found yet.</span>}
          {matched.map((k) => (
            <span className="chip chip-matched" key={k}>{k}</span>
          ))}
        </div>
      </div>
      <div>
        <h4 className="keyword-heading missing">
          <span className="dot dot-red" /> Missing ({missing.length})
        </h4>
        <div className="chip-row">
          {missing.length === 0 && <span className="muted small">Great — nothing major missing.</span>}
          {missing.map((k) => (
            <span className="chip chip-missing" key={k}>{k}</span>
          ))}
        </div>
      </div>
    </div>
  );
}
