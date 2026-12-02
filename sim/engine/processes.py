"""Spec 7.5 Processes. Cases flow through the process models (processes/*.json), which are not changed.
Each lane works through its queue with the hours it has for the process (BPM-CAP-001, less absence).
A case waits for: the lane being free (resource), a named cause (information, approval, transport, weather, batch, window, permit, parts),
or a campaign (batch). Durations come from each step's sim block in the model."""
import collections, datetime as dt, heapq, math
from .util import D, clamp, poisson, tri, month_end, next_month, ym, ts, pick_w

H = dt.timedelta(hours=1)
MOC, AIM = "ACE-MOC-PRS-001", "ACE-AIM-PRS-001"


def _learn_reasons(w, pid):
    """Wait-reason mix per step, learned from the reference ledger (excluding queue waits, which the model produces itself)."""
    ev = w.reg(f"BPM-LOG-{pid}_events")
    out = collections.defaultdict(collections.Counter)
    for e in ev:
        if e["wait_reason"] and e["wait_reason"] != "resource": out[e["step_id"]][e["wait_reason"]] += 1
    return out


class Lane:
    def __init__(self, w, pid, lane):
        self.w, self.pid, self.lane = w, pid, lane
        self.busy = []   # booked intervals (start, end) of lane time, kept sorted
        self.scale = 1.0  # share of cases simulated in detail (busy processes write a sample to the ledger; the lane gets the same share of hours)
        self.rows = [r for r in w.reg("BPM-CAP-001") if r["process_id"] == pid and r["lane"] == lane["id"]]

    def book(self, now, earliest, dur):
        """A lane is an hours budget over a rolling window (lane_window_days): a task starts as soon as the hours worked in the
        window before it, plus this task, fit the lane's hours for that window. People make time when work arrives; queues form only
        when work keeps arriving faster than the lane's share of time."""
        if getattr(self, "_win", None) is None:
            # the budget window suits the lane: at least lane_window_days, and long enough to hold three of its largest tasks
            durs = [sum(st_["sim"]["dur_h"]) / 3 for st_ in self.w.models[self.pid]["steps"] if st_.get("lane") == self.lane["id"] and st_.get("sim", {}).get("dur_h")]
            per_day = max(0.05, self.hours_week(earliest) / 7)
            self._win = clamp(self.w.p("lane_window_tasks") * max(durs or [1]) / per_day, self.w.p("lane_window_days"), self.w.p("lane_window_max_days"))
        win = dt.timedelta(days=self._win)
        self.busy = [iv for iv in self.busy if iv[0] > now - 2 * win]
        s = earliest
        for _ in range(500):
            cap = self.hours_week(s) * win.days / 7
            used = sum(d for (a, d) in self.busy if s - win < a <= s)
            if used + dur <= cap or used == 0: break   # a task bigger than the whole budget starts once the lane is clear
            inside = sorted(a for (a, d) in self.busy if s - win < a <= s)
            s = inside[0] + win + dt.timedelta(minutes=1) if inside else s + dt.timedelta(hours=8)
        self.busy.append((s, dur))
        return s

    def hours_week(self, t):
        d = t.date(); h = 0.0; people = 1
        first = min((D(r["start"]) for r in self.rows), default=d)
        if d < first: d = first   # before the capacity records start (warm-up), use the first record
        for r in self.rows:
            if D(r["start"]) <= d and (not r["end"] or d <= D(r["end"])):
                h += float(r["hours_per_week"]); people = max(1, int(float(r["people"] or 1)))
        if h <= 0: h = 10.0
        w = self.w
        h *= (1 - max(0.0, w.mstate.get("absence", 0.07) - w.p("absence_share")))   # capacity rows are net of normal absence
        for e in w.active_events("role_absent"):
            if e.get("role_id") and e["role_id"] == self.lane.get("role_id"): h *= max(0.1, 1 - e.get("people", 1) / people)
        return h * self.scale * w.p("lane_headroom") * w.p("lane_hours_mult", site=f"{self.pid}:{self.lane['id']}", default=1.0)


class Proc:
    def __init__(self, w, pid):
        self.w, self.pid = w, pid
        self.m = w.models[pid]
        self.steps = {s["id"]: s for s in self.m["steps"]}
        self.lanes = {l["id"]: Lane(w, pid, l) for l in self.m["lanes"]}
        self.reasons = _learn_reasons(w, pid)
        self.q = []; self.seq = 0
        self.cases = []; self.by_id = {}

    def push(self, t, case, sid):
        self.seq += 1; heapq.heappush(self.q, (t, self.seq, case["key"], sid))

    def open(self, case, t):
        case.update(key=len(self.cases), opened=t, rows=[], closed=None, outcome="Open", step=None, rework_next=0, rework_reason="")
        self.cases.append(case)
        start = next(s for s in self.m["steps"] if s["type"] == "start")
        self.push(t, case, start["next"][0])

    def run_until(self, t_end, hooks):
        w = self.w; r = w.rng(f"proc:{self.pid}")
        while self.q and self.q[0][0] < t_end:
            t, _, key, sid = heapq.heappop(self.q)
            case = self.cases[key]; s = self.steps[sid]; lane = self.lanes[s["lane"]]
            case["step"] = sid
            if s["type"] == "end":
                case["rows"].append(dict(step_id=sid, lane=s["lane"], arrived=t, started=t, finished=t, branch="", rework=0, wait_reason="", rework_reason="", trip=""))
                case["closed"] = t
                hooks.get("end", lambda *a: None)(case, s, t)
                continue
            sim = s.get("sim", {})
            mult = w.p("wait_mult", site=f"{self.pid}:{sid}", default=1.0)
            base_wait = w.p("step_wait_h", site=f"{self.pid}:{sid}", default=sim.get("wait_h", 8)) * w.p("wait_scale", site=self.pid, default=1.0)
            lat = r.expovariate(1 / max(0.5, base_wait * mult))
            reason = pick_w(r, self.reasons[sid]) if (lat > 2 and self.reasons.get(sid)) else ("" if lat <= 2 else "information")
            extra = hooks.get("wait", lambda *a: None)(case, s, t, lat)
            if extra:
                lat, reason = extra
            earliest = t + lat * H
            dur = tri(r, sim.get("dur_h", [0.5, 1, 2]))
            dur *= 1 + w.p("dur_comp_k") * max(0, 88 - w.mstate.get("competence", 88)) / 100 + w.p("dur_fat_k") * w.mstate.get("fatigue", 10) / 100
            if s["type"] == "xor": dur = max(dur, 0.2)
            started = lane.book(t, earliest, dur)
            if (started - earliest) > 2 * H and (started - earliest) > 0.5 * lat * H: reason = "resource"
            if started == t: reason = ""
            finished = started + dur * H
            row = dict(step_id=sid, lane=s["lane"], arrived=t, started=started, finished=finished, branch="", rework=case["rework_next"],
                       wait_reason=reason, rework_reason=case["rework_reason"] if case["rework_next"] else "", trip="")
            case["rework_next"] = 0; case["rework_reason"] = ""
            case["rows"].append(row)
            hooks.get("work", lambda *a: None)(case, s, row)
            if s["type"] == "xor":
                br = hooks.get("branch", lambda c, st, brs: brs)(case, s, [dict(b) for b in s["branches"]])
                tot = sum(b["p"] for b in br); x = r.random() * tot; pick = br[-1]
                for b in br:
                    x -= b["p"]
                    if x <= 0: pick = b; break
                row["branch"] = pick["label"]
                if pick.get("loop") == "rework":
                    case["rework_next"] = 1; case["rework_reason"] = pick.get("reason") or hooks.get("rework_reason", lambda c, st: "")(case, s)
                nxt, when = pick["to"], finished
            else:
                nxt, when = s["next"][0], finished
            when = hooks.get("after", lambda c, st, ws: ws)(case, s, when) or when
            self.push(when, case, nxt)


# =====================================================================================================  MOC
def init(w):
    w.state["moc"] = Proc(w, MOC)
    w.state["aim"] = Proc(w, AIM)
    tmpl = [x for x in w.reg("MOC-REG-001") if not x.get("storyline")]
    w.state["moc_tmpl"] = tmpl
    w.state["moc_triggers"] = []
    w.state["aim_next"] = 0
    w.state["campaigns"] = {}


def _rev(w, pid, t):
    rev = "01"
    for e in w.events:
        if e["event"] == "process_revision" and e["process"] == pid and D(e["from"] + "-01") <= t.date(): rev = e["rev"]
    return rev


def moc_hooks(w, P):
    r = w.rng("moc-hooks")

    def branch(case, s, brs):
        if s["id"] == "S03":
            p23 = 0.80 if case["tmpl_cls"] in ("C2", "C3") else 0.08
            if case.get("force_cls"): p23 = 1.0 if case["force_cls"] in ("C2", "C3") else 0.0
            return [dict(brs[0], p=p23), dict(brs[1], p=1 - p23)]
        if s["id"] == "S07":
            k = (1 + w.p("r_comp") * max(0, 88 - w.mstate.get("competence", 88)) / 100) * (1 + w.p("r_load") * max(0, w.mstate.get("load", 1) - 1))
            out = []
            for b in brs:
                if b.get("loop") == "rework": b["p"] *= k
                if case.get("force_cls") and b["label"] == "Rejected": b["p"] = 0
                out.append(b)
            return out
        return brs

    def work(case, s, row):
        if s["id"] == "S03":
            pass

    def after(case, s, when):
        if s["id"] == "S03":
            lab = case["rows"][-1]["branch"]
            if lab == "C1": case["cls"] = "C1"
            else: case["cls"] = case.get("force_cls") or ("C3" if (case["tmpl_cls"] == "C3" or r.random() < 0.12) else "C2")
            case["due"] = (case["opened"] + dt.timedelta(days={"C1": 30, "C2": 75, "C3": 150}[case["cls"]])).date()
        if s["id"] == "S07" and case["rows"][-1]["branch"] == "Approved": case["approved"] = when
        return when

    def end(case, s, t):
        case["outcome"] = "Closed" if s["id"] == "S11" else "Rejected"

    def rework_reason(case, s):
        return "incomplete" if r.random() < 0.65 else "information"

    return dict(branch=branch, work=work, after=after, end=end, rework_reason=rework_reason)


def moc_month(w):
    r = w.rng("moc"); P = w.state["moc"]
    me = month_end(w.m); t_end = min(dt.datetime.combine(me, dt.time()), dt.datetime.combine(w.end, dt.time())) + dt.timedelta(days=1)
    arrivals = []
    lam = w.p("moc_rate") * (1 + w.p("moc_activity_k") * max(0, w.mstate.get("load", 1) - 1))
    for _ in range(poisson(r, lam)):
        day = w.m + dt.timedelta(days=r.randint(0, me.day - 1))
        arrivals.append(dict(when=dt.datetime.combine(day, dt.time(8)) + dt.timedelta(minutes=r.randint(0, 540))))
    for trig in [x for x in w.state["moc_triggers"] if x["date"].year == w.m.year and x["date"].month == w.m.month]:
        arrivals.append(dict(when=dt.datetime.combine(trig["date"], dt.time(9)) + dt.timedelta(minutes=r.randint(0, 400)), trig=trig))
    for a in sorted(arrivals, key=lambda x: x["when"]):
        tp = r.choice(w.state["moc_tmpl"]); trig = a.get("trig") or {}
        case = dict(pid=MOC, site=trig.get("site", tp["site"]), system=trig.get("system", tp["system"]), category=trig.get("category", tp["category"]),
                    type=tp["type"], title=trig.get("title", tp["title"]), originator=tp["originator"], coordinator=tp["coordinator"], approver=tp["approver"],
                    risk_ids=trig.get("risk_ids", tp["risk_ids"]), controls=trig.get("controls", tp["controls"]), documents=trig.get("documents", tp["documents"]), event_id=trig.get("event_id", ""),
                    storyline=trig.get("storyline", ""), tmpl_cls=tp["class_"], force_cls=trig.get("cls"), revision=_rev(w, MOC, a["when"]), approved=None,
                    plant_ref=trig.get("plant_ref"), event=trig.get("event"))
        P.open(case, a["when"])
    P.run_until(t_end, moc_hooks(w, P))
    # month-end figures
    raised = [c for c in P.cases if c["opened"].date().year == w.m.year and c["opened"].date().month == w.m.month]
    live = [c for c in P.cases if c["opened"].date() <= me and (not c["closed"] or c["closed"].date() > me)]
    w.put("MOC-RAISED", "ACE", len(raised))
    w.put("MOC-OPEN", "ACE", len(live))
    w.put("MOC-OVERDUE", "ACE", sum(1 for c in live if c.get("due") and c["due"] < me))


# =====================================================================================================  Inspection
def aim_hooks(w, P):
    r = w.rng("aim-hooks"); st_a = w.state["assets"]

    def campaign_date(site, t):
        """Next platform campaign on or after t (campaign bundling, from the process revision that introduced it)."""
        weeks = w.p("campaign_weeks")
        anchor = dt.datetime(2025, 6, 2, 6) + dt.timedelta(days={"PAP": 0, "CHB": 10, "SAP": 20}.get(site, 0))
        k = max(0, math.ceil((t - anchor) / dt.timedelta(weeks=weeks)))
        return anchor + k * dt.timedelta(weeks=weeks)

    def wait(case, s, t, lat):
        sid = s["id"]; off = case["site"] in ("PAP", "CHB", "SAP")
        if sid == "S05" and case.get("hold_until") and case["hold_until"] > t:
            return ((case["hold_until"] - t) / H, "window")
        if sid == "S06" and off:
            if w.p("campaigns_on", m=t.date().replace(day=1)) >= 1:
                cd = campaign_date(case["site"], t + lat * H)
                case["campaign"] = cd
                return ((cd - t) / H, "batch")
            return (lat * w.p("transport_wait_mult"), "transport")
        if sid == "S09" and off and w.mstate.get("weather_shut", {}).get(case["site"]):
            return (lat + 48, "weather")
        return None

    def branch(case, s, brs):
        sid = s["id"]; ms = w.mstate
        if sid == "S03":
            p = w.p("defer_base") * (1 + w.p("defer_pressure") * ms["pressure"] / 100) * (1 + w.p("defer_load") * max(0, ms.get("load", 1) - 1))
            if case["site"] in ("PAP", "CHB", "SAP") and w.p("campaigns_on", m=w.m) >= 1: p *= w.p("campaign_defer_mult")
            if case.get("force_defer"): p = 1.0
            p = clamp(p, 0.02, 0.95)
            return [dict(b, p=(1 - p) if b["label"] == "On time" else p) for b in brs]
        if sid == "S08":
            wet = w.p("weather_wet_mult") if t_month(case).month in (6, 7, 8, 9, 10, 11) else 1.0
            p_nr = clamp(0.1 * wet * w.p("s08_notready_mult") * w.p("culture_ref") / w.p("culture", site=case["site"]), 0.02, 0.5)
            return [dict(b, p=(1 - p_nr) if b["label"] == "Ready" else p_nr) for b in brs]
        if sid == "S11":
            a = st_a["by_id"].get(case["asset_id"]); cond = a["cond"] if a else 78
            p = clamp(0.14 * math.exp(w.p("anom_slope") * (w.p("cond_ref") - cond) / 100), 0.02, 0.9)
            if case.get("force_anomaly"): p = 1.0
            return [dict(b, p=p if b["label"].startswith("Anomaly") else 1 - p) for b in brs]
        return brs

    def t_month(case):
        return case["rows"][-1]["started"]

    def work(case, s, row):
        sid = s["id"]
        if sid == "S06" and case["site"] in ("PAP", "CHB", "SAP"):
            d = row["started"].date()
            if case.get("campaign") and w.p("campaigns_on", m=d.replace(day=1)) >= 1:
                d = case["campaign"].date()
                key = (case["site"], d)
                if key not in w.state["campaigns"]:
                    w.state["campaigns"][key] = f"TRIP-{case['site']}-{d:%Y%m%d}-{len(w.state['campaigns']) % 1000:03d}"
                row["trip"] = w.state["campaigns"][key]
            else:
                w.state["aim_next"] += 1
                row["trip"] = f"TRIP-{case['site']}-{d:%Y%m%d}-{w.state['aim_next'] % 1000:03d}"
            case["trips"].add(row["trip"])
            w.mstate["trips_off"] = w.mstate.get("trips_off", set()) | {row["trip"]}
        if sid == "S09":
            case["s09"] = row["finished"]
            w.mstate["ndt_h"] = w.mstate.get("ndt_h", 0) + (row["finished"] - row["started"]) / H * 2

    def after(case, s, when):
        sid = s["id"]
        if sid == "S04":
            days = 60 if r.random() < 0.7 else 90
            case["deferred_to"] = case["due"] + dt.timedelta(days=days)
            case["hold_until"] = dt.datetime.combine(case["deferred_to"] - dt.timedelta(days=w.p("defer_work_before_d")), dt.time(7))
        if sid == "S11":
            case["s11_at"] = when
            lab = case["rows"][-1]["branch"]
            case["outcome"] = "Anomaly" if lab.startswith("Anomaly") else "Acceptable"
            a = st_a["by_id"].get(case["asset_id"])
            if a and case["outcome"] == "Anomaly":
                st_a["cm_next"] += tri(r, (20, 60, 160))
                a["cond"] = min(92, a["cond"] + w.p("anomaly_repair_gain"))
                if r.random() < w.p("anomaly_moc_p"):
                    w.state["moc_triggers"].append(dict(date=when.date() + dt.timedelta(days=r.randint(2, 15)), site=case["site"], system="AIM", category="Plant",
                                                         title=f"Repair or re-rate {case['tag']} after inspection anomaly", risk_ids=""))
            elif a:
                a["cond"] = min(100, a["cond"] + 2)
        return when

    def end(case, s, t):
        pass

    def rework_reason(case, s):
        return "weather" if r.random() < 0.55 else ("permit" if r.random() < 0.8 else "parts")

    return dict(wait=wait, branch=branch, work=work, after=after, end=end, rework_reason=rework_reason)


def aim_month(w):
    r = w.rng("aim"); P = w.state["aim"]; st_a = w.state["assets"]
    me = month_end(w.m); t_end = min(dt.datetime.combine(me, dt.time()), dt.datetime.combine(w.end, dt.time())) + dt.timedelta(days=1)
    w.mstate["trips_off"] = set(); w.mstate["ndt_h"] = 0.0
    lead_lo, lead_hi = int(w.p("insp_lead_lo")), int(w.p("insp_lead_hi"))
    plan = st_a["insp_plan"]
    for it in plan:
        if it.get("opened"): continue
        lead = lead_lo if r.random() < 0.85 else lead_hi
        if it["site"] in ("PAP", "CHB", "SAP") and w.p("campaigns_on", m=(it["due"] - dt.timedelta(days=lead)).replace(day=1)) >= 1:
            lead += int(w.p("campaign_weeks") * 7)   # campaign scope is planned ahead: items due before the following campaign are pulled forward
        open_on = it["due"] - dt.timedelta(days=lead)
        if w.m <= open_on <= me:
            it["opened"] = True
            when = dt.datetime.combine(open_on, dt.time(8)) + dt.timedelta(minutes=r.randint(0, 50))
            case = dict(pid=AIM, site=it["site"], asset_id=it["asset_id"], tag=it["tag"], technique=it["technique"],
                        title=f"{it['technique']} — {it['tag']} {it['title']}", ref=it["asset_id"], due=it["due"], deferred_to=None,
                        trips=set(), revision=_rev(w, AIM, when))
            for pl in w.plants:
                if pl.get("tag") != it["tag"] or abs((D(pl["date"]) - it["due"]).days) > pl.get("window_days", 120): continue
                if pl["plant"] == "force_deferral": case["force_defer"] = True; case["plant_ref"] = pl
                if pl["plant"] == "force_anomaly": case["force_anomaly"] = True
            P.open(case, when)
    P.run_until(t_end, aim_hooks(w, P))
    due = [c for c in P.cases if w.m <= c["due"] <= me]
    # monthly plan: done by the end of the month it was due, or of the month an approved deferral moved it to
    on_time = [c for c in due if c.get("s09") and c["s09"].date() <= month_end(c.get("deferred_to") or c["due"])]
    w.put("INSP-DONE", "ACE", round(100 * len(on_time) / len(due), 1) if due else 100.0)
    live_def = [c for c in P.cases if c.get("deferred_to") and c["opened"].date() <= me and (not c["closed"] or c["closed"].date() > me)]
    w.put("DEFERRALS", "ACE", len(live_def))
