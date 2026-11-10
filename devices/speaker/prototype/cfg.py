"""One place for the body's declared settings (stage 0, 2026-11-10).

`body.json` holds every switch whose value differs from the code's built-in default, with why and since which run.
Importing this module puts them into the environment (unless the caller already set one: an explicit environment
variable still wins, which is how a single experiment overrides a value). The modules that read switches import it
first. `settings()` returns what is in force, for the run record.
"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'body.json')
BODY = json.load(open(PATH)) if os.path.exists(PATH) else {}
for _k, _v in BODY.items():
    if not _k.startswith('_'):
        os.environ.setdefault(_k, str(_v['value']))


def settings():
    """every SPEAKER_* / V2_* / HB_* value in force now, and whether it comes from body.json or the environment"""
    out = {}
    for k, v in sorted(os.environ.items()):
        if k.startswith(('SPEAKER_', 'V2_', 'HB_PITCHFIX')):
            out[k] = dict(value=v, source='body.json' if str(BODY.get(k, {}).get('value')) == v else 'environment')
    return out
