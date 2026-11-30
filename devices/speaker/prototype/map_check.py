"""Map check (CONVENTIONS "The body map", 2026-11-08): is the body map in step with the run log?

Why it exists: the overview BODY-MAP.md sat 23 runs behind the code (R4 -> R27) because the rule "update the map" was only
a sentence and nothing looked. This is the look. It is called by gate.py and can be run alone:

    python3 map_check.py            # prints problems, exit 1 if any

Rules (all from research/RUNS.md and research/BODY-MAP.md / research/map/*.md):
  1. BODY-MAP.md, every map/NN-*.md node, map/open-items.md and map/parameters.md carry a line "Synced through: R<n>".
  2. The overview's stamp is >= the newest CLOSED run (a run is closed when its section has a "- Result" line that is not the "_pending_" placeholder): the
     overview is always looked at, it holds the couplings. Nodes and registers are NOT restamped on every run (that would be
     busywork and make the stamp mean nothing); they are held to rule 4.
  3. Every closed run after MAP_RULE_FROM (R27) ends with a real "- Map:" line:
         - Map: overview <what changed | none, because ...> · nodes <NN, NN | none, because ...> · parameters / DATA <...>
     all three parts present, no template placeholders (< >, "..."), "none" only with "because" and a reason.
  4. Every node named in that Map line has a stamp >= that run (the stamp says the node was really looked at); likewise
     parameters.md when the "parameters" part is not "none", and open-items.md when the line mentions open-items.
  Open runs (no Result yet) only produce a note: they are planned, not closed.
Where the map and the code disagree, the code wins (CONVENTIONS); this check cannot see code, only that the map was updated
in step with the runs. The first full audit against the code was 2026-11-08 (research/notes/map-audit-2026-11-08.md).
"""
import os, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'research')
RUNS = os.path.join(RES, 'RUNS.md')
OVERVIEW = os.path.join(RES, 'BODY-MAP.md')
MAP_DIR = os.path.join(RES, 'map')
MAP_RULE_FROM = 27            # runs up to this one were closed before the Map: line existed (audit 2026-11-08)
STAMP = re.compile(r'synced through:\s*R(\d+)', re.I)
NODE_FILES = ('open-items.md', 'parameters.md')


def runs():
    """[(number, header, section_text, closed)] in file order; R25b counts as 25."""
    txt = open(RUNS, encoding='utf-8').read()
    # the template sits inside a ``` block near the top; real runs start at "## R<digit>" at line start
    parts = re.split(r'(?m)^(?=## R\d+[a-z]? )', txt)
    out = []
    for p in parts:
        m = re.match(r'## R(\d+)([a-z]?) ', p)
        if not m:
            continue
        out.append((int(m.group(1)), p.split('\n', 1)[0], p, bool(re.search(r'(?m)^- Result(?!.*_pending_)', p))))
    return out


def stamp_of(path):
    m = STAMP.search(open(path, encoding='utf-8').read())
    return int(m.group(1)) if m else None


def map_files():
    files = [OVERVIEW] + sorted(glob.glob(os.path.join(MAP_DIR, '[0-9][0-9]-*.md')))
    files += [os.path.join(MAP_DIR, n) for n in NODE_FILES]
    return files


def parse_map_line(section):
    """Return (ok, problem, node_numbers, files_named) for a run section's '- Map:' line."""
    m = re.search(r'(?m)^- Map:\s*(.*(?:\n(?!- |## |\S*$).*)*)', section)
    if not m:
        return False, 'no "- Map:" line', [], []
    line = ' '.join(m.group(1).split())
    if re.search(r'<[^>]+>', line):
        return False, f'"- Map:" line still has template placeholders ({line[:60]})', [], []
    segs = [s.strip() for s in re.split(r'\s*·\s*', line) if s.strip()]
    want = {'overview': None, 'nodes': None, 'parameters': None}
    for s in segs:
        for k in want:
            if s.lower().startswith(k):
                want[k] = re.sub(r'^[\s:—\-/]*(?:DATA[\s:—\-/]*)?', '', s[len(k):])
    for k, v in want.items():
        if not v:
            return False, f'"- Map:" line has no "{k}" part', [], []
        if v.lower().startswith('none') and not re.search(r'because\s+\S+(\s+\S+){1,}', v.lower()):
            return False, f'"- Map:" line says none for {k} without "because <reason>"', [], []
    nodes = [] if want['nodes'].lower().startswith('none') else sorted(set(int(x) for x in re.findall(r'\b(\d{2})\b', want['nodes'])))
    extra = []
    if not want['parameters'].lower().startswith('none'):
        extra.append('parameters.md')
    if 'open-items' in line.lower() or 'open items' in line.lower():
        extra.append('open-items.md')
    return True, '', nodes, extra


def check():
    """Returns (problems, notes). problems empty = map in step."""
    problems, notes = [], []
    rr = runs()
    closed = [r for r in rr if r[3]]
    newest = max((r[0] for r in closed), default=0)
    stamps = {}
    for f in map_files():
        name = os.path.relpath(f, RES)
        if not os.path.exists(f):
            problems.append(f'{name}: file missing'); continue
        s = stamp_of(f)
        stamps[os.path.basename(f)] = s
        if s is None:
            problems.append(f'{name}: no "Synced through: R<n>" line')
        elif f == OVERVIEW and s < newest:
            problems.append(f'{name}: synced through R{s}, but R{newest} is closed')
    for n, hdr, sec, is_closed in rr:
        if not is_closed:
            notes.append(f'{hdr.split(" — ")[0][3:]} is open (no Result yet): not counted'); continue
        if n <= MAP_RULE_FROM:
            continue
        ok, why, nodes, extra = parse_map_line(sec)
        label = hdr.split(' — ')[0][3:]
        if not ok:
            problems.append(f'{label}: {why}'); continue
        for k in nodes:
            fs = glob.glob(os.path.join(MAP_DIR, f'{k:02d}-*.md'))
            if not fs:
                problems.append(f'{label}: Map line names node {k:02d}, which does not exist'); continue
            s = stamp_of(fs[0])
            if s is None or s < n:
                problems.append(f'{label}: Map line names node {k:02d}, but its stamp is R{s} (< R{n})')
        for fn in extra:
            s = stamp_of(os.path.join(MAP_DIR, fn))
            if s is None or s < n:
                problems.append(f'{label}: Map line names {fn}, but its stamp is R{s} (< R{n})')
    problems += batch_records()
    return problems, notes


def batch_records():
    """Rule 5 (2026-11-10, PLAN §3): the batches under research/runs/. Every folder holds a scoreboard.json or a note.md;
    every note.md has its three parts (Question, Prediction, Reading), from d58 also Evidence / Mechanism / Tunnel check / Heard; every scoreboard's tag is named in some note.md
    (its own or its stage's), except r41 / r43, which were read in from the R41 / R43 tables; BASELINE names a run that exists."""
    d = os.path.join(RES, 'runs'); out = []
    if not os.path.isdir(d):
        return out
    tags = sorted(t for t in os.listdir(d) if os.path.isdir(os.path.join(d, t)))
    notes_txt = ''
    for t in tags:
        n = os.path.join(d, t, 'note.md')
        if os.path.exists(n):
            txt = open(n, encoding='utf-8').read(); notes_txt += txt
            parts = ['Question', 'Prediction', 'Reading']
            if t[0] == 'd' and t[1:].isdigit() and int(t[1:]) >= 58:     # user rule 2026-11-30 (CONVENTIONS: the objective is a functional, quality model)
                parts += ['Evidence', 'Mechanism', 'Tunnel check', 'Heard'] + (['Trace'] if int(t[1:]) >= 60 else [])
            for part in parts:
                if ('**%s' % part) not in txt:
                    out.append(f'runs/{t}/note.md: no "{part}" part')
        elif not os.path.exists(os.path.join(d, t, 'scoreboard.json')):
            out.append(f'runs/{t}: neither note.md nor scoreboard.json')
    for t in tags:
        if os.path.exists(os.path.join(d, t, 'scoreboard.json')) and t not in ('r41', 'r43') \
                and not os.path.exists(os.path.join(d, t, 'note.md')) and ('runs/%s' % t) not in notes_txt:
            out.append(f'runs/{t}: a scoreboard with no note (own note.md, or named as `runs/{t}` in its stage\'s note)')
    b = os.path.join(d, 'BASELINE')
    if os.path.exists(b) and open(b).read().strip() not in tags:
        out.append('runs/BASELINE names a run that does not exist')
    return out


def gate_rows():
    """Rows for gate.py: (name, value, (lo, hi), 'lower'). One row; value = number of problems."""
    problems, _ = check()
    return [('MAP body map in step with RUNS.md (problems)', float(len(problems)), (0, 0), 'lower')], problems


def main():
    problems, notes = check()
    for n in notes:
        print('note:', n)
    for p in problems:
        print('PROBLEM:', p)
    rr = runs()
    newest = max((r[0] for r in rr if r[3]), default=0)
    print(f'map_check: runs R1-R{newest} and the batches under research/runs; {len(problems)} problem(s)')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
