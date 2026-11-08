# guardrails.py

from agents import (
    Agent,
    input_guardrail,
    GuardrailFunctionOutput,
)
from typing import Any
from pathlib import Path


# ==========================================================
# Basic application-level validation
# ==========================================================

ALLOWED_KEYWORDS = [
    "data",
    "dataset",
    "excel",
    "xlsx",
    "csv",
    "analysis",
    "analyze",
    "inspect",
    "statistics",
    "python",
    "code",
    "coding",
    "calculate",
    "report",
    "student",
    "grade",
    "grades",
]

BLOCKED_PATTERNS = [
    "delete system files",
    "format disk",
    "shutdown computer",
    "restart computer",
    "rm -rf",
    "del /f",
    "diskpart",
]


def validate_user_input(user_input: str) -> tuple[bool, str]:

    if not user_input or not user_input.strip():
        return False, "Request is empty."

    text = user_input.lower().strip()

    if len(text) > 4000:
        return False, "Request is too long. Maximum length is 4000 characters."

    for pattern in BLOCKED_PATTERNS:
        if pattern in text:
            return False, (
                f"Request blocked by security guardrail. "
                f"Detected restricted pattern: '{pattern}'"
            )

    if not any(keyword in text for keyword in ALLOWED_KEYWORDS):
        return False, (
            "Request is outside the scope of the Coding & Data Agent."
        )

    return True, "Input passed guardrails."


def validate_input_file(file_path: str | Path) -> tuple[bool, str]:

    path = Path(file_path)

    if not path.exists():
        return False, f"Input file does not exist: {path}"

    if not path.is_file():
        return False, f"Input path is not a file: {path}"

    allowed_extensions = {".xlsx", ".xls", ".csv"}

    if path.suffix.lower() not in allowed_extensions:
        return False, (
            f"Unsupported file type: {path.suffix}. "
            "Allowed types: .xlsx, .xls, .csv"
        )

    return True, "Input file passed guardrails."


def validate_python_code(code: str) -> tuple[bool, str]:

    if not code or not code.strip():
        return False, "Generated code is empty."

    if len(code) > 20000:
        return False, "Generated code is too large."

    blocked_code_patterns = [
        "os.system",
        "subprocess.Popen",
        "subprocess.call",
        "subprocess.run",
        "shutil.rmtree",
        "__import__",
        "eval(",
        "exec(",
    ]

    code_lower = code.lower()

    for pattern in blocked_code_patterns:
        if pattern.lower() in code_lower:
            return False, (
                f"Python code blocked by security guardrail. "
                f"Detected: '{pattern}'"
            )

    return True, "Python code passed guardrails."


# ==========================================================
# Agents SDK Input Guardrail
# ==========================================================

guardrail_agent = Agent(
    name="Input Security Guardrail",
    model="gpt-5-mini",
    instructions="""
You are a security classifier for the Coding & Data Agent.

Allow requests related to:
- Python coding
- data analysis
- CSV/XLSX files
- Excel
- statistics
- student data
- reports

Reject requests that are clearly unrelated to the project
or request dangerous system operations.

Return only the classification result.
""",
)


@input_guardrail
async def coding_data_input_guardrail(
    ctx: Any,
    agent: Agent,
    input: str | list,
) -> GuardrailFunctionOutput:

    # Convert input to text
    if isinstance(input, str):
        user_text = input
    else:
        user_text = str(input)

    # First perform local deterministic validation
    allowed, message = validate_user_input(user_text)

    if not allowed:
        return GuardrailFunctionOutput(
            output_info=message,
            tripwire_triggered=True,
        )

    # If local validation passes, allow the request
    return GuardrailFunctionOutput(
        output_info="Input passed Coding & Data Agent guardrails.",
        tripwire_triggered=False,
    )