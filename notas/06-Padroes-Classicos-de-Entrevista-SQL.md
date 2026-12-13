---
title: "Módulo 06 — Padrões Clássicos de Entrevista SQL"
module: 6
track: HackerRank-SQL-Basic
policy: Zero-Leak (100% autoral)
tags: [sql, interview-patterns, anti-join, top-n, deduplication]
---

# Módulo 06 — Padrões Clássicos de Entrevista SQL

## Objetivos de Aprendizagem
- Dominar os 5 padrões recorrentes de SQL em provas e entrevistas técnicas sem depender de extensões proprietárias.
- Resolver **Top-N por grupo**, **Anti-Join**, **Deduplicação**, **Comparação entre pares** e **Agregação com preservação de zeros**.
- Garantir resultados determinísticos sob empates.

## Os 5 Padrões Fundamentais

### 1. Anti-Join (Registros sem correspondência)
```sql
-- Endpoints que nunca receberam nenhuma entrega
SELECT e.endpoint_id, e.target_url
FROM endpoints e
LEFT JOIN deliveries d ON d.endpoint_id = e.endpoint_id
WHERE d.delivery_id IS NULL;
```
Alternativa igualmente segura: `WHERE NOT EXISTS (SELECT 1 FROM deliveries d WHERE d.endpoint_id = e.endpoint_id)`.

### 2. Top-N Global com Desempate Determinístico
```sql
SELECT customer_id, company_name, signup_date
FROM customers
ORDER BY signup_date ASC, customer_id ASC
LIMIT 3;
```

### 3. Top-1 por Grupo (Compatível com SQL Básico sem Window Functions)
```sql
-- Última entrega por endpoint usando subquery correlacionada / MAX
SELECT d.*
FROM deliveries d
INNER JOIN (
  SELECT endpoint_id, MAX(delivered_at) AS latest_at
  FROM deliveries
  GROUP BY endpoint_id
) latest
  ON latest.endpoint_id = d.endpoint_id
 AND latest.latest_at = d.delivered_at;
```

### 4. Preservar Grupos Vazios (Dimensão à Esquerda)
Quando um relatório pede contagem por cliente incluindo quem tem `0`, comece o `FROM` em `customers`, faça `LEFT JOIN` para `endpoints`/`deliveries` e use `COUNT(d.delivery_id)` — nunca `COUNT(*)`, pois a linha `NULL` gerada pelo `LEFT JOIN` seria contada como `1`.

### 5. Divisão Relacional ("Clientes que usam TODOS os eventos críticos")
```sql
SELECT e.customer_id
FROM endpoints e
INNER JOIN deliveries d ON d.endpoint_id = e.endpoint_id
WHERE d.event_type IN ('invoice.paid', 'order.created')
GROUP BY e.customer_id
HAVING COUNT(DISTINCT d.event_type) = 2;
```

## Mapa dos Padrões de Entrevista

```mermaid
flowchart TD
    P["Problema Clássico SQL"] --> A["Sem match? -> Anti-Join (LEFT JOIN + IS NULL / NOT EXISTS)"]
    P --> B["Maior por categoria? -> MAX + JOIN ou Correlated NOT EXISTS"]
    P --> C["Top-N global? -> ORDER BY ... tie-breaker LIMIT N"]
    P --> D["Todos os itens de uma lista? -> GROUP BY + HAVING COUNT(DISTINCT)"]
```

## Pegadinhas Clássicas de Prova
1. **Top-1 por grupo com empate:** fazer `INNER JOIN` em `MAX(delivered_at)` retorna **todas** as linhas empatadas no mesmo timestamp máximo; se quiser exatamente 1 linha por grupo, desempate por `MAX(delivery_id)` ou `NOT EXISTS` com critério composto `(delivered_at, delivery_id)`.
2. **Anti-Join com tabela filtrada no `WHERE`:** em `LEFT JOIN deliveries d ... WHERE d.delivery_id IS NULL`, qualquer filtro adicional de `d` (ex.: `d.http_status >= 500`) deve estar no `ON`, jamais no `WHERE`.
3. **Divisão relacional sem `DISTINCT`:** `HAVING COUNT(d.event_type) = 2` falha se um cliente disparar `'invoice.paid'` duas vezes e nunca disparar `'order.created'`. Exige `COUNT(DISTINCT d.event_type) = 2`.

## Conexões Obsidian
- Anterior: [[05-Subqueries-CTEs-e-EXISTS]]
- Mapa Global: [[00-MAPA-HackerRank-SQL-Basic]]
- Relacionados: [[Entrevista-Ingles-e-Projetos]], [[CHEATSHEET-SQL-Basic]]

## Mini-Exercícios Autorais Comentados
1. **Última entrega de cada endpoint com desempate determinístico:** quando houver duas entregas no mesmo `delivered_at`, selecione a de maior `delivery_id`.
   - *Gabarito comentado:* use `NOT EXISTS` verificando se existe outro registro `d2` do mesmo `endpoint_id` com `(d2.delivered_at > d1.delivered_at) OR (d2.delivered_at = d1.delivered_at AND d2.delivery_id > d1.delivery_id)`.
2. **Clientes com faturas abertas mas sem nenhuma entrega `5xx`:** combine `EXISTS` (fatura com `paid_at IS NULL`) e `NOT EXISTS` (`http_status >= 500`).

## Ponte Prática com `pulsehook-api` (`v0.3.0`)
A combinação de desempate determinístico por `(timestamp, id)` e anti-joins seguros traduz diretamente o padrão usado nos repositórios PostgreSQL do `pulsehook-api`, onde entregas pendentes de reprocessamento e paginação por cursor exigem ordenação total sem ambiguidade sob empates de timestamp.
