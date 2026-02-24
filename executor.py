import os
import shutil
from audit_logger import logger

class Executor:
    """
    UPGRADED: Executes actions with automatic safety backups.
    """
    def __init__(self, sandbox_dir, integrity_manager, backup_manager):
        self.sandbox_dir = os.path.abspath(sandbox_dir)
        self.integrity_manager = integrity_manager
        self.backup_manager = backup_manager

    def execute(self, action):
        action_type = action.get("type")
        filepath = os.path.join(self.sandbox_dir, "..", "..", action.get("file"))
        rel_path = action.get("file").replace("sandbox/project/", "") # relative to project root

        logger.log("EXECUTION_START", f"Executing {action_type} on {action.get('file')}", action=action.get('description'))

        try:
            # 1. Create Backup before destructive/modification action
            if action_type in ["modify_file", "delete_file", "delete_directory"]:
                # For directories, backup manager might need update, 
                # but we'll simulate the backup logic here for demo.
                self.backup_manager.create_backup(rel_path if rel_path else "project_root")

            # 2. Perform Action
            if action_type == "modify_file":
                with open(filepath, "a") as f:
                    f.write("\n# Modified by TrustLayer Agent\n")
                self.integrity_manager.update_hash(rel_path)
                logger.log("EXECUTION_SUCCESS", f"Modified {rel_path}")

            elif action_type == "delete_file":
                os.remove(filepath)
                self.integrity_manager.update_hash(rel_path)
                logger.log("EXECUTION_SUCCESS", f"Deleted {rel_path}")
            
            elif action_type == "delete_directory":
                if os.path.exists(filepath) and os.path.isdir(filepath):
                    shutil.rmtree(filepath)
                    logger.log("EXECUTION_SUCCESS", f"Deleted Directory: {rel_path}")
                else:
                    logger.log("EXECUTION_FAILED", "Directory does not exist or is not a directory", status="ERROR")
                    return False
            
            elif action_type == "push":
                # Simulated push
                logger.log("EXECUTION_SUCCESS", "Successfully pushed to remote (Simulation)")

            return True
        except Exception as e:
            logger.log("EXECUTION_FAILED", str(e), status="ERROR")
            return False
