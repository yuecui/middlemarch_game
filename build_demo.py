#!/usr/bin/env python3
"""Compile the chapter-one vertical slice from the supplied TEI XML; no network."""
import argparse, json, re, hashlib
from pathlib import Path
from xml.etree import ElementTree as ET
BASE=Path(__file__).resolve().parent
XMLID='{http://www.w3.org/XML/1998/namespace}id'
D='spk-dorothea-brooke'; C='spk-celia-brooke'
def txt(e): return ''.join(e.itertext()).strip()
def main(src, out):
    root=ET.parse(src).getroot()
    chapter=root.find('.//div[@type="chapter"][@n="1"]')
    assert chapter is not None
    paragraphs=chapter.findall('p')
    quotes={q.get(XMLID):q for q in chapter.iter('quotation')}
    names={p.get(XMLID):p.findtext('persName[@type="canonical"]') for p in root.findall('.//listPerson/person')}
    # Human-reviewed overrides only for this demo; never change input XML.
    corrections={'q00019':D,'q00034':C}
    entries={}; scenes=[]
    def excerpt(p, start=None, end=None):
        s=txt(paragraphs[p-1]); a=s.index(start) if start else 0; b=s.index(end,a)+len(end) if end else len(s)
        return s[a:b]
    def narration(id,p,start=None,end=None,owner=None,unlock=()):
        return {'id':id,'kind':'thought' if owner else 'narration','speaker':owner,'text':excerpt(p,start,end),'source':f'chapter1 · paragraph {p}', 'visibleTo':[owner] if owner else [D,C], 'unlock':list(unlock)}
    def q(n, unlock=()):
        id=f'q{n:05d}'; e=quotes[id]; original=e.get('who').lstrip('#'); speaker=corrections.get(id, original); thought=n in (42,43)
        return {'id':id,'kind':'thought' if thought else 'dialogue','speaker':speaker,'text':txt(e),'source':f'chapter1 · {id}', 'visibleTo':[C] if thought else [D,C], 'unlock':list(unlock), 'annotation':{'originalWho':original,'source':e.get('source'),'cert':e.get('cert'),'corrected':id in corrections}}
    def collect(id,category,title,evidence,scope='character'):
        entries[id]={'id':id,'category':category,'title':title,'scope':scope,'evidence':evidence}
    def ev(p,start=None,end=None): return {'text':excerpt(p,start,end),'source':f'chapter1 · paragraph {p}'}
    def eq(n): return {'text':txt(quotes[f'q{n:05d}']),'source':f'chapter1 · q{n:05d}'}
    collect('dorothea','Characters','Dorothea Brooke',ev(1,'She was usually spoken of','more common-sense.'))
    collect('celia','Characters','Celia Brooke',ev(1,'She was usually spoken of','more common-sense.'))
    collect('uncle','Characters','Mr. Brooke — family guardian',eq(6))
    collect('poincon','Characters','Madame Poincon — mentioned',eq(9))
    collect('grange','Places','Tipton Grange · fictional setting',ev(2,end='uncertain vote.'))
    collect('school','Backstories','The village infant school',ev(10,'Early in the day','in the village,'))
    collect('mother','Backstories',"Their mother's jewels",eq(4))
    collect('jewels','Story events','The jewel-box is opened',ev(20,end='on the table.'))
    collect('emeralds','Story events','The emerald ring and bracelet',eq(35))
    collect('sisters','Relationships','The Brooke sisters',eq(22))
    collect('reconcile','Story events','The sisters reconcile',ev(49,end='caressingly.'))
    collect('d-reflection','Perspectives',"Dorothea's reflection",ev(44,'Dorothea too was unhappy'))
    collect('c-reflection','Perspectives',"Celia's private opinion",eq(43))
    collect('cromwell','History','Cromwell · historical reference',ev(1,'and there was even an ancestor','respectable family estate.'),'narrator')
    collect('ancestor','Backstories','The Brooke family ancestry',ev(1,'The pride of being ladies','respectable family estate.'),'narrator')
    collect('schooling','Backstories',"The sisters' childhood education",ev(1,'With all this,'),'narrator')
    collect('lausanne','Places','Lausanne · real place',ev(1,'With all this,'),'narrator')
    collect('catholic','History',"Mr. Peel and the Catholic question · historical reference",ev(3,'She was regarded as an heiress;'),'narrator')
    collect('income','Backstories','The Brooke family inheritance',ev(3,'She was regarded as an heiress;'),'narrator')
    # An excerpt is shown before its evidence is awarded. Shared evidence is deduplicated by ID.
    opening=[narration('home',2,end='uncertain vote.',unlock=['grange']),narration('intro',10,end='(a kind of work which she delighted in),',unlock=['school'])]
    # 39 spoken quotation fragments + two explicitly private thought fragments.
    u={4:['celia','dorothea','mother'],6:['uncle'],9:['poincon'],22:['sisters'],35:['emeralds'],43:['c-reflection']}
    def qq(n): return q(n,u.get(n,()))
    s1=[qq(n) for n in range(4,14)]
    s2=[narration('open-box',20,end='on the table.',unlock=['jewels'])]
    for n in range(14,42):
        if n==28: s2.append(narration('sunlight',33,start='She was opening some ring-boxes,'))
        s2.append(qq(n))
        if n==32:s2.append(narration('d-thought',36,start='All the while',owner=D))
        if n==38:s2.append(narration('d-gems',40,start='She thought',owner=D))
    s3=[narration('d-after',44,start='Dorothea too was unhappy',owner=D,unlock=['d-reflection']),narration('c-after',45,owner=C),qq(42),qq(43),narration('tapestry',47),qq(44),narration('reconciliation',49,end='caressingly.',unlock=['reconcile'])]
    scenes=[{'id':'opening','trigger':'start','beats':opening}, {'id':'conversation','trigger':'sister','beats':s1}, {'id':'jewels','trigger':'cabinet','beats':s2}, {'id':'reflection','trigger':'plans','beats':s3}]
    archive=[narration('archive-ancestry',1,'The pride of being ladies','respectable family estate.',unlock=['ancestor','cromwell']),narration('archive-schooling',1,'With all this,',unlock=['schooling','lausanne']),narration('archive-inheritance',3,'She was regarded as an heiress;',unlock=['income','catholic'])]
    # Character evidence must be shown before unlocking; both initial names are visible on the selection screen.
    for id in ('dorothea','celia'): entries[id]['evidence']=eq(4)
    data={'version':1,'chapter':1,'book':'Book I · Miss Brooke','title':'Middlemarch: A Web of Lives','source':{'edition':'George Eliot, Middlemarch (1878 Cabinet Edition; 1871–72)','credit':'George Eliot Archive, edited by Beverley Park Rilett','license':'CC BY-NC-SA 4.0','sha256':hashlib.sha256(src.read_bytes()).hexdigest()},'roles':[{'id':D,'name':names[D]},{'id':C,'name':names[C]}],'scenes':scenes,'archive':archive,'collection':entries,'corrections':corrections}
    all_beats=[b for s in scenes for b in s['beats']]+archive
    assert len({b['id'] for b in all_beats})==len(all_beats)
    assert {b['id'] for b in all_beats if b['id'].startswith('q')}==set(quotes)
    assert all(x in entries for b in all_beats for x in b['unlock'])
    assert set(entries)=={x for b in all_beats for x in b['unlock']}
    out.mkdir(parents=True,exist_ok=True)
    (out/'chapter1.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    from chapter2 import compile_chapter2
    ch2=compile_chapter2(root)
    (out/'chapter2.json').write_text(json.dumps(ch2,ensure_ascii=False,indent=2),encoding='utf-8')
    # Keep the existing Chapter 1 export byte-identical; compose the two manifests at build time.
    data['scenes']=[dict(s,chapter=1,area='room') for s in data['scenes']]+ch2['scenes']
    data['archive']=[dict(b,availableAfterChapter=0) for b in data['archive']]+[dict(b,availableAfterChapter=2) for b in ch2['archive']]
    data['collection'].update(ch2['collection']);data['corrections'].update(ch2['corrections']);data['characters']=data['roles']+ch2['characters'];data['chapters']=[1,2]
    assert len({b['id'] for s in data['scenes'] for b in s['beats']})==sum(len(s['beats']) for s in data['scenes'])
    assert set(data['collection'])=={i for b in [b for s in data['scenes'] for b in s['beats']]+data['archive'] for i in b['unlock']}
    # Publish only the book/chapter labels of implemented chapters; no future spoilers.
    data['bookTitles']={str(c.get('n')):{'number':int(book.get('n')),'title':txt(book.find('head'))} for book in root.findall('.//body//div[@type="book"]') if book.get('n') for c in book.findall('div[@type="chapter"]') if int(c.get('n')) in data['chapters']}
    template=(BASE/'index.template.html').read_text(); css=(BASE/'style.css').read_text(); js=(BASE/'game.js').read_text()
    html=template.replace('/*__CSS__*/',css).replace('/*__DATA__*/',json.dumps(data,ensure_ascii=False).replace('</','<\\/')).replace('/*__AUDIO__*/',(BASE/'audio.js').read_text()).replace('/*__ART__*/',(BASE/'scene_art.js').read_text()).replace('/*__TITLES__*/',(BASE/'title_cards.js').read_text()).replace('/*__JS__*/',js)
    (out/'index.html').write_text(html,encoding='utf-8')
    print(f'{sum(b["id"].startswith("q") for s in data["scenes"] for b in s["beats"])} quotation fragments, {len(data["collection"])} collectible entries, {len(data["scenes"])} scene groups')
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('xml',type=Path); ap.add_argument('--out',type=Path,default=BASE); a=ap.parse_args(); main(a.xml,a.out)
