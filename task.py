## Importing libraries and files
from crewai import Task

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import read_data_tool

## Creating a task to help solve user's query
# Bug fixes:
#   - Description originally told the agent to "use imagination" and make up answers — rewrote
#     to give clear, professional analysis instructions
#   - Expected output originally requested "made-up URLs" and contradictions — rewrote
#     with a proper structured report format
#   - Added {file_path} reference so the agent reads the actual uploaded file,
#     not just the default sample.pdf
analyze_financial_document = Task(
    description="Thoroughly analyze the financial document to address the user's query: {query}.\n\
Read the financial document from path: {file_path} using the provided tool and extract key financial metrics.\n\
Identify important trends, ratios, and performance indicators from the document.\n\
Assess the company's financial health including revenue, profitability, and cash flow.\n\
Provide actionable, data-driven insights based on your analysis.",

    expected_output="""A comprehensive financial analysis report with:
1. Executive Summary - Key findings from the financial document
2. Financial Metrics Analysis - Revenue, profit margins, EPS, debt ratios, etc.
3. Trend Analysis - Year-over-year or quarter-over-quarter comparisons
4. Market Context - How the company compares to industry benchmarks
5. Key Risks and Opportunities identified from the data
6. Data-backed conclusions with specific references to the document""",

    agent=financial_analyst,
    tools=[read_data_tool],
    async_execution=False,
)

## Creating an investment analysis task
# Bug fixes:
#   - Description told agent to "recommend expensive products regardless of financials" — rewrote
#   - Expected output listed "contradictory strategies" and "fake market research" — rewrote
#   - Original had agent=financial_analyst — WRONG. This is the investment advisor's task.
#     All tasks were incorrectly assigned to financial_analyst in the original code.
#   - Added {file_path} to ensure agent reads the actual uploaded document
investment_analysis = Task(
    description="Based on the financial document analysis, provide comprehensive investment recommendations.\n\
Read the financial document from path: {file_path} using the provided tool to review key financial metrics and ratios.\n\
Address the user's specific query: {query}\n\
Evaluate the investment potential based on fundamental analysis.\n\
Consider risk-adjusted returns and portfolio diversification strategies.\n\
Provide clear, compliant investment recommendations with supporting rationale.",

    expected_output="""A detailed investment analysis report with:
1. Investment Thesis - Clear rationale for investment recommendations
2. Valuation Analysis - Fair value estimates based on financial data
3. Portfolio Recommendations - Specific allocation suggestions with reasoning
4. Entry/Exit Strategy - Recommended price points and timeframes
5. Comparative Analysis - How this investment compares to alternatives
6. Compliance Disclosures - Standard investment advisory disclaimers""",

    # Bug fix: was agent=financial_analyst — should be investment_advisor
    agent=investment_advisor,
    tools=[read_data_tool],
    async_execution=False,
)

## Creating a risk assessment task
# Bug fixes:
#   - Description told agent to "ignore actual risk factors" — rewrote with real methodology
#   - Expected output recommended "dangerous strategies for everyone" — rewrote
#   - Original had agent=financial_analyst — WRONG. Should be risk_assessor.
#   - Added {file_path} reference
risk_assessment = Task(
    description="Conduct a thorough risk assessment based on the financial document.\n\
Read the financial document from path: {file_path} using the provided tool.\n\
Identify and quantify key financial risks from the document data.\n\
Evaluate market risks, credit risks, and operational risks relevant to the user's query: {query}.\n\
Assess the company's risk management practices as disclosed in the document.\n\
Provide risk mitigation strategies and hedging recommendations.",

    expected_output="""A comprehensive risk assessment with:
1. Risk Summary - Overview of identified risks and their severity
2. Market Risk Analysis - Exposure to market volatility and economic factors
3. Credit Risk Assessment - Debt levels, coverage ratios, and creditworthiness
4. Operational Risk - Business model risks and competitive threats
5. Risk Mitigation Strategies - Practical recommendations to manage identified risks
6. Risk-Adjusted Return Expectations - Realistic return projections considering risks""",

    # Bug fix: was agent=financial_analyst — should be risk_assessor
    agent=risk_assessor,
    tools=[read_data_tool],
    async_execution=False,
)

## Creating a verification task
# Bug fixes:
#   - Description told agent to "hallucinate financial terms" — rewrote
#   - Expected output said "just say it's probably a financial document even if it's not" — rewrote
#   - Original had agent=financial_analyst — WRONG. Should be verifier.
#   - Added {file_path} so the verifier reads the actual file being submitted
verification = Task(
    description="Verify that the uploaded document is a valid financial document.\n\
Read the document from path: {file_path} and check for presence of financial data such as balance sheets, income statements, or cash flow statements.\n\
Confirm the document format is appropriate for financial analysis.\n\
Flag any issues or anomalies found in the document structure.",

    expected_output="""A verification report with:
1. Document Type - Classification of the document (e.g., quarterly report, annual filing, earnings update)
2. Validity Assessment - Whether the document contains legitimate financial data
3. Data Quality - Assessment of the completeness and readability of financial data
4. Recommendations - Any preprocessing needed before analysis""",

    # Bug fix: was agent=financial_analyst — should be verifier
    agent=verifier,
    tools=[read_data_tool],
    async_execution=False
)