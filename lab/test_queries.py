"""Executable pytest suite validating all 12 CloudPulse SQL challenges and edge cases."""

from pathlib import Path
import sqlite3
import sys

import pytest

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

from challenges import CHALLENGES

SCHEMA_SEED_PATH = LAB_DIR / "schema_seed.sql"

EXPECTED_BY_CODE = {
    "C01": [
        (1, "Acme Payments", "enterprise"),
        (2, "Orbit Logistics", "pro"),
    ],
    "C02": [
        (1005, 103, 180),
        (1011, 105, 180),
        (1015, 107, 140),
        (1018, 103, 130),
        (1002, 101, 120),
        (1017, 101, 110),
    ],
    "C03": [
        (4, "Kuro Fintech", 2),
        (1, "Acme Payments", 1),
        (2, "Orbit Logistics", 1),
        (3, "Nova Retail", 1),
        (7, "Atlas Cloud", 1),
        (5, "Solaris Health", 0),
        (6, "Vortex Media", 0),
        (8, "Zenith Labs", 0),
    ],
    "C04": [
        ("Orbit Logistics", "Vortex Media", "sa-east"),
    ],
    "C05": [
        (2, "Orbit Logistics"),
        (3, "Nova Retail"),
        (5, "Solaris Health"),
        (6, "Vortex Media"),
        (7, "Atlas Cloud"),
        (8, "Zenith Labs"),
    ],
    "C06": [
        (101, 4, 4, 102.5),
        (102, 1, 1, 410.0),
        (103, 4, 4, 243.8),
        (104, 4, 3, 190.0),
        (105, 4, 4, 372.5),
        (107, 3, 2, 315.0),
    ],
    "C07": [
        ("order.created", 7),
        ("invoice.paid", 6),
        ("webhook.ping", 4),
    ],
    "C08": [
        ("enterprise", 6, 3, 0),
        ("pro", 6, 2, 2),
        ("starter", 0, 0, 0),
    ],
    "C09": [
        (5, "Solaris Health"),
        (6, "Vortex Media"),
        (8, "Zenith Labs"),
    ],
    "C10": [
        (1, "Acme Payments", 99800, 5),
        (4, "Kuro Fintech", 49900, 4),
        (3, "Nova Retail", 39800, 4),
    ],
    "C11": [
        (101, 1017, "user.suspended", "2026-12-09T13:10:00Z"),
        (102, 1004, "invoice.paid", "2026-11-28T09:00:00Z"),
        (103, 1018, "invoice.paid", "2026-12-09T15:50:00Z"),
        (104, 1020, "webhook.ping", "2026-12-10T10:00:00Z"),
        (105, 1014, "webhook.ping", "2026-12-08T21:00:00Z"),
        (107, 1019, "order.created", "2026-12-10T09:00:00Z"),
    ],
    "C12": [
        (1, "Acme Payments"),
        (2, "Orbit Logistics"),
    ],
}


@pytest.fixture()
def db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA_SEED_PATH.read_text(encoding="utf-8"))
    yield conn
    conn.close()


@pytest.mark.parametrize("challenge", CHALLENGES, ids=[c.code for c in CHALLENGES])
def test_canonical_challenge_solution(db: sqlite3.Connection, challenge) -> None:
    rows = db.execute(challenge.solution_sql).fetchall()
    expected = EXPECTED_BY_CODE[challenge.code]
    if challenge.order_sensitive:
        assert rows == expected
    else:
        assert sorted(rows) == sorted(expected)


def test_not_in_with_null_trap_vs_not_exists(db: sqlite3.Connection) -> None:
    # Account managers present on customers include NULL (customers 3, 5, 8).
    # Finding customers whose tier is not matched by a subquery containing NULL collapses to 0 rows.
    trap_rows = db.execute(
        """
        SELECT company_name
        FROM customers
        WHERE account_manager NOT IN (
            SELECT account_manager FROM customers WHERE region = 'us-east'
        );
        """
    ).fetchall()
    assert trap_rows == []

    safe_rows = db.execute(
        """
        SELECT c.company_name
        FROM customers c
        WHERE c.account_manager IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM customers u
              WHERE u.region = 'us-east'
                AND u.account_manager = c.account_manager
          )
        ORDER BY c.customer_id ASC;
        """
    ).fetchall()
    assert safe_rows == [("Orbit Logistics",), ("Vortex Media",), ("Atlas Cloud",)]


def test_left_join_on_vs_where_preserves_unmatched_customers(db: sqlite3.Connection) -> None:
    on_filter_rows = db.execute(
        """
        SELECT c.customer_id, COUNT(e.endpoint_id) AS active_cnt
        FROM customers c
        LEFT JOIN endpoints e ON e.customer_id = c.customer_id AND e.is_active = 1
        GROUP BY c.customer_id
        ORDER BY c.customer_id ASC;
        """
    ).fetchall()
    assert len(on_filter_rows) == 8
    assert dict(on_filter_rows)[5] == 0

    where_trap_rows = db.execute(
        """
        SELECT c.customer_id, COUNT(e.endpoint_id) AS active_cnt
        FROM customers c
        LEFT JOIN endpoints e ON e.customer_id = c.customer_id
        WHERE e.is_active = 1
        GROUP BY c.customer_id
        ORDER BY c.customer_id ASC;
        """
    ).fetchall()
    assert len(where_trap_rows) == 5
    assert 5 not in dict(where_trap_rows)


def test_empty_sum_returns_null_and_coalesce_recovers_zero(db: sqlite3.Connection) -> None:
    raw_sum, safe_sum, row_count = db.execute(
        """
        SELECT
            SUM(amount_cents),
            COALESCE(SUM(amount_cents), 0),
            COUNT(*)
        FROM invoices
        WHERE billing_month = '2099-01';
        """
    ).fetchone()
    assert raw_sum is None
    assert safe_sum == 0
    assert row_count == 0


def test_count_star_vs_count_col_and_avg_ignores_null(db: sqlite3.Connection) -> None:
    total, with_status, avg_ms = db.execute(
        """
        SELECT COUNT(*), COUNT(http_status), AVG(latency_ms)
        FROM deliveries
        WHERE endpoint_id = 107;
        """
    ).fetchone()
    assert total == 3
    assert with_status == 2
    assert avg_ms == pytest.approx((140 + 490) / 2.0)


def test_tie_breaking_determinism_on_latest_delivery(db: sqlite3.Connection) -> None:
    rows = db.execute(
        """
        SELECT delivery_id
        FROM deliveries
        WHERE endpoint_id = 105 AND delivered_at = '2026-12-08T21:00:00Z'
        ORDER BY delivery_id ASC;
        """
    ).fetchall()
    assert rows == [(1013,), (1014,)]
    c11_map = dict((r[0], r[1]) for r in db.execute(CHALLENGES[10].solution_sql).fetchall())
    assert c11_map[105] == 1014


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
