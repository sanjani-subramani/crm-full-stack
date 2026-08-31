#!/usr/bin/env python3
"""
Telecom SIM Management System - Startup Script
Run this to start the server.
"""
import os
import sys

# Ensure we run from the correct directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from database import init_all_dbs

print("=" * 50)
print("  TELECOM SIM MANAGEMENT SYSTEM")
print("=" * 50)
print("Initializing databases...")
init_all_dbs()
print("Starting server on http://localhost:8000")
print("API Docs available at http://localhost:8000/docs")
print("=" * 50)

import uvicorn
uvicorn.run(
    "backend.main:app",
    host="0.0.0.0",
    port=8000,
    reload=True,
    reload_dirs=["backend"]
)
