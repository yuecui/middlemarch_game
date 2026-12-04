from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import json
BASE=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':1000})
    errs=[];page.on('pageerror',lambda err:errs.append(str(err)))
    html=(BASE/'index.html').read_text()
    def load(page, snapshot=None):
        # Sandbox browser blocks file:// and localhost navigation. Test same HTML on about:blank,
        # with a storage shim; reload creates a new JS context from serialized storage.
        storage={'middlemarch-demo-ch1-v1':snapshot} if snapshot else {}
        page.evaluate('(initial)=>{const m=new Map(Object.entries(initial));Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}})}',storage)
        page.set_content(html)
    def reload_demo(page):
        snapshot=page.evaluate("localStorage.getItem('middlemarch-demo-ch1-v1')")
        page.close(); new=browser.new_page(viewport={'width':1280,'height':1000});new.on('pageerror',lambda err:errs.append(str(err)));load(new,snapshot);return new
    def dismiss_titles(pg):
        while pg.locator('#titleOverlay').is_visible():
            pg.locator('#titleContinue').click()
    load(page); expect(page.locator('.role')).to_have_count(2)
    page.screenshot(path=str(BASE/'title-preview.png'))
    page.locator('.role').nth(0).click();dismiss_titles(page); expect(page.locator('#quoteText')).to_contain_text('Tipton Grange')
    page.locator('#menuBtn').click();expect(page.locator('.role').nth(1)).to_be_disabled();page.locator('.role').nth(0).click();dismiss_titles(page)
    def advance_until_ready():
        texts=[]
        while page.locator('#dialogue').is_visible():
            texts.append((page.locator('#kind').inner_text(),page.locator('#speaker').inner_text(),page.locator('#quoteText').inner_text(),page.locator('#source').inner_text()))
            page.locator('#next').click()
        dismiss_titles(page)
        return texts
    advance_until_ready();expect(page.locator('#lockStatus')).to_contain_text('Safe point')
    # World-first UI: no sidebar, journal opens only on demand and preserves the current scene.
    assert page.locator('aside').count()==0
    expect(page.locator('#modal')).to_be_hidden()
    page.screenshot(path=str(BASE/'exploration-preview.png'))
    # New scene travel, audio opt-in, and position persistence via the actual UI.
    expect(page.locator('#gameSoundBtn')).to_contain_text('Off')
    page.locator('#gameSoundBtn').click();page.get_by_role('button',name='Enable sound').click()
    expect(page.get_by_role('button',name='Mute sound')).to_be_visible()
    assert page.evaluate('Sound.status().context')=='running'
    page.locator('#closeModal').click();assert page.evaluate('Sound.status().scene')=='room'
    def clickworld(x,y):
        box=page.locator('#world').bounding_box();page.mouse.click(box['x']+x/384*box['width'],box['y']+y/240*box['height'])
    count=page.locator('#count').inner_text()
    clickworld(192,221);expect(page.locator('#interact')).to_contain_text('Go outside',timeout=12000)
    page.locator('#interact').click();expect(page.locator('#locationLabel')).to_contain_text('Estate grounds');assert page.evaluate('Sound.status().scene')=='grounds'
    expect(page.locator('#count')).to_have_text(count);expect(page.locator('#dialogue')).to_be_hidden()
    clickworld(195,171);page.wait_for_timeout(3800);page.screenshot(path=str(BASE/'grounds-preview.png'))
    page.locator('#journalBtn').click();assert page.evaluate('Sound.status().duck') is True;page.locator('#closeModal').click()
    page.locator('#gameSoundBtn').click();page.get_by_role('button',name='Mute sound').click();expect(page.get_by_role('button',name='Enable sound')).to_be_visible();page.locator('#closeModal').click()
    page.locator('#menuBtn').click();expect(page.locator('.role').nth(1)).to_be_enabled();page=reload_demo(page);page.locator('.role').nth(0).click();dismiss_titles(page);expect(page.locator('#locationLabel')).to_contain_text('Estate grounds')
    clickworld(192,91);expect(page.locator('#interact')).to_contain_text('Enter house',timeout=12000);page.locator('#interact').click();expect(page.locator('#locationLabel')).to_contain_text('sitting-room');expect(page.locator('#count')).to_have_text(count)
    print('PASS: outdoor travel and return, preserved progress, storage restore, audio opt-in + scene + duck + mute')
    page.keyboard.press('j');expect(page.locator('#modal')).to_be_visible()
    expect(page.locator('.locked-slot')).to_have_count(41)
    assert page.get_by_text('Cromwell · historical reference',exact=True).count()==0
    page.locator('[data-entry="grange"]').click();expect(page.locator('.evidence-quote')).to_contain_text('Tipton Grange')
    page.get_by_role('button',name='History',exact=True).click();expect(page.locator('.locked-slot')).to_have_count(9)
    page.keyboard.press('j');expect(page.locator('#modal')).to_be_hidden()
    page.keyboard.press('j');page.keyboard.press('Escape');expect(page.locator('#modal')).to_be_hidden()
    assert not page.evaluate('document.querySelector("#main").inert')
    # Narrator's archive: history and backstory only become available after reading.
    page.locator('#archiveBtn').click();expect(page.locator('.archiveQuote')).to_contain_text('Cromwell');page.get_by_role('button',name='Collect & continue').click();page.get_by_role('button',name='Collect & continue').click();page.get_by_role('button',name='Collect & close').click()
    expect(page.locator('#count')).to_have_text('8 / 43')
    def approach(x,y):
        box=page.locator('#world').bounding_box();page.mouse.click(box['x']+x/384*box['width'],box['y']+y/240*box['height']);expect(page.locator('#interact')).to_be_enabled(timeout=12000);page.locator('#interact').click();expect(page.locator('#dialogue')).to_be_visible()
    # Actual canvas movement and interaction; no direct state mutation.
    approach(109,158);expect(page.locator('#speaker')).to_have_text('Celia Brooke');before=page.locator('#quoteText').inner_text();page.keyboard.press('j');expect(page.locator('#modal')).to_be_visible();page.keyboard.press('Escape');assert page.locator('#quoteText').inner_text()==before;page.screenshot(path=str(BASE/'gameplay-preview.png'))
    page.locator('#menuBtn').click();expect(page.locator('.role').nth(1)).to_be_disabled();page=reload_demo(page);expect(page.locator('.role').nth(1)).to_be_disabled();page.locator('.role').nth(0).click();dismiss_titles(page);expect(page.locator('#source')).to_contain_text('q00004')
    d=advance_until_ready();expect(page.locator('#lockStatus')).to_contain_text('switching paused');expect(page.locator('#archiveBtn')).to_be_disabled();assert page.evaluate('portal()===null')
    approach(51,131);d+=advance_until_ready();approach(277,151);d+=advance_until_ready();expect(page.locator('#complete')).to_be_visible()
    assert not any('q00042' in t[3] or 'q00043' in t[3] for t in d)
    assert next(t for t in d if 'q00019' in t[3])[1]=='Dorothea Brooke'
    assert next(t for t in d if 'q00034' in t[3])[1]=='Celia Brooke'
    page.locator('#journalBtn').click();expect(page.get_by_text("Dorothea's reflection",exact=True)).to_be_visible();assert page.get_by_text("Celia's private opinion",exact=True).count()==0
    page.locator('#closeModal').click();page.locator('#finishMenu').click();expect(page.locator('.role').nth(1)).to_be_enabled();page.locator('.role').nth(1).click();dismiss_titles(page);advance_until_ready()
    page.locator('#journalBtn').click();page.get_by_role('button',name='Current character').click();assert page.get_by_text("Dorothea's reflection",exact=True).count()==0;assert page.get_by_text('Cromwell · historical reference',exact=True).count()==0;page.get_by_role('button',name='Shared collection').click();expect(page.get_by_text("Dorothea's reflection",exact=True)).to_be_visible();page.locator('#closeModal').click()
    approach(109,158);c=advance_until_ready();approach(51,131);c+=advance_until_ready();approach(277,151);c+=advance_until_ready();expect(page.locator('#complete')).to_be_visible();expect(page.locator('#count')).to_have_text('19 / 43')
    assert any('q00042' in t[3] and 'PRIVATE' in t[0] for t in c);assert not any(t[3]=='chapter1 · paragraph 44' for t in c)
    page.locator('#journalBtn').click();expect(page.get_by_text("Celia's private opinion",exact=True)).to_be_visible();page.get_by_role('button',name='Backstories',exact=True).click();page.locator('[data-entry="schooling"]').click();expect(page.locator('.evidence-quote')).to_contain_text('Lausanne');page.screenshot(path=str(BASE/'journal-preview.png'))
    page=reload_demo(page);page.locator('.role').nth(1).click();dismiss_titles(page);expect(page.locator('#count')).to_have_text('19 / 43');expect(page.locator('#complete')).to_be_visible()
    assert not errs,errs
    print('PASS: Chapter I legacy features, both character routes, 19/43 discoveries and checkpoint restore')
    # Chapter II: first run Celia, then Dorothea. Tests exercise actual map and buttons.
    page.locator('#nextChapter').click();dismiss_titles(page);expect(page.locator('#chapterLabel')).to_contain_text('CHAPTER 2');expect(page.locator('#locationLabel')).to_contain_text('Dining-room')
    page.screenshot(path=str(BASE/'dinner-exploration.png'))
    page.locator('#archiveBtn').click();expect(page.locator('#modalBody')).to_contain_text('of 3');page.locator('#closeModal').click()
    approach(192,181);expect(page.locator('#speaker')).to_have_text('Mr. Brooke');page.screenshot(path=str(BASE/'dinner-dialogue.png'))
    page.locator('#menuBtn').click();expect(page.locator('.role').nth(0)).to_be_disabled();page=reload_demo(page);expect(page.locator('.role').nth(0)).to_be_disabled();page.locator('.role').nth(1).click();dismiss_titles(page)
    c2=advance_until_ready();expect(page.locator('#locationLabel')).to_contain_text('Drawing-room');expect(page.locator('#lockStatus')).to_contain_text('switching paused')
    assert next(t for t in c2 if 'q00062' in t[3])[1]=='Sir James Chettam';assert next(t for t in c2 if 'q00063' in t[3])[1]=='Sir James Chettam'
    approach(256,180);page.screenshot(path=str(BASE/'drawing-dialogue.png'));c2+=advance_until_ready();expect(page.locator('#sceneTag')).to_have_text('Tea');approach(244,180);c2+=advance_until_ready()
    expect(page.locator('#completeTitle')).to_have_text('Chapter II');expect(page.locator('#nextChapter')).to_be_hidden()
    assert any('Celia thought privately' in t[2] for t in c2);assert not any('q00101' in t[3] or 'Dorothea said to herself' in t[2] for t in c2)
    assert not any('meditating an offer of marriage' in t[2] for t in c2)
    page.locator('#journalBtn').click();page.get_by_role('button',name='Current character').click();expect(page.get_by_text('Celia’s private assessment',exact=True)).to_be_visible();assert page.get_by_text('Dorothea’s first impression of Casaubon',exact=True).count()==0;page.locator('#closeModal').click()
    page.locator('#archiveBtn').click();expect(page.locator('#modalBody')).to_contain_text('of 4');expect(page.locator('.archiveQuote')).to_contain_text('meditating an offer of marriage');page.get_by_role('button',name='Collect & close').click()
    page.locator('#finishMenu').click();expect(page.locator('.role').nth(0)).to_be_enabled();page.locator('.role').nth(0).click();dismiss_titles(page);expect(page.locator('#completeTitle')).to_have_text('Chapter I');page.locator('#nextChapter').click();dismiss_titles(page);approach(192,181);d2=advance_until_ready();approach(256,180);d2+=advance_until_ready();approach(244,180);d2+=advance_until_ready()
    expect(page.locator('#completeTitle')).to_have_text('Chapter II');expect(page.locator('#count')).to_have_text('43 / 43');assert any('q00101' in t[3] for t in d2);assert not any('Celia thought privately' in t[2] for t in d2)
    ids={t[3].split(' · ')[-1] for t in d2+c2 if ' · q' in t[3]};assert ids=={f'q{i:05d}' for i in list(range(47,99))+list(range(101,116))}
    page.locator('#journalBtn').click();page.get_by_role('button',name='History',exact=True).click();page.locator('[data-entry="c2-war"]').click();expect(page.locator('.evidence-quote')).to_contain_text('Peninsular War');page.screenshot(path=str(BASE/'history-journal.png'))
    page=reload_demo(page);page.locator('.role').nth(0).click();dismiss_titles(page);expect(page.locator('#count')).to_have_text('43 / 43');expect(page.locator('#completeTitle')).to_have_text('Chapter II');assert not errs,errs
    print('PASS: Chapter II dinner, drawing-room, tea, 67 quotations, both roles, safe chapter transition, preserved locks across restore, exclusive perspectives, gated archive, 43/43 and deduplication, no browser errors')
    mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);load(mobile);mobile.locator('.role').nth(0).click();dismiss_titles(mobile);assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth');mobile.screenshot(path=str(BASE/'mobile-preview.png'));mobile.locator('#journalBtn').click();expect(mobile.locator('#modal')).to_be_visible();assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth');mobile.locator('#closeModal').click();expect(mobile.locator('#dialogue')).to_be_visible();print('PASS: mobile layout has no horizontal overflow')
    # Exercise actual touch input on the emulated handset (not physical iOS hardware).
    mobile.locator('#next').tap()
    while mobile.locator('#dialogue').is_visible(): mobile.locator('#next').tap()
    box=mobile.locator('#world').bounding_box()
    mobile.touchscreen.tap(box['x']+192/384*box['width'],box['y']+221/240*box['height'])
    expect(mobile.locator('#interact')).to_contain_text('Go outside',timeout=12000)
    mobile.locator('#interact').tap();expect(mobile.locator('#locationLabel')).to_contain_text('Estate grounds');assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth')
    mobile.screenshot(path=str(BASE/'mobile-grounds-preview.png'))
    box=mobile.locator('#world').bounding_box();mobile.touchscreen.tap(box['x']+192/384*box['width'],box['y']+91/240*box['height'])
    expect(mobile.locator('#interact')).to_be_enabled(timeout=12000);mobile.locator('#interact').tap();expect(mobile.locator('#locationLabel')).to_contain_text('sitting-room')
    box=mobile.locator('#world').bounding_box()
    mobile.touchscreen.tap(box['x']+109/384*box['width'],box['y']+158/240*box['height'])
    expect(mobile.locator('#interact')).to_be_enabled(timeout=12000)
    mobile.locator('#interact').tap()
    expect(mobile.locator('#speaker')).to_have_text('Celia Brooke')
    mobile.locator('#journalBtn').tap();expect(mobile.locator('#modal')).to_be_visible()
    mobile.locator('#closeModal').tap();expect(mobile.locator('#dialogue')).to_be_visible()
    mobile.locator('#menuBtn').tap();expect(mobile.locator('.role').nth(1)).to_be_disabled()
    print('PASS: emulated mobile touch: tap-to-walk, interact, journal, return to menu, protected route')
    browser.close()
