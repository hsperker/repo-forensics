"""Pure calculations. Units and formulas are part of the evidence contract."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from fnmatch import fnmatchcase
from itertools import combinations
import statistics


def matches(path, patterns):
    return any(fnmatchcase(path, pattern) for pattern in patterns)


def selected(path, config):
    return matches(path, config['include']) and not matches(path, config['exclude'])


def shape(data, tab_width):
    if b'\0' in data:
        return {'state': 'binary', 'shape': None}
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError:
        return {'state': 'non_utf8', 'shape': None}
    # This is physical nonblank text including comments, not language-aware LOC.
    indents = []
    for line in text.splitlines():
        if line.strip():
            prefix = line[:len(line) - len(line.lstrip(' \t'))]
            indents.append(prefix.count(' ') / tab_width + prefix.count('\t'))
    return {'state': 'text', 'shape': {
        'nonblank_lines': len(indents),
        'indent_total': round(sum(indents), 6),
        'indent_mean': round(statistics.mean(indents), 6) if indents else 0,
        'indent_max': round(max(indents), 6) if indents else 0,
        'indent_sd_population': round(statistics.pstdev(indents), 6) if indents else 0,
    }}


def sample_indices(length, limit):
    if length <= limit:
        return list(range(length))
    return [i * (length - 1) // (limit - 1) for i in range(limit)]


def component_for(path, components):
    names = [c['name'] for c in components if matches(path, c['patterns'])]
    if len(names) > 1:
        raise ValueError(f'overlapping component mappings for path {path!r}: {names}')
    return names[0] if names else '__unmapped__'


def cochange(events, config):
    """events: (commit SHA, set of entities) from eligible commits only."""
    counts = Counter()
    pairs = Counter()
    evidence = defaultdict(list)
    soc = Counter()
    for sha, entities in events:
        names = sorted(entities)
        counts.update(names)
        for name in names:
            soc[name] += len(names) - 1
        for a, b in combinations(names, 2):
            pairs[a, b] += 1
            evidence[a, b].append(sha)
    rows = []
    for (a, b), shared in sorted(pairs.items()):
        degree = 2 * shared / (counts[a] + counts[b])
        if shared < config['coupling_min_shared'] or degree < config['coupling_min_degree']:
            continue
        rows.append({'a': a, 'b': b, 'shared_commits': shared,
                     'a_commits': counts[a], 'b_commits': counts[b],
                     'degree': round(degree, 6),
                     'b_given_a': round(shared / counts[a], 6),
                     'a_given_b': round(shared / counts[b], 6),
                     'evidence_commits': sorted(evidence[a, b])})
    rows.sort(key=lambda r: (-r['shared_commits'], -r['degree'], r['a'], r['b']))
    return rows, soc


def aggregate(commits, snapshots, config):
    """No inferred defect, cognitive-complexity, or personnel conclusions."""
    rows = {}
    for path, snap in sorted(snapshots.items()):
        rows[path] = {'path': path, 'snapshot_state': snap['state'], 'shape': snap['shape'],
                      'revisions': 0, 'added_lines': 0, 'deleted_lines': 0,
                      'binary_changes': 0, 'monthly_revisions': {}, 'evidence_commits': []}
    events = []
    component_events = []
    component_activity = Counter()
    component_months = defaultdict(Counter)
    broad = 0
    for commit in commits:
        paths = sorted(p for p in commit['changes'] if selected(p, config))
        groups = set(component_for(p, config['components']) for p in paths)
        component_activity.update(groups)
        if len(commit['changes']) > config['coupling_max_files']:
            broad += 1
        else:
            events.append((commit['sha'], set(paths)))
            component_events.append((commit['sha'], groups))
        month = datetime.fromtimestamp(commit['timestamp'], timezone.utc).strftime('%Y-%m')
        for group in groups:
            component_months[group][month] += 1
        for path in paths:
            row = rows[path]
            change = commit['changes'][path]
            row['revisions'] += 1
            row['evidence_commits'].append(commit['sha'])
            row['monthly_revisions'][month] = row['monthly_revisions'].get(month, 0) + 1
            if change['added'] is None:
                row['binary_changes'] += 1
            else:
                row['added_lines'] += change['added']
                row['deleted_lines'] += change['deleted']
    pairs, soc = cochange(events, config)
    comp_pairs, comp_soc = cochange(component_events, config)
    for row in rows.values():
        row['sum_of_coupling'] = soc[row['path']]
        row['component'] = component_for(row['path'], config['components'])
        row['evidence_commits'].sort()
    files = sorted(rows.values(), key=lambda r: (
        -r['revisions'], -(r['shape']['nonblank_lines'] if r['shape'] else -1), r['path']))
    components = {'activity': [
        {'name': name, 'revisions': count, 'sum_of_coupling': comp_soc[name],
         'monthly_revisions': dict(sorted(component_months[name].items()))}
        for name, count in sorted(component_activity.items())], 'coupling': comp_pairs}
    return files, pairs, components, broad


def social_evidence(commits, config):
    options = config['social']
    if not options['enabled']:
        return {'enabled': False}
    # Alias keys and values are exact Git author email values. No fuzzy identity inference.
    aliases = options['aliases']
    excluded = options['exclude_authors']
    distributions = defaultdict(Counter)
    ignored = 0
    people = set()
    for commit in commits:
        raw = commit['author']
        person = aliases.get(raw, raw)
        if matches(raw, excluded) or matches(person, excluded):
            ignored += 1
            continue
        for path in commit['changes']:
            if selected(path, config):
                distributions[path][person] += 1
                people.add(person)
    labels = {p: f'contributor-{n:03d}' for n, p in enumerate(sorted(people), 1)}
    files = []
    for path, counts in sorted(distributions.items()):
        total = sum(counts.values())
        shares = [{'contributor': labels[p], 'commits': count, 'share': round(count / total, 6)}
                  for p, count in sorted(counts.items(), key=lambda x: (-x[1], labels[x[0]]))]
        files.append({'path': path, 'contributors': len(counts), 'author_attributed_commits': total,
                      'shares': shares})
    return {'enabled': True, 'measure': 'author_attributed_commit_share',
            'excluded_bot_commits': ignored, 'files': files,
            'identity_policy': 'run_local_sorted_pseudonyms; not anonymization; no coauthor trailers'}
