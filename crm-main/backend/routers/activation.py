from fastapi import APIRouter, HTTPException
from database import get_db

router = APIRouter()

@router.get("/")
def get_all():
    conn = get_db("activation")
    rows = conn.execute("SELECT * FROM activations ORDER BY activated_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/{customer_id}")
def get_by_customer(customer_id: str):
    conn = get_db("activation")
    rows = conn.execute("SELECT * FROM activations WHERE customer_id=? ORDER BY activated_at DESC", (customer_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/order/{order_id}")
def get_by_order(order_id: str):
    conn = get_db("activation")
    row = conn.execute("SELECT * FROM activations WHERE order_id=?", (order_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Activation not found")
    return dict(row)

@router.get("/dashboard/summary")
def dashboard_summary():
    act_conn = get_db("activation")
    order_conn = get_db("order_manager")

    total = act_conn.execute("SELECT COUNT(*) as c FROM activations").fetchone()["c"]
    hlr_ok = act_conn.execute("SELECT COUNT(*) as c FROM activations WHERE hlr_status='success'").fetchone()["c"]
    hss_ok = act_conn.execute("SELECT COUNT(*) as c FROM activations WHERE hss_status='success'").fetchone()["c"]

    by_action = act_conn.execute("""
        SELECT action, COUNT(*) as count FROM activations GROUP BY action
    """).fetchall()

    pending_orders = order_conn.execute("""
        SELECT COUNT(*) as c FROM orders WHERE order_status='pending'
    """).fetchone()["c"]
    completed_orders = order_conn.execute("""
        SELECT COUNT(*) as c FROM orders WHERE order_status='completed'
    """).fetchone()["c"]

    act_conn.close()
    order_conn.close()

    return {
        "total_activations": total,
        "hlr_success": hlr_ok,
        "hss_success": hss_ok,
        "by_action": [dict(r) for r in by_action],
        "pending_orders": pending_orders,
        "completed_orders": completed_orders
    }
