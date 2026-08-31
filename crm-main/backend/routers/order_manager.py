from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime
from database import get_db

router = APIRouter()

VALID_ACTIONS = ["activate", "deactivate", "suspend", "resume", "disconnect", "subscribe", "unsubscribe"]

class Order(BaseModel):
    customer_id: str
    action: str   # one of the 7 use cases
    plan_poid: Optional[str] = None

class OrderUpdate(BaseModel):
    order_status: Optional[str] = None
    cancel: Optional[bool] = None
    resubmit: Optional[bool] = None
    disconnect: Optional[bool] = None

@router.get("/")
def get_all_orders():
    conn = get_db("order_manager")
    rows = conn.execute("SELECT * FROM orders ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/{order_id}")
def get_order(order_id: str):
    conn = get_db("order_manager")
    row = conn.execute("SELECT * FROM orders WHERE order_id=?", (order_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Order not found")
    return dict(row)

@router.get("/customer/{customer_id}")
def get_orders_by_customer(customer_id: str):
    conn = get_db("order_manager")
    rows = conn.execute("SELECT * FROM orders WHERE customer_id=? ORDER BY created_at DESC", (customer_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.post("/")
def create_order(order: Order):
    if order.action not in VALID_ACTIONS:
        raise HTTPException(status_code=400, detail=f"Invalid action. Must be one of: {VALID_ACTIONS}")
    order_id = "ORD-" + str(uuid.uuid4())[:8].upper()
    order_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db("order_manager")
    conn.execute("""
        INSERT INTO orders (order_id, customer_id, order_status, order_date, action, plan_poid)
        VALUES (?,?,?,?,?,?)
    """, (order_id, order.customer_id, "pending", order_date, order.action, order.plan_poid))
    conn.commit()
    conn.close()

    # Trigger activation system for activate action
    if order.action in ["activate", "deactivate", "suspend", "resume", "disconnect"]:
        _trigger_activation(order.customer_id, order_id, order.action)

    return {"message": "Order created", "order_id": order_id, "status": "pending"}

@router.put("/{order_id}")
def update_order(order_id: str, update: OrderUpdate):
    conn = get_db("order_manager")
    row = conn.execute("SELECT * FROM orders WHERE order_id=?", (order_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Order not found")

    if update.order_status:
        conn.execute("UPDATE orders SET order_status=? WHERE order_id=?", (update.order_status, order_id))
    if update.cancel is not None:
        conn.execute("UPDATE orders SET cancel=? WHERE order_id=?", (1 if update.cancel else 0, order_id))
    if update.resubmit is not None:
        conn.execute("UPDATE orders SET resubmit=? WHERE order_id=?", (1 if update.resubmit else 0, order_id))
    if update.disconnect is not None:
        conn.execute("UPDATE orders SET disconnect=? WHERE order_id=?", (1 if update.disconnect else 0, order_id))
    conn.commit()
    conn.close()
    return {"message": "Order updated"}

def _trigger_activation(customer_id: str, order_id: str, action: str):
    conn = get_db("activation")
    conn.execute("""
        INSERT INTO activations (customer_id, order_id, action, hlr_status, hss_status)
        VALUES (?,?,?,?,?)
    """, (customer_id, order_id, action, "processing", "processing"))
    conn.commit()
    # Simulate success
    conn.execute("""
        UPDATE activations SET hlr_status='success', hss_status='success'
        WHERE order_id=?
    """, (order_id,))
    conn.commit()
    conn.close()
    # Update order status
    db = get_db("order_manager")
    db.execute("UPDATE orders SET order_status='completed' WHERE order_id=?", (order_id,))
    db.commit()
    db.close()
