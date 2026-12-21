/* ===== parts3d.js: マップ部屋の共通 3D 部品(2026-12-22)。
 前提: gl, prog, H3, FOGU, fogU, useP, attr, mkTex, mkC, rng, TAU, px/py(歩く位置。のれんが人を避ける)。
 使い方: bambooGrove(x0,x1,z0,z1,本数,種,[空き x,z,半径]) / stone(x,z,幅,高,奥,色) を呼んだら finishMesh()。
 のれんは mkCurtain(x0,z0,x1,z1,上,下,地色,柄色,種)。描画は drawMesh(vp,eye,now,霧のゾーン)・drawCloths(同)。 ===== */
/* ---------- 立体: 坪庭の竹(風で揺れる)と、のれん(布のシミュレーション) ---------- */
const P_MESH=prog(H3+`in vec3 aPos;in vec3 aN;in vec3 aCol;in float aPh;uniform mat4 uVP;uniform float uTime;out vec3 vC;out vec3 vW;out vec3 vN;
void main(){vec3 p=aPos;float h=max(aPos.y,0.);float k=h*h;p.x+=(sin(uTime*1.3+aPh)*.012+sin(uTime*2.9+aPh*1.7)*.004)*k;p.z+=cos(uTime*1.1+aPh*.8)*.009*k;vC=aCol;vN=aN;vW=p;gl_Position=uVP*vec4(p,1.);}`,
H3+`in vec3 vC;in vec3 vW;in vec3 vN;uniform int uZ;`+FOGU+`out vec4 o;
void main(){float l=.5+.5*abs(dot(normalize(vN),normalize(vec3(.3,.8,.4))));vec3 c=vC*l;float d=distance(uEye,vW);o=vec4(mix(c,uFogC[uZ],min(.9,d/uFogD[uZ])),1.);}`);
const P_CLOTH=prog(H3+`in vec3 aPos;in vec2 aUv;uniform mat4 uVP;out vec2 vUv;out vec3 vW;void main(){vUv=aUv;vW=aPos;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec2 vUv;in vec3 vW;uniform sampler2D uTex;uniform int uZ;`+FOGU+`out vec4 o;
void main(){vec4 c=texture(uTex,vUv);float d=distance(uEye,vW);o=vec4(mix(c.rgb*(.78+.22*vUv.y*0.),uFogC[uZ],min(.9,d/uFogD[uZ])),1.);}`);
const MESHV=[];const mv=(x,y,z,nx,ny,nz,r,g2,b,ph)=>MESHV.push(x,y,z,nx,ny,nz,r,g2,b,ph);
const hex=(c)=>[parseInt(c.slice(1,3),16)/255,parseInt(c.slice(3,5),16)/255,parseInt(c.slice(5,7),16)/255];
function bambooGrove(GX0,GX1,GZ0,GZ1,count,seed,clear){const r=rng(seed),SIDES=8;
 for(let i=0;i<count;i++){const bx=GX0+r()*(GX1-GX0),bz=GZ0+r()*(GZ1-GZ0);if(clear&&Math.hypot(bx-clear[0],bz-clear[1])<clear[2]&&r()<.7)continue; // 石などの空き
  const H=.88+r()*.3,rad=.016+r()*.012,lx=(r()-.5)*.06,lz=(r()-.5)*.06,ph=r()*6.28,nodes=Math.floor(H/.14);
  for(let n=0;n<nodes;n++){const y0=n*H/nodes,y1=(n+1)*H/nodes,t0=1-y0/H*.35,t1=1-y1/H*.35,cc=hex(n%2?'#6f9548':'#7aa04f');
   for(let k=0;k<SIDES;k++){const a0=k/SIDES*TAU,a1=(k+1)/SIDES*TAU;
    const P=(a,y,t)=>[bx+lx*y/H+Math.cos(a)*rad*t,y,bz+lz*y/H+Math.sin(a)*rad*t];
    const A=P(a0,y0,t0),B=P(a1,y0,t0),C=P(a1,y1,t1),Dd=P(a0,y1,t1),nA=[Math.cos(a0),0,Math.sin(a0)],nB=[Math.cos(a1),0,Math.sin(a1)];
    for(const[q,nn]of[[A,nA],[B,nB],[C,nB],[A,nA],[C,nB],[Dd,nA]])mv(q[0],q[1],q[2],nn[0],nn[1],nn[2],cc[0],cc[1],cc[2],ph);}
   // 節(少し太く、濃い)
   const yy=y1-.012,tt=t1*1.18,dk=hex('#3f5f2c');
   for(let k=0;k<SIDES;k++){const a0=k/SIDES*TAU,a1=(k+1)/SIDES*TAU;const P=(a,y)=>[bx+lx*y/H+Math.cos(a)*rad*tt,y,bz+lz*y/H+Math.sin(a)*rad*tt];
    const A=P(a0,yy),B=P(a1,yy),C=P(a1,yy+.022),Dd=P(a0,yy+.022);for(const q of[A,B,C,A,C,Dd])mv(q[0],q[1],q[2],Math.cos(a0),0,Math.sin(a0),dk[0],dk[1],dk[2],ph);}
   if(n>=nodes*.45){for(let b=0;b<3;b++){const ang=r()*TAU,len=.16+r()*.1,w=.022,yb=y1,lc=hex(r()<.5?'#4d7a36':'#6c9a45'),
     cx=bx+lx*yb/H,cz=bz+lz*yb/H,tx=cx+Math.cos(ang)*len,tz=cz+Math.sin(ang)*len,ty=yb-.06-r()*.06,px2=-Math.sin(ang)*w,pz2=Math.cos(ang)*w;
     for(const q of[[cx-px2,yb,cz-pz2],[cx+px2,yb,cz+pz2],[tx,ty,tz]])mv(q[0],q[1],q[2],0,1,0,lc[0],lc[1],lc[2],ph);}}}}
}
function stone(sx,sz,w,h,d,c){const r=rng(sx*100+sz);const cc=hex(c),X=[sx-w/2,sx+w/2],Z=[sz-d/2,sz+d/2],Y=[0,h],F=[[0,0,0,1,0,0,[0,1,0],[0,1,1]],];
  const quad=(a,b,c2,d2,n)=>{for(const q of[a,b,c2,a,c2,d2])mv(q[0],q[1],q[2],n[0],n[1],n[2],cc[0]*(.9+r()*.1),cc[1],cc[2],0);};
  quad([X[0],Y[1],Z[0]],[X[1],Y[1],Z[0]],[X[1],Y[1],Z[1]],[X[0],Y[1],Z[1]],[0,1,0]);
  quad([X[0],0,Z[0]],[X[1],0,Z[0]],[X[1],Y[1],Z[0]],[X[0],Y[1],Z[0]],[0,0,-1]);quad([X[1],0,Z[1]],[X[0],0,Z[1]],[X[0],Y[1],Z[1]],[X[1],Y[1],Z[1]],[0,0,1]);
  quad([X[0],0,Z[1]],[X[0],0,Z[0]],[X[0],Y[1],Z[0]],[X[0],Y[1],Z[1]],[-1,0,0]);quad([X[1],0,Z[0]],[X[1],0,Z[1]],[X[1],Y[1],Z[1]],[X[1],Y[1],Z[0]],[1,0,0]);}
let MESHN=0,MESHVBO=null;
function finishMesh(){MESHN=MESHV.length/10;MESHVBO=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,MESHVBO);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(MESHV),gl.STATIC_DRAW);}
// のれん: 点とバネの布。上端を留め、風でゆれ、人が近づくと押しのけられる
const CLOTHS=[];
function mkCurtain(x0,z0,x1,z1,top,bot,c1,c2,seed){const NX=8,NY=14,p=[],q=[];const cv2=mkC(128,256),x=cv2.getContext('2d');x.fillStyle=c1;x.fillRect(0,0,128,256);x.fillStyle=c2;for(let j=0;j<8;j++)for(let i=0;i<5;i++){x.beginPath();x.arc(i*28+(j%2?14:0),j*34+12,8,0,TAU);x.fill();}
 x.fillStyle='#0003';x.fillRect(0,0,128,8);
 for(let j=0;j<=NY;j++)for(let i=0;i<=NX;i++){const u=i/NX,v=j/NY,X=x0+(x1-x0)*u,Z=z0+(z1-z0)*u,Y=top-(top-bot)*v;p.push([X,Y,Z]);q.push([X,Y,Z]);}
 const tex=mkTex(cv2),buf=gl.createBuffer(),rest=[Math.hypot(x1-x0,z1-z0)/NX,(top-bot)/NY];
 CLOTHS.push({NX,NY,p,q,rest,tex,buf,seed,tex0:tex});}
let clothT=0;
function stepCloth(now){const dt=Math.min(.033,Math.max(0,(now-clothT)/1000));clothT=now;if(dt<=0)return;const t=now/1000;
 for(const c of CLOTHS){const{NX,NY,p,q,rest}=c;
  for(let j=1;j<=NY;j++)for(let i=0;i<=NX;i++){const k=j*(NX+1)+i,a=p[k],b=q[k];const vx=(a[0]-b[0])*.97,vy=(a[1]-b[1])*.97,vz=(a[2]-b[2])*.97;b[0]=a[0];b[1]=a[1];b[2]=a[2];
   const wind=(Math.sin(t*.8+a[2]*3+c.seed)*.5+.5)*.22+Math.sin(t*2.3+a[1]*6)*.05,w=wind*(j/NY);
   a[0]+=vx+(w+.02)*dt*dt*40;a[1]+=vy-1.1*dt*dt;a[2]+=vz+Math.sin(t*1.7+i)*.01*dt*dt*40;
   const dx=a[0]-px,dz=a[2]-py,d=Math.hypot(dx,dz);if(d<.34&&d>1e-4&&a[1]<1.0){const push=(.34-d)*.7;a[0]+=dx/d*push;a[2]+=dz/d*push;}}
  for(let it=0;it<4;it++){
   for(let j=0;j<=NY;j++)for(let i=0;i<=NX;i++){const k=j*(NX+1)+i;
    for(const[di,dj,rl]of[[1,0,rest[0]],[0,1,rest[1]]]){const ii=i+di,jj=j+dj;if(ii>NX||jj>NY)continue;const A=p[k],B=p[jj*(NX+1)+ii],dx=B[0]-A[0],dy=B[1]-A[1],dz=B[2]-A[2],d=Math.hypot(dx,dy,dz)||1e-6,df=(d-rl)/d*.5;
     const pa=j===0,pb=jj===0;if(!pa){A[0]+=dx*df*(pb?2:1);A[1]+=dy*df*(pb?2:1);A[2]+=dz*df*(pb?2:1);}if(!pb){B[0]-=dx*df*(pa?2:1);B[1]-=dy*df*(pa?2:1);B[2]-=dz*df*(pa?2:1);}}}}}}
function drawCloths(vp,eye,now,zone){stepCloth(now);useP(P_CLOTH);gl.uniformMatrix4fv(P_CLOTH.u('uVP'),false,vp);fogU(P_CLOTH,now/1000,eye);gl.uniform1i(P_CLOTH.u('uZ'),zone);gl.uniform1i(P_CLOTH.u('uTex'),0);gl.activeTexture(gl.TEXTURE0);
 for(const c of CLOTHS){const{NX,NY,p}=c,arr=[];for(let j=0;j<NY;j++)for(let i=0;i<NX;i++){const idx=[[i,j],[i+1,j],[i+1,j+1],[i,j],[i+1,j+1],[i,j+1]];for(const[a,b]of idx){const v=p[b*(NX+1)+a];arr.push(v[0],v[1],v[2],a/NX,b/NY);}}
  gl.bindBuffer(gl.ARRAY_BUFFER,c.buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(arr),gl.DYNAMIC_DRAW);attr(P_CLOTH,'aPos',3,5,0);attr(P_CLOTH,'aUv',2,5,3);gl.bindTexture(gl.TEXTURE_2D,c.tex);gl.drawArrays(gl.TRIANGLES,0,arr.length/5);}}
function drawMesh(vp,eye,now,zone){if(!MESHN)return;useP(P_MESH);gl.uniformMatrix4fv(P_MESH.u('uVP'),false,vp);fogU(P_MESH,now/1000,eye);gl.uniform1i(P_MESH.u('uZ'),zone);gl.bindBuffer(gl.ARRAY_BUFFER,MESHVBO);
 attr(P_MESH,'aPos',3,10,0);attr(P_MESH,'aN',3,10,3);attr(P_MESH,'aCol',3,10,6);attr(P_MESH,'aPh',1,10,9);gl.drawArrays(gl.TRIANGLES,0,MESHN);}

