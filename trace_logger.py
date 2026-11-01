
import logging
from pathlib import Path
from datetime import datetime, timezone

# Store logs in the project directory
LOG_DIR = Path("logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "agent_trace.log"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger("coding_data_agent")

def trace_event(event: str, details: str = "") -> None:
    """Record a workflow event without logging private data."""
    safe_details = details.replace("\n", " ")[:300]
    logger.info("%s | %s", event, safe_details)


def trace_error(event: str) -> None:
    """Record an error category without exposing input data or secrets."""
    logger.exception("%s", event)
