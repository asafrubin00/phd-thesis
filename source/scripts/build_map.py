"""Build assets/mapdata.js: the thesis map's nodes, edges and hypothesis results.
Results come from Table 63 (Chapter 6) word for word; links come from the real section ids.
Hypothesis numbering follows Chapters 3, 5 and 6 (the chapters the results live in)."""
import json, re, sys, html

ROOT = sys.argv[1]
nav = json.loads(open(f'{ROOT}/book/assets/nav.js', encoding='utf8').read()[len('window.NAV='):-1])
hyp = json.load(open('/tmp/hyp.json'))

# every heading: id -> (file, title)
H = {}
def walk(h, f):
    H[h['id']] = (f, h['t']); [walk(k, f) for k in h.get('c', [])]
for p in nav['pages']:
    for h in p['heads']: walk(h, p['file'])

def L(hid, label=None):
    f, t = H[hid]
    return {'f': f, 'id': hid, 't': label or t}

def find(prefix, hcode):
    """section under `prefix` whose title starts with 'Hypothesis <code>:'"""
    for hid, (f, t) in H.items():
        if hid.startswith(prefix) and re.search(r'Hypothesis %s:' % hcode, t):
            return L(hid)
    return None

# ---- hypotheses (numbering as in Chapters 3/5/6) ----
HYP = {}
for h in hyp:
    code = h['h']
    st = {}
    for s in ('AR', 'CW'):
        if s not in h['samples']:
            st[s] = None; continue
        reg = h['samples'][s]['reg']
        sig = any(not re.search(r'\bnot\b', r) for r in reg)
        st[s] = {'sig': sig, 'reg': reg, 'cor': h['samples'][s]['cor']}
    links = [x for x in [find('s-3-13', code), find('s-5-2-4', code), find('s-5-3-4', code), find('s-6-3', code)] if x]
    meth = find('s-3-13', code)
    HYP[code] = {'code': code, 'stmt': meth['t'].split(': ', 1)[1] if meth else h['text'], 'res': st, 'links': links}

# the HCI <-> technological propensity link is reported as a correlation, not a numbered hypothesis
HYP['HCI-TP'] = {'code': 'HCI ↔ TP', 'stmt': 'HCI and technological propensity (bivariate correlation)',
  'res': {'AR': {'sig': False, 'reg': ['Years of experience (or, HCI) does not significantly correlated with technological propensity.'], 'cor': []},
          'CW': {'sig': True, 'reg': ['HCI (measured by years of experience as an MTurker) are found to be significantly correlated with technological propensity.'], 'cor': []}},
  'links': [L('s-5-2-2-5'), L('s-5-3-2-4')]}

# A8 is not in Table 63; its results are the conclusion sentences in 5.2.4.8 and 5.3.4.6
HYP['A8'] = {'code': 'A8', 'stmt': find('s-3-13', 'A8')['t'].split(': ', 1)[1],
  'res': {'AR': {'sig': False, 'reg': ['HCI do not significantly mediate the relationship between technological propensity and productivity.'], 'cor': []},
          'CW': {'sig': False, 'reg': ['HCI do not significantly mediate the relationship between technological propensity and CWP.'], 'cor': []}},
  'links': [x for x in [find('s-3-13', 'A8'), find('s-5-2-4', 'A8'), find('s-5-3-4', 'A8'), find('s-6-3', 'A8')] if x]}

# ---- nodes ----
N = [
 # literature band
 {'id': 'km', 'band': 'lit', 't': 'Knowledge & innovation management', 's': 'Antecedent theory', 'links': [L('s-2-3'), L('s-2-3-3')]},
 {'id': 'g6', 'band': 'lit', 't': 'Sixth-generation (6G) innovation', 's': 'Callaghan', 'links': [L('s-2-2'), L('s-2-4-1'), L('s-2-4-2'), L('s-2-4-7')]},
 {'id': 'oi', 'band': 'lit', 't': 'Open innovation', 's': 'Chesbrough', 'links': [L('s-2-4-3'), L('s-2-4-4')]},
 {'id': 'cs', 'band': 'lit', 't': 'Crowdsourcing', 's': 'Howe', 'links': [L('s-2-4-5')]},
 {'id': 'cf', 'band': 'lit', 't': 'Crowdfunding', 's': 'Brabham', 'links': [L('s-2-4-6')]},
 # model
 {'id': 'tp', 'band': 'core', 'big': 1, 't': 'Technological propensity', 's': 'Independent variable',
  'links': [L('s-2-4-8', 'Literature · 2.4.8'), L('s-3-8-6', 'Measure · 3.8.6'), L('s-5-2-3-3', 'Validity (AR) · 5.2.3.3'), L('s-6-4-2-1', 'Synthesis · 6.4.2.1')]},
 {'id': 'pr', 'band': 'core', 'big': 1, 't': 'Productivity', 's': 'Dependent variable',
  'links': [L('s-2-5-1', 'Literature · 2.5.1'), L('s-3-8-1', 'Measure · 3.8.1'), L('s-5-2-1-2', 'Academic researchers · 5.2.1.2'), L('s-5-3-1-2', 'Crowd-workers · 5.3.1.2'), L('s-6-4-1', 'Synthesis · 6.4.1')]},
 {'id': 'hci', 'band': 'core', 't': 'Human capital investments', 's': 'HCI',
  'links': [L('s-2-5-5', 'Literature · 2.5.5'), L('s-3-8-2', 'Measure · 3.8.2'), L('s-6-4-3-1', 'Synthesis · 6.4.3.1')]},
 {'id': 'pe', 'band': 'core', 't': 'Personality', 's': 'Big Five · TIPI',
  'links': [L('s-2-5-2', 'Literature · 2.5.2'), L('s-3-8-3', 'Measure · 3.8.3'), L('s-5-2-3-1', 'Validity (AR) · 5.2.3.1'), L('s-6-4-2-2', 'Synthesis · 6.4.2.2')]},
 {'id': 'mv', 'band': 'core', 't': 'Motivational values', 's': 'Schwartz · PVQ',
  'links': [L('s-2-5-3', 'Literature · 2.5.3'), L('s-3-8-4', 'Measure · 3.8.4'), L('s-5-2-3-2', 'Validity (AR) · 5.2.3.2'), L('s-6-4-2-3', 'Synthesis · 6.4.2.3')]},
 {'id': 'wc', 'band': 'core', 't': 'Work climate perceptions', 's': 'Organisational Climate Model',
  'links': [L('s-2-5-4', 'Literature · 2.5.4'), L('s-3-8-5', 'Measure · 3.8.5'), L('s-5-2-3-4', 'Validity (AR) · 5.2.3.4'), L('s-6-4-3-2', 'Synthesis · 6.4.3.2')]},
 {'id': 'ge', 'band': 'core', 'mod': 1, 't': 'Gender', 's': 'Moderator', 'links': [L('s-2-5-6', 'Literature · 2.5.6')]},
 {'id': 'fs', 'band': 'core', 'mod': 1, 't': 'Field of study', 's': 'Moderator', 'links': [L('s-2-5-7', 'Literature · 2.5.7')]},
 # studies band
 {'id': 'm3', 'band': 'study', 't': 'Methodology', 's': 'Chapter 3', 'links': [L('s-3-4'), L('s-3-5'), L('s-3-7'), L('s-3-13')]},
 {'id': 's1', 'band': 'study', 't': 'Study 1 · Interviews', 's': 'Qualitative · Chapter 4', 'links': [L('s-4-2'), L('s-4-4'), L('s-4-5')]},
 {'id': 's2', 'band': 'study', 't': 'Study 2 · Academic researchers', 's': 'Quantitative · 5.2', 'links': [L('s-5-2'), L('s-5-2-2'), L('s-5-2-4')]},
 {'id': 's3', 'band': 'study', 't': 'Study 3 · Crowd-workers', 's': 'Quantitative · 5.3', 'links': [L('s-5-3'), L('s-5-3-2'), L('s-5-3-4')]},
 {'id': 'd6', 'band': 'study', 't': 'Discussion', 's': 'Chapter 6', 'links': [L('s-6-2'), L('s-6-3'), L('s-6-4')]},
 {'id': 'c7', 'band': 'study', 't': 'Conclusions', 's': 'Chapter 7', 'links': [L('s-7-3'), L('s-7-4'), L('s-7-5'), L('s-7-6')]},
]

# ---- edges: kind 'feed' (literature/study flow), 'hyp' (hypothesis), 'mod' (moderation onto an edge) ----
E = [
 {'a': 'km', 'b': 'g6', 'k': 'feed'}, {'a': 'g6', 'b': 'oi', 'k': 'feed'}, {'a': 'oi', 'b': 'cs', 'k': 'feed'}, {'a': 'cs', 'b': 'cf', 'k': 'feed'},
 {'a': 'm3', 'b': 's1', 'k': 'feed'}, {'a': 's1', 'b': 's2', 'k': 'feed'}, {'a': 's2', 'b': 's3', 'k': 'feed'}, {'a': 's3', 'b': 'd6', 'k': 'feed'}, {'a': 'd6', 'b': 'c7', 'k': 'feed'},
 {'id': 'e-a1', 'a': 'tp', 'b': 'pr', 'k': 'hyp', 'h': ['A1'], 'main': 1},
 {'id': 'e-b1', 'a': 'hci', 'b': 'pr', 'k': 'hyp', 'h': ['B1']},
 {'id': 'e-a2', 'a': 'tp', 'b': 'pe', 'k': 'hyp', 'h': ['A2']},
 {'id': 'e-a3', 'a': 'tp', 'b': 'mv', 'k': 'hyp', 'h': ['A3']},
 {'id': 'e-a4', 'a': 'tp', 'b': 'wc', 'k': 'hyp', 'h': ['A4']},
 {'id': 'e-tphci', 'a': 'tp', 'b': 'hci', 'k': 'hyp', 'h': ['HCI-TP', 'A8']},
 {'id': 'e-pe', 'a': 'pe', 'b': 'pr', 'k': 'hyp', 'med': 1, 'h': ['A5', 'B2']},
 {'id': 'e-mv', 'a': 'mv', 'b': 'pr', 'k': 'hyp', 'med': 1, 'h': ['A6', 'B3']},
 {'id': 'e-wc', 'a': 'wc', 'b': 'pr', 'k': 'hyp', 'med': 1, 'h': ['A7', 'B4']},
 {'id': 'e-c1', 'a': 'ge', 'on': 'e-a1', 'k': 'mod', 'h': ['C1']},
 {'id': 'e-c3', 'a': 'ge', 'on': 'e-b1', 'k': 'mod', 'h': ['C3']},
 {'id': 'e-c2', 'a': 'fs', 'on': 'e-a1', 'k': 'mod', 'h': ['C2']},
 {'id': 'e-c4', 'a': 'fs', 'on': 'e-b1', 'k': 'mod', 'h': ['C4']},
]
for e in E:
    if e['k'] != 'feed':
        assert all(h in HYP for h in e['h']), e

used = {h for e in E for h in e.get('h', [])}
missing = [k for k in HYP if k not in used]
assert not missing, missing
for n in N:
    for l in n['links']:
        assert l['id'] in H, l
out = {'nodes': N, 'edges': E, 'hyp': HYP}
open(f'{ROOT}/book/assets/mapdata.js', 'w', encoding='utf8').write('window.MAP=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';')
for k, v in HYP.items():
    print(f"{k:7s} AR={'—' if v['res']['AR'] is None else ('SIG' if v['res']['AR']['sig'] else 'ns'):4s} CW={'—' if v['res']['CW'] is None else ('SIG' if v['res']['CW']['sig'] else 'ns'):4s} links={len(v['links'])}  {v['stmt'][:70]}")
