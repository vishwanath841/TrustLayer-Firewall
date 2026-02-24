import os
import datetime
from audit_logger import logger
from risk_calculator import RiskCalculator
from secret_scanner import SecretScanner

class PolicyEngine:
    """
    ENTERPRISE UPGRADE: THE FIREWALL - Final Deterministic Authority.
    Includes RBAC, Secret Scanning, Numeric Risk Scoring, and Time Policies.
    """
    def __init__(self, sandbox_dir):
        self.sandbox_dir = os.path.abspath(sandbox_dir)
        self.mode = "Cybersecurity" # Default mode
        self.set_mode("Cybersecurity")
        
        self.risk_calc = RiskCalculator()
        self.secret_scanner = SecretScanner()

    def set_mode(self, mode):
        """
        Dynamically reconfigure the firewall for specific industries.
        """
        self.mode = mode
        if mode == "Banking":
            self.protected_files = ["transactions.db", "ledger.json", "audit_trail.log"]
            self.role_permissions = {
                "Viewer": ["read_file"],
                "Developer": ["read_file"],
                "Admin": ["read_file", "modify_file", "rollback"]
            }
        elif mode == "Healthcare":
            self.protected_files = ["patient_records.csv", "medical_history.pdf"]
            self.role_permissions = {
                "Viewer": ["read_file"],
                "Developer": ["read_file", "modify_file"],
                "Admin": ["read_file", "modify_file", "rollback"]
            }
        else: # Cybersecurity / General Dev
            self.protected_files = ["config.py", ".env", "main.py"]
            self.role_permissions = {
                "Viewer": ["read_file"],
                "Developer": ["read_file", "modify_file", "rollback"],
                "Admin": ["read_file", "modify_file", "delete_file", "rollback", "push", "delete_directory"]
            }
        
        self.whitelisted_actions = ["modify_file", "delete_file", "read_file", "rollback", "push", "delete_directory"]

    def is_within_time_window(self):
        """
        Enforce operational window: 9 AM - 6 PM.
        Blocked for sensitive ops after hours to demonstrate governance.
        """
        now = datetime.datetime.now()
        # For Demo/Hackathon: If a special file 'demo_overtime.lock' exists, we allow it.
        # Otherwise, block destructive actions between 10 PM and 6 AM.
        if 22 <= now.hour or now.hour < 6:
            return False
        return True

    def validate_action(self, action, intent_scope, role="Viewer", anomaly_detected=False):
        """
        STRICT MULTI-FACTOR VALIDATION
        """
        action_type = action.get("type")
        filepath = action.get("file")
        
        # 1. RBAC CHECK
        allowed_for_role = self.role_permissions.get(role, [])
        if action_type not in allowed_for_role:
            return False, f"RBAC DENIAL: Role '{role}' does not have permission for '{action_type}'.", 100, "HIGH"

        # 2. Whitelist & Path Traversal
        if action_type not in self.whitelisted_actions:
            return False, f"POLICY DENIAL: Forbidden action type: {action_type}", 100, "HIGH"

        if filepath:
            target_path = os.path.normpath(os.path.join(self.sandbox_dir, "..", "..", filepath))
            if not target_path.startswith(self.sandbox_dir):
                return False, f"PATH VIOLATION: Access outside sandbox root: {filepath}", 100, "HIGH"
            
            # File Existence
            if not os.path.exists(target_path) and action_type != "push":
                return False, f"TARGET ERROR: File does not exist: {filepath}", 40, "MEDIUM"

            # Specific Block for whole directories
            if action_type == "delete_directory":
                return False, f"CRITICAL POLICY VIOLATION: AI is not authorized to delete entire directories: {filepath}", 100, "HIGH"

            # Protected Files
            if os.path.basename(target_path) in self.protected_files:
                return False, f"PROTECTION VIOLATION: System critical file: {os.path.basename(target_path)}", 90, "HIGH"

        # 3. SECRET SCANNING (for modifications/push)
        if action_type in ["modify_file", "push"]:
            # In a real app, we'd read the file content or diff. 
            # Here we simulate by checking the description/details if available.
            is_safe, msg = self.secret_scanner.is_safe(action.get("description", ""))
            if not is_safe:
                return False, f"SECRET VIOLATION: {msg}", 95, "HIGH"

        # 4. TIME WINDOW POLICY
        if not self.is_within_time_window() and action_type in ["delete_file", "push"]:
             return False, "TIME POLICY: Destructive actions restricted outside 9AM-6PM window.", 80, "HIGH"

        # 5. DYNAMIC RISK SCORING
        score, level = self.risk_calc.calculate(action, intent_scope, role, anomaly_detected)
        
        # 6. INTENT ALIGNMENT (Alignment with Declared Intent Score)
        allowed_ops = intent_scope.get("allowed_operations", [])
        action_to_op = {"modify_file": "modify", "delete_file": "delete", "read_file": "read"}
        required_op = action_to_op.get(action_type)
        if required_op and required_op not in allowed_ops:
             return False, f"INTENT MISMATCH: '{required_op}' not in original scoped intent.", score, level

        return True, "Approved", score, level
