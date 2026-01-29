from flask import Blueprint, jsonify, request
from datetime import datetime
import json

api_bp = Blueprint('api', __name__)

 
 
 

 

 
from flask import Blueprint, jsonify, request
from datetime import datetime
import json

api_bp = Blueprint('api', __name__)

@api_bp.route('/logs', methods=['GET'])
def get_logs():
    """Get device logs with optional filtering - Real authentication events only"""
    from app import db_manager
    
    device = request.args.get('device')
    severity = request.args.get('severity')
    limit = int(request.args.get('limit', 100))
    auth_only = request.args.get('auth_only', 'true').lower() == 'true'
    
    try:
        # Get logs, filtering for authentication events if requested
        if auth_only:
            query = """
                SELECT l.*, d.device_name, d.device_type, d.location
                FROM logs l
                LEFT JOIN devices d ON l.device_id = d.id
                WHERE l.protocol = 'AUTH' OR l.message LIKE '%login%' OR l.message LIKE '%logout%' OR l.message LIKE '%authentication%'
            """
        else:
            query = """
                SELECT l.*, d.device_name, d.device_type, d.location
                FROM logs l
                LEFT JOIN devices d ON l.device_id = d.id
            """
        
        conditions = []
        params = []
        
        if device:
            conditions.append("d.device_name = ?")
            params.append(device)
            
        if severity:
            conditions.append("l.severity = ?")
            params.append(severity)
        
        if conditions:
            if auth_only:
                query += " AND " + " AND ".join(conditions)
            else:
                query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY l.timestamp DESC LIMIT ?"
        params.append(limit)
        
        logs = db_manager.execute_query(query, params, fetch=True)
        
        return jsonify({
            'status': 'success',
            'data': logs if logs else [],
            'count': len(logs) if logs else 0,
            'filter_applied': 'authentication_events_only' if auth_only else 'all_logs'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/devices', methods=['GET'])
def get_devices():
    """Get list of monitored devices"""
    from app import db_manager
    
    try:
        devices = db_manager.get_devices()
        return jsonify({
            'status': 'success',
            'data': devices,
            'count': len(devices) if devices else 0
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/devices/<int:device_id>', methods=['DELETE'])
def delete_device(device_id):
    """Delete a device"""
    from app import db_manager
    
    try:
        # Check if device exists
        device = db_manager.execute_query(
            "SELECT * FROM devices WHERE id = ?", 
            (device_id,), 
            fetch=True
        )
        
        if not device or len(device) == 0:
            return jsonify({
                'status': 'error',
                'message': 'Device not found'
            }), 404
        
        # Delete the device
        result = db_manager.execute_query(
            "DELETE FROM devices WHERE id = ?",
            (device_id,),
            fetch=False
        )
        
        if result:
            return jsonify({
                'status': 'success',
                'message': f'Device deleted successfully'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to delete device'
            }), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/devices', methods=['POST'])
def add_device():
    """Add a new device"""
    from app import db_manager
    
    try:
        data = request.get_json()
        device_name = data.get('device_name')
        device_type = data.get('device_type')
        location = data.get('location')
        
        if not device_name or not device_type:
            return jsonify({
                'status': 'error',
                'message': 'Device name and type are required'
            }), 400
        
        device_id = db_manager.insert_device(device_name, device_type, location)
        
        if device_id:
            return jsonify({
                'status': 'success',
                'message': 'Device added successfully',
                'device_id': device_id
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to add device'
            }), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/devices/<int:device_id>/online-status', methods=['POST'])
def update_device_online_status(device_id):
    """Update device online status (online/offline)"""
    from app import db_manager
    
    try:
        data = request.get_json()
        new_status = data.get('online_status', 'online')  # 'online' or 'offline'
        
        if new_status not in ['online', 'offline']:
            return jsonify({
                'status': 'error',
                'message': 'Invalid online status. Must be "online" or "offline"'
            }), 400
        
        # Check if device exists
        device = db_manager.execute_query(
            "SELECT * FROM devices WHERE id = ?",
            (device_id,),
            fetch=True
        )
        
        if not device or len(device) == 0:
            return jsonify({
                'status': 'error',
                'message': 'Device not found'
            }), 404
        
        # Update device online status
        result = db_manager.execute_query(
            "UPDATE devices SET online_status = ? WHERE id = ?",
            (new_status, device_id),
            fetch=False
        )
        
        if result:
            return jsonify({
                'status': 'success',
                'message': f'Device online status updated to {new_status}',
                'device_id': device_id,
                'new_status': new_status
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to update device online status'
            }), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/devices/<int:device_id>/status', methods=['POST'])
def update_device_status(device_id):
    """Update device status (active/inactive)"""
    from app import db_manager
    
    try:
        data = request.get_json()
        new_status = data.get('status', 'active')  # 'active' or 'inactive'
        
        if new_status not in ['active', 'inactive']:
            return jsonify({
                'status': 'error',
                'message': 'Invalid status. Must be "active" or "inactive"'
            }), 400
        
        # Check if device exists
        device = db_manager.execute_query(
            "SELECT * FROM devices WHERE id = ?",
            (device_id,),
            fetch=True
        )
        
        if not device or len(device) == 0:
            return jsonify({
                'status': 'error',
                'message': 'Device not found'
            }), 404
        
        # Update device status
        result = db_manager.execute_query(
            "UPDATE devices SET status = ? WHERE id = ?",
            (new_status, device_id),
            fetch=False
        )
        
        if result:
            return jsonify({
                'status': 'success',
                'message': f'Device status updated to {new_status}',
                'device_id': device_id,
                'new_status': new_status
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to update device status'
            }), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/alerts/<int:alert_id>/resolve', methods=['POST'])
def resolve_alert(alert_id):
    """Resolve an alert"""
    from app import db_manager
    
    try:
        result = db_manager.execute_query(
            "UPDATE alerts SET status = 'resolved', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (alert_id,),
            fetch=False
        )
        
        if result:
            return jsonify({
                'status': 'success',
                'message': 'Alert resolved successfully'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to resolve alert'
            }), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/analytics', methods=['GET'])
def get_analytics():
    """Get analytics data (forensic-focused)"""
    from app import db_manager
    
    try:
        logs = db_manager.get_logs(limit=1000)
        devices = db_manager.get_devices()
        alerts = db_manager.get_alerts()

        analytics = {
            "total_logs": len(logs) if logs else 0,
            "total_devices": len(devices) if devices else 0,
            "total_alerts": len(alerts) if alerts else 0,
            "active_alerts": len([a for a in alerts if a.get('status') == 'open']) if alerts else 0,
            "high_severity_events": len([l for l in logs if l.get('severity') == 'high']) if logs else 0,
            "attack_events": len([l for l in logs if l.get('attack_type')]) if logs else 0
        }
        
        return jsonify({
            'status': 'success',
            'data': analytics
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/alerts', methods=['GET'])
def get_alerts():
    """Get security alerts"""
    from app import db_manager
    
    status = request.args.get('status')
    severity = request.args.get('severity')
    
    try:
        alerts = db_manager.get_alerts(status=status)
        
        if severity:
            alerts = [alert for alert in alerts if alert.get('severity') == severity]
        
        return jsonify({
            'status': 'success',
            'data': alerts,
            'count': len(alerts) if alerts else 0
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/real-time/monitor', methods=['GET'])
def get_real_time_monitoring():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@api_bp.route('/real-time/start', methods=['POST'])
def start_real_time_monitoring():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@api_bp.route('/real-time/stop', methods=['POST'])
def stop_real_time_monitoring():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@api_bp.route('/visualization/dashboard', methods=['GET'])
def get_dashboard_visualization():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@api_bp.route('/network/analysis', methods=['GET'])
def get_network_analysis():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@api_bp.route('/reports/forensic', methods=['POST'])
def generate_forensic_report():
    """Generate comprehensive forensic report"""
    from app import db_manager
    from services.forensic_reporter import ForensicReporter
    
    data = request.get_json()
    time_period = data.get('time_period', '7d')
    output_format = data.get('format', 'html')
    
    try:
        reporter = ForensicReporter(db_manager)
        report = reporter.generate_comprehensive_report(time_period, output_format)
        
        if report:
            # Save report
            report_id = f"FR_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            filename = reporter.save_report(report, report_id, output_format)
            
            return jsonify({
                'status': 'success',
                'data': {
                    'report_id': report_id,
                    'filename': filename,
                    'format': output_format,
                    'generated_at': datetime.now().isoformat()
                }
            })
        else:
            return jsonify({'status': 'error', 'message': 'Failed to generate report'}), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@api_bp.route('/reports/download-pdf', methods=['GET'])
def download_pdf_report():
    """Generate and download actual PDF report"""
    from app import db_manager
    from flask import make_response, send_file
    from datetime import datetime
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    import io
    
    try:
        devices = db_manager.get_devices()
        logs = db_manager.get_logs(limit=1000)
        alerts = db_manager.get_alerts()
        
        # Compute evidence hash for integrity banner
        import json
        import hashlib
        import textwrap
        evidence_payload = {
            'logs': logs,
            'devices': devices,
            'alerts': alerts
        }
        evidence_hash = hashlib.sha256(json.dumps(evidence_payload, default=str, sort_keys=True).encode()).hexdigest()
        wrapped_hash = ' '.join(textwrap.wrap(evidence_hash, 32))

        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        # Container for PDF elements
        elements = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        # Title
        title = Paragraph("IoT Forensics Toolkit Report", title_style)
        elements.append(title)
        elements.append(Spacer(1, 12))
        
        # Generated timestamp
        timestamp = Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal'])
        elements.append(timestamp)
        elements.append(Spacer(1, 20))

        # Evidence integrity section (keeps original styling tone)
        integrity_heading = Paragraph("Evidence Integrity", heading_style)
        elements.append(integrity_heading)
        integrity_data = [
            ['Hash Algorithm', 'SHA-256'],
            ['Evidence Hash', wrapped_hash],
            ['Integrity Note', 'Hash computed over logs, devices, and alerts included in this report']
        ]
        integrity_table = Table(integrity_data, colWidths=[2.5*inch, 3.5*inch])
        integrity_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(integrity_table)
        elements.append(Spacer(1, 20))
        
        # Executive Summary
        summary_heading = Paragraph("Executive Summary", heading_style)
        elements.append(summary_heading)
        
        summary_data = [
            ['Metric', 'Count'],
            ['Total Devices', str(len(devices) if devices else 0)],
            ['Total Events', str(len(logs) if logs else 0)],
            ['Total Alerts', str(len(alerts) if alerts else 0)],
            ['Open Alerts', str(len([a for a in alerts if a.get('status')=='open']) if alerts else 0)]
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 20))
        
        # Severity Analysis
        if logs:
            high_count = len([l for l in logs if l.get('severity')=='high'])
            medium_count = len([l for l in logs if l.get('severity')=='medium'])
            low_count = len([l for l in logs if l.get('severity')=='low'])
            
            severity_heading = Paragraph("Severity Analysis", heading_style)
            elements.append(severity_heading)
            
            severity_data = [
                ['Severity Level', 'Count'],
                ['High Severity', str(high_count)],
                ['Medium Severity', str(medium_count)],
                ['Low Severity', str(low_count)]
            ]
            
            severity_table = Table(severity_data, colWidths=[3*inch, 2*inch])
            severity_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ffebee')),
                ('BACKGROUND', (0, 2), (-1, -2), colors.HexColor('#fff8e1')),
                ('BACKGROUND', (0, 3), (-1, -1), colors.HexColor('#e8f5e9')),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(severity_table)
            elements.append(Spacer(1, 20))
            
            # Recent Events
            events_heading = Paragraph("Recent Security Events (Last 20)", heading_style)
            elements.append(events_heading)
            
            events_data = [['Timestamp', 'Device', 'Severity', 'Message']]
            for log in logs[:20]:
                events_data.append([
                    str(log.get('timestamp', 'N/A'))[:19],
                    str(log.get('device_name', 'Unknown'))[:20],
                    str(log.get('severity', 'N/A')).upper(),
                    str(log.get('message', ''))[:40]
                ])
            
            events_table = Table(events_data, colWidths=[1.5*inch, 1.5*inch, 1*inch, 2.5*inch])
            events_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(events_table)
            elements.append(Spacer(1, 20))
        
        # Device Status
        if devices:
            devices_heading = Paragraph("Device Status", heading_style)
            elements.append(devices_heading)
            
            device_data = [['Device Name', 'Type', 'Status', 'Location']]
            for device in devices[:15]:
                device_data.append([
                    str(device.get('device_name', 'Unknown'))[:20],
                    str(device.get('device_type', 'N/A'))[:15],
                    str(device.get('status', 'unknown')).upper(),
                    str(device.get('location', 'N/A'))[:20]
                ])
            
            device_table = Table(device_data, colWidths=[1.8*inch, 1.5*inch, 1*inch, 2.2*inch])
            device_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(device_table)
            elements.append(Spacer(1, 20))
        
        # Recommendations
        rec_heading = Paragraph("Security Recommendations", heading_style)
        elements.append(rec_heading)
        
        recommendations = [
            "Prioritize monitoring of high-risk IoT assets managed by the toolkit",
            "Enforce strong device authentication and MFA for all critical endpoints",
            "Keep device firmware, credentials, and policies updated on a regular cadence",
            "Segment IoT networks from corporate and guest traffic to limit blast radius",
            "Enable evidence collection and alerting via the IoT Forensics Toolkit"
        ]
        
        for rec in recommendations:
            bullet = Paragraph(f"• {rec}", styles['Normal'])
            elements.append(bullet)
            elements.append(Spacer(1, 6))
        
        elements.append(Spacer(1, 30))
        footer = Paragraph("IoT Forensics Toolkit © 2026", 
                          ParagraphStyle('footer', parent=styles['Normal'], 
                                       alignment=TA_CENTER, textColor=colors.grey))
        elements.append(footer)
        
        # Build PDF
        doc.build(elements)
        
        # Get PDF from buffer
        buffer.seek(0)
        
        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'forensic_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        )
        
    except Exception as e:
        return jsonify({'status':'error','message':str(e)}), 500

@api_bp.route('/anomalies/detect', methods=['POST'])
def detect_anomalies():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@api_bp.route('/ml/train', methods=['POST'])
def train_ml_model():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@api_bp.route('/security/score/<int:device_id>', methods=['GET'])
def get_device_security_score():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@api_bp.route('/logs/correlation', methods=['GET'])
def get_log_correlation():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@api_bp.route('/admin/login', methods=['POST'])
def admin_login():
    """Admin panel login endpoint"""
    from app import db_manager
    import hashlib
    
    try:
        data = request.get_json()
        email = data.get('email', '')
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({
                'status': 'error',
                'message': 'Email and password are required'
            }), 400
        
        # Check database for user
        users = db_manager.get_user_by_email(email)
        
        if users and len(users) > 0:
            user = users[0]  # Get first user from list
            # Hash the provided password to compare
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            # Verify password and check if user is admin
            if user['password'] == password_hash:
                if user['role'] == 'admin':
                    # Check if user is active
                    if user['status'] == 'active':
                        # Update last login
                        db_manager.update_user_last_login(user['id'])
                        
                        return jsonify({
                            'status': 'success',
                            'message': 'Admin login successful',
                            'user': {
                                'name': user['name'],
                                'email': user['email'],
                                'role': user['role']
                            }
                        })
                    else:
                        return jsonify({
                            'status': 'error',
                            'message': 'Account is inactive. Please contact administrator.'
                        }), 401
                else:
                    return jsonify({
                        'status': 'error',
                        'message': 'Access denied. Admin privileges required.'
                    }), 403
        
        return jsonify({
            'status': 'error',
            'message': 'Invalid email or password'
        }), 401
        
    except Exception as e:
        print(f"Admin login error: {e}")
        return jsonify({
            'status': 'error',
            'message': 'Login error occurred'
        }), 500

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Enhanced health check endpoint"""
    from app import db_manager
    
    try:
        # Check database connection
        db_status = db_manager.check_connection()
        
        # Check recent activity
        recent_logs = db_manager.execute_query(
            "SELECT COUNT(*) as count FROM logs WHERE timestamp >= datetime('now', '-1 hour')",
            fetch=True
        )
        
        recent_log_count = recent_logs[0]['count'] if recent_logs else 0
        
        status = {
            'status': 'healthy',
            'database': db_status,
            'recent_activity': {
                'logs_last_hour': recent_log_count
            },
            'timestamp': datetime.now().isoformat(),
            'version': '1.0.0',
            'features': [
                'forensic_reporting',
                'alerts',
                'device_inventory',
                'log_analysis'
            ]
        }
        
        return jsonify(status)
        
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500


# USER MANAGEMENT ENDPOINTS
@api_bp.route('/users', methods=['GET'])
def get_users():
    """Get all users"""
    from app import db_manager
    
    try:
        users = db_manager.get_all_users()
        return jsonify({
            'status': 'success',
            'data': users if users else [],
            'users': users if users else [],
            'count': len(users) if users else 0
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@api_bp.route('/users', methods=['POST'])
def create_user():
    """Create a new user"""
    from app import db_manager
    import logging
    
    try:
        data = request.get_json()
        name = data.get('name')
        email = data.get('email')
        password = data.get('password')
        role = data.get('role', 'viewer')
        status = data.get('status', 'active')
        
        logging.info(f"📝 User creation request: {name} ({email}) - Role: {role}")
        
        if not all([name, email, password]):
            logging.warning(f"❌ Missing required fields for user creation")
            return jsonify({
                'status': 'error',
                'message': 'Name, email, and password are required'
            }), 400
        
        # Check if email already exists
        existing = db_manager.get_user_by_email(email)
        if existing and len(existing) > 0:
            logging.warning(f"❌ Email already exists: {email}")
            return jsonify({
                'status': 'error',
                'message': 'Email already registered'
            }), 400
        
        user_id = db_manager.create_user(name, email, password, role, status)
        
        if user_id:
            logging.info(f"✅ User created successfully: ID {user_id}, {name} ({email})")
            return jsonify({
                'status': 'success',
                'message': 'User created successfully',
                'user_id': user_id
            }), 201
        else:
            logging.error(f"❌ Failed to create user in database")
            return jsonify({
                'status': 'error',
                'message': 'Failed to create user'
            }), 500
            
    except Exception as e:
        logging.error(f"❌ User creation error: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@api_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Delete a user"""
    from app import db_manager
    
    try:
        result = db_manager.delete_user(user_id)
        
        if result:
            return jsonify({
                'status': 'success',
                'message': 'User deleted successfully'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to delete user'
            }), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@api_bp.route('/users/<int:user_id>/status', methods=['POST'])
def update_user_status(user_id):
    """Update user status"""
    from app import db_manager
    
    try:
        data = request.get_json()
        status = data.get('status', 'active')
        
        if status not in ['active', 'inactive']:
            return jsonify({
                'status': 'error',
                'message': 'Invalid status. Must be "active" or "inactive"'
            }), 400
        
        result = db_manager.update_user_status(user_id, status)
        
        if result:
            return jsonify({
                'status': 'success',
                'message': f'User status updated to {status}'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to update user status'
            }), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@api_bp.route('/users/<int:user_id>/role', methods=['POST'])
def update_user_role(user_id):
    """Update user role"""
    from app import db_manager
    
    try:
        data = request.get_json()
        role = data.get('role', 'analyst')
        
        if role not in ['admin', 'analyst']:
            return jsonify({
                'status': 'error',
                'message': 'Invalid role. Must be "admin" or "analyst"'
            }), 400
        
        result = db_manager.update_user_role(user_id, role)
        
        if result:
            return jsonify({
                'status': 'success',
                'message': f'User role updated to {role}'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to update user role'
            }), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@api_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Update user details"""
    from app import db_manager
    
    try:
        data = request.get_json()
        name = data.get('name')
        email = data.get('email')
        role = data.get('role')
        status = data.get('status')
        
        if not name or not email:
            return jsonify({
                'status': 'error',
                'message': 'Name and email are required'
            }), 400
        
        if role and role not in ['admin', 'analyst']:
            return jsonify({
                'status': 'error',
                'message': 'Invalid role'
            }), 400
        
        # Build update query
        updates = []
        params = []
        
        if name:
            updates.append("name = ?")
            params.append(name)
        if email:
            updates.append("email = ?")
            params.append(email)
        if role:
            updates.append("role = ?")
            params.append(role)
        if status:
            updates.append("status = ?")
            params.append(status)
        
        params.append(user_id)
        query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
        
        result = db_manager.execute_query(query, tuple(params), fetch=False)
        
        if result:
            return jsonify({
                'status': 'success',
                'message': 'User updated successfully'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to update user'
            }), 500
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500
