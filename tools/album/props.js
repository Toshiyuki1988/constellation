/* props.js — ClaudeBlender の小物(.json + .bin + .jpg)を迷宮に置く部品。コードだけ(画像・成果物は含めない)。
   迷宮ページの drawWorld の最後で PROPS.draw(now,vp,eye) を呼ぶ。座標は迷宮の格子(1 マス=約 3.2 m。WH=1,EYE=.5)。
   def: {dir:'小物/名前', x, z, rot(Yまわり,rad), s(m→マス, 既定 .31), y, tint:[r,g,b], visible:()=>bool, rotZ:(now)=>rad(軸まわりの回転。葉のめくり用), rotX:定数rad(前倒し), sc:(now)=>倍率(0 で非表示), dy:(now)=>高さの加算, rotY:(now)=>Yまわりの加算, tint は関数も可, ghost:(now)=>0..1(幽霊として半透明に描く。縁が光り、ゆらぎ、走査線のように現れる。値が濃さ)} */
(function () {
  const LIST = [];
  let prog = null, gprog = null, G = null;
  const H3 = '#version 300 es\nprecision highp float;\n';
  function makeProg(g) {
    const mk = (ty, src) => { const s = g.createShader(ty); g.shaderSource(s, src); g.compileShader(s); if (!g.getShaderParameter(s, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(s)); return s; };
    const p = g.createProgram();
    g.attachShader(p, mk(g.VERTEX_SHADER, H3 + 'in vec3 aPos;in vec3 aNrm;in vec2 aUv;uniform mat4 uVP,uM;out vec2 vUv;out vec3 vW;void main(){vec4 w=uM*vec4(aPos,1.);vW=w.xyz;vUv=aUv;gl_Position=uVP*w;}'));
    g.attachShader(p, mk(g.FRAGMENT_SHADER, H3 + 'in vec2 vUv;in vec3 vW;uniform sampler2D uTex;uniform vec3 uEye,uFogC,uTint;uniform float uFogD;out vec4 o;void main(){vec3 c=texture(uTex,vUv).rgb*uTint;float d=distance(uEye,vW);float fa=clamp(d/uFogD,0.,.9);o=vec4(mix(c,uFogC,fa),1.);}'));
    g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p));
    return p;
  }
  // 幽霊: 半透明、縁(視線に斜めの面)が光る、ゆらぐ、下から走査線のように現れる。色は元の質感を薄い青白い方へ寄せる
  function makeGhostProg(g) {
    const mk = (ty, src) => { const s = g.createShader(ty); g.shaderSource(s, src); g.compileShader(s); if (!g.getShaderParameter(s, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(s)); return s; };
    const p = g.createProgram();
    g.attachShader(p, mk(g.VERTEX_SHADER, H3 + 'in vec3 aPos;in vec3 aNrm;in vec2 aUv;uniform mat4 uVP,uM;out vec2 vUv;out vec3 vW;out vec3 vN;void main(){vec4 w=uM*vec4(aPos,1.);vW=w.xyz;vN=mat3(uM)*aNrm;vUv=aUv;gl_Position=uVP*w;}'));
    g.attachShader(p, mk(g.FRAGMENT_SHADER, H3 + 'in vec2 vUv;in vec3 vW;in vec3 vN;uniform sampler2D uTex;uniform vec3 uEye,uFogC;uniform float uFogD,uA,uT;out vec4 o;' +
      'float h(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);}' +
      'void main(){vec3 n=normalize(vN),v=normalize(uEye-vW);float fr=pow(1.-abs(dot(n,v)),2.2);' +
      'vec3 base=texture(uTex,vUv).rgb;vec3 c=mix(base,vec3(.72,.86,1.),.55)+vec3(.35,.5,.65)*fr;' +
      'float wob=.88+.12*sin(uT*.0042+vW.y*14.)+.05*sin(uT*.011+vW.x*9.);' +
      'float scan=smoothstep(.0,.12,fract(vW.y*7.-uT*.0007))*.35+.65;' +   // 走査線がゆっくり昇る
      'float a=uA*(.16+.62*fr)*wob*scan;a*=.7+.3*h(floor(vW.xz*50.)+floor(uT*.012));' +   // 粒のちらつき
      'float d=distance(uEye,vW);c=mix(c,uFogC,min(.8,d/uFogD));o=vec4(c,clamp(a,0.,.92));}'));
    g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) throw new Error(g.getProgramInfoLog(p));
    return p;
  }
  async function load(g, def) {
    const base = def.dir + '/' + def.dir.split('/').pop();
    const meta = await (await fetch(base + '.json')).json();
    const buf = await (await fetch(base + '.bin')).arrayBuffer();
    const img = new Image(); img.src = base + '.jpg'; await img.decode();
    const vbo = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, vbo); g.bufferData(g.ARRAY_BUFFER, new Uint8Array(buf, 0, meta.indexOffset), g.STATIC_DRAW);
    const ibo = g.createBuffer(); g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, ibo); g.bufferData(g.ELEMENT_ARRAY_BUFFER, new Uint32Array(buf, meta.indexOffset, meta.indexCount), g.STATIC_DRAW);
    const tex = g.createTexture(); g.bindTexture(g.TEXTURE_2D, tex);
    g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, img); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, false);
    g.generateMipmap(g.TEXTURE_2D); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR);
    const ext = g.getExtension('EXT_texture_filter_anisotropic'); if (ext) g.texParameterf(g.TEXTURE_2D, ext.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    def._g = { vbo, ibo, tex, n: meta.indexCount };
  }
  function model(def, now) {
    const s = (def.s || .31) * (def.sc ? def.sc(now) : 1), ry = (def.rot || 0) + (def.rotY ? def.rotY(now) : 0), c = Math.cos(ry), sn = Math.sin(ry), a = def.rotZ ? def.rotZ(now) : 0, ca = Math.cos(a), sa = Math.sin(a);
    const Rz = [ca, sa, 0, -sa, ca, 0, 0, 0, 1], Ry = [c, 0, -sn, 0, 1, 0, sn, 0, c];   // 列優先 3x3
    const mm = (A, B) => { const o = new Array(9); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { let t = 0; for (let k = 0; k < 3; k++) t += A[k * 3 + i] * B[j * 3 + k]; o[j * 3 + i] = t; } return o; };
    const cx = Math.cos(def.rotX || 0), sx = Math.sin(def.rotX || 0), Rx = [1, 0, 0, 0, cx, sx, 0, -sx, cx];   // 定数の前倒し(面が水平な板を立てる時など)
    const R = mm(Ry, mm(Rx, Rz)), pv = def.pivot || [0, 0, 0];   // pivot: モデル(m)の回転軸の点。軸の周りに Rz を掛ける
    const q = [pv[0] - (Rz[0] * pv[0] + Rz[3] * pv[1] + Rz[6] * pv[2]), pv[1] - (Rz[1] * pv[0] + Rz[4] * pv[1] + Rz[7] * pv[2]), pv[2] - (Rz[2] * pv[0] + Rz[5] * pv[1] + Rz[8] * pv[2])];
    const t = [Ry[0] * q[0] + Ry[3] * q[1] + Ry[6] * q[2], Ry[1] * q[0] + Ry[4] * q[1] + Ry[7] * q[2], Ry[2] * q[0] + Ry[5] * q[1] + Ry[8] * q[2]];
    return new Float32Array([R[0] * s, R[1] * s, R[2] * s, 0, R[3] * s, R[4] * s, R[5] * s, 0, R[6] * s, R[7] * s, R[8] * s, 0, def.x + t[0] * s, (def.y || 0) + (def.dy ? def.dy(now) : 0) + t[1] * s, def.z + t[2] * s, 1]);
  }
  window.PROPS = {
    list: LIST,
    add(def) { LIST.push(def); if (G) load(G, def).catch((e) => console.warn('prop', def.dir, e)); return def; },
    init(g) { G = g; prog = makeProg(g); for (const d of LIST) load(g, d).catch((e) => console.warn('prop', d.dir, e)); },
    draw(g, now, vp, eye, fogOf) { this.drawSolid(g, now, vp, eye, fogOf); this.drawGhost(g, now, vp, eye, fogOf); },
    drawGhost(g, now, vp, eye, fogOf) {
      if (!G || !LIST.some((d) => d.ghost && d._g)) return;
      if (!gprog) gprog = makeGhostProg(g);
      g.activeTexture(g.TEXTURE0);
      const U = (n) => g.getUniformLocation(gprog, n);
      g.useProgram(gprog); g.uniformMatrix4fv(U('uVP'), false, vp); g.uniform3f(U('uEye'), eye[0], eye[1], eye[2]); g.uniform1i(U('uTex'), 0); g.uniform1f(U('uT'), now);
      g.enable(g.BLEND); g.blendFunc(g.SRC_ALPHA, g.ONE_MINUS_SRC_ALPHA); g.depthMask(false);
      for (const d of LIST) {
        if (!d._g || !d.ghost) continue;
        const a = d.ghost(now); if (!(a > .004) || (d.visible && !d.visible(now))) continue;
        const f = fogOf(d.x, d.z);
        g.uniform3fv(U('uFogC'), f.c); g.uniform1f(U('uFogD'), f.d); g.uniform1f(U('uA'), a);
        g.uniformMatrix4fv(U('uM'), false, model(d, now));
        g.bindBuffer(g.ARRAY_BUFFER, d._g.vbo); g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, d._g.ibo);
        for (let i = 0; i < 4; i++) g.disableVertexAttribArray(i);
        const at = (n, sz, off) => { const l = g.getAttribLocation(gprog, n); if (l < 0) return; g.enableVertexAttribArray(l); g.vertexAttribPointer(l, sz, g.FLOAT, false, 32, off); };
        at('aPos', 3, 0); at('aNrm', 3, 12); at('aUv', 2, 24);
        g.bindTexture(g.TEXTURE_2D, d._g.tex); g.drawElements(g.TRIANGLES, d._g.n, g.UNSIGNED_INT, 0);
      }
      g.depthMask(true); g.disable(g.BLEND);
    },
    drawSolid(g, now, vp, eye, fogOf) {
      if (!prog) return;
      g.activeTexture(g.TEXTURE0);
      let used = false;
      for (const d of LIST) {
        if (!d._g || d.ghost || (d.visible && !d.visible(now))) continue;
        if (!used) { g.useProgram(prog); used = true; g.uniformMatrix4fv(g.getUniformLocation(prog, 'uVP'), false, vp); g.uniform3f(g.getUniformLocation(prog, 'uEye'), eye[0], eye[1], eye[2]); g.uniform1i(g.getUniformLocation(prog, 'uTex'), 0); g.activeTexture(g.TEXTURE0); }
        if (d.sc && !(d.sc(now) > .005)) continue;
        const f = fogOf(d.x, d.z), t = typeof d.tint === 'function' ? d.tint(now) : (d.tint || [1, 1, 1]);
        g.uniform3fv(g.getUniformLocation(prog, 'uFogC'), f.c); g.uniform1f(g.getUniformLocation(prog, 'uFogD'), f.d); g.uniform3f(g.getUniformLocation(prog, 'uTint'), t[0], t[1], t[2]);
        g.uniformMatrix4fv(g.getUniformLocation(prog, 'uM'), false, model(d, now));
        g.bindBuffer(g.ARRAY_BUFFER, d._g.vbo); g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, d._g.ibo);
        for (let i = 0; i < 4; i++) g.disableVertexAttribArray(i);
        const at = (n, sz, off) => { const l = g.getAttribLocation(prog, n); if (l < 0) return; g.enableVertexAttribArray(l); g.vertexAttribPointer(l, sz, g.FLOAT, false, 32, off); };
        at('aPos', 3, 0); at('aNrm', 3, 12); at('aUv', 2, 24);
        g.bindTexture(g.TEXTURE_2D, d._g.tex); g.drawElements(g.TRIANGLES, d._g.n, g.UNSIGNED_INT, 0);
      }
    },
  };
})();
