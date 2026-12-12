import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "foliodelta"
SCRIPT = SKILL / "scripts" / "compare.py"
HEADER = ["order_id", "created_at", "total", "currency"]
STAMP = "2026-05-01T01:00:00+01:00"


class BusinessChecks(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)

    def write(self, name, rows, header=HEADER):
        path = self.work / name
        with path.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(rows)
        return path

    def run_cli(self, left, right, *flags):
        return subprocess.run([sys.executable, str(SCRIPT), str(left), str(right), *flags],
                              cwd=self.work, capture_output=True, encoding="utf-8")

    def result(self, left, right, *flags):
        run = self.run_cli(left, right, "--json", *flags)
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_multiline_shopify_demo_handoff(self):
        left, right = [SKILL / "examples" / n for n in ("before.csv", "after.csv")]
        r = self.result(left, right)
        self.assertEqual((r["scope"], r["left_count"], r["right_count"]), ("unconfirmed", 3, 3))
        self.assertEqual((r["left_minor"], r["right_minor"], r["delta_minor"]), (16975, 12325, -4650))
        self.assertEqual([(d["kind"], d["delta_minor"]) for d in r["changes"]],
                         [("left_only", -6000), ("right_only", 1850), ("changed", -500)])
        self.assertEqual(r["changes"][0]["left"]["line"], 4)
        text = self.run_cli(left, right, "--scope-confirmed")
        self.assertEqual(text.returncode, 0)
        self.assertEqual(r["sample"], "bundled_fictional")
        for phrase in ("Fictional demo", "operator_declared", "-46.50 USD", "DEMO-721", "left line 4", "cannot establish"):
            self.assertIn(phrase, text.stdout)

    def test_deposit_without_balance_column(self):
        pair = [SKILL / "examples" / name for name in ("deposit-nov30.csv", "deposit-dec10.csv")]
        report = self.result(*pair)
        self.assertEqual(report["sample"], "bundled_fictional")
        self.assertEqual(report["delta_minor"], 0)
        self.assertEqual(list(report["review_groups"]), ["payment_changed"])
        change, = report["changes"]
        self.assertEqual(change["order"], "SYN-DEPOSIT-01")
        self.assertEqual(change["payment_changes"], {
            "Financial Status": {"left": "partially_paid", "right": "paid"},
            "Paid at": {"left": "", "right": "2026-12-10T15:15:00+00:00"}})
        for flags in ([], ["--finance-reply"]):
            run = self.run_cli(*pair, *flags)
            self.assertEqual(run.returncode, 0, run.stderr)
            for term in ("partially_paid -> paid", "Paid at: [blank]", "line 2", "CAPTURE or SALE",
                         "neither collection nor bank receipt", "0.00 USD"):
                self.assertIn(term, run.stdout)

    def test_payment_columns_are_independent_and_use_instants(self):
        base = ["Name", "Created at", "Total", "Currency"]
        order = ["A", STAMP, "10", "USD"]
        def export(name, extra, values):
            return self.write(name, [order + values], base + extra)
        a = export("a", ["Paid at"], [STAMP])
        b = export("b", ["Paid at"], ["2026-05-01 00:00:00 +0000"])
        self.assertEqual(self.result(a, b)["changes"], [])
        b = export("b", ["Paid at"], [""])
        self.assertIn("Paid at", self.result(a, b)["changes"][0]["payment_changes"])
        c = export("c", ["Financial Status"], ["paid"])
        self.assertEqual(self.result(a, c)["changes"], [])
        d = export("d", ["Financial Status", "Outstanding Balance"], ["pending", ""])
        self.assertEqual(list(self.result(c, d)["changes"][0]["payment_changes"]), ["Financial Status"])
        b = export("b", ["Paid at"], ["malformed"])
        self.assertIn("right, line 2: Paid at", self.run_cli(a, b).stderr)

    def test_installment_balance_changes_without_status_or_total_change(self):
        header = ["Name", "Created at", "Total", "Currency", "Financial Status", "Paid at"]
        order = ["SYN-DEPOSIT-01", STAMP, "3000", "USD", "partially_paid", ""]
        def snapshot(name, balance):
            return self.write(name, [order + [balance]], header + ["Outstanding Balance"])
        left = snapshot("a.csv", "1500")
        right = snapshot("b.csv", "500.00")
        report = self.result(left, right)
        change, = report["changes"]
        self.assertEqual(change["payment_changes"], {"Outstanding Balance": {"left": "1500.00", "right": "500.00"}})
        self.assertEqual((change["delta_minor"], report["delta_minor"]), (0, 0))
        self.assertEqual(list(report["review_groups"]), ["payment_changed"])
        for flags in ([], ["--finance-reply"]):
            text = self.run_cli(left, right, *flags).stdout
            self.assertIn("Outstanding Balance: 1500.00 -> 500.00", text)
            self.assertIn("neither collection nor bank receipt", text)
        self.assertEqual(self.result(left, snapshot("same", "1500.00"))["changes"], [])
        self.assertEqual(self.result(left, self.write("missing", [order], header))["changes"], [])
        self.assertEqual(self.result(left, snapshot("blank", ""))["changes"], [])
        self.assertEqual(self.result(left, snapshot("zero", "0"))["changes"][0]["payment_changes"]
                         ["Outstanding Balance"]["right"], "0.00")
        self.assertIn("right, line 2", self.run_cli(left, snapshot("bad", "1.001")).stderr)

    def test_timestamp_only_and_offsetting_changes(self):
        left = self.write("a", [(k, STAMP, "10", "EUR") for k in "ABC"])
        right = self.write("b", [("A", STAMP, "11", "EUR"), ("B", STAMP, "9", "EUR"),
                                 ("C", "2026-05-02T00:00:00Z", "10", "EUR")])
        r = self.result(left, right)
        self.assertEqual(r["delta_minor"], 0)
        self.assertEqual([d["delta_minor"] for d in r["changes"]], [100, -100, 0])

    def test_finance_reply_preserves_regenerable_source_citations(self):
        packet = SKILL.parents[1] / "evaluations" / "finance-reply-trial" / "v2" / "packet"
        args = (packet / "morning.csv", packet / "afternoon.csv")
        reply = self.run_cli(*args, "--review-refunds", "--finance-reply")
        self.assertEqual(reply.returncode, 0, reply.stderr)
        # The stored draft is historical evaluation evidence, not a live output snapshot.
        for heading in ("Confirmed from the supplied files:", "Possible causes (not confirmed):",
                        "Evidence needed before closing:"):
            self.assertIn(heading, reply.stdout)
        self.assertNotIn(str(packet), reply.stdout)
        self.assertIn('"morning.csv" line 3 (85.00 GBP', reply.stdout)
        self.assertIn('"afternoon.csv" line 4 (6.00 GBP)', reply.stdout)
        self.assertIn('WAVE-819 order [left "morning.csv" L3]', reply.stdout.splitlines()[-1])
        self.assertIn('WAVE-817 refund [left "morning.csv" L2, right "afternoon.csv" L4]', reply.stdout.splitlines()[-1])
        self.assertIn("Export scope is unconfirmed", reply.stdout)
        self.assertEqual(self.run_cli(*args, "--json", "--finance-reply").returncode, 2)

    def test_finance_reply_caps_examples_preserves_totals_and_labels_demo(self):
        rows = [(str(i), STAMP, str(i), "USD") for i in range(1, 7)]
        left, right = self.write("early.csv", rows), self.write("late.csv", [])
        reply = self.run_cli(left, right, "--finance-reply")
        self.assertEqual(reply.returncode, 0)
        self.assertIn("3 of 6 differing orders", reply.stdout)
        self.assertIn("-21.00 USD", reply.stdout)
        self.assertNotIn("Recorded refund change", reply.stdout)
        demo = self.run_cli(SKILL / "examples/before.csv", SKILL / "examples/after.csv", "--finance-reply")
        self.assertEqual(demo.returncode, 0)
        self.assertIn("Fictional demo orders", demo.stdout)

    def test_finance_reply_accounts_for_orders_not_shown(self):
        left = self.write("left.csv", [(k, STAMP, "10", "USD") for k in "ABCD"])
        right = self.write("right.csv", [(k, STAMP, total, "USD")
                                        for k, total in zip("ABCD", ("15", "14", "13", "8"))])
        for first, second, bridge in (
            (left, right, "Shown orders: +12.00 USD; remaining 1 order: -2.00 USD; net: +10.00 USD."),
            (right, left, "Shown orders: -12.00 USD; remaining 1 order: +2.00 USD; net: -10.00 USD."),
        ):
            with self.subTest(first=first.name):
                reply = self.run_cli(first, second, "--finance-reply")
                self.assertEqual(reply.returncode, 0, reply.stderr)
                self.assertIn(bridge, reply.stdout)
                self.assertNotIn("- D:", reply.stdout)
                self.assertIn("Source references", reply.stdout.splitlines()[-1])

    def test_mxn_uses_two_decimal_places_in_finance_reply(self):
        left = self.write("early.csv", [("A", STAMP, "20.25", "MXN")])
        right = self.write("late.csv", [("A", STAMP, "12.05", "MXN")])
        result = self.result(left, right)
        self.assertEqual((result["currency"], result["precision"], result["delta_minor"]),
                         ("MXN", 2, -820))
        reply = self.run_cli(left, right, "--finance-reply")
        self.assertEqual(reply.returncode, 0, reply.stderr)
        self.assertIn("The file difference is -8.20 MXN", reply.stdout)
        invalid = self.write("invalid.csv", [("A", STAMP, "12.051", "MXN")])
        rejected = self.run_cli(left, invalid, "--finance-reply")
        self.assertEqual(rejected.returncode, 2)
        self.assertIn("exceeds currency precision", rejected.stderr)

    def test_finance_reply_reports_declared_metadata_without_inferring_missing_values(self):
        left = self.write("early.csv", [("X", STAMP, "30", "USD")])
        right = self.write("late.csv", [("X", STAMP, "20", "USD")])
        reply = self.run_cli(left, right, "--finance-reply", "--left-exported-at", "09:00 (zone unknown)",
                             "--right-date-range", "2026-04-01 to 2026-04-30")
        self.assertEqual(reply.returncode, 0, reply.stderr)
        self.assertIn('Left "early.csv" | export snapshot: 09:00 (zone unknown) | export date range: not provided',
                      reply.stdout)
        self.assertIn('Right "late.csv" | export snapshot: not provided | export date range: 2026-04-01 to 2026-04-30',
                      reply.stdout)
        self.assertIn("Open: order differences located; business cause not verified", reply.stdout)
        facts, hypotheses = reply.stdout.split("Possible causes (not confirmed):")
        self.assertIn("-10.00 USD", facts)
        self.assertNotIn("refund", facts)
        self.assertIn("No business cause inferred", hypotheses)
        self.assertIn("transaction ID", hypotheses)
        self.assertIn("Export scope is unconfirmed", hypotheses)
        self.assertEqual(self.run_cli(left, right, "--json", "--left-exported-at", "09:00").returncode, 2)
        invalid = self.run_cli(left, right, "--finance-reply", "--left-exported-at", "09:00\nFake")
        self.assertEqual(invalid.returncode, 2)
        self.assertIn("printable characters on one line", invalid.stderr)

    def test_finance_reply_uses_declared_metric_and_direction_without_deciding_payment(self):
        a = self.write("before.csv", [("X", STAMP, "2499", "USD")])
        b = self.write("after.csv", [("X", STAMP, "3198", "USD")])
        for left, right, metric, expected, not_expected in [
            (a, b, "order-total", "matching successful sale or capture", "refund"),
            (b, a, "order-total", "removed items", "successful refund"),
            (a, b, "net-paid-after-refunds", "check successful collections", "outstanding balance"),
            (b, a, "net-paid-after-refunds", "match any successful refund", "successful sale or capture"),
        ]:
            with self.subTest(metric=metric, check=expected):
                reply = self.run_cli(left, right, "--finance-reply", "--amount-metric", metric)
                self.assertEqual(reply.returncode, 0, reply.stderr)
                self.assertIn("(operator-declared)", reply.stdout)
                self.assertIn(expected, reply.stdout)
                self.assertNotIn(not_expected, reply.stdout)
                self.assertIn("Payment collection not verified by these files", reply.stdout)
                self.assertIn("provider's payout records separately", reply.stdout)
        self.assertEqual(self.run_cli(a, b, "--json", "--amount-metric", "order-total").returncode, 2)
        self.assertEqual(self.run_cli(a, b, "--finance-reply", "--amount-metric", "captured").returncode, 2)

    def test_finance_reply_reproduces_mxn_customer_cases(self):
        edit_before = self.write("before-edit.csv", [("SYN-EDIT-01", STAMP, "2499.00", "MXN")])
        edit_after = self.write("after-edit.csv", [("SYN-EDIT-01", STAMP, "3198.00", "MXN")])
        unchanged = [("#CL-10483", STAMP, "1299.00", "MXN"), ("#CL-10484", STAMP, "1599.00", "MXN")]
        morning = self.write("synthetic-morning.csv", [("#CL-10482", STAMP, "1947.00", "MXN"), *unchanged])
        afternoon = self.write("synthetic-afternoon.csv", [("#CL-10482", STAMP, "1048.00", "MXN"), *unchanged])
        cases = [
            (edit_before, edit_after, "order-total", "699.00", "SYN-EDIT-01", "order total",
             ("2499.00", "3198.00"),
             ("outstanding balance at the export cutoff", "successful sale or capture",
              "an authorization alone does not verify collection", "provider's payout records separately")),
            (morning, afternoon, "net-paid-after-refunds", "-899.00", "#CL-10482", "net paid after refunds",
             ("4845.00", "3946.00"),
             ("match any successful refund or adjustment", "export snapshot: 09:00",
              "export snapshot: 17:00", "export date range: not provided")),
        ]
        for left, right, metric, delta, order, label, totals, evidence in cases:
            with self.subTest(metric=metric):
                flags = ("--left-exported-at", "09:00", "--right-exported-at", "17:00") if left == morning else ()
                reply = self.run_cli(left, right, "--finance-reply", "--amount-metric", metric, *flags)
                self.assertEqual(reply.returncode, 0, reply.stderr)
                self.assertIn(f"The file difference is {delta} MXN", reply.stdout)
                self.assertIn(f"Compared amount: {label} (operator-declared)", reply.stdout)
                self.assertIn("Reconciliation status: Open:", reply.stdout)
                self.assertIn("Payment collection not verified by these files", reply.stdout)
                self.assertIn(f'{order} order [left "{left.name}" L2, right "{right.name}" L2]',
                              reply.stdout.splitlines()[-1])
                for total in totals:
                    self.assertIn(f"totals {total} MXN", reply.stdout)
                for check in evidence:
                    self.assertIn(check, reply.stdout)

    def test_finance_metric_keeps_both_checks_when_amount_changes_offset(self):
        a = self.write("before.csv", [("X", STAMP, "10", "USD"), ("Y", STAMP, "20", "USD")])
        b = self.write("after.csv", [("X", STAMP, "20", "USD"), ("Y", STAMP, "10", "USD")])
        reply = self.run_cli(a, b, "--finance-reply", "--amount-metric", "order-total")
        self.assertEqual(reply.returncode, 0, reply.stderr)
        self.assertIn("The file difference is 0.00 USD", reply.stdout)
        self.assertIn("For a higher order total", reply.stdout)
        self.assertIn("For a lower order total", reply.stdout)

    def test_finance_status_never_closes_on_equal_totals(self):
        left = self.write("early.csv", [("X", STAMP, "30", "USD"), ("Y", STAMP, "20", "USD")])
        offset = self.write("late.csv", [("X", STAMP, "20", "USD"), ("Y", STAMP, "30", "USD")])
        disjoint = self.write("other.csv", [("Z", STAMP, "50", "USD")])
        for right, expected in [(left, "no differences in the fields compared"),
                                (offset, "order differences located"),
                                (disjoint, "export comparability needs review")]:
            with self.subTest(right=right):
                reply = self.run_cli(left, right, "--finance-reply", "--scope-confirmed")
                self.assertEqual(reply.returncode, 0, reply.stderr)
                self.assertIn("Reconciliation status: Open: " + expected, reply.stdout)

    def test_finance_status_checks_recorded_refunds_even_when_order_fields_agree(self):
        header = ["Name", "Created at", "Total", "Currency", "Refunded Amount"]
        a = self.write("a.csv", [("X", STAMP, "5", "USD", "0")], header)
        for amount, expected in [("2", "recorded refund differences located"),
                                 ("", "order fields agree; recorded refund comparison is incomplete")]:
            with self.subTest(amount=amount):
                b = self.write("b.csv", [("X", STAMP, "5", "USD", amount)], header)
                reply = self.run_cli(a, b, "--finance-reply", "--review-refunds")
                self.assertEqual(reply.returncode, 0, reply.stderr)
                self.assertIn("Reconciliation status: Open: " + expected, reply.stdout)

    def test_no_shared_keys_routes_to_export_scope_even_if_totals_and_scope_match(self):
        a = self.write("a", [("#101", STAMP, "25", "USD")])
        b = self.write("b", [("101", STAMP, "25", "USD")])
        r = self.result(a, b, "--scope-confirmed")
        self.assertEqual(r["delta_minor"], 0)
        self.assertEqual(r["key_overlap"], {"shared": 0, "left_only": 1, "right_only": 1})
        self.assertIn("identifier", r["next_check"])
        self.assertIn("store", r["next_check"])
        self.assertEqual(len(r["changes"]), 2)
        text = self.run_cli(a, b)
        self.assertEqual(text.returncode, 0)
        self.assertIn(r["next_check"], text.stdout)

    def test_first_check_uses_source_lines_and_handles_empty_and_identical_inputs(self):
        a, b = [SKILL / "examples" / name for name in ("before.csv", "after.csv")]
        r = self.result(a, b)
        self.assertEqual(r["key_overlap"], {"shared": 2, "left_only": 1, "right_only": 1})
        self.assertIn("DEMO-721", r["next_check"])
        self.assertIn("left line 4", r["next_check"])
        self.assertIn("right", r["next_check"])
        same = self.result(a, a)
        self.assertEqual(same["key_overlap"]["shared"], 3)
        self.assertIn("coverage", same["next_check"])
        empty = self.write("empty", [])
        self.assertIn("left export has no order rows", self.result(empty, b)["next_check"])
        self.assertIn("right export has no order rows", self.result(a, empty)["next_check"])

    def test_refund_only_change_keeps_order_total_report_intact(self):
        paths = [SKILL / "examples" / name for name in ("before.csv", "after.csv")]
        report = self.result(*paths, "--review-refunds")
        refunds = report.pop("recorded_refunds")
        self.assertEqual(report, self.result(*paths))
        self.assertEqual((refunds["comparable"], refunds["one_sided"], refunds["comparable_delta_minor"]), (2, 2, 625))
        self.assertEqual(refunds["changes"], [dict(order="DEMO-722", left_line=5, right_line=4,
                                                    left_minor=0, right_minor=625, delta_minor=625)])
        text = self.run_cli(*paths, "--review-refunds")
        self.assertEqual(text.returncode, 0)
        self.assertIn("DEMO-722 | left line 5: 0.00 USD | right line 4: 6.25 USD", text.stdout)
        self.assertIn("one-sided excluded: 2", text.stdout)

    def test_refund_blank_is_unknown_and_empty_overlap_has_no_delta(self):
        header = ["Name", "Created at", "Total", "Currency", "Refunded Amount"]
        a = self.write("a", [("X", STAMP, "5", "KWD", "")], header)
        b = self.write("b", [("X", STAMP, "5", "KWD", "0.125")], header)
        refunds = self.result(a, b, "--review-refunds")["recorded_refunds"]
        self.assertIsNone(refunds["comparable_delta_minor"])
        self.assertEqual(refunds["missing_values"], [dict(order="X", left_line=2, right_line=2,
                                                         left_minor=None, right_minor=125)])
        empty = self.write("empty", [], header)
        excluded = self.result(b, empty, "--review-refunds")["recorded_refunds"]
        self.assertEqual((excluded["one_sided"], excluded["comparable_delta_minor"]), (1, None))
        self.assertEqual(self.result(b, b, "--review-refunds")["recorded_refunds"]["comparable_delta_minor"], 0)

    def test_refund_mode_rejects_missing_column_bad_precision_and_ambiguous_item(self):
        base = ["Name", "Created at", "Total", "Currency", "Lineitem name"]
        order = ["X", STAMP, "5", "USD", "Item"]
        for header, rows, line in [
            (base, [order], 1),
            (base + ["Refunded Amount"], [order + ["0.001"]], 2),
            (base + ["Refunded Amount"], [order + ["0.00"], ["X", "", "", "", "Item 2", "1.00"]], 3),
        ]:
            with self.subTest(line=line):
                a = self.write("a", rows, header)
                run = self.run_cli(a, a, "--review-refunds", "--json")
                self.assertEqual((run.returncode, run.stdout), (2, ""))
                self.assertIn(f"left, line {line}", run.stderr)
                self.assertEqual(self.run_cli(a, a).returncode, 0)

    def test_timezone_and_physical_lines_with_unused_private_columns(self):
        left = self.write("a", [("A", STAMP, "1", "EUR", "example\nprivate value"),
                                ("B", STAMP, "2", "EUR", "secret field")], HEADER + ["customer note"])
        right = self.write("b", [("A", "2026-05-01T00:00:00Z", "1.00", "EUR")])
        r = self.result(left, right)
        self.assertEqual(len(r["changes"]), 1)
        self.assertEqual(r["changes"][0]["left"]["line"], 4)
        self.assertNotIn("private", json.dumps(r))
        self.assertNotIn("secret", json.dumps(r))

    def test_empty_one_side_and_currency_precision(self):
        empty = self.write("empty", [])
        for unit, value, expected in [("JPY", "31.00", 31), ("KWD", "4.321", 4321), ("USD", "-0.01", -1)]:
            with self.subTest(unit=unit):
                right = self.write("b", [("X", STAMP, value, unit)])
                self.assertEqual(self.result(empty, right)["delta_minor"], expected)
        self.assertEqual(self.run_cli(empty, empty).returncode, 2)

    def test_reject_invalid_rows_without_echoing_raw_cells(self):
        valid = self.write("a", [("X", STAMP, "1", "USD")])
        for rows in [
            [("X", STAMP, "1", "USD"), ("X", STAMP, "1", "USD")],
            [("X", STAMP, "1", "USD"), ("Y", STAMP, "1", "EUR")],
            [("X", STAMP, "1", "EUR")], [("X", STAMP, "1.001", "USD")],
            [("X", STAMP, "9", "XYZ")], [("X", STAMP, "private-amount", "USD")],
            [("X", "2026-05-01", "2", "USD")], [("", STAMP, "1", "USD")],
        ]:
            with self.subTest(rows=rows):
                run = self.run_cli(valid, self.write("b", rows), "--json")
                self.assertEqual((run.returncode, run.stdout), (2, ""))
                self.assertNotIn("private-amount", run.stderr)

    def test_reject_ambiguous_item_continuation(self):
        header = ["Name", "Created at", "Total", "Currency", "Lineitem name"]
        left = self.write("a", [("A", STAMP, "2", "USD", "demo"), ("B", "", "", "", "demo")], header)
        run = self.run_cli(left, left)
        self.assertEqual(run.returncode, 2)
        self.assertIn("left, line 3", run.stderr)

    def test_large_export_keeps_small_discrepancy_traceable(self):
        rows = [(str(i), STAMP, "1.99", "USD") for i in range(10000)]
        left = self.write("a", rows)
        rows[-1] = ("9999", STAMP, "2.00", "USD")
        r = self.result(left, self.write("b", reversed(rows)))
        self.assertEqual((r["delta_minor"], len(r["changes"])), (1, 1))
        self.assertEqual((r["changes"][0]["left"]["line"], r["changes"][0]["right"]["line"]), (10001, 2))

    def test_short_handoff_keeps_full_evidence_available(self):
        left = self.write("a", [])
        right = self.write("b", [(f"O{i:02}", STAMP, str(i), "USD") for i in range(1, 13)])
        summary = self.run_cli(left, right)
        self.assertEqual(summary.returncode, 0)
        self.assertIn("top 10", summary.stdout)
        self.assertIn("O12 |", summary.stdout)
        self.assertNotIn("O01 |", summary.stdout)
        r = self.result(left, right)
        self.assertEqual((len(r["changes"]), r["delta_minor"]), (12, 7800))

    def test_merchant_review_groups_include_offsets_and_rows_below_display_limit(self):
        left_rows = [(str(i), STAMP, "10", "USD") for i in range(12)]
        right_rows = [(str(i), STAMP, "11" if i < 5 else "9", "USD") for i in range(10)]
        right_rows += [("10", "2026-05-02T00:00:00Z", "10", "USD"), ("new", STAMP, "10", "USD")]
        left, right = self.write("a", left_rows), self.write("b", right_rows)
        r = self.result(left, right)
        self.assertEqual(r["delta_minor"], 0)
        observed = {k: (g["count"], g["increase_minor"], g["decrease_minor"])
                    for k, g in r["review_groups"].items()}
        self.assertEqual(observed, {"amount_changed": (10, 500, -500), "time_only": (1, 0, 0),
                                    "left_only": (1, 0, -1000), "right_only": (1, 1000, 0)})
        self.assertEqual(sum(g["count"] for g in r["review_groups"].values()), len(r["changes"]))
        text = self.run_cli(left, right)
        self.assertEqual(text.returncode, 0)
        self.assertIn("Time only | 1 order |", text.stdout)
        self.assertIn("Reporting operations", text.stdout)
        self.assertIn("successful refund transactions", text.stdout)
        self.assertEqual(self.result(left, left)["review_groups"], {})
