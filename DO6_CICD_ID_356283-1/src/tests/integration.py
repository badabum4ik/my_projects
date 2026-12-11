#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path


def main():
    binary = Path(
        sys.argv[1] if len(sys.argv) > 1 else "src/build/DO"
    ).resolve()

    if not binary.is_file():
        print(f"FAIL: binary not found: {binary}")
        print("FAIL: integration tests could not run")
        return 1

    # arguments, exit status, stdout, stderr
    cases = [
        (["health"], 0, "status=ok\n", ""),
        (["version"], 0, "portfolio-demo 1.0\n", ""),
        ([], 1, "", "usage: DO <health|version>\n"),
        (["health", "extra"], 1, "", "usage: DO <health|version>\n"),
        (["unknown"], 1, "", "unknown command\n"),
    ]

    failed = 0

    for args, expected_code, expected_stdout, expected_stderr in cases:
        try:
            result = subprocess.run(
                [str(binary), *args],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            failed += 1
            print(f"FAIL: args={args!r}:{error}")
            continue

        passed = (
            result.returncode == expected_code
            and result.stdout == expected_stdout
            and result.stderr == expected_stderr
        )

        if passed:
            print(f"PASS: args={args!r}")
        else:
            failed += 1
            print(f"FAIL: args={args!r}")
            print(
                f"  expected: code={expected_code}, "
                f"stdout={expected_stdout!r}, stderr={expected_stderr!r}"
            )
            print(
                f"  actual:   code={result.returncode}, "
                f"stdout={result.stdout!r}, "
                f"stderr={result.stderr!r}"
            )

    print(f"\nResult: {len(cases) - failed}/{len(cases)} tests passed")

    if failed:
        print("FAIL: integration tests")
        return 1

    print("PASS: integration tests")
    return 0


if __name__ == "__main__":
    sys.exit(main())