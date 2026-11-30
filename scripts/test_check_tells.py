import subprocess
import tempfile
import unittest
from pathlib import Path

import check_tells


def repo(branch='add-cache', files=None, message='Add cache'):
    d = Path(tempfile.mkdtemp())
    run = lambda *a: subprocess.run(['git', '-C', str(d), *a], check=True, capture_output=True)
    run('init', '-q', '-b', 'main')
    run('config', 'user.name', 'Sam Ortiz')
    run('config', 'user.email', 'sam@example.com')
    (d / 'a.py').write_text('x = 1\n')
    run('add', '.')
    run('commit', '-qm', 'Init')
    run('update-ref', 'refs/remotes/origin/main', 'HEAD')
    run('checkout', '-qb', branch)
    for name, text in (files or {'a.py': 'x = 2\n'}).items():
        (d / name).parent.mkdir(parents=True, exist_ok=True)
        (d / name).write_text(text)
    run('add', '.')
    run('commit', '-qm', message)
    return d


class CheckTells(unittest.TestCase):
    def test_clean_branch_passes(self):
        fails, _ = check_tells.check(repo(), 'origin/main')
        self.assertEqual(fails, [])

    def test_trailer_and_branch_prefix_fail(self):
        d = repo('claude/add-cache', message='Add cache\n\nCo-Authored-By: Claude <noreply@anthropic.com>')
        fails, _ = check_tells.check(d, 'origin/main')
        self.assertEqual(len(fails), 2)

    def test_allow_keeps_a_trailer_policy_requires(self):
        d = repo(message='Add cache\n\nCo-Authored-By: Claude <noreply@anthropic.com>')
        fails, _ = check_tells.check(d, 'origin/main', allow=['^co-authored-by: claude'])
        self.assertEqual(fails, [])

    def test_template_body_fails_only_without_repo_template(self):
        d = repo()
        body = d / 'PR.md'
        body.write_text('## Summary\n- adds cache\n\n## Test plan\n- [ ] run tests\n')
        fails, _ = check_tells.check(d, 'origin/main', str(body))
        self.assertEqual(len(fails), 3)
        (d / '.github').mkdir()
        (d / '.github/pull_request_template.md').write_text('## Summary\n')
        fails, _ = check_tells.check(d, 'origin/main', str(body))
        self.assertEqual(fails, [])

    def test_policy_lines_are_reported(self):
        d = repo(files={'CONTRIBUTING.md': '# Contributing\n\nDisclose AI use with an Assisted-by: trailer.\n'})
        hits = check_tells.policy_hits(d)
        self.assertEqual(len(hits), 1)
        self.assertIn('CONTRIBUTING.md:3', hits[0])

    def test_policy_words_match_any_case_and_skip_ai_inside_words(self):
        d = repo(files={'CONTRIBUTING.md': 'Patches written with copilot are refused.\nSee the main repo.\n',
                        '.github/pull_request_template.md': '- [ ] I used ChatGPT\n'})
        hits = check_tells.policy_hits(d)
        self.assertEqual(len(hits), 2)

    def test_ordinary_branch_names_pass(self):
        for name in ('cursor-pagination', 'ai-gateway', 'agent-timeout'):
            fails, _ = check_tells.check(repo(name), 'origin/main')
            self.assertEqual(fails, [], name)

    def test_lines_deleted_on_base_later_are_not_counted(self):
        d = repo()
        run = lambda *a: subprocess.run(['git', '-C', str(d), *a], check=True, capture_output=True)
        run('checkout', '-q', 'main')
        (d / 'old.md').write_text('Generated with Claude Code\n')
        run('add', '.')
        run('commit', '-qm', 'Old')
        (d / 'old.md').unlink()
        run('commit', '-qam', 'Drop old')
        run('update-ref', 'refs/remotes/origin/main', 'HEAD')
        run('checkout', '-q', 'add-cache')
        fails, _ = check_tells.check(d, 'origin/main')
        self.assertEqual(fails, [])

    def test_quoted_mention_is_a_look_not_a_fail(self):
        d = repo(files={'RULES.md': 'Never add a `Co-Authored-By: Claude` line.\n'})
        fails, looks = check_tells.check(d, 'origin/main')
        self.assertEqual(fails, [])
        self.assertTrue(any('Co-Authored-By' in l for l in looks))

    def test_bare_attribution_in_a_file_fails(self):
        d = repo(files={'NOTES.md': 'Generated with Claude Code\n'})
        fails, _ = check_tells.check(d, 'origin/main')
        self.assertEqual(len(fails), 1)


if __name__ == '__main__':
    unittest.main()
