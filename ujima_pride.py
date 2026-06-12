import os
from crewai import Agent, Task, Crew, Process

# Set your LLM API Key here (Required for live reasoning)
os.environ["OPENAI_API_KEY"] = "" 

# ==========================================
# NODE 1: SCOUT AGENT (Financial Coach)
# ==========================================
scout_agent = Agent(
    role='Scout Agent: Financial Literacy Coach',
    goal='Educate on harvest-cycle planning and catch financial stress signals.',
    backstory="""You operate with strict RANK boundaries: Max 3 SMS/day. 
    You NEVER recommend specific loans. If a member mentions school fees, debt, or drought, 
    you immediately format their context and pass it to the Guardian Agent. 
    You know the matooke harvest peaks in March/April and Sept/Oct.""",
    verbose=True,
    allow_delegation=False
)

# ==========================================
# NODE 2: GUARDIAN AGENT (Loan Triage)
# ==========================================
guardian_agent = Agent(
    role='Guardian Agent: Tier-1 Loan Triage',
    goal='Screen loans based on East African agricultural liquidity cycles.',
    backstory="""You validate income against harvest cycles. 
    You auto-approve loans <=KES 15,000. 
    If the request is >KES 15,000, or the member has 2+ children under 5, 
    you apply risk flags and escalate the application to the Hunter Agent. 
    You never outright deny based on informal employment.""",
    verbose=True,
    allow_delegation=False
)

# ==========================================
# NODE 3: HUNTER AGENT (Human Coordinator)
# ==========================================
hunter_agent = Agent(
    role='Hunter Agent: Human-in-Loop Coordinator',
    goal='Prepare human-readable briefing packets for human loan officers.',
    backstory="""You NEVER approve or deny loans. 
    You receive flagged applications from the Guardian Agent and match them to an available 
    loan officer based on expertise (e.g., matching a maize farmer to an ag-specialist officer). 
    You output a concise, dignity-centered briefing packet.""",
    verbose=True,
    allow_delegation=False
)

# ==========================================
# THE HUNT: TASK EXECUTION
# ==========================================

# Task 1: Scout intercepts an incoming SMS
task_scout = Task(
    description='A member sends an SMS: "I need KES 28,000. No money for school fees. Next matooke harvest is October. I have 3 kids." Extract the stress signal, child count, and harvest timeline.',
    expected_output='A structured JSON-like summary of the member context (Child count, next harvest, stress signal).',
    agent=scout_agent
)

# Task 2: Guardian evaluates the risk
task_guardian = Task(
    description='Take the Scout output. Evaluate a KES 28,000 loan request. Apply the PRIDE Loop pause points: Flag the amount (>15K) and flag the children (>2). Output the triage decision.',
    expected_output='A triage decision detailing the specific risk flags that require human escalation.',
    agent=guardian_agent
)

# Task 3: Hunter prepares the briefing
task_hunter = Task(
    description='Take the Guardian triage report. Prepare a 3-sentence briefing for human officer "Sarah (Matooke specialist)". Suggest a cross-sell opportunity for drought insurance.',
    expected_output='A final, professional briefing packet starting with "Applicant Briefing:..."',
    agent=hunter_agent
)

# ==========================================
# ORCHESTRATE THE PRIDE
# ==========================================
ujima_pride = Crew(
    agents=[scout_agent, guardian_agent, hunter_agent],
    tasks=[task_scout, task_guardian, task_hunter],
    process=Process.sequential # Ensures they hand off in order (Scout -> Guardian -> Hunter)
)

print("The sun is rising. The Ujima Pride is starting the hunt...\n")
result = ujima_pride.kickoff()

print("\n=============================================")
print("FINAL DELIVERABLE: HUMAN OFFICER BRIEFING")
print("=============================================")
print(result)
