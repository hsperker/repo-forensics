#!/usr/bin/env python3
"""Emit deterministic repository evidence as JSON; see --help and references/."""
import argparse
import copy
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.dont_write_bytecode = True  # A repo-local skill must not create untracked .pyc files.

from analysis import aggregate, component_for, sample_indices, selected, social_evidence
from git_evidence import Git

ROOT = Path(__file__).resolve().parents[1]


def string_list(value):
    return isinstance(value, list) and all(isinstance(x, str) and x and '\0' not in x for x in value)


def load_config(path):
    defaults = json.loads((ROOT / 'config' / 'default.json').read_text(encoding='utf-8'))
    config = copy.deepcopy(defaults)
    if path:
        supplied = json.loads(Path(path).read_text(encoding='utf-8'))
        if not isinstance(supplied, dict):
            raise ValueError('configuration must be a JSON object')
        if set(supplied) - set(defaults):
            raise ValueError('unknown configuration keys: ' + ', '.join(sorted(set(supplied) - set(defaults))))
        config.update(supplied)
        if 'social' in supplied:
            if not isinstance(supplied['social'], dict) or set(supplied['social']) - set(defaults['social']):
                raise ValueError('invalid social configuration')
            config['social'] = dict(defaults['social'], **supplied['social'])
    for name in ('include', 'exclude', 'trend_paths'):
        if not string_list(config[name]):
            raise ValueError(name + ' must be a list of nonempty strings')
    minimums = {'coupling_max_files': 2, 'coupling_min_shared': 1, 'tab_width': 1,
                'trend_max_samples': 2, 'max_blob_bytes': 1, 'max_commits': 1, 'max_files': 1}
    for name, minimum in minimums.items():
        if type(config[name]) is not int or config[name] < minimum:
            raise ValueError(f'{name} must be an integer >= {minimum}')
    degree = config['coupling_min_degree']
    if type(degree) not in (int, float) or not 0 <= degree <= 1:
        raise ValueError('coupling_min_degree must be a number in [0,1]')
    components = config['components']
    if not isinstance(components, list):
        raise ValueError('components must be a list')
    names = set()
    for c in components:
        if not isinstance(c, dict) or set(c) != {'name', 'patterns'}:
            raise ValueError('component must contain name and patterns')
        if not isinstance(c['name'], str) or not c['name'] or c['name'] == '__unmapped__' or c['name'] in names:
            raise ValueError('component names must be nonempty, unique, and not __unmapped__')
        if not string_list(c['patterns']) or not c['patterns']:
            raise ValueError('component patterns must be a nonempty list')
        names.add(c['name'])
    for path in config['trend_paths']:
        if path.startswith('/') or '..' in path.split('/') or not selected(path, config):
            raise ValueError('trend_paths must be included repository-relative paths')
    options = config['social']
    if type(options['enabled']) is not bool or not string_list(options['exclude_authors']):
        raise ValueError('invalid social enabled/exclude_authors types')
    aliases = options['aliases']
    if not isinstance(aliases, dict) or not all(isinstance(k, str) and isinstance(v, str) and k and v
                                               and '\0' not in k + v for k, v in aliases.items()):
        raise ValueError('aliases must map nonempty author emails to canonical emails')
    if any(v in aliases and aliases[v] != v for v in aliases.values()):
        raise ValueError('alias chains/cycles are unsupported; map each alias directly to one canonical email')
    return config


def day(value):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError('dates must be explicit YYYY-MM-DD values in UTC')
    return int(datetime.strptime(value, '%Y-%m-%d').replace(tzinfo=timezone.utc).timestamp())


def assess(args):
    config = load_config(args.config)
    start, end = day(args.since), day(args.until)
    if start >= end:
        raise ValueError('since must precede until (the end is exclusive)')
    git = Git(args.repo)
    sha = git.revision(args.revision)
    git.env['GIT_ATTR_SOURCE'] = sha  # Never consult dirty .gitattributes.
    commits, merges = git.history(sha, start, end, config['social']['enabled'], config['max_commits'])
    tree = git.tree(sha)
    if len(tree) > config['max_files']:
        raise ValueError('snapshot exceeds max_files; raise the explicit cap')
    historical = {p for c in commits for p in c['changes']}
    paths = sorted(p for p in set(tree) | historical if selected(p, config))
    if len(paths) > config['max_files']:
        raise ValueError('selected historical paths exceed max_files; narrow the window or raise the cap')
    for path in paths:
        component_for(path, config['components'])
    snapshots = {p: git.snapshot(tree.get(p), config) for p in paths}
    files, pairs, components, broad = aggregate(commits, snapshots, config)
    trends = []
    for path in sorted(set(config['trend_paths'])):
        if path not in paths:
            raise ValueError(f'trend path not found in snapshot or selected history: {path!r}')
        changes = [c for c in commits if path in c['changes']]
        samples = []
        for i in sample_indices(len(changes), config['trend_max_samples']):
            c = changes[i]
            snap = git.snapshot(git.tree(c['sha'], path).get(path), config)
            samples.append({'commit': c['sha'], 'committer_date_utc': datetime.fromtimestamp(
                c['timestamp'], timezone.utc).isoformat(), **snap})
        trends.append({'path': path, 'available_change_snapshots': len(changes),
                       'sampling': 'evenly_by_ancestry_index_including_endpoints',
                       'samples': samples, 'pinned_snapshot': {'commit': sha, **snapshots[path]}})
    config_text = json.dumps(config, sort_keys=True, separators=(',', ':'))
    public_config = copy.deepcopy(config)
    public_config['social'] = {'enabled': config['social']['enabled'],
                               'alias_entries': len(config['social']['aliases']),
                               'exclude_author_patterns': len(config['social']['exclude_authors'])}
    shallow = git.run('rev-parse', '--is-shallow-repository').strip() == b'true'
    limitations = [
        'Commit counts measure recorded change sets, not effort, time, defects, or risk probabilities.',
        'Squash, rebases, commit granularity and omitted merges can distort activity and co-change.',
        'Paths are not stitched across renames/moves; rename adds/deletes can create spurious co-change.',
        'Nonblank lines include comments; indentation is a shape proxy, not cognitive complexity or Code Health.',
        'Same-commit coupling omits cross-commit, cross-repository and ticket-level relationships.',
        'Conditional co-change rates express association, not temporal order or causal direction.',
        'Default exclusions are path heuristics; verify generated, vendored, test, configuration and documentation scope.',
        'Snapshot is the pinned revision; it is not necessarily the state at window end. Dirty worktree is ignored.',
        'No defect, delivery, business-cost or staff-availability data was joined.',
    ]
    if shallow:
        limitations.append('Shallow history: boundary commits may appear as roots and inflate changes; evidence is incomplete.')
    if len(commits) < 30:
        limitations.append('Fewer than 30 non-merge commits: sparse evidence; 30 is a disclosure heuristic, not a statistical validity threshold.')
    if config['social']['enabled']:
        limitations.append('Social output is author-field commit attribution only; no coauthors, reviews, pairing, availability or knowledge measurement. Pseudonyms are not anonymity.')
    return {'schema_version': 1,
            'metadata': {'tool_version': '1.0.1', 'revision': sha,
                         'git_version': git.version,
                         'git_diff_context_sha256': git.diff_context_fingerprint(),
                         'window': {'since_inclusive_utc': args.since, 'until_exclusive_utc': args.until,
                                    'timestamp': 'committer'},
                         'merge_policy': 'exclude_merge_commits_include_reachable_nonmerges',
                         'rename_policy': 'separate_paths', 'shallow': shallow,
                         'attribute_source_revision': sha,
                         'config_sha256': hashlib.sha256(config_text.encode()).hexdigest(),
                         'effective_config': public_config},
            'coverage': {'included_commits': len(commits), 'merge_commits_omitted': merges,
                         'snapshot_entries': len(tree), 'selected_paths': len(paths),
                         'excluded_snapshot_paths': len(set(tree) - set(paths)),
                         'historical_only_paths': sum(p not in tree for p in paths),
                         'broad_commits_omitted_from_coupling': broad,
                         'coupling_eligible_commits': len(commits) - broad,
                         'snapshot_states': dict(sorted(Counter(
                             s['state'] for s in snapshots.values()).items()))},
            'files': files, 'coupling': pairs, 'components': components,
            'trends': trends, 'social': social_evidence(commits, config),
            'limitations': limitations}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, help='local repository or worktree; no source code is executed')
    parser.add_argument('--revision', default='HEAD', help='single reachable commit/ref, resolved to SHA')
    parser.add_argument('--since', required=True, help='inclusive YYYY-MM-DD at 00:00 UTC (committer date)')
    parser.add_argument('--until', required=True, help='exclusive YYYY-MM-DD at 00:00 UTC (committer date)')
    parser.add_argument('--config', help='JSON overrides; see config/default.json')
    args = parser.parse_args()
    try:
        result = assess(args)
        print(json.dumps(result, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False))
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        print('assessment error: ' + str(error), file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
