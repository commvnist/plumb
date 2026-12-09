"""Usage: python -m orders.cli ORDER.json [--code CODE]

ORDER.json holds a list of {"sku", "unit_price", "qty"} objects.
"""
import argparse
import json
import sys

from orders.receipt import format_receipt, parse_lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="orders")
    parser.add_argument("order")
    parser.add_argument("--code")
    args = parser.parse_args(argv)
    with open(args.order, encoding="utf-8") as f:
        lines = parse_lines(json.load(f))
    print(format_receipt(lines, args.code))
    return 0


if __name__ == "__main__":
    sys.exit(main())
