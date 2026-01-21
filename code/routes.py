"""Flask routes."""
import re
from flask import Blueprint, render_template, request, jsonify
from services import check_ip, get_stats

main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)


def validate_ip(ip: str) -> bool:
    """Validate IPv4 address."""
    pattern = r'^(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$'
    return bool(re.match(pattern, ip))


def get_client_ip() -> str:
    """Get client IP from request."""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0].strip()
    if request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP').strip()
    return request.remote_addr


# ==================== Web Routes ====================

@main_bp.route('/')
def index():
    """Main page."""
    stats = get_stats()
    return render_template('index.html', stats=stats)


# ==================== API Routes ====================

@api_bp.route('/check')
def api_check():
    """Check IP via query parameter."""
    ip = request.args.get('ip') or get_client_ip()
    
    if not validate_ip(ip):
        return jsonify({'error': 'Invalid IP address'}), 400
    
    result = check_ip(ip)
    return jsonify(result)


@api_bp.route('/check/<ip>')
def api_check_path(ip):
    """Check IP via path."""
    if not validate_ip(ip):
        return jsonify({'error': 'Invalid IP address'}), 400
    
    result = check_ip(ip)
    return jsonify(result)


@api_bp.route('/stats')
def api_stats():
    """Get database statistics."""
    stats = get_stats()
    return jsonify(stats)


@api_bp.route('/health')
def api_health():
    """Health check endpoint."""
    return jsonify({'status': 'ok'})
