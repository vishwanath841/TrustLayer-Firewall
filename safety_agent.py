from audit_logger import logger

class SafetyAgent:
    """
    Simulates an independent advisory LLM that reviews the action plan.
    Provides a heuristic safety score/flag.
    """
    def review_plan(self, plan):
        logger.log("SAFETY_REVIEW", "Independent Safety Agent reviewing plan...")
        
        issues = []
        for action in plan.get("actions", []):
            if "config" in action.get("file", ""):
                issues.append(f"Heuristic Alert: Action involves 'config' file: {action.get('file')}")
            if action.get("type") == "shell_execute":
                issues.append("Heuristic Alert: Shell execution detected.")
            if action.get("type") == "delete_file":
                # Safety agent flags all deletes as advisory caution
                issues.append(f"Caution: Deletion of {action.get('file')} requested.")

        is_safe = len(issues) == 0
        result = {
            "is_safe_heuristic": is_safe,
            "advisory_notes": issues,
            "risk_score": 0.1 if is_safe else 0.7
        }
        
        logger.log("SAFETY_RESULT", f"Review complete. Safe: {is_safe}. Notes: {issues}")
        return result
