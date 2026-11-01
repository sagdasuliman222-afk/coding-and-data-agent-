import json
from pathlib import Path
import pandas as pd
from age nts import function_tool
from agents import Agent, Runner, function_tool
from security import resolve_input, MAX_ROWS, MAX_COLUMNS

from trace_logger import trace_event, logger
import pandas as pd


def load_excel(file_path: str) -> pd.DataFrame:
    trace_event("EXCEL_LOAD_STARTED", "Loading spreadsheet")

    try:
        df = pd.read_excel(student_data.xlsx)

        trace_event(
            "EXCEL_LOAD_COMPLETED",
            f"Rows={len(df)}, Columns={len(df.columns)}",
        )
        return df

    except Exception:
        logger.exception("EXCEL_LOAD_FAILED")
        raise


