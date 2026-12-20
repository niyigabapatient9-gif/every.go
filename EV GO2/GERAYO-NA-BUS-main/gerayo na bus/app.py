"""
Rwanda Bus Booking System
Full working version: booking, payment (demo), tracking, driver dashboard, admin.
Uses only Flask + sqlite3 so it runs cleanly on Windows (Python 3.10–3.14).
"""
from __future__ import annotations

import os
import sqlite3
import uuid
import secrets
from datetime import datetime, date, time, timedelta
from functools import wraps
from pathlib import Path

from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, g, jsonify, abort
)
from werkzeug.security import generate_password_hash, check_password_hash

from config import BASE_DIR, DB_PATH, SECRET_KEY, COMPANY

app = Flask(__name__)
app.secret_key = SECRET_KEY

# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, args=(), one=False):
    cur = get_db().execute(sql, args)
    rows = cur.fetchall()
    cur.close()
    return (rows[0] if rows else None) if one else rows


def execute(sql, args=()):
    db = get_db()
    cur = db.execute(sql, args)
    db.commit()
    return cur.lastrowid


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    cur = db.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        phone TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'passenger',
        national_id TEXT,
        assigned_plate TEXT,
        driver_access_code_hash TEXT,
        company_id INTEGER,
        admin_invite_otp_hash TEXT,
        company_access_code_hash TEXT,
        admin_invite_expires_at TEXT,
        admin_invite_used INTEGER DEFAULT 0,
        is_active INTEGER DEFAULT 1,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS companies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        phone TEXT,
        email TEXT,
        description TEXT,
        is_active INTEGER DEFAULT 1,
        verification_code_hash TEXT
    );

    CREATE TABLE IF NOT EXISTS buses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id INTEGER NOT NULL,
        registration_number TEXT NOT NULL UNIQUE,
        model TEXT,
        total_seats INTEGER DEFAULT 45,
        amenities TEXT,
        is_active INTEGER DEFAULT 1,
        FOREIGN KEY (company_id) REFERENCES companies(id)
    );

    CREATE TABLE IF NOT EXISTS routes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        origin TEXT NOT NULL,
        destination TEXT NOT NULL,
        distance_km REAL,
        duration_min INTEGER,
        origin_lat REAL,
        origin_lng REAL,
        dest_lat REAL,
        dest_lng REAL,
        is_active INTEGER DEFAULT 1,
        UNIQUE(origin, destination)
    );

    CREATE TABLE IF NOT EXISTS schedules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        bus_id INTEGER NOT NULL,
        route_id INTEGER NOT NULL,
        departure_time TEXT NOT NULL,
        arrival_time TEXT,
        base_price REAL NOT NULL,
        available_seats INTEGER NOT NULL,
        travel_date TEXT,
        driver_id INTEGER,
        status TEXT DEFAULT 'scheduled',
        is_active INTEGER DEFAULT 1,
        FOREIGN KEY (bus_id) REFERENCES buses(id),
        FOREIGN KEY (route_id) REFERENCES routes(id)
    );

    CREATE TABLE IF NOT EXISTS route_fares (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        route_id INTEGER NOT NULL UNIQUE,
        amount REAL NOT NULL,
        source_note TEXT DEFAULT 'Awaiting official tariff verification',
        is_verified INTEGER DEFAULT 0,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (route_id) REFERENCES routes(id)
    );

    CREATE TABLE IF NOT EXISTS driver_applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        phone TEXT NOT NULL,
        national_id TEXT NOT NULL,
        licence_number TEXT NOT NULL,
        licence_category TEXT NOT NULL,
        company_id INTEGER NOT NULL,
        requested_plate TEXT,
        password_hash TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        admin_note TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (company_id) REFERENCES companies(id)
    );

    CREATE TABLE IF NOT EXISTS passenger_locations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER NOT NULL UNIQUE,
        user_id INTEGER NOT NULL,
        latitude REAL NOT NULL,
        longitude REAL NOT NULL,
        shared INTEGER DEFAULT 1,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (booking_id) REFERENCES bookings(id),
        FOREIGN KEY (user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_ref TEXT NOT NULL UNIQUE,
        user_id INTEGER NOT NULL,
        schedule_id INTEGER NOT NULL,
        travel_date TEXT NOT NULL,
        num_seats INTEGER DEFAULT 1,
        total_amount REAL NOT NULL,
        status TEXT DEFAULT 'pending',
        passenger_name TEXT,
        passenger_phone TEXT,
        passenger_email TEXT,
        passenger_id_number TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (schedule_id) REFERENCES schedules(id)
    );

    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER NOT NULL UNIQUE,
        amount REAL NOT NULL,
        method TEXT,
        transaction_id TEXT,
        status TEXT DEFAULT 'pending',
        is_demo INTEGER DEFAULT 1,
        paid_at TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (booking_id) REFERENCES bookings(id)
    );

    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER NOT NULL UNIQUE,
        ticket_number TEXT NOT NULL UNIQUE,
        issued_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (booking_id) REFERENCES bookings(id)
    );

    CREATE TABLE IF NOT EXISTS bus_locations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        bus_id INTEGER NOT NULL,
        schedule_id INTEGER,
        latitude REAL NOT NULL,
        longitude REAL NOT NULL,
        speed_kmh REAL,
        is_demo INTEGER DEFAULT 1,
        recorded_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (bus_id) REFERENCES buses(id)
    );

    CREATE TABLE IF NOT EXISTS contact_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT NOT NULL,
        phone TEXT,
        subject TEXT NOT NULL,
        message TEXT NOT NULL,
        is_read INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS about_content (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        section TEXT NOT NULL UNIQUE,
        title TEXT,
        content TEXT
    );
    """)

    # Safe migrations for databases created by earlier project versions.
    user_columns = {row[1] for row in cur.execute("PRAGMA table_info(users)").fetchall()}
    if "driver_access_code_hash" not in user_columns:
        cur.execute("ALTER TABLE users ADD COLUMN driver_access_code_hash TEXT")
    user_columns = {row[1] for row in cur.execute("PRAGMA table_info(users)").fetchall()}
    for col, definition in [("driver_status", "TEXT DEFAULT 'approved'"), ("license_number", "TEXT"), ("license_category", "TEXT"), ("company_id", "INTEGER")]:
        if col not in user_columns:
            cur.execute(f"ALTER TABLE users ADD COLUMN {col} {definition}")
    company_columns = {row[1] for row in cur.execute("PRAGMA table_info(companies)").fetchall()}
    if "verification_code_hash" not in company_columns:
        cur.execute("ALTER TABLE companies ADD COLUMN verification_code_hash TEXT")
    user_columns = {row[1] for row in cur.execute("PRAGMA table_info(users)").fetchall()}
    for col, definition in [("admin_invite_otp_hash", "TEXT"), ("company_access_code_hash", "TEXT"), ("admin_invite_expires_at", "TEXT"), ("admin_invite_used", "INTEGER DEFAULT 0")]:
        if col not in user_columns:
            cur.execute(f"ALTER TABLE users ADD COLUMN {col} {definition}")

    bus_columns = {row[1] for row in cur.execute("PRAGMA table_info(buses)").fetchall()}
    if "is_verified" not in bus_columns:
        cur.execute("ALTER TABLE buses ADD COLUMN is_verified INTEGER DEFAULT 1")
    # Existing fleet records predate verification workflow; retain access for the demo fleet.
    cur.execute("UPDATE buses SET is_verified=1 WHERE is_verified IS NULL")
    schedule_columns = {row[1] for row in cur.execute("PRAGMA table_info(schedules)").fetchall()}
    if "travel_date" not in schedule_columns:
        cur.execute("ALTER TABLE schedules ADD COLUMN travel_date TEXT")
    if "driver_id" not in schedule_columns:
        cur.execute("ALTER TABLE schedules ADD COLUMN driver_id INTEGER")
    if "status" not in schedule_columns:
        cur.execute("ALTER TABLE schedules ADD COLUMN status TEXT DEFAULT 'scheduled'")

    # Super Admin bootstrap. In local demo mode use stable test credentials.
    # Outside demo mode, rotate the legacy account only once (never on every restart).
    demo_accounts_enabled = os.environ.get("GERAYO_DEMO_ACCOUNTS", "1").strip() == "1"
    demo_super_email = "superadmin@gerayo.demo.rw"
    demo_super_password = "GerayoSuper123!"
    legacy_admin = cur.execute("SELECT id, role FROM users WHERE email=?", ("admin@rwandabus.rw",)).fetchone()
    demo_super = cur.execute("SELECT id FROM users WHERE email=?", (demo_super_email,)).fetchone()

    if demo_accounts_enabled:
        if demo_super:
            # Keep the demo password stable so local testing remains repeatable.
            cur.execute("UPDATE users SET role='super_admin', company_id=NULL, is_active=1 WHERE id=?", (demo_super["id"],))
        elif legacy_admin:
            cur.execute("""UPDATE users SET full_name=?, email=?, phone=?, role='super_admin', company_id=NULL,
                           password_hash=?, is_active=1 WHERE id=?""",
                        ("GERAYO Demo Super Admin", demo_super_email, "+250788900000",
                         generate_password_hash(demo_super_password), legacy_admin["id"]))
        else:
            cur.execute("INSERT INTO users (full_name,email,phone,password_hash,role,is_active) VALUES (?,?,?,?,?,1)",
                        ("GERAYO Demo Super Admin", demo_super_email, "+250788900000",
                         generate_password_hash(demo_super_password), "super_admin"))
        print("\nGERAYO LOCAL DEMO ACCOUNTS ENABLED (remove before hosting):")
        print("Super Admin: superadmin@gerayo.demo.rw | GerayoSuper123!")
    else:
        if legacy_admin and legacy_admin["role"] != "super_admin":
            bootstrap_password = secrets.token_urlsafe(16)
            cur.execute("UPDATE users SET role='super_admin', company_id=NULL, password_hash=?, is_active=1 WHERE id=?",
                        (generate_password_hash(bootstrap_password), legacy_admin["id"]))
            print("\nGERAYO SUPER ADMIN LOGIN (save this password now):")
            print("Email: admin@rwandabus.rw")
            print("Temporary password:", bootstrap_password, "\n")
        elif not cur.execute("SELECT 1 FROM users WHERE role='super_admin'").fetchone():
            bootstrap_email = os.environ.get("SUPER_ADMIN_EMAIL", "superadmin@gerayo.rw").strip().lower()
            bootstrap_password = os.environ.get("SUPER_ADMIN_PASSWORD") or secrets.token_urlsafe(16)
            bootstrap_phone = os.environ.get("SUPER_ADMIN_PHONE", "+250788000001")
            cur.execute("INSERT INTO users (full_name,email,phone,password_hash,role,is_active) VALUES (?,?,?,?,?,1)",
                        ("GERAYO Platform Super Admin", bootstrap_email, bootstrap_phone,
                         generate_password_hash(bootstrap_password), "super_admin"))
            if not os.environ.get("SUPER_ADMIN_PASSWORD"):
                print("\nGERAYO SUPER ADMIN LOGIN (save this password now):")
                print("Email:", bootstrap_email)
                print("Temporary password:", bootstrap_password, "\n")

    # Demo passenger
    if not cur.execute("SELECT 1 FROM users WHERE email=?", ("passenger@demo.rw",)).fetchone():
        cur.execute(
            "INSERT INTO users (full_name, email, phone, password_hash, role, national_id) VALUES (?,?,?,?,?,?)",
            ("Jean Demo", "passenger@demo.rw", "+250788111222",
             generate_password_hash("demo123"), "passenger", "1199980012345678")
        )

    # Drivers
    if not cur.execute("SELECT 1 FROM users WHERE email=?", ("driver1@rwandabus.rw",)).fetchone():
        cur.execute(
            "INSERT INTO users (full_name, email, phone, password_hash, role, national_id, assigned_plate) VALUES (?,?,?,?,?,?,?)",
            ("Emmanuel Driver", "driver1@rwandabus.rw", "+250788333444",
             generate_password_hash("driver123"), "driver", "DRV001", "RAD 100A")
        )
    if not cur.execute("SELECT 1 FROM users WHERE email=?", ("driver2@rwandabus.rw",)).fetchone():
        cur.execute(
            "INSERT INTO users (full_name, email, phone, password_hash, role, national_id, assigned_plate) VALUES (?,?,?,?,?,?,?)",
            ("Claudine Driver", "driver2@rwandabus.rw", "+250788555666",
             generate_password_hash("driver123"), "driver", "DRV002", "RAD 110A")
        )

    # Demo company-issued driver access codes. Each driver has an individual code.
    for driver_email, access_code in (("driver1@rwandabus.rw", "HORIZON-DRV-100"),
                                      ("driver2@rwandabus.rw", "HORIZON-DRV-110")):
        cur.execute("UPDATE users SET driver_access_code_hash=? WHERE email=? AND (driver_access_code_hash IS NULL OR driver_access_code_hash='')",
                    (generate_password_hash(access_code), driver_email))

    # About
    about = [
        ("intro", "About Rwanda Bus Booking",
         "Rwanda Bus Booking is the leading online platform connecting passengers across Rwanda with reliable bus operators."),
        ("history", "Our History",
         "Founded in 2022 in Kigali. Today we partner with major operators serving all provinces."),
        ("mission", "Our Mission",
         "To provide every Rwandan and visitor with a seamless, transparent and secure way to book intercity bus travel."),
        ("vision", "Our Vision",
         "To become the most trusted digital mobility platform in East Africa."),
        ("values", "Core Values",
         "Safety first • Customer focus • Transparency • Innovation • Reliability"),
        ("services", "Our Services",
         "Online ticket booking, real-time bus tracking, mobile money payments (demo), multi-operator comparison and 24/7 support."),
    ]
    for section, title, content in about:
        cur.execute(
            "INSERT OR IGNORE INTO about_content (section, title, content) VALUES (?,?,?)",
            (section, title, content)
        )

    # Companies
    companies = [
        ("Volcano Express", "+250788200100", "info@volcano.rw", "Premium intercity service"),
        ("Horizon Express", "+250788200200", "info@horizon.rw", "Comfortable and affordable"),
        ("RITCO", "+250788200300", "info@ritco.rw", "Nationwide coverage"),
        ("Select Express", "+250788200400", "info@select.rw", "Luxury coaches"),
        ("Trinity Express", "+250788200500", "info@trinity.rw", "Reliable daily services"),
    ]
    for name, phone, email, desc in companies:
        cur.execute(
            "INSERT OR IGNORE INTO companies (name, phone, email, description) VALUES (?,?,?,?)",
            (name, phone, email, desc)
        )

    # Temporary local test Company Admin. This account belongs only to Volcano Express.
    if os.environ.get("GERAYO_DEMO_ACCOUNTS", "1").strip() == "1":
        demo_company = cur.execute("SELECT id FROM companies WHERE name=?", ("Volcano Express",)).fetchone()
        demo_company_admin = cur.execute("SELECT id FROM users WHERE email=?", ("admin@volcano.demo.rw",)).fetchone()
        if demo_company and not demo_company_admin:
            cur.execute("""INSERT INTO users
                (full_name,email,phone,password_hash,role,company_id,company_access_code_hash,is_active,admin_invite_used)
                VALUES (?,?,?,?, 'admin', ?, ?,1,1)""",
                ("Volcano Demo Admin", "admin@volcano.demo.rw", "+250788900001",
                 generate_password_hash("VolcanoAdmin123!"), demo_company["id"],
                 generate_password_hash("VolcanoCompany123!")))
        print("Company Admin: admin@volcano.demo.rw | VolcanoAdmin123!")
        print("Company name: Volcano Express | Company verification password: VolcanoCompany123!\n")

    db.commit()

    # Routes
    routes = [
        ("Kigali", "Rubavu", 145, 150, -1.9441, 30.0619, -1.6870, 29.3330),
        ("Kigali", "Musanze", 100, 110, -1.9441, 30.0619, -1.4998, 29.6340),
        ("Kigali", "Huye", 135, 140, -1.9441, 30.0619, -2.5967, 29.7394),
        ("Kigali", "Rusizi", 230, 240, -1.9441, 30.0619, -2.4833, 28.9000),
        ("Kigali", "Nyagatare", 120, 130, -1.9441, 30.0619, -1.3000, 30.3200),
        ("Kigali", "Kayonza", 75, 80, -1.9441, 30.0619, -1.9000, 30.5000),
        ("Kigali", "Muhanga", 50, 55, -1.9441, 30.0619, -2.0800, 29.7500),
        ("Kigali", "Rwamagana", 55, 60, -1.9441, 30.0619, -1.9500, 30.4300),
        ("Kigali", "Nyabihu", 110, 120, -1.9441, 30.0619, -1.6500, 29.5000),
        ("Rubavu", "Musanze", 60, 70, -1.6870, 29.3330, -1.4998, 29.6340),
        ("Huye", "Rusizi", 100, 110, -2.5967, 29.7394, -2.4833, 28.9000),
    ]
    for o, d, dist, mins, olat, olng, dlat, dlng in routes:
        cur.execute(
            """INSERT OR IGNORE INTO routes
               (origin, destination, distance_km, duration_min, origin_lat, origin_lng, dest_lat, dest_lng)
               VALUES (?,?,?,?,?,?,?,?)""",
            (o, d, dist, mins, olat, olng, dlat, dlng)
        )
    db.commit()

    # Copy existing schedule fares into the route tariff register as UNVERIFIED.
    # An administrator must confirm the current official government tariff before
    # drivers can publish new journeys using that route.
    for fare_row in cur.execute("""SELECT s.route_id, MIN(s.base_price) AS amount
                                  FROM schedules s GROUP BY s.route_id""").fetchall():
        cur.execute("INSERT OR IGNORE INTO route_fares (route_id, amount, source_note, is_verified) VALUES (?,?,?,0)",
                    (fare_row["route_id"], fare_row["amount"], "Imported from existing demo schedule; verify against current official tariff"))

    # Buses
    if cur.execute("SELECT COUNT(*) FROM buses").fetchone()[0] == 0:
        company_ids = [r[0] for r in cur.execute("SELECT id FROM companies").fetchall()]
        models = ["Scania Marcopolo", "Yutong ZK", "Golden Dragon", "Isuzu NPR", "Higer H9"]
        idx = 0
        for cid in company_ids:
            for j in range(3):
                reg = f"RAD {100 + idx}A"
                seats = 45 if j % 2 == 0 else 50
                cur.execute(
                    """INSERT INTO buses (company_id, registration_number, model, total_seats, amenities)
                       VALUES (?,?,?,?,?)""",
                    (cid, reg, models[j % len(models)], seats, "AC, WiFi, USB Charging, Reclining Seats")
                )
                idx += 1
        db.commit()

    # Attach legacy driver accounts to the company owning their assigned bus.
    cur.execute("""UPDATE users SET company_id=(SELECT company_id FROM buses WHERE UPPER(registration_number)=UPPER(users.assigned_plate) LIMIT 1)
                   WHERE role='driver' AND company_id IS NULL AND assigned_plate IS NOT NULL""")

    # Schedules
    if cur.execute("SELECT COUNT(*) FROM schedules").fetchone()[0] == 0:
        buses = cur.execute("SELECT id, total_seats FROM buses").fetchall()
        routes_db = cur.execute("SELECT id, origin, destination, duration_min FROM routes").fetchall()
        times = ["06:00", "07:30", "09:00", "11:00", "13:30", "15:00", "17:00", "19:00"]
        prices = {
            ("Kigali", "Rubavu"): 4500, ("Kigali", "Musanze"): 3500, ("Kigali", "Huye"): 4000,
            ("Kigali", "Rusizi"): 6000, ("Kigali", "Nyagatare"): 3800, ("Kigali", "Kayonza"): 2500,
            ("Kigali", "Muhanga"): 2000, ("Kigali", "Rwamagana"): 2200, ("Kigali", "Nyabihu"): 3200,
            ("Rubavu", "Musanze"): 2500, ("Huye", "Rusizi"): 3000,
        }
        bidx = 0
        for route in routes_db:
            price = prices.get((route["origin"], route["destination"]), 3000)
            for t in times[:4]:
                bus = buses[bidx % len(buses)]
                # simple arrival estimate
                h, m = map(int, t.split(":"))
                total = h * 60 + m + (route["duration_min"] or 120)
                arr = f"{(total // 60) % 24:02d}:{total % 60:02d}"
                cur.execute(
                    """INSERT INTO schedules
                       (bus_id, route_id, departure_time, arrival_time, base_price, available_seats)
                       VALUES (?,?,?,?,?,?)""",
                    (bus["id"], route["id"], t, arr, price, bus["total_seats"])
                )
                bidx += 1
        db.commit()

    # Register any legacy/demo schedule prices for administrator review.
    # They remain unverified until an admin checks the current official fare notice.
    for fare_row in cur.execute("SELECT route_id, MIN(base_price) AS amount FROM schedules GROUP BY route_id").fetchall():
        cur.execute("INSERT OR IGNORE INTO route_fares (route_id,amount,source_note,is_verified) VALUES (?,?,?,0)",
                    (fare_row["route_id"], fare_row["amount"], "Imported demo fare — verify against current government tariff"))
    db.commit()

    # Demo GPS points for first bus
    if cur.execute("SELECT COUNT(*) FROM bus_locations").fetchone()[0] == 0:
        first_bus = cur.execute("SELECT id FROM buses LIMIT 1").fetchone()
        first_sched = cur.execute("SELECT id FROM schedules WHERE bus_id=? LIMIT 1", (first_bus["id"],)).fetchone()
        points = [
            (-1.9441, 30.0619), (-1.9000, 29.9000), (-1.8500, 29.7000),
            (-1.7800, 29.5500), (-1.7200, 29.4200), (-1.6870, 29.3330),
        ]
        for lat, lng in points:
            cur.execute(
                """INSERT INTO bus_locations (bus_id, schedule_id, latitude, longitude, speed_kmh, is_demo)
                   VALUES (?,?,?,?,?,1)""",
                (first_bus["id"], first_sched["id"] if first_sched else None, lat, lng, 65.0)
            )
        db.commit()

    db.close()
    print("Database ready:", DB_PATH)


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------

def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    return query("SELECT * FROM users WHERE id=? AND is_active=1", (uid,), one=True)


def login_required(f):
    @wraps(f)
    def wrapped(*args, **kwargs):
        if not current_user():
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login", next=request.path))
        return f(*args, **kwargs)
    return wrapped


def is_super_admin():
    user = current_user()
    return bool(user and user["role"] == "super_admin")


def company_admin_id():
    user = current_user()
    return user["company_id"] if user and user["role"] == "admin" else None


def admin_company_filter(alias="b"):
    """Return SQL predicate/parameters for company-admin data isolation."""
    cid = company_admin_id()
    return (f"{alias}.company_id=?", (cid,)) if cid is not None else ("1=0", ())


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            user = current_user()
            if not user or user["role"] not in roles:
                flash("Access denied.", "danger")
                return redirect(url_for("login"))
            return f(*args, **kwargs)
        return wrapped
    return decorator


@app.context_processor
def inject_globals():
    return {
        "company": COMPANY,
        "user": current_user(),
        "today": date.today().isoformat(),
        "now_year": datetime.utcnow().year,
    }


def currency(value):
    try:
        return f"RWF {float(value):,.0f}"
    except (TypeError, ValueError):
        return value


app.jinja_env.filters["currency"] = currency


def gen_ref(prefix="RBB"):
    return prefix + datetime.utcnow().strftime("%y%m%d") + uuid.uuid4().hex[:6].upper()


# ---------------------------------------------------------------------------
# Public routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    routes = query("SELECT * FROM routes WHERE is_active=1 LIMIT 6")
    companies = query("SELECT * FROM companies WHERE is_active=1 LIMIT 5")
    return render_template("index.html", popular_routes=routes, companies=companies)


@app.route("/about")
def about():
    sections = {r["section"]: r for r in query("SELECT * FROM about_content")}
    companies = query("SELECT * FROM companies WHERE is_active=1")
    return render_template("about.html", sections=sections, companies=companies)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()
        if not full_name or not email or "@" not in email or not subject or len(message) < 10:
            flash("Please fill all required fields correctly.", "danger")
        else:
            execute(
                "INSERT INTO contact_messages (full_name, email, phone, subject, message) VALUES (?,?,?,?,?)",
                (full_name, email, phone, subject, message)
            )
            flash("Thank you! Your message has been sent.", "success")
            return redirect(url_for("contact"))
    return render_template("contact.html")


@app.route("/search", methods=["GET", "POST"])
def search():
    origins = sorted({r["origin"] for r in query("SELECT origin FROM routes WHERE is_active=1")})
    destinations = sorted({r["destination"] for r in query("SELECT destination FROM routes WHERE is_active=1")})

    origin = request.values.get("origin", "")
    destination = request.values.get("destination", "")
    travel_date = request.values.get("travel_date", "")
    passengers = int(request.values.get("passengers") or 1)

    results = []
    if origin and destination and travel_date:
        try:
            td = datetime.strptime(travel_date, "%Y-%m-%d").date()
            if td < date.today():
                flash("Travel date cannot be in the past.", "warning")
            else:
                route = query(
                    "SELECT * FROM routes WHERE origin=? AND destination=? AND is_active=1",
                    (origin, destination), one=True
                )
                if route:
                    rows = query(
                        """SELECT s.*, b.registration_number, b.model, b.amenities, b.total_seats,
                                  c.name AS company_name, r.origin, r.destination,
                                  r.distance_km, r.duration_min
                           FROM schedules s
                           JOIN buses b ON b.id = s.bus_id
                           JOIN companies c ON c.id = b.company_id
                           JOIN routes r ON r.id = s.route_id
                           WHERE s.route_id=? AND s.is_active=1 AND b.is_active=1 AND b.is_verified=1 AND s.available_seats >= ?
                             AND (s.travel_date IS NULL OR s.travel_date=?)
                             AND EXISTS (SELECT 1 FROM route_fares rf WHERE rf.route_id=s.route_id AND rf.is_verified=1)
                           ORDER BY s.departure_time""",
                        (route["id"], passengers, travel_date)
                    )
                    results = rows
                if not results:
                    flash("No buses available for this route and date.", "info")
        except ValueError:
            flash("Invalid date.", "danger")

    return render_template(
        "search.html", results=results, origins=origins, destinations=destinations,
        origin=origin, destination=destination, travel_date=travel_date, passengers=passengers
    )


@app.route("/book/<int:schedule_id>", methods=["GET", "POST"])
@login_required
def book(schedule_id):
    user = current_user()
    travel_date = request.values.get("travel_date") or session.get("travel_date")
    passengers = int(request.values.get("passengers") or session.get("passengers") or 1)

    if not travel_date:
        flash("Please select a travel date first.", "warning")
        return redirect(url_for("search"))

    schedule = query(
        """SELECT s.*, b.registration_number, b.model, b.total_seats, c.name AS company_name,
                  r.origin, r.destination, r.distance_km, r.duration_min
           FROM schedules s
           JOIN buses b ON b.id = s.bus_id
           JOIN companies c ON c.id = b.company_id
           JOIN routes r ON r.id = s.route_id
           JOIN route_fares rf ON rf.route_id=r.id AND rf.is_verified=1
           WHERE s.id=? AND b.is_active=1 AND b.is_verified=1""",
        (schedule_id,), one=True
    )
    if not schedule:
        abort(404)

    session["travel_date"] = travel_date
    session["passengers"] = passengers
    session["schedule_id"] = schedule_id

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        national_id = request.form.get("national_id", "").strip()
        if not all([full_name, phone, email]):
            flash("Please fill all required passenger fields.", "danger")
            return render_template("passenger.html", schedule=schedule, travel_date=travel_date, passengers=passengers)

        if schedule["available_seats"] < passengers:
            flash("Not enough seats available.", "danger")
            return redirect(url_for("search"))

        total = schedule["base_price"] * passengers
        ref = gen_ref()
        booking_id = execute(
            """INSERT INTO bookings
               (booking_ref, user_id, schedule_id, travel_date, num_seats, total_amount, status,
                passenger_name, passenger_phone, passenger_email, passenger_id_number)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (ref, user["id"], schedule_id, travel_date, passengers, total, "pending",
             full_name, phone, email, national_id or user["national_id"])
        )
        session["booking_id"] = booking_id
        return redirect(url_for("payment", booking_id=booking_id))

    return render_template("passenger.html", schedule=schedule, travel_date=travel_date, passengers=passengers)


@app.route("/payment/<int:booking_id>", methods=["GET", "POST"])
@login_required
def payment(booking_id):
    user = current_user()
    booking = query(
        """SELECT b.*, s.departure_time, s.arrival_time, s.base_price,
                  bus.registration_number, c.name AS company_name,
                  r.origin, r.destination
           FROM bookings b
           JOIN schedules s ON s.id = b.schedule_id
           JOIN buses bus ON bus.id = s.bus_id
           JOIN companies c ON c.id = bus.company_id
           JOIN routes r ON r.id = s.route_id
           WHERE b.id=?""",
        (booking_id,), one=True
    )
    if not booking or (booking["user_id"] != user["id"] and user["role"] != "admin"):
        flash("Unauthorized.", "danger")
        return redirect(url_for("index"))
    if booking["status"] == "confirmed":
        flash("This booking is already paid.", "info")
        return redirect(url_for("my_bookings"))

    if request.method == "POST":
        method = request.form.get("payment_method", "demo")
        txn = "DEMO-" + uuid.uuid4().hex[:12].upper()
        execute(
            """INSERT INTO payments (booking_id, amount, method, transaction_id, status, is_demo, paid_at)
               VALUES (?,?,?,?, 'success', 1, ?)""",
            (booking_id, booking["total_amount"], method, txn, datetime.utcnow().isoformat())
        )
        execute("UPDATE bookings SET status='confirmed' WHERE id=?", (booking_id,))
        # reduce seats
        execute(
            "UPDATE schedules SET available_seats = MAX(0, available_seats - ?) WHERE id=?",
            (booking["num_seats"], booking["schedule_id"])
        )
        ticket_no = gen_ref("TKT")
        execute(
            "INSERT INTO tickets (booking_id, ticket_number) VALUES (?,?)",
            (booking_id, ticket_no)
        )
        flash(f"Payment successful (DEMO). Booking reference: {booking['booking_ref']}", "success")
        return redirect(url_for("confirmation", booking_id=booking_id))

    return render_template("payment.html", booking=booking)


@app.route("/confirmation/<int:booking_id>")
@login_required
def confirmation(booking_id):
    user = current_user()
    booking = query(
        """SELECT b.*, t.ticket_number, s.departure_time, s.arrival_time,
                  bus.registration_number, c.name AS company_name,
                  r.origin, r.destination
           FROM bookings b
           LEFT JOIN tickets t ON t.booking_id = b.id
           JOIN schedules s ON s.id = b.schedule_id
           JOIN buses bus ON bus.id = s.bus_id
           JOIN companies c ON c.id = bus.company_id
           JOIN routes r ON r.id = s.route_id
           WHERE b.id=?""",
        (booking_id,), one=True
    )
    if not booking or (booking["user_id"] != user["id"] and user["role"] != "admin"):
        flash("Unauthorized.", "danger")
        return redirect(url_for("index"))
    return render_template("confirmation.html", booking=booking)


@app.route("/my-bookings")
@login_required
def my_bookings():
    user = current_user()
    bookings = query(
        """SELECT b.*, s.departure_time, bus.registration_number,
                  r.origin, r.destination
           FROM bookings b
           JOIN schedules s ON s.id = b.schedule_id
           JOIN buses bus ON bus.id = s.bus_id
           JOIN routes r ON r.id = s.route_id
           WHERE b.user_id=?
           ORDER BY b.created_at DESC""",
        (user["id"],)
    )
    return render_template("my_bookings.html", bookings=bookings)


@app.route("/cancel-booking/<int:booking_id>", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    user = current_user()
    booking = query("SELECT * FROM bookings WHERE id=?", (booking_id,), one=True)
    if not booking or (booking["user_id"] != user["id"] and user["role"] != "admin"):
        flash("Unauthorized.", "danger")
        return redirect(url_for("my_bookings"))
    if booking["status"] not in ("pending", "confirmed"):
        flash("This booking cannot be cancelled.", "warning")
        return redirect(url_for("my_bookings"))
    if booking["travel_date"] <= date.today().isoformat():
        flash("Cannot cancel on or after travel day.", "warning")
        return redirect(url_for("my_bookings"))
    execute("UPDATE bookings SET status='cancelled' WHERE id=?", (booking_id,))
    execute(
        "UPDATE schedules SET available_seats = available_seats + ? WHERE id=?",
        (booking["num_seats"], booking["schedule_id"])
    )
    flash("Booking cancelled.", "success")
    return redirect(url_for("my_bookings"))


@app.route("/my-bus")
@login_required
def my_bus():
    user = current_user()
    bookings = query(
        """SELECT b.*, s.departure_time, bus.registration_number, c.name AS company_name,
                  r.origin, r.destination, r.origin_lat, r.origin_lng, r.dest_lat, r.dest_lng,
                  bus.id AS bus_id
           FROM bookings b
           JOIN schedules s ON s.id = b.schedule_id
           JOIN buses bus ON bus.id = s.bus_id
           JOIN companies c ON c.id = bus.company_id
           JOIN routes r ON r.id = s.route_id
           WHERE b.user_id=? AND b.status='confirmed' AND b.travel_date >= ?
           ORDER BY b.travel_date""",
        (user["id"], date.today().isoformat())
    )
    return render_template("my_bus.html", bookings=bookings)


@app.route("/api/tracking/<int:booking_id>")
@login_required
def api_tracking(booking_id):
    user = current_user()
    booking = query(
        """SELECT b.*, s.departure_time, bus.id AS bus_id, bus.registration_number,
                  c.name AS company_name, r.origin, r.destination,
                  r.origin_lat, r.origin_lng, r.dest_lat, r.dest_lng
           FROM bookings b
           JOIN schedules s ON s.id = b.schedule_id
           JOIN buses bus ON bus.id = s.bus_id
           JOIN companies c ON c.id = bus.company_id
           JOIN routes r ON r.id = s.route_id
           WHERE b.id=?""",
        (booking_id,), one=True
    )
    if not booking or (booking["user_id"] != user["id"] and user["role"] != "admin"):
        return jsonify({"error": "Unauthorized"}), 403

    loc = query(
        "SELECT * FROM bus_locations WHERE bus_id=? ORDER BY recorded_at DESC LIMIT 1",
        (booking["bus_id"],), one=True
    )
    data = {
        "booking_ref": booking["booking_ref"],
        "company": booking["company_name"],
        "registration": booking["registration_number"],
        "origin": booking["origin"],
        "destination": booking["destination"],
        "origin_lat": booking["origin_lat"],
        "origin_lng": booking["origin_lng"],
        "dest_lat": booking["dest_lat"],
        "dest_lng": booking["dest_lng"],
        "departure_time": booking["departure_time"],
        "travel_date": booking["travel_date"],
        "status": booking["status"],
        "is_demo": True,
        "message": "DEMO MODE: Sample GPS coordinates. Real operator GPS would appear when integrated.",
    }
    if loc:
        data.update({
            "current_lat": loc["latitude"],
            "current_lng": loc["longitude"],
            "speed_kmh": loc["speed_kmh"],
            "last_update": loc["recorded_at"],
            "is_demo": bool(loc["is_demo"]),
        })
    else:
        data["current_lat"] = booking["origin_lat"]
        data["current_lng"] = booking["origin_lng"]
        data["message"] = "No live GPS data available yet."
    return jsonify(data)


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user():
        u = current_user()
        if u["role"] == "driver":
            return redirect(url_for("driver_dashboard") if u["assigned_plate"] else url_for("driver_plate"))
        if u["role"] in ("admin", "super_admin"):
            return redirect(url_for("admin_dashboard") if u["role"] == "admin" else url_for("super_admin_dashboard"))
        return redirect(url_for("index"))

    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "")
        selected_role = request.form.get("role", "passenger").strip().lower()
        company_name = request.form.get("company_name", "").strip()
        admin_full_name = request.form.get("admin_full_name", "").strip()
        company_code = request.form.get("company_code", "")
        if selected_role not in ("passenger", "driver", "admin", "super_admin"):
            flash("Choose a valid account type.", "danger")
            return render_template("login.html")
        user = query("SELECT * FROM users WHERE (LOWER(email)=LOWER(?) OR phone=?) AND is_active=1",
                     (identifier, identifier), one=True)
        valid = bool(user and user["role"] == selected_role and check_password_hash(user["password_hash"], password))
        if valid and selected_role == "driver":
            # Drivers use their personal password; administrator approval is still required.
            valid = user["driver_status"] == "approved"
        if valid and selected_role == "admin":
            company = query("SELECT * FROM companies WHERE id=? AND is_active=1", (user["company_id"],), one=True) if user["company_id"] else None
            valid = bool(company and admin_full_name.casefold() == user["full_name"].casefold() and
                         company_name.casefold() == company["name"].casefold() and
                         user["company_access_code_hash"] and company_code and
                         check_password_hash(user["company_access_code_hash"], company_code))
        if valid:
            session.clear()
            session["user_id"] = user["id"]
            session.permanent = True
            flash(f"Welcome back, {user['full_name']}!", "success")
            if user["role"] == "driver":
                return redirect(url_for("driver_plate"))
            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            if user["role"] == "super_admin":
                return redirect(url_for("super_admin_dashboard"))
            next_url = request.args.get("next")
            return redirect(next_url or url_for("index"))
        flash("The account type or login details are incorrect. Company admins must also enter their company name and verification password.", "danger")
    return render_template("login.html")


@app.route("/admin/activate", methods=["GET", "POST"])
def activate_company_admin():
    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        otp = request.form.get("otp", "").strip()
        company_code = request.form.get("company_code", "")
        password = request.form.get("password", "")
        user = query("SELECT * FROM users WHERE (LOWER(email)=LOWER(?) OR phone=?) AND role='admin' AND is_active=0 AND admin_invite_used=0",
                     (identifier, identifier), one=True)
        company = query("SELECT * FROM companies WHERE id=? AND is_active=1", (user["company_id"],), one=True) if user else None
        expires = datetime.fromisoformat(user["admin_invite_expires_at"]) if user and user["admin_invite_expires_at"] else None
        valid = bool(user and company and expires and expires > datetime.utcnow() and user["admin_invite_otp_hash"] and
                     check_password_hash(user["admin_invite_otp_hash"], otp) and user["company_access_code_hash"] and
                     check_password_hash(user["company_access_code_hash"], company_code))
        if not valid or len(password) < 8:
            flash("Invitation details are invalid/expired, or the new password is shorter than 8 characters.", "danger")
        else:
            execute("UPDATE users SET password_hash=?, is_active=1, admin_invite_used=1, admin_invite_otp_hash=NULL WHERE id=?",
                    (generate_password_hash(password), user["id"]))
            flash("Company admin account activated. You can now sign in.", "success")
            return redirect(url_for("login"))
    return render_template("admin/activate.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user():
        return redirect(url_for("index"))
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        national_id = request.form.get("national_id", "").strip()
        if not all([full_name, email, phone, password]):
            flash("All fields marked * are required.", "danger")
        elif password != confirm:
            flash("Passwords do not match.", "danger")
        elif len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
        elif query("SELECT 1 FROM users WHERE email=?", (email,), one=True):
            flash("Email already registered.", "danger")
        else:
            execute(
                """INSERT INTO users (full_name, email, phone, password_hash, role, national_id)
                   VALUES (?,?,?,?, 'passenger', ?)""",
                (full_name, email, phone, generate_password_hash(password), national_id)
            )
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------

@app.route("/account/change-password", methods=["GET", "POST"])
@login_required
@role_required("driver")
def change_password():
    user = current_user()
    if request.method == "POST":
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")
        if not check_password_hash(user["password_hash"], current_password):
            flash("Your current password is incorrect.", "danger")
        elif len(new_password) < 8:
            flash("Your new password must contain at least 8 characters.", "danger")
        elif new_password != confirm_password:
            flash("The new passwords do not match.", "danger")
        elif check_password_hash(user["password_hash"], new_password):
            flash("Choose a password different from your current password.", "warning")
        else:
            execute("UPDATE users SET password_hash=? WHERE id=?",
                    (generate_password_hash(new_password), user["id"]))
            flash("Your password has been changed successfully. Use the new password next time you sign in.", "success")
            return redirect(url_for("driver_dashboard"))
    return render_template("change_password.html")


@app.route("/driver/plate", methods=["GET", "POST"])
@login_required
@role_required("driver")
def driver_plate():
    user = current_user()
    if request.method == "POST":
        plate = request.form.get("plate", "").strip().upper()
        if not plate:
            flash("Please enter the bus plate number.", "danger")
            return render_template("driver/plate.html", plate="")
        bus = query(
            "SELECT * FROM buses WHERE UPPER(registration_number)=? AND is_active=1 AND is_verified=1",
            (plate,), one=True
        )
        if bus and (not user["assigned_plate"] or bus["registration_number"].upper() != user["assigned_plate"].upper() or (user["company_id"] and bus["company_id"] != user["company_id"])):
            bus = None
            flash("You may only select the verified bus assigned to your driver account.", "danger")
        if not bus:
            flash(f'No approved and active bus found with plate "{plate}".', "danger")
            return render_template("driver/plate.html", plate=plate)
        session["driver_plate"] = bus["registration_number"]
        session["driver_bus_id"] = bus["id"]
        execute("UPDATE users SET assigned_plate=? WHERE id=?", (bus["registration_number"], user["id"]))
        flash(f"Bus {bus['registration_number']} selected. You are on duty.", "success")
        return redirect(url_for("driver_dashboard"))
    return render_template("driver/plate.html", plate=user["assigned_plate"] or "")


@app.route("/driver")
@login_required
@role_required("driver")
def driver_dashboard():
    bus_id = session.get("driver_bus_id")
    plate = session.get("driver_plate")
    if not bus_id or not plate:
        return redirect(url_for("driver_plate"))

    bus = query(
        """SELECT b.*, c.name AS company_name FROM buses b
           JOIN companies c ON c.id = b.company_id WHERE b.id=?""",
        (bus_id,), one=True
    )
    if not bus or not bus["is_active"] or not bus["is_verified"]:
        session.pop("driver_plate", None)
        session.pop("driver_bus_id", None)
        flash("Bus not found. Select plate again.", "warning")
        return redirect(url_for("driver_plate"))

    today = date.today().isoformat()
    schedules = query(
        """SELECT s.*, r.origin, r.destination, r.distance_km, r.duration_min,
                  rf.is_verified AS fare_verified
           FROM schedules s JOIN routes r ON r.id = s.route_id
           LEFT JOIN route_fares rf ON rf.route_id=r.id
           WHERE s.bus_id=? AND s.is_active=1
           ORDER BY COALESCE(s.travel_date, '0000-00-00'), s.departure_time""",
        (bus_id,)
    )

    schedule_data = []
    for s in schedules:
        schedule_day = s["travel_date"] or today
        passengers = query(
            """SELECT * FROM bookings
               WHERE schedule_id=? AND travel_date=? AND status='confirmed'
               ORDER BY created_at""",
            (s["id"], schedule_day)
        )
        seats_taken = sum(p["num_seats"] for p in passengers)
        remaining = max(0, bus["total_seats"] - seats_taken)
        schedule_data.append({
            "schedule": s,
            "passengers": passengers,
            "seats_taken": seats_taken,
            "remaining": remaining,
            "total_seats": bus["total_seats"],
        })

    return render_template(
        "driver/dashboard.html", bus=bus, plate=plate,
        schedule_data=schedule_data, today=today
    )


@app.route("/driver/trip/preview", methods=["POST"])
@login_required
@role_required("driver")
def driver_trip_preview():
    bus_id = session.get("driver_bus_id")
    if not bus_id:
        flash("Select your bus before setting a trip.", "warning")
        return redirect(url_for("driver_plate"))
    origin = request.form.get("origin", "").strip().title()
    destination = request.form.get("destination", "").strip().title()
    departure_time = request.form.get("departure_time", "").strip()
    if not origin or not destination or origin.casefold() == destination.casefold() or not departure_time:
        flash("Enter two different cities and a departure time.", "danger")
        return redirect(url_for("driver_dashboard"))
    try:
        datetime.strptime(departure_time, "%H:%M")
    except ValueError:
        flash("Enter a valid departure time.", "danger")
        return redirect(url_for("driver_dashboard"))
    travel_date = request.form.get("travel_date") or date.today().isoformat()
    try:
        parsed_date = datetime.strptime(travel_date, "%Y-%m-%d").date()
        if parsed_date < date.today():
            raise ValueError
    except ValueError:
        flash("Choose today or a future travel date.", "danger")
        return redirect(url_for("driver_dashboard"))
    bus = query("SELECT b.*, c.name AS company_name FROM buses b JOIN companies c ON c.id=b.company_id WHERE b.id=?", (bus_id,), one=True)
    route = query("SELECT * FROM routes WHERE LOWER(origin)=LOWER(?) AND LOWER(destination)=LOWER(?) AND is_active=1", (origin, destination), one=True)
    fare = query("SELECT * FROM route_fares WHERE route_id=? AND is_verified=1", (route["id"],), one=True) if route else None
    if not route or not fare:
        flash("This route has no administrator-verified government fare yet. Contact the administrator.", "warning")
        return redirect(url_for("driver_dashboard"))
    return render_template("driver/trip_confirm.html", origin=origin, destination=destination,
                           departure_time=departure_time, travel_date=travel_date, bus=bus, fare=fare)


@app.route("/driver/trip/confirm", methods=["POST"])
@login_required
@role_required("driver")
def driver_trip_confirm():
    user = current_user()
    bus_id = session.get("driver_bus_id")
    if not bus_id:
        return redirect(url_for("driver_plate"))
    origin = request.form.get("origin", "").strip().title()
    destination = request.form.get("destination", "").strip().title()
    departure_time = request.form.get("departure_time", "").strip()
    travel_date = request.form.get("travel_date", "").strip()
    try:
        datetime.strptime(departure_time, "%H:%M")
        parsed_date = datetime.strptime(travel_date, "%Y-%m-%d").date()
        if not origin or not destination or origin.casefold() == destination.casefold() or parsed_date < date.today():
            raise ValueError
    except ValueError:
        flash("Trip details are invalid. Please try again.", "danger")
        return redirect(url_for("driver_dashboard"))
    bus = query("SELECT * FROM buses WHERE id=? AND is_active=1 AND is_verified=1", (bus_id,), one=True)
    if not bus:
        flash("Your assigned bus is no longer active.", "danger")
        return redirect(url_for("driver_plate"))
    route = query("SELECT * FROM routes WHERE LOWER(origin)=LOWER(?) AND LOWER(destination)=LOWER(?) AND is_active=1", (origin, destination), one=True)
    if not route:
        flash("This route is not registered by the administrator. A fare cannot be invented by a driver.", "danger")
        return redirect(url_for("driver_dashboard"))
    fare = query("SELECT * FROM route_fares WHERE route_id=? AND is_verified=1", (route["id"],), one=True)
    if not fare:
        flash("No verified government fare exists for this route yet.", "danger")
        return redirect(url_for("driver_dashboard"))
    route_id = route["id"]
    # Prevent the same bus/driver from publishing duplicate departures.
    duplicate = query("SELECT id FROM schedules WHERE bus_id=? AND route_id=? AND travel_date=? AND departure_time=? AND is_active=1",
                      (bus_id, route_id, travel_date, departure_time), one=True)
    if duplicate:
        flash("This trip is already on your schedule.", "warning")
        return redirect(url_for("driver_dashboard"))
    execute("""INSERT INTO schedules (bus_id, route_id, departure_time, base_price, available_seats,
                 travel_date, driver_id, status, is_active) VALUES (?,?,?,?,?,?,?,'scheduled',1)""",
            (bus_id, route_id, departure_time, fare["amount"], bus["total_seats"], travel_date, user["id"]))
    flash(f"Trip {origin} → {destination} has been published for passengers and the administrator.", "success")
    return redirect(url_for("driver_dashboard"))


@app.route("/driver/passengers/<int:schedule_id>")
@login_required
@role_required("driver")
def driver_passengers(schedule_id):
    bus_id = session.get("driver_bus_id")
    if not bus_id:
        return redirect(url_for("driver_plate"))

    schedule = query(
        """SELECT s.*, r.origin, r.destination, b.registration_number, b.total_seats, b.id AS bus_id
           FROM schedules s
           JOIN routes r ON r.id = s.route_id
           JOIN buses b ON b.id = s.bus_id
           WHERE s.id=?""",
        (schedule_id,), one=True
    )
    if not schedule or schedule["bus_id"] != bus_id:
        flash("Unauthorized.", "danger")
        return redirect(url_for("driver_dashboard"))

    today = schedule["travel_date"] or date.today().isoformat()
    bookings = query(
        """SELECT b.*, t.ticket_number, p.paid_at
           FROM bookings b
           LEFT JOIN tickets t ON t.booking_id = b.id
           LEFT JOIN payments p ON p.booking_id = b.id
           WHERE b.schedule_id=? AND b.travel_date=? AND b.status='confirmed'
           ORDER BY b.created_at""",
        (schedule_id, today)
    )
    seats_taken = sum(b["num_seats"] for b in bookings)
    remaining = max(0, schedule["total_seats"] - seats_taken)
    return render_template(
        "driver/passengers.html", schedule=schedule, bookings=bookings,
        seats_taken=seats_taken, remaining=remaining, today=today
    )


@app.route("/api/driver/passengers/<int:schedule_id>")
@login_required
@role_required("driver")
def api_driver_passengers(schedule_id):
    bus_id = session.get("driver_bus_id")
    if not bus_id:
        return jsonify({"error": "No bus"}), 403
    schedule = query("SELECT * FROM schedules WHERE id=?", (schedule_id,), one=True)
    if not schedule or schedule["bus_id"] != bus_id:
        return jsonify({"error": "Unauthorized"}), 403

    bus = query("SELECT total_seats FROM buses WHERE id=?", (bus_id,), one=True)
    today = schedule["travel_date"] or date.today().isoformat()
    bookings = query(
        """SELECT b.booking_ref, b.passenger_name, b.passenger_phone, b.num_seats,
                  t.ticket_number, p.paid_at
           FROM bookings b
           LEFT JOIN tickets t ON t.booking_id = b.id
           LEFT JOIN payments p ON p.booking_id = b.id
           WHERE b.schedule_id=? AND b.travel_date=? AND b.status='confirmed'
           ORDER BY b.created_at""",
        (schedule_id, today)
    )
    seats_taken = sum(b["num_seats"] for b in bookings)
    remaining = max(0, bus["total_seats"] - seats_taken)
    return jsonify({
        "seats_taken": seats_taken,
        "remaining": remaining,
        "total_seats": bus["total_seats"],
        "count": len(bookings),
        "passengers": [
            {
                "ref": b["booking_ref"],
                "name": b["passenger_name"],
                "phone": b["passenger_phone"],
                "seats": b["num_seats"],
                "ticket": b["ticket_number"],
                "paid_at": (b["paid_at"] or "")[:16] if b["paid_at"] else None,
            }
            for b in bookings
        ],
    })


@app.route("/driver/complete/<int:schedule_id>", methods=["POST"])
@login_required
@role_required("driver")
def driver_complete(schedule_id):
    bus_id = session.get("driver_bus_id")
    schedule = query("SELECT * FROM schedules WHERE id=?", (schedule_id,), one=True)
    if not schedule or schedule["bus_id"] != bus_id:
        flash("Unauthorized.", "danger")
        return redirect(url_for("driver_dashboard"))
    if schedule["status"] == "completed":
        flash("This journey is already completed and remains in your history.", "info")
        return redirect(url_for("driver_dashboard"))
    today = schedule["travel_date"] or date.today().isoformat()
    cur = get_db().execute(
        "UPDATE bookings SET status='completed' WHERE schedule_id=? AND travel_date=? AND status='confirmed'",
        (schedule_id, today)
    )
    get_db().commit()
    execute("UPDATE schedules SET status='completed' WHERE id=?", (schedule_id,))
    flash(f"Tour marked complete. {cur.rowcount} booking(s) completed. The journey remains in your history.", "success")
    return redirect(url_for("driver_dashboard"))


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------

@app.route("/admin")
@login_required
@role_required("admin")
def admin_dashboard():
    cid = company_admin_id()
    stats = {
        "passengers": query("SELECT COUNT(DISTINCT b.user_id) AS c FROM bookings b JOIN schedules s ON s.id=b.schedule_id JOIN buses bus ON bus.id=s.bus_id WHERE bus.company_id=?", (cid,), one=True)["c"],
        "bookings": query("SELECT COUNT(*) AS c FROM bookings b JOIN schedules s ON s.id=b.schedule_id JOIN buses bus ON bus.id=s.bus_id WHERE bus.company_id=?", (cid,), one=True)["c"],
        "confirmed": query("SELECT COUNT(*) AS c FROM bookings b JOIN schedules s ON s.id=b.schedule_id JOIN buses bus ON bus.id=s.bus_id WHERE bus.company_id=? AND b.status='confirmed'", (cid,), one=True)["c"],
        "cancelled": query("SELECT COUNT(*) AS c FROM bookings b JOIN schedules s ON s.id=b.schedule_id JOIN buses bus ON bus.id=s.bus_id WHERE bus.company_id=? AND b.status='cancelled'", (cid,), one=True)["c"],
        "buses": query("SELECT COUNT(*) AS c FROM buses WHERE company_id=? AND is_active=1", (cid,), one=True)["c"],
        "revenue": query("SELECT COALESCE(SUM(p.amount),0) AS s FROM payments p JOIN bookings b ON b.id=p.booking_id JOIN schedules s ON s.id=b.schedule_id JOIN buses bus ON bus.id=s.bus_id WHERE bus.company_id=? AND p.status='success'", (cid,), one=True)["s"],
        "messages": 0,
        "schedules": query("SELECT COUNT(*) AS c FROM schedules s JOIN buses bus ON bus.id=s.bus_id WHERE bus.company_id=? AND s.is_active=1", (cid,), one=True)["c"],
    }
    company = query("SELECT name FROM companies WHERE id=?", (cid,), one=True)
    recent = query("""SELECT b.booking_ref, b.passenger_name, b.travel_date, b.total_amount, b.status,
                  r.origin, r.destination FROM bookings b JOIN schedules s ON s.id=b.schedule_id
                  JOIN buses bus ON bus.id=s.bus_id JOIN routes r ON r.id=s.route_id
                  WHERE bus.company_id=? ORDER BY b.created_at DESC LIMIT 8""", (cid,))
    return render_template("admin/dashboard.html", stats=stats, recent_bookings=recent, company_name=company["name"] if company else "Company")


@app.route("/admin/bookings")
@login_required
@role_required("admin")
def admin_bookings():
    bookings = query(
        """SELECT b.*, r.origin, r.destination, bus.registration_number
           FROM bookings b
           JOIN schedules s ON s.id = b.schedule_id
           JOIN routes r ON r.id = s.route_id
           JOIN buses bus ON bus.id = s.bus_id
           WHERE bus.company_id=? ORDER BY b.created_at DESC LIMIT 100""", (company_admin_id(),)
    )
    return render_template("admin/bookings.html", bookings=bookings)


@app.route("/admin/messages")
@login_required
@role_required("super_admin")
def admin_messages():
    messages = query("SELECT * FROM contact_messages ORDER BY created_at DESC")
    return render_template("admin/messages.html", messages=messages)


@app.route("/admin/messages/<int:msg_id>/read", methods=["POST"])
@login_required
@role_required("super_admin")
def admin_mark_read(msg_id):
    execute("UPDATE contact_messages SET is_read=1 WHERE id=?", (msg_id,))
    return redirect(url_for("admin_messages"))


@app.route("/admin/users")
@login_required
@role_required("admin")
def admin_users():
    users = query("SELECT id, full_name, email, phone, role, assigned_plate, is_active, created_at FROM users WHERE company_id=? ORDER BY created_at DESC", (company_admin_id(),))
    return render_template("admin/users.html", users=users)




@app.route("/driver/apply", methods=["GET", "POST"])
def driver_apply():
    if current_user():
        return redirect(url_for("index"))
    companies = query("SELECT id, name FROM companies WHERE is_active=1 ORDER BY name")
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        national_id = request.form.get("national_id", "").strip()
        licence = request.form.get("licence_number", "").strip()
        category = request.form.get("licence_category", "").strip().upper()
        company_id = request.form.get("company_id", "").strip()
        plate = request.form.get("requested_plate", "").strip().upper()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        if not all([full_name, email, phone, national_id, licence, category, company_id, password, confirm_password]):
            flash("Complete all required driver application fields.", "danger")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
        elif password != confirm_password:
            flash("The password and confirmation do not match.", "danger")
        elif query("SELECT 1 FROM users WHERE LOWER(email)=LOWER(?)", (email,), one=True) or query("SELECT 1 FROM driver_applications WHERE LOWER(email)=LOWER(?)", (email,), one=True):
            flash("An account or application already uses this email.", "warning")
        else:
            execute("""INSERT INTO driver_applications
                (full_name,email,phone,national_id,licence_number,licence_category,company_id,requested_plate,password_hash)
                VALUES (?,?,?,?,?,?,?,?,?)""",
                (full_name,email,phone,national_id,licence,category,int(company_id),plate,generate_password_hash(password)))
            flash("Driver application submitted. After administrator approval, sign in using the password you created.", "success")
            return redirect(url_for("login"))
    return render_template("driver/apply.html", companies=companies)


@app.route("/admin/driver-applications")
@login_required
@role_required("admin")
def admin_driver_applications():
    applications = query("""SELECT a.*, c.name AS company_name FROM driver_applications a
                            JOIN companies c ON c.id=a.company_id WHERE a.company_id=? ORDER BY a.created_at DESC""", (company_admin_id(),))
    return render_template("admin/driver_applications.html", applications=applications)


@app.route("/admin/driver-applications/<int:application_id>/review", methods=["POST"])
@login_required
@role_required("admin")
def admin_review_driver_application(application_id):
    app_record = query("SELECT * FROM driver_applications WHERE id=? AND company_id=?", (application_id, company_admin_id()), one=True)
    decision = request.form.get("decision")
    note = request.form.get("admin_note", "").strip()
    if not app_record or app_record["status"] != "pending":
        flash("Application not found or already reviewed.", "warning")
    elif decision == "approve":
        plate = app_record["requested_plate"]
        bus = query("SELECT * FROM buses WHERE UPPER(registration_number)=UPPER(?) AND company_id=? AND is_active=1 AND is_verified=1", (plate, app_record["company_id"]), one=True) if plate else None
        if not bus:
            flash("Approve a verified bus for this company first, then review this application again.", "warning")
            return redirect(url_for("admin_driver_applications"))
        execute("""INSERT INTO users (full_name,email,phone,password_hash,role,national_id,assigned_plate,
                   driver_access_code_hash,is_active,driver_status,license_number,license_category,company_id)
                   VALUES (?,?,?,?, 'driver', ?, ?, NULL,1,'approved',?,?,?)""",
                (app_record["full_name"],app_record["email"],app_record["phone"],app_record["password_hash"],
                 app_record["national_id"],bus["registration_number"],
                 app_record["licence_number"],app_record["licence_category"],app_record["company_id"]))
        execute("UPDATE driver_applications SET status='approved',admin_note=? WHERE id=?", (note, application_id))
        flash("Driver approved. The driver can now sign in using the personal password created during application.", "success")
    elif decision == "reject":
        execute("UPDATE driver_applications SET status='rejected',admin_note=? WHERE id=?", (note, application_id))
        flash("Driver application rejected.", "info")
    return redirect(url_for("admin_driver_applications"))


@app.route("/admin/fares", methods=["GET", "POST"])
@login_required
@role_required("super_admin")
def admin_fares():
    if request.method == "POST":
        route_id = request.form.get("route_id", type=int)
        amount = request.form.get("amount", type=float)
        note = request.form.get("source_note", "").strip()
        verified = 1 if request.form.get("is_verified") == "yes" else 0
        if not route_id or amount is None or amount <= 0 or not note:
            flash("Enter a valid fare and identify the official tariff source.", "danger")
        else:
            execute("""INSERT INTO route_fares (route_id,amount,source_note,is_verified,updated_at)
                       VALUES (?,?,?,?,CURRENT_TIMESTAMP)
                       ON CONFLICT(route_id) DO UPDATE SET amount=excluded.amount,source_note=excluded.source_note,
                       is_verified=excluded.is_verified,updated_at=CURRENT_TIMESTAMP""",
                    (route_id,amount,note,verified))
            execute("UPDATE schedules SET base_price=? WHERE route_id=?", (amount,route_id))
            flash("Route fare saved and synchronized to passenger listings and existing schedules. Drivers can use it only when marked verified.", "success")
        return redirect(url_for("admin_fares"))
    fares = query("""SELECT r.id AS route_id,r.origin,r.destination,rf.amount,rf.source_note,rf.is_verified
                     FROM routes r LEFT JOIN route_fares rf ON rf.route_id=r.id ORDER BY r.origin,r.destination""")
    return render_template("admin/fares.html", fares=fares)


@app.route("/admin/buses/<int:bus_id>/verify", methods=["POST"])
@login_required
@role_required("admin")
def admin_verify_bus(bus_id):
    bus = query("SELECT * FROM buses WHERE id=? AND company_id=?", (bus_id, company_admin_id()), one=True)
    if not bus:
        flash("Bus not found.", "danger")
    else:
        execute("UPDATE buses SET is_verified=? WHERE id=?", (0 if bus["is_verified"] else 1, bus_id))
        flash("Bus verification status updated.", "success")
    return redirect(url_for("admin_buses"))


@app.route("/api/passenger/location/<int:booking_id>", methods=["POST"])
@login_required
@role_required("passenger")
def api_passenger_location(booking_id):
    booking = query("SELECT * FROM bookings WHERE id=? AND user_id=? AND status='confirmed'", (booking_id,current_user()["id"]), one=True)
    if not booking:
        return jsonify({"error":"Confirmed booking not found"}), 404
    data = request.get_json(silent=True) or {}
    if data.get("stop") is True:
        execute("UPDATE passenger_locations SET shared=0,updated_at=CURRENT_TIMESTAMP WHERE booking_id=? AND user_id=?", (booking_id,current_user()["id"]))
        return jsonify({"ok":True,"message":"Location sharing has been stopped for this booking."})
    try:
        lat, lng = float(data.get("latitude")), float(data.get("longitude"))
        if not (-90 <= lat <= 90 and -180 <= lng <= 180): raise ValueError
    except (TypeError, ValueError):
        return jsonify({"error":"Invalid GPS coordinates"}), 400
    execute("""INSERT INTO passenger_locations (booking_id,user_id,latitude,longitude,shared,updated_at)
               VALUES (?,?,?,?,1,CURRENT_TIMESTAMP)
               ON CONFLICT(booking_id) DO UPDATE SET latitude=excluded.latitude,longitude=excluded.longitude,
               shared=1,updated_at=CURRENT_TIMESTAMP""", (booking_id,current_user()["id"],lat,lng))
    return jsonify({"ok":True,"message":"Your pickup location is shared with your assigned driver for this booking."})


@app.route("/api/driver/locations/<int:schedule_id>")
@login_required
@role_required("driver")
def api_driver_locations(schedule_id):
    schedule = query("SELECT * FROM schedules WHERE id=? AND bus_id=?", (schedule_id,session.get("driver_bus_id")), one=True)
    if not schedule:
        return jsonify({"error":"Unauthorized"}), 403
    rows = query("""SELECT pl.latitude,pl.longitude,pl.updated_at,b.booking_ref,b.passenger_name,b.passenger_phone
                    FROM passenger_locations pl JOIN bookings b ON b.id=pl.booking_id
                    WHERE b.schedule_id=? AND b.status='confirmed' AND pl.shared=1""", (schedule_id,))
    return jsonify({"locations":[dict(r) for r in rows]})


@app.route("/admin/users/<int:user_id>/toggle", methods=["POST"])
@login_required
@role_required("admin")
def admin_toggle_user(user_id):
    target = query("SELECT * FROM users WHERE id=? AND role='driver' AND company_id=?", (user_id, company_admin_id()), one=True)
    if not target:
        flash("Driver account not found.", "danger")
    else:
        new_state = 0 if target["is_active"] else 1
        execute("UPDATE users SET is_active=? WHERE id=?", (new_state,user_id))
        flash("Driver account suspended." if not new_state else "Driver account reactivated.", "success")
    return redirect(url_for("admin_users"))


@app.route("/super-admin", methods=["GET", "POST"])
@login_required
@role_required("super_admin")
def super_admin_dashboard():
    issued = None
    if request.method == "POST":
        action = request.form.get("action", "create_company")
        if action == "invite_admin":
            cid = request.form.get("company_id", type=int)
            admin_name = request.form.get("admin_name", "").strip()
            admin_email = request.form.get("admin_email", "").strip().lower()
            admin_phone = request.form.get("admin_phone", "").strip()
            company_password = request.form.get("company_password", "").strip()
            company = query("SELECT * FROM companies WHERE id=? AND is_active=1", (cid,), one=True)
            if not company or not all([admin_name, admin_email, admin_phone, company_password]) or len(company_password) < 8:
                flash("Choose an active company and complete admin details. Company verification password must be at least 8 characters.", "danger")
            elif query("SELECT 1 FROM users WHERE LOWER(email)=LOWER(?) OR phone=?", (admin_email, admin_phone), one=True):
                flash("That admin email or phone is already registered.", "warning")
            else:
                otp = secrets.token_urlsafe(8)
                placeholder_password = secrets.token_urlsafe(24)
                execute("""INSERT INTO users (full_name,email,phone,password_hash,role,company_id,is_active,
                             admin_invite_otp_hash,company_access_code_hash,admin_invite_expires_at,admin_invite_used)
                             VALUES (?,?,?,?, 'admin', ?,0,?,?,?,0)""",
                        (admin_name, admin_email, admin_phone, generate_password_hash(placeholder_password), cid,
                         generate_password_hash(otp), generate_password_hash(company_password),
                         (datetime.utcnow()+timedelta(hours=48)).isoformat()))
                issued = {"company": company["name"], "admin": admin_name, "email": admin_email, "phone": admin_phone,
                          "otp": otp, "company_password": company_password,
                          "activation_url": url_for("activate_company_admin", _external=True)}
                flash("Company-admin invitation created. Copy the one-time credentials below; the OTP expires in 48 hours.", "success")
        else:
            name = request.form.get("name", "").strip()
            phone = request.form.get("phone", "").strip()
            email = request.form.get("email", "").strip().lower()
            description = request.form.get("description", "").strip()
            company_password = request.form.get("company_password", "").strip()
            admin_name = request.form.get("admin_name", "").strip()
            admin_email = request.form.get("admin_email", "").strip().lower()
            admin_phone = request.form.get("admin_phone", "").strip()
            if not all([name, company_password, admin_name, admin_email, admin_phone]) or len(company_password) < 8:
                flash("Complete company and admin details. Company verification password must be at least 8 characters.", "danger")
            elif query("SELECT 1 FROM companies WHERE LOWER(name)=LOWER(?)", (name,), one=True):
                flash("A company with this name already exists.", "warning")
            elif query("SELECT 1 FROM users WHERE LOWER(email)=LOWER(?) OR phone=?", (admin_email, admin_phone), one=True):
                flash("That admin email or phone is already registered.", "warning")
            else:
                otp = secrets.token_urlsafe(8)
                cid = execute("INSERT INTO companies (name,phone,email,description,is_active,verification_code_hash) VALUES (?,?,?,?,1,?)",
                              (name, phone, email, description, generate_password_hash(company_password)))
                placeholder_password = secrets.token_urlsafe(24)
                execute("""INSERT INTO users (full_name,email,phone,password_hash,role,company_id,is_active,
                             admin_invite_otp_hash,company_access_code_hash,admin_invite_expires_at,admin_invite_used)
                             VALUES (?,?,?,?, 'admin', ?,0,?,?,?,0)""",
                        (admin_name, admin_email, admin_phone, generate_password_hash(placeholder_password), cid,
                         generate_password_hash(otp), generate_password_hash(company_password),
                         (datetime.utcnow()+timedelta(hours=48)).isoformat()))
                issued = {"company": name, "admin": admin_name, "email": admin_email, "phone": admin_phone,
                          "otp": otp, "company_password": company_password,
                          "activation_url": url_for("activate_company_admin", _external=True)}
                flash("Company and company-admin invitation created. Copy the one-time credentials below; the OTP expires in 48 hours.", "success")
    companies = query("""SELECT c.id,c.name,c.phone,c.email,c.is_active,
                        COUNT(DISTINCT u.id) AS admins FROM companies c LEFT JOIN users u
                        ON u.company_id=c.id AND u.role='admin' GROUP BY c.id ORDER BY c.name""")
    return render_template("super_admin/dashboard.html", companies=companies, issued=issued)


@app.route("/admin/companies", methods=["GET", "POST"])
@login_required
@role_required("super_admin")
def admin_companies():
    return redirect(url_for("super_admin_dashboard"))


@app.route("/admin/companies/<int:company_id>/toggle", methods=["POST"])
@login_required
@role_required("super_admin")
def admin_toggle_company(company_id):
    c = query("SELECT * FROM companies WHERE id=?", (company_id,), one=True)
    if not c:
        flash("Company not found.", "danger")
    else:
        new_val = 0 if c["is_active"] else 1
        execute("UPDATE companies SET is_active=? WHERE id=?", (new_val, company_id))
        flash("Company status updated.", "success")
    return redirect(url_for("admin_companies"))


@app.route("/admin/buses", methods=["GET", "POST"])
@login_required
@role_required("admin")
def admin_buses():
    if request.method == "POST":
        company_id = company_admin_id()
        registration = request.form.get("registration_number", "").strip().upper()
        model = request.form.get("model", "").strip()
        total_seats = int(request.form.get("total_seats") or 45)
        amenities = request.form.get("amenities", "").strip() or "AC, WiFi"
        if not company_id or not registration:
            flash("Company and plate number are required.", "danger")
        elif query("SELECT 1 FROM buses WHERE registration_number=?", (registration,), one=True):
            flash("That plate number already exists.", "warning")
        else:
            execute(
                """INSERT INTO buses (company_id, registration_number, model, total_seats, amenities, is_active, is_verified)
                   VALUES (?,?,?,?,?,1,0)""",
                (company_id, registration, model, total_seats, amenities)
            )
            flash(f"Bus {registration} added.", "success")
            return redirect(url_for("admin_buses"))
    buses = query(
        """SELECT b.*, c.name AS company_name FROM buses b
           JOIN companies c ON c.id = b.company_id WHERE b.company_id=? ORDER BY b.registration_number""", (company_admin_id(),)
    )
    companies = query("SELECT id, name FROM companies WHERE id=? AND is_active=1", (company_admin_id(),))
    return render_template("admin/buses.html", buses=buses, companies=companies)


@app.route("/admin/routes", methods=["GET", "POST"])
@login_required
@role_required("super_admin")
def admin_routes():
    if request.method == "POST":
        origin = request.form.get("origin", "").strip().title()
        destination = request.form.get("destination", "").strip().title()
        if not origin or not destination or origin.casefold() == destination.casefold():
            flash("Enter two different route locations.", "danger")
        elif query("SELECT 1 FROM routes WHERE LOWER(origin)=LOWER(?) AND LOWER(destination)=LOWER(?)", (origin,destination), one=True):
            flash("This route already exists.", "warning")
        else:
            execute("INSERT INTO routes (origin,destination,is_active) VALUES (?,?,1)", (origin,destination))
            flash("Route added. Add and verify its official fare in Government Fares before drivers publish journeys.", "success")
            return redirect(url_for("admin_routes"))
    routes = query("SELECT * FROM routes ORDER BY origin,destination")
    return render_template("admin/routes.html", routes=routes)


@app.route("/admin/schedules")
@login_required
@role_required("admin")
def admin_schedules():
    schedules = query(
        """SELECT s.*, bus.registration_number, r.origin, r.destination, u.full_name AS driver_name,
                  rf.is_verified AS fare_verified
           FROM schedules s
           JOIN buses bus ON bus.id = s.bus_id
           JOIN routes r ON r.id = s.route_id
           LEFT JOIN route_fares rf ON rf.route_id=r.id
           LEFT JOIN users u ON u.id=s.driver_id
           WHERE bus.company_id=? ORDER BY COALESCE(s.travel_date, ''), s.departure_time""", (company_admin_id(),)
    )
    return render_template("admin/schedules.html", schedules=schedules)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    init_db()
    print("\n" + "=" * 60)
    print("  Rwanda Bus Booking System")
    print("  Open http://127.0.0.1:5000 in your browser")
    print("  Super Admin credentials are printed once during first database setup.")
    print("  Passenger: passenger@demo.rw / demo123")
    print("  Driver:    driver1@rwandabus.rw / driver123  (plate: RAD 100A)")
    print("=" * 60 + "\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
