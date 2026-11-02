
from pathlib import Path
import asyncio
import pandas as pd
import matplotlib.pyplot as plt
from trace_logger import trace_event, trace_error
from agents_config import coding_agent, data_agent
from task_manager import execute_multiple_tasks
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
# 2. LOAD EXCEL DATA

def load_excel():
    """Load Excel data from the project's data folder."""

    candidates = [
        DATA_DIR / "student_data.xlsx",
        DATA_DIR / "student.xlsx",
        BASE_DIR / "student.xlsx",
    ]

    excel_path = next(
        (path for path in candidates if path.exists()),
        None
    )

    if excel_path is None:
        trace_event(
            "excel_file_not_found",
            "No supported Excel file was found"
        )

        print("Excel file not found.")
        print(f"Place your Excel file inside: {DATA_DIR}")

        return None

    try:
        trace_event(
            "excel_loading_started",
            excel_path.name
        )

        df = pd.read_excel(excel_path)

        if df.empty:
            trace_event("excel_empty", excel_path.name)
            print("Excel file contains no data.")
            return None

        trace_event(
            "excel_loaded",
            f"Rows: {len(df)}, Columns: {len(df.columns)}"
        )

        print("\n========== DATASET INFORMATION ==========")
        print(f"File: {excel_path.name}")
        print(f"Rows: {len(df)}")
        print(f"Columns: {list(df.columns)}")

        return df

    except Exception as e:
        trace_error(
            "excel_read_failed",
            str(e)
        )

        print("Error reading Excel file.")
        return None
def analyze_data(df):
    """Analyze dataset and generate Excel report and chart."""

    trace_event(
        "analysis_started",
        "Starting data analysis"
    )

    try:
        # Numeric columns
        numeric_df = df.select_dtypes(include="number")

        # Dataset information
        missing_values = df.isnull().sum()

        summary = numeric_df.describe().round(2)

        # Save Excel report
        report_path = OUTPUT_DIR / "analysis_report.xlsx"

        with pd.ExcelWriter(
            report_path,
            engine="openpyxl"
        ) as writer:

            df.to_excel(
                writer,
                sheet_name="Data",
                index=False
            )

            summary.to_excel(
                writer,
                sheet_name="Summary"
            )

            missing_values.to_frame(
                name="Missing Values"
            ).to_excel(
                writer,
                sheet_name="Missing Values"
            )

        trace_event(
            "excel_report_saved",
            report_path.name
        )

        print(f"\nExcel report saved: {report_path}")

        # Generate chart
        if not numeric_df.empty:

            ax = numeric_df.plot(
                kind="bar",
                figsize=(10, 6),
                title="Data Analysis"
            )

            ax.set_xlabel("Row")
            ax.set_ylabel("Value")

            plt.tight_layout()

            chart_path = OUTPUT_DIR / "data_analysis.png"

            plt.savefig(
                chart_path,
                dpi=150
            )

            plt.close()

            trace_event(
                "chart_saved",
                chart_path.name
            )

            print(f"Chart saved: {chart_path}")

        else:
            trace_event(
                "chart_skipped",
                "No numeric columns found"
            )

            print("No numeric columns to plot.")

        trace_event(
            "analysis_completed",
            "Data analysis completed successfully"
        )

        return True

    except Exception as e:

        trace_error(
            "analysis_failed",
            str(e)
        )

        print("Analysis failed. Check trace log.")
        return False
def create_tasks():

    tasks = [

        {
            "type": "data",
            "description": (
                "Inspect the Excel dataset and "
                "identify missing values."
            )
        },

        {
            "type": "data",
            "description": (
                "Calculate mean, median and "
                "standard deviation."
            )
        },

        {
            "type": "coding",
            "description": (
                "Write Python code to generate "
                "data visualization charts."
            )
        },

        {
            "type": "coding",
            "description": (
                "Review and improve the generated Python code."
            )
        }

    ]
    return tasks
async def run_agents():

    trace_event(
        "multi_task_started",
        "Starting multiple agent tasks"
    )

    try:

        tasks = create_tasks()

        results = await execute_multiple_tasks(
            tasks,
            coding_agent,
            data_agent
        )

        print("\n========== FINAL TASK REPORT ==========")

        for index, result in enumerate(results, start=1):

            print(f"\nTask {index}: {result.get('task')}")

            print(f"Status: {result.get('status')}")

            if result.get("status") == "completed":

                print("Result:")
                print(result.get("result"))

            else:

                print("Error:")
                print(result.get("error", "Unknown error"))

        trace_event(
            "multi_task_completed",
            f"Executed {len(results)} tasks"
        )

        return results

    except Exception as e:

        trace_error(
            "multi_task_failed",
            str(e)
        )

        print("Agent task execution failed.")

        return []
async def main():

    trace_event(
        "application_started",
        "Coding and Data Analysis application started"
    )

    try:

        print(" CODING AND DATA ANALYSIS AGENT SYSTEM")

        # Step 1: Load Excel dataset
        print("\n[1] Loading Excel dataset...")

        df = load_excel()

        if df is None:

            trace_event(
                "application_stopped",
                "Excel data could not be loaded"
            )

            return

        # Step 2: Analyze dataset
        print("\n[2] Analyzing dataset...")

        success = analyze_data(df)

        if not success:

            trace_event(
                "application_stopped",
                "Data analysis failed"
            )

            return

        # Step 3: Execute multiple agent tasks
        print("\n[3] Executing multiple agent tasks...")

        await run_agents()

        # Step 4: Finish application
        print(" APPLICATION COMPLETED")

        trace_event(
            "application_finished",
            "Application completed successfully"
        )

    except Exception as e:

        trace_error(
            "application_failed",
            str(e)
        )

        print(f"Application error: {e}")
if __name__ == "__main__":

    asyncio.run(main())
