# Telecom SIM Management System

A full-stack SIM card management system built with **FastAPI** (Python) + HTML/CSS/JS frontend.

## Architecture

```
CRM  ──REST──▶  Order Manager  ──▶  Billing
 │                   │              Activation System (HLR + HSS)
 └──REST──▶  CIS     └──REST──▶  Charging
             
Catalog  ──REST──▶  CRM
```

## Use Cases Supported

1. **SIM Card Activation**
2. **Deactivation**
3. **Suspend**
4. **Resume**
5. **Disconnect**
6. **Subscription**
7. **Un-Subscription**

## Setup Instructions

### 1. Install Python 3.9+

Make sure Python is installed:
```bash
python --version
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the System

```bash
python run.py
```

OR directly:
```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

### 4. Open in Browser

```
http://localhost:8000
```

### 5. API Documentation (Swagger UI)

```
http://localhost:8000/docs
```

---

## Module Overview

| Module | DB File | Description |
|--------|---------|-------------|
| Catalog | catalog.db | Plans (299/399/499/Unlimited), POID, pricing |
| CRM | crm.db | Siebel fields, plan deal, service type |
| CIS | cis.db | Customer ID, address, region, state |
| Billing | billing.db | Deals, validity, status |
| Charging | charging.db | Priority, TPS interval, threshold factors |
| Order Manager | order_manager.db | All 7 use cases as orders |
| Activation | activation.db | HLR + HSS activation records |

## REST API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | /api/catalog/plans | List all plans |
| POST | /api/catalog/plans | Create plan |
| GET | /api/crm/ | List CRM entries |
| POST | /api/crm/ | Create CRM entry |
| GET | /api/cis/ | List customers |
| POST | /api/cis/ | Register customer |
| GET | /api/billing/deals | List deals |
| POST | /api/billing/deals | Create deal |
| GET | /api/charging/ | List charging profiles |
| POST | /api/charging/ | Create charging profile |
| POST | /api/orders/ | Create order (triggers activation) |
| GET | /api/orders/ | List all orders |
| GET | /api/activation/dashboard/summary | Dashboard stats |
