import sqlite3
import os

DB_DIR = os.path.join(os.path.dirname(__file__), "dbs")
os.makedirs(DB_DIR, exist_ok=True)

def get_db(name: str):
    path = os.path.join(DB_DIR, f"{name}.db")
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn

def init_all_dbs():
    init_catalog_db()
    init_crm_db()
    init_cis_db()
    init_billing_db()
    init_charging_db()
    init_order_db()
    init_activation_db()
    print("All databases initialized.")

def init_catalog_db():
    conn = get_db("catalog")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS plans (
            poid TEXT PRIMARY KEY,
            product_description TEXT,
            spec_subtype TEXT,  -- addon / promotion / bundle
            payment_type TEXT,  -- prepaid / postpaid / both
            offering_type TEXT, -- recurring / one-time
            active_period_length INTEGER,
            active_period_units TEXT, -- hours / days / months
            quota TEXT,         -- MB / GB / unlimited / min / UNT
            subscription_fee REAL,
            price REAL,
            bill_cycle_enable INTEGER DEFAULT 1,
            service_type TEXT,  -- data / voice / sms / social_media
            tps_social_groups TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def init_crm_db():
    conn = get_db("crm")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS crm_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            siebel_action TEXT,
            portal_plan_deal TEXT,
            siebel_description TEXT,
            enable_subscription INTEGER DEFAULT 0,
            enable_unsubscription INTEGER DEFAULT 0,
            eligible_packages TEXT,
            plan_type TEXT,        -- prepaid / postpaid
            eligible_organisation TEXT,
            siebel_mrc REAL,
            siebel_nrc REAL,
            read_only_promotions INTEGER DEFAULT 0,
            allow_ad_promotions INTEGER DEFAULT 0,
            service_type TEXT,
            siebel_spec_subtype TEXT,  -- bundles / upfront / both
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def init_cis_db():
    conn = get_db("cis")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            region TEXT,
            state TEXT,
            district TEXT,
            zip TEXT,
            address1 TEXT,
            address2 TEXT,
            geos TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def init_billing_db():
    conn = get_db("billing")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS deals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            deal_name TEXT NOT NULL,
            deal_description TEXT,
            poid TEXT,
            status TEXT DEFAULT 'active',
            quantity REAL,
            validity_start TEXT,
            validity_end TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def init_charging_db():
    conn = get_db("charging")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS charging_profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            major_priority INTEGER,
            minor_priority INTEGER,
            consumption_classification TEXT,
            tps_charging_interval TEXT,  -- per minute / per second
            ucid TEXT,                   -- Usage Counter ID
            threshold_factor_1 REAL,
            threshold_factor_2 REAL,
            threshold_factor_3 REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def init_order_db():
    conn = get_db("order_manager")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            order_status TEXT DEFAULT 'pending',
            order_date TEXT,
            action TEXT,  -- activate / deactivate / suspend / resume / disconnect / subscribe / unsubscribe
            plan_poid TEXT,
            cancel INTEGER DEFAULT 0,
            resubmit INTEGER DEFAULT 0,
            disconnect INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def init_activation_db():
    conn = get_db("activation")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS activations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            order_id TEXT NOT NULL,
            action TEXT NOT NULL,
            hlr_status TEXT DEFAULT 'pending',
            hss_status TEXT DEFAULT 'pending',
            activated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
