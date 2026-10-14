"""File-only reference preview and guarded SQL candidates; never connects to DB."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from moduly.mereni.vodomery.reference_plan import (
    Reference, ReferenceError, RemovalApproval, SOURCE, State,
    migration_candidates, plan_snapshot,
)


def read_input(path: Path) -> dict:
    path = path.resolve()
    if any(part.lower().startswith('.env') for part in path.parts) or path.suffix != '.json':
        raise ReferenceError('json_input_required_no_env')
    if path.stat().st_size > 2_000_000:
        raise ReferenceError('input_too_large')
    result = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(result, dict):
        raise ReferenceError('json_object_required')
    return result


def output_path(path: Path) -> Path:
    path = path.resolve()
    if not path.is_relative_to((ROOT / 'artifacts').resolve()) or path.exists():
        raise ReferenceError('new_artifact_path_required')
    return path


def preview(payload: dict, *, baseline: str | None = None) -> dict:
    state_data = payload.get('state', {})
    refs = tuple(Reference(row['identifikace'], datetime.fromisoformat(row['first_seen_at']),
                           datetime.fromisoformat(row['last_seen_at']) if row['last_seen_at'] else None,
                           row['source_present']) for row in state_data.get('references', []))
    state = State(state_data.get('revision', 0), refs,
                  datetime.fromisoformat(state_data['last_success_at'])
                  if state_data.get('last_success_at') else None)
    raw_approval = payload.get('removal_approval')
    approval = RemovalApproval(**raw_approval) if raw_approval is not None else None
    decision = plan_snapshot(state, payload.get('keys'), source=payload.get('source_name', ''),
                             read_complete=payload.get('read_complete', False),
                             accepted_at=datetime.fromisoformat(payload['accepted_at']),
                             initial_baseline_hash=baseline, approval=approval)
    return decision.summary()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--initial-baseline-sha256')
    parser.add_argument('--sql-dir', type=Path)
    args = parser.parse_args(argv)
    try:
        out = output_path(args.output)
        if out.suffix != '.json':
            raise ReferenceError('json_output_required')
        sql_dir = output_path(args.sql_dir) if args.sql_dir else None
        report = preview(read_input(args.input), baseline=args.initial_baseline_sha256)
        sql = migration_candidates() if sql_dir else {}
        out.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive create prevents overwriting an artifact even after path preflight.
        with out.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, ensure_ascii=True, indent=2)
            stream.write('\n')
        if sql_dir:
            sql_dir.mkdir(parents=True, exist_ok=False)
            for name, content in sql.items():
                with (sql_dir / name).open('x', encoding='utf-8') as stream:
                    stream.write(content)
        print(json.dumps(report))
        return 0 if report['status'] == 'accepted' else 2
    except ReferenceError as exc:
        print(json.dumps({'mode': 'dry_run', 'error_code': str(exc), 'database_changed': False}))
        return 2
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        print(json.dumps({'mode': 'dry_run', 'error_code': 'invalid_input_or_output',
                          'database_changed': False}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
