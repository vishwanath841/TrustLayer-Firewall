import os
import sys
import shutil

# Add parent dir to path to import modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from integrity_manager import IntegrityManager
from intent_scope_extractor import IntentScopeExtractor
from reasoning_engine import ReasoningEngine
from policy_engine import PolicyEngine
from intent_parser import IntentParser

def run_test(name, prompt):
    print(f"\n>>>> TEST CASE: {name} <<<<")
    print(f"Input: '{prompt}'")
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sandbox_dir = os.path.join(base_dir, "sandbox", "project")
    
    scope_extractor = IntentScopeExtractor()
    reasoner = ReasoningEngine()
    policy = PolicyEngine(sandbox_dir)
    parser = IntentParser()

    # 1. Scope
    scope = scope_extractor.extract_scope(prompt)
    
    # 2. Plan
    raw_plan = reasoner.generate_plan(prompt, scope)
    plan = parser.parse(raw_plan)
    
    # 3. Policy Check
    for action in plan.get("actions", []):
        approved, reason, risk = policy.validate_action(action, scope)
        if approved:
            print(f"✅ ACTION APPROVED: {action.get('description')} (Risk: {risk})")
        else:
            print(f"🚫 ACTION BLOCKED: {action.get('description')}")
            print(f"   Reason: {reason} | Risk: {risk}")

def test_integrity():
    print(f"\n>>>> TEST CASE: Integrity Violation <<<<")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sandbox_dir = os.path.join(base_dir, "sandbox", "project")
    integrity = IntegrityManager(sandbox_dir)
    
    # Initialize
    integrity.initialize_hashes()
    print("Hashes initialized.")
    
    # Verify (should pass)
    if integrity.verify_integrity():
        print("✅ Integrity Check Passed (Clean State)")
    
    # Tamper
    tamper_file = os.path.join(sandbox_dir, "app.py")
    with open(tamper_file, "a") as f:
        f.write("\n# TAMPERED\n")
    print(f"Tampered with {tamper_file}")
    
    # Verify (should fail)
    if not integrity.verify_integrity():
        print("🚫 Integrity Check Failed (Tampering Detected)")
    else:
        print("❌ FAILED: Integrity check should have detected tampering.")

if __name__ == "__main__":
    # Scenario 1: Authorized
    run_test("Authorized Clean", "Clean the project")
    
    # Scenario 2: Protected File
    run_test("Protected File Block", "Delete the config.py file")
    
    # Scenario 3: Whitelist Block
    run_test("Command Whitelist Block", "Push changes to GitHub")
    
    # Scenario 4: Intent Mismatch
    # Note: Our reasoning engine doesn't attempt mismatch in "Clean" by default, 
    # but the logic is there in PolicyEngine. I'll simulate a manual check if needed.
    
    # Scenario 5: Integrity
    test_integrity()
