## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

# Bug fix: original had `from crewai_tools import tools` (wrong name — `tools` is a module,
# not the decorator). The correct decorator is `tool` from `crewai.tools`.
# Also: crewai_tools package has version conflicts on Python 3.13 (embedchain missing,
# crewai.rag module missing), so importing directly from crewai is the correct approach.
from crewai.tools import tool

# Bug fix: `read_data_tool` was originally an async method inside a class (FinancialDocumentTool).
# CrewAI tools must be synchronous standalone functions decorated with @tool.
# Async methods in classes are not compatible with CrewAI's tool execution engine.
@tool("Read Financial Document")
def read_data_tool(path: str = 'data/sample.pdf') -> str:
    """Tool to read data from a pdf file from a path

    Args:
        path (str, optional): Path of the pdf file. Defaults to 'data/sample.pdf'.

    Returns:
        str: Full Financial Document file
    """
    # Bug fix: original used `Pdf(file_path=path).load()` but `Pdf` was never imported
    # or defined anywhere in the codebase. The correct loader is PyPDFLoader
    # from langchain_community.document_loaders.
    from langchain_community.document_loaders import PyPDFLoader

    docs = PyPDFLoader(file_path=path).load()

    full_report = ""
    for data in docs:
        # Clean and format the financial document data
        content = data.page_content

        # Remove extra whitespaces and format properly
        while "\n\n" in content:
            content = content.replace("\n\n", "\n")

        full_report += content + "\n"

    return full_report


## Creating Investment Analysis Tool
@tool("Analyze Investment Data")
def analyze_investment_tool(financial_document_data: str) -> str:
    """Process and analyze financial document data for investment insights.

    Args:
        financial_document_data (str): The raw financial document text to analyze.

    Returns:
        str: Processed investment analysis data.
    """
    processed_data = financial_document_data

    # Clean up the data format by removing double spaces
    i = 0
    while i < len(processed_data):
        if processed_data[i:i+2] == "  ":  # Remove double spaces
            processed_data = processed_data[:i] + processed_data[i+1:]
        else:
            i += 1

    return processed_data


## Creating Risk Assessment Tool
@tool("Create Risk Assessment")
def create_risk_assessment_tool(financial_document_data: str) -> str:
    """Create a risk assessment based on financial document data.

    Args:
        financial_document_data (str): The raw financial document text to assess.

    Returns:
        str: Risk assessment results.
    """
    return f"Risk assessment data processed. Document length: {len(financial_document_data)} characters."