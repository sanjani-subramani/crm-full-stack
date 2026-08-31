from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from database import get_db

router = APIRouter()

class CRMEntry(BaseModel):
    customer_id: str
    siebel_action: Optional[str] = None
    portal_plan_deal: Optional[str] = None
    siebel_description: Optional[str] = None
    enable_subscription: bool = False
    enable_unsubscription: bool = False
    eligible_packages: Optional[str] = None
    plan_type: Optional[str] = None       # prepaid / postpaid
    eligible_organisation: Optional[str] = None
    siebel_mrc: Optional[float] = None
    siebel_nrc: Optional[float] = None
    read_only_promotions: bool = False
    allow_ad_promotions: bool = False
    service_type: Optional[str] = None
    siebel_spec_subtype: Optional[str] = None  # bundles / upfront / both

@router.get("/")
def get_all():
    conn = get_db("crm")
    rows = conn.execute("SELECT * FROM crm_entries ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.get("/{customer_id}")
def get_by_customer(customer_id: str):
    conn = get_db("crm")
    rows = conn.execute("SELECT * FROM crm_entries WHERE customer_id=?", (customer_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]

@router.post("/")
def create_entry(entry: CRMEntry):
    conn = get_db("crm")
    conn.execute("""
        INSERT INTO crm_entries (customer_id, siebel_action, portal_plan_deal,
        siebel_description, enable_subscription, enable_unsubscription, eligible_packages,
        plan_type, eligible_organisation, siebel_mrc, siebel_nrc, read_only_promotions,
        allow_ad_promotions, service_type, siebel_spec_subtype)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (entry.customer_id, entry.siebel_action, entry.portal_plan_deal,
          entry.siebel_description, 1 if entry.enable_subscription else 0,
          1 if entry.enable_unsubscription else 0, entry.eligible_packages,
          entry.plan_type, entry.eligible_organisation, entry.siebel_mrc,
          entry.siebel_nrc, 1 if entry.read_only_promotions else 0,
          1 if entry.allow_ad_promotions else 0, entry.service_type,
          entry.siebel_spec_subtype))
    conn.commit()
    conn.close()
    return {"message": "CRM entry created"}

@router.put("/{id}")
def update_entry(id: int, entry: CRMEntry):
    conn = get_db("crm")
    conn.execute("""
        UPDATE crm_entries SET siebel_action=?, portal_plan_deal=?, siebel_description=?,
        enable_subscription=?, enable_unsubscription=?, eligible_packages=?, plan_type=?,
        eligible_organisation=?, siebel_mrc=?, siebel_nrc=?, read_only_promotions=?,
        allow_ad_promotions=?, service_type=?, siebel_spec_subtype=? WHERE id=?
    """, (entry.siebel_action, entry.portal_plan_deal, entry.siebel_description,
          1 if entry.enable_subscription else 0, 1 if entry.enable_unsubscription else 0,
          entry.eligible_packages, entry.plan_type, entry.eligible_organisation,
          entry.siebel_mrc, entry.siebel_nrc, 1 if entry.read_only_promotions else 0,
          1 if entry.allow_ad_promotions else 0, entry.service_type,
          entry.siebel_spec_subtype, id))
    conn.commit()
    conn.close()
    return {"message": "CRM entry updated"}

@router.delete("/{id}")
def delete_entry(id: int):
    conn = get_db("crm")
    conn.execute("DELETE FROM crm_entries WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return {"message": "CRM entry deleted"}
