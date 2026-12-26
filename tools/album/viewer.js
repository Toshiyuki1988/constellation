// ---- 鑑賞者(試し)。作品の前で眺めて、次へ歩く。近づくと向き直って、ひとこと言う。台詞は架空。姿は日ごとに変わる
// 埋め込む側の部屋が使えるもの: paint, board, quads, gl, P, visible, screenPoint。呼ぶ側は ROUTE を用意する
const viewer=(()=>{
  const today=new Date().toLocaleDateString('sv-SE');
  let seed=[...today].reduce((a,c)=>(a*31+c.charCodeAt(0))%2147483647,7)||1;
  const rand=()=>(seed=(seed*48271)%2147483647)/2147483647,one=a=>a[rand()*a.length|0];
  for(let i=0;i<5;i++)rand();
  const who={skin:one(['#f6d3b3','#e5b48c','#c68a62','#96603f','#5e3b28']),age:one(['young','adult','adult','old']),top:one(['#3f6e9a','#a8483a','#4f7a52','#d0a03a','#6d5a8c','#e9e4da','#2f3540']),
    bottom:one(['#2e3440','#6b5844','#3e556e','#7a3f4a']),hair:one(['short','long','bun','scarf','turban','bald']),wheels:rand()<.12,cap:rand()<.05,wide:.9+rand()*.3};
  const hairColor=who.age==='old'?'#cfcac4':one(['#1d1614','#3b2618','#6e4424','#a5702f']),tall=who.wheels?.6:who.age==='young'?.66:.74+rand()*.12;
  const tex=back=>paint(256,512,g=>{
    const fill=(c,f)=>{g.fillStyle=c;g.beginPath();f();g.fill();},oval=(x,y,rx,ry,c)=>fill(c,()=>g.ellipse(x,y,rx,ry,0,0,7)),rect=(x,y,w,h,c,r=14)=>fill(c,()=>g.roundRect(x,y,w,h,r));
    const w=who.wide,sit=who.wheels;
    if(sit){g.strokeStyle='#2b2b30';g.lineWidth=14;for(const x of[52,204]){g.beginPath();g.ellipse(x,420,26,82,0,0,7);g.stroke();}rect(62,300,132,130,'#41444c');rect(80,370,42,120,who.bottom);rect(134,370,42,120,who.bottom);}
    else{rect(128-52*w,300,44*w,196,who.bottom);rect(128+8*w,300,44*w,196,who.bottom);}
    rect(128-58*w,484,54*w,26,'#26211f');rect(128+4*w,484,54*w,26,'#26211f');
    const sy=sit?170:130;
    rect(128-64*w,sy,128*w,(sit?380:330)-sy,who.top,34);rect(128-86*w,sy+12,30,150,who.top);rect(128+86*w-30,sy+12,30,150,who.top);oval(128-71*w,sy+168,13,15,who.skin);oval(128+71*w,sy+168,13,15,who.skin);
    const hy=sy-48;rect(112,hy+36,32,30,who.skin,6);oval(128,hy,46,52,who.skin);
    const h=who.hair;
    if(h==='scarf'){fill(one(['#b5533f','#3f6e6a','#5a4a7a']),()=>{g.ellipse(128,hy-6,54,58,0,0,7);});rect(74,hy,108,88,g.fillStyle,30);if(!back)oval(128,hy+6,33,38,who.skin);}
    else if(h==='turban'){oval(128,hy-24,54,38,'#c9782f');g.strokeStyle='#8f521c';g.lineWidth=5;g.beginPath();g.moveTo(80,hy-20);g.quadraticCurveTo(128,hy-66,176,hy-26);g.stroke();if(back)oval(128,hy+10,42,34,hairColor);}
    else if(back){if(h!=='bald')oval(128,hy-6,49,50,hairColor);if(h==='long')rect(80,hy-10,96,120,hairColor,40);if(h==='bun')oval(128,hy-54,24,22,hairColor);}
    else if(h!=='bald'){fill(hairColor,()=>{g.ellipse(128,hy-14,50,44,0,Math.PI,0);});if(h==='long'){rect(78,hy-16,22,120,hairColor,11);rect(156,hy-16,22,120,hairColor,11);}if(h==='bun')oval(128,hy-58,24,20,hairColor);}
    if(!back){oval(112,hy+2,4,5,'#2a1c16');oval(144,hy+2,4,5,'#2a1c16');g.strokeStyle='#2a1c1699';g.lineWidth=3;g.beginPath();g.arc(128,hy+14,12,.35,2.8);g.stroke();}
    if(who.cap){oval(128,hy-30,78,17,'#f7f4ec');rect(90,hy-70,76,44,'#f7f4ec',22);}
  });
  const faces={back:tex(true),front:tex(false)},q=board(0,.4,0,.4,.8,0,faces.back,1);
  const el=document.createElement('div');el.id='vsay';
  el.style.cssText='position:fixed;transform:translate(-50%,-100%);max-width:270px;background:#fffdf6f5;color:#2b2119;font:14px/1.6 "Yu Mincho",serif;padding:9px 14px;border-radius:12px;box-shadow:0 3px 14px #0006;pointer-events:none;display:none;z-index:6';
  document.body.append(el);
  let i=0,step=1,x=ROUTE[0].at[0],z=ROUTE[0].at[1],wait=9,said=false,talk=0,line='',look=null;
  function update(dt){
    const d=Math.hypot(P.x-x,P.z-z),sees=d<1.35&&visible({x,z,ry:0,all:true});
    if(sees&&!said){said=true;talk=8;const s=ROUTE[i].say||ROUTE.find((r,k)=>k>=i&&r.say)?.say||ROUTE.find(r=>r.say).say;line=s;}
    if(d>2.2){said=false;}
    talk-=dt;let toPlayer=sees&&talk>0;
    if(!toPlayer){
      if(wait>0)wait-=dt;
      else{if(i+step<0||i+step>=ROUTE.length)step=-step;
        const[tx,tz]=ROUTE[i+step].at,l=Math.hypot(tx-x,tz-z),m=.45*dt;look=[tx,tz];
        if(l<=m){x=tx;z=tz;i+=step;if(ROUTE[i].see){wait=7+Math.random()*9;look=ROUTE[i].see;}}else{x+=(tx-x)/l*m;z+=(tz-z)/l*m;}}}
    // 向いている先が、こちら側なら顔、向こう側なら後ろ姿
    const to=toPlayer?[P.x,P.z]:look||ROUTE[0].see,front=(to[0]-x)*(P.x-x)+(to[1]-z)*(P.z-z)>0;
    q.tex=front?faces.front:faces.back;
    const walking=!toPlayer&&wait<=0,bob=walking&&!who.wheels?Math.abs(Math.sin(performance.now()/170))*.018:0;
    const rx=Math.cos(P.yaw)*tall/4,rz=Math.sin(P.yaw)*tall/4,y0=bob,y1=tall+bob;
    q.c=[[x-rx,y1,z-rz],[x+rx,y1,z+rz],[x+rx,y0,z+rz],[x-rx,y0,z-rz]];
    const uv=[[0,0],[1,0],[1,1],[0,1]],f=[];for(const k of[0,1,2,0,2,3])f.push(...q.c[k],...uv[k]);
    gl.bindBuffer(gl.ARRAY_BUFFER,q.buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(f),gl.DYNAMIC_DRAW);
    const p=toPlayer&&screenPoint([x,tall+.04,z]);
    if(p){el.textContent=line;const note=document.createElement('small');note.textContent=' — 鑑賞者(架空)';note.style.opacity=.6;el.append(note);
      el.style.display='block';el.style.left=Math.max(140,Math.min(innerWidth-140,p[0]))+'px';el.style.top=Math.max(110,p[1])+'px';}
    else el.style.display='none';
    return{x,z};}
  return{update,q,who,where:()=>({x,z,i,line,today})};
})();
window.VIEWER=viewer;
