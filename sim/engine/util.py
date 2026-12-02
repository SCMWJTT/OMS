"""Small shared helpers: dates, random streams, CSV in and out. Standard library only."""
import csv, datetime as dt, hashlib, math, os, random

D = dt.date.fromisoformat


def month_start(d):
    return d.replace(day=1)


def next_month(d):
    return (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)


def month_end(d):
    return next_month(d) - dt.timedelta(days=1)


def months(a, b):
    """First days of each month from a to b inclusive."""
    out, m = [], month_start(a)
    while m <= b:
        out.append(m); m = next_month(m)
    return out


def ym(d):
    return d.strftime("%Y-%m")


def ts(t):
    """datetime -> 'YYYY-MM-DD HH:MM' as used in the ledgers"""
    return t.strftime("%Y-%m-%d %H:%M")


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


class Streams:
    """Independent random streams, one per module, all derived from the run seed.
    Changing how one module uses randomness does not change the luck of the others."""

    def __init__(self, seed):
        self.seed = seed; self._s = {}; self.month = "init"

    def __call__(self, name):
        """A fresh stream per module and per month (common random numbers): the same seed gives the same luck in the same month
        in every preset, whatever happened before, so differences between presets come from the scenario, not from chance."""
        key = (name, self.month)
        if key not in self._s:
            h = int(hashlib.sha256(f"{self.seed}:{name}:{self.month}".encode()).hexdigest()[:12], 16)
            self._s[key] = random.Random(h)
        return self._s[key]


def poisson(r, lam):
    if lam <= 0: return 0
    if lam > 30:
        return max(0, int(round(r.gauss(lam, math.sqrt(lam)))))
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= r.random()
        if p <= L: return k
        k += 1


def tri(r, lo_mode_hi):
    lo, mode, hi = lo_mode_hi
    return r.triangular(lo, hi, mode)


def pick_w(r, weights):
    """weights: dict item -> weight"""
    items = list(weights.items()); tot = sum(w for _, w in items)
    x = r.random() * tot
    for k, w in items:
        x -= w
        if x <= 0: return k
    return items[-1][0]


def read_csv(path):
    if not os.path.exists(path): return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def header(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return next(csv.reader(f))


def write_csv(path, rows, cols):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for r in rows: w.writerow({c: ("" if r.get(c) is None else r.get(c)) for c in cols})
    return len(rows)


def fmt(v, dec):
    if v is None: return ""
    if dec == 0: return str(int(round(v)))
    return f"{v:.{dec}f}"
