// ===== 音・移動・表示(コンダバ川の部屋) =====
let ac=null,noise=null,mute=false;
function wake(){if(!ac){ac=new AudioContext();noise=ac.createBuffer(1,ac.sampleRate*.5,ac.sampleRate);const d=noise.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;}if(ac.state==='suspended')ac.resume();}
addEventListener('keydown',wake);addEventListener('pointerdown',wake);
function burst(type,freq,q,gain,dur,at_){if(!ac||mute)return;at_=at_||ac.currentTime;const src=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain();src.buffer=noise;src.loop=dur>.45;f.type=type;f.frequency.value=freq;f.Q.value=q;
  g.gain.setValueAtTime(0,at_);g.gain.linearRampToValueAtTime(gain,at_+.01);g.gain.exponentialRampToValueAtTime(.001,at_+dur);src.connect(f).connect(g).connect(ac.destination);src.start(at_);src.stop(at_+dur+.05);}
function tone(freq,gain=.1,dur=1.2,type='sine',delay=0){if(!ac||mute)return;const t=ac.currentTime+delay,o=ac.createOscillator(),g=ac.createGain();o.type=type;o.frequency.value=freq;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(gain,t+.02);g.gain.exponentialRampToValueAtTime(.001,t+dur);o.connect(g).connect(ac.destination);o.start(t);o.stop(t+dur+.05);}
function step(){if(!ac)return;const v=.8+Math.random()*.4,t=ac.currentTime;
  if(P.x<GW){if(floorY(P.x,P.z)>0){burst('lowpass',280,.9,.2*v,.11,t);burst('bandpass',1700,2,.022*v,.04,t);}else{burst('bandpass',1000,1,.05*v,.06,t);burst('lowpass',220,.8,.09*v,.09,t);}}
  else{burst('bandpass',2400+Math.random()*900,1.5,.035*v,.07,t);burst('lowpass',320,.7,.09*v,.1,t);}}

let P={x:1.45,z:8.1,yaw:.75,pitch:-.05},lift=0,level=false,near=null;
const hash=location.hash.slice(1).split(',');if(hash.length>2){P={x:+hash[0],z:+hash[1],yaw:+hash[2],pitch:+(hash[3]||0)};}
const hud=document.getElementById('cap'),lb=document.getElementById('lb'),sayEl=document.getElementById('say');
let sayT=0;function say(t,ms){sayEl.textContent=t;sayEl.style.opacity=1;clearTimeout(sayT);sayT=setTimeout(()=>sayEl.style.opacity=0,ms||8000);}
function push(a,b,c,d){const cx=Math.max(a,Math.min(b,P.x)),cz=Math.max(c,Math.min(d,P.z)),ex=P.x-cx,ez=P.z-cz,l=Math.hypot(ex,ez);if(l<R&&l>1e-6){P.x=cx+ex/l*R;P.z=cz+ez/l*R;}}
function move(dx,dz){const n=Math.ceil(Math.hypot(dx,dz)/.1)||1;for(let s=0;s<n;s++){P.x+=dx/n;P.z+=dz/n;for(const q of solids)if(P.x>q[0]-R&&P.x<q[1]+R&&P.z>q[2]-R&&P.z<q[3]+R)push(...q);}}
function card(c){keys.clear();lb.innerHTML='';const box_=document.createElement('div'),tx=document.createElement('div'),foot=document.createElement('p');box_.className='in';tx.className='tx';foot.textContent='押すか Esc で閉じる';
  const add=(tag,s,cl)=>{if(!s)return;const e=document.createElement(tag);e.textContent=s;if(cl)e.className=cl;tx.append(e);};
  if(c.img){const im=new Image();im.src=c.img;box_.append(im);}add('h2',c.title);add('p',c.sub,'s');add('p',c.text);for(const e of c.extra||[])tx.append(e);box_.append(tx);lb.append(box_,foot);lb.classList.add('on');}
function cardOf(t){const d=t.it;if(!d)return{title:t.title,text:t.text,img:t.img};
  return{title:d.title,sub:t.sub||(d.text?'写真からの文字起こし(読み違いがあるかもしれません)':'会場の写真'),text:d.text,img:d.img};}
function show(t){if(t.use){t.use(t);return;}card(cardOf(t));}
function close(){if(!lb.classList.contains('on'))return;lb.classList.remove('on');dirty();}
lb.addEventListener('click',close);
const keys=new Set();
addEventListener('keydown',e=>{const k=e.key.length===1?e.key.toLowerCase():e.key;
  if(lb.classList.contains('on')){if(k==='Escape'||k==='Enter'){e.preventDefault();close();}return;}
  if(k==='Enter'){if(near)show(near);return;}if(k==='v'||k==='Home'){level=true;return;}keys.add(k);dirty();if(k.startsWith('Arrow'))e.preventDefault();});
addEventListener('keyup',e=>keys.delete(e.key.length===1?e.key.toLowerCase():e.key));
addEventListener('blur',()=>keys.clear());
addEventListener('resize',dirty);
const sndB=document.getElementById('snd');
sndB.addEventListener('click',()=>{mute=!mute;sndB.textContent='♪ 音: '+(mute?'なし':'あり');sndB.blur();});
for(const b of document.querySelectorAll('#pad button')){const k=b.dataset.k,key={tl:'ArrowLeft',tr:'ArrowRight',tf:'w',tb:'s',pu:'r',pd:'f'}[k];
  b.addEventListener('pointerdown',()=>{if(k==='rc')level=true;else keys.add(key);dirty();});for(const ev of['pointerup','pointerleave','pointercancel'])b.addEventListener(ev,()=>keys.delete(key));}
// 論考(入口の左の台)
if(D.essay){box(.3,0,6.1,.34,.9,.42,M.pal);solid(.3,6.1,.34,.42).low=true;board(.32,1.06,6.1,.34,.26,H,label('論考',256,190,'#f6f4ee','#111',60),1);
  hit(.34,1.06,6.1,.28,'論考(会場の文ではありません)',()=>{card({title:'論考',sub:'会場の文ではありません',text:D.essay});return false;});}
setTimeout(()=>document.getElementById('card').classList.remove('on'),7000);

let VP=new Float32Array(16),eye=[0,EH,0];const TF=Math.tan(.55);
function camera(){const asp=cv.width/cv.height,f=1/TF,n=.05,far=140;
  const cy=Math.cos(P.yaw),sy=Math.sin(P.yaw),cp=Math.cos(P.pitch),sp=Math.sin(P.pitch);
  const r=[cy,0,sy],u=[-sy*sp,cp,cy*sp],b=[-sy*cp,-sp,cy*cp];eye=[P.x,(ride?1.05:EH)+lift,P.z];
  const d=v=>-(v[0]*eye[0]+v[1]*eye[1]+v[2]*eye[2]);
  const V=[r[0],u[0],b[0],0,r[1],u[1],b[1],0,r[2],u[2],b[2],0,d(r),d(u),d(b),1];
  const Pm=[f/asp,0,0,0,0,f,0,0,0,0,(far+n)/(n-far),-1,0,0,2*far*n/(n-far),0];
  for(let c=0;c<4;c++)for(let i=0;i<4;i++){let t=0;for(let k=0;k<4;k++)t+=Pm[k*4+i]*V[c*4+k];VP[c*4+i]=t;}}
function screenPoint(p){const m=VP,w=m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15];if(w<.02)return null;
  return[((m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12])/w+1)/2*cv.clientWidth,(1-(m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13])/w)/2*cv.clientHeight];}
function facing(x,z){const dx=x-P.x,dz=z-P.z,d=Math.hypot(dx,dz)||1;return[(dx*Math.sin(P.yaw)-dz*Math.cos(P.yaw))/d,d];}
function visible(t){if(!t.all&&!t.flat&&(P.x-t.x)*Math.sin(t.ry)+(P.z-t.z)*Math.cos(t.ry)<=0)return false;
  const L=Math.hypot(t.x-P.x,t.z-P.z),n=Math.ceil(L/.1);
  for(let k=1;k<n;k++){const x=P.x+(t.x-P.x)*k/n,z=P.z+(t.z-P.z)*k/n;if(Math.hypot(x-t.x,z-t.z)<.35)break;if(solids.some(q=>!q.low&&x>q[0]&&x<q[1]&&z>q[2]&&z<q[3]))return false;}return true;}
const usable=t=>!t.off&&!(t.q&&t.q.hide);
function inQuad(it,x,y){const s=it.q.c.map(c=>screenPoint([c[0]+it.q.off[0],c[1]+it.q.off[1],c[2]+it.q.off[2]]));if(s.includes(null))return false;
  let inside=false;for(let i=0,j=3;i<4;j=i++){const a=s[i],b=s[j];if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])inside=!inside;}return inside;}
function pick(x,y){let best=null,bd=9;for(const t of things){if(!usable(t))continue;const d=Math.hypot(t.x-P.x,t.z-P.z);if(d>=bd)continue;
    if(t.r){const c=screenPoint([t.x,t.y,t.z]),e=screenPoint([t.x+Math.cos(P.yaw)*t.r,t.y,t.z+Math.sin(P.yaw)*t.r]);if(!c||!e||d>4||Math.hypot(x-c[0],y-c[1])>Math.hypot(e[0]-c[0],e[1]-c[1]))continue;}
    else if(!inQuad(t,x,y))continue;if(visible(t)){best=t;bd=d;}}return best;}
let drag=null;
cv.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY};cv.setPointerCapture(e.pointerId);});
cv.addEventListener('pointermove',e=>{if(!drag)return;P.yaw-=(e.clientX-drag.x)*.005;P.pitch=Math.max(-1.3,Math.min(1.3,P.pitch+(e.clientY-drag.y)*.003));level=false;drag.x=e.clientX;drag.y=e.clientY;dirty();});
cv.addEventListener('pointerup',e=>{if(drag&&Math.hypot(e.clientX-drag.x0,e.clientY-drag.y0)<6){const t=pick(e.clientX,e.clientY);if(t)show(t);}drag=null;dirty();});
cv.addEventListener('pointercancel',()=>drag=null);

// 地図: ギャラリーの中では部屋、外では川沿いの道
const mini=document.getElementById('mini'),mg=mini.getContext('2d');
const view=()=>P.x<GW?{s:18,ox:-1.2,oz:-.5}:{s:3.9,ox:8.5,oz:-18};
function drawMini(){const v=view(),px=x=>(x-v.ox)*v.s,pz=z=>(z-v.oz)*v.s;mg.clearRect(0,0,220,180);
  const rect=(x0,z0,x1,z1,c)=>{mg.fillStyle=c;mg.fillRect(px(x0),pz(z0),(x1-x0)*v.s,(z1-z0)*v.s);};
  if(P.x<GW){rect(0,0,GW,GD,'#7d8185');mg.strokeStyle='#b59a70';mg.lineWidth=(RO-RI)*v.s;mg.beginPath();for(let k=0;k<=8;k++){const p=oct((RI+RO)/2,k);k?mg.lineTo(px(p[0]),pz(p[1])):mg.moveTo(px(p[0]),pz(p[1]));}mg.stroke();
    mg.strokeStyle='#8b9ad8';mg.lineWidth=7;mg.beginPath();mg.moveTo(px(2.6),pz(6.3));mg.quadraticCurveTo(px(5),pz(4.6),px(7.4),pz(2.8));mg.stroke();rect(GW-.1,DOOR[0],GW+.6,DOOR[1],'#ffd76a');
    mg.fillStyle='#ffd76a';for(const t of works)mg.fillRect(px(t.x)-2,pz(t.z)-2,4,4);}
  else{rect(GW,-1.2,XE,12.2,'#4c5f2d');rect(GW,2.1,XE,8.4,'#8b7a5a');rect(GW,-3,22,1.2,'#5d97a8');rect(34,9.9,48,17,'#5f6347');if(stage>=3)rect(22.5,-6,34,16,'#5d97a866');
    mg.fillStyle=stage>=1?'#77b0b4':'#5f6347';mg.beginPath();mg.ellipse(px(PX),pz(PZ),3.9*v.s,2.75*v.s,0,0,TAU);mg.fill();
    mg.fillStyle='#ffd76a';for(const t of works)if(t.x>GW)mg.fillRect(px(t.x)-1.5,pz(t.z)-1.5,3,3);
    mg.fillStyle='#fff';mg.font='9px sans-serif';mg.textAlign='center';for(const[s,x]of[['伏見',16],['巨椋池跡',28],['淀川',41],['城北ワンド',55]])mg.fillText(s,px(x),pz(-10));mg.fillText('← 会場',px(12),pz(21));}
  mg.save();mg.translate(px(P.x),pz(P.z));mg.rotate(P.yaw);mg.fillStyle='#f55';mg.beginPath();mg.moveTo(0,-7);mg.lineTo(4,4);mg.lineTo(-4,4);mg.fill();mg.restore();}
mini.addEventListener('click',e=>{if(ride)return;const v=view(),rc=mini.getBoundingClientRect(),x=(e.clientX-rc.left)*220/rc.width/v.s+v.ox,z=(e.clientY-rc.top)*180/rc.height/v.s+v.oz;
  const t=works.filter(t=>Math.hypot(t.x-x,t.z-z)<(P.x<GW?.45:1.6)).sort((a,b)=>Math.hypot(a.x-x,a.z-z)-Math.hypot(b.x-x,b.z-z))[0];
  if(t){const d=t.flat?.8:1.35;P.x=t.x+Math.sin(t.ry)*d;P.z=t.z+Math.cos(t.ry)*d;P.yaw=-t.ry;move(0,0);lift=floorY(P.x,P.z);P.pitch=Math.atan2(t.y-EH-lift,d);dirty();return;}
  if(P.x<GW&&x>GW-.1){P.x=10.8;P.z=4.6;P.yaw=H;}else if(P.x>=GW&&x<GW+2.5){P.x=8.9;P.z=4.6;P.yaw=-H;}
  else if(P.x<GW?(x>0&&x<GW&&z>0&&z<GD):(x>GW&&x<XE&&z>1.8&&z<8.6)){P.x=x;P.z=z;}move(0,0);dirty();});

let fogc=[.82,.83,.84],fogd=60;
function draw(q){gl.uniform1f(loc.lit,q.lit);gl.uniform1f(loc.alpha,q.alpha);gl.uniform1f(loc.wob,q.wob);gl.uniform1f(loc.glow,q.glow);
  const m=IDENT;m[12]=q.off[0];m[13]=q.off[1];m[14]=q.off[2];gl.uniformMatrix4fv(loc.M,false,m);
  gl.bindBuffer(gl.ARRAY_BUFFER,q.buf);gl.vertexAttribPointer(ap,3,gl.FLOAT,false,20,0);gl.vertexAttribPointer(at,2,gl.FLOAT,false,20,12);gl.bindTexture(gl.TEXTURE_2D,q.tex);gl.drawArrays(gl.TRIANGLES,0,q.n);}
let last=0,hudT='',walked=.6,thump=0,drawn=0;
const SHOT=hash[4]==='shot';
function frame(now){if(!SHOT)requestAnimationFrame(frame);if(document.hidden)return;
  if(!keys.size&&!drag&&!ride&&need<=0&&now-drawn<40)return;
  const dt=Math.min(.05,(now-last)/1000);last=now;drawn=now;need--;
  const dpr=Math.min(1.5,devicePixelRatio||1),Wd=Math.round(cv.clientWidth*dpr),Ht=Math.round(cv.clientHeight*dpr);if(cv.width!==Wd||cv.height!==Ht){cv.width=Wd;cv.height=Ht;}
  const open=lb.classList.contains('on');
  if(!open){const has=(...a)=>+a.some(k=>keys.has(k));
    P.yaw+=(has('ArrowRight','e')-has('ArrowLeft','q'))*1.9*dt;
    const tilt=has('r','PageUp')-has('f','PageDown');if(tilt){P.pitch=Math.max(-1.3,Math.min(1.3,P.pitch+tilt*1.2*dt));level=false;}
    if(level){P.pitch*=Math.max(0,1-8*dt);if(Math.abs(P.pitch)<.005){P.pitch=0;level=false;}need=2;}
    if(ride)rideStep(dt);
    else{const fw=has('w','ArrowUp')-has('s','ArrowDown'),sd=has('d')-has('a'),sp=(P.x>GW?3.4:2.4)*dt,s=Math.sin(P.yaw),c=Math.cos(P.yaw);
      if(fw||sd){const x0=P.x,z0=P.z;move((s*fw+c*sd)*sp,(-c*fw+s*sd)*sp);const m=Math.hypot(P.x-x0,P.z-z0);
        if(m<sp*.2&&ac&&now-thump>450){thump=now;burst('lowpass',140,1,.22,.12);}
        walked+=m;if(walked>.72){walked=0;step();}}else walked=.6;}
    animate(dt);}
  lift+=((ride?0:floorY(P.x,P.z))-lift)*Math.min(1,dt*9);
  const out=P.x>GW+.3;fogc=out?[.76,.83,.88]:[.80,.81,.82];fogd=out?48:70;ceil.hide=P.x>GW+2;
  camera();gl.viewport(0,0,Wd,Ht);gl.clearColor(...fogc,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.useProgram(pr);gl.enableVertexAttribArray(ap);gl.enableVertexAttribArray(at);gl.activeTexture(gl.TEXTURE0);
  gl.uniformMatrix4fv(loc.m,false,VP);gl.uniform3fv(loc.e,eye);gl.uniform3fv(loc.fogc,fogc);gl.uniform1f(loc.fogd,fogd);gl.uniform1f(loc.tm,now*.001);gl.uniform3fv(loc.tint,[1,1,1]);
  const late=[];for(const q of quads){if(q.hide)continue;if(q.blend)late.push(q);else draw(q);}
  if(late.length){const dist=q=>{const c=q.c?q.c[0]:[P.x,0,P.z],c2=q.c?q.c[2]:c;return((c[0]+c2[0])/2+q.off[0]-P.x)**2+((c[2]+c2[2])/2+q.off[2]-P.z)**2;};
    late.sort((a,b)=>dist(b)-dist(a));gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);for(const q of late)draw(q);gl.depthMask(true);gl.disable(gl.BLEND);}
  near=null;let nd=2.1;if(!ride)for(const t of things){if(!usable(t)||Math.abs(t.x-P.x)>nd||Math.abs(t.z-P.z)>nd)continue;const[f,d]=facing(t.x,t.z);if(d<nd&&f>.82&&visible(t)){near=t;nd=d;}}
  const where=out?(P.x<22?'伏見(創作の道)':P.x<34?'巨椋池の跡(創作の道)':P.x<48?'淀川(創作の道)':'城北ワンド・ドカン池(創作の道)'):'京都芸術センター ギャラリー南';
  const tx=where+(carry?'　― 石を持っている':'')+(near?'\n'+near.title+'(Enter か押すと開く)':'');if(tx!==hudT){hud.textContent=tx;hudT=tx;}
  drawMini();}
window.DBG={state:()=>({x:P.x,z:P.z,yaw:P.yaw,stage,carry,near:near&&near.title,quads:quads.length,things:things.length,works:works.length}),
  go(x,z,yaw,pitch){P.x=x;P.z=z;P.yaw=yaw;P.pitch=pitch||0;dirty();},
  use(title){const t=things.find(t=>t.title===title&&!t.off);if(t)show(t);return !!t;},
  sim(sec){for(let i=0;i<sec*20;i++){if(ride)rideStep(.05);animate(.05);}dirty();},
  useAll(title){for(const t of things.filter(t=>t.title===title)){carry=true;show(t);}}};
// 鑑賞者(viewer.js)向け: ほかの部屋と同じ寸法(1 = 約 2.7 m)に縮めて渡す
{const S=.37;const PV={get x(){return P.x*S},get z(){return P.z*S},get yaw(){return P.yaw},get pitch(){return P.pitch}};
  const vt=works.filter(t=>!t.flat&&t.x<GW).map(t=>({id:t.id,title:t.title,img:t.img,it:t.it,x:t.x*S,y:t.y*S,z:t.z*S,w:t.w*S,h:t.h*S,ry:t.ry,q:t.q}));
  window.VROOM_B={P:PV,things:vt,solids:solids.map(s=>s.map(v=>v*S)),open:(i,j)=>i>=0&&i<GW*S&&j>=0&&j<GD*S,cv,lb,
    vp:()=>{const m=new Float32Array(VP);for(let i=0;i<12;i++)m[i]/=S;return m;},home:{x:1.6*S,z:7.6*S},here:()=>P.x<GW};}
// 開き直すまで最初から(進み具合は残さない。名前だけ残る)
if(SHOT){document.getElementById('card').classList.remove('on');if(hash[5]){stage=0;if(hash[5]==='clear'){stage=0;clearAt=.01;animate(.05);}if(hash[5]==='flood'){stage=3;riseAt=-1e5;for(const q of ogura)q.hide=false;animate(.05);}}
  setTimeout(()=>{need=2;frame(performance.now());},900);setTimeout(()=>{need=2;frame(performance.now()+50);},1400);}else requestAnimationFrame(frame);
