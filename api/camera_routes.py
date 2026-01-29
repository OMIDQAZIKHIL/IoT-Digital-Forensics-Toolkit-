
from flask import Blueprint, jsonify, request, Response
from datetime import datetime

camera_bp = Blueprint('camera', __name__)

@camera_bp.route('/cameras', methods=['GET'])
def get_cameras():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@camera_bp.route('/cameras', methods=['POST'])
def add_camera():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@camera_bp.route('/cameras/start', methods=['POST'])
def start_camera_monitoring():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@camera_bp.route('/cameras/stop', methods=['POST'])
def stop_camera_monitoring():
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@camera_bp.route('/cameras/<camera_id>/frame')
def get_camera_frame(camera_id):
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404

@camera_bp.route('/cameras/<camera_id>/stream')
def camera_stream(camera_id):
    return jsonify({'status': 'error', 'message': 'Endpoint removed'}), 404
