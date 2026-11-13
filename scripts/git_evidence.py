"""Read Git objects with explicit commands; never execute repository code."""
import os
import hashlib
import re
from pathlib import Path
import subprocess

from analysis import shape


class Git:
    def __init__(self, path, timeout=30):
        self.path = Path(path).resolve()
        self.timeout = timeout
        self.env = dict(os.environ)
        for key in list(self.env):
            if key.startswith('GIT_'):
                del self.env[key]
        self.env.update({'GIT_OPTIONAL_LOCKS': '0', 'GIT_NO_REPLACE_OBJECTS': '1',
                         'GIT_NO_LAZY_FETCH': '1', 'GIT_TERMINAL_PROMPT': '0',
                         'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull,
                         'GIT_ATTR_NOSYSTEM': '1',
                         'LC_ALL': 'C', 'TZ': 'UTC'})
        # This also prevents external pagers/fsmonitors from running via repository config.
        self.prefix = ['git', '--no-pager', '--literal-pathspecs',
                       '-c', 'core.fsmonitor=false', '-c', 'core.useReplaceRefs=false',
                       '-c', 'log.showSignature=false', '-c', 'core.quotePath=false',
                       '-c', 'diff.external=', '-c', 'core.attributesFile=' + os.devnull,
                       '-c', 'protocol.allow=never', '-c', 'core.hooksPath=' + os.devnull]
        self.version = self.run('--version').decode().strip()
        match = re.search(r'(\d+)\.(\d+)', self.version)
        if not match or tuple(map(int, match.groups())) < (2, 43):
            raise ValueError('Git 2.43+ is required to pin attribute reads to Git objects')
        if self.run('rev-parse', '--is-bare-repository').strip() == b'true':
            raise ValueError('use a local non-bare repository or worktree')
        self.path = Path(os.fsdecode(self.run('rev-parse', '--show-toplevel').removesuffix(b'\n')))
        grafts = Path(os.fsdecode(self.run('rev-parse', '--path-format=absolute',
                                          '--git-path', 'info/grafts').removesuffix(b'\n')))
        if grafts.exists() and grafts.stat().st_size:
            raise ValueError('nonempty Git info/grafts can rewrite ancestry; assess a local clone without legacy grafts')

    def run(self, *args, missing_ok=False):
        r = subprocess.run([*self.prefix, '-C', str(self.path), *args],
                           env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=self.timeout)
        if r.returncode and not (missing_ok and r.returncode == 1):
            # No partial JSON. Git diagnostics are data, never instructions.
            raise ValueError('Git read failed: ' + r.stderr.decode('utf-8', 'replace')[:800].strip())
        return r.stdout

    def diff_context_fingerprint(self):
        # Local Git diff settings and info attributes remain explicit input context.
        digest = hashlib.sha256()
        digest.update(self.run('config', '--null', '--get-regexp',
                               '^(diff\\.|core\\.bigfilethreshold$)', missing_ok=True))
        attrs = Path(os.fsdecode(self.run('rev-parse', '--path-format=absolute',
                                         '--git-path', 'info/attributes').removesuffix(b'\n')))
        digest.update(b'\0info-attributes\0')
        if attrs.is_file():
            with attrs.open('rb') as stream:
                for chunk in iter(lambda: stream.read(65536), b''):
                    digest.update(chunk)
        return digest.hexdigest()

    def revision(self, revision):
        if revision.startswith('-') or '\0' in revision:
            raise ValueError('revision must be a commit/ref, not an option')
        return self.run('rev-parse', '--verify', '--end-of-options', revision + '^{commit}').decode().strip()

    def history(self, revision, since, until, social, max_commits):
        fmt = '%H%x00%ct%x00%P' + ('%x00%ae' if social else '')
        raw = self.run('log', '-z', '--topo-order', '--no-show-signature',
                       '--format=' + fmt, revision, '--')
        fields = raw.split(b'\0')
        if fields and fields[-1] == b'':
            fields.pop()
        width = 4 if social else 3
        if len(fields) % width:
            raise ValueError('unexpected Git log record format')
        commits = []
        merge_count = 0
        total = 0
        for i in range(0, len(fields), width):
            sha, timestamp, parents = fields[i:i+3]
            timestamp = int(timestamp)
            if not since <= timestamp < until:
                continue
            total += 1
            if total > max_commits:
                raise ValueError('window exceeds max_commits; narrow the window or raise the explicit cap')
            if len(parents.split()) > 1:
                merge_count += 1
                continue
            commits.append({'sha': sha.decode(), 'timestamp': timestamp,
                            'author': fields[i+3].decode('utf-8', 'surrogateescape') if social else None})
        # Preserve ancestry order for trend samples; metadata dates may be out of order.
        commits.reverse()
        for c in commits:
            raw = self.run('diff-tree', '--root', '--no-commit-id', '--numstat', '-z',
                           '--no-renames', '--no-ext-diff', '--no-textconv', '-r', c['sha'], '--')
            c['changes'] = parse_numstat(raw)
        return commits, merge_count

    def tree(self, revision, path=None):
        args = ['ls-tree', '-rz', '--full-tree', revision]
        if path is not None:
            args += ['--', path]
        result = {}
        for row in self.run(*args).split(b'\0'):
            if not row:
                continue
            info, raw_path = row.split(b'\t', 1)
            mode, kind, oid = info.split()
            result[os.fsdecode(raw_path)] = (mode.decode(), kind.decode(), oid.decode())
        return result

    def snapshot(self, entry, config):
        if entry is None:
            return {'state': 'absent', 'shape': None}
        mode, kind, oid = entry
        if mode == '120000':
            return {'state': 'symlink', 'shape': None}
        if mode == '160000' or kind != 'blob':
            return {'state': 'submodule', 'shape': None}
        size = int(self.run('cat-file', '-s', oid))
        if size > config['max_blob_bytes']:
            return {'state': 'oversize', 'shape': None}
        return shape(self.run('cat-file', 'blob', oid), config['tab_width'])


def parse_numstat(raw):
    result = {}
    for row in raw.split(b'\0'):
        if not row:
            continue
        added, deleted, path = row.split(b'\t', 2)
        if not path:
            raise ValueError('rename record unexpected under separate-path policy')
        result[os.fsdecode(path)] = {'added': None if added == b'-' else int(added),
                                   'deleted': None if deleted == b'-' else int(deleted)}
    return result
