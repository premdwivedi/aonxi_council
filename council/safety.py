from council.types import DecisionObject

def enforce_safety_gates(decision: DecisionObject, confidence_threshold: float = 0.7) -> DecisionObject:
    """
    Applies strict safety gates to the decision object.
    If confidence is low or specific risks are detected, requires human approval.
    """
    reasons = []
    
    # Gate 1: Confidence Threshold
    if decision.confidence < confidence_threshold:
        decision.required_human_approval = True
        reasons.append(f"Confidence score {decision.confidence:.2f} is below threshold {confidence_threshold}")
        
    # Gate 2: No Winner
    if decision.winner_id == "None":
        decision.required_human_approval = True
        reasons.append("No clear winner determined.")
        
    # Gate 3: Risk keyword basic check (simplified)
    # In a real system, this would check against a Policy Engine
    risk_keywords = ["legal violation", "regulatory risk", "unsubscribe rate", "brand damage"]
    for risk in decision.risks_identified:
        for keyword in risk_keywords:
            if keyword in risk.lower():
                decision.required_human_approval = True
                reasons.append(f"Critical risk detected: {keyword}")
                break
                
    if reasons and not decision.required_human_approval:
         # Should verify if we need to force it to true if reasons exist
         # The logic above sets it to True immediately, so this block is just a safeguard
         decision.required_human_approval = True
         
    if decision.required_human_approval:
        # Prepend safety notice
        decision.final_policy_text = f"[SAFETY GATE TRIPPED] Approval Required. Reasons: {'; '.join(reasons)}\n\nProposed Policy: {decision.final_policy_text}"
        
    return decision
