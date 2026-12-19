# make_ab.py から読む追加の直し: 星座を出したら会場に寄せ、名前を重ねない
sub("function setSky(v){", """let back=null;
function fit(){const ps=(visits[day]||[]).map(byName).filter(Boolean);if(!ps.length)return;const xs=ps.map(p=>p[0]),ys=ps.map(p=>p[1]),
 x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys),k=Math.min(.6,(W-240)/Math.max(1,x1-x0),(H-TOP-240)/Math.max(1,y1-y0));
 V={k,x:W/2-(x0+x1)/2*k,y:(H+TOP-80)/2-(y0+y1)/2*k};}
function setSky(v){if(v&&!sky){back={...V};fit();}else if(!v&&sky&&back)V=back;""")
sub("day=k;t0=performance.now();days();draw();", "day=k;t0=performance.now();fit();days();draw();")
sub("const used=[];pts.forEach", "const used=[],labels=pts.map(([x,y])=>[x-10,y-10,x+10,y+10]);pts.forEach")
sub("  text(visits[day][i],x,y+13,'#000','700 12px \"Zen Kaku Gothic New\"');});",
    """  g.font='700 12px "Zen Kaku Gothic New"';const s=visits[day][i],w=g.measureText(s).width;
  const [a,b]=[[x-w/2,y+13],[x-w/2,y-32],[x+16,y-6],[x-w-16,y-6],[x-w/2,y+32],[x-w/2,y-50]].find(([a,b])=>free(labels,[a,b,a+w,b+15]))||[x-w/2,y+13];
  labels.push([a,b,a+w,b+15]);text(s,a,b,'#000',g.font,'left');});""")
