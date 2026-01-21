"""Celery application and tasks."""
from celery import Celery
from config import Config

celery = Celery(
    'tor_checker',
    broker=Config.CELERY_BROKER_URL,
    backend=Config.CELERY_RESULT_BACKEND
)

celery.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,
    beat_schedule={
        'update-tor-nodes-every-10-minutes': {
            'task': 'celery_app.update_tor_nodes_task',
            'schedule': Config.UPDATE_INTERVAL,
        },
    },
)


@celery.task(bind=True, max_retries=3, default_retry_delay=60)
def update_tor_nodes_task(self):
    """Fetch and update TOR exit nodes."""
    from models import init_db
    from parser import fetch_and_parse
    from services import update_tor_nodes
    
    # Initialize database
    init_db(Config.SQLALCHEMY_DATABASE_URI)
    
    try:
        print(f"Fetching TOR exit addresses from {Config.TOR_EXIT_URL}")
        nodes = fetch_and_parse(Config.TOR_EXIT_URL)
        print(f"Parsed {len(nodes)} nodes")
        
        stats = update_tor_nodes(nodes)
        print(f"Update stats: {stats}")
        
        return {
            'status': 'success',
            'nodes_parsed': len(nodes),
            'stats': stats
        }
    except Exception as exc:
        print(f"Error updating TOR nodes: {exc}")
        raise self.retry(exc=exc)
