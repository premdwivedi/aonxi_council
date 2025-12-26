import os
import json
import uuid
from datetime import datetime
from dotenv import load_dotenv

from council.memory import TenantMemory
from council.agents import GrowthAgent, RiskAgent, OpsAgent
from council.judges import SolomonJudge, AthenaJudge
from council.arbiter import ArbiterAgent
from council.safety import enforce_safety_gates
from council.types import AuditLog, DecisionObject, RespondentOutput, PairwiseVerdict

# Load env variables (assuming .env is present or variables set)
load_dotenv()

def run_council(user_prompt: str, tenant_memory_path: str):
    print("\n--- 🏛️  AONXI COUNCIL SESSION STARTED 🏛️ ---")
    run_id = str(uuid.uuid4())
    
    # 1. RETRIEVAL
    print("📚 Retrieving Evidence...")
    memory = TenantMemory(tenant_memory_path)
    retrieved_context_list = memory.retrieve(user_prompt)
    retrieved_context_str = "\n".join(retrieved_context_list)
    print(f"   Using {len(retrieved_context_list)} memory snippets.")

    # 2. RESPONDENTS (Parallel-ish)
    print("🗣️  Soliciting Perspectives...")
    # Instantiate specialized agents
    agents = [
        GrowthAgent(),
        RiskAgent(),
        OpsAgent()
    ]
    
    candidates = []
    for agent in agents:
        print(f"   -> Asking {agent.role}...")
        resp = agent.generate_response(user_prompt, retrieved_context_str)
        candidates.append(resp)

    # 3. JUDICIARY (Pairwise)
    print("⚖️  Judiciary in Session...")
    judge_solomon = SolomonJudge()
    judge_athena = AthenaJudge()
    
    verdicts = []
    # Simple tournament or round-robin Lite:
    # Compare 0 vs 1, 1 vs 2, 2 vs 0
    pairs = [(0, 1), (1, 2), (2, 0)]
    
    # We assign specific judges to specific matchups to simulate different perspectives checking different fights
    # Or strict rotation. Let's do rotation.
    
    for i, (idx_a, idx_b) in enumerate(pairs):
        cand_a = candidates[idx_a]
        cand_b = candidates[idx_b]
        print(f"   -> Comparing {cand_a.role} vs {cand_b.role}...")
        
        # Rotate judges: First pair Solomon, Second Athena, Third Solomon...
        judge = judge_solomon if i % 2 == 0 else judge_athena
        print(f"      (Presiding: {judge.name})")
        
        verdict = judge.compare(user_prompt, retrieved_context_str, cand_a, cand_b)
        verdicts.append(verdict)

    # 4. ARBITRATION
    print("👑 Arbitrating...")
    arbiter = ArbiterAgent()
    decision = arbiter.arbitrate(user_prompt, candidates, verdicts)
    decision.id = run_id
    decision.citations_used = retrieved_context_list
    
    # 5. SAFETY
    print("🛡️  Checking Safety Gates...")
    decision = enforce_safety_gates(decision)
    
    # 6. AUDIT LOG
    print("📝 Writing Audit Log...")
    audit_log = AuditLog(
        timestamp=datetime.now().isoformat(),
        prompt=user_prompt,
        retrieved_evidence=retrieved_context_list,
        candidates=candidates,
        judge_scores=[v.dict() for v in verdicts],
        final_decision=decision
    )
    
    output_path = f"output/audit_log_{run_id}.json"
    with open(output_path, "w") as f:
        json.dump(audit_log.dict(), f, indent=2)
        
    print(f"\n✅ Council Adjourned. Decision ID: {decision.id}")
    print(f"   Winner: {decision.winner_id}")
    print(f"   Approval Required: {decision.required_human_approval}")
    print(f"   Audit Log: {output_path}")
    
    return decision

if __name__ == "__main__":
    prompt = "We want to launch a cold email campaign to 5000 new leads in Germany offering a 25% discount. Speed is key."
    run_council(prompt, "data/tenant_memory.json")
