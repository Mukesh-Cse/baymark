export type User = { role: "admin" | "operator" | null; preview: boolean };
export type Batch = {
  id: string;
  created: number;
  source: string;
  digest: string;
  model: string;
  size: number;
};
export type Policy = "risk" | "robust";
export type Case = {
  case: string;
  scores: number[];
  missing: number;
  selected: boolean;
  nominal: boolean;
  robust: boolean;
  label: number | null;
};
type Metrics = {
  ap: number | null;
  auc: number | null;
  brier: number;
  recall: number | null;
  precision: number | null;
  cost: number;
  fp: number;
  fn: number;
};
export type Plan = {
  batch: Batch;
  rows: Case[];
  slots: number;
  policy: Policy;
  baseline: number[];
  stress: number[];
  scenarios: string[];
  status: string;
  swaps: number;
  observed_cost: number | null;
  robust_cost: number | null;
  monitoring: {
    missing: number;
    watch: boolean;
    loss_watch: boolean;
    max_shift: number;
    field: string;
    mean_score: number;
    outcomes: Metrics | null;
  };
};
export type Registry = {
  active: string;
  versions: {
    version: string;
    sha256: string;
    test: Metrics;
    rounds: number;
    stress: {
      nominal_hits: number;
      robust_hits: number;
      nominal_regret: number;
      robust_regret: number;
    };
  }[];
};
export type Log = {
  id: number;
  created: number;
  actor: string;
  action: string;
  detail: string;
};
export async function api<T>(url: string, body?: object): Promise<T> {
  const csv = body instanceof File;
  const res = await fetch(
    "/api/" + url,
    body === undefined
      ? {}
      : {
          method: "POST",
          headers: {
            "X-Baymark": "1",
            "Content-Type": csv ? "text/csv" : "application/json",
          },
          body: csv ? body : JSON.stringify(body),
        },
  );
  if (res.status === 401 && url !== "login")
    window.dispatchEvent(new Event("expired"));
  if (!res.ok)
    throw new Error(
      (await res.json().catch(() => ({}))).detail ||
        "Unable to complete request. Please retry.",
    );
  return res.json();
}
export const percent = (n: number | null) =>
  n === null ? "—" : (100 * n).toFixed(1) + "%";
export const date = (n: number) =>
  new Date(n * 1000).toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
export function download(plan: Plan) {
  const rows = plan.rows.map((r) =>
    [
      plan.batch.id,
      plan.batch.digest,
      plan.batch.model,
      plan.slots,
      plan.policy,
      r.case,
      r.selected,
      r.nominal,
      r.robust,
      r.missing,
      ...r.scores,
    ].join(","),
  );
  const header =
    "batch,input_sha256,model,slots,policy,case,selected,risk_first,robust,missing,observed,no_a,no_b,no_c,no_de";
  const url = URL.createObjectURL(
    new Blob([[header, ...rows].join("\n")], { type: "text/csv" }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download =
    "baymark-" +
    plan.batch.id.slice(0, 8) +
    "-" +
    plan.policy +
    "-" +
    plan.slots +
    ".csv";
  a.click();
  URL.revokeObjectURL(url);
}
