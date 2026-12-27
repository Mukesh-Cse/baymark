import { useState, useEffect, useRef, type ReactNode } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  ArrowDownUp,
  Check,
  ChevronRight,
  ChevronLeft,
  ChevronDown,
  Download,
  Search,
  Minus,
  Plus,
  Info,
  X,
  Activity,
  SlidersHorizontal,
  ShieldCheck,
} from "lucide-react";
import { type Plan, type Case, type Policy, percent, download } from "./api";
import { Truck } from "./Truck";

export function Modal({
  title,
  children,
  close,
}: {
  title: string;
  children: ReactNode;
  close: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const el = ref.current!;
    el.showModal();
    return () => el.close();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-label={title}
      onCancel={close}
      onClick={(e) => {
        if (e.target === ref.current) close();
      }}
    >
      <div className="dialogbody">
        <header>
          <h2>{title}</h2>
          <button className="iconbtn" aria-label="Close" onClick={close}>
            <X />
          </button>
        </header>
        {children}
      </div>
    </dialog>
  );
}

function Details({ row: r, plan: p }: { row: Case; plan: Plan }) {
  return (
    <>
      <p>
        Case {Number(r.case.slice(4))} in this batch · {170 - r.missing} of 170
        readings available
      </p>
      <div className="notice">
        Estimated probability of an APS fault among existing fault cases. Masked
        views simulate missing field groups. They do not identify a failed part.
      </div>
      <div className="bars">
        {r.scores.map((n, i) => (
          <div key={i}>
            <span>{p.scenarios[i]}</span>
            <meter min={0} max={1} value={n} />
            <b>{percent(n)}</b>
          </div>
        ))}
      </div>
      <dl>
        <dt>Risk first</dt>
        <dd>{r.nominal ? "Selected" : "Outside queue"}</dd>
        <dt>Robust</dt>
        <dd>{r.robust ? "Selected" : "Outside queue"}</dd>
        <dt>Reference outcome</dt>
        <dd>
          {r.label === null
            ? "No label"
            : r.label
              ? "APS fault"
              : "Other fault"}
        </dd>
        <dt>Model</dt>
        <dd>{p.batch.model}</dd>
      </dl>
      <p>
        Outcomes are shown only for retrospective evaluation. Always follow
        mandatory safety and inspection procedures.
      </p>
    </>
  );
}

function Compare({ p }: { p: Plan }) {
  return (
    <>
      <p>
        Both plans allocate {p.slots} slots. Risk first selects the highest
        observed scores. Robust minimises the largest gap to the best queue for
        each simulated outage.
      </p>
      <h3>Regret by scenario</h3>
      <div className="compare">
        <b>Telemetry</b>
        <b>Risk first</b>
        <b>Robust</b>
        {p.scenarios.map((s, i) => (
          <div className="flat" key={s}>
            <span>{s}</span>
            <span>{p.baseline[i].toFixed(2)}</span>
            <span>{p.stress[i].toFixed(2)}</span>
          </div>
        ))}
        <strong>Worst case</strong>
        <strong>{Math.max(...p.baseline).toFixed(2)}</strong>
        <strong>{Math.max(...p.stress).toFixed(2)}</strong>
      </div>
      <p>
        Lower is better. Loss uses 10 units per unnecessary check and 500 per
        missed APS fault. Scenario groups refer to column prefixes. Solver
        status is {p.status}.
      </p>
      {p.swaps > 0 ? (
        <>
          <h3>Switching to robust</h3>
          <p>
            In ·{" "}
            {p.rows
              .filter((r) => r.robust && !r.nominal)
              .map((r) => r.case)
              .join(", ")}
            <br />
            Out ·{" "}
            {p.rows
              .filter((r) => !r.robust && r.nominal)
              .map((r) => r.case)
              .join(", ")}
          </p>
        </>
      ) : (
        <p>The selected cases are identical.</p>
      )}
      <div className="notice">
        {p.observed_cost !== null
          ? "Actual loss on this labelled batch was " +
            p.observed_cost +
            " units for risk first and " +
            p.robust_cost +
            " for robust. "
          : ""}
        On 80 public batches with six slots, robust selection reduced modelled
        regret but found 317 confirmed APS faults versus 319 for risk first.
      </div>
    </>
  );
}

function Quality({ p }: { p: Plan }) {
  const m = p.monitoring;
  return (
    <>
      <p>
        Public APS benchmark schema · {p.batch.model} · {p.rows.length} cases
      </p>
      <dl>
        <dt>Missing readings</dt>
        <dd>{percent(m.missing)}</dd>
        <dt>Largest missingness shift</dt>
        <dd>
          {m.field} · {(m.max_shift * 100).toFixed(1)} pp
        </dd>
        <dt>Mean APS score</dt>
        <dd>{percent(m.mean_score)}</dd>
        <dt>Average precision</dt>
        <dd>{percent(m.outcomes?.ap ?? null)}</dd>
        <dt>Brier score</dt>
        <dd>{m.outcomes?.brier.toFixed(5) ?? "Unlabelled"}</dd>
      </dl>
      <div className="notice">
        {p.rows.length < 100
          ? "Batch too small for monitoring flags."
          : m.watch || m.loss_watch
            ? "Review the input distribution or prediction loss before interpreting this batch."
            : "No monitoring threshold crossed."}{" "}
        Missingness alerts use a 15 percentage point change from training. Loss
        alerts use a Brier increase above 0.02 from calibration. These are
        exploratory thresholds.
      </div>
      <h3>Input SHA-256</h3>
      <code>{p.batch.digest}</code>
    </>
  );
}

function Stepper({
  k,
  max,
  onChange,
}: {
  k: number;
  max: number;
  onChange: (n: number) => void;
}) {
  const [draft, setDraft] = useState(String(k));
  useEffect(() => setDraft(String(k)), [k]);
  function commit() {
    const n = Math.max(1, Math.min(max, Math.floor(Number(draft) || k)));
    setDraft(String(n));
    onChange(n);
  }
  return (
    <div className="stepper">
      <button
        aria-label="Remove slot"
        disabled={k <= 1}
        onClick={() => onChange(k - 1)}
      >
        <Minus />
      </button>
      <input
        aria-label="Review slots"
        type="number"
        min={1}
        max={max}
        value={draft}
        onChange={(e) => setDraft(e.target.value)}
        onBlur={commit}
        onKeyDown={(e) => {
          if (e.key === "Enter") e.currentTarget.blur();
        }}
      />
      <button
        aria-label="Add slot"
        disabled={k >= max}
        onClick={() => onChange(k + 1)}
      >
        <Plus />
      </button>
    </div>
  );
}

export function Planner({
  plan: p,
  k,
  policy,
  setK,
  setPolicy,
  busy,
}: {
  plan: Plan;
  k: number;
  policy: Policy;
  setK: (n: number) => void;
  setPolicy: (v: Policy) => void;
  busy: boolean;
}) {
  const [dialog, setDialog] = useState<"compare" | "quality" | Case | null>(
    null,
  );
  const [filter, setFilter] = useState("All cases");
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(0);
  const [sort, setSort] = useState("Queue order");
  const filtered = p.rows.filter(
    (r) =>
      (filter === "All cases" ||
        (filter === "Selected" ? r.selected : r.robust !== r.nominal)) &&
      r.case.toLowerCase().includes(query.trim().toLowerCase()),
  );
  const sensitivity = (r: Case) =>
    Math.max(...r.scores) - Math.min(...r.scores);
  if (sort === "Highest risk")
    filtered.sort((a, b) => b.scores[0] - a.scores[0]);
  if (sort === "Most sensitive")
    filtered.sort((a, b) => sensitivity(b) - sensitivity(a));
  if (sort === "Most missing") filtered.sort((a, b) => b.missing - a.missing);
  const last = Math.max(0, Math.ceil(filtered.length / 10) - 1),
    current = Math.min(page, last);
  const regret = Math.max(...(p.policy === "risk" ? p.baseline : p.stress));
  const close = () => setDialog(null);
  return (
    <>
      <section className="hero">
        <Truck />
        <div className="settings">
          <div>
            <div className="caption">Review slots</div>
            <Stepper k={k} max={p.rows.length} onChange={setK} />
          </div>
          <div>
            <div className="caption">Allocation policy</div>
            <div className="switch">
              {(["risk", "robust"] as Policy[]).map((t) => (
                <button
                  key={t}
                  aria-pressed={t === policy}
                  onClick={() => setPolicy(t)}
                >
                  {t === "risk" ? <Activity /> : <ShieldCheck />}
                  {t === "risk" ? "Risk first" : "Robust"}
                </button>
              ))}
            </div>
          </div>
        </div>
        <div className="herofoot">
          <div>
            <div className="caption">
              Worst-case regret{" "}
              <button
                aria-label="Explain regret"
                onClick={() => setDialog("compare")}
              >
                <Info />
              </button>
            </div>
            <b>{regret.toFixed(1)}</b>
            <small> units</small>
          </div>
          <div>
            <div className="caption">Slot swaps</div>
            <b>{p.swaps}</b>
          </div>
          <button className="comparelink" onClick={() => setDialog("compare")}>
            Compare plans <ArrowUpRight />
          </button>
        </div>
      </section>
      <section
        className={"panel queue " + (busy ? "loading" : "")}
        aria-busy={busy}
      >
        <div className="queuehead">
          <h2>Inspection queue</h2>
          <div className="row">
            <button className="secondary" onClick={() => setDialog("quality")}>
              <SlidersHorizontal />
              Batch details
              {(p.monitoring.watch || p.monitoring.loss_watch) && (
                <i className="warning" />
              )}
            </button>
            <button
              className="secondary"
              disabled={busy}
              onClick={() => download(p)}
            >
              <Download />
              Export CSV
            </button>
          </div>
        </div>
        <div className="filters">
          <div className="tabs">
            {["All cases", "Selected", "Changed"].map((f, i) => (
              <button
                key={f}
                aria-pressed={filter === f}
                onClick={() => {
                  setFilter(f);
                  setPage(0);
                }}
              >
                {f}
                <span>{[p.rows.length, p.slots, p.swaps * 2][i]}</span>
              </button>
            ))}
          </div>
          <div className="row">
            <label className="search">
              <Search />
              <input
                aria-label="Search cases"
                placeholder="Search case ID"
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setPage(0);
                }}
              />
              {query && (
                <button aria-label="Clear search" onClick={() => setQuery("")}>
                  <X />
                </button>
              )}
            </label>
            <label className="sort">
              <ArrowDownUp />
              <select
                aria-label="Sort queue"
                value={sort}
                onChange={(e) => {
                  setSort(e.target.value);
                  setPage(0);
                }}
              >
                {[
                  "Queue order",
                  "Highest risk",
                  "Most sensitive",
                  "Most missing",
                ].map((s) => (
                  <option key={s}>{s}</option>
                ))}
              </select>
              <ChevronDown />
            </label>
          </div>
        </div>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th>Rank</th>
                <th>Case ID</th>
                <th>APS risk</th>
                <th className="wide">Stress range</th>
                <th className="wide">Missing fields</th>
                <th>Allocation</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {filtered.slice(current * 10, current * 10 + 10).map((r) => (
                <tr key={r.case} onClick={() => setDialog(r)}>
                  <td>{p.rows.indexOf(r) + 1}</td>
                  <td>
                    <button className="caseid">{r.case}</button>
                  </td>
                  <td>
                    <div className="risk">
                      <span>{percent(r.scores[0])}</span>
                      <div>
                        <i style={{ width: percent(r.scores[0]) }} />
                      </div>
                    </div>
                  </td>
                  <td className="wide">
                    {percent(Math.min(...r.scores))} –{" "}
                    {percent(Math.max(...r.scores))}
                  </td>
                  <td className="wide">
                    {r.missing}
                    <span className="faded"> / 170</span>
                  </td>
                  <td>
                    <span className={"pill " + (r.selected ? "yes" : "")}>
                      {r.selected ? (
                        <>
                          <Check />
                          Selected
                        </>
                      ) : (
                        "Unselected"
                      )}
                    </span>
                  </td>
                  <td>
                    <ChevronRight />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!filtered.length && (
          <p className="empty">
            {query
              ? "No cases match that search."
              : "Both policies select the same cases."}
          </p>
        )}
        <footer>
          <span>
            {filtered.length ? current * 10 + 1 : 0}–
            {Math.min(filtered.length, current * 10 + 10)} of {filtered.length}{" "}
            cases
          </span>
          <div className="row">
            <button
              className="iconbtn"
              aria-label="Previous page"
              disabled={!current}
              onClick={() => setPage(current - 1)}
            >
              <ChevronLeft />
            </button>
            {current + 1} / {last + 1}
            <button
              aria-label="Next page"
              className="iconbtn"
              disabled={current >= last}
              onClick={() => setPage(current + 1)}
            >
              <ChevronRight />
            </button>
          </div>
        </footer>
      </section>
      {dialog && (
        <Modal
          close={close}
          title={
            dialog === "quality"
              ? "Batch details"
              : dialog === "compare"
                ? "Compare plans"
                : dialog.case
          }
        >
          {dialog === "quality" ? (
            <Quality p={p} />
          ) : dialog === "compare" ? (
            <Compare p={p} />
          ) : (
            <Details row={dialog} plan={p} />
          )}
          <button className="primary done" onClick={close}>
            Done <ArrowRight />
          </button>
        </Modal>
      )}
    </>
  );
}
