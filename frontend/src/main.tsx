import { useState } from "react";
import { createRoot } from "react-dom/client";
import { AuthGate, Operator, type Identity } from "./Auth";
import {
  HashRouter,
  NavLink,
  useLocation,
  useNavigate,
} from "react-router-dom";
import {
  useQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";
import {
  Shield,
  LayoutDashboard,
  Archive,
  FileText,
  Plus,
  RefreshCw,
  Search,
  ArrowUpRight,
  Layers,
  ScanLine,
  Target,
} from "lucide-react";
import {
  demo,
  history,
  platforms,
  run,
  generate,
  lookup,
  type Report,
  type Case,
} from "./api";
import { Scope, label, color, stamp } from "./Scope";
import "./style.css";
import { GraphView } from "./Graph";
import { Network } from "lucide-react";

function App({ user, logout }: { user: Identity; logout: () => void }) {
  const client = useQueryClient();
  const nav = useNavigate();
  const path = useLocation().pathname;
  const [filter, setFilter] = useState("");
  const [state, setState] = useState("");
  const [selected, setSelected] = useState(platforms);
  const [reports, save] = useState<Report[]>([]);
  const [code, setCode] = useState("");
  const [confirm, setConfirm] = useState("");
  const query = useQuery({
    queryKey: ["history"],
    queryFn: history,
    retry: false,
  });
  const rows = query.data ?? [];
  const cases = rows.filter(
    (c) =>
      (!state || c.status === state) &&
      c.analysis_id.toLowerCase().includes(filter.trim().toLowerCase()),
  );
  const current = rows.find((c) => path === "/caso/" + c.analysis_id);
  const open = (c: Case) => nav("/caso/" + c.analysis_id);
  const start = useMutation({
    mutationFn: run,
    onSuccess: async (id) => {
      await client.invalidateQueries({ queryKey: ["history"] });
      setFilter("");
      setState("");
      nav("/caso/" + id);
    },
  });
  const ai = useMutation({
    mutationFn: (arg: Case | string) =>
      typeof arg === "string" ? lookup(arg) : generate(arg),
    onSuccess: (r) => {
      save((old) => [r, ...old.filter((x) => x.report_id !== r.report_id)]);
      setConfirm("");
      nav("/report");
    },
  });
  const scored = cases.flatMap((c) =>
    c.average_quality_score === null ? [] : [c.average_quality_score],
  );
  const metrics = [
    ["Analisi", cases.length, Layers],
    ["Evidenze", cases.reduce((n, c) => n + c.evidence_count, 0), ScanLine],
    [
      "Qualità media",
      scored.length
        ? Math.round(scored.reduce((a, b) => a + b) / scored.length) + "%"
        : "—",
      Target,
    ],
  ] as const;
  const links = [
    ["/", "Panoramica", LayoutDashboard],
    ["/archivio", "Registro", Archive],
    ["/report", "Report AI", FileText],
    ["/graph", "Link analysis", Network],
  ] as const;
  return (
    <>
      <aside>
        <strong>
          <Shield /> SENTINEL
        </strong>
        <small>OSINT / LAB 08</small>
        <nav>
          {links.map(([url, name, I]) => (
            <NavLink key={url} to={url}>
              <I />
              {name}
            </NavLink>
          ))}
        </nav>
        <footer>
          <Operator user={user} logout={logout} />
          <i /> {demo ? "Demo locale" : "FastAPI locale"}
          <br />
          Solo dati sintetici
        </footer>
      </aside>
      <main>
        <header>
          <div>
            <small>
              OSINT &nbsp; / &nbsp; {demo ? "DEMO OFFLINE" : "API LOCALE"}{" "}
              &nbsp; / &nbsp; DATI SINTETICI
            </small>
            <h1>
              {links.find((l) => l[0] === path)?.[1] ??
                (path === "/nuova" ? "Nuova analisi" : "Scheda caso")}
            </h1>
          </div>
          <button
            className="primary"
            disabled={user.role !== "analyst"}
            onClick={() => nav("/nuova")}
          >
            <Plus />
            Nuova analisi
          </button>
        </header>
        {query.isError && (
          <p role="alert">
            Cronologia non disponibile. Controlla FastAPI e PostgreSQL.{" "}
            <button onClick={() => query.refetch()}>Riprova</button>
          </p>
        )}
        {query.isPending && <p>Caricamento…</p>}
        {ai.isError && (
          <p role="alert">
            Report non disponibile. Verifica ID, provider e backend.
          </p>
        )}
        {path === "/graph" ? (
          <GraphView cases={rows} reports={reports} />
        ) : path === "/nuova" ? (
          <section className="detail">
            <h2>
              <ScanLine />
              Caso sintetico · Mario Rossi / Padova
            </h2>
            <p>
              Seleziona le fonti del laboratorio. I provider leggono il dataset
              della lezione 02.
            </p>
            {platforms.map((p) => (
              <label key={p}>
                <input
                  type="checkbox"
                  checked={selected.includes(p)}
                  onChange={() =>
                    setSelected((old) =>
                      old.includes(p)
                        ? old.filter((x) => x !== p)
                        : [...old, p],
                    )
                  }
                />
                {p}
              </label>
            ))}
            <button
              className="primary"
              disabled={
                !selected.length ||
                start.isPending ||
                user.role !== "analyst"
              }
              onClick={() => start.mutate(selected)}
            >
              {start.isPending ? "Elaborazione…" : "Avvia analisi"}
            </button>
            {start.isError && (
              <p role="alert">Analisi fallita. Verifica il backend.</p>
            )}
          </section>
        ) : path === "/report" ? (
          <>
            {!demo && (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  ai.mutate(code.trim());
                }}
              >
                <input
                  placeholder="UUID report"
                  aria-label="UUID report"
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                />
                <button disabled={ai.isPending || !code.trim()}>
                  Recupera
                </button>
              </form>
            )}
            {!reports.length && (
              <p>
                Apri un caso dal registro per generare il primo report. La lista
                è temporanea.
              </p>
            )}
            {reports.map((r) => (
              <section className="detail" key={r.report_id}>
                <small>
                  {r.provider} / REVISIONE UMANA · {r.report_id}
                </small>
                <h2>Caso {r.analysis_id}</h2>
                <p>{r.output.executive_summary}</p>
                {r.output.findings.map((f, i) => (
                  <p key={i}>
                    <b>{f.title}</b> {f.explanation} ·{" "}
                    {f.evidence_ids.join(", ")}
                  </p>
                ))}
                <h3>Limiti</h3>
                {r.output.limitations.map((v, i) => (
                  <p key={i}>{v}</p>
                ))}
                <h3>Azioni suggerite</h3>
                {r.output.recommendations.map((v, i) => (
                  <p key={i}>{v}</p>
                ))}
              </section>
            ))}
          </>
        ) : current ? (
          <section className="detail">
            <small>{current.analysis_id}</small>
            <h2>
              {stamp(current.created_at)} UTC · {label[current.status]}
            </h2>
            <p>
              {current.total_results} risultati · {current.evidence_count}{" "}
              evidenze · Qualità tecnica{" "}
              {current.average_quality_score === null
                ? "—"
                : current.average_quality_score + "%"}
            </p>
            <p>
              Identità non verificata. La qualità riguarda i controlli tecnici
              del laboratorio.
            </p>
            {!demo && (
              <label>
                <input
                  key={current.analysis_id}
                  type="checkbox"
                  checked={confirm === current.analysis_id}
                  onChange={(e) =>
                    setConfirm(e.target.checked ? current.analysis_id : "")
                  }
                />
                Il provider del backend può inviare il contesto tecnico a OpenAI
                e generare costi. Confermo per questo report.
              </label>
            )}
            <button
              className="primary"
              disabled={
                ai.isPending ||
                (!demo && confirm !== current.analysis_id) ||
                user.role !== "analyst"
              }
              onClick={() => {
                setConfirm("");
                ai.mutate(current);
              }}
            >
              {ai.isPending ? "Generazione…" : "Genera report AI"}
            </button>{" "}
            <button onClick={() => nav("/archivio")}>Registro</button>
          </section>
        ) : path.startsWith("/caso/") ? (
          !query.isPending && (
            <p>
              Caso assente nelle ultime 100 analisi.{" "}
              <button onClick={() => nav("/archivio")}>Registro</button>
            </p>
          )
        ) : (
          <>
            {path === "/" && (
              <>
                <div className="stats">
                  {metrics.map(([key, v, I]) => (
                    <section key={key}>
                      <I />
                      <div>
                        {key}
                        <b>{v}</b>
                      </div>
                    </section>
                  ))}
                </div>
                <Scope rows={cases} open={open} />
              </>
            )}
            <section className="register">
              <h2>
                <Archive />
                Registro analisi{" "}
                <small>
                  {cases.length} / {rows.length} · MAX 100
                </small>
              </h2>
              <div className="filters">
                <label>
                  <Search />
                  <input
                    placeholder="Cerca ID caso"
                    aria-label="Cerca ID caso"
                    value={filter}
                    onChange={(e) => setFilter(e.target.value)}
                  />
                </label>
                <select
                  aria-label="Stato"
                  value={state}
                  onChange={(e) => setState(e.target.value)}
                >
                  <option value="">Tutti gli esiti</option>
                  {Object.entries(label).map(([k, v]) => (
                    <option key={k} value={k}>
                      {v}
                    </option>
                  ))}
                </select>
                <button aria-label="Aggiorna" onClick={() => query.refetch()}>
                  <RefreshCw
                    className={query.isFetching ? "animate-spin" : ""}
                  />
                </button>
              </div>
              <div className="overflow-auto">
                <table>
                  <thead>
                    <tr>
                      {[
                        "ID caso",
                        "Data UTC",
                        "Esito",
                        "Evidenze",
                        "Qualità",
                        "",
                      ].map((k) => (
                        <th key={k}>{k}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {cases.map((c) => (
                      <tr key={c.analysis_id} onClick={() => open(c)}>
                        <td>
                          <button title={c.analysis_id}>
                            {c.analysis_id.slice(0, 8)}
                          </button>
                        </td>
                        <td>{stamp(c.created_at)}</td>
                        <td style={{ color: color[c.status] }}>
                          ● {label[c.status]}
                        </td>
                        <td>{c.evidence_count}</td>
                        <td>
                          {c.average_quality_score === null
                            ? "—"
                            : c.average_quality_score + "%"}
                        </td>
                        <td>
                          <ArrowUpRight />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {!cases.length && query.isSuccess && (
                <p>Nessun caso corrispondente.</p>
              )}
            </section>
          </>
        )}
      </main>
    </>
  );
}
createRoot(document.getElementById("root")!).render(
  <HashRouter>
    <AuthGate>
      {(user, logout) => <App user={user} logout={logout} />}
    </AuthGate>
  </HashRouter>,
);
