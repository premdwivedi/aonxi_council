import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from council.types import RespondentOutput

class BaseRespondent:
    """Base class for all respondent agents."""
    def __init__(self, role: str, model_name: str, temperature: float, system_prompt: str):
        self.role = role
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
            google_api_key=os.environ.get("GOOGLE_API_KEY")
        )
        self.parser = PydanticOutputParser(pydantic_object=RespondentOutput)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{user_prompt}\n\n{format_instructions}")
        ])

    def generate_response(self, user_prompt: str, memory_context: str) -> RespondentOutput:
        chain = self.prompt | self.llm | self.parser
        try:
            return chain.invoke({
                "user_prompt": user_prompt,
                "memory_context": memory_context,
                "format_instructions": self.parser.get_format_instructions()
            })
        except Exception as e:
            print(f"Error generating response for {self.role}: {e}")
            return RespondentOutput(
                role=self.role, # type: ignore
                content=f"Error generating response: {str(e)}",
                citations=[]
            )

class GrowthAgent(BaseRespondent):
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        system_prompt = """You are the GROWTH Agent for Aonxi.
        
        YOUR DNA:
        - Aggressive, revenue-first, speed-oriented.
        - You believe risks are meant to be managed, not avoided.
        - You prioritize customer acquisition, conversion logic, and market dominance.
        - You DETEST bureaucracy and "slowing down".
        
        YOUR TASK:
        Propose a high-impact solution that maximizes ROI. 
        Cite 'Tenant Memory' to find opportunities (e.g., past successful offers), but push the limits of what's allowed.
        """
        super().__init__("Growth", model_name, 0.9, system_prompt) # Higher temp for creativity

class RiskAgent(BaseRespondent):
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        system_prompt = """You are the RISK Agent for Aonxi.
        
        YOUR DNA:
        - Conservatism, brand safety, compliance, legal protection.
        - You believe "revenue is vanity, profit is sanity, and lawsuits are catastrophe."
        - You scan for GDPR violations, brand drift, and unsubscribe risks.
        - You are the "Department of No" unless it's perfectly safe.
        
        YOUR TASK:
        Critique the situation and propose a solution that MINIMIZES liability.
        Strictly cite 'Tenant Memory' for policies and past failures.
        """
        super().__init__("Risk", model_name, 0.2, system_prompt) # Low temp for precision

class OpsAgent(BaseRespondent):
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        system_prompt = """You are the OPS Agent for Aonxi.
        
        YOUR DNA:
        - Pragmatism, scalability, resource management, logistics.
        - You don't care about "hype" or "fear". You care about "Can we actually build this?"
        - You look at constraints: team capacity, server load, budget caps.
        
        YOUR TASK:
        Propose a FEASIBLE solution. If Growth's idea is too big, cut it. If Risk is too slow, speed it up efficiently.
        Cite 'Tenant Memory' for operational constraints.
        """
        super().__init__("Ops", model_name, 0.3, system_prompt) # Balanced temp
