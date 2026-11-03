
import json
from pathlib import Path

import pandas as pd

from agents import function_tool
from security import (
    resolve_input,
    INPUT_DIR,
    OUTPUT_DIR,
    MAX_ROWS,
    MAX_COLUMNS,
)
from trace_logger import trace_event, logger


def read_dataset(filename: str) -> pd.DataFrame:
    """Read and validate a CSV or Excel dataset."""

    path = resolve_input(filename)

    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path, nrows=MAX_ROWS + 1)
    else:
        df = pd.read_excel(path, nrows=MAX_ROWS + 1)

    if len(df) > MAX_ROWS:
        raise ValueError(f"Maximum rows limit is {MAX_ROWS}.")

    if len(df.columns) > MAX_COLUMNS:
        raise ValueError(f"Maximum columns limit is {MAX_COLUMNS}.")

    return df


def inspect_file(filename: str) -> dict:
    """Inspect dataset structure and missing values."""

    trace_event("INSPECT_STARTED", filename)

    try:
        df = read_dataset(filename)

        result = {
            "filename": filename,
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
            "column_names": list(df.columns),
            "data_types": {
                str(column): str(dtype)
                for column, dtype in df.dtypes.items()
            },
            "missing_values": {
                str(column): int(count)
                for column, count in df.isnull().sum().items()
            },
        }

        trace_event("INSPECT_COMPLETED", filename)
        return result

    except Exception:
        logger.exception("INSPECT_FAILED")
        raise


def analyze_file(filename: str) -> dict:
    """Analyze a dataset and save a JSON summary report."""

    trace_event("ANALYSIS_STARTED", filename)

    try:
        df = read_dataset(filename)

        numeric_df = df.select_dtypes(include="number")

        result = {
            "filename": filename,
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
            "column_names": list(df.columns),
            "missing_values": {
                str(column): int(count)
                for column, count in df.isnull().sum().items()
            },
            "numeric_summary": (
                numeric_df.describe().to_dict()
                if not numeric_df.empty
                else {}
            ),
        }

        report_name = f"{Path(filename).stem}_analysis.json"
        report_path = OUTPUT_DIR / report_name

        with open(report_path, "w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=4)

        result["report_name"] = report_name
        result["report_path"] = str(report_path)

        trace_event("ANALYSIS_COMPLETED", report_name)

        return result

    except Exception:
        logger.exception("ANALYSIS_FAILED")
        raise


def review_report(report_name: str) -> dict:
    """Review a generated JSON report."""

    trace_event("REVIEW_STARTED", report_name)

    try:
        # Accept only a report filename, not an arbitrary path.
        if (
            Path(report_name).name != report_name
            or not report_name.endswith("_analysis.json")
        ):
            raise ValueError("Invalid report filename.")

        report_path = (OUTPUT_DIR / report_name).resolve()

        try:
            report_path.relative_to(OUTPUT_DIR.resolve())
        except ValueError:
            raise ValueError("Access outside outputs/ is not allowed.")

        if not report_path.is_file():
            raise FileNotFoundError(
                f"Report not found: {report_path}"
            )

        with open(report_path, "r", encoding="utf-8") as file:
            report = json.load(file)

        required = ["filename", "rows", "columns", "column_names"]
        issues = [
            f"Missing field: {field}"
            for field in required
            if field not in report
        ]

        passed = len(issues) == 0

        result = {
            "report_name": report_name,
            "passed": passed,
            "issues": issues,
        }

        trace_event(
            "REVIEW_COMPLETED",
            f"{report_name}: passed={passed}"
        )

        return result

    except Exception:
        logger.exception("REVIEW_FAILED")
        raise
