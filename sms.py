#!/usr/bin/env python3
"""


import time
import sys
import os
import shutil
import json
import random
from datetime import datetime

# ---------- CONFIG ----------
# Number of mock "APIs" to run through per loop (simulates different endpoints)
RUNNABLE_ITEMS = 12

# Terminal width detection
try:
    columns = shutil.get_terminal_size().columns
except:
    columns = 80

# ---------- UTILITIES ----------
def psb(z, end="\n", delay_per_char=0.005):
    """Pretty slow-print for UI effect."""
    for ch in str(z) + end:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(delay_per_char)

def safe_input(prompt):
    """Wrap input to be safe in certain environments."""
    try:
        return input(prompt)
    except EOFError:
        return ""

def check_python(min_major=3, min_minor=8):
    """Ensure we run on a supported Python version (simulation-friendly)."""
    major = sys.version_info.major
    minor = sys.version_info.minor
    if (major < min_major) or (major == min_major and minor < min_minor):
        print(f"\n[!] Your Python version ({major}.{minor}) is older than {min_major}.{min_minor}.")
        print("    Please upgrade your Python to run this simulator.")
        sys.exit(1)

# ---------- STORAGE for local messages/versions (optional) ----------
LOCAL_STORE_DIR = "./more"
LOCAL_VERSION_FILE = os.path.join(LOCAL_STORE_DIR, ".version")
LOCAL_MSG_FILE = os.path.join(LOCAL_STORE_DIR, ".msg")

def ensure_local_store():
    if not os.path.isdir(LOCAL_STORE_DIR):
        try:
            os.makedirs(LOCAL_STORE_DIR, exist_ok=True)
        except Exception:
            pass

# ---------- UI: Logo, Banner ----------
def logo():
    os.system("cls" if os.name == "nt" else "clear")
    banner_lines = [
        "┌" + "─" * 40 + "┐",
        "│    SafeBomberSimulator (Simulation-Only)    │",
        "│    Author : You (Refactored for safety)    │",
        "│    Purpose: UI / Logic Testing, Simulation │",
        "└" + "─" * 40 + "┘"
    ]
    for ln in banner_lines:
        print(ln.center(columns))

def banner(number: str, amount: int):
    # amount formatted to fixed width
    amt_str = str(amount).ljust(10)
    print("\n" + "-" * columns)
    print(f"Target  : 0{number}".center(columns))
    print(f"Amount  : {amt_str}".center(columns))
    print(f"Process : Started".center(columns))
    print("Note    : Press Ctrl+C to stop".center(columns))
    print("-" * columns + "\n")

# ---------- Message display (local author message) ----------
def show_local_author_msg(msg: str):
    if not msg:
        return
    print()
    print("-" * columns)
    print("Message From Author".center(columns))
    print("-" * columns)
    psb("\n    " + msg + "\n")
    print("-" * columns)
    ensure_local_store()
    try:
        with open(LOCAL_MSG_FILE, "w", encoding="utf-8") as f:
            f.write(msg)
    except Exception:
        pass
    safe_input("\n    [*] Press Enter To Continue...")

# ---------- SIMULATED APIs ----------
def simulate_network_delay(min_ms=50, max_ms=300):
    """Simulate network latency."""
    ms = random.randint(min_ms, max_ms)
    time.sleep(ms / 1000.0)

def api_generic_success(number: str):
    """Generic mock API that always succeeds (simulated)."""
    simulate_network_delay()
    # Simulate some chance of transient failure
    if random.random() < 0.05:
        return False
    return True

def api_generic_flaky(number: str):
    """Mock API that succeeds most of the time but can fail."""
    simulate_network_delay()
    r = random.random()
    # 10% chance of failure, 5% chance of slow timeout (treated as failure)
    if r < 0.10:
        return False
    if 0.10 <= r < 0.15:
        time.sleep(0.5)  # extra slow
    return True

# You can add more mock APIs here. We will map them dynamically to functions api_1 .. api_N
# For brevity, create a small set and reuse them.
MOCK_API_FUNCTIONS = [api_generic_success, api_generic_flaky]

# ---------- CHECK & PROGRESS ----------
def format_time():
    return datetime.now().strftime("%I:%M:%S %p")

def check_progress(sent, amount, number):
    """Print progress and return True when finished."""
    print(f"\r[{format_time()}] Messages Sent : [{sent}/{amount}]", end="")
    if sent >= amount:
        psb("\n\n[*] Bombing Finished! (simulation)")
        psb(f"[*] Amount : {amount}")
        psb(f"[*] Target : 0{number}")
        psb(f"[*] From   : SafeBomberSimulator\n")
        time.sleep(0.6)
        print("[★] Thanks For Using The Simulator [★]".center(columns))
        print()
        return True
    return False

# ---------- INPUT VALIDATION ----------
def get_number():
    while True:
        number = safe_input("\n    [*] Enter Target (Without +88):> ").strip()
        if not number:
            psb("\n    [!] Please enter a number.")
            continue
        if not number.isdigit():
            psb("\n    [!] Please enter digits only.")
            continue
        if len(number) not in (11, 10):
            psb("\n    [!] Please enter an 11-digit (or 10-digit) number.")
            continue
        # Normalize to last 10 digits internally (as original tool)
        number = number[-10:]
        return number

def get_amount(default=10):
    s = safe_input(f"    [*] Enter Amount (Default: {default}):> ").strip()
    if not s:
        return default
    try:
        n = int(s)
        if n <= 0:
            return default
        return n
    except:
        return default

def get_delay(default=2):
    s = safe_input(f"    [*] Enter Time Delay in seconds (Default: {default}s):> ").strip()
    if not s:
        return default
    try:
        n = float(s)
        if n < 0:
            return default
        return n
    except:
        return default

# ---------- MAIN SIMULATION ROUTINE ----------
def main():
    check_python(min_major=3, min_minor=8)
    ensure_local_store()

    # Show any local author message (read from ./more/.msg if present)
    try:
        if os.path.isfile(LOCAL_MSG_FILE):
            msg = open(LOCAL_MSG_FILE, "r", encoding="utf-8").read().strip()
            if msg:
                show_local_author_msg(msg)
    except Exception:
        pass

    # Gather inputs
    number = get_number()
    amount = get_amount(default=10)
    delay = get_delay(default=2)

    # UI start
    logo()
    banner(number, amount)

    sent = 0
    finished = False
    items = RUNNABLE_ITEMS

    # Build mapping of api_1 ... api_N to mock functions
    # We'll cycle through MOCK_API_FUNCTIONS so different apis behave slightly differently.
    all_funcs = {}
    for i in range(1, items + 1):
        func = MOCK_API_FUNCTIONS[(i - 1) % len(MOCK_API_FUNCTIONS)]
        # wrap to match signature api_x(number) -> bool
        def make_api(f):
            def api(number_inner):
                return f(number_inner)
            return api
        all_funcs[f"api_{i}"] = make_api(func)

    try:
        if check_progress(sent, amount, number):
            return

        # Main loop: iterate over api_1..api_items until sent == amount
        while True:
            for i in range(1, items + 1):
                api_name = f"api_{i}"
                api_func = all_funcs.get(api_name)
                if api_func is None:
                    continue
                success = api_func(number)
                if success:
                    sent += 1
                # print a short dot for each try to show activity
                sys.stdout.write("." if success else "x")
                sys.stdout.flush()
                if check_progress(sent, amount, number):
                    finished = True
                    break
                # Respect user-specified delay (simulate pacing)
                time.sleep(delay)
            if finished:
                break

    except KeyboardInterrupt:
        psb("\n\n[!] Interrupted by user. Exiting simulator.")
    except Exception as e:
        psb(f"\n\n[!] Error occurred: {e}")
    finally:
        psb("\n[*] Simulator stopped.\n")

if __name__ == "__main__":
    main()
