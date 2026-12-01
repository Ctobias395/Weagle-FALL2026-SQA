
import json
import time
import os
import inspect

from datetime import datetime, timezone
from functools import wraps

LOG_FILE = "forensics.jsonl"


def create_record(function, args):
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "module": function.__module__,
        "method": function.__name__,
        "process_id": os.getpid(),
        "argument_types": [
            type(arg).__name__ for arg in args
        ],
        "status": "SUCCESS"
    }


def save_record(record, start):
    record["duration_ms"] = round(
        (time.perf_counter() - start) * 1000, 4
    )

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


def forensic_log(function):

    if inspect.isgeneratorfunction(function):

        @wraps(function)
        def generator_wrapper(*args, **kwargs):
            start = time.perf_counter()
            record = create_record(function, args)

            try:
                yield from function(*args, **kwargs)
                record["return_type"] = "generator"

            except GeneratorExit:
                record["status"] = "CLOSED"
                raise

            except Exception as error:
                record["status"] = "ERROR"
                record["error_type"] = type(error).__name__
                raise

            finally:
                save_record(record, start)

        return generator_wrapper

    @wraps(function)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        record = create_record(function, args)

        try:
            result = function(*args, **kwargs)
            record["return_type"] = type(result).__name__
            return result

        except Exception as error:
            record["status"] = "ERROR"
            record["error_type"] = type(error).__name__
            raise

        finally:
            save_record(record, start)

    return wrapper
