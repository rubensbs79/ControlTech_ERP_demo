#!/bin/bash

# Script wrapper para systemd - Frontend ControlTech ERP (porta 8001)
cd /opt/ControlTech_ERP/frontend
exec npx serve -s dist -l tcp://0.0.0.0:8001
