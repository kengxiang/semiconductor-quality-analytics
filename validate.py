"""Reproduce the source-data audit and optionally compare every imported row."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import mean


def read(directory, name, dates=(), integers=(), decimals=()):
    with (directory / f"{name}.csv").open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        for key in dates:
            row[key] = date.fromisoformat(row[key])
        for key in integers:
            row[key] = int(row[key]) if row[key] != "" else None
        for key in decimals:
            row[key] = float(row[key])
    return rows


def index(rows, key):
    values = {row[key]: row for row in rows}
    assert len(values) == len(rows), f"Duplicate {key}"
    assert all(values), f"Missing {key}"
    return values


def production(lots, products):
    tested = sum(row["units_tested"] for row in lots)
    failed = sum(row["units_failed"] for row in lots)
    if not tested:
        return {"tested": tested, "failed": failed, "yield_pct": None,
                "target_pct": None, "gap_pp": None, "dppm": None}
    target = sum(
        row["units_tested"] * products[row["product_id"]]["target_yield_pct"]
        for row in lots
    ) / tested
    yield_pct = 100 * (tested - failed) / tested
    return {"tested": tested, "failed": failed, "yield_pct": yield_pct,
            "target_pct": target, "gap_pp": yield_pct - target, "dppm": 1e6 * failed / tested}


def compare_cache(path, tables):
    import pandas as pd
    from pbixray import PBIXRay

    def convert(value):
        if pd.isna(value):
            return None
        if isinstance(value, pd.Timestamp):
            return value.date()
        return value

    result = {}
    with PBIXRay(path) as model:
        for name, rows in tables.items():
            columns = list(rows[0])
            actual = Counter(
                tuple(map(convert, row))
                for row in model.get_table(name, columns=columns)[columns].itertuples(
                    index=False, name=None
                )
            )
            expected = Counter(tuple(row[col] for col in columns) for row in rows)
            assert actual == expected, f"Source/cache row mismatch in {name}"
            result[name] = len(rows)
        for name, days in {"Date": 638, "ComplaintDate": 730}.items():
            dates = model.get_table(name)["Date"].dt.date
            assert len(dates) == dates.nunique() == days
            assert (max(dates) - min(dates)).days + 1 == days
            fact_name, fact_key = {
                "Date": ("lots", "test_date"),
                "ComplaintDate": ("customer_complaints (2)", "complaint_date"),
            }[name]
            assert {row[fact_key] for row in tables[fact_name]} <= set(dates)
            result[name] = days
    return result


def run(directory, pbix):
    raw = read(directory, "lots_raw", ("test_date",), ("units_tested", "units_failed"))
    defects = read(directory, "lot_defects", integers=("defect_count",))
    complaints = read(directory, "customer_complaints", ("complaint_date",), ("days_to_close",))
    products = index(read(directory, "dim_product", decimals=("target_yield_pct",)), "product_id")
    lines = index(read(directory, "dim_line"), "line_name")
    index(list(lines.values()), "line_id")
    codes = index(read(directory, "dim_defect"), "defect_code")
    index(list(codes.values()), "defect_name")
    index(complaints, "complaint_id")
    assert all(0 < row["target_yield_pct"] <= 100 for row in products.values())
    assert all(value not in ("", None) for group in (products, lines, codes)
               for row in group.values() for value in row.values())

    exact_rows = {tuple(row.values()) for row in raw}
    staging = {}
    for row in raw:
        assert all(row[key] for key in ("lot_id", "test_date", "line", "product_id", "shift"))
        row = dict(row, line=row["line"].strip().replace("_", " ").title(),
                   shift=row["shift"].title())
        staging[tuple(row.values())] = row
    index(list(staging.values()), "lot_id")
    lots = []
    exceptions = {}
    for row in staging.values():
        tested, failed = row["units_tested"], row["units_failed"]
        if tested is None or failed is None:
            exceptions[row["lot_id"]] = "Missing"
        elif tested <= 0 or not 0 <= failed <= tested:
            exceptions[row["lot_id"]] = "Invalid"
        else:
            lots.append(row)
    lots_by_id = index(lots, "lot_id")
    assert all(row["line"] in lines and row["product_id"] in products
               and row["shift"] in {"Day", "Night"} for row in lots)
    assert all(date(2025, 1, 1) <= row["test_date"] <= date(2026, 9, 30) for row in lots)

    defect_keys = {(row["lot_id"], row["defect_code"]) for row in defects}
    assert len(defect_keys) == len(defects)
    assert all(row["defect_code"] in codes and row["defect_count"] > 0 for row in defects)
    assert {row["lot_id"] for row in defects} <= set(lots_by_id) | set(exceptions)
    eligible = [row for row in defects if row["lot_id"] in lots_by_id]
    by_lot = Counter()
    by_code = Counter()
    by_category = Counter()
    for row in eligible:
        by_lot[row["lot_id"]] += row["defect_count"]
        by_code[row["defect_code"]] += row["defect_count"]
        by_category[codes[row["defect_code"]]["defect_category"]] += row["defect_count"]
    assert all(by_lot[row["lot_id"]] == row["units_failed"] for row in lots)

    complaint_exceptions = {}
    receipt_month = Counter()
    complaints_by_line = Counter()
    close_days = []
    for row in complaints:
        assert row["defect_code"] in codes and row["status"] in {"Open", "Closed"}
        assert date(2025, 1, 1) <= row["complaint_date"] <= date(2026, 12, 31)
        assert row["lot_id"] in lots_by_id or row["lot_id"] in exceptions
        days = row["days_to_close"]
        if row["status"] == "Closed":
            assert days is not None and days >= 0
            close_days.append(days)
        else:
            assert days is None
        lot = lots_by_id.get(row["lot_id"])
        if lot:
            assert row["complaint_date"] >= lot["test_date"]
        else:
            complaint_exceptions[row["complaint_id"]] = row["lot_id"]
        complaints_by_line[lot["line"] if lot else "Unassigned"] += 1
        receipt_month[row["complaint_date"].strftime("%Y-%m")] += 1

    contexts = {name: defaultdict(list) for name in ("line", "family", "shift", "month", "line_month")}
    for row in lots:
        line = row["line"]
        month = row["test_date"].strftime("%Y-%m")
        family = products[row["product_id"]]["product_family"]
        for name, key in zip(contexts, (line, family, row["shift"], month, f"{line} {month}")):
            contexts[name][key].append(row)
    scopes = {name: {key: production(group, products) for key, group in sorted(groups.items())}
              for name, groups in contexts.items()}
    for row in eligible:
        lot = lots_by_id[row["lot_id"]]
        month = lot["test_date"].strftime("%Y-%m")
        key = f'{lot["line"]} {month}'
        scoped = scopes["line_month"][key].setdefault("defect_counts", {})
        code = row["defect_code"]
        scoped[code] = scoped.get(code, 0) + row["defect_count"]
    total_defects = sum(by_code.values())
    pareto = [
        {"name": codes[code]["defect_name"], "count": count,
         "share": count / total_defects,
         "tie_inclusive_cumulative": sum(n for n in by_code.values() if n >= count) / total_defects}
        for code, count in by_code.most_common()
    ]
    report = {
        "raw_lots": len(raw), "exact_duplicates": len(raw) - len(exact_rows),
        "normalized_duplicates": len(raw) - len(staging), "valid_lots": len(lots),
        "lot_exceptions": dict(Counter(exceptions.values())), "lot_exception_ids": exceptions,
        "raw_defect_rows": len(defects), "eligible_defect_rows": len(eligible),
        "excluded_defect_rows": len(defects) - len(eligible),
        "production": production(lots, products),
        "unweighted_product_target_pct": mean(row["target_yield_pct"] for row in products.values()),
        "production_slices": scopes, "empty_production_slice": production([], products),
        "defect_total": total_defects, "defects_by_category": dict(sorted(by_category.items())),
        "pareto": pareto,
        "complaints": {"count": len(complaints), "closed": len(close_days),
                       "open": len(complaints) - len(close_days), "mean_days_to_close": mean(close_days),
                       "by_line": complaints_by_line, "by_receipt_month": dict(sorted(receipt_month.items())),
                       "complaint_lot_exceptions": complaint_exceptions},
    }
    if pbix:
        report["cache_rows_matched"] = compare_cache(pbix, {
            "lots": lots, "lot_defects": eligible, "customer_complaints (2)": complaints,
            "dim_product (3)": list(products.values()), "dim_line (2)": list(lines.values()),
            "dim_defect (2)": list(codes.values()),
        })
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--pbix", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.source, args.pbix), indent=2))
