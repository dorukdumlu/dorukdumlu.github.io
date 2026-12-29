/* The dots on the first page. One field of dots, drawn over the page, takes the shape of whatever the page talks about:
   the "3.", the agent's voice, an amount that loses its period, a cough, a letter. Every shape is made in the browser
   from the thing itself: the picture of a sound or the letters of a word.

   A place for a shape is an element with data-dots. The one nearest to the middle of the window holds the dots; when
   another takes over, they fly there. The canvas always sits inside the part of the page that holds the place, so the
   browser scrolls the dots together with the words. A canvas fixed to the window cannot do that: a phone scrolls first
   and lets the script draw later, and the dots shake. Needs site.js (all, calm, play, stop, sound) and home.js (places, SIGN, THREE). */

(() => {
  const N = innerWidth < 761 ? 6200 : 9000, INK = [243, 243, 241], PINK = [255, 61, 110];
  const f32 = () => new Float32Array(N);
  const X = f32(), Y = f32(), VX = f32(), VY = f32(), R = f32(), C = f32(), B = f32();     // where a dot is: place, speed, size, pink, light
  const TX = f32(), TY = f32(), TR = f32(), TC = f32(), TB = f32(), K = f32();             // where it should be, and how hard it is pulled
  const seed = Float32Array.from({ length: N }, (_, i) => (Math.sin(i * 127.1 + 311.7) * 43758.5453 % 1 + 1) % 1);
  const still = () => calm.matches;

  /* ---------- drawing ---------- */

  const canvas = document.createElement("canvas"), data = new Float32Array(N * 5);
  canvas.className = "field";
  canvas.setAttribute("aria-hidden", "true");
  let gl = null, flat = null, program = null, WW = 0, HH = 0;
  const colour = c => `vec3(${c.map(v => (v / 255).toFixed(4))})`;

  function start() {
    gl = canvas.getContext("webgl", { alpha: true, antialias: false, premultipliedAlpha: true });
    if (!gl) { flat = canvas.getContext("2d"); return; }
    const shader = (type, text) => { const s = gl.createShader(type); gl.shaderSource(s, text); gl.compileShader(s); return s; };
    program = gl.createProgram();
    gl.attachShader(program, shader(gl.VERTEX_SHADER, `
      attribute vec2 p; attribute vec3 q; uniform vec2 win; uniform float dpr; varying float rad; varying vec2 cb;
      void main() { rad = q.x * dpr; cb = q.yz; gl_PointSize = 2. * rad + 2.;
        gl_Position = vec4(p.x / win.x * 2. - 1., 1. - p.y / win.y * 2., 0., 1.); }`));
    gl.attachShader(program, shader(gl.FRAGMENT_SHADER, `
      precision mediump float; varying float rad; varying vec2 cb;
      void main() { float d = length(gl_PointCoord - .5) * (2. * rad + 2.); float a = clamp(rad + .5 - d, 0., 1.) * cb.y;
        gl_FragColor = vec4(mix(${colour(INK)}, ${colour(PINK)}, cb.x) * a, a); }`));
    gl.linkProgram(program);
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, data.byteLength, gl.DYNAMIC_DRAW);
    [["p", 2, 0], ["q", 3, 8]].forEach(([name, size, from]) => {
      const at = gl.getAttribLocation(program, name);
      gl.enableVertexAttribArray(at);
      gl.vertexAttribPointer(at, size, gl.FLOAT, false, 20, from);
    });
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  }

  /* The canvas goes into the part of the page that holds a place: as wide as the page, as tall as the window. Where dots
     are is counted from its corner, so when it moves they are counted again and stay where they were on the screen. */
  const small = matchMedia("(max-width: 760px)");   // there nothing holds still, so the canvas stays in the page itself
  let home = null, base = null, moved = false;
  function settle(host, e) {
    const old = base, page = document.documentElement;
    if (host !== home) host.append(canvas);
    home = host;
    const h = host.getBoundingClientRect(), r = e.getBoundingClientRect();
    canvas.style.width = page.clientWidth + "px";
    const top = getComputedStyle(host).position === "sticky" ? 0
      : Math.max(-(h.top + scrollY), Math.min(page.scrollHeight - h.top - scrollY - canvas.clientHeight, r.top + r.height / 2 - h.top - canvas.clientHeight / 2));
    canvas.style.transform = `translate(${Math.round(-h.left)}px,${Math.round(top)}px)`;   // not left and top: browsers count those as the page jumping
    fit();
    base = canvas.getBoundingClientRect();
    if (!old) return;
    let mid = 0;
    const right = old.left - base.left;
    for (let i = 0; i < N; i += 50) mid += Y[i] * 50 / N;
    const down = Math.max(-.32 * innerHeight, Math.min(1.32 * innerHeight, mid + old.top)) - base.top - mid;   // from outside the window they come from its edge
    for (let i = 0; i < N; i++) { X[i] += right; TX[i] += right; Y[i] += down; TY[i] += down; }
  }

  function fit() {
    const d = flat ? 1 : Math.min(2, devicePixelRatio || 1);
    WW = canvas.clientWidth;
    HH = canvas.clientHeight;
    if (canvas.width !== Math.round(WW * d)) canvas.width = Math.round(WW * d);   // the same size again would only blink:
    if (canvas.height !== Math.round(HH * d)) canvas.height = Math.round(HH * d); // a phone's address bar comes and goes
    if (!gl) return;
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.uniform2f(gl.getUniformLocation(program, "win"), WW, HH);
    gl.uniform1f(gl.getUniformLocation(program, "dpr"), d);
  }

  /* n numbers of data, five for a dot: right, down, size, pink, light. */
  function paint(n) {
    if (gl) {
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, n === data.length ? data : data.subarray(0, n));
      gl.drawArrays(gl.POINTS, 0, n / 5);
      return;
    }
    flat.clearRect(0, 0, WW, HH);
    for (let i = 0; i < n; i += 5) {
      const r = data[i + 2], c = data[i + 3], mix = INK.map((v, k) => v + (PINK[k] - v) * c | 0);
      flat.fillStyle = `rgba(${mix},${data[i + 4]})`;
      flat.fillRect(data[i] - r, data[i + 1] - r, 2 * r, 2 * r);
    }
  }

  /* ---------- shapes ---------- */

  const SHEET = innerWidth < 761 ? 600 : 900;   // pixels across the picture a shape is worked out from

  /* The order in which dots and points are matched: by column, then by height, so that flights do not cross. */
  function order(x, y, n) {
    const by = [...Array(n).keys()].sort((a, b) => x[a] - x[b]), out = [];
    for (let c = 0; c < 90; c++) out.push(...by.slice(Math.round(c * n / 90), Math.round((c + 1) * n / 90)).sort((a, b) => y[a] - y[b]));
    return out;
  }

  /* A worker spreads n points over a picture, more where it is brighter, and evens them out (Lloyd's method). Each shape
     is made twice: roughly, so that no phone waits for it, and once more when nothing else is asked for. */
  const worker = new Worker(URL.createObjectURL(new Blob([order + `
onmessage = ({ data: { w, h, d, n, turns, was } }) => {
    const x = was ? was.x : new Float32Array(n), y = was ? was.y : new Float32Array(n), cells = [], S = 8;
    if (!was) {
    for (let cy = 0; cy < h; cy += S) for (let cx = 0; cx < w; cx += S) cells.push([(cy / S) & 1 ? w - S - cx + (w % S ? S - w % S : 0) : cx, cy]);
    let sum = 0; for (let i = 0; i < d.length; i++) sum += d[i];
    let run = 0, k = 0, rnd = 1; const next = () => (rnd = rnd * 16807 % 2147483647) / 2147483647;
    for (const [cx, cy] of cells) for (let j = cy; j < Math.min(h, cy + S); j++) for (let i = Math.max(0, cx); i < Math.min(w, cx + S); i++) {
      run += d[j * w + i] / sum * n; while (k < n && run > k + .5) { x[k] = i + next(); y[k] = j + next(); k++; } }
    while (k < n) { x[k] = x[k - 1]; y[k] = y[k - 1]; k++; }
    }
    const g = Math.max(3, Math.sqrt(w * h / n)), gw = Math.ceil(w / g) + 1, gh = Math.ceil(h / g) + 1;
    const head = new Int32Array(gw * gh), link = new Int32Array(n), sx = new Float64Array(n), sy = new Float64Array(n), sw = new Float64Array(n);
    for (let turn = 0; turn < turns; turn++) {
      head.fill(-1); sx.fill(0); sy.fill(0); sw.fill(0);
      for (let i = 0; i < n; i++) { const c = (y[i] / g | 0) * gw + (x[i] / g | 0); link[i] = head[c]; head[c] = i; }
      for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
        const v = d[j * w + i]; if (!v) continue;
        const px = i + .5, py = j + .5, cx = px / g | 0, cy = py / g | 0; let best = 1e9, who = -1;
        for (let b = Math.max(0, cy - 1); b <= Math.min(gh - 1, cy + 1); b++) for (let a = Math.max(0, cx - 1); a <= Math.min(gw - 1, cx + 1); a++)
          for (let m = head[b * gw + a]; m >= 0; m = link[m]) { const e = (x[m] - px) ** 2 + (y[m] - py) ** 2; if (e < best) { best = e; who = m; } }
        if (who >= 0) { sx[who] += px * v; sy[who] += py * v; sw[who] += v; } }
      for (let i = 0; i < n; i++) if (sw[i]) { x[i] = sx[i] / sw[i]; y[i] = sy[i] / sw[i]; }
    }
    const by = was ? null : Uint16Array.from(order(x, y, n)); postMessage({ x, y, by }); }`], { type: "text/javascript" })));
  /* One shape at a time; the one the window needs goes first. */
  const jobs = [];
  let busy = null, drawing = false;
  const send = () => { if (busy || !jobs.length) return; busy = jobs.shift(); worker.postMessage(busy.ask); };
  worker.onmessage = ({ data: { x, y, by } }) => { const { done } = busy; busy = null; done(x, y, by); send(); wake(); };

  const sx = i => places[2 * (i % SIGN.n)], sy = i => places[2 * (i % SIGN.n) + 1];
  const rank = new Uint16Array(N);
  order(Float32Array.from({ length: N }, (_, i) => sx(i)), Float32Array.from({ length: N }, (_, i) => sy(i)), N).forEach((dot, at) => { rank[dot] = at; });

  const pad = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c.getContext("2d", { willReadFrequently: true }); };
  const spread = (shape, d, gap) => {
    const { w, h } = shape;
    let sum = 0;
    for (let i = 0; i < d.length; i++) sum += d[i];
    shape.cover = sum / 255 / (w * h);
    shape.n = Math.round(Math.max(700, Math.min(N, gap)) * (innerWidth < 761 ? .85 : 1));
    const done = (x, y, by) => {
      if (by) {
        shape.at = Uint16Array.from({ length: N }, (_, i) => by[Math.floor(rank[i] * shape.n / N)]);
        jobs.push({ shape, done, again: true, ask: { w, h, d, n: shape.n, turns: 12, was: { x, y } } });
      }
      Object.assign(shape, { ready: true, x: x.map(v => v / w), y: y.map(v => v / h),
        b: Float32Array.from(x, (v, i) => d[(y[i] | 0) * w + (v | 0)] / 255) });
      if (shape.after) shape.after(shape);
    };
    const wait = jobs.findIndex(j => j.again);   // a new shape before a better one
    jobs.splice(wait < 0 ? jobs.length : wait, 0, { shape, done, ask: { w, h, d, n: shape.n, turns: 2 } });
    send();
  };

  /* Letters. parts: the text in pieces that can move on their own; lines are pieces that start with a line break. */
  function letters(parts, n = 6500) {
    const shape = { text: true }, size = 300, g0 = pad(10, 10), font = `600 ${size}px "Plain Zero","Atkinson Hyperlegible Next",sans-serif`;
    g0.font = font;
    g0.letterSpacing = "-6px";
    let x = 0, y = size, wide = 0;
    const box = parts.map(t => {
      if (t[0] === "\n") { x = 0; y += size * 1.02; t = t.slice(1); }
      const w = g0.measureText(t).width, m = g0.measureText(t), at = { t, x, y, w, up: m.actualBoundingBoxAscent, down: m.actualBoundingBoxDescent, l: x - m.actualBoundingBoxLeft, r: x + m.actualBoundingBoxRight };
      x += w; wide = Math.max(wide, at.r);
      return at;
    });
    const top = Math.min(...box.map(b => b.y - b.up)), low = Math.max(...box.map(b => b.y + b.down)), left = Math.min(...box.map(b => b.l));
    const s = Math.min(1, SHEET / (wide - left)), w = Math.ceil((wide - left) * s) + 4, h = Math.ceil((low - top) * s) + 4, g = pad(w, h), d = new Uint8Array(w * h);
    g.font = font; g.letterSpacing = "-6px"; g.fillStyle = "#fff"; g.setTransform(s, 0, 0, s, 2 - left * s, 2 - top * s);
    const part = new Uint8Array(w * h);
    box.forEach((b, i) => {
      const x0 = Math.max(0, Math.floor((b.l - left) * s)), y0 = Math.max(0, Math.floor((b.y - b.up - top) * s));
      const pw = Math.min(w - x0, Math.ceil((b.r - b.l) * s) + 4), ph = Math.min(h - y0, Math.ceil((b.up + b.down) * s) + 4);
      if (pw < 1 || ph < 1) return;
      g.save(); g.resetTransform(); g.clearRect(0, 0, w, h); g.restore();
      g.fillText(b.t, b.x, b.y);
      const px = g.getImageData(x0, y0, pw, ph).data;
      for (let j = 0; j < pw * ph; j++) if (px[4 * j + 3] > 100) { const at = (y0 + (j / pw | 0)) * w + x0 + j % pw; d[at] = 255; part[at] = i; }
    });
    Object.assign(shape, { w, h, width: box.map(b => b.w * s / w) });
    shape.after = () => { shape.part = Uint8Array.from(shape.x, (v, i) => {
      const cx = v * w | 0, cy = shape.y[i] * h | 0;
      for (let r = 0; r < 9; r++) for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const j = (cy + b) * w + cx + a; if (d[j]) return part[j]; }
      return 0; });
      shape.b.fill(1); };
    spread(shape, d, n);
    return shape;
  }

  /* Anything drawn by hand, on a sheet of w by h. */
  function drawn(w, h, n, paint) {
    const shape = { w, h, text: true }, g = pad(w, h), d = new Uint8Array(w * h);
    g.fillStyle = "#fff";
    paint(g);
    const px = g.getImageData(0, 0, w, h).data;
    for (let j = 0; j < d.length; j++) d[j] = px[4 * j + 3] > 100 ? 255 : 0;
    shape.after = () => shape.b.fill(1);
    spread(shape, d, n);
    return shape;
  }

  /* The picture of a sound: time to the right, pitch up. cut: the part of the picture, 0 to 1. */
  function voice(src, cut = [0, 1], n = N) {
    const shape = { sound: true }, img = new Image();
    img.onload = () => {
      const w = SHEET, h = Math.round(SHEET * .29), g = pad(w, h), d = new Uint8Array(w * h);
      g.drawImage(img, img.width * cut[0], 0, img.width * (cut[1] - cut[0]), img.height, 0, 0, w, h);
      const px = g.getImageData(0, 0, w, h).data;
      for (let j = 0; j < d.length; j++) { const v = px[4 * j] / 255 * px[4 * j + 3] / 255; d[j] = v < .16 ? 0 : 255 * v ** 1.7; }
      Object.assign(shape, { w, h });
      spread(shape, d, n);
    };
    img.src = src;
    return shape;
  }

  /* ---------- scenes: [when, what] ---------- */

  const shapes = {};
  const shape = (name, make) => {
    const s = shapes[name] || (shapes[name] = make());
    if (drawing && !s.ready) { const at = jobs.findIndex(j => j.shape === s); if (at > 0) jobs.unshift(...jobs.splice(at, 1)); }
    return s;
  };
  const el = name => document.querySelector(`[data-dots="${name}"]`);
  const G = 2600;   // pixels per second per second
  /* How far something has fallen after t seconds, with one small bounce, when the floor is h below. */
  const fall = (t, h) => {
    if (t <= 0) return 0;
    const T = Math.sqrt(2 * h / G);
    if (t < T) return G * t * t / 2;
    const u = t - T, v = G * T * .3, T2 = 2 * v / G;
    return u < T2 ? h - (v * u - G * u * u / 2) : h;
  };
  /* When something falls. With reduced motion nothing does: it is simply down from then on. */
  const falls = (t, at) => {
    if (!still()) return at;
    if (t > at && !scene.down) { scene.down = true; restless = clock; }
    return t > at ? -9 : 99;
  };
  const ramp = (t, a, b) => { const v = Math.max(0, Math.min(1, (t - a) / (b - a))); return v * v * (3 - 2 * v); };

  /* Puts a shape into a box. o: pink, light, head (where a sound is, 0 to 1), move(part) => [right, down] in pixels, sure (parts that follow exactly). */
  function lay(s, r, o = {}) {
    const stretch = s.sound, k = stretch ? 0 : Math.min(r.width / s.w, r.height / s.h);
    const w = stretch ? r.width : s.w * k, h = stretch ? r.height : s.h * k;
    const ox = r.left + (r.width - w) * (o.left ?? .5), oy = r.top + (r.height - h) * (o.top ?? .5);
    const gap = Math.sqrt(s.cover * w * h / s.n), rad = o.rad || (stretch ? Math.max(.9, gap * .52) : Math.max(.75, gap * .42));
    const pink = o.pink ?? 0, head = o.head ?? -1, moves = s.part && o.move ? s.width.map((_, i) => o.move(i, w, h)) : null;
    for (let i = 0; i < N; i++) {
      const j = s.at[i];
      let x = ox + s.x[j] * w, y = oy + s.y[j] * h, z = rad, c = pink, b = stretch ? .55 + .45 * s.b[j] : 1;
      if (moves) { const m = moves[s.part[j]]; x += m[0]; y += m[1]; if (m[2] !== undefined) c = m[2]; if (m[3] !== undefined) b *= m[3]; }
      if (head >= 0) {
        const past = (head - s.x[j]) * w;                       // pixels behind the place that sounds now
        if (past < 0) b *= .62;
        else if (past < 90) { const e = Math.exp(-past / 26); z *= 1 + 1.5 * e; y += (s.y[j] - .5) * h * .16 * e; }
      }
      TX[i] = x; TY[i] = y; TR[i] = z; TC[i] = c; TB[i] = b; K[i] = 0;
    }
    return { ox, oy, w, h };
  }

  /* 1. The sign: one dot for each phrase, so the dots above 6,131 hide. THREE is the state home.js keeps. */
  function sign(r, t) {
    const k = THREE.k, rad = k * .00285;
    for (let i = 0; i < N; i++) {
      const own = i < SIGN.n, v = own ? THREE.right[i] : 1;
      TX[i] = r.left + sx(i) * k; TY[i] = r.top + sy(i) * k;
      TC[i] = v > .5 ? 0 : 1; TB[i] = 1; K[i] = 0;
      TR[i] = !own ? 0 : i === THREE.picked ? Math.max(rad * 3, 6) : v <= 0 ? (i < 2 && THREE.patched ? Math.max(rad * 2.3, 2.6) : rad) : v >= 1 ? rad : rad * (1 + 1.1 * Math.sin(v * Math.PI));
    }
  }

  /* 2. The call. Without sound it runs on its own, with its words, like a film without sound; the button gives it a voice. */
  const rec = document.querySelector(".rec"), parts = rec ? all(".pts span", rec) : [];
  let silent = 0, chosen = false, line = 0;
  function call(r, t, dt) {
    const now = parts.findIndex(e => e.classList.contains("cur")), p = parts[now], a = +p.dataset.a, b = +p.dataset.b;
    const heard = sound && pressed && pressed.closest(".rec");
    if (heard) silent = sound.currentTime;
    else if (!chosen && t > 1.1 && !sound) {
      silent += dt;
      if (silent > +rec.dataset.d) silent = 0;
      showLine(silent);
    }
    if (now !== line) { line = now; restless = clock - .05; }
    const s = shape("ece-" + (now + 1), () => voice(`/assets/sound/ece-tv-${now + 1}.webp`));
    if (parts[now + 1]) shape("ece-" + (now + 2), () => voice(`/assets/sound/ece-tv-${now + 2}.webp`));
    if (!s.ready) return false;
    lay(s, r, { head: heard || silent ? Math.max(0, Math.min(1, (silent - a) / (b - a))) : -1 });
  }

  /* 3. The amount loses its period. */
  const debt = document.querySelector(".debt"), AMOUNT = ["2450", ".", "75", ...(innerWidth < 761 ? [] : [" TL"])];
  function amount(r, t) {
    const s = shape(AMOUNT.join(""), () => letters(AMOUNT, N));
    if (!s.ready) return false;
    const from = falls(t, 1.1), gone = t > from + .35;
    debt.dataset.on = gone ? 1 : 0;
    const w = Math.min(r.width, r.height / s.h * s.w), h = s.h * w / s.w, close = ramp(t, from + .3, from + .75), floor = debt.closest(".pin").getBoundingClientRect().bottom - base.top - h * .13 - 26, drop = fall(t - from, Math.max(20, floor - (r.top + (r.height + h) / 2 - h * .13)));
    const c = i => ramp(t, from + .35 + i * .12, from + .6 + i * .12);
    lay(s, r, { left: 0, move: i => i === 1 ? [0, drop, c(0)] : i === 0 ? [0, 0, c(1)] : [-s.width[1] * w * close, 0, c(i)] });
  }

  /* 4. Two states: what went in, then what came out. The page says which: data-in and data-out are words ("|" starts a
     new line), data-picture is the picture of a sound and the part of it to show, data-wrong is the side in pink.
     A sound that belongs to it runs on the first. */
  const words = text => letters(text.split("|").map((t, i) => i ? "\n" + t : t));
  const first = d => d.picture ? shape(d.picture, () => { const [src, a, b] = d.picture.split(" "); return voice(src, [+a, +b], 7000); }) : shape(d.in, () => words(d.in));
  const second = d => shape(d.out, () => words(d.out));
  function two(r, t, dt, item) {
    const d = item.dataset, heard = sound && item.contains(pressed), a = first(d), b = second(d);
    if (heard) scene.since = clock - 1.45;
    const out = !heard && t > 1.6 && (b.ready || scene.out === true), s = out ? b : a;
    if (!s.ready) return false;
    const box = !out && s.sound ? { left: r.left, width: r.width, top: r.top + r.height * .2, height: r.height * .6 } : r;
    let head = -1;
    if (s.sound) { const own = item.querySelector("[data-src]").dataset; head = heard ? (sound.currentTime - own.a) / (own.b - own.a) : Math.min(1, t / 1.5); }
    lay(s, box, { pink: d.wrong === (out ? "out" : "in") ? 1 : 0, head });
    if (out !== scene.out) { if (scene.out !== undefined) restless = clock; scene.out = out; }
  }

  const one = (name, make, o) => r => { const s = shape(name, make); if (!s.ready) return false; lay(s, r, typeof o === "function" ? o(r, s) : o); };

  /* KAPI in lower case: a careless one puts a dot on the i, the Turkish one has none. So the dot falls off. */
  function undotted(r, t) {
    const first = shape("KAPI", () => letters(["KAPI"])), s = shape("kapi", () => {
      const s = letters(["kap", "i"]), keep = s.after;
      s.after = () => {   // the dot is what stands above the widest gap in the last letter
        keep();
        const last = [...s.part.keys()].filter(j => s.part[j] === 1 && j < s.n).sort((a, b) => s.y[a] - s.y[b]);
        let gap = 0, at = 0;
        for (let q = 1; q < last.length; q++) { const d = s.y[last[q]] - s.y[last[q - 1]]; if (d > gap) { gap = d; at = (s.y[last[q]] + s.y[last[q - 1]]) / 2; } }
        for (let j = 0; j < s.n; j++) if (s.part[j] === 1 && s.y[j] < at) s.part[j] = 2;
        s.width[2] = 0;
      };
      return s;
    });
    if (!first.ready || !s.ready) return false;
    const state = t < 1.3 ? 0 : 1, from = falls(t, 2.7);
    if (scene.out !== state) { if (scene.out !== undefined) restless = clock; scene.out = state; }
    if (!state) { lay(first, r); return; }
    const h = Math.min(r.height, r.width / s.w * s.h), c = 1 - ramp(t, from + .3, from + .7), floor = r.bottom - (r.top + (r.height - h) / 2) - h * .16;
    lay(s, r, { move: i => i === 2 ? [0, fall(t - from, floor), 1, 1 - .5 * ramp(t, from + .5, from + 1)] : [0, 0, c] });
  }

  /* The warning stops: it falls out of the picture. */
  function warning(r, t) {
    const s = shape("!", () => letters(["!"], 5000));
    if (!s.ready) return false;
    const from = falls(t, 1.4), h = Math.min(r.height, r.width / s.w * s.h), low = r.top + (r.height + h) / 2;
    lay(s, r, { pink: 1 });
    if (t > from) for (let i = 0; i < N; i++) {
      const wait = (low - TY[i]) / h * .5 + seed[i] * .3, pile = (seed[i] * 7919 % 1) ** 4 * h * .12, d = fall(t - from - wait, Math.max(1, low - TY[i] - pile));
      if (t > from + wait) { TX[i] += (seed[i] - .5) * r.width * .9 * Math.min(1, d / h * 1.6 + .2); TY[i] += d; TB[i] = 1 - .72 * Math.min(1, d / h * 2); }
    }
  }

  const DRAW = {
    sign, call, amount, two, i: undotted, "!": warning,
    patched: r => { const k = Math.min(r.width / SIGN.w, r.height); for (let i = 0; i < N; i++) { const own = i < SIGN.n, rad = k * .00285;
      TX[i] = r.left + (r.width - SIGN.w * k) / 2 + sx(i) * k; TY[i] = r.top + (r.height - k) / 2 + sy(i) * k; TC[i] = i < 2 ? 1 : 0; TB[i] = 1; K[i] = 0; TR[i] = own ? i < 2 ? Math.max(3, rad * 2.6) : Math.max(.8, rad) : 0; } },
    lines: one("67", () => drawn(900, 700, 6700, g => { for (let i = 0; i < 67; i++) { g.beginPath(); g.arc(45 + i % 10 * 90, 45 + Math.floor(i / 10) * 100, 31, 0, 7); g.fill(); } })),
    keys: (r, t) => { const s = shape("keys", () => letters(["1", " 2", " 3", "\n4", " 5", " 6", "\n7", " 8", " 9", "\n*", " 0", " #"], 8000)); if (!s.ready) return false;
      const key = [4, 0, 8, 10][Math.floor(t / .55) % 4], on = t % .55 < .32 && t > .9; lay(s, r, { move: i => [0, 0, 0, on ? i === key ? 1 : .34 : .6] }); },
    nis: one("nis", () => letters(["NİS."])),
    tr: one("tr", () => letters(["tr"])),
    end: r => { const c = r.left + r.width / 2, d = r.top + r.height / 2; for (let i = 0; i < N; i++) { const a = i * 2.399963, q = Math.sqrt(i / N) * r.width / 2; TX[i] = c + Math.cos(a) * q; TY[i] = d + Math.sin(a) * q; TR[i] = 1; TC[i] = 0; TB[i] = 1; K[i] = 0; } },
  };

  /* ---------- which scene holds the dots ---------- */

  const spots = all("[data-dots]"), flows = all(".flow");
  let scene = {}, clock = 0, restless = -9, last = 0, asked = 0;
  function look() {
    const mid = innerHeight / 2;
    let best = null, near = 1e9;
    for (const e of spots) {
      const r = e.getBoundingClientRect();
      if (!r.width || (scene.e && scene.e !== e && (r.top > innerHeight * .96 || r.bottom < innerHeight * .04))) continue;   // not in the window
      const off = Math.abs(r.top + r.height / 2 - mid) * (scene.e === e ? .82 : 1);
      if (off < near) { near = off; best = { e, r }; }
    }
    let name = best.e.dataset.dots, item = null;
    const flow = best.e.closest(".flow");
    if (best.e.className === "slot") {   // on a phone each thing has its own place, above its words
      item = best.e.parentElement;
      name = item.dataset.show;
    } else if (flow) {   // a column of things beside one picture: the one level with the picture
      const line = mid;
      let d = 1e9;
      all("[data-show]", flow).forEach(s => {
        const r = s.getBoundingClientRect(), off = r.top > line ? r.top - line : r.bottom < line ? line - r.bottom : 0;
        if (off < d - 1) { d = off; item = s; }
      });
      name = item.dataset.show;
    }
    return { e: best.e, r: best.r, name, item };
  }

  let mx = -999, my = -999;
  addEventListener("pointermove", e => { if (e.pointerType === "mouse") { mx = e.clientX; my = e.clientY; wake(); } }, { passive: true });
  document.documentElement.addEventListener("pointerleave", () => { mx = my = -999; });

  let begun = false;
  function frame(now) {
    asked = 0;
    const dt = Math.min(.034, (now - last) / 1000 || .016);
    last = now;
    clock += dt;
    let at = look();
    if (scene.e && (at.e !== scene.e || at.item !== scene.item)) {   // the old shape stays in its place until the new one is there
      const now = scene;
      scene = { ...at };
      drawing = true;
      const there = DRAW[at.name](at.r, 0, 0, at.item) !== false;
      drawing = false;
      scene = now;
      if (!there) at = { e: now.e, r: now.e.getBoundingClientRect(), name: now.name, item: now.item };
    }
    const host = small.matches ? document.body : at.e.closest(".pin, .fig, .hero, footer");
    if (host !== home || moved || (small.matches && at.e !== scene.e)) { settle(host, at.e); moved = false; }
    base = canvas.getBoundingClientRect();
    const seen = at.r.bottom > -60 && at.r.top < innerHeight + 60, level = (at.r.top + at.r.height / 2) / innerHeight, ax0 = mx - base.left, ay0 = my - base.top;
    at.r = new DOMRect(at.r.left - base.left, at.r.top - base.top, at.r.width, at.r.height);   // counted from the canvas
    if (at.name !== scene.name || at.e !== scene.e || at.item !== scene.item) {
      if (scene.item) scene.item.classList.remove("cur");
      if (scene.name === "call") { silent = 0; if (!sound) showLine(0); chosen = false; }
      if (begun) restless = clock;
      scene = { ...at, since: clock, top: at.r.top, x: at.r.left };
      if (scene.item) scene.item.classList.add("cur");
    }
    // The shape is fixed to its place: when the place moves (a line above it grew), so do the dots.
    const down = at.r.top - scene.top, right = at.r.left - scene.x;
    scene.top = at.r.top; scene.x = at.r.left;
    if (down || right) for (let i = 0; i < N; i++) { X[i] += right; Y[i] += down; }

    // Nothing happens before it can be seen: the clock of a scene starts when its place is well inside the window.
    if (level > .08 && level < .78) scene.here = true;
    if (!scene.here && !sound) scene.since = clock;
    drawing = true;
    const t = clock - scene.since, ok = DRAW[scene.name](at.r, t, dt, at.item) !== false;
    drawing = false;
    if (!ok) { scene.since = clock; }
    if (!begun && ok) {   // the page starts with one dot: the period
      begun = true;
      const cx = scene.name === "sign" ? at.r.left + SIGN.c[0] * THREE.k : WW / 2, cy = scene.name === "sign" ? at.r.top + SIGN.c[1] * THREE.k : HH / 2;
      for (let i = 0; i < N; i++) { const a = i * 2.399963, q = Math.sqrt(i / N) * 9; X[i] = cx + Math.cos(a) * q; Y[i] = cy + Math.sin(a) * q; R[i] = 1; C[i] = TC[i]; B[i] = 1; }
      restless = clock + .25;
    }
    const flying = clock - restless, calmNow = still(), steps = dt > .02 ? 3 : 2, h = dt / steps, wave = clock * 1.3;
    const swell = calmNow || scene.name === "call" ? 0 : (scene.name === "sign" ? .14 : .07) * (small.matches ? 2 : 1);
    const push = scene.name === "end" ? 0 : scene.name === "sign" ? 7 : 30, f = Math.min(1, dt * (calmNow ? 7 : 11));
    if (ok || flying < 1) for (let i = 0; i < N; i++) {
      const own = seed[i], go = calmNow ? 1 : ramp(flying, own * .28, own * .28 + .35);
      let k = (55 + own * 75) * go + 3;
      if (flying > 1.3) k = 420;
      const tx = TX[i], ty = TY[i];
      let ax = 0, ay = 0;
      const px = tx - ax0, py = ty - ay0, q = px * px + py * py;
      if (q < 6400 && push) { const m = Math.sqrt(q) + .01, by = (1 - m / 80) ** 2 * push; ax = px / m * by; ay = py / m * by; }
      const gx = tx + ax, gy = ty + ay;
      if (calmNow) { X[i] = gx; Y[i] = gy; }
      else {
        const dx = gx - X[i], dy = gy - Y[i], far = Math.abs(dx) + Math.abs(dy), damp = 2 * Math.sqrt(k) * .86, turn = far > 30 && flying < 1.2 ? (own - .5) * 34 * go : 0;
        let x = X[i], y = Y[i], u = VX[i], v = VY[i];
        for (let s = 0; s < steps; s++) {
          u += ((gx - x) * k - (gy - y) * turn - u * damp) * h; v += ((gy - y) * k + (gx - x) * turn - v * damp) * h;
          x += u * h; y += v * h;
        }
        X[i] = x; Y[i] = y; VX[i] = u; VY[i] = v;
      }
      const breath = swell ? 1 + swell * Math.sin(tx * .011 + ty * .007 - wave * 2) : 1;
      if (calmNow && flying < .7) R[i] = TR[i] * ramp(flying, own * .4, own * .4 + .3);
      else R[i] += (TR[i] * breath - R[i]) * f;
      C[i] += (TC[i] - C[i]) * f; B[i] += (TB[i] - B[i]) * f;
    }
    let n = 0;
    for (let i = 0; i < N; i++) {
      if (R[i] < .08 || B[i] < .02 || Y[i] < -20 || Y[i] > HH + 20) continue;
      data[n++] = X[i]; data[n++] = Y[i]; data[n++] = R[i]; data[n++] = C[i]; data[n++] = B[i];
    }
    paint(n);
    if (seen || flying < 2.5 || !ok || (sound && !sound.paused)) wake();
  }
  function wake() { if (!asked && !document.hidden) asked = requestAnimationFrame(frame); }

  /* ---------- the page ---------- */

  addEventListener("scroll", wake, { passive: true });
  addEventListener("resize", () => { moved = true; wake(); });
  document.addEventListener("visibilitychange", wake);
  document.addEventListener("reading", wake);
  document.addEventListener("click", e => {
    wake();
    if (e.target.closest(".pts span, .rec button")) chosen = true;
    const box = e.target.closest("[data-dots]");
    if (!box || box.dataset.dots === "sign") return;
    if (box.dataset.dots === "call") {   // the picture shows one line; a click plays from there
      const p = parts.find(e => e.classList.contains("cur")), r = box.getBoundingClientRect();
      chosen = true;
      return play(rec, rec.querySelector("button.pl"), +p.dataset.a + (e.clientX - r.left) / r.width * (p.dataset.b - p.dataset.a), +rec.dataset.d);
    }
    scene.since = clock; scene.out = undefined; scene.down = false; restless = clock;   // once more
    if (e.pointerType !== "mouse") { mx = e.clientX; my = e.clientY; setTimeout(() => { mx = my = -999; }, 320); }
  });
  canvas.addEventListener("webglcontextlost", e => e.preventDefault());   // a phone may take it back in the background
  canvas.addEventListener("webglcontextrestored", () => { start(); fit(); wake(); });
  start();
  document.fonts.load('600 40px "Atkinson Hyperlegible Next"', "2450.75 TLevetĞşıİ").then(() => document.fonts.load('600 40px "Plain Zero"', "0")).then(() => {
    wake();
    // The next shapes are made ahead, in the order of the page.
    const ahead = [() => shape("ece-1", () => voice("/assets/sound/ece-tv-1.webp")), () => shape(AMOUNT.join(""), () => letters(AMOUNT, N))];
    all("[data-show]").forEach(s => { const d = s.dataset; ahead.push(...(d.show === "two" ? [() => first(d), () => second(d)] : [() => DRAW[d.show]({ left: 0, top: -9e4, bottom: -8e4, width: 100, height: 100 }, 0, 0, s)])); });
    (function next() { const f = ahead.shift(); if (!f) return; f(); setTimeout(next, 120); })();
  });
})();
