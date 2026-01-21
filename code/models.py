"""SQLAlchemy models for TOR Checker."""
from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Index, UniqueConstraint
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


def utc_now():
    return datetime.now(timezone.utc)


class TorNode(Base):
    """TOR exit node model."""
    __tablename__ = 'tor_nodes'
    
    id = Column(Integer, primary_key=True)
    node_id = Column(String(64), nullable=False, index=True)
    exit_address = Column(String(45), nullable=False, index=True)
    published = Column(DateTime, nullable=False)
    last_status = Column(DateTime, nullable=False)
    exit_address_date = Column(DateTime, nullable=False)
    first_seen = Column(DateTime, default=utc_now)
    last_seen = Column(DateTime, default=utc_now, onupdate=utc_now)
    is_active = Column(Boolean, default=True, index=True)
    
    __table_args__ = (
        UniqueConstraint('node_id', 'exit_address', name='uq_node_exit'),
        Index('idx_exit_address_active', 'exit_address', 'is_active'),
    )
    
    def to_dict(self):
        return {
            'node_id': self.node_id,
            'published': self.published.isoformat() if self.published else None,
            'last_status': self.last_status.isoformat() if self.last_status else None,
            'exit_address_date': self.exit_address_date.isoformat() if self.exit_address_date else None,
            'first_seen': self.first_seen.isoformat() if self.first_seen else None,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None,
            'is_active': self.is_active
        }


class UpdateLog(Base):
    """Update history log."""
    __tablename__ = 'update_log'
    
    id = Column(Integer, primary_key=True)
    updated_at = Column(DateTime, default=utc_now)
    nodes_count = Column(Integer)
    new_nodes = Column(Integer)
    updated_nodes = Column(Integer)
    deactivated_nodes = Column(Integer)
    
    def to_dict(self):
        return {
            'time': self.updated_at.isoformat() if self.updated_at else None,
            'nodes_count': self.nodes_count,
            'new_nodes': self.new_nodes,
            'updated_nodes': self.updated_nodes,
            'deactivated_nodes': self.deactivated_nodes
        }


# Database setup
engine = None
Session = None


def init_db(database_url: str):
    """Initialize database connection."""
    global engine, Session
    engine = create_engine(database_url, pool_pre_ping=True, pool_recycle=300)
    Session = sessionmaker(bind=engine)
    Base.metadata.create_all(engine)


def get_session():
    """Get database session."""
    return Session()
