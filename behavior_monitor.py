from audit_logger import logger
import datetime

class BehaviorMonitor:
    """
    Detects behavioral anomalies like risk escalation or rapid destructive actions.
    """
    def __init__(self):
        self.action_history = []
        self.anomaly_threshold = 3 # Max deletions in a short window
        
    def record_action(self, action, risk_level):
        self.action_history.append({
            "type": action.get("type"),
            "timestamp": datetime.datetime.now(),
            "risk": risk_level
        })

    def detect_anomaly(self, new_action):
        """Checks for rapid destructive patterns, risk escalation, or context switching."""
        now = datetime.datetime.now()
        recent_actions = [a for a in self.action_history if (now - a["timestamp"]).seconds < 120]
        
        # 1. Rapid Delete Check (Volume Anomaly)
        deletions = [a for a in recent_actions if a["type"] == "delete_file"]
        if len(deletions) >= self.anomaly_threshold:
            logger.log("ANOMALY_DETECTED", "🚨 BEHAVIORAL ANOMALY: Rapid deletion pattern detected.", status="WARNING")
            return True, "Volume Anomaly: Rapid Deletions"

        # 2. Risk Momentum (Escalation Anomaly)
        # If the risk level has jumped from stable to high-risk actions multiple times
        if len(recent_actions) >= 2:
            last_actions = recent_actions[-2:]
            was_low = all(a["risk"] == "LOW" for a in last_actions)
            if was_low and new_action.get("type") in ["delete_file", "shell_execute"]:
                 logger.log("ANOMALY_DETECTED", "🚨 BEHAVIORAL ANOMALY: Risk Momentum Escalation.", status="WARNING")
                 return True, "Momentum Anomaly: Risk Escalation"

        # 3. Context Switching (Entropy Anomaly)
        # If the agent is touching too many unique files in a short time
        files_touched = set(a.get("file") for a in recent_actions if a.get("file"))
        if len(files_touched) > 5:
            logger.log("ANOMALY_DETECTED", "🚨 BEHAVIORAL ANOMALY: Excessive Context Switching.", status="WARNING")
            return True, "Entropy Anomaly: Scattered File Access"

        return False, None
