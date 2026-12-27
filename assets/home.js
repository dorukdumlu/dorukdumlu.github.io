// Home page: scroll progress, section label, menu, link wipe, and a particle field that changes shape
// with the section in view. Plain WebGL 1, no libraries. Without WebGL the page is the same minus the field.
(() => {
  "use strict";
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const sections = Array.from(document.querySelectorAll("[data-shape]"));
  const label = document.getElementById("section-label");
  const progress = document.getElementById("progress");
  const menuBtn = document.getElementById("menu-btn");
  const menu = document.getElementById("menu");

  // ---- menu ----
  function setMenu(open) {
    menu.classList.toggle("open", open);
    document.body.classList.toggle("menu-open", open);
    menuBtn.setAttribute("aria-expanded", String(open));
  }
  menuBtn.addEventListener("click", () => setMenu(!menu.classList.contains("open")));
  menu.addEventListener("click", (e) => { if (e.target.closest("a")) setMenu(false); });
  addEventListener("keydown", (e) => { if (e.key === "Escape") setMenu(false); });

  // ---- wipe into a post ----
  document.addEventListener("click", (e) => {
    const a = e.target.closest('a[href^="/blog/"]');
    if (!a || reduce || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    const d = document.createElement("div");
    d.className = "wipe";
    d.style.left = e.clientX + "px";
    d.style.top = e.clientY + "px";
    document.body.appendChild(d);
    requestAnimationFrame(() => requestAnimationFrame(() => d.classList.add("go")));
    setTimeout(() => { location.href = a.href; }, 480);
  });
  addEventListener("pageshow", () => document.querySelectorAll(".wipe").forEach((w) => w.remove()));

  // ---- scroll state shared by the chrome and the field ----
  // Headings come up word by word: wrap each word of a .split heading in a clipping span.
  document.querySelectorAll(".split").forEach((h) => {
    let i = 0;
    const walk = document.createTreeWalker(h, NodeFilter.SHOW_TEXT);
    const texts = [];
    while (walk.nextNode()) texts.push(walk.currentNode);
    texts.forEach((node) => {
      const frag = document.createDocumentFragment();
      node.textContent.split(/(\s+)/).forEach((part) => {
        if (!part) return;
        if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(" ")); return; }
        const outer = document.createElement("span"), inner = document.createElement("span");
        outer.className = "w";
        inner.textContent = part;
        inner.style.setProperty("--i", i++);
        outer.appendChild(inner);
        frag.appendChild(outer);
      });
      node.replaceWith(frag);
    });
  });

  // Stage mode (wide screens): panels are fixed and stacked, and a track of empty blocks gives the page
  // its scroll length. Flow mode (phones): panels are ordinary sections.
  const root = document.documentElement;
  const wide = matchMedia("(min-width: 1100px) and (min-height: 560px) and (orientation: landscape)");
  const track = document.createElement("div");
  sections.forEach(() => { const d = document.createElement("div"); d.className = "snap"; track.appendChild(d); });
  let stage = false;
  function setMode() {
    const frac = stage ? scrollY / innerHeight : 0;
    stage = wide.matches;
    root.classList.toggle("stage", stage);
    if (stage && !track.parentNode) document.body.insertBefore(track, document.querySelector("main"));
    if (!stage && track.parentNode) track.remove();
    if (stage && frac) scrollTo(0, frac * innerHeight);
  }
  setMode();
  wide.addEventListener("change", () => { setMode(); measure(); chrome(); });

  function goTo(k) {
    root.classList.add("moved"); // from now on the hero animates like the other panels
    if (stage) scrollTo(0, k * innerHeight);
    else sections[k].scrollIntoView();
  }
  const here = () => Math.round(scrollY / innerHeight);
  function step(d) {
    const k = here() + d;
    if (k >= 0 && k < sections.length) goTo(k);
  }

  // On stage one wheel gesture or key press moves one panel. Touch and the scrollbar stay native.
  let lock = 0, acc = 0, lastWheel = 0;
  addEventListener("wheel", (e) => {
    if (!stage || e.ctrlKey || menu.classList.contains("open")) return;
    e.preventDefault();
    const now = performance.now();
    if (now - lastWheel > 200) acc = 0;
    lastWheel = now;
    // A trackpad keeps sending a tail of small deltas for up to a second after the swipe. While the
    // stream continues, the lock stays on, so one swipe moves one panel however long its tail is.
    if (now < lock) { lock = Math.max(lock, now + 160); return; }
    acc += e.deltaY;
    if (Math.abs(acc) < 40) return;
    lock = now + 850;
    step(acc > 0 ? 1 : -1);
    acc = 0;
  }, { passive: false });
  addEventListener("keydown", (e) => {
    if (!stage || e.altKey || e.ctrlKey || e.metaKey || menu.classList.contains("open")) return;
    if (e.target.closest && e.target.closest("a, button, input, textarea") && e.key === " ") return;
    const d = { ArrowDown: 1, PageDown: 1, " ": 1, ArrowUp: -1, PageUp: -1 }[e.key];
    if (d) { e.preventDefault(); step(d); }
    else if (e.key === "Home") { e.preventDefault(); goTo(0); }
    else if (e.key === "End") { e.preventDefault(); goTo(sections.length - 1); }
  });
  // Tabbing into a link on another panel brings that panel up.
  document.addEventListener("focusin", (e) => {
    const k = sections.indexOf(e.target.closest ? e.target.closest(".panel") : null);
    if (stage && k >= 0 && k !== here()) goTo(k);
  });
  const count = document.getElementById("count");
  const two = (n) => String(n).padStart(2, "0");
  document.addEventListener("click", (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (!a) return;
    if (a.id === "hint") { e.preventDefault(); step(1); return; }
    const k = sections.findIndex((s) => "#" + s.id === a.getAttribute("href"));
    if (k < 0) return;
    e.preventDefault();
    goTo(k);
  });

  let anchors = []; // scrollY at which each section is centred
  function measure() {
    anchors = stage
      ? sections.map((s, k) => k * innerHeight)
      : sections.map((s) => s.offsetTop + s.offsetHeight / 2 - innerHeight / 2);
  }
  function position() {
    // Returns {i, t}: between section i and i+1, t in [0,1] after easing.
    const y = scrollY;
    if (y <= anchors[0]) return { i: 0, t: 0 };
    const last = anchors.length - 1;
    if (y >= anchors[last]) return { i: last, t: 0 };
    let i = 0;
    while (i < last && y >= anchors[i + 1]) i++;
    const f = (y - anchors[i]) / (anchors[i + 1] - anchors[i]);
    const e = Math.min(1, Math.max(0, (f - 0.3) / 0.4));
    return { i, t: e * e * (3 - 2 * e) };
  }
  function chrome() {
    const max = document.documentElement.scrollHeight - innerHeight;
    progress.style.transform = `scaleX(${max > 0 ? scrollY / max : 0})`;
    const { i, t } = position();
    const k = t > 0.5 ? i + 1 : i, cur = sections[k];
    if (label.textContent !== cur.dataset.label) label.textContent = cur.dataset.label;
    sections.forEach((s, n) => s.classList.toggle("on", n === k));
    if (count) count.textContent = two(k + 1) + " / " + two(sections.length);
    document.body.classList.toggle("at-end", stage ? k === sections.length - 1 : scrollY > 40);
    // header colour follows the panel on stage, or the band under the header in flow mode
    const under = stage ? cur : sections.find((s) => { const r = s.getBoundingClientRect(); return r.top <= 40 && r.bottom > 40; });
    document.body.classList.toggle("on-dark", !!under && under.classList.contains("night"));
  }
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  function jumpToHash() {
    const k = sections.findIndex((s) => "#" + s.id === location.hash);
    if (k < 0 || !stage) return;
    root.style.scrollBehavior = "auto";
    scrollTo(0, k * innerHeight);
    root.style.scrollBehavior = "";
  }
  // The browser's own jump to a fixed panel lands at the top, so repeat ours after it.
  jumpToHash();
  addEventListener("load", () => requestAnimationFrame(jumpToHash));
  addEventListener("hashchange", jumpToHash);
  measure();
  chrome();
  addEventListener("scroll", chrome, { passive: true });
  addEventListener("scroll", () => { if (scrollY > 0) root.classList.add("moved"); }, { passive: true });
  addEventListener("resize", () => { measure(); chrome(); });
  if (document.fonts) document.fonts.ready.then(() => { measure(); chrome(); });

  // ---- upstream fixes: the list picks which diff is shown ----
  const osList = document.getElementById("os-list");
  if (osList) {
    root.classList.add("os-js");
    const pick = (b) => {
      osList.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      document.querySelectorAll("#open-source .diff").forEach((f) => f.classList.toggle("on", f.id === "d-" + b.dataset.d));
    };
    const from = (e) => e.target.closest && e.target.closest("button");
    osList.addEventListener("click", (e) => { if (from(e)) pick(from(e)); });
    osList.addEventListener("focusin", (e) => { if (from(e)) pick(from(e)); });
    osList.addEventListener("pointerover", (e) => { if (e.pointerType === "mouse" && from(e)) pick(from(e)); });
  }

  // ---- one dot, three readers: before and with the fixes ----
  const dot = document.getElementById("dot");
  if (dot) {
    dot.classList.add("js");
    dot.dataset.v = "before";
    const sw = dot.querySelector(".sw");
    sw.hidden = false;
    sw.addEventListener("click", (e) => {
      const b = e.target.closest("button");
      if (!b) return;
      dot.dataset.v = b.dataset.v;
      sw.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    });
  }

  // ---- Turkish letters in examples and diffs show their code point and UTF-8 bytes ----
  {
    const enc = new TextEncoder(), tr = /[çğıöşüÇĞİÖŞÜ]/;
    const hex = (n) => n.toString(16).toUpperCase().padStart(2, "0");
    document.querySelectorAll(".ex, .diff pre").forEach((box) => {
      const walk = document.createTreeWalker(box, NodeFilter.SHOW_TEXT), nodes = [];
      while (walk.nextNode()) if (tr.test(walk.currentNode.textContent)) nodes.push(walk.currentNode);
      nodes.forEach((node) => {
        const frag = document.createDocumentFragment();
        node.textContent.split(/([çğıöşüÇĞİÖŞÜ])/).forEach((part) => {
          if (!tr.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
          const bytes = Array.from(enc.encode(part)), s = document.createElement("span");
          s.className = "by";
          s.textContent = part;
          s.dataset.b = part + "  U+" + part.codePointAt(0).toString(16).toUpperCase().padStart(4, "0") +
            "  " + bytes.map(hex).join(" ") + "  " + bytes.length + " bytes in UTF-8";
          frag.appendChild(s);
        });
        node.replaceWith(frag);
      });
    });
    const tip = document.createElement("div");
    tip.id = "bytes";
    tip.hidden = true;
    document.body.appendChild(tip);
    const showTip = (e) => {
      const s = e.target.closest && e.target.closest(".by");
      if (!s) { tip.hidden = true; return; }
      const r = s.getBoundingClientRect();
      tip.textContent = s.dataset.b;
      tip.hidden = false;
      const half = tip.offsetWidth / 2 + 8;
      tip.style.left = Math.min(Math.max(r.left + r.width / 2, half), innerWidth - half) + "px";
      tip.style.top = r.top - 6 + "px";
    };
    document.addEventListener("pointerover", showTip);
    document.addEventListener("click", showTip);
    addEventListener("scroll", () => { tip.hidden = true; }, { passive: true });
  }

  // ---- the agent's voice ----
  // The hero button plays six lines of the Turkish TV survey. While they play, the particle
  // field takes its shape from the sound: eight frequency bands, low at the bottom of the sphere.
  // The bands come from a table built ahead of time (scripts/build_voice_bands.py), read at
  // audio.currentTime. A live Web Audio analyser gave nothing on some phones, and routing the clip
  // through Web Audio put it under the iPhone's silent switch.
  const voice = new Float32Array(8);
  let sampleVoice = () => {};
  const playBtn = document.getElementById("ece-play");
  if (playBtn) {
    const audio = new Audio();
    audio.preload = "none";
    audio.src = "/assets/audio/ece-tv.mp3";
    const txt = playBtn.querySelector(".t"), idle = txt.textContent;
    const parts = [[0, "Opening"], [9.55, "Consent"], [17.94, "Screening"], [27.21, "List question"], [46.0, "1 to 10 scale"], [60.0, "Closing"]];
    const FPS = 30; // frames per second in the table, eight bytes a frame
    let table = null;
    function wire() {
      if (table) return;
      table = new Uint8Array(0);
      fetch("/assets/audio/ece-tv.bands").then((r) => r.ok ? r.arrayBuffer() : null)
        .then((b) => { if (b) table = new Uint8Array(b); }, () => {});
    }
    function show() {
      const on = !audio.paused && !audio.ended;
      playBtn.classList.toggle("playing", on);
      playBtn.setAttribute("aria-pressed", String(on));
      if (!on) { txt.textContent = idle; return; }
      let name = parts[0][1];
      for (const [t, n] of parts) if (audio.currentTime >= t) name = n;
      txt.textContent = name;
    }
    playBtn.addEventListener("click", () => {
      wire();
      if (audio.paused) audio.play().catch(() => {}); else audio.pause();
    });
    for (const ev of ["play", "pause", "ended", "timeupdate"]) audio.addEventListener(ev, show);
    sampleVoice = () => {
      const frames = table ? table.length / 8 : 0;
      const on = frames > 1 && !audio.paused;
      const f = on ? Math.min(audio.currentTime * FPS, frames - 1.001) : 0, f0 = Math.floor(f), w = f - f0;
      for (let b = 0; b < 8; b++) {
        const v = on ? (table[f0 * 8 + b] * (1 - w) + table[(f0 + 1) * 8 + b] * w) / 255 : 0;
        voice[b] += (v - voice[b]) * (v > voice[b] ? 0.5 : 0.12);
      }
    };
  }

  // ---- particle field ----
  const canvas = document.getElementById("field");
  const gl = canvas.getContext("webgl", { antialias: false, alpha: true, premultipliedAlpha: false });
  if (!gl) { canvas.remove(); return; }

  const small = () => innerWidth <= 760;
  const N = small() ? 12000 : 46000;

  function rng(seed) {
    let s = seed >>> 0;
    return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  }

  function sphere(seed) {
    const r = rng(seed), out = new Float32Array(N * 3), g = Math.PI * (3 - Math.sqrt(5));
    for (let i = 0; i < N; i++) {
      const y = 1 - (2 * (i + 0.5)) / N, rad = Math.sqrt(1 - y * y), th = g * i, k = 1 + (r() - 0.5) * 0.05;
      out[i * 3] = Math.cos(th) * rad * k;
      out[i * 3 + 1] = y * k;
      out[i * 3 + 2] = Math.sin(th) * rad * k;
    }
    return out;
  }

  // Draw something black on a small 2D canvas, then scatter the particles over its filled pixels.
  function fromDrawing(seed, draw, depth = 0.12) {
    const S = 256, c = document.createElement("canvas");
    c.width = c.height = S;
    const x = c.getContext("2d", { willReadFrequently: true });
    x.fillStyle = x.strokeStyle = "#000";
    draw(x, S);
    const d = x.getImageData(0, 0, S, S).data, px = [];
    let x0 = S, x1 = 0, y0 = S, y1 = 0;
    for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
      if (d[(j * S + i) * 4 + 3] > 128) {
        px.push(i, j);
        if (i < x0) x0 = i; if (i > x1) x1 = i; if (j < y0) y0 = j; if (j > y1) y1 = j;
      }
    }
    if (!px.length) return sphere(seed);
    const r = rng(seed), out = new Float32Array(N * 3);
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, sc = 2 / Math.max(x1 - x0, y1 - y0, 1);
    const n = px.length / 2;
    for (let k = 0; k < N; k++) {
      const p = Math.floor(r() * n) * 2;
      out[k * 3] = (px[p] - cx + r() - 0.5) * sc;
      out[k * 3 + 1] = -(px[p + 1] - cy + r() - 0.5) * sc;
      out[k * 3 + 2] = (r() - 0.5) * 2 * depth;
    }
    return out;
  }

  function text(str, weight = 600) {
    return (x, S) => {
      let size = S * 0.7;
      x.font = `${weight} ${size}px Syne, sans-serif`;
      const w = x.measureText(str).width;
      if (w > S * 0.92) { size *= (S * 0.92) / w; x.font = `${weight} ${size}px Syne, sans-serif`; }
      x.textAlign = "center";
      x.textBaseline = "middle";
      x.fillText(str, S / 2, S / 2);
    };
  }

  const drawings = {
    // The characters that trip a Turkish TTS: an ordinal dot, the lira sign, the soft g, a slash.
    ordinal: text("3."),
    lira: text("₺"),
    soft: text("ğ"),
    hours: text("7/24"),
    alo: text("Alo"), // how Turks answer the phone
    branch: (x, S) => {
      x.lineWidth = S * 0.05; x.lineCap = "round";
      const a = S * 0.36, b = S * 0.66;
      x.beginPath(); x.moveTo(a, S * 0.08); x.lineTo(a, S * 0.92); x.stroke();
      x.beginPath(); x.moveTo(a, S * 0.74); x.bezierCurveTo(a, S * 0.62, b, S * 0.66, b, S * 0.52);
      x.lineTo(b, S * 0.42); x.bezierCurveTo(b, S * 0.3, a, S * 0.32, a, S * 0.22); x.stroke();
      for (const [cx, cy] of [[a, S * 0.86], [a, S * 0.5], [b, S * 0.47], [a, S * 0.14]]) {
        x.beginPath(); x.arc(cx, cy, S * 0.065, 0, Math.PI * 2); x.fill();
      }
    },
    wave: (x, S) => {
      const bars = 44, w = (S * 0.9) / bars;
      for (let i = 0; i < bars; i++) {
        const env = Math.abs(Math.sin(i * 0.33) * Math.sin(i * 0.11 + 1.1)) * 0.8 + 0.08;
        const h = env * S * 0.8;
        x.fillRect(S * 0.05 + i * w, S / 2 - h / 2, w * 0.55, h);
      }
    },
  };

  let shapes = [];
  function buildShapes() {
    shapes = sections.map((s, k) => {
      const name = s.dataset.shape;
      if (name === "sphere" || !drawings[name]) return sphere(k + 1);
      return fromDrawing(k + 1, drawings[name], name === "wave" ? 0.25 : 0.1);
    });
  }

  // ---- GL setup ----
  const vs = `
    attribute vec3 aPos; attribute float aSeed;
    uniform float uTime, uRot, uScale, uAspect, uSize, uGain; uniform vec2 uOffset; uniform float uVoice[8];
    varying float vA; varying float vY;
    void main() {
      vec3 p = aPos;
      vY = clamp(p.y * 0.5 + 0.5, 0.0, 1.0);
      float s = aSeed * 6.2831;
      float band = vY * 7.0, v = 0.0;
      for (int n = 0; n < 8; n++) v += uVoice[n] * max(0.0, 1.0 - abs(band - float(n)));
      p *= 1.0 + v * uGain * (0.75 + 0.5 * aSeed);
      p += 0.012 * vec3(sin(uTime * 1.1 + s), cos(uTime * 0.9 + s * 1.3), sin(uTime * 0.7 + s * 0.7));
      float c = cos(uRot), n = sin(uRot);
      p = vec3(c * p.x + n * p.z, p.y, -n * p.x + c * p.z);
      float k = 1.0 / (1.0 + p.z * 0.35);
      vec2 xy = p.xy * k * uScale;
      xy.x /= uAspect;
      gl_Position = vec4(xy + uOffset, 0.0, 1.0);
      gl_PointSize = uSize * k;
      vA = clamp(0.2 + 0.7 * k, 0.0, 1.0);
    }`;
  const fs = `
    precision mediump float;
    uniform vec3 uColor, uColor2; uniform float uAlpha; varying float vA; varying float vY;
    void main() {
      vec2 d = gl_PointCoord - 0.5;
      if (dot(d, d) > 0.25) discard;
      gl_FragColor = vec4(mix(uColor, uColor2, vY), vA * uAlpha);
    }`;
  function compile(type, src) {
    const sh = gl.createShader(type);
    gl.shaderSource(sh, src);
    gl.compileShader(sh);
    if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
    return sh;
  }
  let prog;
  try {
    prog = gl.createProgram();
    gl.attachShader(prog, compile(gl.VERTEX_SHADER, vs));
    gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
  } catch (err) {
    canvas.remove();
    return;
  }
  gl.useProgram(prog);
  const U = {};
  for (const n of ["uTime", "uRot", "uScale", "uAspect", "uSize", "uGain", "uVoice", "uOffset", "uColor", "uColor2", "uAlpha"]) U[n] = gl.getUniformLocation(prog, n);

  const pos = new Float32Array(N * 3);
  const posBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);
  gl.bufferData(gl.ARRAY_BUFFER, pos, gl.DYNAMIC_DRAW);
  const aPos = gl.getAttribLocation(prog, "aPos");
  gl.enableVertexAttribArray(aPos);
  gl.vertexAttribPointer(aPos, 3, gl.FLOAT, false, 0, 0);

  const seeds = new Float32Array(N), r = rng(99);
  for (let i = 0; i < N; i++) seeds[i] = r();
  const seedBuf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, seedBuf);
  gl.bufferData(gl.ARRAY_BUFFER, seeds, gl.STATIC_DRAW);
  const aSeed = gl.getAttribLocation(prog, "aSeed");
  gl.enableVertexAttribArray(aSeed);
  gl.vertexAttribPointer(aSeed, 1, gl.FLOAT, false, 0, 0);

  gl.enable(gl.BLEND);
  gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
  gl.clearColor(0, 0, 0, 0);

  function hex(v) {
    const m = /#?([0-9a-f]{6})/i.exec(v.trim());
    const n = m ? parseInt(m[1], 16) : 0x4318ff;
    return [(n >> 16) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }
  let colLight, colDark, colWarm;
  function readColors() {
    colWarm = hex(getComputedStyle(document.documentElement).getPropertyValue("--dot-warm"));
    const cs = getComputedStyle(document.documentElement);
    colLight = hex(cs.getPropertyValue("--dot-light"));
    colDark = hex(cs.getPropertyValue("--dot-dark"));
  }
  readColors();

  let dpr = 1, aspect = 1, dirty = true;
  function resize() {
    dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(innerWidth * dpr);
    canvas.height = Math.round(innerHeight * dpr);
    gl.viewport(0, 0, canvas.width, canvas.height);
    aspect = innerWidth / innerHeight;
    dirty = true;
  }
  resize();
  addEventListener("resize", resize);
  addEventListener("scroll", () => { dirty = true; }, { passive: true });

  // Where each section wants its shape: on the side away from the text.
  function placement(s) {
    if (stage) return [0, 0]; // centred, the text sits on both sides of it
    return s.classList.contains("night") ? [0, 0.42] : [0, 0.5];
  }
  const mix = (a, b, t) => a + (b - a) * t;

  function frame(now) {
    const time = reduce ? 0 : now / 1000;
    const { i, t } = position();
    const j = Math.min(i + 1, shapes.length - 1);
    const A = shapes[i], B = shapes[j];
    for (let k = 0; k < pos.length; k++) pos[k] = A[k] + (B[k] - A[k]) * t;
    gl.bindBuffer(gl.ARRAY_BUFFER, posBuf);
    gl.bufferSubData(gl.ARRAY_BUFFER, 0, pos);

    const pa = placement(sections[i]), pb = placement(sections[j]);
    const rotOf = (s) => reduce ? 0 : (s.dataset.shape === "sphere" ? time * 0.18 : Math.sin(time * 0.45) * 0.35);
    const darkA = sections[i].classList.contains("night") ? 1 : 0, darkB = sections[j].classList.contains("night") ? 1 : 0;
    const dk = mix(darkA, darkB, t);
    // Keep wide shapes ("Aa", "@") inside a narrow phone screen, with room for the sway.
    const sz = (s) => (s.dataset.shape === "sphere" ? (innerWidth < 1440 || innerHeight < 780 ? 0.46 : 0.62) : innerWidth < 1440 ? 0.38 : 0.5); // flat shapes stay clear of the side columns
    const scale = stage ? Math.min(mix(sz(sections[i]), sz(sections[j]), t), 0.4 * aspect) : Math.min(0.42, 0.68 * aspect);

    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform1f(U.uTime, time);
    gl.uniform1f(U.uRot, mix(rotOf(sections[i]), rotOf(sections[j]), t));
    gl.uniform1f(U.uScale, scale);
    gl.uniform1f(U.uAspect, aspect);
    sampleVoice();
    gl.uniform1fv(U.uVoice, voice);
    // The sphere opens up with the voice; glyph shapes only breathe, so they stay readable.
    // On a phone the sphere is half the size, so it opens further to show the same movement.
    const gain = (s) => (s.dataset.shape === "sphere" ? (stage ? 0.3 : 0.45) : 0.06);
    gl.uniform1f(U.uGain, reduce ? 0 : mix(gain(sections[i]), gain(sections[j]), t));
    gl.uniform1f(U.uSize, Math.max(1.5, dpr));
    gl.uniform2f(U.uOffset, mix(pa[0], pb[0], t), mix(pa[1], pb[1], t));
    const c = [0, 1, 2].map((n) => mix(colLight[n], colDark[n], dk));
    gl.uniform3f(U.uColor, c[0], c[1], c[2]);
    // On the dark panel the cloud runs from violet at the bottom to a warm pink at the top.
    gl.uniform3f(U.uColor2, mix(c[0], colWarm[0], dk), mix(c[1], colWarm[1], dk), mix(c[2], colWarm[2], dk));
    // The site is dark only, so the dots always run at full strength.
    gl.uniform1f(U.uAlpha, 1);
    gl.drawArrays(gl.POINTS, 0, N);
    dirty = false;
  }

  let lastY = -1;
  function loop(now) {
    // A scroll event can arrive late (or not at all for some programmatic jumps); catch up here.
    if (scrollY !== lastY) { lastY = scrollY; chrome(); dirty = true; }
    if (!reduce || dirty) frame(now);
    requestAnimationFrame(loop);
  }

  const start = () => { buildShapes(); requestAnimationFrame(loop); };
  // Glyph shapes need the web font; do not wait more than a second for it.
  if (document.fonts) Promise.race([document.fonts.load("600 100px Syne"), new Promise((ok) => setTimeout(ok, 1000))]).then(start, start);
  else start();
})();
