// 灯台の光と、内側から灯るライトボックス。情報.json の light と glow で使う
(function(){
  const C={x:S/2,y:S/2},glow=__GLOW__,name=a=>decodeURIComponent((a.img||'').split('/').pop());
  for(const a of Object.values(art))if(glow.includes(name(a)))a.glow=true;
  const inner=render;
  render=()=>{
    inner();
    const dx=Math.cos(P.a),dy=Math.sin(P.a),plane=FOV*W/H*.9,scale=W/(2*plane),col=Math.max(1/(devicePixelRatio||1),W/1920);
    const turn=performance.now()/14000*2*Math.PI; // 14 秒で一周
    g.save();
    for(let x=0;x<W;x+=col){
      const k=(2*x/W-1)*plane,rx=dx-dy*k,ry=dy+dx*k,h=cast(rx,ry),wall=scale/h.d,top=H/2-wall/2,a=art[h.key];
      if(a&&a.glow&&a.image.width){ // ライトボックスは暗がりでも沈まない
        const img=h.d<2.5?sharp(a):a.image,iw=img.width,ih=img.height;let pw=.66,ph=pw*ih/iw;if(ph>.64){ph=.64;pw=ph*iw/ih;}
        const u0=.5-pw/2,u1=.5+pw/2,pt=top+wall*(.46-ph/2),tall=wall*ph;
        if(h.u>u0&&h.u<u1){const sw=Math.min(iw,Math.max(1,col*ih/tall));g.drawImage(img,Math.min(iw-sw,(h.u-u0)/pw*iw),0,sw,ih,x,pt,col,tall);}
        if(h.u>u0-.1&&h.u<u1+.1){
          const edge=h.u<u0?(h.u-u0+.1)/.1:h.u>u1?(u1+.1-h.u)/.1:1,reach=wall*.14;
          g.globalCompositeOperation='lighter';
          for(const [from,to] of [[pt,pt-reach],[pt+tall,pt+tall+reach]]){
            const gr=g.createLinearGradient(0,from,0,to);gr.addColorStop(0,`rgba(255,214,140,${.3*edge})`);gr.addColorStop(1,'rgba(255,214,140,0)');
            g.fillStyle=gr;g.fillRect(x,Math.min(from,to),col+.5,reach);
          }
          g.globalCompositeOperation='source-over';
        }
      }
      let off=Math.atan2(P.y+ry*h.d-C.y,P.x+rx*h.d-C.x)-turn;off=Math.abs(Math.atan2(Math.sin(off),Math.cos(off)));
      if(off<.3){ // 光の帯が壁をなでていく
        g.globalCompositeOperation='lighter';g.fillStyle=`rgba(255,232,180,${.2*(1-off/.3)**1.5})`;g.fillRect(x,top-wall*.05,col+.5,wall*1.1);
        g.globalCompositeOperation='source-over';
      }
    }
    g.restore();
  };
  setInterval(()=>{if(view.style.display!=='flex'&&!document.hidden)dirty=true;},90);
})();
