"""Public JSON types used for output validation and OpenAPI clients."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class Identity(BaseModel):
    role: Literal["admin", "operator"] | None
    preview: bool


class Summary(BaseModel):
    id: str
    created: int
    source: str
    digest: str
    model: str
    size: int


class Row(BaseModel):
    case: str
    scores: list[float]
    missing: int
    selected: bool
    nominal: bool
    robust: bool
    label: int | None


class Results(BaseModel):
    ap: float | None
    auc: float | None
    brier: float
    prevalence: float
    fp: int
    fn: int
    precision: float | None
    recall: float | None
    cost: int


class Monitor(BaseModel):
    missing: float
    max_shift: float
    field: str
    watch: bool
    observations: int
    outcomes: Results | None
    mean_score: float
    loss_watch: bool


class Plan(BaseModel):
    batch: Summary
    scenarios: list[str]
    rows: list[Row]
    slots: int
    policy: Literal["risk", "robust"]
    baseline: list[float]
    stress: list[float]
    status: Literal["optimal", "feasible", "fallback"]
    swaps: int
    monitoring: Monitor
    observed_cost: int | None
    robust_cost: int | None


class Entry(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created: int
    actor: str
    action: str
    detail: str


class Bundle(BaseModel):
    version: str
    contract: str
    sha256: str
    dataset: str
    params: dict
    rounds: int
    validation: Results
    eligible: bool
    test: Results
    baselines: dict[str, Results]
    stress: dict
    seconds_all_views: float
    software: dict
    python: str


class Registry(BaseModel):
    active: str
    versions: list[Bundle]
