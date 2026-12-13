# SQL Technical Interview Q&A (English) & Portfolio Project Bridge

## Part 1 — 10 SQL Interview Questions & Concise Model Answers

1. **What is the logical execution order of a SQL query, and why does it matter?**
   - **Answer:** `FROM/JOIN` -> `WHERE` -> `GROUP BY` -> `HAVING` -> `SELECT` -> `DISTINCT` -> `ORDER BY` -> `LIMIT`. It explains why `SELECT` aliases cannot be referenced in `WHERE`, and why filtering early in `WHERE` before `GROUP BY` reduces memory and CPU cost.

2. **What happens if you filter a right-side table column inside `WHERE` after a `LEFT JOIN`?**
   - **Answer:** Any unmatched row has `NULL` in right-side columns, so predicates like `r.status = 200` evaluate to `UNKNOWN` and get dropped — silently turning the `LEFT JOIN` into an `INNER JOIN`. Keeping the condition in `ON` preserves unmatched left rows.

3. **Why is `NOT IN` dangerous when subqueries can return `NULL`?**
   - **Answer:** Under SQL's three-valued logic, `x NOT IN (1, NULL)` expands to `x != 1 AND x != NULL`, which evaluates to `UNKNOWN` for every `x` and returns zero rows. `NOT EXISTS` avoids this trap and short-circuits on the first match.

4. **How do `COUNT(*)`, `COUNT(col)`, and `SUM(col)` behave with `NULL`s and empty sets?**
   - **Answer:** `COUNT(*)` counts rows including `NULL`s and returns `0` on empty sets. `COUNT(col)` and `SUM(col)` ignore `NULL`s, except `SUM(col)` returns `NULL` (not `0`) when no rows match without `GROUP BY` — so wrap it in `COALESCE(SUM(col), 0)`.

5. **When would you choose `WHERE` vs. `HAVING`?**
   - **Answer:** `WHERE` filters individual rows before grouping (and can leverage B-Tree indexes), whereas `HAVING` filters aggregated groups after `GROUP BY`. Non-aggregate conditions should always stay in `WHERE`.

6. **How do you prevent a many-to-many inflation bug when joining two `1:N` child tables to the same parent?**
   - **Answer:** Pre-aggregate each child table in its own CTE (`WITH`) keyed by the parent ID before joining both summaries back to the parent table.

7. **How do you implement conditional aggregation in a single table scan?**
   - **Answer:** Use `SUM(CASE WHEN condition THEN 1 ELSE 0 END)` (never `COUNT(CASE WHEN ... ELSE 0 END)` since `0` is non-null).

8. **How do you write an Anti-Join and when do you use it?**
   - **Answer:** Use `WHERE NOT EXISTS (SELECT 1 FROM child WHERE child.parent_id = parent.id)` or `LEFT JOIN ... WHERE child.pk IS NULL` to find orphan or inactive records without matching rows.

9. **Why does `OFFSET` pagination degrade at scale, and what replaces it?**
   - **Answer:** `OFFSET N` still scans and discards `N` rows. Keyset pagination (`WHERE (created_at, id) < ($1, $2) ORDER BY created_at DESC, id DESC LIMIT k`) jumps straight into a composite B-Tree index in $O(\log N)$ time.

10. **How do you ensure deterministic Top-N or Top-1-per-group queries under ties?**
    - **Answer:** Add a unique tie-breaker column (such as primary key `id`) to `ORDER BY` or to the correlated `NOT EXISTS` comparison `(ts, id)`.

---

## Part 2 — Real Architecture Bridge to Portfolio Projects

### 1. `pulsehook-api` (`v0.3.0` — PostgreSQL 16 + SQLAlchemy 2.0 Async + Alembic)
- **Keyset Cursor Pagination:** Replaced deep `OFFSET` queries on `tasks` with `(created_at, id) < ($1, $2)` backed by composite index `ix_tasks_created_id_desc`. Measured `EXPLAIN (ANALYZE, BUFFERS)` over **50,000 rows** dropped execution from `6.012 ms` (`1,180` buffers) to `0.053 ms` (`5` buffers) — **113.4x speedup**.
- **Analytics Endpoints (`/api/v1/analytics/*`):** Built with CTEs (`WITH`) + conditional aggregations to compute delivery status breakdowns cleanly in a single PostgreSQL pass (`14 ms` average E2E latency over HTTPS/Nginx TLS 1.3).

### 2. Local SQLite Benchmark (`HackerRank-SQL-Basic` Lab — 60,000 Rows)
- Reproduced the same index-vs-scan discipline on **60,000 synthetic webhook deliveries** (`lab/benchmark_50k.py`):
  - Selective `endpoint_id + http_status + ORDER BY delivered_at DESC LIMIT 25` dropped from `1.552 ms` (`SCAN deliveries; USE TEMP B-TREE FOR ORDER BY`) to `0.020 ms` (`SEARCH USING INDEX`) — **76.8x faster**.
  - 48h SLA aggregation dropped from `3.383 ms` to `0.755 ms` (**4.5x faster**) using a covering index (`SEARCH USING COVERING INDEX`).
  - Multi-table failure join dropped from `2.914 ms` to `0.345 ms` (**8.5x faster**).
