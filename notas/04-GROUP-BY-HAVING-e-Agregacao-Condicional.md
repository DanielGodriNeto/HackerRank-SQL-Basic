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
