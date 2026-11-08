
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

from trace_logger import trace_event, logger


# Project directories
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DATASET_NAME = "student_data.xlsx"


# --------------------------------------------------
# Save results
# --------------------------------------------------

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

    print(f"\nResults saved to: {output_file.resolve()}")


# --------------------------------------------------
# OFFLINE MODE
# --------------------------------------------------

def run_offline_mode():

    print("\n========== OFFLINE MODE ==========")
    print("Running local Python data tools.")
    print("No OpenAI API calls will be made.\n")

    results = []

    try:
        # Task 1: Inspect dataset
        print("[1/3] Inspecting dataset...")

        trace_event("OFFLINE_INSPECT_STARTED", DATASET_NAME)

        inspection = inspect_file(DATASET_NAME)

        results.append({
            "task": "Inspect Dataset",
            "status": "completed",
            "result": inspection
        })

        print("Inspection completed.")

        # Task 2: Analyze dataset
        print("\n[2/3] Analyzing dataset...")

        trace_event("OFFLINE_ANALYSIS_STARTED", DATASET_NAME)

        analysis = analyze_file(DATASET_NAME)

        results.append({
            "task": "Analyze Dataset",
            "status": "completed",
            "result": analysis
        })

        print("Analysis completed.")

        # Task 3: Review generated report
        print("\n[3/3] Reviewing report...")

        report_name = analysis["report_name"]

        review = review_report(report_name)

        results.append({
            "task": "Review Report",
            "status": (
                "completed" if review["passed"] else "review_failed"
            ),
            "result": review
        })

        print("Review completed.")
        print("Review passed:", review["passed"])

        trace_event("OFFLINE_PIPELINE_COMPLETED", DATASET_NAME)

    except Exception as error:

        logger.exception("OFFLINE_MODE_FAILED")

        results.append({
            "task": "Offline Pipeline",
            "status": "failed",
            "error": str(error)
        })

        trace_event("OFFLINE_PIPELINE_FAILED", str(error))

        print("\nOffline processing failed:")
        print(error)

    save_results(results)

    print("\n========== OFFLINE MODE FINISHED ==========")

    return results


# --------------------------------------------------
# API MODE
# --------------------------------------------------

async def run_agent_task(task_name, prompt):

    print(f"\nStarting task: {task_name}")

    trace_event("API_TASK_STARTED", task_name)

    try:

        result = await Runner.run(
            orchestrator_agent,
            prompt
        )

        output = result.final_output

        print(f"\nTask: {task_name}")
        print("Status: completed")
        print("Result:")
        print(output)

        trace_event("API_TASK_COMPLETED", task_name)

        return {
            "task": task_name,
            "status": "completed",
            "result": str(output)
        }

    except Exception as error:

        logger.exception(f"API_TASK_FAILED: {task_name}")

        print(f"\nTask failed: {task_name}")
        print(error)

        trace_event("API_TASK_FAILED", task_name)

        return {
            "task": task_name,
            "status": "failed",
            "error": str(error)
        }


async def run_api_mode():

    print("\n========== API MODE ==========")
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

    print("\n========== API MODE FINISHED ==========")


# --------------------------------------------------
# MAIN MENU
# --------------------------------------------------

async def main():

    print("\n======================================")
    print(" CODING & DATA ANALYSIS AGENT")
    print("======================================")

    print("\nChoose execution mode:")
    print("1. Offline Mode")
    print("2. API Mode")
    print("0. Exit")

    choice = input("\nEnter your choice: ").strip()

    if choice == "1":

        run_offline_mode()

    elif choice == "2":

        await run_api_mode()

    elif choice == "0":

        print("\nProgram closed.")

    else:

        print("\nInvalid choice. Please enter 1, 2, or 0.")


if __name__ == "__main__":
    asyncio.run(main())
