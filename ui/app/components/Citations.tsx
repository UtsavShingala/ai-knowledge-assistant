"use client";

import { useState } from "react";
import type { Citation } from "../lib/api";

interface CitationsProps {
  citations: Citation[];
  latencyMs?: number;
}

export function Citations({ citations, latencyMs }: CitationsProps) {
  const [expanded, setExpanded] = useState(false);
  const count = citations.length;
  const label = `${count} source${count === 1 ? "" : "s"}`;

  return (
    <div className="citations">
      <button
        type="button"
        className="citations-toggle"
        onClick={() => setExpanded((v) => !v)}
        aria-expanded={expanded}
        aria-controls="citations-list"
      >
        {expanded ? "Hide" : "Show"} {label}
        {latencyMs != null && (
          <span className="latency">· {latencyMs} ms</span>
        )}
      </button>

      {expanded && (
        <ul className="citations-list" id="citations-list">
          {citations.map((c, i) => (
            <li key={`${c.source}-${i}`} className="citation">
              <span className="citation-num">[{i + 1}]</span>
              <span className="citation-body">
                <span className="citation-title">{c.title}</span>
                <span className="citation-meta">
                  <span className="citation-source">{c.source}</span>
                  <span className="citation-type">{c.type}</span>
                </span>
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
