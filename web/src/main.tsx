import { createRoot } from "react-dom/client";
import { useEffect, useRef, useState } from "react";
import {
  Layers,
  PanelTop,
  Box,
  FileClock,
  Upload,
  ChevronDown,
  ChevronRight,
  LogOut,
  Download,
  RefreshCw,
  Check,
  Plus,
  Menu,
  X,
} from "lucide-react";
import "@fontsource-variable/inter/index.css";
import "@fontsource/ibm-plex-mono/500.css";
import "./style.css";
import {
  api,
  type User,
  type Plan,
  type Policy,
  type Batch,
  type Registry,
  type Log,
  date,
  percent,
} from "./api";
import { Planner, Modal } from "./Planner";

function Brand() {
  return (
    <div className="brand">
      <img src="/mark.svg" alt="" />
      Baymark
    </div>
  );
}
function Login({ setUser }: { setUser: (u: User) => void }) {
  const [role, setRole] = useState("operator"),
    [password, setPassword] = useState(""),
    [error, setError] = useState("");
  return (
    <main className="login">
      <form
        className="panel"
        onSubmit={async (e) => {
          e.preventDefault();
          try {
            setUser(await api("login", { role, password }));
          } catch (e) {
            setError((e as Error).message);
          }
        }}
      >
        <Brand />
        <h1>Workshop sign-in</h1>
        <label>
          Role
          <select value={role} onChange={(e) => setRole(e.target.value)}>
            <option value="operator">Operator</option>
            <option value="admin">Administrator</option>
          </select>
        </label>
        <label>
          Password
          <input
            type="password"
            autoComplete="current-password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
        </label>
        {error && <p role="alert">{error}</p>}
        <button className="primary">Sign in</button>
      </form>
    </main>
  );
}

function Import({
  close,
  done,
}: {
  close: () => void;
  done: (b: Batch) => void;
}) {
  const [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  async function send(file?: File) {
    setError("");
    setBusy(true);
    try {
      const b = await api<Batch>(file ? "batches" : "example", file || {});
      done(b);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <Modal title="Import batch" close={close}>
      <p>
        Upload an anonymised APS benchmark CSV with 1–500 fault cases, up to 2
        MiB. Use the sample column order, numeric readings and <code>na</code>{" "}
        for missing fields. The first column, class, is optional.
      </p>
      <a href="/api/sample" download className="link">
        <Download />
        Download sample CSV
      </a>
      <div className="notice">
        Use only authorised benchmark data. No personal data, vehicle
        identifiers or operational safety decisions. Derived scores and any
        labels are saved.
      </div>
      <input
        type="file"
        ref={input}
        accept=".csv,text/csv"
        hidden
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) send(f);
          e.target.value = "";
        }}
      />
      {error && <p role="alert">{error}</p>}
      <div className="row wrap">
        <button
          disabled={busy}
          className="primary"
          onClick={() => input.current?.click()}
        >
          <Upload />
          {busy ? "Scoring…" : "Choose CSV"}
        </button>
        <button disabled={busy} className="secondary" onClick={() => send()}>
          <RefreshCw />
          Run public replay
        </button>
      </div>
    </Modal>
  );
}

const pages = ["Planner", "Batches", "Models", "Audit log"];
function Workbench({ user, logout }: { user: User; logout: () => void }) {
  const [tab, setTab] = useState(0),
    [list, setList] = useState<Batch[]>([]),
    [batch, setBatch] = useState<Batch>(),
    [plan, setPlan] = useState<Plan>();
  const [policy, setPolicy] = useState<Policy>("risk"),
    [slots, setSlots] = useState(8),
    [busy, setBusy] = useState(false);
  const [registry, setRegistry] = useState<Registry>(),
    [events, setEvents] = useState<Log[]>([]);
  const [error, setError] = useState(""),
    [modal, setModal] = useState(""),
    [menu, setMenu] = useState(false);
  const fail = (e: unknown) => setError((e as Error).message);
  function select(b: Batch) {
    setSlots(Math.min(8, b.size));
    setPolicy("risk");
    setPlan(undefined);
    setBatch(b);
    setTab(0);
    setModal("");
    setError("");
  }
  useEffect(() => {
    api<Batch[]>("batches")
      .then((r) => {
        setList(r);
        if (r.length) select(r[0]);
      })
      .catch(fail);
  }, []);
  useEffect(() => {
    if (tab === 1) api<Batch[]>("batches").then(setList).catch(fail);
    if (tab === 2) api<Registry>("models").then(setRegistry).catch(fail);
    if (tab === 3) api<Log[]>("audit").then(setEvents).catch(fail);
  }, [tab]);
  useEffect(() => {
    if (!batch) return;
    let alive = true;
    setBusy(true);
    setError("");
    const timer = setTimeout(
      () =>
        api<Plan>(`batches/${batch.id}/plan?policy=${policy}&slots=${slots}`)
          .then((p) => {
            if (alive) setPlan(p);
          })
          .catch((e) => {
            if (alive) {
              fail(e);
              setPlan(undefined);
            }
          })
          .finally(() => {
            if (alive) setBusy(false);
          }),
      100,
    );
    return () => {
      alive = false;
      clearTimeout(timer);
    };
  }, [batch, slots, policy]);
  function nav(i: number) {
    setTab(i);
    setMenu(false);
    setError("");
    setModal("");
  }
  async function activate() {
    try {
      await api("models/" + modal + "/activate", {});
      setRegistry(await api("models"));
      setModal("");
    } catch (e) {
      fail(e);
      setModal("");
    }
  }
  const icons = [PanelTop, Layers, Box, FileClock];
  return (
    <>
      <header className="top">
        <div className="container">
          <Brand />
          <nav className={menu ? "open" : ""}>
            {pages.map((s, i) => {
              const Icon = icons[i];
              return (
                <button aria-pressed={tab === i} key={s} onClick={() => nav(i)}>
                  <Icon />
                  {s}
                </button>
              );
            })}
          </nav>
          <div className="account">
            <button onClick={() => setModal("account")}>
              <span className="avatar">
                {user.role === "admin" ? "AD" : "OP"}
              </span>
              <span>{user.role === "admin" ? "Admin" : "Operator"}</span>
              <ChevronDown />
            </button>
            <button
              aria-label="Menu"
              className="mobile"
              onClick={() => setMenu(!menu)}
            >
              {menu ? <X /> : <Menu />}
            </button>
          </div>
        </div>
      </header>
      <main className="container">
        <div className="heading">
          <div>
            <h1>
              {
                [
                  "Inspection planner",
                  "Batch history",
                  "Model registry",
                  "Audit log",
                ][tab]
              }
            </h1>
            {tab === 0 && batch ? (
              <div className="meta">
                <span>Air pressure system</span>
                <i /> {batch.size} cases <i />
                <span className="demo">{batch.source}</span>
              </div>
            ) : (
              <p>
                {
                  [
                    "Select a diagnostic batch to start.",
                    "Reopen a previous scoring snapshot.",
                    "Only newly scored batches use the active model.",
                    "Latest 100 events · local browser time",
                  ][tab]
                }
              </p>
            )}
          </div>
          {tab <= 1 && (
            <button className="primary" onClick={() => setModal("import")}>
              <Plus />
              Import batch
            </button>
          )}
        </div>
        {error && (
          <p role="alert">
            {error} <button onClick={() => location.reload()}>Reload</button>
          </p>
        )}
        {tab === 0 &&
          (plan ? (
            <Planner
              key={plan.batch.id}
              plan={plan}
              k={slots}
              policy={policy}
              setK={setSlots}
              setPolicy={setPolicy}
              busy={busy}
            />
          ) : (
            <p>
              {busy
                ? "Computing inspection plan…"
                : "Import a batch or run a public replay."}
            </p>
          ))}
        {tab === 1 && (
          <section className="panel">
            {list.map((b) => (
              <button className="record" key={b.id} onClick={() => select(b)}>
                <Layers />
                <div>
                  <b>
                    {b.source} · {b.id.slice(0, 8)}
                  </b>
                  <small>{date(b.created)}</small>
                </div>
                <div>
                  {b.size} cases<small>{b.model}</small>
                </div>
                <ChevronRight />
              </button>
            ))}
            {list.length === 0 && <p className="empty">No saved batches.</p>}
          </section>
        )}
        {tab === 2 && registry && (
          <>
            <section className="cards">
              {registry.versions.map((v) => (
                <div key={v.version} className="panel model">
                  <header>
                    <h2>{v.version}</h2>
                    {registry.active === v.version ? (
                      <span className="pill yes">
                        <Check />
                        Active
                      </span>
                    ) : user.role === "admin" ? (
                      <button
                        className="secondary"
                        onClick={() => setModal(v.version)}
                      >
                        Activate
                      </button>
                    ) : (
                      <span className="pill">Available</span>
                    )}
                  </header>
                  <p>LightGBM · {v.rounds} rounds · Calibrated</p>
                  <dl>
                    <dt>Average precision</dt>
                    <dd>{percent(v.test.ap)}</dd>
                    <dt>Recall</dt>
                    <dd>{percent(v.test.recall)}</dd>
                    <dt>False positives / misses</dt>
                    <dd>
                      {v.test.fp} / {v.test.fn}
                    </dd>
                    <dt>Challenge cost</dt>
                    <dd>{v.test.cost.toLocaleString()} units</dd>
                    <dt>Hits · risk first / robust</dt>
                    <dd>
                      {v.stress.nominal_hits} / {v.stress.robust_hits}
                    </dd>
                    <dt>Regret · risk first / robust</dt>
                    <dd>
                      {v.stress.nominal_regret.toFixed(1)} /{" "}
                      {v.stress.robust_regret.toFixed(1)}
                    </dd>
                  </dl>
                  <code>{v.sha256}</code>
                </div>
              ))}
            </section>
            <div className="notice">
              Scania APS benchmark · 16,000 public test cases. Classifier
              results use a 10/510 threshold. Queue results use 80 consecutive
              batches with six slots each. These are separate evaluations. Model
              activation requires administrator access.
            </div>
          </>
        )}
        {tab === 3 && (
          <section className="panel">
            {events.map((e) => (
              <div key={e.id} className="record">
                <FileClock />
                <div>
                  <b>{e.action}</b>
                  <small>{e.detail || e.actor}</small>
                </div>
                <div>
                  {e.actor}
                  <small>{date(e.created)}</small>
                </div>
              </div>
            ))}
          </section>
        )}
        <div className="footnote">
          Retrospective analysis only · No vehicle safety clearance{" "}
          <span>
            Scania CV AB ·{" "}
            <a href="https://doi.org/10.24432/C51S51">UCI APS benchmark</a> ·{" "}
            {plan?.batch.model ?? "APS"}
          </span>
        </div>
      </main>
      {modal === "import" && (
        <Import
          close={() => setModal("")}
          done={(b) => {
            setList([b, ...list]);
            select(b);
          }}
        />
      )}
      {modal === "account" && (
        <Modal close={() => setModal("")} title="Workspace access">
          <p>
            {user.preview
              ? "Private demo · Operator access for public benchmark data."
              : "Signed in as " +
                user.role +
                ". Sessions expire after eight hours."}
          </p>
          <p>
            Operators can score and review batches. Administrators can also
            change the active model and apply data retention.
          </p>
          {!user.preview && (
            <button className="secondary" onClick={logout}>
              <LogOut />
              Sign out
            </button>
          )}
        </Modal>
      )}
      {modal.startsWith("aps-") && (
        <Modal close={() => setModal("")} title={"Activate " + modal + "?"}>
          <p>
            New batches will use this version. Existing snapshots will stay on
            their original version.
          </p>
          <button className="primary" onClick={activate}>
            Confirm activation
          </button>
        </Modal>
      )}
    </>
  );
}
function App() {
  const [user, setUser] = useState<User>(),
    [error, setError] = useState("");
  useEffect(() => {
    const expired = () => setUser({ role: null, preview: false });
    window.addEventListener("expired", expired);
    api<User>("session")
      .then(async (u) =>
        setUser(!u.role && u.preview ? await api<User>("preview", {}) : u),
      )
      .catch((e) => setError(e.message));
    return () => window.removeEventListener("expired", expired);
  }, []);
  if (error) return <p role="alert">{error}</p>;
  if (!user) return <p className="empty">Connecting to Baymark…</p>;
  if (!user.role) return <Login setUser={setUser} />;
  return (
    <Workbench
      user={user}
      logout={async () => {
        await api("logout", {});
        setUser({ ...user, role: null });
      }}
    />
  );
}
createRoot(document.getElementById("root")!).render(<App />);
