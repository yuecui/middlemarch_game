"""Curated Chapter 2 scene manifest. Extracted text, not newly authored dialogue."""
XMLID='{http://www.w3.org/XML/1998/namespace}id'
D='spk-dorothea-brooke'; C='spk-celia-brooke'; B='spk-arthur-brooke'; J='spk-james-chettam'; E='spk-edward-casaubon'
def compile_chapter2(root):
    chapter=root.find('.//div[@type="chapter"][@n="2"]')
    ps=chapter.findall('p'); qs={e.get(XMLID):e for e in chapter.iter('quotation')}
    corrections={'q00062':J,'q00063':J}
    def extract(p,start=None,end=None):
        s=''.join(ps[p-1].itertext()).strip(); a=s.index(start) if start else 0; b=s.index(end,a)+len(end) if end else len(s); return s[a:b]
    def n(id,p,start=None,end=None,owner=None,vis=None,unlock=()):
        return dict(id='c2-'+id,kind='thought' if owner else 'narration',speaker=owner,text=extract(p,start,end),source=f'chapter2 · paragraph {p}',visibleTo=vis if vis is not None else ([owner] if owner else [D,C]),unlock=list(unlock))
    def q(num,vis=None,unlock=()):
        id=f'q{num:05d}'; e=qs[id]; orig=e.get('who').lstrip('#'); return dict(id=id,kind='dialogue',speaker=corrections.get(id,orig),text=''.join(e.itertext()).strip(),source=f'chapter2 · {id}',visibleTo=vis if vis is not None else [D,C],unlock=list(unlock),annotation=dict(originalWho=orig,source=e.get('source'),cert=e.get('cert'),corrected=id in corrections))
    entries={}
    def add(id,category,title,b,scope='character'):
        entries[id]=dict(id=id,category=category,title=title,scope=scope,evidence={'text':b['text'],'source':b['source']})
    # Each evidence passage is encountered before it is unlocked; q47 has an unmatched quote in the input and is preserved.
    specs=[('c2-davy','History','Sir Humphry Davy · historical person',48),('c2-wordsworth','History','William Wordsworth · historical person',48),('c2-cambridge','Places','Cambridge · real place, mentioned',48),('c2-brooke-travels','Backstories','Mr. Brooke’s Cambridge recollection',48),('c2-james','Characters','Sir James Chettam · met',50),('c2-farming','Story events','Agricultural improvement',50),('c2-smith','History','Adam Smith · historical person',56),('c2-war','History','The Peninsular War · literary reference',56),('c2-casaubon','Characters','Edward Casaubon · met',58),('c2-research','Backstories','Casaubon’s scholarly work',58),('c2-horse','Story events','The offer of a horse',60),('c2-wilberforce','History','William Wilberforce · historical person',71),('c2-documents','Backstories','Mr. Brooke’s collection of documents',75),('c2-secretary','Story events','Dorothea offers to sort the papers',79),('c2-locke','History','John Locke · historical person',84),('c2-pamphlet','Backstories','Biblical Cosmology',96),('c2-tea','Relationships','Casaubon intervenes in the conversation',113)]
    unlocks={}
    for id,cat,title,num in specs:
        add(id,cat,title,q(num)); unlocks.setdefault(num,[]).append(id)
    d_initial=n('admiration',10,start='Dorothea said to herself',owner=D,unlock=['c2-d-admiration','c2-waldenses'])
    add('c2-d-admiration','Perspectives','Dorothea’s first impression of Casaubon',d_initial);add('c2-waldenses','History','The Waldenses · religious history reference',d_initial)
    c_private=n('celia-private',46,owner=C,unlock=['c2-c-private']);add('c2-c-private','Perspectives','Celia’s private assessment',c_private)
    d_tea=n('tea-thought',59,owner=D,unlock=['c2-d-tea']);add('c2-d-tea','Perspectives','Dorothea’s response at the tea-table',d_tea)
    # Celia is not explicitly placed at the tea-table during Dorothea's exchange. Present only the reported conversation involving Celia.
    c_end=n('celia-tea',63,end='asked whether Miss Brooke disliked London.',vis=[C],unlock=['c2-london']);add('c2-london','Places','London · real place, mentioned',c_end)
    dinner=[]
    context=n('dinner-context',1,start='said Mr. Brooke, over the soup',end="Davy's Agricultural Chemistry.",unlock=['c2-dinner','uncle'])
    add('c2-dinner','Story events','Dinner at Tipton Grange',context)
    for num in range(47,83):
        dinner.append(q(num,unlock=unlocks.get(num,[])))
        if num==47:dinner.append(context)
        if num==48:dinner.append(n('d-initial',2,owner=D))
        if num==54:dinner.append(n('d-brother',6,owner=D));dinner.append(n('observed',7))
        if num==58:dinner.append(d_initial)
        if num==61:dinner.append(n('d-riding',12,start='said Dorothea, urged',owner=D))
        if num==65:dinner.append(n('c-dinner',14,start='feeling afraid',end='above her necklace.',owner=C))
        if num==69:dinner.append(n('d-annoyance',18,start='At this moment',end='Mr. Casaubon?',owner=D))
        if num==82:dinner.append(n('d-hurt',29,owner=D))
    drawing=[n('drawing-intro',30)]+[q(i,unlock=unlocks.get(i,[])) for i in range(83,99)]+[c_private]
    tea=[n('tea-intro',47,end='came to sit down by her,',vis=[D])]
    for num in range(101,116):
        if num==112:tea.append(n('casaubon-arrives',57,vis=[D]))
        tea.append(q(num,vis=[D],unlock=unlocks.get(num,[])))
        if num==113:tea.append(d_tea)
    tea.append(c_end)
    # This is narration about James, not information the sisters have been shown to know.
    archive=[n('james-motives',62,vis=[],unlock=['c2-james-motives'])];add('c2-james-motives','Perspectives','Sir James’s private expectations',archive[0],'narrator')
    scenes=[dict(id='dinner',chapter=2,area='dining',trigger='dinner',beats=dinner),dict(id='drawing',chapter=2,area='drawing',trigger='sister',beats=drawing),dict(id='tea',chapter=2,area='tea',trigger='tea',beats=tea)]
    allb=[b for s in scenes for b in s['beats']]+archive
    assert {b['id'] for b in allb if b['id'].startswith('q')}==set(qs)
    assert len({b['id'] for b in allb})==len(allb)
    assert set(entries)=={i for b in allb for i in b['unlock'] if i!='uncle'}
    return dict(chapter=2,scenes=scenes,archive=archive,collection=entries,corrections=corrections,characters=[{'id':id,'name':root.find(f'.//person[@{{http://www.w3.org/XML/1998/namespace}}id="{id}"]/persName[@type="canonical"]').text} for id in [B,J,E]])
