import React from "react";

export default function ScoreDial({ score = 0 }) {
  const radius = 70;
  const circumference = 2 * Math.PI * radius;
  const clamped = Math.max(0, Math.min(100, score));
  const offset = circumference - (clamped / 100) * circumference;

  const tone =
    clamped >= 75 ? "var(--margin-green)" : clamped >= 50 ? "var(--gold)" : "var(--redpen)";

  return (
    <div className="score-dial">
      <svg width="170" height="170" viewBox="0 0 170 170">
        <circle cx="85" cy="85" r={radius} fill="none" stroke="var(--paper-line)" strokeWidth="10" />
        <circle
          cx="85"
          cy="85"
          r={radius}
          fill="none"
          stroke={tone}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          transform="rotate(-90 85 85)"
          style={{ transition: "stroke-dashoffset 900ms cubic-bezier(.2,.8,.2,1)" }}
        />
        <text x="85" y="78" textAnchor="middle" fontFamily="var(--font-display)" fontSize="40" fontWeight="600" fill="var(--ink)">
          {clamped}
        </text>
        <text x="85" y="102" textAnchor="middle" fontFamily="var(--font-mono)" fontSize="11" letterSpacing="1.5" fill="var(--ink-soft)">
          ATS SCORE
        </text>
      </svg>
    </div>
  );
}
