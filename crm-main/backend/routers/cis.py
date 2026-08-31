from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid
from database import get_db

router = APIRouter()

class Customer(BaseModel):
    customer_id: Optional[str] = None
    region: str
    state: str
    district: str
    zip: str
    address1: str
    address2: Optional[str] = None
    geos: Optional[str] = None

@router.get("/")
def get_all():
    conn = get_db("cis")
    rows = conn.execute("SELECT * FROM customers ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/{customer_id}")
def get_customer(customer_id: str):
    conn = get_db("cis")
    row = conn.execute("SELECT * FROM customers WHERE customer_id=?", (customer_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Customer not found")
    return dict(row)

@router.post("/")
def create_customer(customer: Customer):
    cid = customer.customer_id or "CUST-" + str(uuid.uuid4())[:6].upper()
    conn = get_db("cis")
    try:
        conn.execute("""
            INSERT INTO customers (customer_id, region, state, district, zip, address1, address2, geos)
            VALUES (?,?,?,?,?,?,?,?)
        """, (cid, customer.region, customer.state, customer.district,
              customer.zip, customer.address1, customer.address2, customer.geos))
        conn.commit()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()
    return {"message": "Customer created", "customer_id": cid}

@router.put("/{customer_id}")
def update_customer(customer_id: str, customer: Customer):
    conn = get_db("cis")
    conn.execute("""
        UPDATE customers SET region=?, state=?, district=?, zip=?, address1=?, address2=?, geos=?
        WHERE customer_id=?
    """, (customer.region, customer.state, customer.district, customer.zip,
          customer.address1, customer.address2, customer.geos, customer_id))
    conn.commit()
    conn.close()
    return {"message": "Customer updated"}

@router.delete("/{customer_id}")
def delete_customer(customer_id: str):
    conn = get_db("cis")
    conn.execute("DELETE FROM customers WHERE customer_id=?", (customer_id,))
    conn.commit()
    conn.close()
    return {"message": "Customer deleted"}
