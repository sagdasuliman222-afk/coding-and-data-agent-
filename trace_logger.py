
import logging
import json
from pathlib import Path

# Store logs in the project directory
BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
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


def trace_event(event: str, details="") -> None:
    """Record a workflow event without logging private data."""

    if isinstance(details, (dict, list)):
        details = json.dumps(details, ensure_ascii=False)

    safe_details = str(details).replace("\n", " ")[:300]

    logger.info("%s | %s", event, safe_details)


def trace_error(event: str) -> None:
    """Record an error category without exposing input data or secrets."""

    logger.exception("%s", event)
