import os
from typing import List
from collections import Counter
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from council.types import RespondentOutput, PairwiseVerdict, DecisionObject

class ArbiterAgent:
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0.2,
            google_api_key=os.environ.get("GOOGLE_API_KEY")
        )
        self.parser = PydanticOutputParser(pydantic_object=DecisionObject)
        
        system_instruction = """You are the Arbiter of the Council.
        Your goal: Synthesize the final decision based on candidate proposals and judge verdicts.
        
        You will receive:
        1. The User Prompt
        2. The Winning Candidate (determined by vote count)
        3. Judge Reasoning
        
        You must output a final DecisionObject.
        - confidence: 0.0 to 1.0 based on judge agreement strength.
        - required_human_approval: true if confidence < 0.7 or high risks detected.
        """
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", system_instruction),
            ("human", """User Prompt: {user_prompt}
            
            Winner Role: {winner_role}
            Winner Content: {winner_content}
            
            Judge Verdicts/Reasoning:
            {verdict_summaries}
            
            Synthesize the final decision.
            {format_instructions}
            """)
        ])

    def arbitrate(self, user_prompt: str, candidates: List[RespondentOutput], verdicts: List[PairwiseVerdict]) -> DecisionObject:
        # 1. Determine Winner by Voting
        votes = []
        for v in verdicts:
            if v.winner_role != "Draw":
                votes.append(v.winner_role)
        
        if not votes:
            winner_role = "Ops" # Fallback to Ops/Safety if complete draw
            confidence_penalty = 0.5
        else:
            vote_counts = Counter(votes)
            winner_role, count = vote_counts.most_common(1)[0]
            confidence_penalty = 1.0 if count == len(verdicts) else 0.8
            
        winner_candidate = next((c for c in candidates if c.role == winner_role), candidates[0])
        
        # 2. Prepare Context for LLM Synthesis
        verdict_summaries = "\n".join([f"- {v.reasoning}" for v in verdicts])
        
        # 3. Call LLM to fill the DecisionObject details
        chain = self.prompt | self.llm | self.parser
        
        try:
            decision = chain.invoke({
                "user_prompt": user_prompt,
                "winner_role": winner_role,
                "winner_content": winner_candidate.content,
                "verdict_summaries": verdict_summaries,
                "format_instructions": self.parser.get_format_instructions()
            })
            
            # 4. Post-process confidence based on automatic vote agreement
            decision.confidence = decision.confidence * confidence_penalty
            
            return decision
            
        except Exception as e:
            print(f"Error in Arbiter: {e}")
            # Fallback
            return DecisionObject(
                id="error_fallback",
                prompt=user_prompt,
                winner_id="None",
                confidence=0.0,
                top_3_reasons=["System Error"],
                risks_identified=["System Error"],
                required_human_approval=True,
                final_policy_text="System Error during arbitration.",
                citations_used=[]
            )
