"""The World: inputs (company, documents, reference pack, parameters, market, scenario), the true state, and the records the run writes.
Every module reads parameters through World.p() so scenario changes apply everywhere in the same way."""
import collections, datetime as dt, json, os
from .util import D, Streams, read_csv, months, month_start, next_month, ym

SITES_OPS = ["PAP", "CHB", "SAP", "CPF", "LND", "PLB", "HOF"]
OFFSHORE = {"PAP", "CHB", "SAP"}


class World:
    def __init__(self, root, params_file, market_file, scenario):
        self.root = root
        self.scn = scenario
        self.seed = int(scenario.get("seed", 1))
        self.rng = Streams(self.seed)
        per = scenario.get("period", {})
        self.start = D(per.get("from", "2024-01") + "-01")
        self.end = D(per.get("to_date", "2026-11-23"))          # last day simulated (registers)
        self.kpi_end = D(per.get("kpi_to", "2026-10") + "-01")  # last closed month for KPIs
        self.warm = D(per.get("warmup_from", "2023-01") + "-01")
        # ---- parameters
        self.params = collections.defaultdict(dict)  # key -> {site or "": value}
        self.param_rows = read_csv(params_file)
        for r in self.param_rows:
            v = r["value"].strip()
            try: v = float(v)
            except ValueError: pass
            self.params[r["key"]][r.get("site", "").strip()] = v
        self.market = {r["month"]: r for r in read_csv(market_file)}
        # ---- scenario changes, events and plants
        self.sets = [c for c in scenario.get("changes", []) if "set" in c]
        self.events = [c for c in scenario.get("changes", []) if "event" in c]
        self.plants = [c for c in scenario.get("changes", []) if "plant" in c]
        # ---- reference pack (fixed company facts and pools of names and titles)
        self.base_pack = os.path.join(root, "packs", str(self.pstr("base_pack", "ace-default")))
        self.reg = lambda name: read_csv(os.path.join(self.base_pack, "registers", name + ".csv"))
        self.people = [p for p in read_csv(os.path.join(root, "company/ACE_People.csv")) if p.get("Status", "Active") == "Active"]
        self.models = {}
        for f in sorted(os.listdir(os.path.join(root, "processes"))):
            if f.endswith(".json"):
                m = json.load(open(os.path.join(root, "processes", f), encoding="utf-8")); self.models[m["id"]] = m
        self.kpi_defs = read_csv(os.path.join(self.base_pack, "kpi", "kpis.csv"))
        self.kpi_sites = {}
        for d in self.kpi_defs:
            rows = read_csv(os.path.join(self.base_pack, "kpi", "history", d["kpi_id"] + ".csv"))
            self.kpi_sites[d["kpi_id"]] = sorted({r["site"] for r in rows}) or ["ACE"]
        # ---- state and records
        self.state = {}            # module state, by name
        self.kpi = collections.defaultdict(dict)       # (kpi_id, site) -> {ym: value}  recorded
        self.kpi_true = collections.defaultdict(dict)  # true values where the reporting layer differs
        self.kpi_note = {}         # (kpi_id, site, ym) -> note
        self.events_rec = []       # incident register rows (recorded)
        self.events_true = []      # all true events
        self.actions = []
        self.plant_log = []        # answer key rows
        self.monthly_state = []    # truth/state.csv rows
        self.m = None              # current month (date)
        self.mstate = {}           # values computed this month and shared between modules

    # ------------------------------------------------------------------ parameters
    def pstr(self, key, default=None):
        v = self.params.get(key, {}).get("", default)
        return v

    def p(self, key, site="", m=None, default=None):
        m = m or self.m or self.warm   # before the first month: the warm-up start
        best = None
        for c in self.sets:
            if c["set"] != key: continue
            if c.get("site") and c["site"] != site: continue
            f = D(c["from"] + "-01")
            if f > m: continue
            if c.get("to") and D(c["to"] + "-01") < m: continue
            if best is None or f >= D(best["from"] + "-01"): best = c
        base = self.params.get(key, {})
        bv = base.get(site, base.get("", default))
        if best is None:
            if bv is None: raise KeyError(f"parameter {key} not found")
            return bv
        f = D(best["from"] + "-01"); k = (m.year - f.year) * 12 + m.month - f.month
        if "path" in best: return best["path"][min(k, len(best["path"]) - 1)]
        if "ramp_to" in best:
            n = max(1, best.get("over_months", 1)); x = min(1.0, (k + 1) / n)
            return bv + (best["ramp_to"] - bv) * x
        if "multiply" in best: return bv * best["multiply"]
        if "add" in best: return bv + best["add"]
        return best["value"]

    def active_events(self, kind, m=None):
        m = m or self.m; out = []
        for e in self.events:
            if e["event"] != kind: continue
            f = D(e["from"] + "-01")
            n = e.get("months", 1)
            last = f
            for _ in range(n - 1): last = next_month(last)
            if f <= m <= last: out.append(e)
        return out

    def plants_in(self, m=None):
        m = m or self.m or self.warm   # before the first month: the warm-up start
        return [p for p in self.plants if p["date"][:7] == ym(m)]

    # ------------------------------------------------------------------ market
    def mk(self, field, m=None):
        m = m or self.m or self.warm   # before the first month: the warm-up start
        over = {"oil": "oil_price", "gas": "gas_price", "fx": "fx_ttd"}[field]
        for c in self.sets:   # a scenario change overrides the schedule only while it is in force
            if c["set"] == over and D(c["from"] + "-01") <= m and (not c.get("to") or m <= D(c["to"] + "-01")): return self.p(over, m=m)
        row = self.market.get(ym(m))
        col = {"oil": "oil_usd_bbl", "gas": "gas_usd_mmbtu", "fx": "fx_ttd_usd"}[field]
        if row and row.get(col): return float(row[col])
        return float(self.p(over, m=m))

    # ------------------------------------------------------------------ records
    def put(self, kpi_id, site, value, m=None, true=None, note=None):
        k = ym(m or self.m)
        self.kpi[(kpi_id, site)][k] = value
        if true is not None: self.kpi_true[(kpi_id, site)][k] = true
        if note: self.kpi_note[(kpi_id, site, k)] = note

    def plant(self, date, kind, what, should_cause, view, by, ref=""):
        self.plant_log.append(dict(date=date, kind=kind, what=what, should_cause=should_cause, one_view=view, expected_by=by, ref=ref))

    def who(self, name):
        for p in self.people:
            if p["Full Name"] == name: return f"{name} — {p['Job Title']}"
        return name
