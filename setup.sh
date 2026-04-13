#!/bin/bash
echo "Setting up Applied Compute GTM Tool..."
echo ""

# Upgrade pip first
python3 -m pip install --upgrade pip --quiet

# Install dependencies
python3 -m pip install -r requirements.txt

echo ""
echo "Setup complete."
echo "Double-click 'launch.command' to start the tool anytime."
