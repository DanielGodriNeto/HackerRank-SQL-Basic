---
title: "Módulo 04 — GROUP BY, HAVING e Agregação Condicional"
module: 4
track: HackerRank-SQL-Basic
policy: Zero-Leak (100% autoral)
tags: [sql, group-by, having, conditional-aggregation, case-when]
---

# Módulo 04 — `GROUP BY`, `HAVING` e Agregação Condicional

## Objetivos de Aprendizagem
- Separar filtros pré-agrupamento (`WHERE`) de filtros pós-agrupamento (`HAVING`).
- Respeitar a regra funcional do `GROUP BY` para evitar resultados não determinísticos em dialetos permissivos (como SQLite/MySQL sem `ONLY_FULL_GROUP_BY`).
- Construir métricas multi-coluna e pivotamentos em uma única varredura da tabela com `SUM(CASE WHEN ... END)`.

## `WHERE` vs. `HAVING`

| Critério | `WHERE` | `HAVING` |
| :--- | :--- | :--- |
| Quando executa | Antes do `GROUP BY` | Depois do `GROUP BY` |
| O que filtra | Linhas individuais | Grupos agregados |
| Aceita `SUM()`, `COUNT()`? | **Não** | **Sim** |
| Impacto em performance | Reduz o volume de entrada para agregação/índice | Avalia apenas após agrupar |

> Boa prática: sempre coloque condições sobre colunas comuns (ex.: `delivered_at >= '2026-12-01'`) no `WHERE`, reservando `HAVING` apenas para condições sobre agregados (ex.: `HAVING COUNT(*) >= 5`).

## Agregação Condicional (`SUM(CASE WHEN ...)`)

```sql
-- Relatório de SLA por tipo de evento em uma única varredura
SELECT
  event_type,
  COUNT(*) AS total,
  SUM(CASE WHEN http_status BETWEEN 200 AND 299 THEN 1 ELSE 0 END) AS ok_2xx,
  SUM(CASE WHEN http_status >= 500 THEN 1 ELSE 0 END) AS err_5xx,
  SUM(CASE WHEN http_status IS NULL THEN 1 ELSE 0 END) AS timeouts
FROM deliveries
WHERE delivered_at >= '2026-12-01T00:00:00Z'
GROUP BY event_type
HAVING COUNT(*) >= 2
ORDER BY err_5xx DESC, event_type ASC;
```

Note que `COUNT(CASE WHEN ... THEN 1 ELSE 0 END)` seria um erro clássico, porque `COUNT` conta `0` como valor não-nulo! Ao usar `COUNT`, deve-se omitir o `ELSE` (ou usar `ELSE NULL`); ao usar `SUM`, o `ELSE 0` garante retorno numérico mesmo quando o grupo tem zero ocorrências daquela condição.

## Pipeline de Agrupamento e Filtro

```mermaid
flowchart LR
    RAW["Linhas da tabela"] --> W["WHERE (filtra antes)"]
    W --> GB["GROUP BY (forma grupos)"]
    GB --> AGG["Calcula COUNT / SUM / AVG"]
    AGG --> HAV["HAVING (filtra grupos)"]
    HAV --> PROJ["SELECT + ORDER BY"]
```

## Pegadinhas Clássicas de Prova
1. **`COUNT(CASE WHEN cond THEN 1 ELSE 0 END)`:** retorna o total de linhas da tabela em vez das que satisfazem `cond`, pois `0` não é `NULL`. Use `SUM(CASE WHEN cond THEN 1 ELSE 0 END)` ou `COUNT(CASE WHEN cond THEN 1 END)`.
2. **Agrupar por coluna com `NULL`:** `GROUP BY` trata todos os `NULL`s como um **único grupo** (diferente de `=`, onde `NULL = NULL` é `UNKNOWN`).
3. **Coluna no `SELECT` fora do `GROUP BY`:** o SQLite permite, mas retorna um valor arbitrário do grupo; no PostgreSQL e no SQL padrão, lança erro de compilação (`must appear in the GROUP BY clause`).
4. **Filtro não agregado dentro do `HAVING`:** `HAVING region = 'sa-east'` até funciona se `region` estiver no `GROUP BY`, mas impede uso de índice pré-agrupamento; mova para `WHERE`.

## Conexões Obsidian
- Anterior: [[03-Agregacoes-Logica-Ternaria-e-NULLs]]
- Próximo: [[05-Subqueries-CTEs-e-EXISTS]]
- Relacionados: [[06-Padroes-Classicos-de-Entrevista-SQL]], [[00-MAPA-HackerRank-SQL-Basic]]

## Mini-Exercícios Autorais Comentados
1. **Taxa de sucesso por endpoint:** calcule `total_deliveries`, `ok_2xx` e `timeout_count` por `endpoint_id`, exibindo apenas endpoints com ao menos 2 entregas.
   - *Gabarito comentado:*
     ```sql
     SELECT
       endpoint_id,
       COUNT(*) AS total_deliveries,
       SUM(CASE WHEN http_status BETWEEN 200 AND 299 THEN 1 ELSE 0 END) AS ok_2xx,
       SUM(CASE WHEN http_status IS NULL THEN 1 ELSE 0 END) AS timeout_count
     FROM deliveries
     GROUP BY endpoint_id
     HAVING COUNT(*) >= 2;
     ```
2. **Faturamento pago vs. em aberto por cliente:** use `SUM(CASE WHEN paid_at IS NOT NULL THEN amount_cents ELSE 0 END)` no mesmo `GROUP BY customer_id`.

## Ponte Prática com `pulsehook-api` (`v0.3.0`)
Os endpoints `/api/v1/analytics/*` do `pulsehook-api` agregam contagens por status (`pending`, `delivered`, `failed`) em uma única varredura SQL usando expressões condicionais, evitando múltiplas round-trips ao PostgreSQL 16 e mantendo a latência média de ponta a ponta em `14ms` nos testes Newman E2E.
