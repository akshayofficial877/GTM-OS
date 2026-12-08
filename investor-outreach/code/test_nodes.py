import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from already_processed import is_new, slug_of
from prepare_sheet_row import build_row, COLUMNS
from not_in_sheet import not_in_sheet
from route_reply import route
from fit_gate import gate, QUALIFYING_FITS
import prepare_sheet_row
import render
import run_size

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Nodes(unittest.TestCase):
    def test_slug(self):
        self.assertEqual(slug_of("https://www.linkedin.com/in/Jane-Doe/"), "jane-doe")
        self.assertEqual(slug_of("https://linkedin.com/in/jane-doe?utm=x"), "jane-doe")
        self.assertEqual(slug_of("not a url"), "")

    def test_is_new(self):
        url = "https://linkedin.com/in/jane-doe"
        self.assertTrue(is_new(url, None, known=set()))
        self.assertFalse(is_new(url, None, known={"jane-doe"}))
        self.assertFalse(is_new(url, [{"url": "https://linkedin.com/in/jane-doe"}], known=set()))
        self.assertFalse(is_new("", None, known=set()))

    def test_row(self):
        d = {"best_email": "jane@fund.example.com", "work_email": "jane@fund.example.com",
             "fit": "Strong", "full_name": "Jane Doe", "opener": "Your May post on clinics.",
             "signal": "None found"}
        r = build_row(d.get)
        self.assertTrue(r["qualifies"])
        self.assertEqual((r["email_type"], r["first_name"], r["status"]), ("Work", "Jane", "Needs review"))
        self.assertEqual(r["signal"], "")
        self.assertEqual(len(r["row"]), len(COLUMNS))
        self.assertEqual(r["row"][3], "jane@fund.example.com")  # column D
        self.assertFalse(build_row(dict(d, fit="Poor").get)["qualifies"])
        self.assertFalse(build_row(dict(d, opener="").get)["qualifies"])
        self.assertFalse(build_row({"fit": "Strong"}.get)["qualifies"])

    def test_outcome_and_seen_row(self):
        base = {"best_email": "a@example.com", "fit": "Strong", "opener": "Hi.",
                "linkedin": "https://linkedin.com/in/a", "full_name": "A B"}
        self.assertEqual(build_row(base.get)["outcome"], "Qualified")
        self.assertEqual(build_row(dict(base, best_email="").get)["outcome"], "No email")
        self.assertEqual(build_row(dict(base, fit="Poor").get)["outcome"], "Poor fit")
        self.assertEqual(build_row(dict(base, opener="").get)["outcome"], "No opener")
        self.assertEqual(build_row(base.get)["seen_row"], ["https://linkedin.com/in/a", "A B", "Strong", "Qualified"])

    def test_seen_tab_lookup_counts_as_seen(self):
        seen_tab_result = [{"LinkedIn": "https://www.linkedin.com/in/Jane-Doe", "Outcome": "Poor fit"}]
        self.assertFalse(is_new("https://linkedin.com/in/jane-doe/", seen_tab_result, known=set()))

    def test_columns_match_schema(self):
        header = (ROOT / "config" / "sheet-schema.csv").read_text().strip().split(",")
        self.assertEqual(header[3], "Email")
        self.assertEqual(len(COLUMNS), header.index("Subject"))

    def test_not_in_sheet(self):
        self.assertTrue(not_in_sheet("a@example.com", []))
        self.assertFalse(not_in_sheet("A@example.com", [{"Email": "a@example.com"}]))
        self.assertFalse(not_in_sheet("", []))


class ReplyRouting(unittest.TestCase):
    def test_positive_high_writes_crm(self):
        r = route("Positive", "High")
        self.assertEqual((r["write_crm"], r["new_status"], r["needs_human"]), (True, "Interested", False))

    def test_positive_never_written_twice(self):
        self.assertFalse(route("Positive", "High", "2026-12-08 09:00")["write_crm"])

    def test_negative_never_writes(self):
        for c in ("High", "Low"):
            r = route("Negative", c)
            self.assertEqual((r["write_crm"], r["new_status"]), (False, "Not interested"))

    def test_unsure_or_other_goes_to_human(self):
        for t, c in (("Positive", "Low"), ("Neutral", "High"), ("Out of office", "High"), ("", "")):
            r = route(t, c)
            self.assertEqual((r["write_crm"], r["new_status"], r["needs_human"]), (False, "Replied", True))


class ReplyRoutingOOO(unittest.TestCase):
    def test_out_of_office_resumes_sequence(self):
        r = route("Out of office", "High", "", "Sent 1")
        self.assertEqual((r["write_crm"], r["new_status"], r["needs_human"]), (False, "Sent 1", False))

    def test_out_of_office_without_previous_goes_to_human(self):
        self.assertTrue(route("Out of office", "High")["needs_human"])


class ReplyRoutingLater(unittest.TestCase):
    def test_not_now_goes_to_later_without_crm(self):
        r = route("Not now", "High", "", "Sent 2")
        self.assertEqual((r["write_crm"], r["new_status"], r["needs_human"]), (False, "Later", False))

    def test_not_now_syncs_once_when_enabled(self):
        self.assertTrue(route("Not now", "High", "", "Sent 2", sync_later=True)["write_crm"])
        self.assertFalse(route("Not now", "High", "2026-01-01", "Sent 2", sync_later=True)["write_crm"])

    def test_negative_never_writes_even_with_sync_later(self):
        self.assertFalse(route("Negative", "High", "", "Sent 1", sync_later=True)["write_crm"])


class FitGate(unittest.TestCase):
    def test_strong_and_possible_pass(self):
        for f in ("Strong", "Possible", " Strong "):
            self.assertTrue(gate(f)["passes"])

    def test_poor_or_blank_stops_with_seen_row(self):
        r = gate("Poor", "https://linkedin.com/in/a", "A B")
        self.assertEqual((r["passes"], r["outcome"]), (False, "Poor fit"))
        self.assertEqual(r["seen_row"], ["https://linkedin.com/in/a", "A B", "Poor", "Poor fit"])
        self.assertFalse(gate("")["passes"])
        self.assertFalse(gate("strong")["passes"])  # exact labels only: fail closed

    def test_same_rubric_as_late_gate(self):
        self.assertEqual(QUALIFYING_FITS, prepare_sheet_row.QUALIFYING_FITS)


class EmailCheck(unittest.TestCase):
    base = {"best_email": "a@example.com", "fit": "Strong", "opener": "Hi.", "full_name": "A B"}

    def test_invalid_never_qualifies(self):
        r = build_row(dict(self.base, email_check="invalid").get)
        self.assertEqual((r["qualifies"], r["outcome"], r["email"]), (False, "Invalid email", ""))

    def test_catch_all_and_unknown_qualify_but_are_flagged(self):
        self.assertEqual(build_row(dict(self.base, email_check="catch-all").get)["email_check"], "catch-all")
        self.assertEqual(build_row(self.base.get)["email_check"], "unknown")
        self.assertTrue(build_row(dict(self.base, email_check="catch-all").get)["qualifies"])


class Render(unittest.TestCase):
    def test_example_renders_clean(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(render.main(["--example", "--out", d]), 0)
            email = (pathlib.Path(d) / "templates.md").read_text(encoding="utf-8")
            self.assertIn("{first}", email)
            self.assertIn("{opener}", email)
            self.assertEqual(render.leftovers(email), [])

    def test_first_sentence(self):
        self.assertEqual(render.first_sentence("I'm building X. We do Y."), "I'm building X")


class RunSize(unittest.TestCase):
    S = run_size.DEFAULTS

    def test_first_run_is_10(self):
        self.assertEqual(run_size.plan_run("paid", 40, first_run=True, settings=self.S)["limit"], 10)
        self.assertEqual(run_size.plan_run("free", first_run=True, settings=self.S)["limit"], 10)

    def test_free_capped_at_20(self):
        self.assertEqual(run_size.plan_run("free", 35, settings=self.S)["limit"], 20)
        self.assertEqual(run_size.plan_run("free", settings=self.S)["limit"], 20)
        self.assertEqual(run_size.plan_run("free", 12, settings=self.S)["limit"], 12)

    def test_paid_must_ask(self):
        self.assertTrue(run_size.plan_run("paid", settings=self.S)["needs_answer"])

    def test_paid_fits_balance_and_search_cap(self):
        self.assertEqual(run_size.plan_run("paid", 80, settings=self.S)["limit"], 50)
        r = run_size.plan_run("paid", 40, balance=300, settings=self.S)   # 255 usable / 11 = 23
        self.assertEqual((r["limit"], r["estimated_credits"]), (23, 253))
        self.assertEqual(run_size.plan_run("paid", 5, balance=5, settings=self.S)["limit"], 0)


if __name__ == "__main__":
    unittest.main()
