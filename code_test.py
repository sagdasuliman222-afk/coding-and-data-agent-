
import ast
import py_compile
from pathlib import Path


def validate_python_code(code: str):
    """
    Validate Python code before execution.
    """

    try:
        # Step 1: Check Python syntax
        ast.parse(code)

        # Step 2: Compile the code
        compile(code, "<agent_code>", "exec")

        return {
            "valid": True,
            "message": "Code validation successful. No syntax errors found."
        }

    except SyntaxError as error:
        return {
            "valid": False,
            "message": f"Syntax Error: {error.msg}",
            "line": error.lineno
        }

    except Exception as error:
        return {
            "valid": False,
            "message": str(error)
        }


def validate_python_file(file_path):
    """
    Validate a Python file.
    """

    path = Path(file_path)

    if not path.exists():
        return {
            "valid": False,
            "message": "File not found."
        }

    if path.suffix != ".py":
        return {
            "valid": False,
            "message": "Only Python files are supported."
        }

    code = path.read_text(encoding="utf-8")

    return validate_python_code(code)


if __name__ == "__main__":

    test_code = """
x = 10
if x > 5
    print("Hello")
"""

    result = validate_python_code(test_code)

    print("Validation Result:")
    print(result)
