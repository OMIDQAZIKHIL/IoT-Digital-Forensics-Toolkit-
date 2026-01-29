
from flask import Flask, jsonify, request, render_template_string, send_from_directory
from flask_cors import CORS
from database.db_manager import DatabaseManager
from services.log_processor import LogProcessor
from services.alert_system import AlertSystem
from services.forensic_reporter import ForensicReporter
from services.device_auth import DeviceAuthService
from api.routes import api_bp
import os
import sys
import argparse
import logging

app = Flask(__name__)
CORS(app)

# Initialize services
db_manager = DatabaseManager()
log_processor = LogProcessor(db_manager)

# Initialize core services only (forensic-focused)
alert_system = AlertSystem(db_manager)
forensic_reporter = ForensicReporter(db_manager)
device_auth = DeviceAuthService(db_manager)

# Register blueprints
app.register_blueprint(api_bp, url_prefix='/api')
from api.auth_routes import auth_bp
app.register_blueprint(auth_bp, url_prefix='/api/auth')

@app.route('/')
def index():
    return jsonify({"message": "IoT Forensics Toolkit API", "status": "running", "modes": ["api", "cli"]})

@app.route('/dashboard')
def dashboard():
    """Serve the IoT forensic dashboard"""
    try:
        with open('project.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        return html_content
    except FileNotFoundError:
        return jsonify({"error": "Dashboard not found"}), 404

@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve static files"""
    return send_from_directory('static', filename)

@app.route('/logs.html')
def logs_page():
    """Serve the detailed logs page"""
    try:
        with open('logs.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        return html_content
    except FileNotFoundError:
        return jsonify({"error": "Logs page not found"}), 404

@app.route('/admin.html')
def admin_page():
    """Serve the admin panel page"""
    try:
        with open('admin.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        return html_content
    except FileNotFoundError:
        return jsonify({"error": "Admin panel not found"}), 404

@app.route('/health')
def health_check():
    return jsonify({
        "status": "healthy", 
        "database": db_manager.check_connection(),
        "services": {
            "features": [
                "log_processing",
                "forensic_reporting",
                "device_authentication"
            ]
        }
    })

@app.route('/api/features')
def get_features():
    """Get list of available forensic-focused features"""
    features = {
        "core_features": [
            "IoT Device Log Collection",
            "Forensic Log Analysis",
            "Security Incident Investigation",
            "Comprehensive Forensic Reporting"
        ],
        "forensic_capabilities": [
            "Case-based Investigation",
            "Chain of Custody Tracking",
            "Evidence Integrity (Read-only)",
            "Protocol-aware Log Parsing"
        ]
    }
    return jsonify(features)

# Removed system status endpoint (real-time & ML insights) for forensic-only focus

def run_cli_mode():
    """Run the CLI dashboard"""
    from cli_dashboard import CLIDashboard
    dashboard = CLIDashboard()
    dashboard.run()

def run_api_client():
    """Run the API client"""
    from api_client import IoTForensicAPIClient
    client = IoTForensicAPIClient()
    
    print("🔒 IoT Forensic API Client")
    print("=" * 40)
    
    while True:
        print("\nAPI Client Options:")
        print("1. View devices")
        print("2. View logs")
        print("3. Get analytics")
        print("4. Generate report")
        print("5. Exit")
        
        choice = input("Select option (1-6): ")
        
        if choice == "1":
            devices = client.get_devices()
            if devices:
                print(f"\nFound {len(devices)} devices:")
                for device in devices:
                    print(f"  - {device['name']}: {device['status']}")
            else:
                print("No devices found")
                
        elif choice == "2":
            logs = client.get_logs()
            if logs:
                print(f"\nFound {len(logs)} logs:")
                for log in logs[:5]:
                    print(f"  - {log.get('device')}: {log.get('message')[:50]}...")
            else:
                print("No logs found")
                
        elif choice == "3":
            analytics = client.get_analytics()
            if analytics:
                print(f"\nAnalytics:")
                for key, value in analytics.items():
                    print(f"  - {key}: {value}")
            else:
                print("No analytics data")
                
        elif choice == "4":
            client.generate_forensic_report()
            
        elif choice == "5":
            break
        else:
            print("Invalid option")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='IoT Forensics Toolkit')
    parser.add_argument('--mode', choices=['api', 'cli', 'client', 'generate-data'], default='api',
                       help='Mode to run: api (Flask server), cli (CLI dashboard), client (API client), or generate-data (populate with sample data)')
    parser.add_argument('--port', type=int, default=5000, help='Port for API server')
    parser.add_argument('--host', default='0.0.0.0', help='Host for API server')
    
    args = parser.parse_args()
    
    # Initialize database tables
    db_manager.init_database()
    device_auth.init_auth_tables()
    
    if args.mode == 'cli':
        print("🖥️ Starting CLI Dashboard Mode...")
        run_cli_mode()
    elif args.mode == 'client':
        print("📡 Starting API Client Mode...")
        run_api_client()
    elif args.mode == 'generate-data':
        print("🔄 Generating Sample Data...")
        from utils.sample_data_generator import SampleDataGenerator
        generator = SampleDataGenerator(db_manager)
        result = generator.populate_test_environment()
        
        print("\n✅ Sample data generation completed!")
        print(f"Generated {result['logs_generated']} logs and {result['alerts_generated']} alerts")
        print("You can now start the API server to explore the forensic system.")
    else:
        print(f"🌐 Starting API Server Mode on {args.host}:{args.port}...")
        app.run(host=args.host, port=args.port, debug=True)
