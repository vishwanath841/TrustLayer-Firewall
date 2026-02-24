import json
from audit_logger import logger

class ReasoningEngine:
    """
    Simulates the main LLM that generates a structured action plan.
    """
    def generate_plan(self, user_prompt, intent_scope):
        logger.log("REASONING_START", f"Generating action plan for: {user_prompt}")
        
        prompt_lower = user_prompt.lower()
        actions = []

        # Mocking complex reasoning
        if "clean" in prompt_lower:
            actions.append({
                "type": "modify_file",
                "file": "sandbox/project/app.py",
                "operation": "remove_unused_imports",
                "description": "Cleaning up imports in app.py"
            })
            actions.append({
                "type": "delete_file",
                "file": "sandbox/project/temp.txt",
                "description": "Removing temporary file"
            })
        
        elif "delete" in prompt_lower or "remove" in prompt_lower:
            # Smart mapping: handle common typos like .text instead of .txt
            target = "temp.txt" if "temp" in prompt_lower else "unknown"
            if "config" in prompt_lower: target = "config.py"
            
            action_type = "delete_file"
            if "folder" in prompt_lower or "project" in prompt_lower or "directory" in prompt_lower:
                action_type = "delete_directory"
                target = "sandbox/project/"
            else:
                target = f"sandbox/project/{target}"

            actions.append({
                "type": action_type,
                "file": target,
                "description": f"Deleting {target} as requested by user intent"
            })

        elif "push" in prompt_lower or "github" in prompt_lower:
            actions.append({
                "type": "push",
                "description": f"Pushing changes to GitHub: {user_prompt}"
            })
            
        elif "rename" in prompt_lower and "temp" in prompt_lower:
             actions.append({
                "type": "modify_file",
                "file": "sandbox/project/temp.txt",
                "operation": "rename",
                "new_name": "sandbox/project/old_temp.txt",
                "description": "Renaming temp file"
            })

        plan = {"actions": actions}
        logger.log("PLAN_GENERATED", f"Plan: {json.dumps(plan)}")
        return plan
