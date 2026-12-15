"""Generate and reconcile the five synthetic Tableau project datasets."""
import csv
from datetime import date, timedelta
from pathlib import Path
from random import Random
import sqlite3


ROOT = Path(__file__).resolve().parent / "output"
START = date(2025, 1, 1)
END = date(2025, 12, 31)
RNG = Random(73057)


def generate_ai(db):
    intents = ("Account help", "Plan comparison", "Policy lookup", "Workflow guidance")
    cases, evaluations = [], []
    for i in range(1, 601):
        intent = intents[(i - 1) % 4]
        complexity = RNG.choice(("Standard", "Standard", "Multi-step"))
        cases.append((i, intent, complexity))
        score = min(5, max(1, round(RNG.gauss(3.8 - .45 * (complexity == "Multi-step"), .95))))
        grounded = int(RNG.random() < (.84 if intent == "Policy lookup" else .9))
        baseline_latency = max(300, round(RNG.gauss(820, 160)))
        baseline_cost = RNG.randint(520, 990)
        evaluations.append((i, "baseline", score, grounded, baseline_latency, baseline_cost))
        improvement = RNG.random() < (.37 if intent in ("Workflow guidance", "Plan comparison") else .18)
        regression = RNG.random() < (.29 if intent == "Policy lookup" else .09)
        candidate_score = min(5, max(1, score + improvement - regression))
        candidate_grounded = int(grounded or (intent != "Policy lookup" and RNG.random() < .38))
        if intent == "Policy lookup" and RNG.random() < .10:
            candidate_grounded = 0
        evaluations.append((i, "candidate", candidate_score, candidate_grounded,
                            baseline_latency + RNG.randint(45, 390), baseline_cost + RNG.randint(120, 370)))
    db.executemany("INSERT INTO ai_case VALUES (?, ?, ?)", cases)
    db.executemany("INSERT INTO ai_evaluation VALUES (?, ?, ?, ?, ?, ?)", evaluations)


def generate_creator(db):
    posts, daily = [], []
    for i in range(1, 801):
        published = START + timedelta(days=RNG.randrange(365))
        topic = RNG.choice(("Analytics", "Career", "Productivity", "Tools"))
        hook = RNG.choice(("Question", "Demo", "Result first"))
        length = RNG.choice(("7–15s", "16–30s", "31–60s"))
        distribution = RNG.choice(("Organic", "Organic", "Organic", "Paid"))
        posts.append((i, str(published), topic, hook, length, distribution))
        draw = RNG.uniform(.72, 1.3)
        for day in range(7):
            if published + timedelta(days=day) > END:
                break
            impressions = round(RNG.randint(700, 3600) * (1.65 if distribution == "Paid" else 1) * draw / (day + 1))
            starts = round(impressions * (RNG.uniform(.34, .50) + .065 * (hook == "Result first")))
            six_second = round(starts * (RNG.uniform(.56, .75) + .05 * (hook == "Demo")))
            completes = round(six_second * (RNG.uniform(.46, .68) - .20 * (length == "31–60s")))
            follows = round(starts * (RNG.uniform(.008, .021) + .008 * (topic == "Career") - .004 * (distribution == "Paid")))
            daily.append((i, day, impressions, starts, six_second, completes, follows))
    db.executemany("INSERT INTO creator_post VALUES (?, ?, ?, ?, ?, ?)", posts)
    db.executemany("INSERT INTO creator_daily VALUES (?, ?, ?, ?, ?, ?, ?)", daily)


def generate_clinic(db):
    appointments = []
    for i in range(1, 11501):
        month_day = START + timedelta(days=RNG.randrange(365))
        clinic = RNG.choice(("North Clinic", "West Clinic", "Central Clinic"))
        specialty = RNG.choice(("Primary care", "Physical therapy", "Dermatology"))
        lead_days = RNG.randint(0, 56) if specialty == "Dermatology" else RNG.randint(0, 35)
        time_block = RNG.choice(("Morning", "Afternoon", "Evening"))
        reminder = int(RNG.random() < (.59 if clinic == "West Clinic" else .83))
        risk = .064 + .10 * (lead_days > 21) + .075 * (not reminder) + .036 * (time_block == "Evening")
        risk += .027 * (clinic == "West Clinic")
        draw = RNG.random()
        outcome = "Cancelled" if draw < .085 else "No-show" if draw < .085 + risk else "Completed"
        appointments.append((i, clinic, specialty, str(month_day), lead_days, time_block, reminder, outcome))
    db.executemany("INSERT INTO appointment VALUES (?, ?, ?, ?, ?, ?, ?, ?)", appointments)


def generate_hotel(db):
    categories = ("Beverages", "Snacks", "Essentials", "Local gifts")
    skus, inventory, sales = [], [], []
    for i in range(1, 161):
        category = categories[(i - 1) % 4]
        price = RNG.randint(245, 1320)
        cost = round(price * RNG.uniform(.35, .68))
        skus.append((i, f"{category} item {i:03}", category, price, cost))
        stock = RNG.randint(1, 10)
        velocity = RNG.uniform(.3, 3.5)
        for day in range(365):
            sales_date = START + timedelta(days=day)
            day_key = str(sales_date)
            if day % 3 == 0:
                stock = max(stock, 7 if category == "Beverages" else 10)
            available = stock
            peak = 1.4 if sales_date.month in (6, 7, 8, 12) else 1
            desired = max(0, round(RNG.gauss(velocity * peak + .7 * (sales_date.weekday() >= 4), 1.25)))
            sold = min(desired, available)
            stock -= sold
            inventory.append((day_key, i, available, stock))
            remaining = sold
            while remaining:
                quantity = min(remaining, RNG.choice((1, 1, 2, 3)))
                gross = price * quantity
                discount = round(gross * .10) if RNG.random() < .12 else 0
                sales.append((len(sales) + 1, day_key, i, quantity, gross, discount))
                remaining -= quantity
    db.executemany("INSERT INTO hotel_sku VALUES (?, ?, ?, ?, ?)", skus)
    db.executemany("INSERT INTO hotel_inventory VALUES (?, ?, ?, ?)", inventory)
    db.executemany("INSERT INTO hotel_sale VALUES (?, ?, ?, ?, ?, ?)", sales)


def generate_product(db):
    accounts, events = [], []

    def add_event(account, signup, offset, kind):
        observed = signup + timedelta(days=offset)
        if observed <= END:
            events.append((len(events) + 1, account, str(observed), kind))

    for i in range(1, 8801):
        signup = START + timedelta(days=RNG.randrange(365))
        channel = RNG.choice(("Organic", "Paid Social", "Referral", "Email"))
        device = RNG.choice(("Desktop", "Mobile", "Mobile"))
        accounts.append((i, str(signup), channel, device))
        activation = .54 + .15 * (channel == "Referral") - .13 * (device == "Mobile")
        activated = RNG.random() < activation
        if activated:
            add_event(i, signup, RNG.randrange(7), "core_action")
        elif RNG.random() < .24:
            add_event(i, signup, RNG.randint(7, 20), "core_action")
        if RNG.random() < .23:
            add_event(i, signup, RNG.randint(1, 26), "active_use")
        if RNG.random() < .19 + .31 * activated + .09 * (channel == "Referral"):
            for _ in range(RNG.randint(1, 3)):
                add_event(i, signup, RNG.randint(28, 34), "active_use")
    db.executemany("INSERT INTO product_account VALUES (?, ?, ?, ?)", accounts)
    db.executemany("INSERT INTO product_event VALUES (?, ?, ?, ?)", events)


PROJECTS = (
    ("01_ai_prompt_evaluation", generate_ai, "ai_prompt_pairs", "case_id", ("ai_case", "ai_evaluation")),
    ("02_creator_performance", generate_creator, "creator_first_week", "post_id", ("creator_post", "creator_daily")),
    ("03_clinic_appointment_access", generate_clinic, "clinic_booking_metrics", "booking_id", ("appointment",)),
    ("04_hotel_sales_inventory", generate_hotel, "hotel_sku_day", "sales_date, sku_id", ("hotel_sku", "hotel_inventory", "hotel_sale")),
    ("05_product_activation", generate_product, "product_activation_retention",
     "cohort_month, acquisition_channel, device, activated_d0_d6", ("product_account", "product_event")),
)


def export(db, output, query):
    output.parent.mkdir(parents=True, exist_ok=True)
    cursor = db.execute(query)
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([col[0] for col in cursor.description])
        writer.writerows(cursor)


def verify(db):
    def scalar(query):
        return db.execute(query).fetchone()[0]

    assert scalar("PRAGMA integrity_check") == "ok"
    assert not db.execute("PRAGMA foreign_key_check").fetchall()
    assert scalar("SELECT COUNT(*) FROM ai_prompt_pairs") == scalar("SELECT COUNT(*) FROM ai_case")
    assert scalar("SELECT SUM(pass_change) FROM ai_prompt_pairs") == scalar(
        """SELECT SUM(CASE WHEN version = 'candidate' THEN 1 ELSE -1 END)
           FROM ai_evaluation WHERE rubric_score >= 4 AND grounded = 1"""
    )
    assert scalar("SELECT COUNT(*) FROM creator_first_week") == scalar(
        "SELECT COUNT(*) FROM creator_post WHERE published_on <= '2025-12-25'"
    )
    assert scalar("SELECT SUM(impressions) FROM creator_first_week") == scalar(
        """SELECT SUM(impressions) FROM creator_daily JOIN creator_post USING (post_id)
           WHERE published_on <= '2025-12-25'"""
    )
    assert scalar("SELECT SUM(no_show) FROM clinic_booking_metrics") == scalar(
        "SELECT COUNT(*) FROM appointment WHERE status = 'No-show'"
    )
    assert scalar("SELECT SUM(evaluated_for_no_show + cancelled) FROM clinic_booking_metrics") == 11500
    assert scalar("SELECT SUM(net_revenue_cents) FROM hotel_sku_day") == scalar(
        "SELECT SUM(gross_cents - discount_cents) FROM hotel_sale"
    )
    assert scalar("SELECT COUNT(*) FROM hotel_sku_day WHERE available_units - closing_units <> units_sold") == 0
    assert scalar("SELECT SUM(eligible_accounts) FROM product_activation_retention") == scalar(
        "SELECT COUNT(*) FROM product_account WHERE signup_date <= '2025-11-27'"
    )
    for flag in ("core_action", "active_use"):
        start, end = (0, 6) if flag == "core_action" else (28, 34)
        expected = db.execute(
            """SELECT COUNT(DISTINCT account_id) FROM product_event JOIN product_account USING (account_id)
               WHERE signup_date <= '2025-11-27' AND event_type = ?
                 AND event_date BETWEEN DATE(signup_date, ?) AND DATE(signup_date, ?)""",
            (flag, f"+{start} days", f"+{end} days"),
        ).fetchone()[0]
        metric = ("SUM(eligible_accounts * activated_d0_d6)" if flag == "core_action" else "SUM(retained_accounts)")
        assert scalar(f"SELECT {metric} FROM product_activation_retention") == expected


def main():
    RNG.seed(73057)
    with sqlite3.connect(":memory:") as db:
        db.executescript((ROOT.parent / "portfolio.sql").read_text(encoding="utf-8"))
        for _, generate, _, _, _ in PROJECTS:
            generate(db)
        verify(db)
        db.commit()
        for folder, _, view, ordering, raw_tables in PROJECTS:
            project = ROOT / folder
            export(db, project / f"{view}.csv", f"SELECT * FROM {view} ORDER BY {ordering}")
            for table in raw_tables:
                export(db, project / "raw" / f"{table}.csv", f"SELECT * FROM {table} ORDER BY rowid")
            print(f"{view}: {db.execute(f'SELECT COUNT(*) FROM {view}').fetchone()[0]:,} rows")
        with sqlite3.connect(ROOT / "career_portfolio.sqlite") as output:
            db.backup(output)


if __name__ == "__main__":
    main()
