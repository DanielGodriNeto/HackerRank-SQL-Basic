"""Deterministic 60,000-row SQLite benchmark comparing Full Table Scan vs Index Scan."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
import random
import sqlite3
import statistics
import time

ROW_COUNT = 60_000
CUSTOMER_COUNT = 200
ENDPOINT_COUNT = 600
ITERATIONS = 15
OUTPUT_PATH = Path(__file__).resolve().parent / "BENCHMARK-RESULTS.md"


@dataclass(frozen=True)
class Workload:
    code: str
    title: str
    sql: str


WORKLOADS: tuple[Workload, ...] = (
    Workload(
        code="W1",
        title="Seletiva por endpoint + status HTTP 500 + ORDER BY delivered_at DESC LIMIT 25",
        sql="""
            SELECT delivery_id, event_type, latency_ms, delivered_at
            FROM deliveries
            WHERE endpoint_id = 42
              AND http_status = 500
            ORDER BY delivered_at DESC, delivery_id DESC
            LIMIT 25;
        """,
    ),
    Workload(
        code="W2",
        title="Agregação SLA por event_type em janela de 48h",
        sql="""
            SELECT
                event_type,
                COUNT(*) AS total,
                SUM(CASE WHEN http_status >= 500 THEN 1 ELSE 0 END) AS err_5xx,
                ROUND(AVG(latency_ms), 2) AS avg_latency_ms
            FROM deliveries
            WHERE delivered_at BETWEEN '2026-12-08T00:00:00Z' AND '2026-12-10T00:00:00Z'
            GROUP BY event_type
            ORDER BY total DESC;
        """,
    ),
    Workload(
        code="W3",
        title="JOIN customers + endpoints + deliveries filtrando falhas recentes por região",
        sql="""
            SELECT c.company_name, e.endpoint_id, d.delivery_id, d.http_status, d.delivered_at
            FROM customers c
            INNER JOIN endpoints e ON e.customer_id = c.customer_id
            INNER JOIN deliveries d ON d.endpoint_id = e.endpoint_id
            WHERE c.region = 'sa-east'
              AND d.http_status >= 500
              AND d.delivered_at >= '2026-12-09T00:00:00Z'
            ORDER BY d.delivered_at DESC, d.delivery_id DESC
            LIMIT 20;
        """,
    ),
)

INDEX_DDL = """
CREATE INDEX ix_deliveries_ep_status_dt
    ON deliveries (endpoint_id, http_status, delivered_at DESC, delivery_id DESC);

CREATE INDEX ix_deliveries_dt_event_status_lat
    ON deliveries (delivered_at, event_type, http_status, latency_ms);

CREATE INDEX ix_deliveries_status_dt_ep
    ON deliveries (http_status, delivered_at DESC, endpoint_id, delivery_id DESC);

CREATE INDEX ix_endpoints_customer
    ON endpoints (customer_id, endpoint_id);

CREATE INDEX ix_customers_region
    ON customers (region, customer_id, company_name);
"""


def build_populated_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(
        """
        PRAGMA journal_mode = OFF;
        PRAGMA synchronous = OFF;
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            slug TEXT NOT NULL UNIQUE,
            company_name TEXT NOT NULL,
            tier TEXT NOT NULL,
            region TEXT NOT NULL
        );
        CREATE TABLE endpoints (
            endpoint_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            target_url TEXT NOT NULL,
            is_active INTEGER NOT NULL
        );
        CREATE TABLE deliveries (
            delivery_id INTEGER PRIMARY KEY,
            endpoint_id INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            http_status INTEGER,
            latency_ms INTEGER,
            payload_bytes INTEGER NOT NULL,
            delivered_at TEXT NOT NULL
        );
        """
    )

    rng = random.Random(42)
    regions = ("sa-east", "us-east", "eu-west")
    tiers = ("starter", "pro", "enterprise")
    events = ("invoice.paid", "order.created", "user.suspended", "webhook.ping")
    statuses = (200, 200, 200, 202, 429, 500, 503, None)

    customers = [
        (i, f"cust-{i:03d}", f"Company {i:03d}", tiers[i % 3], regions[i % 3])
        for i in range(1, CUSTOMER_COUNT + 1)
    ]
    conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?);", customers)

    endpoints = [
        (i, ((i - 1) % CUSTOMER_COUNT) + 1, f"https://ep{i}.example/hook", 1 if i % 10 else 0)
        for i in range(1, ENDPOINT_COUNT + 1)
    ]
    conn.executemany("INSERT INTO endpoints VALUES (?, ?, ?, ?);", endpoints)

    base_dt = datetime(2026, 11, 1, 0, 0, 0, tzinfo=timezone.utc)
    span_seconds = 40 * 86400
    deliveries = []
    for i in range(1, ROW_COUNT + 1):
        ep_id = (i % ENDPOINT_COUNT) + 1
        ev = events[i % len(events)]
        st = rng.choice(statuses)
        lat = None if st is None else rng.randint(25, 950)
        pbytes = rng.randint(256, 4096)
        dt = (base_dt + timedelta(seconds=rng.randint(0, span_seconds))).strftime("%Y-%m-%dT%H:%M:%SZ")
        deliveries.append((i, ep_id, ev, st, lat, pbytes, dt))

    conn.executemany("INSERT INTO deliveries VALUES (?, ?, ?, ?, ?, ?, ?);", deliveries)
    conn.execute("ANALYZE;")
    conn.commit()
    return conn


def measure_workload(conn: sqlite3.Connection, sql: str) -> tuple[float, float, int, list[str]]:
    plan_rows = conn.execute(f"EXPLAIN QUERY PLAN {sql}").fetchall()
    plan_lines = [f"id={r[0]} parent={r[1]} | {r[3]}" for r in plan_rows]

    # Warmup
    rows = conn.execute(sql).fetchall()
    timings_ms: list[float] = []
    for _ in range(ITERATIONS):
        t0 = time.perf_counter()
        rows = conn.execute(sql).fetchall()
        timings_ms.append((time.perf_counter() - t0) * 1000.0)

    return statistics.median(timings_ms), statistics.mean(timings_ms), len(rows), plan_lines


def run_benchmark() -> str:
    conn = build_populated_db()
    before_results = {}
    for w in WORKLOADS:
        before_results[w.code] = measure_workload(conn, w.sql)

    conn.executescript(INDEX_DDL)
    conn.execute("ANALYZE;")

    after_results = {}
    for w in WORKLOADS:
        after_results[w.code] = measure_workload(conn, w.sql)
    conn.close()

    lines: list[str] = [
        f"# SQLite Benchmark Report ({ROW_COUNT:,} Rows)",
        "",
        f"- **Engine:** SQLite `{sqlite3.sqlite_version}` (`:memory:` deterministic seed `Random(42)`)",
        f"- **Dataset:** `{CUSTOMER_COUNT}` customers, `{ENDPOINT_COUNT}` endpoints, **`{ROW_COUNT:,}`** deliveries",
        f"- **Metodologia:** `ANALYZE` executado antes e depois dos índices; 1 warmup + mediana de `{ITERATIONS}` execuções via `time.perf_counter()`.",
        "",
        "## Resumo Comparativo (Full Table Scan vs. Index Scan)",
        "",
        "| Workload | Sem Índices (Mediana) | Com Índices (Mediana) | Speedup | Linhas | Plano Antes -> Depois |",
        "| :--- | :---: | :---: | :---: | :---: | :--- |",
    ]

    for w in WORKLOADS:
        b_med, _, b_rows, b_plan = before_results[w.code]
        a_med, _, a_rows, a_plan = after_results[w.code]
        assert b_rows == a_rows, f"Row count mismatch on {w.code}: {b_rows} != {a_rows}"
        speedup = b_med / a_med if a_med > 0 else 0.0
        b_summary = "; ".join(p.split(" | ", 1)[1] for p in b_plan)
        a_summary = "; ".join(p.split(" | ", 1)[1] for p in a_plan)
        lines.append(
            f"| **{w.code}:** {w.title} | `{b_med:.3f} ms` | `{a_med:.3f} ms` | **{speedup:.1f}x** | `{a_rows}` | `{b_summary}` -> `{a_summary}` |"
        )

    lines.append("")
    lines.append("## Detalhes do `EXPLAIN QUERY PLAN`")
    for w in WORKLOADS:
        b_med, b_mean, _, b_plan = before_results[w.code]
        a_med, a_mean, _, a_plan = after_results[w.code]
        speedup = b_med / a_med if a_med > 0 else 0.0
        lines.extend(
            [
                "",
                f"### {w.code} — {w.title}",
                f"- **Antes (Full Scan):** mediana `{b_med:.3f} ms` (média `{b_mean:.3f} ms`)",
                "```text",
                *b_plan,
                "```",
                f"- **Depois (Com Índices):** mediana `{a_med:.3f} ms` (média `{a_mean:.3f} ms`) — **{speedup:.1f}x** mais rápido",
                "```text",
                *a_plan,
                "```",
            ]
        )

    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    report = run_benchmark()
    OUTPUT_PATH.write_text(report, encoding="utf-8")
    print(report)
