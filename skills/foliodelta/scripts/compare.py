"""Local evidence for a same-store order export discrepancy. Python 3.10+."""
import argparse
import csv
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


NORMAL = ("order_id", "created_at", "total", "currency")
SHOPIFY = ("Name", "Created at", "Total", "Currency")
PAYMENT_FIELDS = ("Financial Status", "Paid at", "Outstanding Balance")
PAYMENT_CHECK = ("Check successful CAPTURE or SALE transactions for this order by amount, currency and cutoff. "
                 "Payment fields alone verify neither collection nor bank receipt. Match the full payout to a bank credit separately.")
# Supported settlement currencies and their minor-unit precision.
PRECISION = {"USD": 2, "EUR": 2, "GBP": 2, "MXN": 2, "CAD": 2, "AUD": 2, "NZD": 2,
             "CHF": 2, "SGD": 2, "HKD": 2, "CNY": 2, "JPY": 0, "KWD": 3}


class InputIssue(ValueError):
    pass


REVIEW_STEPS = {
    "left_only": ("Order operations", "Find the order in the source store and check the right export's filters and cutoff."),
    "right_only": ("Order operations", "Find the order in the source store and check the left export's filters and cutoff."),
    "amount_changed": ("Payments or order operations", "Compare the order edit history and successful refund transactions by order, amount and currency."),
    "time_only": ("Reporting operations", "Compare the source creation timestamp, timezone and reporting cutoff."),
    "payment_changed": ("Payments", PAYMENT_CHECK),
}


def minor_units(value, unit, location, field):
    if not re.fullmatch(r"-?[0-9]{1,15}(?:\.[0-9]{1,6})?", value):
        raise InputIssue(f"{location}: invalid decimal {field}")
    whole, _, fraction = value.lstrip("-").partition(".")
    scale = PRECISION[unit]
    if fraction[scale:].strip("0"):
        raise InputIssue(f"{location}: {field} exceeds currency precision")
    minor = int(whole + fraction[:scale].ljust(scale, "0"))
    return -minor if value.startswith("-") else minor


def format_amount(minor, scale):
    whole, fraction = divmod(abs(minor), 10**scale)
    decimal = f".{fraction:0{scale}d}" if scale else ""
    return f"{'-' if minor < 0 else ''}{whole}{decimal}"


def utc_timestamp(stamp, location, field):
    try:
        iso = re.sub(r" ?([+-][0-9]{2}):?([0-9]{2})$", r"\1:\2", stamp.replace("Z", "+00:00"))
        moment = datetime.fromisoformat(iso)
        if moment.utcoffset() is None:
            raise ValueError()
        return moment.astimezone(timezone.utc).isoformat()
    except (ValueError, OverflowError):
        raise InputIssue(f"{location}: {field} requires a valid UTC offset") from None


def read_orders(path, side, review_refunds=False):
    row = 1

    def fail(message):
        raise InputIssue(f"{side}, line {row}: {message}")

    orders = {}
    previous = None
    currency = None
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            header = next(reader, [])
            if len(header) != len(set(header)):
                fail("duplicate headers")
            schemas = [s for s in (NORMAL, SHOPIFY) if set(s) <= set(header)]
            if len(schemas) != 1:
                fail("expected Shopify order headers or order_id,created_at,total,currency")
            schema = schemas[0]
            refund_index = None
            if review_refunds:
                if schema != SHOPIFY or "Refunded Amount" not in header:
                    fail("refund review requires a native Shopify order CSV with Refunded Amount")
                refund_index = header.index("Refunded Amount")
            indexes = [header.index(k) for k in schema]
            payment_indexes = {k: header.index(k) for k in PAYMENT_FIELDS if schema == SHOPIFY and k in header}
            item_index = header.index("Lineitem name") if schema == SHOPIFY and "Lineitem name" in header else None
            while True:
                row = reader.line_num + 1
                cells = next(reader, None)
                if cells is None:
                    break
                if not cells:
                    continue
                if len(cells) != len(header):
                    fail("column count differs from header")
                key, stamp, amount, unit = [cells[i].strip() for i in indexes]
                refund = cells[refund_index].strip() if refund_index is not None else ""
                if not key or len(key) > 160 or not key.isprintable():
                    fail("invalid order identifier")
                if item_index is not None and cells[item_index].strip() and key == previous and not any((stamp, amount, unit)):
                    if refund:
                        fail("refund amount on an item continuation; verify the order summary")
                    continue
                if key in orders:
                    fail("repeated order summary or ambiguous item row; check the original export")
                if unit not in PRECISION or (currency and unit != currency):
                    fail("unsupported or mixed currency")
                location = f"{side}, line {row}"
                minor = minor_units(amount, unit, location, "total")
                refund_minor = minor_units(refund, unit, location, "refunded amount") if refund else None
                utc = utc_timestamp(stamp, location, "creation timestamp")
                payment = {k: cells[i].strip() for k, i in payment_indexes.items()}
                orders[key] = (row, minor, utc, refund_minor, payment)
                previous, currency = key, unit
    except (UnicodeError, csv.Error):
        fail("invalid UTF-8 or CSV encoding/quoting")
    except OSError:
        fail("cannot read file")
    return orders, currency


def refund_review(left, right):
    changes, blanks = [], []
    matched = left.keys() & right.keys()
    for key in sorted(matched):
        a, b = left[key], right[key]
        before, after = a[3], b[3]
        entry = dict(order=key, left_line=a[0], right_line=b[0], left_minor=before, right_minor=after)
        if before is None or after is None:
            blanks.append(entry)
        elif before != after:
            changes.append(dict(**entry, delta_minor=after-before))
    changes.sort(key=lambda item: -abs(item["delta_minor"]))
    comparable = len(matched) - len(blanks)
    return dict(comparable=comparable, one_sided=len(left)+len(right)-2*len(matched),
                missing_values=blanks, changes=changes,
                comparable_delta_minor=sum(item["delta_minor"] for item in changes) if comparable else None,
                limit="Recorded amounts on comparable orders only. Confirm transfer status and date with payment transactions.")


def review_category(change):
    if change["kind"] != "changed":
        return change["kind"]
    if change["delta_minor"]:
        return "amount_changed"
    return "payment_changed" if change.get("payment_changes") else "time_only"


def first_order_check(left, right, shared, changes):
    if not left or not right:
        empty_side = "left" if not left else "right"
        return f"The {empty_side} export has no order rows. Check its window and status filters in the store."
    if not shared:
        return ("No order keys match. Verify the store, export windows and identifier format "
                "on both files before investigating individual orders.")
    if not changes:
        return "The compared order keys, totals and creation times agree. Verify export coverage before closing the review."
    first = changes[0]
    lines = " and ".join(f"{side} line {first[side]['line']}" for side in ("left", "right") if first[side])
    category = review_category(first)
    return f"Start with {first['order']} ({lines}). {REVIEW_STEPS[category][1]}"


def compare(left_path, right_path, confirmed=False, review_refunds=False):
    left, lu = read_orders(left_path, "left", review_refunds)
    right, ru = read_orders(right_path, "right", review_refunds)
    if lu and ru and lu != ru:
        raise InputIssue("currency differs between exports; compare one currency at a time")
    if not (lu or ru):
        raise InputIssue("both exports are empty; currency unknown")
    changes = []
    for key in left.keys() | right.keys():
        a, b = left.get(key), right.get(key)
        payment_changes = {}
        for field in PAYMENT_FIELDS:
            if not a or not b or field not in a[4] or field not in b[4]:
                continue
            if field == "Outstanding Balance" and (not a[4][field] or not b[4][field]):
                continue
            values = {}
            for side, record in (("left", a), ("right", b)):
                value = record[4][field]
                if value and field == "Paid at":
                    value = utc_timestamp(value, f"{side}, line {record[0]}", field)
                if field == "Outstanding Balance":
                    balance = minor_units(value, lu, f"{side}, line {record[0]}", field)
                    value = format_amount(balance, PRECISION[lu])
                if value and (not value.isprintable() or len(value) > 80):
                    raise InputIssue(f"{side}, line {record[0]}: invalid {field}")
                values[side] = value
            if values["left"] != values["right"]:
                payment_changes[field] = values
        if a and b and a[1:3] == b[1:3] and not payment_changes:
            continue
        delta = (b[1] if b else 0) - (a[1] if a else 0)
        def evidence(record):
            return dict(line=record[0], minor=record[1], utc=record[2]) if record else None
        changes.append(dict(order=key, kind="changed" if a and b else "left_only" if a else "right_only",
                            left=evidence(a), right=evidence(b), delta_minor=delta))
        if payment_changes:
            changes[-1]["payment_changes"] = payment_changes
    changes.sort(key=lambda change: (-abs(change["delta_minor"]), change["order"]))
    groups = {}
    for change in changes:
        category = review_category(change)
        delta = change["delta_minor"]
        role, check = REVIEW_STEPS[category]
        group = groups.setdefault(category, dict(count=0, increase_minor=0, decrease_minor=0,
                                                  suggested_role=role, next_check=check))
        group["count"] += 1
        group["increase_minor"] += max(0, delta)
        group["decrease_minor"] += min(0, delta)
    left_total = sum(record[1] for record in left.values())
    right_total = sum(record[1] for record in right.values())
    shared = len(left.keys() & right.keys())
    report = dict(schema="foliodelta/1", scope="operator_declared" if confirmed else "unconfirmed",
                currency=lu or ru, precision=PRECISION[lu or ru], left_count=len(left), right_count=len(right),
                left_minor=left_total, right_minor=right_total, delta_minor=right_total-left_total,
                key_overlap=dict(shared=shared, left_only=len(left)-shared, right_only=len(right)-shared),
                changes=changes, review_groups=groups, next_check=first_order_check(left, right, shared, changes),
                limit="File differences alone cannot establish missing sales, refunds, profit or cause.")
    if review_refunds:
        report["recorded_refunds"] = refund_review(left, right)
    if any("payment_changes" in change for change in changes):
        report["payment_check"] = PAYMENT_CHECK
    return report


def reconciliation_status(report):
    if not report["key_overlap"]["shared"]:
        return "Open: export comparability needs review (no shared order keys)."
    if report["changes"]:
        return "Open: order differences located; business cause not verified."
    refunds = report.get("recorded_refunds")
    if refunds and refunds["changes"]:
        return "Open: recorded refund differences located; payment transfer not verified."
    if refunds and refunds["missing_values"]:
        return "Open: order fields agree; recorded refund comparison is incomplete."
    return "Open: no differences in the fields compared; export coverage not independently verified."


def metadata_label(value):
    value = value.strip()
    if not value or len(value) > 120 or not value.isprintable():
        raise argparse.ArgumentTypeError("use 1 to 120 printable characters on one line")
    return value


AMOUNT_METRICS = {
    "order-total": "order total",
    "net-paid-after-refunds": "net paid after refunds",
}
AMOUNT_CHECKS = {
    ("order-total", True): (
        "An order edit may explain the increase.",
        "For a higher order total, check the order edit history and outstanding balance at the export cutoff. "
        "Look for a matching successful sale or capture; an authorization alone does not verify collection."),
    ("order-total", False): (
        "An order edit or adjustment may explain the decrease.",
        "For a lower order total, check edits, removed items, discounts and adjustments in the order history."),
    ("net-paid-after-refunds", True): (
        "A collection or a timing adjustment may explain the increase in net paid.",
        "For higher net paid, check successful collections and the export cutoff against the provider records."),
    ("net-paid-after-refunds", False): (
        "A refund or adjustment may explain the decrease in net paid.",
        "For lower net paid, check the order timeline and match any successful refund or adjustment to the provider record."),
}


def print_payment_changes(change):
    for field, values in change.get("payment_changes", {}).items():
        print(f"  {field}: {values['left'] or '[blank]'} -> {values['right'] or '[blank]'}")


def finance_reply(report, files, money, metadata, amount_metric):
    left, right = [json.dumps(name, ensure_ascii=not name.isprintable()) for name in files]
    references = []
    print("Reconciliation status:", reconciliation_status(report))
    print("Compared amount:", AMOUNT_METRICS[amount_metric] + " (operator-declared)" if amount_metric
          else "source amount (metric not confirmed)")
    for index, (side, name) in enumerate((("Left", left), ("Right", right))):
        exported_at, date_range = metadata[index]
        print(f"{side} {name} | export snapshot: {exported_at or 'not provided'} | "
              f"export date range: {date_range or 'not provided'}")
    print("Confirmed from the supplied files:")
    print(f"Finance, the left file {left} totals {money(report['left_minor'])}; "
          f"the right file {right} totals {money(report['right_minor'])}. "
          f"The file difference is {money(report['delta_minor'])} (right minus left).")
    changes = report["changes"]
    shown = changes[:3]
    if shown:
        print(f"Order evidence ({len(shown)} of {len(changes)} differing orders, largest absolute change first):")
    for item in shown:
        citations = []
        locations = []
        for side, name in (("left", left), ("right", right)):
            source = item[side]
            citation = f"{side} {name}"
            if source:
                citation += f" line {source['line']} ({money(source['minor'])}, {source['utc']})"
                locations.append(f"{side} {name} L{source['line']}")
            else:
                citation += " has no matching order key"
            citations.append(citation)
        print(f"- {item['order']}: {money(item['delta_minor'])}; " + "; ".join(citations) + ".")
        print_payment_changes(item)
        if not references:
            references.append(f"{item['order']} order [{', '.join(locations)}]")
    remaining_count = len(changes) - len(shown)
    if remaining_count:
        shown_delta = sum(item["delta_minor"] for item in shown)
        net_delta = report["delta_minor"]

        def signed_money(minor):
            return ("+" if minor > 0 else "") + money(minor)

        label = "order" if remaining_count == 1 else "orders"
        print(f"Shown orders: {signed_money(shown_delta)}; "
              f"remaining {remaining_count} {label}: {signed_money(net_delta - shown_delta)}; "
              f"net: {signed_money(net_delta)}.")
    refunds = report.get("recorded_refunds")
    if refunds is not None:
        delta = refunds["comparable_delta_minor"]
        print(f"Recorded refund change: {money(delta) if delta is not None else 'unknown'} across "
              f"{refunds['comparable']} comparable orders; {len(refunds['missing_values'])} matched with blanks, "
              f"{refunds['one_sided']} one-sided excluded.")
        for item in refunds["changes"][:2]:
            print(f"- {item['order']} recorded refunds: left {left} line {item['left_line']} "
                  f"({money(item['left_minor'])}) to right {right} line {item['right_line']} ({money(item['right_minor'])}).")
            references.append(f"{item['order']} refund [left {left} L{item['left_line']}, right {right} L{item['right_line']}]")
        if len(refunds["changes"]) > 2:
            print(f"Showing two of {len(refunds['changes'])} changed refund records.")
    changed_amounts = report["review_groups"].get("amount_changed")
    checks = [AMOUNT_CHECKS[(amount_metric, increase)] for increase, field in
              ((True, "increase_minor"), (False, "decrease_minor"))
              if amount_metric and changed_amounts and changed_amounts[field]]
    recorded_changes = refunds is not None and bool(refunds["changes"])
    print("Possible causes (not confirmed):")
    for possibility, _ in checks:
        print("-", possibility)
    if not checks:
        print("- No business cause inferred from these files.")
    print("Evidence needed before closing:")
    scope = "operator-declared" if report["scope"] == "operator_declared" else "unconfirmed"
    print(f"- Export scope is {scope}. Retain the source export settings: store, date range, time zone, "
          "filters and amount definition.")
    if changes and changes[0]["kind"] == "changed" and changes[0]["delta_minor"]:
        first = changes[0]
        print(f"- Order Operations: start with {first['order']} (left line {first['left']['line']} "
              f"and right line {first['right']['line']}).")
    elif changes and review_category(changes[0]) == "payment_changed":
        print("- Payments:", report["next_check"])
    elif changes or not report["key_overlap"]["shared"]:
        print("- Order Operations:", report["next_check"])
    if "payment_check" in report and review_category(changes[0]) != "payment_changed":
        print("- Payments:", report["payment_check"])
    if changed_amounts and not amount_metric:
        print("- Confirm what the compared amount measures before choosing a transaction check.")
    for _, check in checks:
        print("-", check)
    if recorded_changes:
        print("- For changed recorded refunds, check the corresponding successful refund transactions separately.")
    if changed_amounts or recorded_changes:
        print("- Payments: match the source transaction ID/reference, type, status, amount, currency and "
              "timestamp to the order and cutoff.")
        print("- Payment collection not verified by these files. For settlement reconciliation, "
              "check the payment provider's payout records separately.")
    if refunds is not None and refunds["missing_values"]:
        print("- Obtain the missing recorded refund fields or corresponding source payment records.")
    if references:
        print("Source references (retain this line when forwarding): " + " | ".join(references))


def handoff(report, reply_files=None, metadata=None, amount_metric=None):
    def money(minor):
        return format_amount(minor, report["precision"]) + " " + report["currency"]

    if report.get("sample") == "bundled_fictional":
        print("Fictional demo orders")
    if reply_files is not None:
        finance_reply(report, reply_files, money, metadata, amount_metric)
        return
    print("Order reconciliation | scope:", report["scope"])
    print(f"Left ({report['left_count']} orders): {money(report['left_minor'])}")
    print(f"Right ({report['right_count']} orders): {money(report['right_minor'])}")
    print("Right minus left:", money(report["delta_minor"]))
    overlap = report["key_overlap"]
    print(f"Order keys in both: {overlap['shared']} | left only: {overlap['left_only']} | right only: {overlap['right_only']}")
    print("First order check:", report["next_check"])
    print("Changed or one-sided orders:", len(report["changes"]))
    shown = report["changes"][:10]
    if len(shown) < len(report["changes"]):
        print("Showing the top 10 by absolute delta. Use --json for all rows.")
    for change in shown:
        details = []
        for side in ("left", "right"):
            source = change[side]
            details.append(f"{side} line {source['line']}, {money(source['minor'])}, {source['utc']}" if source else f"{side} absent")
        print(f"{change['order']} | {change['kind']} | {money(change['delta_minor'])} | " + " | ".join(details))
        print_payment_changes(change)
    if "payment_check" in report and "payment_changed" not in report["review_groups"]:
        print(report["payment_check"])
    groups = report["review_groups"]
    if groups:
        print("Review across all differing orders (suggested owners):")
        for kind, group in groups.items():
            count = group["count"]
            label = kind.replace("_", " ").capitalize()
            print(f"{label} | {count} {'order' if count == 1 else 'orders'} | increases {money(group['increase_minor'])}, "
                  f"decreases {money(group['decrease_minor'])} | {group['suggested_role']} | {group['next_check']}")
    print(report["limit"])
    if "recorded_refunds" in report:
        refunds = report["recorded_refunds"]
        delta = refunds["comparable_delta_minor"]
        print("Recorded refund change on comparable orders:", money(delta) if delta is not None else "unknown")
        print(f"Comparable: {refunds['comparable']} | amounts changed: {len(refunds['changes'])} | "
              f"matched with blanks: {len(refunds['missing_values'])} | one-sided excluded: {refunds['one_sided']}")
        for item in refunds["changes"][:10]:
            print(f"{item['order']} | left line {item['left_line']}: {money(item['left_minor'])} | "
                  f"right line {item['right_line']}: {money(item['right_minor'])} | change {money(item['delta_minor'])}")
        if refunds["missing_values"] or len(refunds["changes"]) > 10:
            print("Use --json for all changed and blank-value source rows.")
        print(refunds["limit"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    parser.add_argument("--scope-confirmed", action="store_true", help="operator confirmed same store, window, filters and amount definition")
    formats = parser.add_mutually_exclusive_group()
    formats.add_argument("--json", action="store_true", help="write machine-readable evidence to stdout")
    formats.add_argument("--finance-reply", action="store_true", help="draft a short English reply citing CSV filenames and physical lines")
    parser.add_argument("--review-refunds", action="store_true", help="compare recorded Refunded Amount on matched Shopify orders")
    for side in ("left", "right"):
        parser.add_argument(f"--{side}-exported-at", type=metadata_label,
                            help=f"operator-supplied {side} export snapshot label (finance reply only)")
        parser.add_argument(f"--{side}-date-range", type=metadata_label,
                            help=f"operator-supplied {side} export date range (finance reply only)")
    parser.add_argument("--amount-metric", choices=AMOUNT_METRICS,
                        help="operator-declared meaning of the compared amount (finance reply only)")
    args = parser.parse_args()
    metadata = ((args.left_exported_at, args.left_date_range),
                (args.right_exported_at, args.right_date_range))
    if not args.finance_reply and (args.amount_metric or any(value is not None for pair in metadata for value in pair)):
        parser.error("export metadata and amount metric options require --finance-reply")
    try:
        result = compare(args.left, args.right, args.scope_confirmed, args.review_refunds)
    except InputIssue as exc:
        parser.exit(2, str(exc) + "\n")
    examples = Path(__file__).resolve().parents[1] / "examples"
    if any({args.left.resolve(), args.right.resolve()} == {examples / a, examples / b} for a, b in
           (("before.csv", "after.csv"), ("deposit-nov30.csv", "deposit-dec10.csv"))):
        result["sample"] = "bundled_fictional"
    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2))
    else:
        if args.finance_reply:
            sys.stdout.reconfigure(encoding="utf-8")
        handoff(result, (args.left.name, args.right.name) if args.finance_reply else None, metadata, args.amount_metric)


if __name__ == "__main__":
    sys.exit(main())
