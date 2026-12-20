// 迷宮の中庭(光の差し込む吹き抜け)。中央のブラウン管に、情報.json の courtyard の写真が切り替わって映る
const YARD=(function(){
  const X=7,Y=7,N_=3; // 迷路の中ほどの 3×3 を開ける
  const inside=(x,y)=>x>=X&&x<X+N_&&y>=Y&&y<Y+N_;
  const want=__PHOTOS__,name=a=>decodeURIComponent((a.img||'').split('/').pop());
  for(let y=Y;y<Y+N_;y++)for(let x=X;x<X+N_;x++)map[y][x]=0;
  const sides=[[1,0],[0,1],[-1,0],[0,-1]];
  const free=[],walls=[];
  for(let y=1;y<S-1;y++)for(let x=1;x<S-1;x++)if(!map[y][x])for(const [dx,dy] of sides)
    if(map[y+dy][x+dx])(inside(x,y)?walls:free).push(`${x+dx},${y+dy},${-dx},${-dy}`);
  const mine=[],moved=[];
  for(const [key,a] of Object.entries(art)){
    const [mx,my,nx,ny]=key.split(',').map(Number);
    if(want.includes(name(a)))mine.push(a);
    else if(!map[my][mx]||inside(mx+nx,my+ny))moved.push(a);
    else continue;
    delete art[key];
  }
  mine.sort((a,b)=>want.indexOf(name(a))-want.indexOf(name(b)));
  const open=free.filter(k=>!art[k]);
  moved.forEach((a,i)=>art[open[Math.floor(i*open.length/moved.length)]]=a);

  // ブラウン管。いつも見る人の方を向いて立つ
  const C={x:X+N_/2,y:Y+N_/2},HALF=.55,SEC=3000;
  const shots=mine.map(a=>{const image=new Image();image.src=a.img;return {...a,image};});
  const tube=Object.assign(document.createElement('canvas'),{width:640,height:360}),t=tube.getContext('2d');
  const grain=Object.assign(document.createElement('canvas'),{width:160,height:90}),gg=grain.getContext('2d'),dots=gg.createImageData(160,90);
  const state={at:0,d:9,near:0,visible:false,gain:0};
  function compose(now,near){
    state.at=Math.floor(now/SEC)%Math.max(1,shots.length);
    const a=shots[state.at],switching=now%SEC<260;
    t.fillStyle='#05080a';t.fillRect(0,0,640,360);
    if(a&&a.image.naturalWidth){
      const k=Math.min(640/a.image.naturalWidth,360/a.image.naturalHeight)*(1+.05*(now%SEC)/SEC),w=a.image.naturalWidth*k,h=a.image.naturalHeight*k;
      t.drawImage(a.image,320-w/2+(switching?Math.random()*40-20:0),180-h/2,w,h);
    }
    for(let i=0;i<dots.data.length;i+=4){const v=Math.random()*255;dots.data[i]=dots.data[i+1]=dots.data[i+2]=v;dots.data[i+3]=255;}
    gg.putImageData(dots,0,0);
    t.globalAlpha=switching?.75:.06+.3*near;t.drawImage(grain,0,0,640,360);t.globalAlpha=1;
    t.fillStyle='#0004';for(let y=0;y<360;y+=4)t.fillRect(0,y,640,2);
    t.fillStyle='#bfe6ff22';t.fillRect(0,(now/9)%420-60,640,40); // 上から下へ流れる明るい帯
  }
  function screen(){
    const now=performance.now(),vx=P.x-C.x,vy=P.y-C.y,d=Math.hypot(vx,vy)||.01,ux=vx/d,uy=vy/d;
    state.d=d;state.near=Math.max(0,1-d/3);state.visible=false;
    compose(now,state.near);
    const dx=Math.cos(P.a),dy=Math.sin(P.a),plane=FOV*W/H*.9,scale=W/(2*plane),col=Math.max(1/(devicePixelRatio||1),W/1920);
    const hit=k=>{ // 画面の位置 k の視線が、ブラウン管の板のどこを通るか
      const rx=dx-dy*k,ry=dy+dx*k,dot=rx*ux+ry*uy;if(dot>-1e-6)return null;
      const at=-d/dot,side=(P.x+rx*at-C.x)*uy-(P.y+ry*at-C.y)*ux;
      return at>.15&&Math.abs(side)<=HALF&&at<cast(rx,ry).d?{at,u:(side+HALF)/(2*HALF)}:null;
    };
    let left=null,right=0,size=0;
    for(let x=0;x<W;x+=col){
      const h=hit((2*x/W-1)*plane);if(!h)continue;
      const wall=scale/h.at,top=H/2-wall/2+wall*.14,tall=wall*.62,rim=wall*.025;
      g.fillStyle='#16181a';g.fillRect(x,top-rim,col+.5,tall+rim*2);
      if(h.u>.47&&h.u<.53)g.fillRect(x,top+tall,col+.5,wall*.24); // 脚
      if(h.u>.025&&h.u<.975)g.drawImage(tube,Math.min(639,(h.u-.025)/.95*640),0,1,360,x,top,col+.5,tall);
      if(left===null)left=x;right=x;size=Math.max(size,wall);
    }
    if(left!==null){
      state.visible=true;
      const cx=(left+right)/2,cy=H/2-size*.05,r=size*1.1;
      g.save();g.globalCompositeOperation='lighter';
      const gr=g.createRadialGradient(cx,cy,size*.2,cx,cy,r);
      gr.addColorStop(0,`rgba(150,210,255,${.2+.04*Math.random()})`);gr.addColorStop(1,'rgba(150,210,255,0)');
      g.fillStyle=gr;g.fillRect(cx-r,cy-r,r*2,r*2);g.restore();
    }
    const middle=hit(0);
    if(middle&&middle.at<2.2&&shots.length){front=shots[state.at];seen.add(front.img);}
    const u=640/S;mg.fillStyle='#bfe6ff';mg.fillRect(C.x*u-u*.3,C.y*u-u*.2,u*.6,u*.4);
  }
  if(shots.length){
    const wallsOnly=render;
    render=()=>{wallsOnly();screen();};
    const walk=move; // ブラウン管は通り抜けない
    move=dist=>{const x=P.x,y=P.y;walk(dist);if(Math.hypot(P.x-C.x,P.y-C.y)<.45){P.x=x;P.y=y;}};
    const map_=document.getElementById('mini'); // 俯瞰図で中庭を押すと、ブラウン管の前へ
    map_.addEventListener('pointerup',e=>{
      const r=map_.getBoundingClientRect();
      if(!inside(Math.floor((e.clientX-r.left)/r.width*S),Math.floor((e.clientY-r.top)/r.height*S)))return;
      e.stopImmediatePropagation();fly=null;P={x:C.x-1.2,y:C.y,a:0};dirty=true;say('中庭へ移りました');
    });
    // ブラウン管の雑音(合成)。近いほど大きく、壁の向こうではこもる
    let out=null;
    function hum(){
      out=ac.createGain();out.gain.value=0;out.connect(ac.destination);
      const buf=ac.createBuffer(1,ac.sampleRate*2,ac.sampleRate),data=buf.getChannelData(0);
      for(let i=0;i<data.length;i++)data[i]=(Math.random()*2-1)*(Math.random()<.002?3:1)*.5;
      const hiss=ac.createBufferSource(),high=ac.createBiquadFilter(),low=ac.createOscillator(),soft=ac.createBiquadFilter(),quietly=ac.createGain();
      hiss.buffer=buf;hiss.loop=true;high.type='highpass';high.frequency.value=1800;hiss.connect(high).connect(out);
      low.type='sawtooth';low.frequency.value=60;soft.type='lowpass';soft.frequency.value=300;quietly.gain.value=.8;low.connect(soft).connect(quietly).connect(out);
      hiss.start();low.start();
    }
    setInterval(()=>{
      const shown=view.style.display==='flex'||document.hidden;
      if(state.visible&&!shown)dirty=true;
      if(!ac||ac.state!=='running')return;
      if(!out)hum();
      const vx=C.x-P.x,vy=C.y-P.y,d=Math.hypot(vx,vy),behind=d>.1&&cast(vx/d,vy/d).d<d;
      state.gain=shown?0:.14*Math.max(0,1-d/3.5)**2*(behind?.2:1);
      out.gain.setTargetAtTime(state.gain,ac.currentTime,.1);
    },90);
  }

  return {
    placed:mine.length,walls:walls.length,state,
    lit:h=>{const [mx,my,nx,ny]=h.key.split(',').map(Number);return inside(mx+nx,my+ny);},
    // 1列ぶんの空と、日の当たる床。視線が中庭を通る区間 [t0,t1] を求めて塗る
    air(x,col,rx,ry,far,half,scale){
      let t0=.05,t1=far;
      for(const [p,r,lo] of [[P.x,rx,X],[P.y,ry,Y]]){
        const a=(lo-p)/r,b=(lo+N_-p)/r;t0=Math.max(t0,Math.min(a,b));t1=Math.min(t1,Math.max(a,b));
      }
      if(!(t1>t0))return;
      const near=scale/(2*t0),end=scale/(2*t1);
      let gr=g.createLinearGradient(0,0,0,half);gr.addColorStop(0,'#8fc0e8');gr.addColorStop(1,'#fdf6e0');
      g.fillStyle=gr;g.fillRect(x,half-near,col+.5,near-end);
      gr=g.createLinearGradient(0,half,0,half*2);gr.addColorStop(0,'#e9dcb4');gr.addColorStop(1,'#fff6d2');
      g.fillStyle=gr;g.fillRect(x,half+end,col+.5,near-end);
    },
    // 斜めに差し込む光
    beams(W_,H_){
      if(!inside(P.x|0,P.y|0))return;
      g.save();g.globalCompositeOperation='lighter';
      for(const [at,w,a] of [[.12,.07,.10],[.34,.12,.07],[.7,.05,.09]]){
        const gr=g.createLinearGradient(0,0,0,H_);gr.addColorStop(0,`rgba(255,236,180,${a})`);gr.addColorStop(1,'rgba(255,236,180,0)');
        g.fillStyle=gr;g.beginPath();g.moveTo(W_*at,0);g.lineTo(W_*(at+w),0);g.lineTo(W_*(at+w+.22),H_);g.lineTo(W_*(at+.22-w),H_);g.fill();
      }
      g.restore();
    }
  };
})();
