from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from database import get_db

router = APIRouter()

class ChargingProfile(BaseModel):
    customer_id: str
    major_priority: Optional[int] = None
    minor_priority: Optional[int] = None
    consumption_classification: Optional[str] = None
    tps_charging_interval: Optional[str] = None  # per minute / per second
    ucid: Optional[str] = None                   # Usage Counter ID
    threshold_factor_1: Optional[float] = None
    threshold_factor_2: Optional[float] = None
    threshold_factor_3: Optional[float] = None

@router.get("/")
def get_all():
    conn = get_db("charging")
    rows = conn.execute("SELECT * FROM charging_profiles ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/{customer_id}")
def get_by_customer(customer_id: str):
    conn = get_db("charging")
    rows = conn.execute("SELECT * FROM charging_profiles WHERE customer_id=?", (customer_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.post("/")
def create_profile(profile: ChargingProfile):
    conn = get_db("charging")
    cur = conn.execute("""
        INSERT INTO charging_profiles (customer_id, major_priority, minor_priority,
        consumption_classification, tps_charging_interval, ucid,
        threshold_factor_1, threshold_factor_2, threshold_factor_3)
        VALUES (?,?,?,?,?,?,?,?,?)
    """, (profile.customer_id, profile.major_priority, profile.minor_priority,
          profile.consumption_classification, profile.tps_charging_interval,
          profile.ucid, profile.threshold_factor_1, profile.threshold_factor_2,
          profile.threshold_factor_3))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"message": "Charging profile created", "id": new_id}

@router.put("/{id}")
def update_profile(id: int, profile: ChargingProfile):
    conn = get_db("charging")
    conn.execute("""
        UPDATE charging_profiles SET major_priority=?, minor_priority=?,
        consumption_classification=?, tps_charging_interval=?, ucid=?,
        threshold_factor_1=?, threshold_factor_2=?, threshold_factor_3=? WHERE id=?
    """, (profile.major_priority, profile.minor_priority, profile.consumption_classification,
          profile.tps_charging_interval, profile.ucid, profile.threshold_factor_1,
          profile.threshold_factor_2, profile.threshold_factor_3, id))
    conn.commit()
    conn.close()
    return {"message": "Charging profile updated"}

@router.delete("/{id}")
def delete_profile(id: int):
    conn = get_db("charging")
    conn.execute("DELETE FROM charging_profiles WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return {"message": "Charging profile deleted"}
