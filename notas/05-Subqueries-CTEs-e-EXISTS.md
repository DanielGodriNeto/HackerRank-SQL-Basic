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

## Fluxo de Escolha: `IN` vs. `EXISTS` vs. `CTE`

```mermaid
flowchart TD
    S["Subquery precisa ser reutilizada ou lida em etapas?"] -->|Sim| CTE["Use WITH (CTE)"]
    S -->|Não| N["Subquery pode retornar NULL ou verificar só existência?"]
    N -->|Sim / Anti-Join| EX["Use EXISTS / NOT EXISTS"]
    N -->|Lista pequena e NOT NULL garantido| IN["IN / NOT IN aceitável"]
```

## Pegadinhas Clássicas de Prova
1. **`NOT IN` com qualquer `NULL` na subquery:** retorna **conjunto vazio** (`0` linhas), mesmo que haja centenas de IDs sem correspondência. Sempre prefira `NOT EXISTS`.
2. **Subquery escalar retornando >1 linha:** `WHERE amount_cents = (SELECT amount_cents FROM invoices ...)` falha em tempo de execução (`subquery must return only one row`). Use `IN`, `MAX()`/`LIMIT 1` ou `EXISTS`.
3. **Referenciar alias da própria query dentro de `WHERE`:** CTEs resolvem esse problema de forma limpa, permitindo filtrar sobre colunas agregadas no passo seguinte sem repetir subqueries.

## Conexões Obsidian
- Anterior: [[04-GROUP-BY-HAVING-e-Agregacao-Condicional]]
- Próximo: [[06-Padroes-Classicos-de-Entrevista-SQL]]
- Relacionados: [[03-Agregacoes-Logica-Ternaria-e-NULLs]], [[00-MAPA-HackerRank-SQL-Basic]]

## Mini-Exercícios Autorais Comentados
1. **Clientes sem nenhuma entrega registrada (via `NOT EXISTS`):** retorne `customer_id` e `company_name` de quem não possui nenhuma linha associada em `deliveries`.
   - *Gabarito comentado:*
     ```sql
     SELECT c.customer_id, c.company_name
     FROM customers c
     WHERE NOT EXISTS (
       SELECT 1
       FROM endpoints e
       INNER JOIN deliveries d ON d.endpoint_id = e.endpoint_id
       WHERE e.customer_id = c.customer_id
     );
     ```
2. **Entregas acima da latência média global:** filtre `WHERE latency_ms > (SELECT AVG(latency_ms) FROM deliveries)`.

## Ponte Prática com `pulsehook-api` (`v0.3.0`)
No `pulsehook-api` (`v0.3.0`), as queries de `/api/v1/analytics/*` combinam **CTEs (`WITH`)** para isolar pré-agregações temporais antes de calcular rankings e totais acumulados, mantendo o SQL modular, legível em revisão e fácil de inspecionar via `EXPLAIN (ANALYZE, BUFFERS)`.
