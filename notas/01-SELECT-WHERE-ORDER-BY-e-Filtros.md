---
title: "Módulo 01 — SELECT, WHERE, ORDER BY e Filtros Compostos"
module: 1
track: HackerRank-SQL-Basic
policy: Zero-Leak (100% autoral)
tags: [sql, select, where, order-by, pagination]
---

# Módulo 01 — `SELECT`, `WHERE`, `ORDER BY` e Filtros Compostos

## Objetivos de Aprendizagem
- Distinguir a **ordem léxica** (como escrevemos a query) da **ordem lógica de execução** (como o motor SQL avalia cada cláusula).
- Construir filtros booleanos seguros usando parênteses explícitos para evitar ambiguidade de precedência entre `AND`, `OR` e `NOT`.
- Dominar operadores de faixa e padrão (`BETWEEN`, `IN`, `LIKE`, `GLOB`) e entender por que `LIMIT/OFFSET` degrada em páginas profundas frente à paginação por cursor (*keyset*).

## Ordem Léxica vs. Ordem Lógica de Execução

| Ordem | Cláusula | Papel Real no Motor SQL | Alias do `SELECT` disponível? |
| :---: | :--- | :--- | :---: |
| 1 | `FROM` / `JOIN` | Define e combina o conjunto de linhas de origem | Não |
| 2 | `WHERE` | Filtra linhas individuais antes de agrupar | Não |
| 3 | `GROUP BY` | Agrupa linhas em baldes por chave | Não (em SQL padrão) |
| 4 | `HAVING` | Filtra grupos após agregação | Não (em SQL padrão) |
| 5 | `SELECT` | Projeta colunas, expressões e define aliases | Sim (a partir daqui) |
| 6 | `DISTINCT` | Remove duplicatas da projeção | Sim |
| 7 | `ORDER BY` | Ordena o resultado final | Sim |
| 8 | `LIMIT` / `OFFSET` | Fatia a janela de saída | Sim |

> Por causa dessa ordem, usar um alias criado no `SELECT` dentro do `WHERE` falha em SQL padrão (`no such column`), pois o `WHERE` executa antes do `SELECT`.

## Operadores de Filtro e Exemplos Autorais (Schema CloudPulse)

```sql
-- 1. Precedência explícita: AND liga mais forte que OR
SELECT customer_id, company_name, tier, region
FROM customers
WHERE region = 'sa-east'
  AND (tier = 'pro' OR tier = 'enterprise');

-- 2. BETWEEN é inclusivo nas duas pontas [a, b]
SELECT delivery_id, http_status, latency_ms
FROM deliveries
WHERE latency_ms BETWEEN 120 AND 300
  AND event_type IN ('invoice.paid', 'order.created')
ORDER BY latency_ms DESC, delivery_id ASC
LIMIT 10;

-- 3. LIKE (% = zero ou mais chars, _ = exatamente 1 char)
SELECT endpoint_id, target_url
FROM endpoints
WHERE target_url LIKE 'https://%/webhooks/%'
  AND is_active = 1;
```

### Desempate Determinístico no `ORDER BY`
Sempre que uma query usa `LIMIT`, a ordenação precisa de um critério de desempate único (como `delivery_id ASC`). Sem ele, dois registros com o mesmo `latency_ms` podem trocar de posição entre execuções ou após mudanças físicas de armazenamento.

## Diagrama de Execução Lógica

```mermaid
flowchart LR
    FROM["1. FROM / JOIN"] --> WHERE["2. WHERE (linhas)"]
    WHERE --> GROUP["3. GROUP BY"]
    GROUP --> HAVING["4. HAVING (grupos)"]
    HAVING --> SELECT["5. SELECT (aliases)"]
    SELECT --> DISTINCT["6. DISTINCT"]
    DISTINCT --> ORDER["7. ORDER BY"]
    ORDER --> LIMIT["8. LIMIT / OFFSET"]
```

## Pegadinhas Clássicas de Prova
1. **`AND` antes de `OR` sem parênteses:** `WHERE a = 1 AND b = 2 OR c = 3` equivale a `(a = 1 AND b = 2) OR c = 3`, vazando registros com `c = 3` mesmo quando `a != 1`.
2. **`BETWEEN` invertido (`BETWEEN 300 AND 100`):** não gera erro, mas retorna **zero linhas** porque equivale a `col >= 300 AND col <= 100`.
3. **Strings no `LIKE` com `_`:** `_` casa qualquer único caractere; se o texto literal tiver `_` (ex.: `user_1`), escape com `ESCAPE '\'` (`LIKE 'user\_%' ESCAPE '\'`).
4. **`ORDER BY` + `OFFSET` em páginas grandes:** `OFFSET 50000` força o banco a ler e descartar 50.000 linhas antes de retornar a página; prefira *keyset pagination* com `(created_at, id) < (?, ?)`.

## Conexões Obsidian
- Anterior: [[00-MAPA-HackerRank-SQL-Basic]]
- Próximo: [[02-JOINs-Relacionamentos-e-Filtros-ON-vs-WHERE]]
- Relacionados: [[03-Agregacoes-Logica-Ternaria-e-NULLs]], [[CHEATSHEET-SQL-Basic]]

## Mini-Exercícios Autorais Comentados
1. **Filtro combinado com ordenação determinística:** liste `delivery_id`, `event_type` e `latency_ms` das entregas com `http_status = 200` e `latency_ms > 150`, ordenadas da maior latência para a menor e desempatando pelo menor `delivery_id`, limitando a 5 linhas.
   - *Gabarito comentado:*
     ```sql
     SELECT delivery_id, event_type, latency_ms
     FROM deliveries
     WHERE http_status = 200 AND latency_ms > 150
     ORDER BY latency_ms DESC, delivery_id ASC
     LIMIT 5;
     ```
2. **Faixa de faturas pagas:** retorne `invoice_id` e `amount_cents` das faturas pagas (`paid_at IS NOT NULL`) com valor entre `10000` e `50000` centavos inclusive.
   - *Gabarito comentado:* `BETWEEN 10000 AND 50000` é inclusivo e evita repetir a coluna.

## Ponte Prática com `pulsehook-api` (`v0.3.0`)
No projeto **PulseHook API** (`v0.3.0` em PostgreSQL 16), a listagem de tasks substituiu `OFFSET` por **keyset pagination** `(created_at, id) < ($1, $2) ORDER BY created_at DESC, id DESC LIMIT 21`. Em um benchmark medido com **50.000 linhas** (`EXPLAIN (ANALYZE, BUFFERS)`), o uso do índice composto `ix_tasks_created_id_desc` reduziu a consulta de `6.012 ms` (`1,180` buffers) para `0.053 ms` (`5` buffers) — **113.4x mais rápido**.
