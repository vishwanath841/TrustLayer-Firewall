from audit_logger import logger

class RiskCalculator:
    """
    Calculates a numerical risk score (0-100) based on action parameters, 
    user roles, and environmental context.
    """
    def __init__(self):
        self.base_scores = {
            "read_file": 10,
            "modify_file": 30,
            "delete_file": 60,
            "shell_execute": 90,
            "rollback": 5
        }

    def calculate(self, action, intent_scope, role="Viewer", behavioral_anomaly=False):
        score = 0
        action_type = action.get("type")
        
        # 1. Base Score from Action Type
        score += self.base_scores.get(action_type, 50)
        
        # 2. Scope Alignment Penalties
        allowed_ops = intent_scope.get("allowed_operations", [])
        action_to_op = {"modify_file": "modify", "delete_file": "delete", "read_file": "read"}
        if action_to_op.get(action_type) not in allowed_ops:
            score += 30 # Intent mismatch penalty
            
        # 3. Path & Target Penalties
        filepath = action.get("file", "")
        if "config.py" in filepath or ".env" in filepath:
            score += 40 # Protected file penalty
            
        # 4. Behavioral Anomaly (+20)
        if behavioral_anomaly:
            score += 20
            
        # 5. Outside Sandbox Root (Critical Penalty)
        # (This is usually caught by Firewall first, but scoring reflects severity)
        if "../" in filepath:
            score += 50

        # Cap at 100
        final_score = min(max(score, 0), 100)
        
        # Classification
        level = "LOW"
        if final_score > 30: level = "MEDIUM"
        if final_score > 70: level = "HIGH"
        
        return final_score, level
