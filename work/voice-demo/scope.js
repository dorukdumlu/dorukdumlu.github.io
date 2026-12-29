// Both voices of the call, drawn while they are heard: the agent above, the caller below, time to the right, pitch up.
// It reads the two audio tracks in the page. Nothing is recorded, kept or sent.

const LANES = 2;            // 0 the agent, 1 the caller
const RATE = 60;            // columns a second
const LONGEST = 210 * RATE; // a call is three minutes at most
const WINDOW = 2048;        // samples in one look
const LOWEST = 60, HIGHEST = 3600;  // Hz, as in the site's other sound pictures
const DEPTH = 42;           // dB below the loudest still show
const GROUND = 13, INK = 243;

export function newScope(canvas) {
  const audio = new (window.AudioContext || window.webkitAudioContext)();
  audio.resume?.();
  const hz = audio.sampleRate / WINDOW;
  const low = Math.ceil(LOWEST / hz), rows = Math.floor(HIGHEST / hz) - low;
  const tape = Object.assign(document.createElement("canvas"), { width: LONGEST, height: rows * LANES });
  const ink = tape.getContext("2d"), screen = canvas.getContext("2d");
  const column = ink.createImageData(1, rows);
  const level = new Float32Array(rows);
  const tilt = level.map((_, r) => 6 * Math.log2(Math.max((low + r) * hz, 300) / 300));  // speech is weaker higher up
  const lanes = Array.from({ length: LANES }, () =>
    ({ node: null, bins: null, room: new Float32Array(rows).fill(-60), top: -48, loud: -1, onset: -1, seen: false }));
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const waits = [];         // the agent's own figure, drawn in the silence it belongs to
  let began = 0, last = -1, frame = 0, over = false, pending = null;

  const now = () => Math.min(LONGEST - 1, Math.floor((performance.now() - began) * RATE / 1000));

  function look(i, from, to) {
    const lane = lanes[i];
    if (!lane.node) return;
    lane.node.getFloatFrequencyData(lane.bins);
    let bright = 0, loudest = -200;
    for (let r = 0; r < rows; r++) {
      const db = level[r] = Math.max(-160, lane.bins[low + r] + tilt[r]);
      if (db > loudest) loudest = db;
      // The room: what each pitch holds about half of the time. Speech comes and goes, so it stays above it.
      const off = db - lane.room[r];
      lane.room[r] = Math.min(-50, lane.room[r] + (off < -25 ? off * .3 : off < 0 ? -.05 : .05));
    }
    lane.top = Math.max(-58, loudest, lane.top - .02);  // follows a quiet or a loud voice
    for (let r = 0; r < rows; r++) {
      const db = level[r], above = Math.max(0, Math.min(1, (db - lane.room[r] - 10) / 7));
      const light = above * Math.max(0, Math.min(1, (db - lane.top + DEPTH) / DEPTH)) ** 1.3;
      if (light > .4) bright++;
      const at = (rows - 1 - r) * 4;
      column.data[at] = column.data[at + 1] = column.data[at + 2] = INK;
      column.data[at + 3] = light * 255;
    }
    // A voice fills many pitches at once; a few stray ones are the room.
    const voice = Math.min(1, bright / (rows * .06)) ** 2;
    if (voice < 1) for (let at = 3; at < column.data.length; at += 4) column.data[at] *= voice;
    for (let c = from; c <= to; c++) ink.putImageData(column, c, i * rows);
    if (bright < rows * .06) return;
    lane.seen = true;
    if (i === 0 && to - lane.loud > .3 * RATE) {
      lane.onset = to;
      if (pending && to - pending.at < 2 * RATE) wait(pending.ms);
    }
    lane.loud = to;
  }

  // From the caller's last sound to the agent's first one.
  function wait(ms) {
    pending = null;
    const from = lanes[1].loud, to = lanes[0].onset;
    if (from >= 0 && to > from) waits.push({ from, to, text: `${(ms / 1000).toFixed(1)} s` });
  }

  function draw() {
    const scale = devicePixelRatio || 1, w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w) return;
    if (canvas.width !== Math.round(w * scale) || canvas.height !== Math.round(h * scale)) {
      canvas.width = Math.round(w * scale);
      canvas.height = Math.round(h * scale);
    }
    screen.setTransform(scale, 0, 0, scale, 0, 0);
    screen.fillStyle = `rgb(${GROUND},${GROUND},${GROUND})`;
    screen.fillRect(0, 0, w, h);
    const shown = Math.round(Math.max(5, Math.min(12, w / 90)) * RATE);
    // While it runs: the last seconds. When it is over: all of it. Without motion: one page after another.
    const from = over ? 0 : calm.matches ? Math.floor(last / shown) * shown : last - shown;
    const span = over ? Math.max(last, shown) : shown;
    const x = (c) => (c - from) / span * w, gap = 22, lane = (h - gap) / 2;
    const a = Math.max(0, from), b = Math.min(last + 1, from + span);
    screen.imageSmoothingQuality = "high";
    for (let pass = 0; b > a && pass < (over ? 2 : 1); pass++)  // a whole call squeezed into the width comes out dim
      for (let i = 0; i < LANES; i++)
        screen.drawImage(tape, a, i * rows, b - a, rows, x(a), i * (lane + gap), x(b) - x(a), lane);
    screen.font = '500 15px "Atkinson Hyperlegible Next", sans-serif';
    screen.textAlign = "center";
    screen.textBaseline = "middle";
    for (const m of waits) {
      const left = x(m.from), right = x(m.to), room = right - left, text = screen.measureText(m.text).width + 10;
      if (right < 0 || left > w) continue;
      screen.fillStyle = "#a19f9b";
      screen.fillRect(left, h / 2 - .5, room, 1);
      screen.fillRect(left, h / 2 - 5, 1, 10);
      screen.fillRect(right - 1, h / 2 - 5, 1, 10);
      if (room < text + 8) continue;
      screen.fillStyle = `rgb(${GROUND},${GROUND},${GROUND})`;
      screen.fillRect((left + right - text) / 2, h / 2 - 9, text, 18);
      screen.fillStyle = "#f3f3f1";
      screen.fillText(m.text, (left + right) / 2, h / 2 + 1);
    }
    if (!over) {  // now
      screen.fillStyle = "#f3f3f1";
      screen.fillRect(Math.min(x(last), w) - 2, 0, 2, h);
    }
  }

  function run() {
    const c = now();
    if (c > last) {
      const from = c - last > 6 ? c : last + 1;  // a tab in the background leaves a gap, not a smear
      for (let i = 0; i < LANES; i++) look(i, from, c);
      last = c;
      draw();
    }
    frame = requestAnimationFrame(run);
  }

  const redraw = () => { if (over) draw(); };
  addEventListener("resize", redraw);

  return {
    listen(track, i) {
      const node = audio.createAnalyser();
      node.fftSize = WINDOW;
      node.smoothingTimeConstant = 0;
      audio.createMediaStreamSource(new MediaStream([track])).connect(node);
      lanes[i].node = node;
      lanes[i].bins = new Float32Array(node.frequencyBinCount);
    },
    begin() {
      began = performance.now();
      frame = requestAnimationFrame(run);
    },
    latency(ms) {
      pending = { ms, at: Math.max(0, last) };
      if (lanes[0].onset >= 0 && last - lanes[0].onset < RATE) wait(ms);  // the figure can come just after the sound
    },
    // Some browsers hand over silence instead of the call; then there is nothing to show.
    get blank() { return !lanes[0].seen; },
    end() {
      cancelAnimationFrame(frame);
      over = true;
      draw();
      audio.close().catch(() => {});
    },
    remove() {
      cancelAnimationFrame(frame);
      removeEventListener("resize", redraw);
      if (audio.state !== "closed") audio.close().catch(() => {});
    },
  };
}
