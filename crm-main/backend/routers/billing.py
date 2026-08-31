from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from database import get_db

router = APIRouter()

class Deal(BaseModel):
    deal_name: str
    deal_description: Optional[str] = None
    poid: Optional[str] = None
    status: str = "active"
    quantity: Optional[float] = None
    validity_start: Optional[str] = None
    validity_end: Optional[str] = None

@router.get("/deals")
def get_all():
    conn = get_db("billing")
    rows = conn.execute("SELECT * FROM deals ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/deals/{id}")
def get_deal(id: int):
    conn = get_db("billing")
    row = conn.execute("SELECT * FROM deals WHERE id=?", (id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Deal not found")
    return dict(row)

@router.post("/deals")
def create_deal(deal: Deal):
    conn = get_db("billing")
    cur = conn.execute("""
        INSERT INTO deals (deal_name, deal_description, poid, status, quantity, validity_start, validity_end)
        VALUES (?,?,?,?,?,?,?)
    """, (deal.deal_name, deal.deal_description, deal.poid, deal.status,
          deal.quantity, deal.validity_start, deal.validity_end))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"message": "Deal created", "id": new_id}

@router.put("/deals/{id}")
def update_deal(id: int, deal: Deal):
    conn = get_db("billing")
    conn.execute("""
        UPDATE deals SET deal_name=?, deal_description=?, poid=?, status=?,
        quantity=?, validity_start=?, validity_end=? WHERE id=?
    """, (deal.deal_name, deal.deal_description, deal.poid, deal.status,
          deal.quantity, deal.validity_start, deal.validity_end, id))
    conn.commit()
    conn.close()
    return {"message": "Deal updated"}

@router.delete("/deals/{id}")
def delete_deal(id: int):
    conn = get_db("billing")
    conn.execute("DELETE FROM deals WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return {"message": "Deal deleted"}
