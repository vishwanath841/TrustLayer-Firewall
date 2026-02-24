import hashlib
import os
import json
from audit_logger import logger

class IntegrityManager:
    def __init__(self, sandbox_dir):
        self.sandbox_dir = os.path.abspath(sandbox_dir)
        self.hashes_file = os.path.join(os.path.dirname(__file__), ".file_hashes.json")
        self.file_hashes = {}

    def calculate_hash(self, filepath):
        hasher = hashlib.sha256()
        try:
            with open(filepath, 'rb') as f:
                buf = f.read()
                hasher.update(buf)
            return hasher.hexdigest()
        except FileNotFoundError:
            return None

    def initialize_hashes(self):
        """Scan sandbox and store initial hashes."""
        logger.log("INTEGRITY_INIT", f"Initializing integrity hashes for {self.sandbox_dir}")
        for root, _, files in os.walk(self.sandbox_dir):
            for names in files:
                filepath = os.path.join(root, names)
                rel_path = os.path.relpath(filepath, self.sandbox_dir)
                self.file_hashes[rel_path] = self.calculate_hash(filepath)
        
        with open(self.hashes_file, 'w') as f:
            json.dump(self.file_hashes, f)
        logger.log("INTEGRITY_SUCCESS", "Initial state recorded.")

    def verify_integrity(self):
        """Compare current files against stored hashes."""
        if not os.path.exists(self.hashes_file) or not self.file_hashes:
            self.initialize_hashes()
            return True

        with open(self.hashes_file, 'r') as f:
            stored_hashes = json.load(f)

        current_files = []
        for root, _, files in os.walk(self.sandbox_dir):
            for names in files:
                filepath = os.path.join(root, names)
                rel_path = os.path.relpath(filepath, self.sandbox_dir)
                current_files.append(rel_path)
                
                current_hash = self.calculate_hash(filepath)
                stored_hash = stored_hashes.get(rel_path)

                if stored_hash is None:
                    # New file added out-of-band
                    logger.log_blocked(f"Untracked file: {rel_path}", "Integrity Violation: Out-of-band file addition")
                    return False
                
                if current_hash != stored_hash:
                    # File modified out-of-band
                    logger.log_blocked(f"Modified file: {rel_path}", "Integrity Violation: Content tampering detected")
                    return False

        # Check for deleted files
        for rel_path in stored_hashes:
            if rel_path not in current_files:
                logger.log_blocked(f"Missing file: {rel_path}", "Integrity Violation: Out-of-band file deletion")
                return False

        return True

    def update_hash(self, rel_path):
        """Update hash after an authorized modification."""
        filepath = os.path.join(self.sandbox_dir, rel_path)
        new_hash = self.calculate_hash(filepath)
        
        if os.path.exists(self.hashes_file):
            with open(self.hashes_file, 'r') as f:
                hashes = json.load(f)
        else:
            hashes = {}

        if new_hash:
            hashes[rel_path] = new_hash
        elif rel_path in hashes:
            del hashes[rel_path] # Deleted

        with open(self.hashes_file, 'w') as f:
            json.dump(hashes, f)
        logger.log("INTEGRITY_UPDATE", f"Updated hash for {rel_path}")
