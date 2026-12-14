# HackerRank SQL (Basic) — Zero-Leak Study Vault, SQLite WASM Lab & 60k Benchmark

[![HackerRank SQL (Basic) — ID FD42FBE736E7](https://img.shields.io/badge/HackerRank-SQL_(Basic)_·_FD42FBE736E7-00EA64?style=for-the-badge&logo=hackerrank&logoColor=white)](https://www.hackerrank.com/certificates/fd42fbe736e7)
[![SQLite Lab Tests](https://img.shields.io/badge/pytest-17%2F17_passing-10b981?style=for-the-badge&logo=pytest&logoColor=white)](lab/test_queries.py)
[![Benchmark 60k](https://img.shields.io/badge/SQLite_60k_Benchmark-up_to_76.8x-f59e0b?style=for-the-badge&logo=sqlite&logoColor=white)](lab/BENCHMARK-RESULTS.md)

<p align="left">
  <a href="https://www.hackerrank.com/certificates/fd42fbe736e7">
    <img src="assets/badge.svg" alt="HackerRank Certified SQL (Basic) — ID FD42FBE736E7" width="380">
  </a>
</p>

> **Estado (2026-12-13):** concluído. Próximo passo: verificar com o usuário.

> **Política Zero Leak:** este repositório **não reproduz, vaza ou parafraseia questões reais da prova**. Todo o schema **CloudPulse**, os 12 desafios práticos, a suíte de testes, o benchmark de 60.000 linhas e as 18 questões do simulado são **100% autorais** sobre o syllabus público oficial.

---

## Certificado Oficial Verificável

![Certificado HackerRank SQL (Basic)](assets/hackerrank-sql-basic-certificate.png)

- **Credencial:** HackerRank Skill Certificate — **SQL (Basic)** (`ID: FD42FBE736E7`)
- **Verificação online:** https://www.hackerrank.com/certificates/fd42fbe736e7
- **PDF oficial:** [assets/hackerrank-sql-basic-certificate.pdf](assets/hackerrank-sql-basic-certificate.pdf)

---

## Métricas Reais Medidas

### 1. Suíte Executável (`lab/test_queries.py`)
- **Engine:** SQLite `3.50.4` (`:memory:` a partir de [`lab/schema_seed.sql`](lab/schema_seed.sql))
- **Resultado:** **`17/17` testes passando (`0.14s`)** cobrindo os **12 desafios autorais (`C01`–`C12`)** e 5 testes dedicados de edge cases (`NOT IN` com `NULL` retornando 0 linhas vs. `NOT EXISTS`, `LEFT JOIN` com filtro no `ON` vs. `WHERE`, `COUNT(*)` vs. `COUNT(col)` / `AVG`, `SUM()` em conjunto vazio retornando `NULL` vs. `COALESCE`, e desempate determinístico).

### 2. Benchmark de 60.000 Linhas (`lab/benchmark_50k.py` · `EXPLAIN QUERY PLAN`)
Dataset determinístico (`Random(42)`) com `200` clientes, `600` endpoints e **`60,000` deliveries** (`ANALYZE` executado antes e depois dos índices; mediana de `15` execuções):

| Workload | Sem Índices (Mediana) | Com Índices (Mediana) | Speedup | Plano Antes -> Depois |
| :--- | :---: | :---: | :---: | :--- |
| **W1:** Seletiva `endpoint_id + http_status = 500 + ORDER BY delivered_at DESC LIMIT 25` | `1.552 ms` | `0.020 ms` | **76.8x** | `SCAN deliveries; USE TEMP B-TREE FOR ORDER BY` -> `SEARCH deliveries USING INDEX ix_deliveries_ep_status_dt` |
| **W2:** Agregação SLA por `event_type` em janela de 48h | `3.383 ms` | `0.755 ms` | **4.5x** | `SCAN deliveries; USE TEMP B-TREE FOR GROUP BY` -> `SEARCH deliveries USING COVERING INDEX ix_deliveries_dt_event_status_lat` |
| **W3:** `JOIN` 3 tabelas filtrando falhas `>= 500` recentes por região | `2.914 ms` | `0.345 ms` | **8.5x** | `SCAN d` -> `SEARCH` via covering indexes nas 3 tabelas |

Relatório completo com todos os planos `EXPLAIN QUERY PLAN`: [lab/BENCHMARK-RESULTS.md](lab/BENCHMARK-RESULTS.md).

> **Limites explícitos:** o benchmark mede consultas analíticas e seletivas sobre um dataset sintético local em SQLite `:memory:` (`60,000` linhas); em produção distribuída (como o PostgreSQL 16 do [`pulsehook-api`](https://github.com/DanielGodriNeto/pulsehook-api)), I/O em disco, concorrência MVCC e *buffer cache* alteram os tempos absolutos.

---

## O Que Tem Neste Repositório

- **[`mapa-interativo.html`](mapa-interativo.html)** — Aplicação *Blueprint Mono* em HTML único com:
  1. **Grafo SVG clicável** dos 6 módulos + progresso salvo em `localStorage`;
  2. **SQLite Playground real em WebAssembly (`sql.js`)** contra o schema **CloudPulse** + inspetor de tabelas + `EXPLAIN QUERY PLAN` + **Juiz Automático** para os 12 desafios;
  3. **Simulado conceitual de 18 questões autorais** com **Prova Cronometrada (12 min)** e filtro *"Só o que errei"*.
- **[`notas/00-MAPA-HackerRank-SQL-Basic.md`](notas/00-MAPA-HackerRank-SQL-Basic.md)** — MOC Obsidian com diagrama Mermaid global e `[[wikilinks]]`.
- **[`notas/CHEATSHEET-SQL-Basic.md`](notas/CHEATSHEET-SQL-Basic.md)** — Resumo de 1 página para revisão rápida.
- **[`notas/anki-sql-basic.csv`](notas/anki-sql-basic.csv)** — Deck com **30 flashcards** (`Front,Back,Tags`) pronto para Anki.
- **[`notas/Entrevista-Ingles-e-Projetos.md`](notas/Entrevista-Ingles-e-Projetos.md)** — 10 perguntas técnicas em inglês com respostas modelo + ponte real com `pulsehook-api` (`v0.3.0`).

### Módulos Atômicos (`notas/`)
| # | Módulo | Foco Principal | Nota Obsidian |
| :---: | :--- | :--- | :--- |
| 01 | `SELECT`, `WHERE` & `ORDER BY` | Ordem lógica vs. léxica, precedência booleana, paginação | [01-SELECT-WHERE-ORDER-BY-e-Filtros.md](notas/01-SELECT-WHERE-ORDER-BY-e-Filtros.md) |
| 02 | `JOINs` & `ON` vs. `WHERE` | `INNER`, `LEFT`, `SELF JOIN`, preservação de não-matches | [02-JOINs-Relacionamentos-e-Filtros-ON-vs-WHERE.md](notas/02-JOINs-Relacionamentos-e-Filtros-ON-vs-WHERE.md) |
| 03 | Agregações & Lógica Ternária | 3VL (`UNKNOWN`), `COUNT(*)` vs. `COUNT(col)`, `COALESCE`/`NULLIF` | [03-Agregacoes-Logica-Ternaria-e-NULLs.md](notas/03-Agregacoes-Logica-Ternaria-e-NULLs.md) |
| 04 | `GROUP BY` & `HAVING` | Pré vs. pós-agrupamento, `SUM(CASE WHEN ... END)` | [04-GROUP-BY-HAVING-e-Agregacao-Condicional.md](notas/04-GROUP-BY-HAVING-e-Agregacao-Condicional.md) |
| 05 | Subqueries, CTEs & `EXISTS` | Isolamento M×N em `WITH`, `NOT EXISTS` vs. `NOT IN` | [05-Subqueries-CTEs-e-EXISTS.md](notas/05-Subqueries-CTEs-e-EXISTS.md) |
| 06 | Padrões Clássicos de Entrevista | Anti-Join, Top-1 por grupo com desempate, divisão relacional | [06-Padroes-Classicos-de-Entrevista-SQL.md](notas/06-Padroes-Classicos-de-Entrevista-SQL.md) |

### Desafios do Laboratório (`lab/challenges.py`)
| Código | Módulo | Título |
| :---: | :---: | :--- |
| `C01` | M01 | Filtros compostos e precedência booleana |
| `C02` | M01 | Faixa inclusiva e desempate determinístico |
| `C03` | M02 | `LEFT JOIN` preservando clientes sem endpoints ativos |
| `C04` | M02 | `SELF JOIN` de pares únicos por região |
| `C05` | M03 | Lógica ternária (3VL) com `NULL` em `account_manager` |
| `C06` | M03 | `COUNT(*)` vs `COUNT(coluna)` e `COALESCE` de latência |
| `C07` | M04 | `WHERE` vs `HAVING` com janela temporal |
| `C08` | M04 | Agregação condicional de SLA (`2xx`, `5xx`, timeouts) |
| `C09` | M05 | Anti-Join seguro com `NOT EXISTS` |
| `C10` | M05 | CTE isolando faturamento vs. entregas |
| `C11` | M06 | Última entrega por endpoint com desempate |
| `C12` | M06 | Divisão relacional: ambos eventos críticos `2xx` |

---

## Como Executar Localmente

```bash
# 1. Validar todos os 12 desafios e edge cases (17 testes)
pytest -v lab/test_queries.py

# 2. Reproduzir o benchmark de 60.000 linhas com EXPLAIN QUERY PLAN
python lab/benchmark_50k.py

# 3. Abrir o mapa interativo com SQLite WASM no navegador
python -m http.server 8787
# Acesse http://localhost:8787/mapa-interativo.html
```
