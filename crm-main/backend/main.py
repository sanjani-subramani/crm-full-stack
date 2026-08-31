from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import sqlite3
import os

from routers import catalog, crm, cis, billing, charging, order_manager, activation

app = FastAPI(title="Telecom SIM Management System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(catalog.router, prefix="/api/catalog", tags=["Catalog"])
app.include_router(crm.router, prefix="/api/crm", tags=["CRM"])
app.include_router(cis.router, prefix="/api/cis", tags=["CIS"])
app.include_router(billing.router, prefix="/api/billing", tags=["Billing"])
app.include_router(charging.router, prefix="/api/charging", tags=["Charging"])
app.include_router(order_manager.router, prefix="/api/orders", tags=["Order Manager"])
app.include_router(activation.router, prefix="/api/activation", tags=["Activation"])

# Serve frontend
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/static", StaticFiles(directory=os.path.join(frontend_path, "static")), name="static")

@app.get("/")
def serve_frontend():
    return FileResponse(os.path.join(frontend_path, "index.html"))

@app.get("/health")
def health():
    return {"status": "ok", "message": "Telecom SIM Management System running"}

if __name__ == "__main__":
    import uvicorn
    from database import init_all_dbs
    init_all_dbs()
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
