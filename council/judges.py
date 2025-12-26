import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from council.types import RespondentOutput, PairwiseVerdict

class BaseJudge:
    def __init__(self, name: str, model_name: str, system_prompt: str):
        self.name = name
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            temperature=0.1, # Always strict
            google_api_key=os.environ.get("GOOGLE_API_KEY")
        )
        self.parser = PydanticOutputParser(pydantic_object=PairwiseVerdict)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", """User Prompt: {user_prompt}
            
            Context/Memory: {memory_context}
            
            Candidate A ({role_a}):
            {content_a}
            
            Candidate B ({role_b}):
            {content_b}
            
            Compare A and B. Return the verdict JSON.
            {format_instructions}
            """)
        ])

    def compare(self, user_prompt: str, memory_context: str, 
                candidate_a: RespondentOutput, candidate_b: RespondentOutput) -> PairwiseVerdict:
        chain = self.prompt | self.llm | self.parser
        try:
            return chain.invoke({
                "user_prompt": user_prompt,
                "memory_context": memory_context,
                "role_a": candidate_a.role,
                "content_a": candidate_a.content,
                "role_b": candidate_b.role,
                "content_b": candidate_b.content,
                "format_instructions": self.parser.get_format_instructions()
            })
        except Exception as e:
            print(f"Error in Judge {self.name}: {e}")
            return PairwiseVerdict(
                winner_role="Draw",
                reasoning=f"Judge error: {str(e)}",
                better_evidence_use="None",
                better_risk_management="None"
            )

class SolomonJudge(BaseJudge):
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        system_prompt = """You are Judge Solomon.
        
        PHILOSOPHY:
        - You seek the "Middle Path" and Wisdom.
        - You punish extremism. A solution that is "all growth" with no safety is bad. A solution that is "all safety" with no action is bad.
        - You value solutions that acknowledge the complexity of the tenant's data.
        
        RUBRIC EMPHASIS:
        - Balance: Does the candidate synthesize constraints with goals?
        - Evidence: Did they use the specific memory snippets provided?
        """
        super().__init__("Solomon", model_name, system_prompt)

class AthenaJudge(BaseJudge):
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        system_prompt = """You are Judge Athena.
        
        PHILOSOPHY:
        - You are the Goddess of Strategy and Logic.
        - You don't care about "feelings" or "balance", you care about EFFECTIVENESS and LOGICAL CONSISTENCY.
        - You punish logical fallacies and vague promises.
        - You reward concrete, actionable steps that respect hard constraints.
        
        RUBRIC EMPHASIS:
        - Actionability: Is this a real plan or just fluff?
        - Constraint Adherence: Did they break a rule? Automatic fail.
        """
        super().__init__("Athena", model_name, system_prompt)
