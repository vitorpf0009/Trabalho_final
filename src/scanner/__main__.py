"""CLI: python -m scanner <skill> [--json]"""

import argparse
import sys

from .analyze import analyze
from .report import to_json, to_text


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="scanner",
        description="Analisa uma skill antes da instalação e emite um parecer de risco.",
    )
    parser.add_argument("path", help="Pasta da skill ou arquivo .zip")
    parser.add_argument("--json", action="store_true", help="Saída em JSON (schema do parecer)")
    parser.add_argument("--dynamic", action="store_true",
                        help="Roda os scripts em sandbox sem rede (bwrap + strace)")
    args = parser.parse_args(argv)

    try:
        report = analyze(args.path, dynamic=args.dynamic)
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2

    print(to_json(report) if args.json else to_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
