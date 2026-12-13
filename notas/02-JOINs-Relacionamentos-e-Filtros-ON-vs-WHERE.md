---
title: "Módulo 02 — JOINs, Relacionamentos e Filtros ON vs. WHERE"
module: 2
track: HackerRank-SQL-Basic
policy: Zero-Leak (100% autoral)
tags: [sql, joins, left-join, self-join, relational-algebra]
---

# Módulo 02 — `JOINs`, Relacionamentos e Filtros `ON` vs. `WHERE`

## Objetivos de Aprendizagem
- Escolher entre `INNER JOIN`, `LEFT JOIN`, `CROSS JOIN` e `SELF JOIN` conforme a cardinalidade e o requisito de negócio.
- Entender o impacto crítico de colocar filtros da tabela direita no `ON` versus no `WHERE` em um `LEFT JOIN`.
- Prevenir explosão cartesiana acidental em relacionamentos `1:N` com `M:N` encadeados.

## Matriz Comparativa de `JOINs`

| Tipo de Join | Preserva linhas sem match da esquerda? | Preserva linhas sem match da direita? | Caso de Uso Típico |
| :--- | :---: | :---: | :--- |
| `INNER JOIN` | Não | Não | Somente pares válidos em ambos os lados |
| `LEFT [OUTER] JOIN` | **Sim** (direita vira `NULL`) | Não | Listar todos os clientes mesmo sem entregas |
| `CROSS JOIN` | Produto cartesiano (`A × B`) | Produto cartesiano (`A × B`) | Matriz de combinações (calendário × plano) |
| `SELF JOIN` | Conforme tipo usado (`INNER`/`LEFT`) | Conforme tipo usado | Hierarquias (`manager_id`) ou comparação entre pares |

## `ON` vs. `WHERE` no `LEFT JOIN` (Diferença Crítica)

```sql
-- CORRETO quando queremos TODOS os clientes e apenas contar entregas 5xx:
-- O filtro de status fica no ON, preservando clientes sem falhas (com NULL à direita).
SELECT c.customer_id, c.company_name, d.delivery_id
FROM customers c
LEFT JOIN endpoints e ON e.customer_id = c.customer_id
LEFT JOIN deliveries d ON d.endpoint_id = e.endpoint_id
                      AND d.http_status >= 500;

-- ARMADILHA: mover d.http_status >= 500 para o WHERE elimina todas as linhas
-- onde d.http_status é NULL, convertendo o LEFT JOIN em INNER JOIN.
```

## `SELF JOIN` Sem Auto-Pareamento

```sql
-- Pares distintos de clientes na mesma região e mesmo tier
SELECT a.company_name AS client_a, b.company_name AS client_b, a.region
FROM customers a
INNER JOIN customers b
   ON a.region = b.region
  AND a.tier = b.tier
  AND a.customer_id < b.customer_id;
```
Usar `a.customer_id < b.customer_id` evita tanto o pareamento de um registro consigo mesmo (`A-A`) quanto pares espelhados (`A-B` e `B-A`).

## Fluxo de Decisão: `ON` vs. `WHERE` no `LEFT JOIN`

```mermaid
flowchart TD
    Q["Filtro envolve coluna da tabela da direita?"] -->|Não| W["Colocar no WHERE normalmente"]
    Q -->|Sim| K{"Precisa preservar linhas da esquerda sem match?"}
    K -->|Sim| ON["Colocar no ON do LEFT JOIN"]
    K -->|Não| INNER["Usar INNER JOIN ou filtrar no WHERE"]
```

## Pegadinhas Clássicas de Prova
1. **Filtro na tabela direita no `WHERE`:** escrever `LEFT JOIN deliveries d ... WHERE d.http_status = 200` elimina todas as linhas com `d.http_status IS NULL`, anulando o `LEFT JOIN`.
2. **Duplicação silenciosa em múltiplos `JOIN`s:** juntar `customers -> endpoints (1:N)` e `customers -> invoices (1:M)` na mesma query gera produto cartesiano parcial `N × M` por cliente, inflando `SUM(amount_cents)`! Agregue cada ramo em CTEs separadas antes de juntar.
3. **`JOIN` sem condição de unicidade:** fazer `SELF JOIN` sem `a.id < b.id` produz auto-pares `(A, A)` e pares espelhados `(A, B)` + `(B, A)`.

## Conexões Obsidian
- Anterior: [[01-SELECT-WHERE-ORDER-BY-e-Filtros]]
- Próximo: [[03-Agregacoes-Logica-Ternaria-e-NULLs]]
- Relacionados: [[06-Padroes-Classicos-de-Entrevista-SQL]], [[00-MAPA-HackerRank-SQL-Basic]]

## Mini-Exercícios Autorais Comentados
1. **Preservar clientes inativos:** liste todas as empresas (`company_name`) e a quantidade de endpoints ativos (`is_active = 1`), exibindo `0` para empresas sem endpoints ativos.
   - *Gabarito comentado:* coloque `e.is_active = 1` dentro do `ON` do `LEFT JOIN`, não no `WHERE`, e use `COUNT(e.endpoint_id)`.
2. **Pares de clientes na mesma região:** encontre pares únicos `(company_a, company_b)` na região `'us-east'` sem repetir o par invertido.
   - *Gabarito comentado:* faça `INNER JOIN` de `customers` consigo mesma com `a.region = 'us-east' AND b.region = 'us-east' AND a.customer_id < b.customer_id`.

## Ponte Prática com `pulsehook-api` (`v0.3.0`)
Nos adapters SQLAlchemy 2.0 async do `pulsehook-api`, consultas que cruzam webhooks/tasks com registros de entrega usam `outerjoin(..., onclause=...)` mantendo filtros opcionais na cláusula `ON`, garantindo que endpoints recém-criados sem entregas ainda apareçam nos painéis de saúde sem serem descartados por um `WHERE` restritivo.
