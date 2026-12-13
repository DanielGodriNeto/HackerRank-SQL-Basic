# SQLite Benchmark Report (60,000 Rows)

- **Engine:** SQLite `3.50.4` (`:memory:` deterministic seed `Random(42)`)
- **Dataset:** `200` customers, `600` endpoints, **`60,000`** deliveries
- **Metodologia:** `ANALYZE` executado antes e depois dos índices; 1 warmup + mediana de `15` execuções via `time.perf_counter()`.

## Resumo Comparativo (Full Table Scan vs. Index Scan)

| Workload | Sem Índices (Mediana) | Com Índices (Mediana) | Speedup | Linhas | Plano Antes -> Depois |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **W1:** Seletiva por endpoint + status HTTP 500 + ORDER BY delivered_at DESC LIMIT 25 | `1.552 ms` | `0.020 ms` | **76.8x** | `14` | `SCAN deliveries; USE TEMP B-TREE FOR ORDER BY` -> `SEARCH deliveries USING INDEX ix_deliveries_ep_status_dt (endpoint_id=? AND http_status=?)` |
| **W2:** Agregação SLA por event_type em janela de 48h | `3.383 ms` | `0.755 ms` | **4.5x** | `4` | `SCAN deliveries; USE TEMP B-TREE FOR GROUP BY; USE TEMP B-TREE FOR ORDER BY` -> `SEARCH deliveries USING COVERING INDEX ix_deliveries_dt_event_status_lat (delivered_at>? AND delivered_at<?); USE TEMP B-TREE FOR GROUP BY; USE TEMP B-TREE FOR ORDER BY` |
| **W3:** JOIN customers + endpoints + deliveries filtrando falhas recentes por região | `2.914 ms` | `0.345 ms` | **8.5x** | `20` | `SCAN d; SEARCH e USING INTEGER PRIMARY KEY (rowid=?); BLOOM FILTER ON c (customer_id=?); SEARCH c USING INTEGER PRIMARY KEY (rowid=?); USE TEMP B-TREE FOR ORDER BY` -> `SEARCH c USING COVERING INDEX ix_customers_region (region=?); SEARCH e USING COVERING INDEX ix_endpoints_customer (customer_id=?); SEARCH d USING COVERING INDEX ix_deliveries_ep_status_dt (endpoint_id=? AND http_status>?); USE TEMP B-TREE FOR ORDER BY` |

## Detalhes do `EXPLAIN QUERY PLAN`

### W1 — Seletiva por endpoint + status HTTP 500 + ORDER BY delivered_at DESC LIMIT 25
- **Antes (Full Scan):** mediana `1.552 ms` (média `1.582 ms`)
```text
id=4 parent=0 | SCAN deliveries
id=22 parent=0 | USE TEMP B-TREE FOR ORDER BY
```
- **Depois (Com Índices):** mediana `0.020 ms` (média `0.020 ms`) — **76.8x** mais rápido
```text
id=5 parent=0 | SEARCH deliveries USING INDEX ix_deliveries_ep_status_dt (endpoint_id=? AND http_status=?)
```

### W2 — Agregação SLA por event_type em janela de 48h
- **Antes (Full Scan):** mediana `3.383 ms` (média `3.420 ms`)
```text
id=7 parent=0 | SCAN deliveries
id=12 parent=0 | USE TEMP B-TREE FOR GROUP BY
id=62 parent=0 | USE TEMP B-TREE FOR ORDER BY
```
- **Depois (Com Índices):** mediana `0.755 ms` (média `0.781 ms`) — **4.5x** mais rápido
```text
id=7 parent=0 | SEARCH deliveries USING COVERING INDEX ix_deliveries_dt_event_status_lat (delivered_at>? AND delivered_at<?)
id=12 parent=0 | USE TEMP B-TREE FOR GROUP BY
id=62 parent=0 | USE TEMP B-TREE FOR ORDER BY
```

### W3 — JOIN customers + endpoints + deliveries filtrando falhas recentes por região
- **Antes (Full Scan):** mediana `2.914 ms` (média `3.053 ms`)
```text
id=6 parent=0 | SCAN d
id=12 parent=0 | SEARCH e USING INTEGER PRIMARY KEY (rowid=?)
id=16 parent=0 | BLOOM FILTER ON c (customer_id=?)
id=24 parent=0 | SEARCH c USING INTEGER PRIMARY KEY (rowid=?)
id=44 parent=0 | USE TEMP B-TREE FOR ORDER BY
```
- **Depois (Com Índices):** mediana `0.345 ms` (média `0.356 ms`) — **8.5x** mais rápido
```text
id=6 parent=0 | SEARCH c USING COVERING INDEX ix_customers_region (region=?)
id=10 parent=0 | SEARCH e USING COVERING INDEX ix_endpoints_customer (customer_id=?)
id=14 parent=0 | SEARCH d USING COVERING INDEX ix_deliveries_ep_status_dt (endpoint_id=? AND http_status>?)
id=36 parent=0 | USE TEMP B-TREE FOR ORDER BY
```
