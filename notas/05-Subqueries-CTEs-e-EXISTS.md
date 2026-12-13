---
title: "Módulo 05 — Subqueries, CTEs e EXISTS"
module: 5
track: HackerRank-SQL-Basic
policy: Zero-Leak (100% autoral)
tags: [sql, subqueries, cte, with, exists, in]
---

# Módulo 05 — Subqueries, CTEs (`WITH`) e `EXISTS`

## Objetivos de Aprendizagem
- Classificar subqueries em escalares, de lista/tabela e correlacionadas.
- Escolher entre `EXISTS`/`NOT EXISTS` e `IN`/`NOT IN` considerando `NULL`s e curto-circuito.
- Estruturar consultas complexas em CTEs (`WITH`) legíveis e fáceis de depurar.

## Subquery Não-Correlacionada vs. Correlacionada

- **Não-correlacionada:** pode ser executada isoladamente uma única vez antes da query externa (ex.: `WHERE latency_ms > (SELECT AVG(latency_ms) FROM deliveries)`).
- **Correlacionada:** referencia uma coluna da tabela externa (ex.: `WHERE d2.endpoint_id = e.endpoint_id`), avaliando semanticamente linha a linha.

## `NOT EXISTS` vs. `NOT IN` (Segurança Contra `NULL`)

```sql
-- PERIGOSO se account_manager ou a subquery puder retornar NULL:
-- x NOT IN (1, 2, NULL) -> x != 1 AND x != 2 AND x != NULL -> UNKNOWN -> 0 linhas!
SELECT c.customer_id, c.company_name
FROM customers c
WHERE c.customer_id NOT IN (SELECT e.customer_id FROM endpoints e);

-- SEGURO e semanticamente exato mesmo na presença de NULLs:
SELECT c.customer_id, c.company_name
FROM customers c
WHERE NOT EXISTS (
  SELECT 1
  FROM endpoints e
  WHERE e.customer_id = c.customer_id
);
```

## CTE (`WITH`) para Separar Agregação e Filtro

```sql
WITH customer_spend AS (
  SELECT
    c.customer_id,
    c.company_name,
    COALESCE(SUM(i.amount_cents), 0) AS total_billed_cents
  FROM customers c
  LEFT JOIN invoices i ON i.customer_id = c.customer_id
  GROUP BY c.customer_id, c.company_name
)
SELECT customer_id, company_name, total_billed_cents
FROM customer_spend
WHERE total_billed_cents > (SELECT AVG(total_billed_cents) FROM customer_spend)
ORDER BY total_billed_cents DESC, customer_id ASC;
```
