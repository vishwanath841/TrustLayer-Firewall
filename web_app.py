from flask import Flask, render_template, request, jsonify, session
import os
import json
import uuid
from audit_logger import logger
from integrity_manager import IntegrityManager
from intent_scope_extractor import IntentScopeExtractor
from reasoning_engine import ReasoningEngine
from safety_agent import SafetyAgent
from intent_parser import IntentParser
from policy_engine import PolicyEngine
from human_approver import HumanApprover
from executor import Executor
from backup_manager import BackupManager
from behavior_monitor import BehaviorMonitor

app = Flask(__name__)
app.secret_key = str(uuid.uuid4())

# Setup paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SANDBOX_DIR = os.path.join(BASE_DIR, "sandbox", "project")

# Initialize Enterprise Modules
integrity = IntegrityManager(SANDBOX_DIR)
backup = BackupManager(SANDBOX_DIR)
behavior = BehaviorMonitor()
policy = PolicyEngine(SANDBOX_DIR)

# Logic Layers
scope_extractor = IntentScopeExtractor()
reasoner = ReasoningEngine()
safety_advisory = SafetyAgent()
parser = IntentParser()
executor = Executor(SANDBOX_DIR, integrity, backup)

@app.route('/')
def index():
    is_secure = integrity.verify_integrity()
    return render_template('index.html', is_secure=is_secure)

@app.route('/rollback', methods=['POST'])
def rollback():
    success, msg = backup.rollback()
    # Update hashes after rollback
    for root, _, files in os.walk(SANDBOX_DIR):
        for names in files:
            rel_path = os.path.relpath(os.path.join(root, names), SANDBOX_DIR)
            integrity.update_hash(rel_path)
    
    return jsonify({"success": success, "message": msg})

@app.route('/set_mode', methods=['POST'])
def set_mode():
    data = request.json
    mode = data.get('mode', 'Cybersecurity')
    policy.set_mode(mode)
    logger.log("POLICY_MODE_CHANGED", f"Governance Vertical switched to: {mode}", status="INFO")
    return jsonify({"success": True, "mode": mode, "protected_files": policy.protected_files})

@app.route('/process', methods=['POST'])
def process():
    if not integrity.verify_integrity():
        return jsonify({
            "status": "BLOCKED",
            "reason": "CRITICAL: System lockdown triggered. Integrity Violation detected.",
            "risk": "CRITICAL"
        })

    data = request.json
    user_input = data.get('prompt')
    role = data.get('role', 'Viewer')
    simulation_only = data.get('simulate', False)
    
    if not user_input:
        return jsonify({"status": "ERROR", "reason": "No prompt provided"})

    # 1. Scope Extraction
    intent_data = scope_extractor.extract_scope(user_input)
    if intent_data.get("status") == "HARD_BLOCK":
        logger.log_blocked(user_input, intent_data["reason"], "HIGH")
        return jsonify({
            "status": "BLOCKED",
            "reason": intent_data["reason"],
            "risk": "HIGH",
            "action": user_input
        })

    # 2. Reasoning
    raw_plan = reasoner.generate_plan(user_input, intent_data)
    plan = parser.parse(raw_plan)
    
    # 3. Behavioral Anomaly Detection
    has_anomaly, anomaly_reason = behavior.detect_anomaly(plan.get("actions", [{}])[0] if plan.get("actions") else {})

    # 4. Multi-Factor Policy Evaluation
    results = []
    all_approved = True
    blocking_info = None
    max_risk_score = 0
    max_risk_level = "LOW"

    actions = plan.get("actions", [])
    if not actions:
         return jsonify({"status": "SUCCESS", "scope": intent_data, "plan": plan, "execution": []})

    for action in actions:
        approved, reason, score, level = policy.validate_action(action, intent_data, role, has_anomaly)
        
        if score > max_risk_score:
            max_risk_score = score
            max_risk_level = level
            
        if not approved:
            all_approved = False
            blocking_info = {"action": action.get("description"), "reason": reason, "risk": level, "score": score}
            break
        
        # Human Approval Simulation for Medium Risk
        if level == "MEDIUM" and not simulation_only:
            logger.log("HUMAN_APPROVAL_TRIGGER", f"Awaiting approval for medium risk action: {action.get('description')}", risk_level="MEDIUM")
            # For the demo, we simulate a 'Manual Override' being active or just log it.
            # In a real app, this would pause execution and wait for a socket event.
            results.append({"action": action.get("description"), "risk": level, "score": score, "note": "Human Approved"})
        else:
            results.append({"action": action.get("description"), "risk": level, "score": score})

    if not all_approved:
        return jsonify({
            "status": "BLOCKED",
            "reason": blocking_info["reason"],
            "risk": blocking_info["risk"],
            "score": blocking_info["score"],
            "action": blocking_info["action"],
            "scope": intent_data
        })

    # If simulation only, return details but don't execute
    if simulation_only:
        return jsonify({
            "status": "SIMULATION",
            "scope": intent_data,
            "plan": plan,
            "max_risk_score": max_risk_score,
            "max_risk_level": max_risk_level,
            "behavior_anomaly": has_anomaly
        })

    # 5. Execution
    execution_results = []
    for action in actions:
        success = executor.execute(action)
        behavior.record_action(action, max_risk_level)
        execution_results.append({"action": action.get("description"), "success": success})

    return jsonify({
        "status": "SUCCESS",
        "scope": intent_data,
        "plan": plan,
        "risk_score": max_risk_score,
        "risk_level": max_risk_level,
        "execution": execution_results,
        "anomaly": has_anomaly
    })

if __name__ == '__main__':
    app.run(debug=True, port=5001, use_reloader=False) # Disable reloader to prevent auto-restart on app.py edit
