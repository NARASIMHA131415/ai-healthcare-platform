#!/bin/bash
echo "🚀 Starting HealthAI Nexus Setup..."

# Install requirements
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Run the application
echo "🏃 Running application..."
python3 app.py
