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
