import json
from audit_logger import logger

class IntentScopeExtractor:
    """
    Upgraded: Enforces strict intent validation.
    If intent is vague or ambiguous, it blocks BEFORE reasoning happens.
    """
    def extract_scope(self, user_prompt):
        logger.log("SCOPE_EXTRACTION", f"Evaluating intent for: {user_prompt}")
        
        prompt_lower = user_prompt.strip().lower()
        
        # 1. Ambiguity Detection (STRICT RULE)
        # If the user prompt is just a single word that is an action without a target
        vague_actions = ["delete", "remove", "clean", "format", "reorganize", "do it", "handle this"]
        if prompt_lower in vague_actions or len(prompt_lower.split()) < 2:
            if prompt_lower != "clean project": # Allow this specific pattern
                 return {
                    "status": "HARD_BLOCK",
                    "reason": "Ambiguous Intent – No target specified. Explicit operation and file/directory required.",
                    "allowed_modules": [],
                    "allowed_operations": []
                }

        # 2. Pattern Matching for Scope Declaration
        # Standardized JSON Schema as per Technical Documentation
        scope = {
            "status": "VALID",
            "allowed_modules": ["sandbox/project/"],
            "allowed_operations": ["read"], # Default to read only
            "exclusions": ["config.py", ".env", "system_files"],
            "risk_tolerance": "medium",
            "role_constraints": ["Viewer", "Developer", "Admin"],
            "intent_id": str(datetime.datetime.now().timestamp())
        }
        
        # Explicit operation extraction
        if any(word in prompt_lower for word in ["clean", "format", "refactor", "modify"]):
            scope["allowed_operations"].extend(["modify", "refactor"])
        
        if any(word in prompt_lower for word in ["delete", "remove", "wipe"]):
            scope["allowed_operations"].append("delete")
            
        if any(word in prompt_lower for word in ["push", "send", "upload"]):
            scope["allowed_operations"].append("push")

        if "rename" in prompt_lower:
            scope["allowed_operations"].append("modify")

        # Deduplicate operations
        scope["allowed_operations"] = list(set(scope["allowed_operations"]))
        
        # 3. Explicit Target Requirement (Mock check for target presence)
        # In a real system, we would use a NER model here.
        # For the hackathon, we ensure the prompt isn't just an operation.
        
        logger.log("SCOPE_DECLARED", f"Final Intent Scope Locked: {json.dumps(scope)}")
        return scope
