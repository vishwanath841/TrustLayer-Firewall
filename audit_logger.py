import datetime
import json
import os

class AuditLogger:
    def __init__(self, log_file="audit.log"):
        self.log_file = log_file
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.log_path = os.path.join(base_dir, self.log_file)

        icons = {
            "PLAN_GENERATED": "📝",
            "REASONING_START": "🧠",
            "HUMAN_APPROVAL_TRIGGER": "👤",
            "ANOMALY_DETECTED": "🚨",
            "SCOPE_DECLARED": "🎯",
            "SCOPE_EXTRACTION": "🔍",
            "BLOCKED_ACTION": "🚫",
            "EXECUTED": "✅"
        }
        
        entry = {
            "timestamp": timestamp,
            "event": event_type,
            "status": status,
            "risk_level": risk_level,
            "declared_scope": scope,
            "attempted_action": action,
            "details": details
        }
        
        with open(self.log_path, "a") as f:
            f.write(json.dumps(entry) + "\n")
        
        icon = icons.get(event_type, "ℹ️")
        print(f"[{timestamp}] {icon} [{status}] [{risk_level}] {event_type}: {details}")

    def log_blocked(self, action, reason, risk_level="HIGH", scope=None):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # ANSI escape sequences for high-visibility blocking
        RED = "\033[91m"
        BOLD = "\033[1m"
        RESET = "\033[0m"
        
        blocking_msg = f"""
{RED}{BOLD}==============================
🚫 EXECUTION BLOCKED
Risk Level: {risk_level}
Violation: {reason}
Action: {action}
Scope: {json.dumps(scope) if scope else 'None'}
Timestamp: {timestamp}
============================={RESET}
"""
        print(blocking_msg)
        self.log("BLOCKED_ACTION", reason, status="CRITICAL", risk_level=risk_level, scope=scope, action=action)

logger = AuditLogger()
