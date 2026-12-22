/* ===== quest_engine.js: 3段のクエスト(見る→読む→気づく)の共通部品(2026-12-22)。
 マップ部屋のページの、非同期の即時関数の末尾に埋め込む(quest_patch.py)。
 前提(ページ側): px,py,pa(let)、spots(x,y,a,src)、el()、拡大表示 #lb(class 'on')、AU(Web Audio)。
 設定 CFG: {id, boards:[板のファイル名], s1:{kind:'art'|'dai'}, s2:{board}, s3:{kind:'anomaly'|'flag', at:{src}|{x,y,a}},
  beacon:'bell'|'pulse'|'soil', text:[3段の目的], go:[3つのボタン名], hint:[3つ], say:[3段の幽霊の一言], idle:[待っている間の声かけ]} ===== */
(function(){
const CFG=__CFG__;
const st=document.createElement('style');st.textContent=`#quest{position:fixed;left:14px;top:64px;width:min(270px,70vw);background:#000a;border:1px solid #fff3;border-radius:8px;padding:8px 12px;z-index:5;color:#eee;font-family:'Yu Gothic','Hiragino Sans',sans-serif;text-shadow:0 1px 3px #000}
#quest .qs{display:flex;gap:8px;font-size:12px;color:#8a806a}#quest .qs span.on{color:#ffe9a8;font-weight:600}#quest .qs span.done{color:#9fcf9a}#quest .qs span.done::before{content:'✓ '}
#quest p{margin:6px 0;font-size:13px;line-height:1.5;color:#eadcc0}#quest .qb{display:flex;gap:8px}#quest button{background:#0007;color:#f0d9a8;border:1px solid #fff4;border-radius:14px;padding:3px 11px;font-size:12px;cursor:pointer}
#quest.fin{opacity:.55}#qwhisper{position:fixed;left:30px;bottom:150px;max-width:280px;background:#fffffff5;color:#222;font:14px/1.55 system-ui,sans-serif;padding:9px 14px;border-radius:14px;box-shadow:0 2px 14px #0007;opacity:0;transition:opacity .3s;z-index:60;pointer-events:none}`;
document.head.appendChild(st);
const root=document.createElement('div');root.id='quest';root.innerHTML='<div class="qs"><span data-s="0">① 見る</span><span data-s="1">② 読む</span><span data-s="2">③ 気づく</span></div><p id="qt"></p><div class="qb"><button id="qgo"></button><button id="qsnd">♪ しるべ: あり</button></div>';document.body.appendChild(root);
const wh=document.createElement('div');wh.id='qwhisper';document.body.appendChild(wh);
const $=id=>document.getElementById(id);

// ---- 収集型(異変を見つけるクエスト): 遭遇(視界に入った)→ 幽霊のコメント → 1つ達成。3段のクエストの代わりに使う ----
if(CFG.collect){
 const C=CFG.collect,ids=C.ids,found=new Set(),NONE=CFG.none||[];let waitT=performance.now(),noneN=0,fin=false,lastClose=0;
 let wT2=0;const whisper=(tx,ms)=>{wh.textContent=tx;wh.style.opacity=1;clearTimeout(wT2);wT2=setTimeout(()=>{wh.style.opacity=0;},(ms||7000)+2500);}; // 下の共通の whisper は、この後ろで定義されるので、ここで使えない(定義前に呼ぶと落ちる)
 window.ANOM_QUEST=true;window.ANOM_EXCLUDE=C.exclude||[];window.ANOM_FOUND=found;
 root.innerHTML='<div class="qs"><span class="on">異変を見つけよう　<b id="qn"></b></span></div><p id="qt"></p><div id="ql" style="display:grid;grid-template-columns:1fr 1fr;gap:3px 10px;font-size:12px;color:#8a806a"></div>';
 const ui=()=>{$('qn').textContent=found.size+' / '+ids.length;
  $('qt').textContent=fin?'ぜんぶ見つけた。鑑賞ノートは、あなたの記憶の中に。':C.text;
  $('ql').innerHTML=ids.map(i=>found.has(i)?'<span style="color:#9fcf9a">✓ '+C.titles[i]+'</span>':'<span>？</span>').join('');root.classList.toggle('fin',fin);};
 // 作品小窓を閉じた時、その作品に結びついた異変を始める(結びつきは、異変の写真の1枚目。写真のないものは CFG.collect.trigger で指定)
 const base=f=>decodeURIComponent(f||'').split('/').pop();
 let trigM=null;const trig=()=>{if(trigM)return trigM;const evs=(window.ANOM_SEED||{}).events;if(!evs)return {};trigM={};for(const id of ids){const ev=evs.find(x=>x.id===id);const f=(C.trigger&&C.trigger[id])||(ev&&ev.photos&&ev.photos[0]&&base(ev.photos[0]));if(f)(trigM[f]=trigM[f]||[]).push(id);}return trigM;}; // 異変の素.js は、ページの後ろで読まれるので、使う時に作る
 const lbx=$('lb');let openF=null,openT=0;const READ_MS=5000; // 小窓を、この時間以上開いていた(読んで見た)時だけ、異変が始まる
 new MutationObserver(()=>{const on=lbx.classList.contains('on');
  if(on&&!openF){const im=lbx.querySelector('img'),m=(decodeURIComponent(im&&im.src||'').match(/(IMG_[^/]*?\.jpe?g)/i)||[])[1];openF=m||'?';openT=performance.now();}
  else if(!on&&openF){const f=openF,read=performance.now()-openT>=READ_MS;openF=null;lastClose=performance.now();if(read)setTimeout(()=>{
    const mine=(trig()[f]||[]).filter(id=>!found.has(id));let started=false;
    for(const id of mine)if(window.ANOM_TRIGGER&&window.ANOM_TRIGGER(id)){started=true;break;}
    if(started||fin)return;
    // 何も起きなかった時も、幽霊が一言返す(黙ったままだと、壊れているように見えるため)
    if(mine.length){whisper('いまは、ほかのことが起きているみたい。少し待って、また開いてみて。',6000);return;}
    const its=(window.MAZE&&MAZE.items)||[];let near=1e9;
    for(const g in trig()){if(!trig()[g].some(id=>!found.has(id)))continue;const it=its.find(i=>base(i.img)===g);if(it)near=Math.min(near,Math.hypot(it.x-px,it.y-py));}
    whisper(near<8?'この作品は、静かだね。…でも、近くの作品が、気になるよ。':'この作品は、静かだね。ほかの作品も、開いてみよう。',6500);},400);}}).observe(lbx,{attributes:true,attributeFilter:['class']});
 window.ANOM_ON_START=()=>{waitT=performance.now();};
 window.ANOM_ON_FOUND=a=>{const id=a&&a.ev&&a.ev.id;if(!ids.includes(id)||found.has(id))return;found.add(id);waitT=performance.now();noneN=0;ui();
  if(found.size===ids.length){fin=true;ui();setTimeout(()=>whisper(C.final,8000),6500);}};
 setInterval(()=>{if(fin||document.hidden||$('lb').classList.contains('on')||noneN>=NONE.length)return;
  if(performance.now()-waitT<(noneN?70000:50000))return;whisper(NONE[noneN],7000);noneN++;waitT=performance.now();},4000);
 ui();return;}
let step=0,seen=[],said={},lastSay=0,sayN=0,lastAct=performance.now(),beacon=true,wT=0,s1src=null,anomSeen=0,anomFound=0,remN=0;
let waitT=0,noneN=0; // 3段目で、何も起きない間の合図用(段に入った時刻/最後に何かが起きた時刻、出したヒントの数)
const NONE=CFG.none||['まだ何も起きてないみたい。異変は、この1点の前とは限らないよ。止まって、ほかの壁もゆっくり見てみて。','起きる前に、ちいさな音やひとことがあることも。耳をすませて、画面のすみまで見てみて。','終わったあとかもしれないよ。ひとつ終わると、また次が来る。あわてないで。'];
const whisper=(t,ms)=>{wh.textContent=t;wh.style.opacity=1;clearTimeout(wT);wT=setTimeout(()=>{wh.style.opacity=0;},ms||7000);};
function say(key,t,force){const n=performance.now();if(said[key])return;if(!force){if(n-lastSay<22000||sayN>=12)return;}lastSay=n;sayN++;said[key]=1;whisper(t);}
const isBoard=f=>CFG.boards.includes(f);
function ui(){root.classList.toggle('fin',step>=3);root.querySelectorAll('.qs span').forEach(s=>{const i=+s.dataset.s;s.className=step>i?'done':step===i?'on':'';});
 if(step>=3){$('qt').textContent='見つけた。鑑賞ノートは、あなたの記憶の中に。';$('qgo').style.display='none';$('qsnd').style.display='none';}
 else{$('qt').textContent=CFG.text[step];$('qgo').textContent=CFG.go[step];}}
function target(){if(step>=3)return null;
 if(step===0){if(CFG.s1.kind==='dai')return CFG.s1.at;let b=null,bd=1e9;for(const sp of spots){const f=(sp.src||'').split('/').pop();if(!sp.src||isBoard(f))continue;const d=Math.hypot(sp.x-px,sp.y-py)+(seen.includes(f)?1000:0);if(d<bd){bd=d;b=sp;}}return b;}
 if(step===1)return spots.find(sp=>(sp.src||'').endsWith(CFG.s2.board))||null;
 if(CFG.s3.at.src){const sp=(s1src&&CFG.s3.at.src==='s1')?spots.find(q=>(q.src||'').endsWith(s1src)):spots.find(q=>(q.src||'').endsWith(CFG.s3.at.src));return sp||null;}
 return CFG.s3.at;}
function go(){const t=target();if(!t)return;px=t.x;py=t.y;pa=t.a;if(typeof pitch!=='undefined')pitch=0;lastAct=performance.now();whisper(CFG.hint[step],6000);}
function chime(n){} // 段をこなした合図の音は鳴らさない(ゲーム的なアラームは入れない)
function ping(){const A=AU.A;if(!A||!AU.on||!beacon||step>=3||document.hidden||$('lb').classList.contains('on'))return;
 if(step===2&&CFG.s3.kind==='anomaly')return; // 3段目(待つ)は、しるべを止める(幽霊の声かけも控える)
 const t=target();if(!t)return;const wx=t.wx!==undefined?t.wx:t.x,wy=t.wy!==undefined?t.wy:t.y,d=Math.hypot(wx-px,wy-py);if(d<1.2)return;
 let rel=Math.atan2(wy-py,wx-px)-pa;rel=Math.atan2(Math.sin(rel),Math.cos(rel));const front=Math.cos(rel)>0,vol=.03+.11*Math.max(0,1-d/22),t0=A.currentTime;
 const pn=A.createStereoPanner?A.createStereoPanner():null,g=A.createGain();let src,dur;
 if(CFG.beacon==='soil'){src=A.createBufferSource();const b=A.createBuffer(1,A.sampleRate*.5,A.sampleRate),dd=b.getChannelData(0);for(let i=0;i<dd.length;i++)dd[i]=Math.random()*2-1;src.buffer=b;const f=A.createBiquadFilter();f.type='bandpass';f.frequency.value=front?420:260;f.Q.value=1.2;src.connect(f);f.connect(g);dur=.5;}
 else{src=A.createOscillator();src.type='sine';src.frequency.value=CFG.beacon==='pulse'?(front?330:220):(front?740:440);src.connect(g);dur=CFG.beacon==='pulse'?1.1:.7;}
 g.gain.setValueAtTime(0,t0);g.gain.linearRampToValueAtTime(vol*(CFG.beacon==='soil'?.8:1),t0+(CFG.beacon==='pulse'?.25:.03));g.gain.exponentialRampToValueAtTime(.0001,t0+dur);
 if(pn){pn.pan.value=Math.sin(rel);g.connect(pn);pn.connect(AU.master);}else g.connect(AU.master);src.start(t0);src.stop(t0+dur+.1);}
setInterval(ping,CFG.beacon==='pulse'?3400:2600);
function advance(to,key,txt,n){step=to;if(to===2){waitT=performance.now();noneN=0;}chime(n);ui();say(key,txt,true);}
function onClosed(info){lastAct=performance.now();if(step>=3)return;const f=info.file;if(f&&!seen.includes(f))seen.push(f);
 if(step===0){const ok=CFG.s1.kind==='dai'?info.dai:(f&&!isBoard(f));if(ok){s1src=f;advance(1,'s1',CFG.say[0],2);}return;}
 if(step===1&&f&&f===CFG.s2.board){advance(2,'s2',CFG.say[1],3);if(CFG.s3.kind==='anomaly'&&anomFound>0)done();return;}}
function done(){if(step>=3)return;step=3;chime(4);ui();say('s3',CFG.say[2],true);}
// 拡大表示の開閉を見張る(ページの look() には触らない)
const lb=$('lb');let open=null;
new MutationObserver(()=>{const on=lb.classList.contains('on');
 if(on&&!open){const im=lb.querySelector('img'),m=(decodeURIComponent(im&&im.src||'').match(/(IMG_[^/]*?\.jpe?g)/i)||[])[1];open={file:m||null,dai:/実際の写真/.test((lb.querySelector('p')||{}).textContent||'')};}
 else if(!on&&open){const o=open;open=null;setTimeout(()=>onClosed(o),500);}}).observe(lb,{attributes:true,attributeFilter:['class']});
// 異変の開始(ghost/anomaly.js から)と、手作りの異変の発見(川内展: found)
window.ANOM_ON_START=a=>{waitT=performance.now();if(a&&a.ev&&a.ev.carrier==='speak')return;anomSeen++;};
// 旧方式の展(レボハン): 異変が始まっただけでなく、実際に見えた(遭遇した)時に、3段目を終える
if(CFG.s3.kind==='anomaly'){window.ANOM_SEEN_TRACK=true;window.ANOM_ON_FOUND=a=>{if(a&&a.ev&&a.ev.carrier==='speak')return;anomFound++;if(step===2)setTimeout(done,2500);};}
if(CFG.s3.kind==='flag')setInterval(()=>{try{if(step===2&&((typeof found!=='undefined'&&found)||window.CUSTOM_FOUND))done();}catch(e){}},700);
$('qgo').addEventListener('click',go);
$('qsnd').addEventListener('click',()=>{beacon=!beacon;$('qsnd').textContent=beacon?'♪ しるべ: あり':'♪ しるべ: なし';});
setInterval(()=>{if(step>=3||document.hidden||$('lb').classList.contains('on'))return;if(step===2&&CFG.s3.kind==='anomaly')return;if(performance.now()-lastAct<70000)return;remN++;say('rem'+remN,CFG.hint[step]+'(左上の枠の「'+CFG.go[step]+'」でも行けるよ)');},15000);
// 3段目で、待っても何も起きない間: 幽霊が、段階的にヒントを出す(ヒント: 1回目は約50秒後、以降は約70秒おき。出し切ったら止める)
setInterval(()=>{if(step!==2||document.hidden||$('lb').classList.contains('on')||noneN>=NONE.length)return;
 if(performance.now()-waitT<(noneN?70000:50000))return;
 say('none'+noneN,NONE[noneN],true);noneN++;waitT=performance.now();},4000);
ui();
})();
