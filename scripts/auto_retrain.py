"""
Automated Weekly Retraining Script
Schedules weekly data download and model retraining
"""

import schedule
import time
import subprocess
import sys
from pathlib import Path
from datetime import datetime
import json

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from src.maintenance import enable_maintenance, disable_maintenance

def run_download():
    """Download fresh dataset"""
    print(f"\n{'='*70}")
    print(f"🔄 AUTOMATED DATA DOWNLOAD - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}\n")
    
    try:
        result = subprocess.run(
            [sys.executable, 'scripts/download_data.py'],
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )
        
        if result.returncode == 0:
            print("✅ Data download completed successfully")
            return True
        else:
            print(f"❌ Data download failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error during download: {e}")
        return False

def run_training():
    """Train model with new data"""
    print(f"\n{'='*70}")
    print(f"🤖 AUTOMATED MODEL TRAINING - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}\n")
    
    try:
        result = subprocess.run(
            [sys.executable, 'scripts/train_model.py'],
            capture_output=True,
            text=True,
            timeout=1800  # 30 minute timeout
        )
        
        if result.returncode == 0:
            print("✅ Model training completed successfully")
            
            # Log training completion
            log_training()
            return True
        else:
            print(f"❌ Model training failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error during training: {e}")
        return False

def log_training():
    """Log training history"""
    log_file = Path('data/training_history.json')
    
    # Load existing history
    if log_file.exists():
        with open(log_file, 'r') as f:
            history = json.load(f)
    else:
        history = []
    
    # Add new entry
    entry = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'completed'
    }
    
    # Load metadata if available
    metadata_file = Path('data/raw/metadata.json')
    if metadata_file.exists():
        with open(metadata_file, 'r') as f:
            metadata = json.load(f)
            entry['dataset_size'] = metadata.get('total_urls', 0)
            entry['phishing_count'] = metadata.get('phishing_urls', 0)
            entry['benign_count'] = metadata.get('benign_urls', 0)
    
    history.append(entry)
    
    # Keep only last 52 weeks (1 year)
    history = history[-52:]
    
    # Save
    with open(log_file, 'w') as f:
        json.dump(history, f, indent=2)
    
    print(f"📝 Training logged to {log_file}")

def weekly_retrain():
    """Complete weekly retraining workflow"""
    print(f"\n{'#'*70}")
    print(f"# WEEKLY AUTOMATED RETRAINING STARTED")
    print(f"# {datetime.now().strftime('%A, %B %d, %Y at %H:%M:%S')}")
    print(f"{'#'*70}\n")
    
    try:
        # Enable maintenance mode
        enable_maintenance("Weekly model retraining in progress")
        
        # Step 1: Download fresh data
        if run_download():
            # Step 2: Train model with new data
            if run_training():
                print(f"\n{'='*70}")
                print("🎉 WEEKLY RETRAINING COMPLETED SUCCESSFULLY!")
                print(f"{'='*70}\n")
            else:
                print("\n⚠️ Training failed, keeping old model")
        else:
            print("\n⚠️ Data download failed, skipping training")
    
    finally:
        # Always disable maintenance mode when done
        disable_maintenance()

def main():
    """Main scheduler loop"""
    print("=" * 70)
    print("🤖 AUTOMATED WEEKLY RETRAINING SCHEDULER")
    print("=" * 70)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\nSchedule: Every Monday at 2:00 AM")
    print("Press Ctrl+C to stop\n")
    print("=" * 70)
    
    # Schedule weekly retraining every Monday at 2 AM
    schedule.every().monday.at("02:00").do(weekly_retrain)
    
    # Also allow manual trigger by running this script
    print("\n🔧 Running initial retraining now...")
    weekly_retrain()
    
    print("\n⏰ Scheduler is now running. Waiting for next scheduled run...")
    print("   Next run: Every Monday at 2:00 AM\n")
    
    # Keep running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Scheduler stopped by user")
        print("=" * 70)
