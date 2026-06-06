from flask import Blueprint, current_app, render_template
from pymysql import MySQLError

from .database import fetch_all

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    return render_template("index.html", app_name=current_app.config.get("APP_NAME", "Flask App"))


@bp.route("/health")
def health():
    return {"status": "ok"}


@bp.route("/variance")
def variance_report():
    error = None
    report_rows = []
    totals = {
        "work_refs": 0,
        "allocated_qty": 0,
        "allocated_weight": 0,
        "completed_qty": 0,
        "completed_weight": 0,
        "qty_variance": 0,
        "weight_variance": 0,
    }
    allocation_count = 0
    completion_count = 0

    try:
        allocations = fetch_all(
            """
            SELECT
                wa.id,
                wa.sw AS work_ref,
                wa.trans_date,
                wa.employee,
                wa.process,
                wa.remarks,
                COALESCE(SUM(wai.qty), 0) AS allocated_qty,
                COALESCE(SUM(wai.weight), 0) AS allocated_weight
            FROM workallocation wa
            LEFT JOIN workallocationitem wai
                ON wai.work_allocation_id = wa.id
            GROUP BY wa.id, wa.sw, wa.trans_date, wa.employee, wa.process, wa.remarks
            ORDER BY wa.trans_date DESC, wa.id DESC
            """
        )

        completions = fetch_all(
            """
            SELECT
                wc.id,
                wc.work_allocation AS work_ref,
                wc.trans_date,
                wc.employee,
                wc.process,
                wc.remarks,
                COALESCE(SUM(wci.qty), 0) AS completed_qty,
                COALESCE(SUM(wci.weight), 0) AS completed_weight
            FROM workcompletion wc
            LEFT JOIN workcompletionitem wci
                ON wci.work_completion_id = wc.id
            GROUP BY wc.id, wc.work_allocation, wc.trans_date, wc.employee, wc.process, wc.remarks
            ORDER BY wc.trans_date DESC, wc.id DESC
            """
        )

        report_map: dict[str, dict] = {}

        for row in allocations:
            work_ref = str(row.get("work_ref") or "").strip()
            if not work_ref:
                continue
            bucket = report_map.setdefault(
                work_ref,
                {
                    "work_ref": work_ref,
                    "allocations": [],
                    "completions": [],
                    "allocated_qty": 0,
                    "allocated_weight": 0,
                    "completed_qty": 0,
                    "completed_weight": 0,
                },
            )
            bucket["allocations"].append(row)
            bucket["allocated_qty"] += int(row.get("allocated_qty") or 0)
            bucket["allocated_weight"] += float(row.get("allocated_weight") or 0)

        for row in completions:
            work_ref = str(row.get("work_ref") or "").strip()
            if not work_ref:
                continue
            bucket = report_map.setdefault(
                work_ref,
                {
                    "work_ref": work_ref,
                    "allocations": [],
                    "completions": [],
                    "allocated_qty": 0,
                    "allocated_weight": 0,
                    "completed_qty": 0,
                    "completed_weight": 0,
                },
            )
            bucket["completions"].append(row)
            bucket["completed_qty"] += int(row.get("completed_qty") or 0)
            bucket["completed_weight"] += float(row.get("completed_weight") or 0)

        for work_ref in sorted(report_map.keys(), key=lambda value: value.lower()):
            row = report_map[work_ref]
            qty_variance = row["completed_qty"] - row["allocated_qty"]
            weight_variance = row["completed_weight"] - row["allocated_weight"]
            report_rows.append(
                {
                    **row,
                    "qty_variance": qty_variance,
                    "weight_variance": weight_variance,
                    "status": "Balanced"
                    if qty_variance == 0 and round(weight_variance, 2) == 0
                    else "Mismatch",
                }
            )

        totals["work_refs"] = len(report_rows)
        totals["allocated_qty"] = sum(row["allocated_qty"] for row in report_rows)
        totals["allocated_weight"] = sum(row["allocated_weight"] for row in report_rows)
        totals["completed_qty"] = sum(row["completed_qty"] for row in report_rows)
        totals["completed_weight"] = sum(row["completed_weight"] for row in report_rows)
        totals["qty_variance"] = totals["completed_qty"] - totals["allocated_qty"]
        totals["weight_variance"] = totals["completed_weight"] - totals["allocated_weight"]
        allocation_count = len(allocations)
        completion_count = len(completions)
    except (MySQLError, RuntimeError) as exc:
        error = str(exc)

    return render_template(
        "variance.html",
        app_name=current_app.config.get("APP_NAME", "Flask App"),
        report_rows=report_rows,
        totals=totals,
        allocation_count=allocation_count,
        completion_count=completion_count,
        error=error,
    )
