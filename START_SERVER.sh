#!/bin/bash

# IoT Forensics Toolkit - Server Startup Script
# This starts the Flask backend server required for the dashboard

echo "🚀 Starting IoT Forensics Toolkit Server..."
echo ""
echo "📋 Server will be available at:"
echo "   Main Dashboard: http://127.0.0.1:5000/dashboard"
echo "   Admin Panel:    http://127.0.0.1:5000/admin.html"
echo "   API Status:     http://127.0.0.1:5000/health"
echo ""
echo "⚠️  IMPORTANT: Keep this terminal open while using the dashboard!"
echo "   Press Ctrl+C to stop the server"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Start the Flask server
python3 app.py
