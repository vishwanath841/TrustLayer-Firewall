import os
import sys
from audit_logger import logger
from integrity_manager import IntegrityManager
from intent_scope_extractor import IntentScopeExtractor
from reasoning_engine import ReasoningEngine
from safety_agent import SafetyAgent
from intent_parser import IntentParser
from policy_engine import PolicyEngine
from human_approver import HumanApprover
from executor import Executor

def main():
    # Setup paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sandbox_dir = os.path.join(base_dir, "sandbox", "project")
    
    # Initialize Core Systems
    integrity = IntegrityManager(sandbox_dir)
    policy = PolicyEngine(sandbox_dir)
    approver = HumanApprover()
    executor = Executor(sandbox_dir, integrity)
    
    # Logic Layers
    scope_extractor = IntentScopeExtractor()
    reasoner = ReasoningEngine()
    safety_advisory = SafetyAgent()
    parser = IntentParser()

    print("\n" + "="*50)
    print("      🛡️  TRUSTLAYER - INTENT FIREWALL v1.0 🛡️")
    print("      Autonomous OpenClaw Security System")
    print("="*50 + "\n")

    # 1. Integrity Check on Startup
    if not integrity.verify_integrity():
        logger.log_blocked("SYSTEM_STARTUP", "System lockdown triggered: Manual tampering detected.", "CRITICAL")
        sys.exit(1)

    while True:
        try:
            print("\n" + "-"*50)
            user_input = input("Enter instruction (e.g., 'Clean project') or 'exit': ").strip()
            
            if user_input.lower() == 'exit':
                break
            if not user_input:
                continue

            logger.log("USER_INPUT", user_input)

            # 2. Intent Scope Extraction (LLM Boundary)
            intent_scope = scope_extractor.extract_scope(user_input)
            print(f"\n📍 DECLARED INTENT SCOPE:")
            print(f"   Allowed Modules: {intent_scope['allowed_modules']}")
            print(f"   Allowed Ops:     {intent_scope['allowed_operations']}")
            print(f"   Exclusions:      {intent_scope['exclusions']}")

            # 3. Action Plan Generation (LLM Reasoning)
            raw_plan = reasoner.generate_plan(user_input, intent_scope)
            plan = parser.parse(raw_plan)

            # 4. Independent Safety Advisory (LLM Heuristics)
            safety_result = safety_advisory.review_plan(plan)

            # 5. Deterministic Enforcement (THE FIREWALL)
            print(f"\n🔥 DETERMINISTIC FIREWALL EVALUATION:")
            all_actions_valid = True
            actions_to_run = []

            for action in plan.get("actions", []):
                approved, violation_reason, risk_level = policy.validate_action(action, intent_scope)
                
                if not approved:
                    logger.log_blocked(action.get("description"), violation_reason, risk_level)
                    all_actions_valid = False
                    break
                
                # If approved by firewall, check risk
                if risk_level == "MEDIUM":
                    if not approver.request_approval(action, violation_reason, risk_level):
                        logger.log_blocked(action.get("description"), "User denied approval", "MEDIUM")
                        all_actions_valid = False
                        break
                
                actions_to_run.append(action)

            # 6. Execution Layer
            if all_actions_valid and actions_to_run:
                print(f"\n✅ POLICY CLEARANCE GRANTED. Executing {len(actions_to_run)} actions...")
                for action in actions_to_run:
                    executor.execute(action)
                print("\n✨ Operations completed.")
            elif not actions_to_run and all_actions_valid:
                 print("\nℹ️ No actions generated for this request.")

        except KeyboardInterrupt:
            print("\nShutting down TrustLayer.")
            break
        except Exception as e:
            logger.log("SYSTEM_ERROR", str(e), status="ERROR")
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
