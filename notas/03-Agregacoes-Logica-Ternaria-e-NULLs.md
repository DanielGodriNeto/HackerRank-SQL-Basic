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

## Tabela Verdade da Lógica Ternária

```mermaid
flowchart LR
    NULLVAL["Comparação com NULL (=, !=, <, >)"] --> UNK["Resultado: UNKNOWN"]
    UNK --> WHERE_DEC["WHERE avalia apenas TRUE"]
    WHERE_DEC --> DROP["UNKNOWN e FALSE são descartados"]
    ISNULL["col IS NULL / IS NOT NULL"] --> BOOL["Resultado: TRUE ou FALSE"]
```

## Pegadinhas Clássicas de Prova
1. **`WHERE account_manager != 'Ana'` exclui `NULL`s:** se `account_manager` for `NULL`, `'NULL != Ana'` vira `UNKNOWN` e a linha some! O correto é `WHERE account_manager != 'Ana' OR account_manager IS NULL` (ou `IS NOT 'Ana'` no SQLite/Postgres `IS DISTINCT FROM`).
2. **`COUNT(*)` após `LEFT JOIN`:** conta a linha vazia da tabela direita como `1`! Use `COUNT(tabela_direita.pk)` para obter `0` quando não há correspondência.
3. **`AVG(latency_ms)` vs. `AVG(COALESCE(latency_ms, 0))`:** `AVG(col)` ignora `NULL`; transformar `NULL` em `0` reduz artificialmente a média real das respostas recebidas.
4. **`SUM()` sem `GROUP BY` em filtro sem matches:** retorna uma única linha contendo `NULL`, não `0`. Envolva com `COALESCE(SUM(...), 0)`.

## Conexões Obsidian
- Anterior: [[02-JOINs-Relacionamentos-e-Filtros-ON-vs-WHERE]]
- Próximo: [[04-GROUP-BY-HAVING-e-Agregacao-Condicional]]
- Relacionados: [[05-Subqueries-CTEs-e-EXISTS]], [[CHEATSHEET-SQL-Basic]]

## Mini-Exercícios Autorais Comentados
1. **Clientes sem gerente de conta atribuído ou diferente de `'Clara'`:** retorne clientes onde `account_manager` não seja `'Clara'`, incluindo quem tem `NULL`.
   - *Gabarito comentado:* `WHERE account_manager != 'Clara' OR account_manager IS NULL` (em SQLite também `WHERE account_manager IS NOT 'Clara'`).
2. **Média real de latência vs. preenchida:** compare `AVG(latency_ms)` (ignora timeouts) com `SUM(COALESCE(latency_ms, 0)) * 1.0 / COUNT(*)`.
   - *Gabarito comentado:* timeouts têm `latency_ms IS NULL`; tratá-los como `0 ms` distorceria o SLA para baixo.

## Ponte Prática com `pulsehook-api` (`v0.3.0`)
No `pulsehook-api`, campos opcionais de entrega e execução (`error_message`, `completed_at`) são tratados explicitamente com `IS NULL` / `COALESCE` nos endpoints `/api/v1/analytics/*`, garantindo que agregações sobre janelas sem falhas devolvam `0` em JSON em vez de propagar `None`/`NULL` inesperado ao cliente REST.
