from pathlib import Path
import json
from playwright.sync_api import sync_playwright, expect
BASE=Path(__file__).parent
html=(BASE/'index.html').read_text()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);errs=[]
 def load(snapshot=None,mobile=False):
  pg=b.new_page(viewport={'width':390,'height':844} if mobile else {'width':1280,'height':900},is_mobile=mobile,has_touch=mobile)
  pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.evaluate('(s)=>{let m=new Map(s?[["middlemarch-demo-ch1-v1",s]]:[]);Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v))}})}',snapshot)
  pg.set_content(html);return pg
 def snapshot(pg):return pg.evaluate("localStorage.getItem('middlemarch-demo-ch1-v1')")
 pg=load();expect(pg.locator('#coverBook')).to_have_text('Book I · MISS BROOKE');pg.screenshot(path=str(BASE/'cover-preview.png'))
 pg.locator('.role').nth(0).click();expect(pg.locator('#titleHeading')).to_have_text('MISS BROOKE');expect(pg.locator('#titleKicker')).to_have_text('Book I');expect(pg.locator('#titlePerspective')).to_contain_text('Dorothea Brooke');pg.wait_for_timeout(500);pg.screenshot(path=str(BASE/'book-preview.png'))
 assert pg.evaluate("document.querySelector('#main').inert and activeModal==='title'".replace(' and ',' && '));assert pg.evaluate('route().read.length===0 && state.global.length===0')
 pg.keyboard.press('j');pg.keyboard.press('e');assert pg.evaluate("activeModal==='title' && route().beat===0")
 pg.keyboard.press('Enter');expect(pg.locator('#titleHeading')).to_have_text('Chapter I');assert pg.evaluate('route().beat===0');pg.wait_for_timeout(500);pg.screenshot(path=str(BASE/'chapter1-preview.png'))
 # Reload before acknowledging Chapter I: resume the pending card but never replay Book I.
 snap=snapshot(pg);pg.close();pg=load(snap);pg.locator('.role').nth(0).click();expect(pg.locator('#titleHeading')).to_have_text('Chapter I');pg.keyboard.press('Escape');expect(pg.locator('#titleOverlay')).to_be_hidden();assert pg.evaluate('route().beat===0 && !document.querySelector("#main").inert');pg.locator('#menuBtn').click();pg.locator('.role').nth(0).click();expect(pg.locator('#titleOverlay')).to_be_hidden();pg.close()
 # Chapter I checkpoint fixture, valid completed scene progress, for migration and Chapter II entry.
 data=json.loads((BASE/'chapter1.json').read_text());D=data['roles'][0]['id'];C=data['roles'][1]['id'];read=[x['id'] for s in data['scenes'] for x in s['beats'] if D in x['visibleTo']];known=list(dict.fromkeys(i for s in data['scenes'] for x in s['beats'] if D in x['visibleTo'] for i in x['unlock']))
 fixture={'version':1,'active':D,'protectedRole':None,'routes':{D:{'scene':4,'beat':0,'mode':'checkpoint','known':known,'read':read,'pos':{'x':269,'y':135},'area':'room','complete':False}},'global':known,'archive':0}
 pg=load(json.dumps(fixture));pg.locator('.role').nth(0).click();expect(pg.locator('#titleOverlay')).to_be_hidden();pg.locator('#nextChapter').click();expect(pg.locator('#titleHeading')).to_have_text('Chapter II');assert pg.evaluate('route().titleSeen.includes("chapter-1") && !route().titleSeen.includes("chapter-2")');pg.wait_for_timeout(500);pg.screenshot(path=str(BASE/'chapter2-preview.png'));pg.locator('#titleContinue').click();expect(pg.locator('#titleOverlay')).to_be_hidden()
 # Complete dinner via the actual UI to exercise milestone transition.
 box=pg.locator('#world').bounding_box();pg.mouse.click(box['x']+192/384*box['width'],box['y']+181/240*box['height']);expect(pg.locator('#interact')).to_be_enabled(timeout=12000);pg.locator('#interact').click()
 while pg.locator('#dialogue').is_visible():pg.locator('#next').click()
 expect(pg.locator('#titleHeading')).to_have_text('Drawing-room');pg.wait_for_timeout(450);pg.screenshot(path=str(BASE/'milestone-preview.png'));expect(pg.locator('#titleOverlay')).to_be_hidden(timeout=5000);assert pg.evaluate('route().titleSeen.includes("scene-drawing") && state.protectedRole===state.active');pg.close()
 # Independent first-entry cards and tap interaction on emulated mobile.
 pg=load(mobile=True);pg.locator('.role').nth(1).tap();expect(pg.locator('#titlePerspective')).to_contain_text('Celia Brooke');pg.locator('#titleContinue').tap();expect(pg.locator('#titleHeading')).to_have_text('Chapter I');pg.wait_for_timeout(500);pg.screenshot(path=str(BASE/'mobile-title-preview.png'));assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth');pg.locator('#titleContinue').tap();expect(pg.locator('#titleOverlay')).to_be_hidden();expect(pg.locator('#dialogue')).to_be_visible();assert not errs,errs;b.close()
 print('PASS: cover, Book/Chapter cards, keyboard/touch dismissal, input isolation, pending-card reload, no repeated titles, legacy migration, Chapter II, automatic milestone, independent roles, mobile layout, no JS errors')
