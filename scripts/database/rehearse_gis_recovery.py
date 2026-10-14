"""Fixed-target GIS recovery: preflight, full rollback rehearsal, apply, verify.

Only the isolated rehearsal database is writable. Source geometries and row keys
remain in memory; persisted evidence contains catalog metadata and aggregates.
"""
import argparse
import ast
import hashlib
import json
import re
import traceback
from datetime import datetime, timezone
from pathlib import Path

from decouple import RepositoryEnv
from sqlalchemy import URL, create_engine, text

ROOT = Path(__file__).resolve().parents[2]
TARGET = 'gis_rehearsal_20261008'
AUDIT = ROOT / 'artifacts/mereni/gis_recovery_comparison_2026_10_08_110947.json'
SCHEMAS = {'dashboard', 'dbo', 'evidence', 'monitoring', 'mssql', 'qgis', 'revize', 'web_search'}
CONTEXT = {}

def qi(value):
    return '"' + value.replace('"', '""') + '"'

def ref(schema, name):
    return qi(schema) + '.' + qi(name)

def require(condition, code):
    if not condition:
        raise RuntimeError(code)

def report(stage, **values):
    print(json.dumps({'stage': stage, **values}, ensure_ascii=True), flush=True)

def catalog(conn):
    tree = ast.parse((ROOT / 'artifacts/mereni/gis_recovery_baseline_2026_10_07.py').read_text(encoding='utf-8'))
    assignment = next(n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'queries' for t in n.targets))
    queries = eval(compile(ast.Expression(assignment.value), '<catalog-selects>', 'eval'), {'user_ns': "n.nspname NOT LIKE 'pg_%' AND n.nspname<>'information_schema'"})
    result = {}
    for key in ('relations', 'columns', 'constraints', 'indexes', 'triggers', 'views', 'view_dependencies', 'sequence_owners'):
        result[key] = [dict(r) for r in conn.execute(text(queries[key])).mappings() if r['schema'] in SCHEMAS]
    return result

def trigger_state(conn, row):
    state = {'D': 'DISABLE', 'O': 'ENABLE', 'R': 'ENABLE REPLICA', 'A': 'ENABLE ALWAYS'}[row['enabled']]
    conn.exec_driver_sql('ALTER TABLE ' + ref(row['schema'], row['table']) + ' ' + state + ' TRIGGER ' + qi(row['name']))

def nonspatial(conn, schema, table, geom):
    columns = list(conn.execute(text('SELECT attname FROM pg_attribute WHERE attrelid=to_regclass(:table) AND attnum>0 AND NOT attisdropped AND attname<>:geom ORDER BY attname'), {'table': ref(schema, table), 'geom': geom}).scalars())
    # Exclude geometry before conversion: GeoJSON casts cannot serialize curves.
    query = 'SELECT md5(to_jsonb(t)::text) FROM (SELECT ' + ','.join(qi(name) for name in columns) + ' FROM ' + ref(schema, table) + ') t'
    return sorted(conn.exec_driver_sql(query).scalars())

def spatial(conn, schema, table, geom, pk):
    columns = ','.join(qi(name) for name in pk)
    prefix = columns + ',' if pk else ''
    rows = conn.exec_driver_sql('SELECT ' + prefix + 'ST_AsEWKB(' + qi(geom) + ') FROM ' + ref(schema, table) + (' ORDER BY ' + columns if pk else '')).all()
    return [tuple(row[:-1]) + (None if row[-1] is None else bytes(row[-1]),) for row in rows]

def spatial_stats(conn, schema, table, geom):
    col = qi(geom)
    return dict(conn.exec_driver_sql('SELECT count(*) AS rows,count(' + col + ') AS nonnull,count(*) FILTER(WHERE ST_IsEmpty(' + col + ')) AS empty,count(*) FILTER(WHERE NOT ST_IsValid(' + col + ')) AS invalid FROM ' + ref(schema, table)).mappings().one())

def signature(cat):
    return hashlib.sha256(json.dumps(cat, sort_keys=True, default=str).encode()).hexdigest()

def build_plan(source, target, is_verify):
    old = json.loads(AUDIT.read_text(encoding='utf-8'))
    src = catalog(source)
    dst = catalog(target)
    source_relations = {(r['schema'], r['name']): r for r in src['relations']}
    dst_columns = {(r['schema'], r['table'], r['name']): r for r in dst['columns']}
    source_columns = {(r['schema'], r['table'], r['name']): r for r in src['columns']}
    expected_columns = {(r['schema'], r['table'], r['name']) for r in old['databases']['repair']['steps']['columns'] if r['schema'] in ('evidence', 'qgis') and r['type_name'] == 'geometry' and source_relations.get((r['schema'], r['table']), {}).get('kind') == 'r'}
    columns = [r for r in src['columns'] if (r['schema'], r['table'], r['name']) in expected_columns]
    require(len(columns) == 66 and len({(r['schema'], r['table']) for r in columns}) == 66, 'spatial_inventory_changed')
    pks = {(r['schema'], r['table']): r['columns'] for r in src['constraints'] if r['kind'] == 'p'}
    target_pks = {(r['schema'], r['table']): r['columns'] for r in dst['constraints'] if r['kind'] == 'p'}
    tables = []
    for col in columns:
        CONTEXT.update(stage='table_preflight', schema=col['schema'], table=col['table'])
        identity = (col['schema'], col['table'])
        key = identity + (col['name'],)
        require(not col['not_null'] and not col['has_default'], 'unsupported_spatial_column_attributes')
        require(re.fullmatch(r'geometry\([A-Za-z0-9]+,\d+\)', col['type']) is not None, 'unsupported_geometry_typmod')
        require((key in dst_columns) == is_verify, 'geometry_exists_conflict_or_missing')
        require(any((r['schema'], r['name']) == identity and r['kind'] == 'r' and not r['rls'] for r in dst['relations']), 'target_table_missing_or_rls')
        # Surviving columns must match, including identities and defaults.
        for sk, sc in source_columns.items():
            if sk[:2] != identity or sk == key:
                continue
            dc = dst_columns.get(sk)
            require(dc is not None, 'nonspatial_column_missing')
            require(all(sc[k] == dc[k] for k in ('type', 'not_null', 'identity', 'generated', 'default_fingerprint')), 'nonspatial_column_changed')
        require({k for k in dst_columns if k[:2] == identity and k != key} == {k for k in source_columns if k[:2] == identity and k != key}, 'nonspatial_column_inventory_changed')
        pk = pks.get(identity, [])
        require(target_pks.get(identity, []) == pk, 'primary_key_changed')
        before = nonspatial(target, *identity, col['name'])
        require(before == nonspatial(source, *identity, col['name']), 'nonspatial_data_conflict')
        values = spatial(source, *identity, col['name'], pk)
        require(pk or not values, 'nonempty_table_without_pk')
        CONTEXT['stage'] = 'source_geometry_statistics'
        stats = spatial_stats(source, *identity, col['name'])
        tables.append({'column': col, 'pk': pk, 'values': values, 'before': before, 'stats': stats})
    objects = {}
    for category, keys in (('indexes', ('schema', 'table', 'name')), ('triggers', ('schema', 'table', 'name')), ('views', ('schema', 'name'))):
        CONTEXT.update(stage='object_preflight', category=category)
        planned = old['comparison'][category]['repair_only']
        identities = {tuple(r[k] for k in keys) for r in planned}
        found = {tuple(r[k] for k in keys): r for r in src[category]}
        existing = {tuple(r[k] for k in keys): r for r in dst[category]}
        require(identities <= found.keys(), 'source_object_inventory_changed')
        require(all((ident in existing) == is_verify for ident in identities), 'restoration_object_exists_conflict_or_missing')
        objects[category] = [found[key] for key in sorted(identities)]
    require([len(objects[k]) for k in ('indexes', 'triggers', 'views')] == [9, 4, 20], 'object_count_changed')
    definitions = {'indexes': {}, 'triggers': {}, 'views': {}}
    for row in objects['indexes']:
        definitions['indexes'][(row['schema'], row['name'])] = source.execute(text('SELECT pg_get_indexdef(to_regclass(:name))'), {'name': ref(row['schema'], row['name'])}).scalar_one()
    for row in objects['triggers']:
        definitions['triggers'][(row['schema'], row['table'], row['name'])] = source.execute(text('SELECT pg_get_triggerdef(oid) FROM pg_trigger WHERE tgrelid=to_regclass(:table) AND tgname=:name'), {'table': ref(row['schema'], row['table']), 'name': row['name']}).scalar_one()
    pending = {(r['schema'], r['name']): r for r in objects['views']}
    ordered = []
    while pending:
        ready = [identity for identity in pending if not any((d['schema'], d['name']) == identity and (d['target_schema'], d['target_name']) in pending for d in src['view_dependencies'])]
        require(bool(ready), 'cyclic_view_dependency')
        for identity in sorted(ready):
            row = pending.pop(identity)
            opts = source.execute(text('SELECT reloptions FROM pg_class WHERE oid=to_regclass(:name)'), {'name': ref(*identity)}).scalar_one()
            require(not opts, 'view_options_require_review')
            definition = source.execute(text('SELECT pg_get_viewdef(to_regclass(:name))'), {'name': ref(*identity)}).scalar_one()
            # PostGIS is deparsed unqualified through source public search_path;
            # target resolution uses postgis. Never replace public globally.
            require(not re.search(r'\bpublic\s*\.', definition, re.I), 'explicit_public_view_dependency_requires_review')
            definitions['views'][identity] = definition
            ordered.append(row)
    objects['views'] = ordered
    function_sql = "SELECT n.nspname AS schema,p.proname AS name,pg_get_function_identity_arguments(p.oid) AS signature,md5(p.prosrc) AS body,p.proconfig FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='evidence' ORDER BY p.proname,signature"
    require(list(source.exec_driver_sql(function_sql).all()) == list(target.exec_driver_sql(function_sql).all()), 'trigger_function_definition_changed')
    return {'tables': tables, 'objects': objects, 'definitions': definitions, 'before_catalog': dst, 'source_catalog': src}

def verify(source, target, plan):
    CONTEXT.update(stage='verification')
    checks = []
    for table in plan['tables']:
        col = table['column']
        identity = (col['schema'], col['table'])
        require(nonspatial(target, *identity, col['name']) == table['before'], 'nonspatial_data_modified')
        require(spatial(target, *identity, col['name'], table['pk']) == table['values'], 'ewkb_or_pk_mismatch')
        require(spatial_stats(target, *identity, col['name']) == table['stats'], 'geometry_statistics_mismatch')
        checks.append({'schema': identity[0], 'table': identity[1], 'column': col['name'], 'type': col['type'], **table['stats'], 'ewkb_exact': True, 'nonspatial_unchanged': True})
    cat = catalog(target)
    target_columns = {(r['schema'], r['table'], r['name']): r for r in cat['columns']}
    for table in plan['tables']:
        c = table['column']
        actual = target_columns[(c['schema'], c['table'], c['name'])]
        require(all(actual[k] == c[k] for k in ('type', 'not_null', 'has_default')), 'geometry_column_definition_mismatch')
    for category, keys in (('indexes', ('schema', 'table', 'name')), ('triggers', ('schema', 'table', 'name')), ('views', ('schema', 'name'))):
        actual = {tuple(r[k] for k in keys): r for r in cat[category]}
        for row in plan['objects'][category]:
            ident = tuple(row[k] for k in keys)
            require(actual.get(ident) == row, 'restored_object_definition_mismatch:' + category)
        # Existing objects, especially trigger enabled states and FKs, survive.
        for row in plan['before_catalog'][category]:
            require(actual.get(tuple(row[k] for k in keys)) == row, 'existing_object_changed:' + category)
    require(cat['constraints'] == plan['before_catalog']['constraints'], 'existing_constraints_changed')
    require(cat['sequence_owners'] == plan['before_catalog']['sequence_owners'], 'sequence_ownership_changed')
    require(all(row['valid'] for row in cat['indexes']), 'invalid_index')
    views = []
    for row in plan['objects']['views']:
        CONTEXT.update(stage='view_read', schema=row['schema'], view=row['name'])
        count = target.exec_driver_sql('SELECT count(*) FROM ' + ref(row['schema'], row['name'])).scalar_one()
        views.append({'schema': row['schema'], 'view': row['name'], 'read_ok': True, 'rows': count})
    maps = [dict(r) for r in target.execute(text('SELECT source_schema,source_table,to_regclass(format(\'%I.%I\',source_schema,source_table)) IS NOT NULL AS exists FROM dashboard."Map_Layers" GROUP BY source_schema,source_table ORDER BY source_schema,source_table')).mappings()]
    require(len(maps) == 29 and all(r['exists'] for r in maps), 'map_source_missing')
    return {'tables': checks, 'views': views, 'map_sources': maps, 'all_geometry_exact': True, 'all_nonspatial_unchanged': True, 'existing_triggers_constraints_indexes_preserved': True}

def migrate(target, plan):
    CONTEXT.update(stage='migration')
    affected = {(t['column']['schema'], t['column']['table']) for t in plan['tables']}
    target.exec_driver_sql('LOCK TABLE ' + ','.join(ref(*identity) for identity in sorted(affected)) + ' IN ACCESS EXCLUSIVE MODE')
    triggers = [r for r in plan['before_catalog']['triggers'] if (r['schema'], r['table']) in affected]
    for row in triggers:
        target.exec_driver_sql('ALTER TABLE ' + ref(row['schema'], row['table']) + ' DISABLE TRIGGER ' + qi(row['name']))
    for table in plan['tables']:
        col = table['column']
        qualified = ref(col['schema'], col['table'])
        target.exec_driver_sql('ALTER TABLE ' + qualified + ' ADD COLUMN ' + qi(col['name']) + ' postgis.' + col['type'])
        if table['values']:
            predicate = ' AND '.join(qi(name) + '=:k' + str(i) for i, name in enumerate(table['pk']))
            statement = text('UPDATE ' + qualified + ' SET ' + qi(col['name']) + '=postgis.ST_GeomFromEWKB(:geom) WHERE ' + predicate)
            values = [{**{'k' + str(i): value for i, value in enumerate(row[:-1])}, 'geom': row[-1]} for row in table['values']]
            changed = target.execute(statement, values).rowcount
            require(changed == len(values), 'update_row_count_mismatch')
    for row in triggers:
        trigger_state(target, row)
    for statement in plan['definitions']['indexes'].values():
        target.exec_driver_sql(statement, execution_options={'no_parameters': True})
    for row in plan['objects']['triggers']:
        target.exec_driver_sql(plan['definitions']['triggers'][(row['schema'], row['table'], row['name'])], execution_options={'no_parameters': True})
        trigger_state(target, row)
    for row in plan['objects']['views']:
        identity = (row['schema'], row['name'])
        target.exec_driver_sql('CREATE VIEW ' + ref(*identity) + ' AS ' + plan['definitions']['views'][identity], execution_options={'no_parameters': True})

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('preflight', 'rollback', 'apply', 'verify'))
    args = parser.parse_args()
    env = RepositoryEnv(str(ROOT / '.env'))
    require(TARGET not in (env['PGDATABASE'], env['PGREPAIRDB']), 'target_conflicts_with_source')
    def engine(database):
        return create_engine(URL.create('postgresql+psycopg2', username=env['USER'], password=env['PASSWORD'], host=env['HOST'], port=int(env['PGPORT']), database=database), connect_args={'connect_timeout': 5}, echo=False, hide_parameters=True)
    engines = [engine(env['PGREPAIRDB']), engine(TARGET)]
    outcome = {'target': TARGET, 'action': args.action, 'started_at': datetime.now(timezone.utc).isoformat()}
    try:
        with engines[0].connect() as source, engines[1].connect() as target:
            source.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
            target.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ' + (' READ ONLY' if args.action in ('preflight', 'verify') else ''))
            for conn, name, extension_schema in ((source, env['PGREPAIRDB'], 'public'), (target, TARGET, 'postgis')):
                require(conn.exec_driver_sql('SELECT current_database()').scalar_one() == name, 'database_identity_mismatch')
                conn.exec_driver_sql("SET LOCAL statement_timeout='60s'")
                conn.exec_driver_sql("SET LOCAL lock_timeout='5s'")
                conn.exec_driver_sql('SET LOCAL search_path=pg_catalog,' + qi(extension_schema))
                extensions = dict(conn.exec_driver_sql('SELECT e.extname,n.nspname FROM pg_extension e JOIN pg_namespace n ON n.oid=e.extnamespace').all())
                require(extensions.get('postgis') == extension_schema, 'postgis_namespace_mismatch')
                if conn is target:
                    require(extensions.get('ogr_fdw') == 'mssql', 'ogr_fdw_bootstrap_missing')
            plan = build_plan(source, target, args.action == 'verify')
            outcome['planned'] = {'columns': len(plan['tables']), **{k: len(v) for k, v in plan['objects'].items()}}
            outcome['tables'] = [{'schema': t['column']['schema'], 'table': t['column']['table'], 'column': t['column']['name'], 'type': t['column']['type'], **t['stats']} for t in plan['tables']]
            report('preflight_passed', **outcome['planned'])
            if args.action == 'preflight':
                target.rollback()
            elif args.action == 'verify':
                outcome['verification'] = verify(source, target, plan)
                target.rollback()
            else:
                migrate(target, plan)
                outcome['verification'] = verify(source, target, plan)
                report('migration_verified_in_transaction', action=args.action)
                if args.action == 'rollback':
                    target.rollback()
                    target.exec_driver_sql('SET TRANSACTION READ ONLY')
                    target.exec_driver_sql('SET LOCAL search_path=pg_catalog,postgis')
                    require(signature(catalog(target)) == signature(plan['before_catalog']), 'rollback_catalog_mismatch')
                    for t in plan['tables']:
                        c = t['column']
                        require(nonspatial(target, c['schema'], c['table'], c['name']) == t['before'], 'rollback_data_mismatch')
                    outcome['rollback_verified'] = True
                    target.rollback()
                else:
                    target.commit()
                    outcome['committed'] = True
            source.rollback()
        outcome['completed_at'] = datetime.now(timezone.utc).isoformat()
        output = ROOT / 'artifacts/mereni' / ('gis_rehearsal_recovery_' + args.action + '_' + datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S') + '.json')
        output.write_text(json.dumps(outcome, ensure_ascii=False, indent=2, default=str) + '\n', encoding='utf-8')
        report('completed', action=args.action, artifact=str(output.relative_to(ROOT)), committed=outcome.get('committed', False), rollback_verified=outcome.get('rollback_verified', False))
    finally:
        for item in engines:
            item.dispose()

if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        code = str(exc) if isinstance(exc, RuntimeError) else 'details_suppressed'
        original = getattr(exc, 'orig', None)
        report('failed_transaction_rolled_back_unless_already_committed', error_type=type(exc).__name__, code=code, sqlstate=getattr(original, 'pgcode', None), context=CONTEXT, locations=[{'function': frame.name, 'line': frame.lineno} for frame in traceback.extract_tb(exc.__traceback__) if Path(frame.filename).name == Path(__file__).name])
        raise SystemExit(1)
