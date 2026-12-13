PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS deliveries;
DROP TABLE IF EXISTS endpoints;
DROP TABLE IF EXISTS invoices;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    company_name TEXT NOT NULL,
    tier TEXT NOT NULL CHECK (tier IN ('starter', 'pro', 'enterprise')),
    region TEXT NOT NULL,
    signup_date TEXT NOT NULL,
    account_manager TEXT
);

CREATE TABLE endpoints (
    endpoint_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    target_url TEXT NOT NULL,
    is_active INTEGER NOT NULL CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL
);

CREATE TABLE deliveries (
    delivery_id INTEGER PRIMARY KEY,
    endpoint_id INTEGER NOT NULL REFERENCES endpoints(endpoint_id),
    event_type TEXT NOT NULL,
    http_status INTEGER,
    latency_ms INTEGER,
    payload_bytes INTEGER NOT NULL,
    retry_count INTEGER NOT NULL DEFAULT 0,
    delivered_at TEXT NOT NULL
);

CREATE TABLE invoices (
    invoice_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    billing_month TEXT NOT NULL,
    amount_cents INTEGER NOT NULL,
    paid_at TEXT
);

INSERT INTO customers (customer_id, slug, company_name, tier, region, signup_date, account_manager) VALUES
    (1, 'acme-pay',        'Acme Payments',    'enterprise', 'sa-east', '2026-01-10', 'Clara'),
    (2, 'orbit-logistics', 'Orbit Logistics',  'pro',        'sa-east', '2026-01-10', 'Bruno'),
    (3, 'nova-retail',     'Nova Retail',      'pro',        'us-east', '2026-02-05', NULL),
    (4, 'kuro-fintech',    'Kuro Fintech',     'enterprise', 'us-east', '2026-03-12', 'Clara'),
    (5, 'solaris-health',  'Solaris Health',   'starter',    'eu-west', '2026-04-01', NULL),
    (6, 'vortex-media',    'Vortex Media',     'starter',    'sa-east', '2026-05-18', 'Bruno'),
    (7, 'atlas-cloud',     'Atlas Cloud',      'pro',        'eu-west', '2026-06-20', 'Bruno'),
    (8, 'zenith-labs',     'Zenith Labs',      'starter',    'us-east', '2026-07-01', NULL);

INSERT INTO endpoints (endpoint_id, customer_id, target_url, is_active, created_at) VALUES
    (101, 1, 'https://hooks.acmepay.example/webhooks/orders',     1, '2026-01-11'),
    (102, 1, 'https://legacy.acmepay.example/webhooks/billing',   0, '2026-01-15'),
    (103, 2, 'https://api.orbitlog.example/webhooks/shipping',    1, '2026-01-20'),
    (104, 3, 'https://events.novaretail.example/webhooks/cart',   1, '2026-02-06'),
    (105, 4, 'https://core.kurofin.example/webhooks/settlement',  1, '2026-03-15'),
    (106, 5, 'https://ingest.solaris.example/webhooks/lab',       0, '2026-04-05'),
    (107, 7, 'https://edge.atlascloud.example/webhooks/deploy',   1, '2026-06-22'),
    (108, 4, 'https://backup.kurofin.example/webhooks/audit',     1, '2026-07-10');

INSERT INTO deliveries (delivery_id, endpoint_id, event_type, http_status, latency_ms, payload_bytes, retry_count, delivered_at) VALUES
    (1001, 101, 'invoice.paid',   200,  85,  1420, 0, '2026-12-01T10:00:00Z'),
    (1002, 101, 'order.created',  200, 120,  2100, 0, '2026-12-02T11:15:00Z'),
    (1003, 101, 'invoice.paid',   202,  95,  1510, 0, '2026-12-03T14:20:00Z'),
    (1004, 102, 'invoice.paid',   500, 410,  1390, 2, '2026-11-28T09:00:00Z'),
    (1005, 103, 'order.created',  200, 180,  3200, 0, '2026-12-01T12:00:00Z'),
    (1006, 103, 'order.created',  503, 620,  3180, 3, '2026-12-04T16:40:00Z'),
    (1007, 103, 'webhook.ping',   200,  45,   256, 0, '2026-12-05T08:30:00Z'),
    (1008, 104, 'order.created',  200, 210,  1980, 0, '2026-12-02T09:10:00Z'),
    (1009, 104, 'invoice.paid',   NULL, NULL, 1750, 3, '2026-12-03T19:00:00Z'),
    (1010, 104, 'user.suspended', 429, 310,   940, 1, '2026-12-06T10:05:00Z'),
    (1011, 105, 'invoice.paid',   200, 180,  2450, 0, '2026-12-02T15:00:00Z'),
    (1012, 105, 'order.created',  500, 740,  2890, 2, '2026-12-05T18:45:00Z'),
    (1013, 105, 'invoice.paid',   502, 510,  2410, 1, '2026-12-08T21:00:00Z'),
    (1014, 105, 'webhook.ping',   200,  60,   256, 0, '2026-12-08T21:00:00Z'),
    (1015, 107, 'order.created',  200, 140,  1640, 0, '2026-12-04T07:20:00Z'),
    (1016, 107, 'webhook.ping',   NULL, NULL,  256, 3, '2026-12-07T11:30:00Z'),
    (1017, 101, 'user.suspended', 200, 110,   880, 0, '2026-12-09T13:10:00Z'),
    (1018, 103, 'invoice.paid',   200, 130,  1540, 0, '2026-12-09T15:50:00Z'),
    (1019, 107, 'order.created',  500, 490,  1690, 2, '2026-12-10T09:00:00Z'),
    (1020, 104, 'webhook.ping',   200,  50,   256, 0, '2026-12-10T10:00:00Z');

INSERT INTO invoices (invoice_id, customer_id, billing_month, amount_cents, paid_at) VALUES
    (501, 1, '2026-11', 49900, '2026-11-05'),
    (502, 1, '2026-12', 49900, '2026-12-04'),
    (503, 2, '2026-11', 19900, '2026-11-06'),
    (504, 2, '2026-12', 19900, NULL),
    (505, 3, '2026-11', 19900, '2026-11-08'),
    (506, 3, '2026-12', 19900, '2026-12-07'),
    (507, 4, '2026-11', 49900, '2026-11-03'),
    (508, 4, '2026-12', 49900, NULL),
    (509, 5, '2026-12',  4900, NULL),
    (510, 6, '2026-12',  4900, '2026-12-02'),
    (511, 7, '2026-12', 19900, '2026-12-03');
