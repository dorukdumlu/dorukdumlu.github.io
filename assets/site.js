/* Shared by every page: sounds, the switch over the 67 lines, the timed turn on the case study, the list of sections.

   A sound is any element with data-src. data-t0 is where its picture starts in the file, data-d how long the picture
   is, data-a and data-b the part that belongs to this element, all in seconds. A .pl button inside plays it, a click on
   the picture (.pc) plays from there. data-call marks the lines of one recorded call, drawn together in .rec. */

const all = (selector, root = document) => [...root.querySelectorAll(selector)];
const calm = matchMedia("(prefers-reduced-motion: reduce)");

/* ---------- sound ---------- */

let sound = null;     // the Audio that plays now
let pressed = null;   // the button that started it
let frame = 0;
let endTurn = null;   // set while the timed turn runs

function mark(on) {
  if (!pressed) return;
  pressed.setAttribute("aria-pressed", on);
  if (pressed.closest(".rec")) all("[data-hear]").forEach(b => b.setAttribute("aria-pressed", on));
}

function pauseOrGoOn() {
  const on = sound.paused;
  if (on) sound.play(); else sound.pause();
  mark(on);
}

function stop() {
  if (sound) sound.pause();
  sound = null;
  cancelAnimationFrame(frame);
  all(".pc.on").forEach(e => e.classList.remove("on"));
  all(".now").forEach(e => e.classList.remove("now"));
  all(".pl[aria-pressed=true]").forEach(e => e.setAttribute("aria-pressed", "false"));
  pressed = null;
  if (endTurn) endTurn();
}

/* The first page: the line of the call that plays, and its stretch of the picture. */
function showLine(t) {
  const rec = document.querySelector(".rec");
  if (!rec) return;
  const part = all(".pts span", rec).filter(e => t >= +e.dataset.a - .05).pop();
  if (!part || (part.classList.contains("cur") && +rec.dataset.lit === +part.dataset.a)) return;
  const picture = rec.querySelector(".pc"), length = +rec.dataset.d;
  rec.dataset.lit = part.dataset.a;
  all(".pts span, .lines > div", rec).forEach(e => e.classList.toggle("cur", +e.dataset.a === +part.dataset.a));
  picture.style.setProperty("--pa", part.dataset.a / length);
  picture.style.setProperty("--pb", part.dataset.b / length);
}

/* The case study: every line of the call has its own picture. */
function followLines(t) {
  all(".call .r[data-src]").forEach(row => {
    const a = +row.dataset.a, b = +row.dataset.b, on = t >= a - .05 && t < b + .05, picture = row.querySelector(".pc");
    picture.classList.toggle("on", on);
    if (on) picture.style.setProperty("--k", Math.max(0, Math.min(.999, (t - a) / (b - a))));
  });
}

/* The words that light up while they are said: [element, from, to]. */
function wordsOf(box) {
  if (!box.dataset.t) return all(".ti.w0 .wd span", box).map(e => [e, +e.dataset.a, +e.dataset.b]);
  const at = box.dataset.t.split(",").map(Number);
  return [
    ...all(".wr span", box.closest(".dot")).map((e, i) => [e, at[i], at[i + 1]]),
    [box.querySelector("b"), at[1], at[2]],
  ];
}

function play(box, button, from, to, ready) {
  stop();
  if (!box.dataset.src) return;
  const call = "call" in box.dataset, record = call ? document.querySelector(".rec") : box;
  const picture = record.querySelector(".pc") || document.createElement("i");
  const start = +record.dataset.t0, length = +record.dataset.d, scroller = box.closest(".sc"), words = wordsOf(box);
  const me = sound = ready || new Audio(box.dataset.src);
  const seek = () => { if (Math.abs(me.currentTime - from) > .3) me.currentTime = from; };
  me.currentTime = from;
  if (me.readyState < 1) me.addEventListener("loadedmetadata", seek, { once: true });   // not every browser keeps a place set this early
  if (button) { pressed = button; mark(true); }
  picture.classList.add("on");
  const done = () => { if (sound === me) stop(); };
  me.onended = done;
  me.ontimeupdate = () => { if (me.currentTime >= to) done(); };   // also in a hidden tab, where nothing is drawn
  me.play().catch(done);
  (function draw() {
    if (sound !== me) return;
    const t = Math.max(from, me.currentTime), k = (t - start) / length;
    if (t >= to) return stop();
    picture.style.setProperty("--k", k);
    words.forEach(([e, a, b]) => e.classList.toggle("now", t >= a && t < b));
    if (call) { showLine(t); followLines(t); }
    if (scroller && scroller.scrollWidth > scroller.clientWidth + 4)
      scroller.scrollLeft = Math.max(0, k * picture.offsetWidth - scroller.clientWidth * .6);
    frame = requestAnimationFrame(draw);
  })();
}

function playFromStart(box, button) {
  const a = +(box.dataset.a || box.dataset.t0);
  play(box, button, a, +(box.dataset.b || a + +box.dataset.d));
}

document.addEventListener("click", e => {
  const hit = selector => e.target.closest(selector);

  const hear = hit("[data-hear]");   // the button in the introduction plays the call further down
  if (hear) {
    const rec = document.querySelector(".rec"), button = rec.querySelector("button.pl");
    if (pressed === button && sound) return pauseOrGoOn();
    const stage = rec.closest(".pin"), tall = rec.offsetHeight > innerHeight * .75;
    (stage || (tall ? button : rec)).scrollIntoView({ block: stage || tall ? "start" : "center", behavior: calm.matches ? "auto" : "smooth" });
    button.focus({ preventScroll: true });
    return play(rec, button, 0, +rec.dataset.d);
  }

  const part = hit(".pts span");
  if (part) {
    const rec = part.closest(".rec");
    return play(rec, rec.querySelector("button.pl"), +part.dataset.a, +rec.dataset.d);
  }

  const setting = hit("[data-wall]");
  if (setting) {
    const wall = setting.closest(".wall");
    wall.dataset.on = setting.dataset.wall;
    return all("[data-wall]", wall).forEach(b => b.setAttribute("aria-pressed", b === setting));
  }

  const button = hit("button.pl");
  if (button && !button.dataset.wait) {
    if (button === pressed && sound) return pauseOrGoOn();
    const reading = button.closest(".sd");   // one of the two readings on the first page
    if (reading) {
      document.dispatchEvent(new CustomEvent("reading", { detail: +button.dataset.go }));
      return play(reading, button, 0, +reading.dataset.d);
    }
    const figure = button.closest(".tg");    // a figure with several takes shows the one that plays
    if (figure) {
      all(".tk", figure).forEach(t => { t.hidden = t.dataset.take !== button.dataset.go; });
      all(".pl", figure).forEach(b => b.classList.toggle("sel", b === button));
      return playFromStart(figure.querySelector(".tk:not([hidden])"), button);
    }
    return playFromStart(button.closest("[data-src]"), button);
  }

  const word = hit(".ti.w0 .wd span");
  if (word && word.dataset.a) return play(word.closest("[data-d]"), null, +word.dataset.a, +word.dataset.b);

  const picture = hit(".pc");
  if (picture) {
    const box = picture.closest("[data-src]");
    if (!box) return;
    const r = picture.getBoundingClientRect(), start = +box.dataset.t0, length = +box.dataset.d, figure = box.closest(".tg");
    const own = figure ? figure.querySelector(".pl.sel") : box.querySelector("button.pl");
    play(box, own, start + (e.clientX - r.left) / r.width * length, +(box.dataset.b || start + length));
  }
});
addEventListener("pagehide", stop);

/* ---------- one turn on the call path: the steps light up, the clock runs for the measured wait, the agent answers ---------- */

const HEAR = ["caller", "a-caller", "fs", "a-gate", "gate", "a-asr", "asr"];
const THINK = ["gate", "a-end", "asr", "a-adm", "adm"];
const ANSWER = ["a-eng", "eng", "a-voice", "voice", "a-back"];

all(".turn").forEach(box => {
  const figure = document.querySelector(".diagram"), clock = box.querySelector("output"), say = box.querySelector(".say");
  const idle = say.textContent, light = (names, on) =>
    names.forEach(n => all(`[data-k="${n}"]`, figure).forEach(e => e.classList.toggle("lit", on)));
  let timers = [], ticking = 0, running = null, answered = false;
  const after = (ms, f) => timers.push(setTimeout(f, ms));

  function end() {
    timers.forEach(clearTimeout);
    timers = [];
    cancelAnimationFrame(ticking);
    light([...HEAR, ...THINK, ...ANSWER], false);
    all("button", box).forEach(b => b.setAttribute("aria-pressed", "false"));
    if (!answered) clock.textContent = "0.00 s";
    say.textContent = idle;
    say.style.minHeight = "";
    running = endTurn = null;
  }

  function begin(button) {
    running = button;
    endTurn = end;
    button.setAttribute("aria-pressed", "true");
  }

  box.addEventListener("click", e => {
    const button = e.target.closest("[data-wait]");
    if (!button) return;
    const again = running === button;
    stop();
    if (again) return;
    const wait = +button.dataset.wait, seconds = (wait / 1000).toFixed(2) + " s", room = say.offsetHeight + "px", listening = 1600;
    // Started inside the click, without a sound, so that a phone lets it answer later.
    const voice = new Audio(document.querySelector(".rec").dataset.src);
    voice.muted = true;
    voice.play().then(() => { voice.pause(); voice.muted = false; }, () => { voice.muted = false; });

    begin(button);
    answered = false;
    clock.textContent = "0.00 s";
    say.style.minHeight = room;
    light(HEAR, true);
    say.textContent = "The caller is answering. The recognizer and the speech gate hear it at the same time.";
    after(listening, () => {
      light(HEAR, false);
      light(THINK, true);
      say.textContent = "The caller stops. Nothing is heard on the line until the agent answers.";
      const from = performance.now();
      (function tick() {
        const t = performance.now() - from;
        clock.textContent = (Math.min(t, wait) / 1000).toFixed(2) + " s";
        if (t < wait) ticking = requestAnimationFrame(tick);
      })();
    });
    after(listening + wait / 3, () => light(["a-eng", "eng"], true));
    after(listening + 2 * wait / 3, () => light(["a-voice", "voice"], true));
    after(listening + wait, () => {
      play(document.querySelector(".rec"), null, 9.55, 17.2, voice);
      begin(button);
      answered = true;
      say.style.minHeight = room;
      clock.textContent = seconds;
      light(["a-back", "fs", "a-caller", "caller", "voice"], true);
      say.textContent = "The agent answers " + seconds + " after the caller stopped.";
    });
  });
});

/* ---------- a post's list of sections ---------- */

if (document.querySelector(".toc")) {
  const heads = all("article h2[id]"), links = all(".toc a");
  const where = () => {
    const here = heads.filter(h => h.getBoundingClientRect().top < innerHeight * .3).pop();
    links.forEach(a => {
      if (here && a.hash === "#" + here.id) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    });
  };
  addEventListener("scroll", where, { passive: true });
  addEventListener("resize", where);
  where();
  // The folded list closes when it has done its work, before the page jumps.
  all(".tocm a").forEach(a => a.addEventListener("click", () => { a.closest("details").open = false; }));
}
