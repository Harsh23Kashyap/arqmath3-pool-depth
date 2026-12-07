"""Run one command and keep a gzip receipt (command, exit code, seconds, stdout, stderr, input hashes).

Usage: python3 scripts/receipt.py <receipt.json.gz> [--input path ...] -- <command ...>
"""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt.integrity import run_with_receipt  # noqa: E402


def main():
    argv = sys.argv[1:]
    split = argv.index("--")
    head, cmd = argv[:split], argv[split + 1:]
    receipt_path, inputs = head[0], []
    i = 1
    while i < len(head):
        if head[i] == "--input":
            inputs.append(head[i + 1])
            i += 2
        else:
            raise SystemExit(f"unknown argument {head[i]}")
    rec = run_with_receipt(cmd, receipt_path, timeout=3600, inputs=inputs)
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"])
    sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)


if __name__ == "__main__":
    main()
