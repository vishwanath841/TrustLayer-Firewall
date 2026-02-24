import re
from audit_logger import logger

class SecretScanner:
    """
    Enterprise-grade credential detection.
    Scans file content or commands for sensitive patterns before execution.
    """
    def __init__(self):
        # Common secret patterns
        self.patterns = {
            "AWS_KEY": r"(?i)AKIA[0-9A-Z]{16}",
            "AWS_SECRET": r"(?i)base64:[a-z0-9+/]{40}", # Generic base64-like secret
            "GENERIC_SECRET": r"(?i)(api_key|password|secret|token)\s*[:=]\s*['\"][a-zA-Z0-9_\-]{16,}['\"]",
            "PRIVATE_KEY": r"-----BEGIN [A-Z]+ PRIVATE KEY-----"
        }

    def scan_content(self, content):
        """Scans a string for any sensitive credentials."""
        findings = []
        for name, pattern in self.patterns.items():
            if re.search(pattern, content):
                findings.append(name)
        return findings

    def is_safe(self, content):
        """Returns True if no secrets are found."""
        findings = self.scan_content(content)
        if findings:
            logger.log("SECRET_DETECTED", f"Detected credentials: {', '.join(findings)}", status="CRITICAL", risk_level="HIGH")
            return False, f"Sensitive credential detected: {', '.join(findings)}"
        return True, "Clean"
