---
title: "Módulo 03 — Agregações, Lógica Ternária e NULLs"
module: 3
track: HackerRank-SQL-Basic
policy: Zero-Leak (100% autoral)
tags: [sql, null, three-valued-logic, aggregations, coalesce]
---

# Módulo 03 — Agregações, Lógica Ternária e `NULL`s

## Objetivos de Aprendizagem
- Aplicar corretamente a lógica de três valores (`TRUE`, `FALSE`, `UNKNOWN`) em expressões booleanas.
- Diferenciar `COUNT(*)`, `COUNT(coluna)` e `COUNT(DISTINCT coluna)`.
- Usar `COALESCE` e `NULLIF` para blindar relatórios contra `NULL`s e divisão por zero.

## Lógica Ternária (3VL)

Em SQL, `NULL` não significa "zero" nem "string vazia": significa **valor desconhecido**. Qualquer comparação com `NULL` usando `=`, `!=`, `<` ou `>` resulta em `UNKNOWN`.

| Expressão `A` | `A = NULL` | `A IS NULL` | `NOT UNKNOWN` | `TRUE OR UNKNOWN` | `FALSE AND UNKNOWN` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Qualquer valor | `UNKNOWN` | `TRUE`/`FALSE` | `UNKNOWN` | `TRUE` | `FALSE` |

Como `WHERE` aceita apenas linhas onde o predicado avalia para `TRUE`, linhas com `UNKNOWN` são descartadas silenciosamente.

## Comportamento das Funções de Agregação com `NULL`

| Função | Ignora `NULL`? | Retorno em conjunto vazio (sem `GROUP BY`) |
| :--- | :---: | :---: |
| `COUNT(*)` | **Não** (conta linhas) | `0` |
| `COUNT(col)` | **Sim** | `0` |
| `COUNT(DISTINCT col)` | **Sim** | `0` |
| `SUM(col)` / `AVG(col)` | **Sim** | `NULL` |
| `MIN(col)` / `MAX(col)` | **Sim** | `NULL` |

```sql
-- Diferença prática entre COUNT(*) e COUNT(http_status)
-- Timeouts gravam http_status = NULL e latency_ms = NULL
SELECT
  COUNT(*) AS total_attempts,
  COUNT(http_status) AS responses_received,
  COALESCE(ROUND(AVG(latency_ms), 2), 0.0) AS avg_latency_ms
FROM deliveries;

-- Proteção contra divisão por zero com NULLIF
SELECT
  ROUND(
    100.0 * SUM(CASE WHEN http_status >= 500 THEN 1 ELSE 0 END)
    / NULLIF(COUNT(*), 0),
    2
  ) AS error_rate_pct
FROM deliveries;
```
