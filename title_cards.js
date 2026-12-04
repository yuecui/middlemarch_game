/* Book-style title cards. Metadata only; never reveal literary beats or unlock discoveries. */
const roman=n=>{let result='';for(const [v,s] of [[1000,'M'],[900,'CM'],[500,'D'],[400,'CD'],[100,'C'],[90,'XC'],[50,'L'],[40,'XL'],[10,'X'],[9,'IX'],[5,'V'],[4,'IV'],[1,'I']])while(n>=v){result+=s;n-=v}return result};
const TITLE_MILESTONES={drawing:'Drawing-room',tea:'Tea table'};
let titleQueue=[],shownTitle=null,titleTimer=null;
function bookLabel(book){return `Book ${roman(book.number)} · ${book.title}`}
function titlesAt(scene){
 const s=DATA.scenes[scene];if(!s)return [];
 const book=DATA.bookTitles[s.chapter];if(!book)return [];
 const cards=[{id:`book-${book.number}`,kind:'book',kicker:`Book ${roman(book.number)}`,heading:book.title,subtitle:''},{id:`chapter-${s.chapter}`,kind:'chapter',kicker:bookLabel(book),heading:`Chapter ${roman(s.chapter)}`,subtitle:''}];
 if(TITLE_MILESTONES[s.id])cards.push({id:`scene-${s.id}`,kind:'scene',kicker:`Chapter ${roman(s.chapter)}`,heading:TITLE_MILESTONES[s.id],subtitle:''});
 return cards;
}
function initTitleCards(){
 // Existing saves have already passed their current scene entrance. Do not interrupt them.
 for(const r of Object.values(state.routes))if(!Array.isArray(r.titleSeen)){
  const end=r.mode==='checkpoint'?r.scene-1:Math.min(r.scene,DATA.scenes.length-1);
  r.titleSeen=[...new Set(DATA.scenes.slice(0,end+1).flatMap((_,i)=>titlesAt(i).map(c=>c.id)))];
 }
 $('coverBook').textContent=bookLabel(DATA.bookTitles[DATA.chapters[0]]);
 $('titleContinue').onclick=dismissTitle;
 // Capture so Enter/Escape cannot also advance the underlying text or return to menu.
 window.addEventListener('keydown',e=>{
  if(activeModal!=='title')return;
  e.stopImmediatePropagation();
  if(['Enter','Escape',' ','Tab'].includes(e.key)){e.preventDefault();if(e.key!=='Tab'&&!e.repeat)dismissTitle();}
  else if(keymap[e.key.toLowerCase()]||['e','j'].includes(e.key.toLowerCase()))e.preventDefault();
 },true);
 $('titleOverlay').addEventListener('click',e=>{if(e.target===$('titleOverlay'))dismissTitle()});
 save();
}
function showEntryTitles(){
 const r=route();if(!r||r.complete||r.mode==='checkpoint'||activeModal)return false;
 titleQueue=titlesAt(r.scene).filter(c=>!r.titleSeen.includes(c.id));if(!titleQueue.length)return false;
 keys.clear();path=[];activeModal='title';$('main').inert=true;document.querySelector('.top').inert=true;
 showNextTitle();return true;
}
function showNextTitle(){
 clearTimeout(titleTimer);shownTitle=titleQueue.shift();
 if(!shownTitle){$('titleOverlay').hidden=true;activeModal='';$('main').inert=false;document.querySelector('.top').inert=false;syncSound();(currentBeat()?$('next'):$('world')).focus({preventScroll:true});return}
 const card=$('transitionCard');card.dataset.kind=shownTitle.kind;
 $('titleKicker').textContent=shownTitle.kicker;$('titleHeading').textContent=shownTitle.heading;
 $('titleSubtitle').textContent=shownTitle.subtitle;$('titleSubtitle').hidden=!shownTitle.subtitle;
 $('titlePerspective').textContent=`Through the eyes of ${roleName(state.active)}`;
 $('titleOverlay').hidden=false;$('titleContinue').focus({preventScroll:true});syncSound();
 // Only lightweight location transitions advance automatically. Book/chapter cards are reader-paced.
 if(shownTitle.kind==='scene')titleTimer=setTimeout(dismissTitle,3000);
}
function dismissTitle(){if(activeModal!=='title'||!shownTitle)return;clearTimeout(titleTimer);if(!route().titleSeen.includes(shownTitle.id))route().titleSeen.push(shownTitle.id);save();showNextTitle();}
