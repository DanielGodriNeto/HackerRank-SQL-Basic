"""Catalog of 12 original progressive SQL challenges on the CloudPulse schema."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SQLChallenge:
    code: str
    module: int
    title: str
    difficulty: str
    order_sensitive: bool
    prompt: str
    solution_sql: str


CHALLENGES: tuple[SQLChallenge, ...] = (
    SQLChallenge(
        code="C01",
        module=1,
        title="Filtros compostos e precedência booleana",
        difficulty="Basic",
        order_sensitive=True,
        prompt=(
            "Liste customer_id, company_name e tier dos clientes da região 'sa-east' "
            "cujo tier seja 'pro' ou 'enterprise', ordenados por signup_date ASC e customer_id ASC."
        ),
        solution_sql="""
            SELECT customer_id, company_name, tier
            FROM customers
            WHERE region = 'sa-east'
              AND (tier = 'pro' OR tier = 'enterprise')
            ORDER BY signup_date ASC, customer_id ASC;
        """,
    ),
    SQLChallenge(
        code="C02",
        module=1,
        title="Faixa inclusiva e desempate determinístico",
        difficulty="Basic",
        order_sensitive=True,
        prompt=(
            "Retorne delivery_id, endpoint_id e latency_ms das entregas com http_status = 200 "
            "e latency_ms entre 100 e 200 inclusive, ordenadas por latency_ms DESC, delivery_id ASC."
        ),
        solution_sql="""
            SELECT delivery_id, endpoint_id, latency_ms
            FROM deliveries
            WHERE http_status = 200
              AND latency_ms BETWEEN 100 AND 200
            ORDER BY latency_ms DESC, delivery_id ASC;
        """,
    ),
    SQLChallenge(
        code="C03",
        module=2,
        title="LEFT JOIN preservando clientes sem endpoints ativos",
        difficulty="Basic",
        order_sensitive=True,
        prompt=(
            "Para todos os clientes, retorne customer_id, company_name e active_endpoints "
            "(quantidade de endpoints com is_active = 1), mantendo quem possui 0, "
            "ordenado por active_endpoints DESC, customer_id ASC."
        ),
        solution_sql="""
            SELECT
                c.customer_id,
                c.company_name,
                COUNT(e.endpoint_id) AS active_endpoints
            FROM customers c
            LEFT JOIN endpoints e
              ON e.customer_id = c.customer_id
             AND e.is_active = 1
            GROUP BY c.customer_id, c.company_name
            ORDER BY active_endpoints DESC, c.customer_id ASC;
        """,
    ),
    SQLChallenge(
        code="C04",
        module=2,
        title="SELF JOIN de pares únicos por região",
        difficulty="Intermediate",
        order_sensitive=True,
        prompt=(
            "Liste pares distintos (company_a, company_b, region) de clientes diferentes na mesma região "
            "e com o mesmo account_manager não nulo, sem espelhar pares, ordenados por region, company_a, company_b."
        ),
        solution_sql="""
            SELECT
                a.company_name AS company_a,
                b.company_name AS company_b,
                a.region
            FROM customers a
            INNER JOIN customers b
               ON a.region = b.region
              AND a.account_manager = b.account_manager
              AND a.customer_id < b.customer_id
            ORDER BY a.region ASC, company_a ASC, company_b ASC;
        """,
    ),
    SQLChallenge(
        code="C05",
        module=3,
        title="Lógica ternária (3VL) com NULL em account_manager",
        difficulty="Basic",
        order_sensitive=True,
        prompt=(
            "Retorne customer_id e company_name dos clientes cujo account_manager NÃO seja 'Clara' "
            "(incluindo clientes com account_manager NULL), ordenados por customer_id ASC."
        ),
        solution_sql="""
            SELECT customer_id, company_name
            FROM customers
            WHERE account_manager != 'Clara' OR account_manager IS NULL
            ORDER BY customer_id ASC;
        """,
    ),
    SQLChallenge(
        code="C06",
        module=3,
        title="COUNT(*) vs COUNT(coluna) e COALESCE de latência",
        difficulty="Basic",
        order_sensitive=True,
        prompt=(
            "Por endpoint_id que tenha ao menos 1 entrega, calcule total_attempts (COUNT(*)), "
            "http_responses (COUNT(http_status)) e avg_latency_ms arredondada em 1 casa "
            "(0.0 se todas forem timeout), ordenado por endpoint_id ASC."
        ),
        solution_sql="""
            SELECT
                endpoint_id,
                COUNT(*) AS total_attempts,
                COUNT(http_status) AS http_responses,
                COALESCE(ROUND(AVG(latency_ms), 1), 0.0) AS avg_latency_ms
            FROM deliveries
            GROUP BY endpoint_id
            ORDER BY endpoint_id ASC;
        """,
    ),
    SQLChallenge(
        code="C07",
        module=4,
        title="WHERE vs HAVING com janela temporal",
        difficulty="Basic",
        order_sensitive=True,
        prompt=(
            "Considerando apenas entregas em dezembro de 2026 (delivered_at >= '2026-12-01T00:00:00Z'), "
            "liste event_type e total_events apenas para tipos com total_events >= 4, "
            "ordenados por total_events DESC, event_type ASC."
        ),
        solution_sql="""
            SELECT event_type, COUNT(*) AS total_events
            FROM deliveries
            WHERE delivered_at >= '2026-12-01T00:00:00Z'
            GROUP BY event_type
            HAVING COUNT(*) >= 4
            ORDER BY total_events DESC, event_type ASC;
        """,
    ),
    SQLChallenge(
        code="C08",
        module=4,
        title="Agregação condicional de SLA (2xx, 5xx, timeouts)",
        difficulty="Intermediate",
        order_sensitive=True,
        prompt=(
            "Por tier do cliente (incluindo tiers sem entregas), calcule ok_2xx, err_5xx e timeouts "
            "(http_status IS NULL), ordenando por ok_2xx DESC, tier ASC."
        ),
        solution_sql="""
            SELECT
                c.tier,
                SUM(CASE WHEN d.http_status BETWEEN 200 AND 299 THEN 1 ELSE 0 END) AS ok_2xx,
                SUM(CASE WHEN d.http_status >= 500 THEN 1 ELSE 0 END) AS err_5xx,
                SUM(CASE WHEN d.delivery_id IS NOT NULL AND d.http_status IS NULL THEN 1 ELSE 0 END) AS timeouts
            FROM customers c
            LEFT JOIN endpoints e ON e.customer_id = c.customer_id
            LEFT JOIN deliveries d ON d.endpoint_id = e.endpoint_id
            GROUP BY c.tier
            ORDER BY ok_2xx DESC, c.tier ASC;
        """,
    ),
    SQLChallenge(
        code="C09",
        module=5,
        title="Anti-Join seguro com NOT EXISTS (sem armadilha de NULL)",
        difficulty="Intermediate",
        order_sensitive=True,
        prompt=(
            "Liste customer_id e company_name dos clientes que não possuem nenhuma entrega registrada "
            "em nenhum endpoint, usando NOT EXISTS, ordenados por customer_id ASC."
        ),
        solution_sql="""
            SELECT c.customer_id, c.company_name
            FROM customers c
            WHERE NOT EXISTS (
                SELECT 1
                FROM endpoints e
                INNER JOIN deliveries d ON d.endpoint_id = e.endpoint_id
                WHERE e.customer_id = c.customer_id
            )
            ORDER BY c.customer_id ASC;
        """,
    ),
    SQLChallenge(
        code="C10",
        module=5,
        title="CTE isolando faturamento vs entregas (evitando explosão M×N)",
        difficulty="Intermediate",
        order_sensitive=True,
        prompt=(
            "Usando CTEs, retorne customer_id, company_name, paid_cents (soma de faturas pagas) e "
            "total_deliveries de todos os clientes cujo paid_cents supere 30000, ordenados por paid_cents DESC, customer_id ASC."
        ),
        solution_sql="""
            WITH paid_totals AS (
                SELECT
                    customer_id,
                    COALESCE(SUM(CASE WHEN paid_at IS NOT NULL THEN amount_cents ELSE 0 END), 0) AS paid_cents
                FROM invoices
                GROUP BY customer_id
            ),
            delivery_totals AS (
                SELECT
                    e.customer_id,
                    COUNT(d.delivery_id) AS total_deliveries
                FROM endpoints e
                LEFT JOIN deliveries d ON d.endpoint_id = e.endpoint_id
                GROUP BY e.customer_id
            )
            SELECT
                c.customer_id,
                c.company_name,
                COALESCE(p.paid_cents, 0) AS paid_cents,
                COALESCE(dt.total_deliveries, 0) AS total_deliveries
            FROM customers c
            LEFT JOIN paid_totals p ON p.customer_id = c.customer_id
            LEFT JOIN delivery_totals dt ON dt.customer_id = c.customer_id
            WHERE COALESCE(p.paid_cents, 0) > 30000
            ORDER BY paid_cents DESC, c.customer_id ASC;
        """,
    ),
    SQLChallenge(
        code="C11",
        module=6,
        title="Última entrega por endpoint com desempate por delivery_id",
        difficulty="Intermediate",
        order_sensitive=True,
        prompt=(
            "Retorne endpoint_id, delivery_id, event_type e delivered_at da entrega mais recente "
            "de cada endpoint (em caso de empate de delivered_at, escolha o maior delivery_id), "
            "ordenado por endpoint_id ASC."
        ),
        solution_sql="""
            SELECT d1.endpoint_id, d1.delivery_id, d1.event_type, d1.delivered_at
            FROM deliveries d1
            WHERE NOT EXISTS (
                SELECT 1
                FROM deliveries d2
                WHERE d2.endpoint_id = d1.endpoint_id
                  AND (
                      d2.delivered_at > d1.delivered_at
                      OR (d2.delivered_at = d1.delivered_at AND d2.delivery_id > d1.delivery_id)
                  )
            )
            ORDER BY d1.endpoint_id ASC;
        """,
    ),
    SQLChallenge(
        code="C12",
        module=6,
        title="Divisão relacional: clientes que usaram ambos eventos críticos",
        difficulty="Intermediate",
        order_sensitive=True,
        prompt=(
            "Liste customer_id e company_name dos clientes que dispararam AMBOS os eventos "
            "'invoice.paid' e 'order.created' com http_status BETWEEN 200 AND 299, ordenados por customer_id ASC."
        ),
        solution_sql="""
            SELECT c.customer_id, c.company_name
            FROM customers c
            INNER JOIN endpoints e ON e.customer_id = c.customer_id
            INNER JOIN deliveries d ON d.endpoint_id = e.endpoint_id
            WHERE d.http_status BETWEEN 200 AND 299
              AND d.event_type IN ('invoice.paid', 'order.created')
            GROUP BY c.customer_id, c.company_name
            HAVING COUNT(DISTINCT d.event_type) = 2
            ORDER BY c.customer_id ASC;
        """,
    ),
)
