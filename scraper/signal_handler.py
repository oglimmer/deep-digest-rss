import sys
import signal
import requests
import config
from loguru import logger

# Global variable for tracking the feed item being processed
last_item_in_process = None

def set_status():
    """Resets the processing status of the current feed item."""
    global last_item_in_process
    if last_item_in_process:
        try:
            requests.patch(
                f"{config.URL}/api/v1/feed-item-to-process/{last_item_in_process}",
                json={"processState": "NEW"},
                headers=config.AUTH_HEADERS,
                auth=config.AUTH_BASIC,
                timeout=10
            )
            logger.info(f"Reset process state for feed item {last_item_in_process}")
        except Exception as e:
            logger.error(f"Error in set_status: {e}")
        last_item_in_process = None


def set_failed():
    """Marks the current feed item as FAILED (blocked site, no point retrying)."""
    global last_item_in_process
    if last_item_in_process:
        try:
            requests.patch(
                f"{config.URL}/api/v1/feed-item-to-process/{last_item_in_process}",
                json={"processState": "FAILED"},
                headers=config.AUTH_HEADERS,
                auth=config.AUTH_BASIC,
                timeout=10
            )
            logger.info(f"Marked feed item {last_item_in_process} as FAILED")
        except Exception as e:
            logger.error(f"Error in set_failed: {e}")
        last_item_in_process = None


def sigint_handler(signum, frame):
    set_status()
    sys.exit(1)


def init():
    signal.signal(signal.SIGINT, sigint_handler)
