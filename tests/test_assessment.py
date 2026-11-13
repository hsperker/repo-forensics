"""Behavioral contracts using real Git objects; no network or project execution."""
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts' / 'assess.py'


class Repo:
    def __init__(self, path):
        self.path = Path(path)
        self.path.mkdir()
        self.git('init', '-q')
        self.git('config', 'user.name', 'Fixture Author')
        self.git('config', 'user.email', 'one@example.invalid')
        self.git('config', 'commit.gpgsign', 'false')
        self.git('config', 'core.autocrlf', 'false')
        self.day = 0

    def git(self, *args, env=None):
        e = {k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
        e.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                 LC_ALL='C', TZ='UTC')
        e.update(env or {})
        return subprocess.check_output(['git', '-C', str(self.path), *args], env=e)

    def commit(self, files, author='one@example.invalid', date=None):
        for name, content in files.items():
            p = self.path / name
            if content is None:
                p.unlink()
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(content if isinstance(content, bytes) else content.encode())
        self.git('add', '-A')
        self.day += 1
        date = date or f'2024-01-{self.day:02d}T12:00:00+00:00'
        self.git('commit', '-qm', f'fixture {self.day}', env={
            'GIT_AUTHOR_DATE': date, 'GIT_COMMITTER_DATE': date,
            'GIT_AUTHOR_NAME': 'Fixture Author', 'GIT_AUTHOR_EMAIL': author})
        return self.git('rev-parse', 'HEAD').decode().strip()


class AssessmentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.repo = Repo(self.base / 'repo')

    def run_cli(self, config=None, since='2024-01-01', until='2024-02-01',
                revision='HEAD', ok=True):
        cmd = [sys.executable, str(SCRIPT), '--repo', str(self.repo.path),
               '--revision', revision, '--since', since, '--until', until]
        if config is not None:
            path = self.base / 'config.json'
            path.write_text(json.dumps(config))
            cmd += ['--config', str(path)]
        r = subprocess.run(cmd, capture_output=True)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr.decode())
            return json.loads(r.stdout), r.stdout
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(r.stdout, b'')
        return r.stderr.decode()

    def test_fixture_and_assessment_ignore_inherited_git_directory(self):
        with patch.dict(os.environ,{'GIT_DIR':str(self.base/'wrong-repository')}):
            self.repo.commit({'a':'isolated fixture'})
            d,_=self.run_cli()
        self.assertEqual(d['coverage']['included_commits'],1)

    def pair_fixture(self):
        self.repo.commit({'a.py': 'a\n', 'b.py': 'b\n', 'vendor/gen.js': 'gen\n'})
        self.repo.commit({'a.py': 'a\n    x\n', 'b.py': 'b\n    y\n'})
        self.repo.commit({'a.py': 'a\n    x\n        z\n'})
        self.repo.commit({'b.py': 'b\n    y\n    z\n'})

    def test_counts_coupling_shape_and_provenance(self):
        self.pair_fixture()
        d, _ = self.run_cli({'coupling_min_shared': 1, 'coupling_min_degree': 0})
        rows = {f['path']: f for f in d['files']}
        self.assertNotIn('vendor/gen.js', rows)
        self.assertEqual(rows['a.py']['revisions'], 3)
        self.assertEqual(rows['a.py']['added_lines'], 3)
        self.assertEqual(rows['a.py']['shape']['nonblank_lines'], 3)
        self.assertEqual(rows['a.py']['shape']['indent_total'], 3)
        self.assertEqual(rows['a.py']['shape']['indent_max'], 2)
        pair = d['coupling'][0]
        self.assertEqual(pair['shared_commits'], 2)
        self.assertEqual(pair['a_commits'], 3)
        self.assertEqual(pair['b_commits'], 3)
        self.assertAlmostEqual(pair['degree'], 2/3, places=6)
        self.assertEqual(len(pair['evidence_commits']), 2)
        self.assertEqual(rows['a.py']['sum_of_coupling'], 2)
        self.assertEqual(d['metadata']['revision'], self.repo.git('rev-parse','HEAD').decode().strip())
        self.assertEqual(d['social'], {'enabled': False})

    def test_window_is_committer_utc_half_open(self):
        self.repo.commit({'a': '1'}, date='2024-01-01T00:00:00+00:00')
        self.repo.commit({'a': '2'}, date='2024-01-02T00:00:00+00:00')
        d, _ = self.run_cli(until='2024-01-02')
        self.assertEqual(d['coverage']['included_commits'], 1)

    def test_nonmonotonic_dates_do_not_hide_ancestors(self):
        self.repo.commit({'a':'1'}, date='2024-01-10T12:00:00Z')
        self.repo.commit({'a':'2'}, date='2023-12-01T12:00:00Z')
        d, _ = self.run_cli()
        self.assertEqual(d['coverage']['included_commits'], 1)

    def test_broad_cap_uses_paths_before_exclusions(self):
        self.repo.commit({'a':'a','b':'b','vendor/1':'1','vendor/2':'2'})
        self.repo.commit({'a':'aa','b':'bb'})
        d, _ = self.run_cli({'coupling_max_files':2,'coupling_min_shared':1,'coupling_min_degree':0})
        self.assertEqual(d['coverage']['broad_commits_omitted_from_coupling'],1)
        self.assertEqual(d['files'][0]['revisions'],2)
        self.assertEqual(d['coupling'][0]['shared_commits'],1)
        self.assertEqual(d['coupling'][0]['a_commits'],1)

    def test_nul_paths_binary_invalid_text_and_special_entries(self):
        paths = {'space x.py':'1\n','tab\tx.py':'2\n','line\nx.py':'3\n',
                 'binary.bin':b'\x00xx','invalid.txt':b'\xff\xfe'}
        self.repo.commit(paths)
        d, _ = self.run_cli({'coupling_min_shared':1,'coupling_min_degree':0})
        rows={f['path']:f for f in d['files']}
        self.assertEqual(set(rows),set(paths))
        self.assertEqual(rows['binary.bin']['snapshot_state'],'binary')
        self.assertEqual(rows['invalid.txt']['snapshot_state'],'non_utf8')
        self.assertEqual(rows['binary.bin']['binary_changes'],1)

    def test_rename_and_delete_are_separate_paths(self):
        self.repo.commit({'old.py':'a\n','gone.py':'x\n'})
        self.repo.commit({'old.py':None,'new.py':'a\n','gone.py':None})
        d, _ = self.run_cli()
        rows={f['path']:f for f in d['files']}
        self.assertEqual(rows['old.py']['snapshot_state'],'absent')
        self.assertEqual(rows['new.py']['revisions'],1)
        self.assertEqual(rows['gone.py']['revisions'],2)
        self.assertEqual(d['metadata']['rename_policy'],'separate_paths')

    def test_components_deduplicate_per_commit_and_expose_unmapped(self):
        self.repo.commit({'src/a':'a','src/b':'b','test/c':'c','other':'x'})
        d, _ = self.run_cli({'components':[{'name':'app','patterns':['src/*']},
                                             {'name':'tests','patterns':['test/*']}],
                             'coupling_min_shared':1,'coupling_min_degree':0})
        rows={x['name']:x for x in d['components']['activity']}
        self.assertEqual(rows['app']['revisions'],1)
        self.assertEqual(rows['__unmapped__']['revisions'],1)
        p=next(p for p in d['components']['coupling'] if {p['a'],p['b']}=={'app','tests'})
        self.assertEqual(p['shared_commits'],1)

    def test_overlap_unknown_keys_and_invalid_types_fail(self):
        self.repo.commit({'src/a':'a'})
        configs=[{'bogus':1},{'coupling_min_shared':True},{'exclude':'*.py'},
                 {'trend_max_samples':1},{'social':{'enabled':'yes'}},
                 {'components':[{'name':'x','patterns':['src/*']},{'name':'y','patterns':['*']}]}]
        for c in configs:
            with self.subTest(config=c):self.run_cli(c,ok=False)

    def test_trend_samples_include_endpoints_and_pinned_end(self):
        self.pair_fixture()
        d, _ = self.run_cli({'trend_paths':['a.py'],'trend_max_samples':2})
        trend=d['trends'][0]
        self.assertEqual(trend['available_change_snapshots'],3)
        self.assertEqual(len(trend['samples']),2)
        self.assertEqual(trend['samples'][0]['shape']['nonblank_lines'],1)
        self.assertEqual(trend['samples'][-1]['shape']['nonblank_lines'],3)
        self.assertEqual(trend['pinned_snapshot']['shape']['nonblank_lines'],3)

    def test_social_opt_in_alias_bot_and_no_identity_leak(self):
        self.repo.commit({'a':'a'},author='one@example.invalid')
        self.repo.commit({'a':'ab'},author='alias@example.invalid')
        self.repo.commit({'a':'abc'},author='robot@example.invalid')
        d, raw = self.run_cli({'social':{'enabled':True,'aliases':{'alias@example.invalid':'one@example.invalid'},
                                        'exclude_authors':['robot@example.invalid']}})
        social=d['social']
        self.assertEqual(social['excluded_bot_commits'],1)
        self.assertEqual(social['files'][0]['contributors'],1)
        self.assertEqual(social['files'][0]['shares'][0]['share'],1)
        self.assertNotIn(b'@example',raw)
        self.assertNotIn(b'Fixture Author',raw)
        self.assertNotIn(b'bus_factor',raw)

    def test_deterministic_read_only_and_ignores_dirty_worktree(self):
        self.pair_fixture()
        (self.repo.path/'a.py').write_text('DIRTY')
        (self.repo.path/'untracked').write_text('keep')
        index=(self.repo.path/'.git/index').read_bytes()
        refs=self.repo.git('show-ref')
        status=self.repo.git('status','--porcelain=v1','-z')
        _,a=self.run_cli();_,b=self.run_cli()
        self.assertEqual(a,b)
        self.assertEqual(index,(self.repo.path/'.git/index').read_bytes())
        self.assertEqual(refs,self.repo.git('show-ref'))
        self.assertEqual(status,self.repo.git('status','--porcelain=v1','-z'))
        self.assertNotIn(str(self.repo.path).encode(),a)
        self.assertEqual((self.repo.path/'a.py').read_text(),'DIRTY')

    def test_empty_window_and_caps_and_invalid_revision(self):
        self.pair_fixture()
        d,_=self.run_cli(since='2025-01-01',until='2025-02-01')
        self.assertEqual(d['coverage']['included_commits'],0)
        self.run_cli({'max_commits':2},ok=False)
        self.run_cli(revision='--all',ok=False)
        self.run_cli(since='yesterday',ok=False)
        self.run_cli(since='2024-02-01',until='2024-01-01',ok=False)

    def test_oversize_and_symlink_are_not_followed(self):
        self.repo.commit({'big':'123456'})
        try:os.symlink('/etc/passwd',self.repo.path/'link')
        except OSError:self.skipTest('symlinks unavailable')
        self.repo.git('add','link')
        self.repo.git('commit','-qm','link',env={'GIT_AUTHOR_DATE':'2024-01-03T12:00:00Z','GIT_COMMITTER_DATE':'2024-01-03T12:00:00Z'})
        d,_=self.run_cli({'max_blob_bytes':5})
        rows={f['path']:f for f in d['files']}
        self.assertEqual(rows['big']['snapshot_state'],'oversize')
        self.assertEqual(rows['link']['snapshot_state'],'symlink')

    def test_merges_are_omitted_without_losing_branch_commits(self):
        self.repo.commit({'a':'a'})
        branch=self.repo.git('branch','--show-current').decode().strip()
        self.repo.git('checkout','-qb','side')
        self.repo.commit({'side':'s'})
        self.repo.git('checkout','-q',branch)
        self.repo.commit({'main':'m'})
        self.repo.git('merge','--no-ff','-qm','merge','side',env={
            'GIT_AUTHOR_DATE':'2024-01-05T12:00:00Z','GIT_COMMITTER_DATE':'2024-01-05T12:00:00Z'})
        d,_=self.run_cli()
        self.assertEqual(d['coverage']['included_commits'],3)
        self.assertEqual(d['coverage']['merge_commits_omitted'],1)

    def test_release_context_big_file_threshold_is_recorded(self):
        self.repo.commit({'a.txt':'one\n'})
        self.repo.commit({'a.txt':'two\n'})
        before,_=self.run_cli()
        self.repo.git('config','core.bigFileThreshold','1')
        after,_=self.run_cli()
        self.assertNotEqual(before['metadata']['git_diff_context_sha256'],
                            after['metadata']['git_diff_context_sha256'])

    def test_release_context_rejects_grafted_history(self):
        self.pair_fixture()
        sha=self.repo.git('rev-parse','HEAD').decode().strip()
        graft=self.repo.path/'.git/info/grafts'
        graft.write_text(sha+'\n')
        error=self.run_cli(ok=False)
        self.assertIn('graft',error.lower())
        self.assertEqual(graft.read_text(),sha+'\n')

    def test_git_diff_context_is_fingerprinted_without_printing_config(self):
        self.repo.commit({'a.txt':'one'})
        a,_=self.run_cli()
        self.repo.git('config','diff.algorithm','patience')
        b,raw=self.run_cli()
        self.assertNotEqual(a['metadata']['git_diff_context_sha256'],b['metadata']['git_diff_context_sha256'])
        self.assertNotIn(b'patience',raw)
        (self.repo.path/'.git/info/attributes').write_text('*.txt -diff\n')
        c,_=self.run_cli()
        self.assertNotEqual(b['metadata']['git_diff_context_sha256'],c['metadata']['git_diff_context_sha256'])

    def test_dirty_attributes_do_not_change_object_evidence(self):
        self.repo.commit({'a.txt':'one\n'})
        self.repo.commit({'a.txt':'one\ntwo\n'})
        _,before=self.run_cli()
        (self.repo.path/'.gitattributes').write_text('*.txt -diff\n')
        _,after=self.run_cli()
        self.assertEqual(before,after)

    def test_installed_skill_does_not_write_bytecode_into_assessed_repo(self):
        self.repo.commit({'a':'a'})
        installed=self.repo.path/'.agents/skills/repo-forensics'
        for name in ('scripts','config'):
            shutil.copytree(ROOT/name,installed/name,ignore=shutil.ignore_patterns('__pycache__'))
        status=self.repo.git('status','--porcelain=v1','-z','--untracked-files=all')
        r=subprocess.run([sys.executable,str(installed/'scripts/assess.py'),
            '--repo',str(self.repo.path),'--since','2024-01-01','--until','2024-02-01'],capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr.decode())
        self.assertEqual(status,self.repo.git('status','--porcelain=v1','-z','--untracked-files=all'))
        self.assertFalse(list(installed.rglob('*.pyc')))

    def test_component_months_are_deduplicated_and_soc_is_unfiltered(self):
        self.repo.commit({'src/a':'a','src/b':'b','test/t':'t'})
        d,_=self.run_cli({'components':[{'name':'app','patterns':['src/*']},
            {'name':'tests','patterns':['test/*']}],'coupling_min_shared':3})
        rows={f['path']:f for f in d['files']}
        self.assertEqual(d['coupling'],[])
        self.assertEqual(rows['src/a']['sum_of_coupling'],2)
        app=next(c for c in d['components']['activity'] if c['name']=='app')
        self.assertEqual(app['monthly_revisions'],{'2024-01':1})
        self.assertEqual(app['sum_of_coupling'],1)

    def test_submodules_and_deleted_trends_and_file_cap(self):
        sha=self.repo.commit({'gone':'one','keep':'two'})
        self.repo.commit({'gone':None})
        self.repo.git('update-index','--add','--cacheinfo',f'160000,{sha},deps/lib')
        self.repo.git('commit','-qm','gitlink',env={'GIT_AUTHOR_DATE':'2024-01-03T12:00:00Z',
            'GIT_COMMITTER_DATE':'2024-01-03T12:00:00Z'})
        d,_=self.run_cli({'trend_paths':['gone']})
        rows={f['path']:f for f in d['files']}
        self.assertEqual(rows['deps/lib']['snapshot_state'],'submodule')
        self.assertEqual(d['trends'][0]['samples'][-1]['state'],'absent')
        self.run_cli({'max_files':1},ok=False)

    def test_missing_objects_and_nonrepository_fail_without_partial_json(self):
        self.repo.commit({'a':'unique missing blob'})
        blob=self.repo.git('rev-parse','HEAD:a').decode().strip()
        (self.repo.path/'.git/objects'/blob[:2]/blob[2:]).unlink()
        self.run_cli(ok=False)
        self.repo.path=self.base
        self.run_cli(ok=False)

    @unittest.skipIf(os.name=='nt','POSIX executable sentinel')
    def test_no_repository_hooks_textconv_external_diff_or_fsmonitor_executes(self):
        self.repo.commit({'a.txt':'one','custom.gitattributes':'unused',
                          '.gitattributes':'*.txt diff=trapdriver\n'})
        trap=self.base/'trap.sh';sentinel=self.base/'EXECUTED'
        trap.write_text('#!/bin/sh\ntouch "'+str(sentinel)+'"\n')
        trap.chmod(0o755)
        for key in ('diff.external','diff.trapdriver.textconv','core.fsmonitor','core.pager'):
            self.repo.git('config',key,str(trap))
        hooks=self.repo.path/'.git/hooks'
        for name in ('post-checkout','pre-commit','reference-transaction'):
            p=hooks/name;p.write_bytes(trap.read_bytes());p.chmod(0o755)
        self.run_cli()
        self.assertFalse(sentinel.exists())

    @unittest.skipIf(os.name=='nt','POSIX invalid-byte filenames')
    def test_invalid_utf8_filename_roundtrips(self):
        name=os.fsdecode(b'odd-\xff.txt')
        self.repo.commit({'valid':'readable'})
        blob=self.repo.git('rev-parse','HEAD:valid').decode().strip()
        self.repo.git('update-index','--add','--cacheinfo',f'100644,{blob},{name}')
        self.repo.git('commit','-qm','raw path',env={'GIT_AUTHOR_DATE':'2024-01-02T12:00:00Z',
            'GIT_COMMITTER_DATE':'2024-01-02T12:00:00Z'})
        d,_=self.run_cli()
        self.assertIn(name,[f['path'] for f in d['files']])

    def test_shallow_history_is_explicit(self):
        self.pair_fixture()
        clone=self.base/'shallow'
        subprocess.check_output(['git','clone','-q','--depth=1',self.repo.path.as_uri(),str(clone)])
        self.repo.path=clone
        d,_=self.run_cli()
        self.assertTrue(d['metadata']['shallow'])
        self.assertTrue(any('shallow' in x.lower() for x in d['limitations']))


if __name__=='__main__':unittest.main()
