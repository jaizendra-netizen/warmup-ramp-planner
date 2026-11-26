# warmup-ramp-planner

Email warmup means gradually increasing how much a new mailbox or domain sends, so mailbox providers can build a sending
reputation before larger campaigns begin. This tool does two small jobs for that: it prints a **ramp schedule** (start low,
raise step by step, skip weekends) and it **checks each day's log** (sends, bounces, complaints) against limits you set, so you
only raise volume when yesterday looked healthy. Python 3.8+, standard library only.

```bash
python -m warmup_ramp plan --start 5 --step 5 --target 30 --start-date 2026-01-05
python -m warmup_ramp check log.csv --max-bounce-rate 0.02 --max-complaint-rate 0.001
```

`log.csv` needs the columns `date,sent,bounces,complaints` (a `replies` column is allowed). `check` exits with 1 when any day is
a `hold`. The numbers above are examples only: choose start, step, target and limits for your own provider and domain. The tool
does not ship a "safe" number.

Before day 1 the domain should already have SPF, DKIM and DMARC. Warmup prepares reputation; it cannot fix poor targeting, so a
warmed mailbox that sends to unverified lists still loses reputation.

## Test

```bash
python -m unittest discover -s tests
```

## Source of the rules

Definition and guidance: [Email Warmup in the OneGTMLab GTM glossary](https://www.onegtmlab.dev/glossary/email-warmup).
MIT licensed.
