import signal
import time

exit_flag = False

def handle_exit(signum, frame):
    global exit_flag
    print(f"Signal {signum} is received, exiting...")
    exit_flag = True

signal.signal(signal.SIGINT, handle_exit)   # Ctrl+C
signal.signal(signal.SIGTERM, handle_exit)  # kill

def wait_exit_signal():
    print("Program is running. Press Ctrl+C for exit.")
    while not exit_flag:
        time.sleep(1)