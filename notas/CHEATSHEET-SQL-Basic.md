# Cheatsheet — HackerRank SQL (Basic) · Revisão de 1 Página

> **Política Zero Leak:** síntese 100% autoral do syllabus público oficial.

## 1. Ordem Lógica de Execução
1. `FROM` / `JOIN` (define o conjunto de origem)
2. `WHERE` (filtra linhas; **não enxerga aliases do `SELECT`**)
3. `GROUP BY` (agrupa linhas; todos os `NULL`s caem juntos)
4. `HAVING` (filtra grupos agregados; aceita `COUNT()`, `SUM()`, etc.)
5. `SELECT` (projeta colunas e cria aliases)
6. `DISTINCT` (deduplica projeção)
7. `ORDER BY` (ordena resultado; **sempre inclua tie-breaker único com `LIMIT`**)
8. `LIMIT` / `OFFSET`

## 2. `JOINs` & `ON` vs. `WHERE`
- `LEFT JOIN B ON B.id = A.id AND B.active = 1`: preserva linhas de `A` sem match (com `NULL` à direita).
- Mover `B.active = 1` para o `WHERE` transforma silenciosamente o `LEFT JOIN` em `INNER JOIN`.
- `SELF JOIN` sem repetições: `a.id < b.id`.
- Nunca junte dois ramos `1:N` paralelos diretamente antes de agregar; isole cada ramo em CTEs.

## 3. `NULL` & Lógica Ternária (3VL)
- `NULL = NULL`, `NULL != 'X'`, `NULL > 0` avaliam para **`UNKNOWN`** (descartado pelo `WHERE`).
- Use `IS NULL` / `IS NOT NULL` (ou `IS DISTINCT FROM` / `IS NOT` no SQLite).
- `COUNT(*)` conta linhas (`0` em conjunto vazio); `COUNT(col)` e `COUNT(DISTINCT col)` ignoram `NULL`.
- `SUM(col)`, `AVG(col)`, `MIN(col)`, `MAX(col)` ignoram `NULL` e retornam **`NULL` em conjunto vazio**.
- Proteções: `COALESCE(SUM(x), 0)` e `NULLIF(divisor, 0)`.

## 4. `GROUP BY`, `HAVING` & Agregação Condicional
- `SUM(CASE WHEN cond THEN 1 ELSE 0 END)` ou `COUNT(CASE WHEN cond THEN 1 END)`.
- Nunca use `COUNT(CASE WHEN cond THEN 1 ELSE 0 END)` (conta `0` como não-nulo!).

## 5. Subqueries, CTEs & `EXISTS`
- `x NOT IN (SELECT y ...)` retorna **0 linhas** se a subquery produzir qualquer `NULL`. Use `NOT EXISTS`.
- Prefira CTEs (`WITH`) para separar agregações e tornar filtros sobre totais legíveis.

## 6. Padrões Clássicos de Entrevista
- **Anti-Join:** `LEFT JOIN b ON ... WHERE b.pk IS NULL` ou `WHERE NOT EXISTS (...)`.
- **Top-1 por grupo determinístico:** `NOT EXISTS` comparando `(timestamp, id)`.
- **Divisão relacional ("todos de N itens"):** `WHERE col IN (...) GROUP BY entity HAVING COUNT(DISTINCT col) = N`.
