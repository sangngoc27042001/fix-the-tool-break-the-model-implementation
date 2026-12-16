"""Run one reproduction command, keeping complete stdout/stderr and exit status.

Isolation note (load-bearing, not hygiene): opencode's `src/global/index.ts` runs
top-level `await` at import time. It mkdir's the four XDG roots and, when the
stored cache `version` file does not equal its compiled CACHE_VERSION, it
`fs.rm(..., {recursive:true, force:true})` every entry under the cache dir. The
A3 probe imports `src/session/message-v2`, which reaches that module
transitively (message-v2 -> lsp -> config/config -> global, and also via
util/log), so running the probe with inherited XDG variables would delete the
operator's real ~/.cache/opencode contents. `xdg-basedir` honours these four
variables, so pointing them at a scratch dir confines all of it.
"""
import argparse, json, os, subprocess, time
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--label', required=True)
p.add_argument('--cwd', required=True)
p.add_argument('--timeout', type=int, default=180)
p.add_argument('command', nargs=argparse.REMAINDER)
a = p.parse_args()

root = Path(__file__).resolve().parent / 'runs'
root.mkdir(exist_ok=True)

env = os.environ.copy()
env['CI'] = '1'
env['NO_COLOR'] = '1'

# Confine XDG-rooted state to a scratch sandbox; see module docstring.
sandbox = Path('/tmp/ac-pilot-A/xdg-sandbox')
xdg = {
    'XDG_CONFIG_HOME': sandbox / 'config',
    'XDG_DATA_HOME': sandbox / 'data',
    'XDG_CACHE_HOME': sandbox / 'cache',
    'XDG_STATE_HOME': sandbox / 'state',
}
for key, value in xdg.items():
    value.mkdir(parents=True, exist_ok=True)
    env[key] = str(value)
env['HOME'] = str(sandbox / 'home')
(sandbox / 'home').mkdir(parents=True, exist_ok=True)

record = {
    'label': a.label,
    'cwd': a.cwd,
    'argv': a.command,
    'env_overrides': {k: env[k] for k in list(xdg) + ['HOME', 'CI', 'NO_COLOR']},
    'start_epoch': time.time(),
}
try:
    r = subprocess.run(a.command, cwd=a.cwd, env=env, capture_output=True, text=True, timeout=a.timeout)
    record.update(exit_code=r.returncode, stdout=r.stdout, stderr=r.stderr)
except subprocess.TimeoutExpired as e:
    dec = lambda v: v.decode() if isinstance(v, bytes) else v
    record.update(exit_code=None, timeout=True, stdout=dec(e.stdout or b''), stderr=dec(e.stderr or b''))
record['elapsed_seconds'] = time.time() - record['start_epoch']

(root / (a.label + '.json')).write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({k: v for k, v in record.items() if k not in ('stdout', 'stderr')}))
print((record.get('stdout') or '')[-4500:])
print((record.get('stderr') or '')[-2500:])
