import signal
import time
import logging

exit_flag = False

logger = logging.getLogger(__name__)

def handle_exit(signum, frame):
    global exit_flag
    logger.warning(f"Signal {signum} is received, exiting...")
    exit_flag = True

signal.signal(signal.SIGINT, handle_exit)   # Ctrl+C
signal.signal(signal.SIGTERM, handle_exit)  # kill

def wait_exit_signal():
    logger.warning("Program is running. Press Ctrl+C for exit.")
    while not exit_flag:
        time.sleep(1)