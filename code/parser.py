"""Parser for TOR exit-addresses file format."""
import requests
from datetime import datetime
from typing import List
from dataclasses import dataclass


@dataclass
class TorExitNode:
    """Represents a TOR exit node."""
    node_id: str
    published: datetime
    last_status: datetime
    exit_address: str
    exit_address_date: datetime


def parse_datetime(date_str: str) -> datetime:
    """Parse datetime string from TOR exit-addresses format."""
    return datetime.strptime(date_str.strip(), "%Y-%m-%d %H:%M:%S")


def parse_exit_addresses(content: str) -> List[TorExitNode]:
    """
    Parse TOR exit-addresses file content.
    
    Format:
    ExitNode <fingerprint>
    Published <date> <time>
    LastStatus <date> <time>
    ExitAddress <ip> <date> <time>
    """
    nodes = []
    lines = content.strip().split('\n')
    
    current_node = {
        'node_id': None,
        'published': None,
        'last_status': None,
        'exit_address': None,
        'exit_address_date': None
    }
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if line.startswith('ExitNode '):
            # Save previous node if complete
            if current_node['node_id'] and current_node['exit_address']:
                try:
                    node = TorExitNode(
                        node_id=current_node['node_id'],
                        published=parse_datetime(current_node['published']),
                        last_status=parse_datetime(current_node['last_status']),
                        exit_address=current_node['exit_address'],
                        exit_address_date=parse_datetime(current_node['exit_address_date'])
                    )
                    nodes.append(node)
                except (ValueError, TypeError):
                    pass
            
            current_node = {
                'node_id': line[9:].strip(),
                'published': None,
                'last_status': None,
                'exit_address': None,
                'exit_address_date': None
            }
            
        elif line.startswith('Published '):
            current_node['published'] = line[10:].strip()
            
        elif line.startswith('LastStatus '):
            current_node['last_status'] = line[11:].strip()
            
        elif line.startswith('ExitAddress '):
            parts = line[12:].strip().split(' ', 1)
            if len(parts) >= 2:
                current_node['exit_address'] = parts[0]
                current_node['exit_address_date'] = parts[1]
    
    # Don't forget the last node
    if current_node['node_id'] and current_node['exit_address']:
        try:
            node = TorExitNode(
                node_id=current_node['node_id'],
                published=parse_datetime(current_node['published']),
                last_status=parse_datetime(current_node['last_status']),
                exit_address=current_node['exit_address'],
                exit_address_date=parse_datetime(current_node['exit_address_date'])
            )
            nodes.append(node)
        except (ValueError, TypeError):
            pass
    
    return nodes


def fetch_tor_exit_addresses(url: str) -> str:
    """Fetch TOR exit addresses from the given URL."""
    response = requests.get(
        url,
        headers={'User-Agent': 'TOR-Checker/1.0'},
        timeout=30,
        verify=True
    )
    response.raise_for_status()
    return response.text


def fetch_and_parse(url: str) -> List[TorExitNode]:
    """Fetch and parse TOR exit addresses."""
    content = fetch_tor_exit_addresses(url)
    return parse_exit_addresses(content)
    content = fetch_tor_exit_addresses(url)
    return parse_exit_addresses(content)


if __name__ == "__main__":
    # Test parser
    from config import TOR_EXIT_URL
    
    nodes = fetch_and_parse(TOR_EXIT_URL)
    print(f"Parsed {len(nodes)} TOR exit nodes")
    
    if nodes:
        print("\nFirst 3 nodes:")
        for node in nodes[:3]:
            print(f"  Node: {node.node_id[:16]}...")
            print(f"  IP: {node.exit_address}")
            print(f"  Last Status: {node.last_status}")
            print()
