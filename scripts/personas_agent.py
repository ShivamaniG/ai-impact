import csv
from pathlib import Path
from typing import List
from pydantic import BaseModel, Field
from agno.agent import Agent
from agno.team import Team
from agno.models.google import Gemini

# Define structured output for policy analysis
class PersonaImpact(BaseModel):
    persona_id: str
    persona_type: str
    impact_level: str = Field(description="High/Medium/Low")
    concerns: List[str]
    benefits: List[str]

class PolicyAnalysis(BaseModel):
    policy_summary: str
    total_personas_analyzed: int
    high_risk_count: int
    affected_personas: List[PersonaImpact]
    key_concerns: List[str]
    policy_improvements: List[str]
    overall_risk_assessment: str

# Load personas from CSV
def load_personas_from_csv(csv_path: str) -> List[dict]:
    """Load persona data from CSV file"""
    personas = []
    with open(csv_path, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            personas.append(row)
    return personas

# Create persona agent
def create_persona_agent(persona_data: dict, model_id: str = "gemini-2.5-flash") -> Agent:
    """Create an agent representing a specific persona"""
    
    # Build persona context from CSV data
    persona_context = f"""
    You are representing a citizen with the following characteristics:
    - Person ID: {persona_data.get('Person_ID')}
    - Persona Type: {persona_data.get('Persona_Type')}
    - Gender: {persona_data.get('Gender')}
    - Age: {persona_data.get('Age')}
    - Literacy Level: {persona_data.get('Literacy_Level')}
    - Occupation: {persona_data.get('Occupation_Type')}
    - Income Class: {persona_data.get('Income_Class')}
    - Household Size: {persona_data.get('Household_Size')}
    - Children Count: {persona_data.get('Children_Count')}
    - Social Category: {persona_data.get('Social_Category')}
    - Poverty Proxy: {persona_data.get('POVERTY_PROXY')}
    - Work Participation: {persona_data.get('WORK_PARTICIPATION')}
    
    Speak from this persona's perspective. Consider how policies affect YOUR life situation.
    Be authentic to your socioeconomic background and express genuine concerns or support.
    """
    
    return Agent(
        name=f"Persona_{persona_data.get('Person_ID')}",
        role=f"{persona_data.get('Persona_Type')} citizen representative",
        model=Gemini(id=model_id,api_key="AIzaSyB2W_qX_P_F4tJVyvjoUgEg79COso3Si2M"),
        instructions=[persona_context],
        add_name_to_context=True,
    )

# Create policy discussion system
class PolicyDiscussionSystem:
    def __init__(self, csv_path: str, discussion_rounds: int = 3):
        self.csv_path = csv_path
        self.discussion_rounds = discussion_rounds
        self.personas = load_personas_from_csv(csv_path)
        self.persona_agents = []
        self.discussion_history = []
        
        # Create agents for each persona
        for persona in self.personas:
            agent = create_persona_agent(persona)
            self.persona_agents.append(agent)
        
        print(f"✓ Created {len(self.persona_agents)} persona agents")
    
    def run_discussion(self, policy_text: str) -> PolicyAnalysis:
        """Run fixed rounds of discussion and generate analysis"""
        
        # Create discussion team
        discussion_team = Team(
            name="Policy Discussion Forum",
            model=Gemini(id="gemini-2.5-flash", api_key="AIzaSyDfClutNnohMzxI-KON2XsL5Kc3ScztWbo"),
            members=self.persona_agents,
            instructions=[
                f"Facilitate a {self.discussion_rounds}-round policy discussion.",
                "Each persona should express their views on the policy.",
                "Focus on how the policy impacts different socioeconomic groups.",
                "After all rounds, synthesize the key concerns and benefits.",
            ],
            # show_tool_calls=True,
            show_members_responses=True,
            markdown=True,
    ) 
        
        # Run the discussion
        discussion_prompt = f"""
        POLICY TO DISCUSS:
        {policy_text}
        
        DISCUSSION FORMAT:
        - Conduct exactly {self.discussion_rounds} rounds of discussion
        - Each persona shares their perspective based on their background
        - Focus on: impact on livelihood, accessibility, fairness, implementation concerns
        
        After {self.discussion_rounds} rounds, summarize all viewpoints.
        """
        
        print(f"\n{'='*60}")
        print("STARTING POLICY DISCUSSION")
        print(f"{'='*60}\n")
        
        discussion_response = discussion_team.run(
            input=discussion_prompt,
            stream=False,
        )
        
        # Store discussion history
        self.discussion_history.append({
            'policy': policy_text,
            'discussion': discussion_response.content
        })
        
        # Create policy analyzer agent
        policy_analyzer = Agent(
            name="Policy Impact Analyzer",
            model=Gemini(id="gemini-2.5-flash", api_key="AIzaSyB2W_qX_P_F4tJVyvjoUgEg79COso3Si2M"),
            instructions=[
                "Analyze the policy discussion from all personas.",
                "Identify high-risk groups and their specific concerns.",
                "Provide concrete policy improvements.",
                "Be objective and evidence-based.",
            ],
            output_schema=PolicyAnalysis,
        )
        
        # Generate structured analysis
        analysis_prompt = f"""
        Based on the following policy discussion, provide a comprehensive risk assessment:
        
        POLICY:
        {policy_text}
        
        DISCUSSION SUMMARY:
        {discussion_response.content}
        
        PERSONA DATA:
        {self._format_persona_summary()}
        
        Analyze the impact on each persona and provide structured recommendations.
        """
        
        print(f"\n{'='*60}")
        print("GENERATING POLICY ANALYSIS")
        print(f"{'='*60}\n")
        
        analysis = policy_analyzer.run(analysis_prompt)
        
        return analysis.content
    
    def _format_persona_summary(self) -> str:
        """Format persona data for analysis"""
        summary = []
        for persona in self.personas:
            summary.append(
                f"ID: {persona['Person_ID']}, "
                f"Type: {persona['Persona_Type']}, "
                f"Income: {persona['Income_Class']}, "
                f"Poverty: {persona['POVERTY_PROXY']}"
            )
        return "\n".join(summary)
    
    def get_discussion_transcript(self) -> str:
        """Get full discussion transcript"""
        return "\n\n".join([
            f"POLICY: {d['policy']}\n\nDISCUSSION:\n{d['discussion']}"
            for d in self.discussion_history
        ])


# Example usage
if __name__ == "__main__":
    sample_csv = """Person_ID,Persona_Type,Gender,Age,Literacy_Level,Occupation_Type,Income_Class,Household_Size,Children_Count,Social_Category,POVERTY_PROXY,WORK_PARTICIPATION
P001,Urban_Worker,Male,35,High,Formal,Middle,4,2,General,0.3,Full-time
P002,Rural_Farmer,Female,45,Low,Agriculture,Low,6,3,OBC,0.7,Self-employed
P003,Student,Female,22,High,Student,Low,3,0,General,0.4,Part-time
P004,Senior_Citizen,Male,68,Medium,Retired,Low,2,0,SC,0.6,None
P005,Small_Business,Male,40,Medium,Business,Middle,5,2,General,0.35,Self-employed"""
    
    # Save sample CSV
    csv_path = "personas.csv"
    with open(csv_path, 'w') as f:
        f.write(sample_csv)
    
    # Initialize system
    system = PolicyDiscussionSystem(
        csv_path=csv_path,
        discussion_rounds=3  # Fixed number of discussion rounds
    )
    
    # Example policy
    policy = """
    New Agricultural Subsidy Policy:
    - Direct cash transfer of ₹6000/year to farmers
    - Requires Aadhaar linkage and bank account
    - Only for landowners with <2 hectares
    - Digital application process mandatory
    """
    
    # Run discussion and get analysis
    analysis = system.run_discussion(policy)
    
    # Print results
    print(f"\n{'='*60}")
    print("FINAL POLICY ANALYSIS")
    print(f"{'='*60}\n")
    print(f"Policy Summary: {analysis.policy_summary}")
    print(f"Total Personas: {analysis.total_personas_analyzed}")
    print(f"High Risk Count: {analysis.high_risk_count}")
    print(f"\nKey Concerns:")
    for concern in analysis.key_concerns:
        print(f"  - {concern}")
    print(f"\nPolicy Improvements:")
    for improvement in analysis.policy_improvements:
        print(f"  - {improvement}")
    print(f"\nOverall Risk: {analysis.overall_risk_assessment}")
    
    # Get full discussion transcript
    transcript = system.get_discussion_transcript()
    with open("discussion_transcript.txt", 'w') as f:
        f.write(transcript)
    print(f"\n✓ Full discussion saved to discussion_transcript.txt")