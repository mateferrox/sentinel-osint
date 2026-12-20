import {
  Area,
  AreaChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  CartesianGrid,
} from "recharts";
import { Crosshair, Activity } from "lucide-react";
import type { Case } from "./api";
export const label = {
  completed: "Completata",
  partial: "Parziale",
  failed: "Fallita",
};
export const color = {
  completed: "#b2f674",
  partial: "#ffc564",
  failed: "#ff7972",
};
export const stamp = (s: string) =>
  new Date(s).toISOString().slice(5, 16).replace("T", " · ");
export function Scope({
  rows,
  open,
}: {
  rows: Case[];
  open: (c: Case) => void;
}) {
  const recent = rows.slice(0, 40);
  const days = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(Date.now() - (6 - i) * 86400000)
      .toISOString()
      .slice(0, 10);
    return {
      day: d.slice(8) + "/" + d.slice(5, 7),
      Evidenze: rows
        .filter((r) => new Date(r.created_at).toISOString().startsWith(d))
        .reduce((n, r) => n + r.evidence_count, 0),
    };
  });
  return (
    <div className="scope">
      <section className="screen">
        <h2>
          <Crosshair />
          Radar temporale <small>UTC / {recent.length} TRACCE</small>
        </h2>
        <svg
          viewBox="0 0 480 252"
          aria-label="Ore UTC in senso orario. I casi più recenti sono al centro."
        >
          <defs>
            <radialGradient id="halo">
              <stop stopColor="#92df67" stopOpacity=".17" />
              <stop offset="1" stopColor="#92df67" stopOpacity=".02" />
            </radialGradient>
          </defs>
          <g transform="translate(240 126)" stroke="#375244" fill="none">
            <circle r="108" fill="url(#halo)" />
            {[30, 56, 82, 108].map((r) => (
              <circle key={r} r={r} />
            ))}
            {Array.from({ length: 120 }, (_, i) => (
              <path
                key={i}
                transform={"rotate(" + 3 * i + ")"}
                d={"M0 -112 V-" + (i % 5 ? 109 : 103)}
              />
            ))}
            {[0, 45, 90, 135].map((a) => (
              <path
                key={a}
                transform={"rotate(" + a + ")"}
                d="M0 -108 V108"
                strokeDasharray="3 4"
              />
            ))}
            <path d="M0 -7V7 M-7 0H7" stroke="#bcff90" />
          </g>
          {recent.map((c, i) => {
            const d = new Date(c.created_at);
            const a =
              ((d.getUTCHours() * 60 + d.getUTCMinutes()) * Math.PI) / 720;
            const r = 19 + (86 * i) / Math.max(1, recent.length - 1);
            return (
              <g
                key={c.analysis_id}
                transform={
                  "translate(" +
                  (240 + r * Math.sin(a)) +
                  " " +
                  (126 - r * Math.cos(a)) +
                  ")"
                }
                className="dot"
                onClick={() => open(c)}
              >
                <title>{c.analysis_id + " · " + stamp(c.created_at)}</title>
                <circle r="8" fill={color[c.status]} opacity=".15" />
                <circle r="3.3" fill={color[c.status]} />
              </g>
            );
          })}
          {[
            [240, 10, "00"],
            [366, 130, "06"],
            [240, 250, "12"],
            [115, 130, "18"],
            [45, 33, "+  UTC"],
            [432, 230, "24 H  +"],
          ].map(([x, y, t]) => (
            <text
              key={t}
              x={x}
              y={y}
              textAnchor="middle"
              fill="#9bb5a9"
              fontSize="11"
            >
              {t}
            </text>
          ))}
        </svg>
        <p>Ore in senso orario · Più recenti al centro</p>
      </section>
      <section>
        <h2>
          <Activity />
          Evidenze per giorno <small>7 GG / UTC</small>
        </h2>
        <div style={{ height: 174, margin: "20px 14px 0" }}>
          <ResponsiveContainer>
            <AreaChart data={days} margin={{ left: 20, right: 20, top: 10 }}>
              <defs>
                <linearGradient id="fill" x2="0" y2="1">
                  <stop stopColor="#adee81" stopOpacity={0.35} />
                  <stop offset="100%" stopColor="#adee81" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid
                vertical={false}
                stroke="#273537"
                strokeDasharray="3 4"
              />
              <XAxis
                dataKey="day"
                tickLine={false}
                axisLine={false}
                tick={{ fontSize: 11, fill: "#96aaa9" }}
              />
              <Tooltip
                contentStyle={{
                  background: "#121e23",
                  border: "1px solid #536565",
                }}
              />
              <Area
                dataKey="Evidenze"
                type="linear"
                stroke="#b2f674"
                strokeWidth={2}
                fill="url(#fill)"
                dot={{ r: 3, fill: "#142127" }}
                isAnimationActive={false}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
        <div className="legend">
          {Object.entries(label).map(([k, v]) => (
            <div key={k}>
              <span style={{ color: color[k as Case["status"]] }}>●</span> {v}{" "}
              <b>{rows.filter((r) => r.status === k).length}</b>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}