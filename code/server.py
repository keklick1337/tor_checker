"""Run Flask application."""
from app import create_app
from config import Config

app = create_app()

if __name__ == '__main__':
    print(f"TOR Checker API Server")
    print(f"Running on http://{Config.HOST}:{Config.PORT}")
    print(f"API endpoint: /api/check?ip=<ip>")
    print(f"Stats endpoint: /api/stats")
    print("-" * 50)
    
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
