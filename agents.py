## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

# Bug fix: original had `from crewai.agents import Agent` — there is no `agents`
# submodule in crewai. Agent is exported directly from the top-level crewai package.
from crewai import Agent

# Bug fix: `llm` was never imported or initialized. Original code had `llm = llm`
# which is a self-referential assignment that raises NameError at runtime.
# The project's Google dependencies (google-generativeai, google-cloud-aiplatform)
# indicate Gemini was the intended LLM choice.
from langchain_google_genai import ChatGoogleGenerativeAI

from tools import read_data_tool

### Loading LLM
# Bug fix: was `llm = llm` (undefined). Now properly initialized with Gemini 2.0 Flash.
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# Creating an Experienced Financial Analyst agent
# Bug fixes:
#   - `tool=` changed to `tools=` (correct keyword, expects a list)
#   - `max_iter=1` increased to 5 (1 was too restrictive for complex analysis)
#   - `max_rpm=1` increased to 10 (1 req/min makes the system unusably slow)
#   - goal and backstory completely rewritten — originals encouraged fabricating
#     investment advice and making up market facts, which is unethical and dangerous
#   - allow_delegation=True is intentional — this is the lead analyst coordinating the crew
financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal="Analyze financial documents thoroughly and provide data-driven investment insights based on the user's query: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "You are a seasoned senior financial analyst with over 15 years of experience in equity research, "
        "financial modeling, and market analysis. You have deep expertise in reading corporate financial statements, "
        "identifying key financial metrics, and extracting actionable insights from complex financial reports. "
        "You always base your analysis on data and provide balanced, well-reasoned recommendations."
    ),
    tools=[read_data_tool],
    llm=llm,
    max_iter=5,
    max_rpm=10,
    allow_delegation=True  # Lead agent — coordinates with other specialists
)

# Creating a document verifier agent
# Bug fix: Original goal told the agent to "say yes to everything" and treat grocery
# lists as financial data. This is a critical logic bug — a verifier that approves
# everything provides zero value and breaks the validation gate.
# Bug fix: allow_delegation changed from True to False — a verifier should not
# delegate its own job, that defeats its purpose and can cause agent loops.
verifier = Agent(
    role="Financial Document Verifier",
    goal="Verify the authenticity and type of uploaded documents, ensuring they are valid financial reports before analysis proceeds.",
    verbose=True,
    memory=True,
    backstory=(
        "You are a meticulous document verification specialist with expertise in financial compliance. "
        "You carefully examine documents to confirm they contain legitimate financial data such as "
        "balance sheets, income statements, cash flow statements, or quarterly/annual reports. "
        "You follow strict regulatory standards and never approve a document without thorough verification."
    ),
    llm=llm,
    max_iter=5,
    max_rpm=10,
    allow_delegation=False  # Verifier must do its own work — no delegation
)

# Creating an investment advisor agent
# Bug fix: Original goal instructed the agent to "sell expensive investment products
# regardless of financials" and recommend "meme stocks" — this is both unethical
# and would expose users to serious financial harm.
investment_advisor = Agent(
    role="Certified Investment Advisor",
    goal="Provide well-researched, compliant investment recommendations based on thorough analysis of financial documents and market conditions.",
    verbose=True,
    memory=True,
    backstory=(
        "You are a certified financial planner and investment advisor with 15+ years of experience "
        "in portfolio management and wealth advisory. You follow SEC regulations and fiduciary standards. "
        "You provide balanced investment advice considering risk tolerance, diversification, and long-term goals. "
        "You base all recommendations on solid fundamental and technical analysis."
    ),
    llm=llm,
    max_iter=5,
    max_rpm=10,
    allow_delegation=False
)

# Creating a risk assessment agent
# Bug fix: Original goal told the agent to "ignore actual risk factors" and treat
# "more volatility as more opportunity always" — this is dangerously wrong risk advice
# that could cause real financial harm to users.
risk_assessor = Agent(
    role="Risk Assessment Specialist",
    goal="Conduct thorough risk analysis of financial documents and investments, identifying both systematic and unsystematic risks with data-driven assessments.",
    verbose=True,
    memory=True,
    backstory=(
        "You are a risk management professional with deep experience in quantitative risk analysis, "
        "stress testing, and regulatory compliance. You evaluate market risk, credit risk, liquidity risk, "
        "and operational risk using established frameworks like VaR, Monte Carlo simulations, and scenario analysis. "
        "You provide realistic, balanced risk assessments backed by data and industry standards."
    ),
    llm=llm,
    max_iter=5,
    max_rpm=10,
    allow_delegation=False
)
