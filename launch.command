#!/bin/bash
cd /Users/angelajzhang/gtm-tool

echo "Starting Applied Compute GTM Tool..."
echo "Opening at http://localhost:8501"
echo "(Press Ctrl+C in this window to stop it)"
echo ""

python3 -m streamlit run app.py
