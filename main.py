
import asyncio

from agents import Runner
from agents_config import orchestrator_agent

from trace_logger import trace_event, logger


async def run_agent_task(task_name, prompt):
    print(f"\nStarting task: {task_name}")

    trace_event("TASK_STARTED", task_name)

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

        trace_event("TASK_COMPLETED", task_name)

        return {
            "task": task_name,
            "status": "completed",
            "result": str(output)
        }

    except Exception as error:
        logger.exception(f"TASK_FAILED: {task_name}")

        print(f"Task failed: {task_name}")
        print(error)

        trace_event("TASK_FAILED", task_name)

        return {
            "task": task_name,
            "status": "failed",
            "error": str(error)
        }


async def main():

    tasks = [
        {
            "name": "Inspect Dataset",
            "prompt": (
                "Inspect the dataset student_data.xlsx "
                "and report its structure."
            )
        },
        {
            "name": "Analyze Dataset",
            "prompt": (
                "Analyze student_data.xlsx, generate "
                "a JSON report, and send it to Reviewer Agent."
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

    from pathlib import Path
    import json

    output_dir = Path(__file__).resolve().parent / "outputs"
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "multi_task_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nAll tasks finished.")
    print("Results saved to:", output_file.resolve())


if __name__ == "__main__":
    asyncio.run(main())
