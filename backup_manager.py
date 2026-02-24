import os
import shutil
import datetime
from audit_logger import logger

class BackupManager:
    """
    Enterprise-grade resilience: Creates snapshots before destructive operations.
    """
    def __init__(self, sandbox_dir):
        self.sandbox_dir = os.path.abspath(sandbox_dir)
        self.backup_dir = os.path.join(os.path.dirname(self.sandbox_dir), "backups")
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
        self.history = []

    def create_backup(self, rel_path):
        """Creates a timestamped snapshot of a file."""
        src_path = os.path.join(self.sandbox_dir, rel_path)
        if not os.path.exists(src_path):
            return None
            
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{timestamp}_{rel_path.replace(os.sep, '_')}.bak"
        dst_path = os.path.join(self.backup_dir, backup_name)
        
        shutil.copy2(src_path, dst_path)
        self.history.append({
            "rel_path": rel_path,
            "backup_path": dst_path,
            "type": "modification",
            "timestamp": timestamp
        })
        logger.log("BACKUP_CREATED", f"Snapshot saved: {backup_name}")
        return dst_path

    def record_deletion(self, rel_path):
        """Stores a snapshot before the file is deleted."""
        return self.create_backup(rel_path)

    def rollback(self):
        """Restores the last state from the history stack."""
        if not self.history:
            return False, "No backup history available."
            
        last_action = self.history.pop()
        target_path = os.path.join(self.sandbox_dir, last_action["rel_path"])
        
        try:
            shutil.copy2(last_action["backup_path"], target_path)
            logger.log("ROLLBACK_SUCCESS", f"Restored {last_action['rel_path']} from {last_action['backup_path']}")
            return True, f"Successfully restored {last_action['rel_path']}"
        except Exception as e:
            return False, f"Rollback failed: {str(e)}"
