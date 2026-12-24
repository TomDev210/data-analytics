
import logging
from pathlib import Path

# Get project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Create logs folder
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Log file location
LOG_FILE = LOG_DIR / "etl_pipeline.log"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ],
    force=True
)

logger = logging.getLogger("Banking_ETL")
