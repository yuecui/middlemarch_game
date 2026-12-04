/* Original score for this prototype. No samples, external music, or dependencies. */
const Sound=(()=>{
 let ctx=null, master=null, musicBus=null, fxBus=null, timer=null, enabled=false, volume=.55, scene='menu', duck=false, next=0, measure=0;
 const preferenceKey='middlemarch-sound-v1';
 try{const p=JSON.parse(localStorage.getItem(preferenceKey)||'null');if(p&&Number.isFinite(p.volume))volume=Math.max(0,Math.min(1,p.volume))}catch{}
 const scores={
  menu:{tempo:82,chords:[[48,55,60,64],[45,52,57,60],[41,48,53,57],[43,50,55,59],[48,55,60,64],[40,47,52,55],[41,48,53,57],[43,50,55,59]],melody:[[72,76,74,72],[69,72,76,74],[72,69,65,69],[67,71,74,71],[72,76,79,76],[74,71,67,64],[65,69,72,69],[71,74,72,null]]},
  room:{tempo:76,chords:[[50,57,62,65],[46,53,58,62],[48,55,60,64],[45,52,57,60],[50,57,62,65],[43,50,55,58],[46,53,58,62],[45,52,57,61]],melody:[[65,69,72,69],[70,74,72,65],[67,72,76,72],[69,72,76,69],[65,69,74,72],[70,67,65,62],[65,70,74,70],[69,73,74,null]]},
  grounds:{tempo:96,chords:[[55,62,67,71],[52,59,64,67],[48,55,60,64],[50,57,62,66],[55,62,67,71],[48,55,60,64],[45,52,57,60],[50,57,62,66]],melody:[[79,83,81,79],[76,79,83,81],[76,72,74,76],[78,81,78,74],[79,81,83,86],[84,79,76,72],[76,74,72,69],[74,78,79,null]]}
 };
 const freq=n=>440*2**((n-69)/12);
 function tone(n,t,len,amp,bus,voice='pluck'){
  if(n===null||!ctx||!bus)return;
  const env=ctx.createGain(), osc=ctx.createOscillator();osc.type=voice==='flute'?'sine':'triangle';osc.frequency.value=freq(n);env.gain.setValueAtTime(.0001,t);env.gain.exponentialRampToValueAtTime(Math.max(.0002,amp),t+(voice==='flute'?.06:.012));env.gain.exponentialRampToValueAtTime(.0001,t+len);osc.connect(env);env.connect(bus);osc.start(t);osc.stop(t+len+.02);osc.onended=()=>{osc.disconnect();env.disconnect()};
  if(voice==='pluck'){const harmonic=ctx.createOscillator(),h=ctx.createGain();harmonic.type='sine';harmonic.frequency.value=freq(n)*2;h.gain.setValueAtTime(.0001,t);h.gain.exponentialRampToValueAtTime(Math.max(.0002,amp*.16),t+.009);h.gain.exponentialRampToValueAtTime(.0001,t+Math.min(len,.17));harmonic.connect(h);h.connect(bus);harmonic.start(t);harmonic.stop(t+Math.min(len,.17)+.02);harmonic.onended=()=>{harmonic.disconnect();h.disconnect()}}
 }
 function schedule(){if(!enabled||!ctx||ctx.state!=='running')return;const s=scores[scene]||scores.room,beat=60/s.tempo;if(next<ctx.currentTime)next=ctx.currentTime+.04;while(next<ctx.currentTime+.24){const m=measure%32,bar=Math.floor(m/4),b=m%4,c=s.chords[bar];tone(c[b===0?0:b===1?1:b===2?2:1],next,beat*.86,.048,musicBus);if(b===0||b===2)tone(c[3],next+.025,beat*1.5,.023,musicBus);tone(s.melody[bar][b],next+.045,beat*.82,.046,musicBus,scene==='grounds'?'flute':'pluck');next+=beat;measure++}}
 function levels(){if(!ctx)return;master.gain.setTargetAtTime(enabled?volume:0,ctx.currentTime,.06);musicBus.gain.setTargetAtTime(duck?.33:.77,ctx.currentTime,.14)}
 async function toggle(){if(enabled){enabled=false;levels();clearInterval(timer);timer=null;return true}try{const AC=window.AudioContext||window.webkitAudioContext;if(!AC)return false;if(!ctx){ctx=new AC();master=ctx.createGain();musicBus=ctx.createGain();fxBus=ctx.createGain();master.gain.value=0;musicBus.connect(master);fxBus.connect(master);master.connect(ctx.destination)}await ctx.resume();if(ctx.state!=='running')return false;enabled=true;next=ctx.currentTime+.06;levels();timer=setInterval(schedule,80);schedule();return true}catch{return false}}
 function setScene(s,d){if(scene!==s){scene=s;measure=0}duck=d;levels()}
 function setVolume(v){volume=Math.max(0,Math.min(1,v));levels();try{localStorage.setItem(preferenceKey,JSON.stringify({volume}))}catch{}}
 function fx(k){if(!enabled||!ctx||ctx.state!=='running'||document.hidden)return;const t=ctx.currentTime+.01;if(k==='discovery'){[72,76,79,84].forEach((n,i)=>tone(n,t+i*.08,.23,.08,fxBus))}else if(k==='door'){[55,60].forEach((n,i)=>tone(n,t+i*.095,.18,.045,fxBus))}else if(k==='page'){tone(67,t,.065,.025,fxBus)}}
 document.addEventListener('visibilitychange',()=>{if(!ctx||!enabled)return;if(document.hidden){clearInterval(timer);timer=null;ctx.suspend().catch(()=>{})}else{ctx.resume().then(()=>{if(!enabled)return;next=ctx.currentTime+.05;clearInterval(timer);timer=setInterval(schedule,80);schedule()}).catch(()=>{})}});
 return {get enabled(){return enabled},get volume(){return volume},toggle,setScene,setVolume,fx, status:()=>({enabled,scene,duck,context:ctx?.state||'none',volume})};
})();
