"""Warmup ramp: start low, raise volume step by step, watch bounces, complaints and replies."""
import csv
from datetime import date, timedelta

PREREQUISITES = ["SPF", "DKIM", "DMARC"]  # set up on the domain before warmup begins


def plan(start, step, target, days_per_step=1, start_date=None, skip_weekends=True):
    """Daily send volume per sending day, rising by `step` every `days_per_step` sending days until `target`."""
    for name, v in (("start", start), ("step", step), ("target", target), ("days_per_step", days_per_step)):
        if not isinstance(v, int) or v < 1:
            raise ValueError("%s must be a positive integer" % name)
    if start > target:
        raise ValueError("start cannot be above target")
    d = start_date or date.today()
    rows, vol, sent_days = [], start, 0
    while True:
        if skip_weekends and d.weekday() >= 5:
            d += timedelta(days=1)
            continue
        rows.append({"day": len(rows) + 1, "date": d.isoformat(), "send_limit": vol})
        if vol >= target:
            break
        sent_days += 1
        if sent_days % days_per_step == 0:
            vol = min(target, vol + step)
        d += timedelta(days=1)
    return rows


def check(log_rows, max_bounce_rate, max_complaint_rate):
    """Read a daily log (sent, bounces, complaints, replies) and say whether it is safe to raise volume.

    Returns one verdict per row: 'raise' when bounce and complaint rates are within the limits you set,
    'hold' when either is above its limit. Limits are yours to set: this tool does not know your provider.
    """
    out = []
    for r in log_rows:
        sent = int(r["sent"])
        if sent < 1:
            out.append({**r, "bounce_rate": 0.0, "complaint_rate": 0.0, "verdict": "hold", "reason": "nothing sent"})
            continue
        b = int(r["bounces"]) / sent
        c = int(r["complaints"]) / sent
        reasons = []
        if b > max_bounce_rate:
            reasons.append("bounce rate %.2f%% above %.2f%%" % (b * 100, max_bounce_rate * 100))
        if c > max_complaint_rate:
            reasons.append("complaint rate %.2f%% above %.2f%%" % (c * 100, max_complaint_rate * 100))
        out.append({**r, "bounce_rate": round(b, 4), "complaint_rate": round(c, 4),
                    "verdict": "hold" if reasons else "raise", "reason": "; ".join(reasons)})
    return out


def read_log(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    need = {"date", "sent", "bounces", "complaints"}
    if not rows or not need.issubset(rows[0].keys()):
        raise ValueError("log needs columns: date, sent, bounces, complaints (replies optional)")
    return rows
