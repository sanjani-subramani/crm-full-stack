from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid
from database import get_db

router = APIRouter()

class Plan(BaseModel):
    poid: Optional[str] = None
    product_description: str
    spec_subtype: str         # addon / promotion / bundle
    payment_type: str         # prepaid / postpaid / both
    offering_type: str        # recurring / one-time
    active_period_length: int
    active_period_units: str  # hours / days / months
    quota: str                # MB / GB / unlimited / min / UNT
    subscription_fee: float
    price: float
    bill_cycle_enable: bool = True
    service_type: str         # data / voice / sms / social_media
    tps_social_groups: Optional[str] = None

@router.get("/plans")
def get_all_plans():
    conn = get_db("catalog")
    rows = conn.execute("SELECT * FROM plans ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/plans/{poid}")
def get_plan(poid: str):
    conn = get_db("catalog")
    row = conn.execute("SELECT * FROM plans WHERE poid=?", (poid,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Plan not found")
    return dict(row)

@router.post("/plans")
def create_plan(plan: Plan):
    poid = plan.poid or str(uuid.uuid4())[:8].upper()
    conn = get_db("catalog")
    try:
        conn.execute("""
            INSERT INTO plans (poid, product_description, spec_subtype, payment_type,
            offering_type, active_period_length, active_period_units, quota,
            subscription_fee, price, bill_cycle_enable, service_type, tps_social_groups)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (poid, plan.product_description, plan.spec_subtype, plan.payment_type,
              plan.offering_type, plan.active_period_length, plan.active_period_units,
              plan.quota, plan.subscription_fee, plan.price,
              1 if plan.bill_cycle_enable else 0,
              plan.service_type, plan.tps_social_groups))
        conn.commit()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()
    return {"message": "Plan created", "poid": poid}

@router.put("/plans/{poid}")
def update_plan(poid: str, plan: Plan):
    conn = get_db("catalog")
    conn.execute("""
        UPDATE plans SET product_description=?, spec_subtype=?, payment_type=?,
        offering_type=?, active_period_length=?, active_period_units=?, quota=?,
        subscription_fee=?, price=?, bill_cycle_enable=?, service_type=?, tps_social_groups=?
        WHERE poid=?
    """, (plan.product_description, plan.spec_subtype, plan.payment_type,
          plan.offering_type, plan.active_period_length, plan.active_period_units,
          plan.quota, plan.subscription_fee, plan.price,
          1 if plan.bill_cycle_enable else 0,
          plan.service_type, plan.tps_social_groups, poid))
    conn.commit()
    conn.close()
    return {"message": "Plan updated"}

@router.delete("/plans/{poid}")
def delete_plan(poid: str):
    conn = get_db("catalog")
    conn.execute("DELETE FROM plans WHERE poid=?", (poid,))
    conn.commit()
    conn.close()
    return {"message": "Plan deleted"}
