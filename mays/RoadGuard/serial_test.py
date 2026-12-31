"""Run without arguments for preview or specify --port COM5 for hardware."""
import argparse
import csv
from pathlib import Path

from bridge import Local, Board, ACTIONS


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port")
    args = parser.parse_args()
    client = Board(args.port) if args.port else Local()
    print("BOARD" if args.port else "LOCAL PREVIEW")
    try:
        with Path(__file__).with_name("test_observations.csv").open() as f:
            rows = list(csv.reader(f))[1:]
        if not rows:
            raise ValueError("Missing fixtures")
        for row in rows:
            action, q, us = client.predict(row[1:21])
            error = max(abs(a-float(b)) for a,b in zip(q,row[22:26]))
            if action != int(row[21]) or error > 0.002:
                raise RuntimeError(f"Mismatch: {row[0]} {action} {q}")
            print(row[0], ACTIONS[action], "max_error", round(error,6),
                  "" if us is None else f"{us} us")
        print("PASS",len(rows))
    finally:
        if args.port:
            client.close()


if __name__ == "__main__":
    main()
