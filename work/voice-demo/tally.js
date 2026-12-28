// What a call came to, in counts: no words, no audio, nothing about who called.
// Fed with the agent's messages; summary() is sent once when the call ends.

export function newTally(nowMs) {
  return { started: nowMs, slots: new Set(), blank: new Set(), consent: null, reasks: 0, missRun: 0, silences: 0, silenceRun: 0,
    corrections: 0, latencies: [], ended: null };
}

export function count(t, message) {
  if (message?.type === "latency") { t.latencies.push(message.ms); return; }
  if (message?.type !== "survey") return;
  const slots = Object.entries(message.slots ?? {});
  for (const [key, value] of slots) {
    t.slots.add(key);
    t.blank[value === "bilmiyor" ? "add" : "delete"](key);  // asked, but not answered
    if (key === "consent") t.consent = value;
  }
  if (slots.length) t.missRun = t.silenceRun = 0;
  for (const e of message.events ?? []) {
    if (e.startsWith("not understood")) { t.reasks++; t.missRun++; t.silenceRun = 0; }
    else if (e.startsWith("silence")) { t.silences++; t.silenceRun++; }
    else if (e.startsWith("a correction") || e.startsWith("the caller went on")) t.corrections++;
    else if (e.startsWith("the caller asked to stop")) t.ended = "stopped";
    else if (e.startsWith("time cap")) t.ended = "time_cap";
    else if (e.startsWith("fault")) t.ended = "fault";
    else if (e.startsWith("resting")) t.ended = "resting";
  }
}

function median(values) {
  if (!values.length) return null;
  const v = [...values].sort((a, b) => a - b), m = v.length >> 1;
  return Math.round(v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2);
}

export function summary(t, nowMs, phone) {
  const ended = t.slots.has("usual_time") ? "completed"
    : t.ended === "stopped" && t.consent !== true ? "declined"
    : t.ended ?? (t.consent === false ? "declined" : t.missRun >= 3 || t.silenceRun >= 3 ? "gave_up" : "left");
  return {
    ended,
    answered: t.consent === false ? 0 : t.slots.size - t.blank.size,  // 0 to 5: consent, cups, drink, score, time
    reasks: t.reasks, silences: t.silences, corrections: t.corrections,
    latency_ms: median(t.latencies),
    seconds: Math.round((nowMs - t.started) / 1000),
    phone,
  };
}
