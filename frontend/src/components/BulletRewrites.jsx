import React from "react";

export default function BulletRewrites({ items = [] }) {
  if (!items.length) return null;

  return (
    <div className="rewrite-list">
      {items.map((item, i) => (
        <div className="rewrite-card" key={i}>
          <div className="rewrite-original">
            <span className="rewrite-label original-label">Original</span>
            <p>{item.original}</p>
          </div>
          <div className="rewrite-arrow" aria-hidden="true">↳</div>
          <div className="rewrite-improved">
            <span className="rewrite-label improved-label">Rewritten</span>
            <p>{item.improved}</p>
          </div>
        </div>
      ))}
    </div>
  );
}
