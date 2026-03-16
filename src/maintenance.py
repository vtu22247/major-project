"""
Maintenance Mode Manager
Handles maintenance mode during model retraining
"""

from pathlib import Path
import json
from datetime import datetime

MAINTENANCE_FILE = Path('data/.maintenance')
STATUS_FILE = Path('data/.maintenance_status.json')

def enable_maintenance(reason="Model retraining in progress"):
    """Enable maintenance mode"""
    MAINTENANCE_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    status = {
        'enabled': True,
        'reason': reason,
        'started_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'estimated_completion': 'Approximately 10-15 minutes'
    }
    
    # Create maintenance flag file
    MAINTENANCE_FILE.touch()
    
    # Save status
    with open(STATUS_FILE, 'w') as f:
        json.dump(status, f, indent=2)
    
    print(f"🔧 Maintenance mode ENABLED: {reason}")

def disable_maintenance():
    """Disable maintenance mode"""
    if MAINTENANCE_FILE.exists():
        MAINTENANCE_FILE.unlink()
    
    status = {
        'enabled': False,
        'completed_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    with open(STATUS_FILE, 'w') as f:
        json.dump(status, f, indent=2)
    
    print(f"✅ Maintenance mode DISABLED")

def is_maintenance_mode():
    """Check if maintenance mode is active"""
    return MAINTENANCE_FILE.exists()

def get_maintenance_status():
    """Get maintenance mode status and details"""
    if not is_maintenance_mode():
        return None
    
    if STATUS_FILE.exists():
        try:
            with open(STATUS_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    
    return {
        'enabled': True,
        'reason': 'System maintenance in progress',
        'started_at': 'Unknown',
        'estimated_completion': 'Soon'
    }
