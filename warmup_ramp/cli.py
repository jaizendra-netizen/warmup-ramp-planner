import argparse, csv, json, sys
from datetime import date
from . import core


def main(argv=None):
    p = argparse.ArgumentParser(prog="warmup-ramp", description="Plan an email warmup ramp and check daily results.")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("plan", help="print a ramp schedule")
    a.add_argument("--start", type=int, required=True, help="first-day sends per mailbox")
    a.add_argument("--step", type=int, required=True, help="sends added at each step")
    a.add_argument("--target", type=int, required=True, help="daily volume to reach")
    a.add_argument("--days-per-step", type=int, default=1)
    a.add_argument("--start-date", type=date.fromisoformat, default=None)
    a.add_argument("--weekends", action="store_true", help="include weekends")
    a.add_argument("--json", action="store_true")
    c = sub.add_parser("check", help="check a daily log before raising volume")
    c.add_argument("log", help="CSV with date,sent,bounces,complaints[,replies]")
    c.add_argument("--max-bounce-rate", type=float, required=True, help="e.g. 0.02 for 2%%")
    c.add_argument("--max-complaint-rate", type=float, required=True, help="e.g. 0.001 for 0.1%%")
    c.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    try:
        if args.cmd == "plan":
            rows = core.plan(args.start, args.step, args.target, args.days_per_step, args.start_date, not args.weekends)
            if args.json:
                print(json.dumps(rows, indent=2))
            else:
                print("Before day 1, SPF, DKIM and DMARC must be set on the domain.")
                for r in rows:
                    print("day %2d  %s  %d" % (r["day"], r["date"], r["send_limit"]))
        else:
            res = core.check(core.read_log(args.log), args.max_bounce_rate, args.max_complaint_rate)
            if args.json:
                print(json.dumps(res, indent=2))
            else:
                for r in res:
                    print("%s  %-5s %s" % (r["date"], r["verdict"], r["reason"]))
            return 1 if any(r["verdict"] == "hold" for r in res) else 0
    except (ValueError, OSError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
