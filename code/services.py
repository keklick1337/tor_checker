"""Database service functions."""
from datetime import datetime, timezone
from typing import Dict, Any, List
from sqlalchemy import func
from models import TorNode, UpdateLog, get_session, utc_now
from parser import TorExitNode


def update_tor_nodes(nodes: List[TorExitNode]) -> Dict[str, int]:
    """Update database with new TOR nodes."""
    stats = {
        'total': len(nodes),
        'new': 0,
        'updated': 0,
        'deactivated': 0
    }
    
    if not nodes:
        return stats
    
    session = get_session()
    try:
        # Get all current active combinations
        current_active = set(
            (n.node_id, n.exit_address) 
            for n in session.query(TorNode).filter_by(is_active=True).all()
        )
        
        # New active combinations
        new_active = set((node.node_id, node.exit_address) for node in nodes)
        
        # Deactivate old nodes
        to_deactivate = current_active - new_active
        if to_deactivate:
            for node_id, exit_address in to_deactivate:
                session.query(TorNode).filter_by(
                    node_id=node_id, 
                    exit_address=exit_address
                ).update({
                    'is_active': False,
                    'last_seen': utc_now()
                })
            stats['deactivated'] = len(to_deactivate)
        
        # Insert or update nodes
        for node in nodes:
            existing = session.query(TorNode).filter_by(
                node_id=node.node_id,
                exit_address=node.exit_address
            ).first()
            
            if existing:
                existing.published = node.published
                existing.last_status = node.last_status
                existing.exit_address_date = node.exit_address_date
                existing.last_seen = utc_now()
                existing.is_active = True
                stats['updated'] += 1
            else:
                new_node = TorNode(
                    node_id=node.node_id,
                    exit_address=node.exit_address,
                    published=node.published,
                    last_status=node.last_status,
                    exit_address_date=node.exit_address_date
                )
                session.add(new_node)
                stats['new'] += 1
        
        # Log the update
        log = UpdateLog(
            nodes_count=stats['total'],
            new_nodes=stats['new'],
            updated_nodes=stats['updated'],
            deactivated_nodes=stats['deactivated']
        )
        session.add(log)
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
    
    return stats


def check_ip(ip_address: str) -> Dict[str, Any]:
    """Check if IP address belongs to TOR network."""
    result = {
        'ip': ip_address,
        'is_tor': False,
        'is_active': False,
        'nodes': [],
        'last_seen': None,
        'first_seen': None
    }
    
    session = get_session()
    try:
        nodes = session.query(TorNode).filter_by(exit_address=ip_address)\
            .order_by(TorNode.last_seen.desc()).all()
        
        if nodes:
            result['is_tor'] = True
            result['is_active'] = any(n.is_active for n in nodes)
            result['last_seen'] = max(n.last_seen for n in nodes).isoformat()
            result['first_seen'] = min(n.first_seen for n in nodes).isoformat()
            result['nodes'] = [n.to_dict() for n in nodes]
    finally:
        session.close()
    
    return result


def get_stats() -> Dict[str, Any]:
    """Get database statistics."""
    session = get_session()
    try:
        total_nodes = session.query(TorNode).count()
        active_nodes = session.query(TorNode).filter_by(is_active=True).count()
        unique_ips = session.query(func.count(func.distinct(TorNode.exit_address))).scalar()
        active_ips = session.query(func.count(func.distinct(TorNode.exit_address)))\
            .filter(TorNode.is_active == True).scalar()
        
        last_update = session.query(UpdateLog).order_by(UpdateLog.updated_at.desc()).first()
        
        return {
            'total_nodes': total_nodes,
            'active_nodes': active_nodes,
            'unique_ips': unique_ips,
            'active_ips': active_ips,
            'last_update': last_update.to_dict() if last_update else None
        }
    finally:
        session.close()
