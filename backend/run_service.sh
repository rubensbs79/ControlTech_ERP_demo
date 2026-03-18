#!/bin/bash

# Script wrapper para systemd - Backend ControlTech ERP (porta 8002)
cd /opt/ControlTech_ERP/backend
source venv/bin/activate
exec uvicorn app.main:app --host 0.0.0.0 --port 8002
