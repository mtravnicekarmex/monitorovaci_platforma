from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from moduly.mereni.elektromery.database.elektromery_db_vse import backfill_softlink_tariff_columns


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Backfill SOFTLINK VT/NT/TOTAL columns in "
            'monitoring."Mereni_elektromery_vse". Defaults to dry-run.'
        )
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write the computed backfill values. Without this flag, only a dry-run summary is printed.",
    )
    args = parser.parse_args()

    result = backfill_softlink_tariff_columns(apply=args.apply)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
