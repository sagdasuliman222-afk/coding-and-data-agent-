
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from trace_logger import trace_event, trace_error
# 1. تحديد مجلد المشروع الصحيح
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

DATA_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
def load_excel():
    """Load the Excel file from the project's data folder or root."""

    candidates = [
        DATA_DIR / "student_data.xlsx",
        DATA_DIR / "student.xlsx",
        BASE_DIR / "student.xlsx",
    ]

    excel_path = next(
        (path for path in candidates if path.exists()),
        None,
    )

    if excel_path is None:
        trace_event(
            "excel_file_not_found",
            "No supported Excel file was found",
        )
        print("Excel file not found.")
        print(f"Place student_data.xlsx or student.xlsx in: {DATA_DIR}")
        return None

    try:
        trace_event("excel_loading_started", excel_path.name)

        df = pd.read_excel(excel_path)

        if df.empty:
            trace_event("excel_empty", excel_path.name)
            print("The Excel file contains no data.")
            return None

        trace_event(
            "excel_loaded",
            f"Rows: {len(df)}, Columns: {len(df.columns)}",
        )

        print(f"Loaded file: {excel_path}")
        print(f"Rows: {len(df)}")
        print("Columns:", list(df.columns))

        return df

    except Exception:
        trace_error("excel_read_failed")
        print("Error reading Excel file. Check the trace log.")
        return None


def analyze_data(df):
    """Generate an Excel report and a chart."""

    trace_event("analysis_started", "Starting data analysis")

    try:
        numeric_df = df.select_dtypes(include="number")
        summary = numeric_df.describe().round(2)

        report_path = OUTPUT_DIR / "analysis_report.xlsx"

        with pd.ExcelWriter(
            report_path,
            engine="openpyxl",
        ) as writer:
            df.to_excel(
                writer,
                sheet_name="Data",
                index=False,
            )
            summary.to_excel(
                writer,
                sheet_name="Summary",
            )

        trace_event("excel_report_saved", report_path.name)
        print(f"Report saved to: {report_path}")

        if not numeric_df.empty:
            ax = numeric_df.plot(
                kind="bar",
                figsize=(10, 6),
                title="Data Analysis",
            )

            ax.set_xlabel("Row")
            ax.set_ylabel("Value")

            plt.tight_layout()

            chart_path = OUTPUT_DIR / "data_analysis.png"
            plt.savefig(chart_path, dpi=150)
            plt.close()

            trace_event("chart_saved", chart_path.name)
            print(f"Chart saved to: {chart_path}")

        else:
            trace_event(
                "chart_skipped",
                "No numeric columns found",
            )
            print("No numeric columns to plot.")
        return True

    except Exception:
        trace_error("analysis_failed")
        print("Analysis failed. Check the trace log.")
        return False


def main():
    trace_event(
        "application_started",
        "Coding and Data Analysis application started",
    )

    try:
        print("Loading and analyzing student data...")

        df = load_excel()

        if df is None:
            trace_event(
                "application_stopped",
                "Excel data could not be loaded",
            )
            return

        success = analyze_data(df)

        if success:
            print("Analysis completed successfully.")
            trace_event(
                "application_finished",
                "Application completed successfully",
            )
        else:
            trace_event(
                "application_finished_with_errors",
                "Analysis did not complete",
            )

    except Exception:
        trace_error("application_failed")
        raise

trace_event("analysis_completed", "Data analysis completed")
if __name__ == "__main__":
    main()
