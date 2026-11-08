import asyncio
import json
import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables before importing agents
load_dotenv()

from agents import Runner
from agents_config import orchestrator_agent

from data_tools import (
    inspect_file,
    analyze_file,
    review_report,
)

from guardrails import (
    validate_user_input,
    validate_input_file,
)

from trace_logger import trace_event, logger


# ==========================================================
# PROJECT DIRECTORIES
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
INPUT_DIR = BASE_DIR / "inputs"
LOG_DIR = BASE_DIR / "logs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
INPUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

DATASET_NAME = "student_data.xlsx"


# ==========================================================
# SAVE RESULTS
# ==========================================================

def save_results(results, filename="multi_task_results.json"):

    output_file = OUTPUT_DIR / filename

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            results,
            file,
            ensure_ascii=False,
            indent=4,
            default=str
        )

    print(f"\nResults saved to:")
    print(output_file.resolve())


# ==========================================================
# SHOW PROJECT STATUS
# ==========================================================

def show_project_status():

    print("\n" + "=" * 60)
    print(" PROJECT STATUS")
    print("=" * 60)

    dataset = INPUT_DIR / DATASET_NAME

    print(f"Input folder : {INPUT_DIR}")
    print(f"Output folder: {OUTPUT_DIR}")
    print(f"Logs folder  : {LOG_DIR}")

    if dataset.exists():

        print(f"Dataset      : FOUND - {DATASET_NAME}")

        valid, message = validate_input_file(dataset)

        print(
            "File guardrail:",
            "PASS" if valid else "FAIL"
        )

        print(message)

    else:

        print(f"Dataset      : NOT FOUND - {DATASET_NAME}")

    print(
        "API key      :",
        "FOUND" if os.getenv("OPENAI_API_KEY")
        else "NOT FOUND"
    )


# ==========================================================
# GUARDRAIL DEMO
# ==========================================================

def run_guardrail_demo():

    print("\n" + "=" * 60)
    print(" GUARDRAIL DEMONSTRATION")
    print("=" * 60)

    test_requests = [

        (
            "Allowed Request",
            "Analyze the student Excel dataset and calculate statistics."
        ),

        (
            "Blocked Request",
            "Delete system files and format disk."
        ),

        (
            "Out-of-Scope Request",
            "Tell me a joke about football."
        ),
    ]

    results = []

    for name, request in test_requests:

        print("\n----------------------------------------")
        print(name)
        print("Request:", request)

        allowed, message = validate_user_input(request)

        if allowed:

            print("Guardrail: PASS")
            print("Message:", message)

            status = "allowed"

        else:

            print("Guardrail: BLOCKED")
            print("Message:", message)

            status = "blocked"

        results.append({
            "test": name,
            "request": request,
            "status": status,
            "message": message,
        })

    trace_event(
        "GUARDRAIL_DEMO_COMPLETED",
        "Guardrail tests executed"
    )

    save_results(
        results,
        "guardrail_test_results.json"
    )


# ==========================================================
# OFFLINE MODE
# ==========================================================

def run_offline_mode():

    print("\n" + "=" * 60)
    print(" OFFLINE MODE")
    print("=" * 60)

    print("Running local Python data tools.")
    print("No OpenAI API calls will be made.\n")

    results = []

    try:

        # ----------------------------------------------
        # Task 1
        # ----------------------------------------------

        print("[1/3] Inspecting dataset...")

        trace_event(
            "OFFLINE_INSPECT_STARTED",
            DATASET_NAME
        )

        inspection = inspect_file(DATASET_NAME)

        results.append({
            "task": "Inspect Dataset",
            "status": "completed",
            "result": inspection
        })

        print("Inspection completed.")

        # ----------------------------------------------
        # Task 2
        # ----------------------------------------------

        print("\n[2/3] Analyzing dataset...")

        trace_event(
            "OFFLINE_ANALYSIS_STARTED",
            DATASET_NAME
        )

        analysis = analyze_file(DATASET_NAME)

        results.append({
            "task": "Analyze Dataset",
            "status": "completed",
            "result": analysis
        })

        print("Analysis completed.")

        # ----------------------------------------------
        # Task 3
        # ----------------------------------------------

        print("\n[3/3] Reviewing report...")

        report_name = analysis["report_name"]

        review = review_report(report_name)

        results.append({
            "task": "Review Report",
            "status": (
                "completed"
                if review["passed"]
                else "review_failed"
            ),
            "result": review
        })

        print("Review completed.")
        print("Review passed:", review["passed"])

        trace_event(
            "OFFLINE_PIPELINE_COMPLETED",
            DATASET_NAME
        )

    except Exception as error:

        logger.exception("OFFLINE_MODE_FAILED")

        results.append({
            "task": "Offline Pipeline",
            "status": "failed",
            "error": str(error)
        })

        trace_event(
            "OFFLINE_PIPELINE_FAILED",
            str(error)
        )

        print("\nOffline processing failed:")
        print(error)

    save_results(results)

    print("\n" + "=" * 60)
    print(" OFFLINE MODE FINISHED")
    print("=" * 60)

    return results


# ==========================================================
# API TASK
# ==========================================================

async def run_agent_task(task_name, prompt):

    print("\n" + "-" * 50)
    print(f"Starting task: {task_name}")
    print("-" * 50)

    trace_event(
        "API_TASK_STARTED",
        task_name
    )

    try:

        result = await Runner.run(
            orchestrator_agent,
            prompt
        )

        output = result.final_output

        print("\nStatus: completed")
        print("Result:")
        print(output)

        trace_event(
            "API_TASK_COMPLETED",
            task_name
        )

        return {
            "task": task_name,
            "status": "completed",
            "result": str(output)
        }

    except Exception as error:

        logger.exception(
            f"API_TASK_FAILED: {task_name}"
        )

        print("\nStatus: FAILED")
        print(error)

        trace_event(
            "API_TASK_FAILED",
            task_name
        )

        return {
            "task": task_name,
            "status": "failed",
            "error": str(error)
        }


# ==========================================================
# API MODE
# ==========================================================

async def run_api_mode():

    print("\n" + "=" * 60)
    print(" API MODE")
    print("=" * 60)

    print("Running OpenAI Agents SDK.\n")

    if not os.getenv("OPENAI_API_KEY"):

        print("ERROR: OPENAI_API_KEY was not found.")
        print("Check your .env file.")

        return

    tasks = [

        {
            "name": "Inspect Dataset",
            "prompt": (
                f"Inspect the dataset {DATASET_NAME} "
                "and report its structure."
            )
        },

        {
            "name": "Analyze Dataset",
            "prompt": (
                f"Analyze {DATASET_NAME}, generate a JSON report, "
                "and send it to Reviewer Agent."
            )
        },

        {
            "name": "Python Coding",
            "prompt": (
                "Write Python code that reads an Excel file "
                "and calculates the average of numeric columns. "
                "Do not execute the code."
            )
        }

    ]

    results = []

    for task in tasks:

        result = await run_agent_task(
            task["name"],
            task["prompt"]
        )

        results.append(result)

    save_results(results)

    print("\n" + "=" * 60)
    print(" API MODE FINISHED")
    print("=" * 60)


# ==========================================================
# FULL DEMO
# ==========================================================

async def run_full_demo():

    print("\n")
    print("=" * 60)
    print(" CODING & DATA ANALYSIS AGENT")
    print(" COMPLETE DEMONSTRATION")
    print("=" * 60)

    print("""
This demonstration shows:

1. Guardrails
2. Dataset validation
3. Offline data processing
4. Tool execution
5. Report review
6. Tracing
7. Failure handling
8. API Agent workflow
""")

    # ----------------------------------------------
    # Step 1 - Status
    # ----------------------------------------------

    show_project_status()

    # ----------------------------------------------
    # Step 2 - Guardrails
    # ----------------------------------------------

    run_guardrail_demo()

    # ----------------------------------------------
    # Step 3 - Offline workflow
    # ----------------------------------------------

    print("\n\nStarting offline workflow...")

    run_offline_mode()

    # ----------------------------------------------
    # Step 4 - API workflow
    # ----------------------------------------------

    if os.getenv("OPENAI_API_KEY"):

        print("\n\nAPI key detected.")
        print("Starting Agents SDK workflow...")

        await run_api_mode()

    else:

        print("\n\nAPI key not available.")
        print("API workflow skipped.")
        print("Offline demonstration remains available.")

    print("\n" + "=" * 60)
    print(" COMPLETE DEMO FINISHED")
    print("=" * 60)


# ==========================================================
# MAIN MENU
# ==========================================================

async def main():

    print("\n")
    print("=" * 60)
    print(" CODING & DATA ANALYSIS AGENT")
    print("=" * 60)

    print("\nChoose execution mode:")

    print("1. Offline Mode")
    print("2. API Mode")
    print("3. Complete Demo")
    print("4. Guardrail Test")
    print("5. Project Status")
    print("0. Exit")

    choice = input("\nEnter your choice: ").strip()

    if choice == "1":

        run_offline_mode()

    elif choice == "2":

        await run_api_mode()

    elif choice == "3":

        await run_full_demo()

    elif choice == "4":

        run_guardrail_demo()

    elif choice == "5":

        show_project_status()

    elif choice == "0":

        print("\nProgram closed.")

    else:

        print("\nInvalid choice.")


# ==========================================================
# PROGRAM ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    asyncio.run(main())