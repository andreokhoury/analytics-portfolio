PRAGMA foreign_keys = ON;

CREATE TABLE ai_case (
    case_id INTEGER PRIMARY KEY,
    intent TEXT NOT NULL,
    complexity TEXT NOT NULL
);
CREATE TABLE ai_evaluation (
    case_id INTEGER NOT NULL REFERENCES ai_case,
    version TEXT NOT NULL CHECK (version IN ('baseline', 'candidate')),
    rubric_score INTEGER NOT NULL CHECK (rubric_score BETWEEN 1 AND 5),
    grounded INTEGER NOT NULL CHECK (grounded IN (0, 1)),
    latency_ms INTEGER NOT NULL CHECK (latency_ms > 0),
    cost_microusd INTEGER NOT NULL CHECK (cost_microusd > 0),
    PRIMARY KEY (case_id, version)
);
CREATE VIEW ai_prompt_pairs AS
WITH judged AS (
    SELECT *, CASE WHEN rubric_score >= 4 AND grounded = 1 THEN 1 ELSE 0 END AS passed
    FROM ai_evaluation
)
SELECT c.case_id, c.intent, c.complexity,
       b.rubric_score AS baseline_score, v.rubric_score AS candidate_score,
       b.passed AS baseline_pass, v.passed AS candidate_pass,
       v.passed - b.passed AS pass_change,
       b.grounded AS baseline_grounded, v.grounded AS candidate_grounded,
       b.latency_ms AS baseline_latency_ms, v.latency_ms AS candidate_latency_ms,
       b.cost_microusd AS baseline_cost_microusd, v.cost_microusd AS candidate_cost_microusd,
       CASE WHEN b.passed < v.passed THEN 'Improved'
            WHEN b.passed > v.passed THEN 'Regressed'
            WHEN v.passed = 1 THEN 'Both pass'
            ELSE 'Both fail' END AS paired_outcome
FROM ai_case AS c
JOIN judged AS b ON b.case_id = c.case_id AND b.version = 'baseline'
JOIN judged AS v ON v.case_id = c.case_id AND v.version = 'candidate';

CREATE TABLE creator_post (
    post_id INTEGER PRIMARY KEY,
    published_on TEXT NOT NULL,
    topic TEXT NOT NULL,
    hook_type TEXT NOT NULL,
    duration_band TEXT NOT NULL,
    distribution TEXT NOT NULL
);
CREATE TABLE creator_daily (
    post_id INTEGER NOT NULL REFERENCES creator_post,
    day_since_publish INTEGER NOT NULL CHECK (day_since_publish BETWEEN 0 AND 6),
    impressions INTEGER NOT NULL,
    starts INTEGER NOT NULL,
    six_second_views INTEGER NOT NULL,
    completes INTEGER NOT NULL,
    follows INTEGER NOT NULL,
    CHECK (impressions >= starts AND starts >= six_second_views
           AND six_second_views >= completes AND starts >= follows AND follows >= 0 AND completes >= 0),
    PRIMARY KEY (post_id, day_since_publish)
);
CREATE VIEW creator_first_week AS
SELECT p.*, COUNT(d.day_since_publish) AS observed_days,
       SUM(d.impressions) AS impressions, SUM(d.starts) AS starts,
       SUM(d.six_second_views) AS six_second_views, SUM(d.completes) AS completes,
       SUM(d.follows) AS follows,
       1.0 * SUM(d.starts) / NULLIF(SUM(d.impressions), 0) AS start_rate,
       1.0 * SUM(d.completes) / NULLIF(SUM(d.starts), 0) AS completion_rate
FROM creator_post AS p JOIN creator_daily AS d USING (post_id)
GROUP BY p.post_id
HAVING COUNT(d.day_since_publish) = 7;

CREATE TABLE appointment (
    booking_id INTEGER PRIMARY KEY,
    clinic TEXT NOT NULL,
    specialty TEXT NOT NULL,
    appointment_date TEXT NOT NULL,
    lead_days INTEGER NOT NULL CHECK (lead_days >= 0),
    time_block TEXT NOT NULL,
    reminder_sent INTEGER NOT NULL CHECK (reminder_sent IN (0, 1)),
    status TEXT NOT NULL CHECK (status IN ('Completed', 'No-show', 'Cancelled'))
);
CREATE VIEW clinic_booking_metrics AS
SELECT a.*, date(appointment_date, 'start of month') AS appointment_month,
       CASE WHEN status <> 'Cancelled' THEN 1 ELSE 0 END AS evaluated_for_no_show,
       CASE WHEN status = 'No-show' THEN 1 ELSE 0 END AS no_show,
       CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END AS cancelled,
       CASE WHEN lead_days <= 7 THEN '0–7 days'
            WHEN lead_days <= 21 THEN '8–21 days' ELSE '22+ days' END AS lead_time_band
FROM appointment AS a;

CREATE TABLE hotel_sku (
    sku_id INTEGER PRIMARY KEY,
    sku_name TEXT NOT NULL,
    category TEXT NOT NULL,
    unit_price_cents INTEGER NOT NULL,
    unit_cost_cents INTEGER NOT NULL,
    CHECK (unit_price_cents > unit_cost_cents AND unit_cost_cents > 0)
);
CREATE TABLE hotel_inventory (
    sales_date TEXT NOT NULL,
    sku_id INTEGER NOT NULL REFERENCES hotel_sku,
    available_units INTEGER NOT NULL CHECK (available_units >= 0),
    closing_units INTEGER NOT NULL CHECK (closing_units BETWEEN 0 AND available_units),
    PRIMARY KEY (sales_date, sku_id)
);
CREATE TABLE hotel_sale (
    line_id INTEGER PRIMARY KEY,
    sales_date TEXT NOT NULL,
    sku_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    gross_cents INTEGER NOT NULL CHECK (gross_cents > 0),
    discount_cents INTEGER NOT NULL CHECK (discount_cents BETWEEN 0 AND gross_cents),
    FOREIGN KEY (sales_date, sku_id) REFERENCES hotel_inventory
);
CREATE VIEW hotel_sku_day AS
WITH sales AS (
    SELECT sales_date, sku_id, COUNT(*) AS sales_lines, SUM(quantity) AS units_sold,
           SUM(gross_cents - discount_cents) AS net_revenue_cents
    FROM hotel_sale GROUP BY sales_date, sku_id
)
SELECT i.sales_date, i.sku_id, k.sku_name, k.category, i.available_units, i.closing_units,
       COALESCE(s.sales_lines, 0) AS sales_lines, COALESCE(s.units_sold, 0) AS units_sold,
       COALESCE(s.net_revenue_cents, 0) AS net_revenue_cents,
       COALESCE(s.net_revenue_cents - s.units_sold * k.unit_cost_cents, 0) AS gross_profit_cents,
       CASE WHEN i.closing_units = 0 THEN 1 ELSE 0 END AS out_at_close
FROM hotel_inventory AS i JOIN hotel_sku AS k USING (sku_id)
LEFT JOIN sales AS s USING (sales_date, sku_id);

CREATE TABLE product_account (
    account_id INTEGER PRIMARY KEY,
    signup_date TEXT NOT NULL,
    acquisition_channel TEXT NOT NULL,
    device TEXT NOT NULL
);
CREATE TABLE product_event (
    event_id INTEGER PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES product_account,
    event_date TEXT NOT NULL,
    event_type TEXT NOT NULL CHECK (event_type IN ('core_action', 'active_use'))
);
CREATE INDEX product_event_account ON product_event (account_id, event_date);
CREATE VIEW product_activation_retention AS
WITH account_milestones AS (
    SELECT a.*,
           MAX(CASE WHEN e.event_type = 'core_action'
                     AND e.event_date >= a.signup_date
                     AND e.event_date < date(a.signup_date, '+7 days') THEN 1 ELSE 0 END) AS activated_d0_d6,
           MAX(CASE WHEN e.event_type = 'active_use'
                     AND e.event_date BETWEEN date(a.signup_date, '+28 days') AND date(a.signup_date, '+34 days')
                    THEN 1 ELSE 0 END) AS retained_d28_d34
    FROM product_account AS a LEFT JOIN product_event AS e USING (account_id)
    WHERE date(a.signup_date, '+34 days') <= '2025-12-31'
    GROUP BY a.account_id
)
SELECT date(signup_date, 'start of month') AS cohort_month, acquisition_channel, device,
       activated_d0_d6, COUNT(*) AS eligible_accounts, SUM(retained_d28_d34) AS retained_accounts,
       1.0 * SUM(retained_d28_d34) / COUNT(*) AS retention_rate
FROM account_milestones
GROUP BY cohort_month, acquisition_channel, device, activated_d0_d6;
