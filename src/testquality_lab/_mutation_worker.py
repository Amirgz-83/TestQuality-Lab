"""Private subprocess protocol for trusted benchmark source only."""
from __future__ import annotations

import contextlib
import json
import os
import sys

ENTRY_POINTS = {"validator": "validate_registration", "pricing": "calculate_total", "intervals": "overlap_days"}


def main() -> None:
    request = json.load(sys.stdin)
    # Keep the result protocol separate from target output.
    with open(os.devnull, "w", encoding="utf-8") as sink:
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            namespace = {"__name__": "_tql_target"}
            exec(compile(request["source"], request["module"] + ".py", "exec"), namespace)
            target = namespace[ENTRY_POINTS[request["module"]]]
            if not callable(target):
                raise TypeError("Target entry point is not callable")
            outcomes = []
            for args in request["args"]:
                try:
                    value = target(*args)
                except Exception as exc:
                    cls = type(exc)
                    name = cls.__name__ if cls.__module__ == "builtins" else cls.__module__ + "." + cls.__qualname__
                    outcomes.append({"kind": "exception", "type": name})
                else:
                    if type(value) in (bool, int):
                        outcomes.append({"kind": "return", "value": value})
                    else:
                        outcomes.append({"kind": "unsupported_return", "type": type(value).__name__})
    print(json.dumps({"outcomes": outcomes}, allow_nan=False))


if __name__ == "__main__":
    main()
