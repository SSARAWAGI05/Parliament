"""
General Helper Utilities

Common helper functions used across the debate system.
"""

import time
from datetime import datetime


###############################################################
# TIMESTAMP
###############################################################

def current_timestamp():
    """
    Return a formatted timestamp.
    """

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


###############################################################
# SAFE PRINT
###############################################################

def safe_print(*args):
    """
    Print with timestamp prefix.
    """

    prefix = f"[{current_timestamp()}]"

    print(prefix, *args)


###############################################################
# TEXT TRUNCATION
###############################################################

def truncate(text, max_length=500):
    """
    Truncate text safely.
    """

    if not text:
        return ""

    if len(text) <= max_length:
        return text

    return text[:max_length] + "..."


###############################################################
# CHUNK LIST
###############################################################

def chunk_list(items, size):
    """
    Split a list into chunks.
    """

    if size <= 0:
        return [items]

    chunks = []

    for i in range(0, len(items), size):

        chunks.append(items[i:i + size])

    return chunks


###############################################################
# UNIQUE LIST
###############################################################

def unique_list(items):
    """
    Remove duplicates while preserving order.
    """

    seen = set()

    unique = []

    for item in items:

        if item not in seen:

            seen.add(item)

            unique.append(item)

    return unique


###############################################################
# RETRY FUNCTION
###############################################################

def retry(func, attempts=3, delay=1, *args, **kwargs):
    """
    Retry a function multiple times.
    """

    for attempt in range(attempts):

        try:

            return func(*args, **kwargs)

        except Exception as e:

            if attempt == attempts - 1:
                raise

            time.sleep(delay)


###############################################################
# FLATTEN LIST
###############################################################

def flatten(nested_list):
    """
    Flatten a list of lists.
    """

    flat = []

    for item in nested_list:

        if isinstance(item, list):
            flat.extend(item)

        else:
            flat.append(item)

    return flat


###############################################################
# SIMPLE STATS
###############################################################

def average(numbers):
    """
    Compute average of a list.
    """

    if not numbers:
        return 0

    return sum(numbers) / len(numbers)


###############################################################
# CLAMP VALUE
###############################################################

def clamp(value, min_val, max_val):
    """
    Clamp a value between min and max.
    """

    return max(min_val, min(value, max_val))