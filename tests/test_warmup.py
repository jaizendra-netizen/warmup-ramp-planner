import unittest, tempfile, os
from datetime import date
from warmup_ramp import core, cli


class T(unittest.TestCase):
    def test_plan_reaches_target(self):
        rows = core.plan(2, 2, 6, start_date=date(2026, 1, 5))
        self.assertEqual([r["send_limit"] for r in rows], [2, 4, 6])

    def test_plan_days_per_step(self):
        rows = core.plan(5, 5, 10, days_per_step=2, start_date=date(2026, 1, 5))
        self.assertEqual([r["send_limit"] for r in rows], [5, 5, 10])

    def test_weekends_skipped(self):
        rows = core.plan(1, 1, 3, start_date=date(2026, 1, 9))  # Friday
        self.assertEqual([r["date"] for r in rows], ["2026-01-09", "2026-01-12", "2026-01-13"])

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            core.plan(10, 1, 5)

    def test_check_hold_and_raise(self):
        log = [{"date": "d1", "sent": "100", "bounces": "1", "complaints": "0"},
               {"date": "d2", "sent": "100", "bounces": "5", "complaints": "0"},
               {"date": "d3", "sent": "1000", "bounces": "0", "complaints": "3"}]
        v = core.check(log, 0.02, 0.001)
        self.assertEqual([x["verdict"] for x in v], ["raise", "hold", "hold"])

    def test_cli_check_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "log.csv")
            open(p, "w").write("date,sent,bounces,complaints\n2026-01-05,100,10,0\n")
            self.assertEqual(cli.main(["check", p, "--max-bounce-rate", "0.02", "--max-complaint-rate", "0.001"]), 1)


if __name__ == "__main__":
    unittest.main()
