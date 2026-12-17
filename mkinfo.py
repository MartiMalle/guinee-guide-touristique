"""Merge Perplexity research (legends, embassies, practical info, hotels, lexicons) into site/info.json."""
import json, re, glob, unicodedata
from urllib.parse import urlparse

RES = 'dl_res/res/'
BAD_HOST = re.compile(r'airfrance|booking|tripadvisor|expedia|hotels\.com|agoda|trivago|kayak|radisson|marriott|accor|noom|sheraton|onomo|palmcamayenne|facebook|instagram|tiktok|youtube|airbnb', re.I)

def load(path):
    return json.loads(json.load(open(path))['text'])

def clean(s):
    s = re.sub(r'\s*\[\d+(?:[,\s]+\d+)*\]', '', s or '')
    s = re.sub(r'【[^】]*】', '', s)
    return re.sub(r'\s+', ' ', s).strip()

def good_urls(urls):
    out = []
    for u in urls or []:
        u = u.strip()
        m = re.search(r'https?://\S+', u)
        if not m: continue
        u = m.group(0).rstrip(').,;')
        if BAD_HOST.search(urlparse(u).netloc): continue
        if u not in out: out.append(u)
    return out

def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')

# ---------- legends ----------
# Research notes written in the first person (« je n'ai pas trouvé… ») are not stories: leave the place to the call for contributions.
RESEARCH_NOTE = re.compile(r"\bje n[’']|\bje ne\b", re.I)

def legends():
    out = {}
    for f in sorted(glob.glob('dl_legends/legends/c*.json')):
        for l in load(f)['lieux']:
            els = [[e['type'], clean(e['titre']), clean(e['texte'])] for e in l['elements']
                   if len(clean(e['texte'])) > 60 and not RESEARCH_NOTE.search(e['texte'])]
            src = good_urls([u for e in l['elements'] for u in e.get('sources', [])])
            if els: out[str(l['i'])] = {'e': els, 's': src[:6]}
    return out

# ---------- embassies ----------
ALIAS = {'coree rep. pop. dem.': 'coree du nord', 'union europeenne': "delegation de l'union europeenne en republique de guinee",
         'saint-siege': 'saint-siege nonciature apostolique', 'cedeao': "communaute economique des etats de l'afrique de l'ouest",
         'congo-brazzaville': 'congo'}
def ekey(name):
    k = norm(re.split(r' \(| · ', name)[0]).replace('’', "'").strip()
    k = k.replace('(', '').replace(')', '')
    return ALIAS.get(k, k)

NONRES = re.compile(r'aucune ambassade r[ée]sidente|non[- ]r[ée]sident|aucune adresse', re.I)
FROM_CITY = re.compile(r'depuis ([A-ZÉ][\wé\- ]+)')

def embassies():
    t = open('site/template.html').read()
    pdf = json.loads('[' + re.search(r'const EMBASSIES=\[(.*?)\n\];', t, re.S).group(1).strip().rstrip(',') + ']')
    rows = {}
    for n, a, tel in pdf:
        typ = re.search(r'\(([^)]*)\)', n)
        typ = typ.group(1) if typ else 'ambassade'
        grp = 'org' if re.search('union européenne|cedeao', n, re.I) else ('cons' if 'consul' in typ else 'amb')
        rows[ekey(n)] = {'n': n, 'ty': typ, 'g': grp, 'a': a, 'tel': ('+224 ' + tel) if tel else '', 'm': '', 'w': '', 'no': 'Guide ONT 2023', 'src': []}
    for f in sorted(glob.glob(RES + 'amb_*.json')):
        for r in load(f)['representations']:
            name = clean(r['pays_ou_organisation']); note = clean(r['note']); k = ekey(name)
            nonres = bool(NONRES.search(note))
            addr = ', '.join(x for x in [clean(r['adresse']), clean(r['quartier']) if clean(r['quartier']) not in clean(r['adresse']) else '', clean(r['commune']) if clean(r['commune']) not in clean(r['adresse']) else ''] if x)
            typ = r['type']; grp = 'org' if typ in ('organisation internationale', 'délégation') else ('cons' if 'consul' in typ else 'amb')
            if nonres:
                if k in rows: continue
                city = FROM_CITY.search(note)
                if not city: continue
                rows[k] = {'n': name, 'ty': 'non résidente', 'g': 'nr', 'a': 'Couvre la Guinée depuis ' + city.group(1).strip(), 'tel': '', 'm': '', 'w': '', 'no': '', 'src': good_urls(r['sources'])[:2]}
                continue
            if not addr and not r['telephone'].strip(): 
                if k not in rows and grp == 'org':
                    rows[k] = {'n': name, 'ty': typ, 'g': grp, 'a': 'Conakry', 'tel': '', 'm': '', 'w': clean(r['site_web']), 'no': note[:160], 'src': good_urls(r['sources'])[:2]}
                continue
            old = rows.get(k, {})
            if k in rows and rows[k]['g'] == 'cons' and grp == 'cons' and name not in rows[k]['n']:
                k = k + '#' + typ
            rows[k] = {'n': old.get('n', name) if old.get('g') != 'cons' else name, 'ty': typ, 'g': grp, 'a': addr or old.get('a', ''),
                       'tel': clean(r['telephone']) or old.get('tel', ''), 'm': clean(r['email']), 'w': clean(r['site_web']),
                       'no': '', 'src': good_urls(r['sources'])[:2]}
    out = sorted(rows.values(), key=lambda e: ({'amb': 0, 'org': 1, 'cons': 2, 'nr': 3}[e['g']], norm(e['n'])))
    return [[e['n'], e['ty'], e['g'], e['a'], e['tel'], e['m'], e['w'], e['no']] for e in out]

# ---------- practical info ----------
INF = [('formalites', 'Formalités et arrivée'), ('sante_securite', 'Santé et sécurité'), ('argent_comm', 'Argent, téléphone, électricité'),
       ('transports', 'Se déplacer'), ('culture', 'Culture et savoir-vivre'), ('climat', 'Climat et itinéraires')]
def infos():
    out = []
    for k, title in INF:
        rubs = [[re.sub(r'\s*\(.*?\)$', '', clean(r['rubrique'])), [[clean(p['titre']), clean(p['texte'])] for p in r['points']],
                 [urlparse(u).netloc.replace('www.', '') + '|' + u for u in good_urls(r['sources'])[:4]]] for r in load(RES + f'inf_{k}.json')['rubriques']]
        out.append([title, rubs])
    return out

# ---------- hotels ----------
HOT = [('conakry_a', 'Conakry'), ('conakry_b', 'Conakry'), ('basse', 'Basse Guinée'), ('moyenne', 'Moyenne Guinée'), ('haute', 'Haute Guinée'), ('forestiere', 'Guinée forestière')]
def hotels():
    seen, out = set(), []
    for k, reg in HOT:
        for h in load(RES + f'hot_{k}.json')['etablissements']:
            nom = clean(h['nom']); ville = clean(h['ville'])
            if re.search(r'universit|résidence universitaire', nom, re.I): continue
            key = norm(nom) + '|' + norm(ville)
            if key in seen: continue
            seen.add(key)
            note = clean(h['note'])
            if re.search(r'meilleur|luxe|incontournable|réput|avis|étoile.*note|prix|tarif|\$|€|GNF', note, re.I): note = ''
            out.append([reg, ville, nom, clean(h['quartier']), h['categorie'], h['gamme'], clean(h['telephone']), note])
    order = {r: i for i, (_, r) in enumerate(HOT)}
    return sorted(out, key=lambda r: (order[r[0]], norm(r[1]), norm(r[2])))

# ---------- lexicons ----------
LEX = [('soussou', 'Soussou'), ('pular', 'Peul (pular)'), ('maninka', 'Malinké'), ('kpelle2', 'Kpèlè (guerzé)'), ('toma', 'Toma (loma)'), ('kissi', 'Kissi')]
# Kissi words come from the curated list in lang/kissi.json (Kebasaa's Kisiei lexicon, CC BY-NC 4.0), each with its status.
KISSI_STATUS = {'B': 'Attesté dans la Bible en kisiei.', 'C': 'Confirmé par un locuteur.',
                'R': "Forme d'un écrit ancien, remise dans l'orthographe actuelle : à confirmer auprès d'un locuteur.",
                'P': 'Relevé par Denise Paulme dans les années 1940, dans sa graphie.'}
def kissi_groups():
    curated = json.loads(open('lang/kissi.json', encoding='utf-8').read())
    return [[g, [[fr, w, KISSI_STATUS[s]] for fr, w, s in items]] for g, items in curated['groups']]

def lexicons():
    out = {}
    for f, name in LEX:
        d = load(RES + f'lex_{f}.json')
        groups = [[re.sub(r'\s*\(.*?\)$', '', clean(s['theme'])), [[clean(e['fr']), clean(e['mot']), clean(e['note'])] for e in s['entrees'] if clean(e['mot'])]]
                  for s in d['sections']]
        groups = [g for g in groups if g[1]] if f != 'kissi' else kissi_groups()
        groups = [[g[0], [e for e in g[1] if not re.search(r'[{}<>]', e[1])]] for g in groups]
        out[name] = {'m': {'autres': clean(d['autres_noms']), 'aire': clean(d['aire']), 'loc': clean(d['locuteurs']), 'ecr': clean(d['ecriture']), 'pron': clean(d['prononciation'])},
                     'g': groups, 's': [urlparse(u).netloc.replace('www.', '') + '|' + u for u in good_urls(d['sources'])[:5]]}
        if f == 'kissi':
            curated = json.loads(open('lang/kissi.json', encoding='utf-8').read())
            out[name]['m']['cred'] = curated['credit']
            out[name]['s'] = curated['sources'] + out[name]['s']
    return out

info = {'leg': legends(), 'emb': embassies(), 'inf': infos(), 'hot': hotels(), 'lex': lexicons()}
json.dump(info, open('site/info.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print({k: len(v) for k, v in info.items()}, len(json.dumps(info, ensure_ascii=False)) // 1024, 'KB')
from collections import Counter
print(Counter(e[2] for e in info['emb']), sum(len(g[1]) for v in info['lex'].values() for g in v['g']))
