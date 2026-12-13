---
title: "00 — Mapa Global (MOC): HackerRank SQL (Basic)"
type: moc
credential_id: FD42FBE736E7
verify_url: https://www.hackerrank.com/certificates/fd42fbe736e7
policy: Zero-Leak (100% autoral)
tags: [moc, sql, hackerrank, sqlite, obsidian]
---

# 00 — Mapa Global: HackerRank SQL (Basic)

> **Política Zero Leak:** todo o conteúdo deste cofre foi criado de forma 100% autoral sobre o syllabus público oficial, sem reproduzir ou parafrasear questões reais da prova.

## Credencial Verificável
- **Certificação:** HackerRank SQL (Basic)
- **ID:** `FD42FBE736E7`
- **Verificação oficial:** https://www.hackerrank.com/certificates/fd42fbe736e7
- **Certificado local:** `../assets/hackerrank-sql-basic-certificate.pdf` e `../assets/hackerrank-sql-basic-certificate.png`

## Arquitetura do Estudo (Mermaid)

```mermaid
flowchart LR
    MOC["00-MAPA MOC"] --> M01["01 SELECT / WHERE / ORDER BY"]
    M01 --> M02["02 JOINs & ON vs WHERE"]
    M02 --> M03["03 Agregações & Lógica 3VL"]
    M03 --> M04["04 GROUP BY / HAVING"]
    M04 --> M05["05 Subqueries / CTEs / EXISTS"]
    M05 --> M06["06 Padrões de Entrevista"]
    M06 --> LAB["lab/ (12 Desafios + pytest + 60k Benchmark)"]
    M06 --> APP["mapa-interativo.html (sql.js WASM + Judge + Quiz)"]
    MOC --> CS["CHEATSHEET-SQL-Basic"]
    MOC --> ANKI["anki-sql-basic.csv (30 cards)"]
    MOC --> INT["Entrevista-Ingles-e-Projetos"]
```

## Módulos Atômicos
1. [[01-SELECT-WHERE-ORDER-BY-e-Filtros]]
2. [[02-JOINs-Relacionamentos-e-Filtros-ON-vs-WHERE]]
3. [[03-Agregacoes-Logica-Ternaria-e-NULLs]]
4. [[04-GROUP-BY-HAVING-e-Agregacao-Condicional]]
5. [[05-Subqueries-CTEs-e-EXISTS]]
6. [[06-Padroes-Classicos-de-Entrevista-SQL]]

## Síntese, Prática e Carreira
- [[CHEATSHEET-SQL-Basic]] — guia rápido de 1 página para revisão de véspera.
- `anki-sql-basic.csv` — deck de 30 flashcards de repetição espaçada.
- [[Entrevista-Ingles-e-Projetos]] — 10 perguntas técnicas em inglês + ponte real com `pulsehook-api` (`v0.3.0`).
- `../lab/schema_seed.sql` & `../lab/test_queries.py` — 12 desafios autorais + suíte `pytest` (`17/17` passando).
- `../lab/benchmark_50k.py` & `../lab/BENCHMARK-RESULTS.md` — benchmark medido de 60.000 linhas com `EXPLAIN QUERY PLAN`.
- `../mapa-interativo.html` — aplicação Blueprint Mono com SQLite WASM (`sql.js`), Juiz Automático e Prova Cronometrada.
