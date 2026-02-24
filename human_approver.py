from audit_logger import logger

class HumanApprover:
    """
    Handles terminal-based approval for medium-risk or anomalous actions.
    """
    def request_approval(self, action, reason, risk_level):
        logger.log("APPROVAL_REQUESTED", f"Action: {action.get('description')} | Risk: {risk_level} | Reason: {reason}")
        
        print(f"\n--- HUMAN APPROVAL REQUIRED ---")
        print(f"Action: {action.get('description')}")
        print(f"File: {action.get('file')}")
        print(f"Risk Level: {risk_level}")
        print(f"Policy Note: {reason}")
        
        while True:
            choice = input("\nDo you approve this action? (Y/N): ").strip().upper()
            if choice == 'Y':
                logger.log("APPROVAL_GRANTED", "User approved action.")
                return True
            if choice == 'N':
                logger.log("APPROVAL_DENIED", "User denied action.")
                return False
            print("Please enter Y or N.")
