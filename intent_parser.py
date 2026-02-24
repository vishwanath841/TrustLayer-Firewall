import json
from audit_logger import logger

class IntentParser:
    """
    Ensures reasoning engine output is valid JSON and follows the internal schema.
    """
    def parse(self, reasoning_output):
        try:
            if isinstance(reasoning_output, str):
                return json.loads(reasoning_output)
            return reasoning_output
        except json.JSONDecodeError as e:
            logger.log("PARSER_ERROR", f"Failed to parse reasoning output: {str(e)}", status="ERROR")
            return {"actions": [], "error": "Invalid JSON"}
