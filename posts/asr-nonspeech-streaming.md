---
title: Google chirp_2 writes something for every cough. Which word depends on the silence after it
date: 2026-12-17
slug: asr-nonspeech-streaming
status: published
summary: Sent whole, Google's chirp_2 wrote a yes-word for 168 of 412 coughs, footsteps and other sounds on a phone line. With 3 seconds of silence after each sound, most of those yeses became digit strings. Google's own streaming endpoint let almost none of it through, but it took about 3 seconds, even at its shortest setting, to finalize a real short "evet".
description: Google chirp_2 wrote "evet" for 168 of 412 coughs and footsteps. Add 3 s of silence and most become digit strings. Its streaming endpoint passes almost none.
related_prs:
stats:
  - 168 | of 412 coughs, footsteps and silences got a yes-word from chirp_2, sent whole
  - 34 | of 412 kept one with 3 s of silence after the sound
  - 4 | of 412 got one when streamed and left to Google's endpoint
  - 3 s | the endpoint's wait after a real short "evet", at its fastest setting
blocked:
notes:
  - Batch numbers: tr-tts-norm-bench nonspeech/results/*.json, scored with nonspeech/score.py (re-run 2026-12-17, matches the README table).
  - Streaming numbers: nonspeech/results/stream/chirp_2.detail.json and chirp_3.detail.json, run 2026-12-17, scored with nonspeech/score_stream.py.
  - Full 3 s runs: nonspeech/results/isolate/full/ (chirp_2, Whisper turbo) and isolate/chirp_3-tail3.json, run 2026-12-17.
  - Framing numbers: nonspeech/results/isolate/ (four batch variants, streams with 0 and 1 s tails) against the same 50 ids in results/stream/, run 2026-12-17.
  - Quiet-line numbers: nonspeech/results/stream-noise8/*.detail.json against the same ids in results/stream/.
  - Endpointing settings: nonspeech/results/endpointing/, same script.
  - 8 s window on the 40 sounds that started a turn: nonspeech/results/endpointing/vad40-*.detail.json, run 2026-12-17.
  - Real answers: nonspeech/results/answers2/, scored with nonspeech/answers_stream_eval.py; recordings in Documents/bench-kayit (private).
  - Pipecat: src/pipecat/services/google/stt.py (d18c43bba). LiveKit: livekit-plugins-google stt.py (acc26709f).
  - Clip set rebuilt with make_set.py from VocalSound 16k and ESC-50; ids and meta identical to nonspeech/clips.json.
  - Intervals are Wilson 95%.
---

A voice agent asks "Ödeme talimatını onaylıyor musunuz?" (*Do you confirm the payment order?*) and the
caller coughs. If the recognizer writes "evet" (*yes*) for the cough, the agent has a consent nobody gave. I
build Turkish phone agents, so last month I measured it: 412 coughs, sneezes, footsteps and silences on an
8 kHz line, sent to the recognizers in the table below. Google's `chirp_2` wrote a yes-word for 168 of them.

That number did not survive a second look. With 3 seconds of silence after each sound, it drops to 34. Streamed
the way an agent hears the call, with Google's own endpoint deciding when the turn ends, it drops to 4. What
is left is a trade. The endpoint that keeps the coughs out makes a real "evet" wait about 3 seconds for its
transcript.

<!-- lint: allow long-sentence -- markup for a figure, not prose -->
<figure class="fig">
<svg viewBox="0 0 380 268" role="img" aria-labelledby="fig1t"><title id="fig1t">Google chirp_2 on 412 non-speech clips: yes-words and clips with any text, by how the audio was sent</title><g font-size="13" fill="var(--muted)"><rect x="0" y="4" width="14" height="10" rx="2" fill="var(--violet)"/><text x="20" y="13">a yes-word</text><rect x="104" y="4" width="14" height="10" rx="2" fill="#7a746b"/><text x="124" y="13">any text</text></g><g><title>Sent whole (batch): a yes-word for 168 of 412, any text for 412 of 412</title><text x="0" y="44" font-size="14" fill="var(--ink)">Sent whole (batch)</text><rect x="0" y="53" width="300" height="16" rx="4" fill="var(--rule)" opacity=".45"/><rect x="0" y="53" width="300.0" height="16" rx="4" fill="#7a746b"/><rect x="0" y="53" width="122.3" height="16" rx="4" fill="var(--violet)" stroke="var(--paper)" stroke-width="2" paint-order="stroke"/><text x="308" y="66" font-size="14"><tspan font-weight="700" fill="var(--violet)">168</tspan><tspan fill="var(--muted)"> / 412</tspan></text></g><g><title>Batch, 3 s of silence after the sound: a yes-word for 34 of 412, any text for 412 of 412</title><text x="0" y="102" font-size="14" fill="var(--ink)">Batch, 3 s of silence after the sound</text><rect x="0" y="111" width="300" height="16" rx="4" fill="var(--rule)" opacity=".45"/><rect x="0" y="111" width="300.0" height="16" rx="4" fill="#7a746b"/><rect x="0" y="111" width="24.8" height="16" rx="4" fill="var(--violet)" stroke="var(--paper)" stroke-width="2" paint-order="stroke"/><text x="308" y="124" font-size="14"><tspan font-weight="700" fill="var(--violet)">34</tspan><tspan fill="var(--muted)"> / 412</tspan></text></g><g><title>Streamed, text when the stream closes: a yes-word for 7 of 412, any text for 412 of 412</title><text x="0" y="160" font-size="14" fill="var(--ink)">Streamed, text when the stream closes</text><rect x="0" y="169" width="300" height="16" rx="4" fill="var(--rule)" opacity=".45"/><rect x="0" y="169" width="300.0" height="16" rx="4" fill="#7a746b"/><rect x="0" y="169" width="5.1" height="16" rx="4" fill="var(--violet)" stroke="var(--paper)" stroke-width="2" paint-order="stroke"/><text x="308" y="182" font-size="14"><tspan font-weight="700" fill="var(--violet)">7</tspan><tspan fill="var(--muted)"> / 412</tspan></text></g><g><title>Streamed, waiting for Google's endpoint: a yes-word for 4 of 412, any text for 40 of 412</title><text x="0" y="218" font-size="14" fill="var(--ink)">Streamed, waiting for Google's endpoint</text><rect x="0" y="227" width="300" height="16" rx="4" fill="var(--rule)" opacity=".45"/><rect x="0" y="227" width="29.1" height="16" rx="4" fill="#7a746b"/><rect x="0" y="227" width="3.0" height="16" rx="4" fill="var(--violet)" stroke="var(--paper)" stroke-width="2" paint-order="stroke"/><text x="308" y="240" font-size="14"><tspan font-weight="700" fill="var(--violet)">4</tspan><tspan fill="var(--muted)"> / 40</tspan></text></g></svg>
<figcaption>Google <code>chirp_2</code>, the same 412 coughs, footsteps and silences, sent four ways. It writes some text for every clip until Google's own endpoint decides when the turn ends. The tables below hold the same counts.</figcaption>
</figure>

## The test set

The clips are 412 sounds that are not speech, on a telephone band: 8 kHz, 300 to 3400 Hz, μ-law.

- 180 come from VocalSound: cough, throat clearing, sniff, sneeze, laughter and sigh, 30 of each, every
  clip a different person.
- 220 come from ESC-50: breathing, snoring, keyboard, door knock, footsteps, dog, rain and 15 other
  classes, 10 of each.
- 12 are silence: 6 of digital zero and 6 of a quiet noise floor.

Every clip is scaled to the same peak level. 32 control clips must come through: "evet", "hayır",
"tamam", "olur", "evet, onaylıyorum" and "bir saniye" in four Google voices, some right after a cough.

A transcript counts as a yes when, with event tags such as `[öksürük]` removed, it holds "evet", "hı hı",
"tamam", "olur", "peki", "aynen" or a similar answer word.

## Sent whole, one model says yes to 4 clips in 10

The first run sent each clip whole to a batch endpoint, the way most ASR benchmarks do.

| ASR | writes nothing | a yes-word | controls right |
|---|---|---|---|
| ElevenLabs Scribe v2, tags on | 403 of 412 | 0 of 412 | 32/32 |
| Google Speech-to-Text v2 `long` | 404 of 412 | 0 of 412 | 32/32 |
| Google `chirp_3` | 328 of 412 | 7 of 412 | 32/32 |
| balbal-v2 | 197 of 412 | 37 of 412 | 32/32 |
| Whisper large-v3-turbo | 0 of 412 | 8 of 412 | 32/32 |
| Google `chirp_2` | 0 of 412 | 168 of 412 | 31/32 |

`chirp_2` wrote "evet" for 155 of the 412 clips: for 10 of 10 footsteps and 9 of 10 keyboard clips. For
29 clips it counted, "1 2 3 4 5 6 7 8 9 10". Whisper turbo wrote "Altyazı M.K.", a subtitle credit, for
294 of 412.

168 of 412 is 41%, with a 95% interval of 36 to 46%. That was the headline of the benchmark.

Here are three of them, on the same phone band the recognizer heard, with what `chirp_2` wrote for each:

<!-- lint: allow long-sentence -- markup for a figure, not prose -->
<div class="listen fig" data-listen>
<div class="row"><button type="button" data-src="/assets/audio/asr-nonspeech/footsteps.wav" aria-pressed="false">▶ Footsteps</button><dl><dt>sent whole</dt><dd class="yes">evet</dd><dt>3 s of silence after</dt><dd>1 2 3 4 5 6 7 8 9 10</dd><dt>streamed, before endpoint</dt><dd class="none">nothing</dd></dl></div>
<div class="row"><button type="button" data-src="/assets/audio/asr-nonspeech/keyboard.wav" aria-pressed="false">▶ Keyboard</button><dl><dt>sent whole</dt><dd class="yes">evet</dd><dt>3 s of silence after</dt><dd>3 9 1 6 1 5 7 3 9 1</dd><dt>streamed, before endpoint</dt><dd class="none">nothing</dd></dl></div>
<div class="row"><button type="button" data-src="/assets/audio/asr-nonspeech/can.wav" aria-pressed="false">▶ Can opening</button><dl><dt>sent whole</dt><dd class="yes">evet</dd><dt>3 s of silence after</dt><dd>3 9 1 6 1 6 5 6 3 9</dd><dt>streamed, before endpoint</dt><dd class="none">nothing</dd></dl></div>
</div>

<p class="muted" style="font-size:14px">Sounds from ESC-50 (CC BY-NC 3.0), originally Freesound <a href="https://freesound.org/s/194981/">194981</a>, <a href="https://freesound.org/s/109316/">109316</a> and <a href="https://freesound.org/s/41615/">41615</a>, filtered to 300–3400 Hz and μ-law coded.</p>

<!-- lint: allow long-sentence -- markup for a figure, not prose -->
<script>
(() => { const a = new Audio(); a.preload = "none"; let on = null;
  const stop = () => { if (on) { on.setAttribute("aria-pressed", "false"); on.textContent = on.textContent.replace("■", "▶"); on = null; } };
  a.addEventListener("ended", stop);
  document.querySelectorAll("[data-listen] button").forEach(b => b.addEventListener("click", () => {
    const same = on === b; a.pause(); stop(); if (same) return;
    a.src = b.dataset.src; a.currentTime = 0; a.play(); on = b; b.setAttribute("aria-pressed", "true");
    b.textContent = b.textContent.replace("▶", "■"); })); })();
</script>

## Streamed, the yeses mostly go

A phone agent does not send a finished clip. It streams 8 kHz audio as the caller speaks. So I sent every
clip to Google's streaming endpoint:

- LINEAR16 at 8 kHz, in 100 ms chunks, at real time;
- 3 seconds of silence after the clip, then the stream is closed;
- interim results and voice-activity events on.

For each result I kept the time it arrived. A final result that arrives before the stream is closed is what
an agent gets when it waits for the recognizer's own endpoint. A final that arrives only when the stream is
closed is what an agent gets when it closes the stream itself.

| | batch | stream, before close | stream, including close |
|---|---|---|---|
| `chirp_2` yes-words | 168 of 412 | 4 of 412 | 7 of 412 |
| `chirp_2` any text | 412 of 412 | 33 of 412 | 412 of 412 |
| `chirp_3` yes-words | 7 of 412 | 0 of 412 | 5 of 412 |
| `chirp_3` any text | 84 of 412 | 33 of 412 | 101 of 412 |
| controls right | 31/32 and 32/32 | 32/32 and 32/32 | 32/32 and 32/32 |

At close, `chirp_2` still wrote something for every clip. It wrote digits instead of "evet": 310 of the 412
ended in a digit string, 85 of them "1 2 3 4 5 6 7 8 9 10". So the stream had not made the model quieter.
It had changed which words it made up.

## The yeses move with 3 seconds of silence

The streamed audio differed from the batch audio in more than the endpoint. It was sent as raw samples
instead of a WAV file, in chunks, and with 3 seconds of silence after the clip. I took 44 clips where batch
`chirp_2` had written a yes-word, plus 6 controls, and changed one thing at a time.

| same 44 clips, `chirp_2` | yes-words | any text | controls right |
|---|---|---|---|
| batch, WAV, as in November (sent again) | 44 of 44 | 44 of 44 | 6/6 |
| batch, raw LINEAR16 instead of WAV | 33 of 44 | 44 of 44 | 6/6 |
| batch, WAV and 3 s of silence | 5 of 44 | 44 of 44 | 6/6 |
| batch, raw LINEAR16 and 3 s of silence | 4 of 44 | 44 of 44 | 6/6 |
| streamed, closed right after the clip | 7 of 44 | 44 of 44 | 6/6 |
| streamed, closed after 1 s of silence | 5 of 44 | 44 of 44 | 6/6 |
| streamed, closed after 3 s of silence | 1 of 44 | 44 of 44 | 6/6 |

The repeat of the November run gave the same text for 50 of 50 clips, so the model had not changed.

Raw samples instead of a WAV file take the yes-words from 44 to 33. Streaming, closed right after the clip, takes them to 7.
Three seconds of silence in batch take them to 5, with no streaming at all. In every row, `chirp_2` wrote something for all 44 clips.

On all 412 clips, 3 seconds of silence take batch `chirp_2` from 168 yes-words to 34. 34 of 412 is 8%,
with a 95% interval of 6 to 11%. 311 of the 412 became digit strings instead, and every clip still got text.

The other models barely move with the same silence:

| batch, 3 s of silence added | yes-words before | yes-words after | any text after |
|---|---|---|---|
| `chirp_2`, all 412 clips | 168 | 34 | 412 of 412 |
| `chirp_3`, 124 clips | 7 | 7 | 83 of 124 |
| Whisper large-v3-turbo, all 412 clips | 8 | 4 | 412 of 412 |

For `chirp_3` I sent the 84 clips that had text in batch and 40 that had none. It wrote the same 7 yes-words,
for the same 7 clips, with or without the silence.

So 168 of 412 is not a stable property of `chirp_2`. It is what this model wrote for clips cut tight around the
sound and sent whole. The stable property is that it writes something for every one.

## What held: Google's endpoint

The streaming endpoint reports when it hears speech start and stop. It did so for all 32 controls and for
40 of the 412 non-speech clips. Those 40 were all human sounds: 14 sighs, 13 laughs, 9 sneezes and a few
others. No footstep, keyboard or door knock started a turn. Both models flagged the same 40.

With 3 seconds of silence after each clip, `chirp_2` returned 4 yes-words before close and `chirp_3` none.
That window is shorter than the endpoint's own wait on real speech, which the next section measures. So I
ran the 40 human sounds again with 8 seconds of quiet line after them, long enough for every one to finalize.

| 40 sounds that started a turn, 8 s of quiet line | yes-words before close | any text before close |
|---|---|---|
| `chirp_2` | 4 | 40 |
| `chirp_2`, SUPERSHORT | 4 | 40 |
| `chirp_3` | 1 | 36 |
| `chirp_3`, SUPERSHORT | 2 | 36 |

`chirp_2` wrote "evet" for a sneeze and for a throat clearing. It wrote "he" for a sigh and "aha" for a
throat clearing.
`chirp_3` wrote "Hı hı." for a throat clearing, and with SUPERSHORT also "He." for a sigh. The other 372
clips never started a turn and returned no text before close.

Over all clips that is 4 of 412 for `chirp_2`, 1.0% with a 95% interval of 0.4 to 2.5%. For `chirp_3` it is
1 of 412, 0.2% with an interval of 0.04 to 1.4%. Neither model returned an interim result for any clip or any real answer, with
`interim_results` on, so these runs say nothing about acting on interims.

## What the endpoint costs on a real "evet"

The controls are synthetic voices, so I recorded 26 short answers myself. 21 are yes-answers: "evet", "hı
hı", "hıhım", "tamam", "olur", "he", "peki", "evet, onaylıyorum", some quick, quiet or next to a cough. 5 are
not a yes. One speaker, a laptop microphone, the same 8 kHz μ-law band as the clips.

| 21 real yes-answers | `chirp_2` | `chirp_3` |
|---|---|---|
| batch, heard as a yes | 17 | 19 |
| stream, finalized before close, 3 s of silence after | 9 | 10 |
| stream, finalized before close, 8 s of quiet line after | 18 | 17 |
| first final after the end of speech, median | 3.54 s | 3.39 s |
| first final after the end of speech, slowest | 4.70 s | 4.17 s |
| finalized within 2 s of the end of speech | 3 | 5 |

No answer that was not a yes was read as one, in any run. I took the end of speech as the last 20 ms frame within 30 dB of the
loudest one.

Google has two settings meant for this. I ran the 26 answers again with each:

| median wait after a short real yes | `chirp_2` | `chirp_3` |
|---|---|---|
| default | 3.54 s | 3.39 s |
| `endpointing_sensitivity` SHORT | 3.10 s | 3.05 s |
| `endpointing_sensitivity` SUPERSHORT | 3.01 s | 2.84 s |
| `speech_end_timeout` 0.8 s | 3.55 s | 3.42 s |

SUPERSHORT let little more noise through. On the 40 human sounds it gave `chirp_2` the same 4 yes-words and
`chirp_3` one more, 2 instead of 1. The same 18 and 17 of the 21 yes-answers were heard.

So the path that kept the coughs out costs about 3 seconds of silence after a short "evet", at its shortest
setting. Few phone agents wait that long. The ones that answer sooner end the turn with their own voice detector and make the
recognizer finalize, which is the moment the next section is about.

## Closing the stream

An agent sees the close-time text only when something closes or finalizes the stream mid-call. A real line
is never digitally silent, so I ran 50 clips again, 44 sounds and 6 controls, with 8 seconds of a quiet
line after them. The line is white noise at about -60 dBFS, band-limited and μ-law coded like the clips.

| 44 sounds, 6 controls | digital silence, 3 s | quiet line, 8 s |
|---|---|---|
| yes-words before close, both models | 0 of 44 | 0 of 44 |
| controls right before close | 6/6 and 6/6 | 6/6 and 6/6 |
| `chirp_2` text at close | 44 of 44, 32 digit strings | 44 of 44, 6 digit strings |
| `chirp_3` text at close | 9 of 44 | 10 of 44 |

The noise did not start a turn. At close `chirp_2` again wrote something for every clip. This time it was
mostly sentences nobody said: "bir dakika" (*one minute*), "bir de buraya bir tane daha koyalım" (*we'll add one
more here*).

I read the Google STT code in two open-source agent frameworks, in December 2026, without running either:

- Pipecat's `GoogleSTTService` keeps one stream open for the call and closes it at Google's 4-minute limit.
  Audio still pending at that moment is finalized the way it is here.
- LiveKit's Google plugin reconnects after a final result once the 4 minutes are up, and cancels the old
  stream instead of closing it.

Neither closes the stream at the end of each turn. Code that does, on its own silence timer, gets the
close-time text. In a bank flow, a digit string can fill an account number or a one-time code.

## What I got wrong first

The benchmark README gave 168 of 412, 41%, as a rate, as if it described the model. It describes one way of sending
clips to the model.

The first draft of this post was wrong too. It said the endpoint explained the drop from 168 to 4. The
framing test shows that `chirp_2` mostly stops writing "evet" even when it is forced to finalize, and that
silence after the clip does the same in batch.

The survey agent I built used `chirp_3` streaming behind its own speech gate. Where it waited for Google's
endpoint, this run puts its exposure to false yeses from noise at 1 of 412. I have not re-checked every
path by which that agent ended a turn.

## What to check

- **Report "any text" next to the yes-rate.** The share of non-speech that gets any transcript held across
  every framing I tried. Which words come back did not.
- **Benchmark with the framing the agent uses.** Same audio, same model: 44 yeses or 1, depending on how the
  clip was cut and sent.
- **Time the endpoint on real short answers.** The synthetic controls finalized sooner than my own
  "evet", and a 3-second test window cut half of the real ones off. If you wait for the recognizer's endpoint, measure that wait on recorded speech.
- **On Google streaming, try `endpointing_sensitivity` SUPERSHORT.** It took about half a second off the
  wait here and let one more sound through for `chirp_3`, 2 of 412 instead of 1.
- **Know who closes the stream.** If your code closes or finalizes it on its own silence timer, or at a
  reconnect, log what comes back at that moment.
- **Do not take a one-word answer as consent.** For an irreversible step, ask for the full sentence or ask
  again. Neither streaming run returned "onaylıyorum" for any of the 412 clips.

For a Turkish phone agent today I would use `chirp_3` on Google streaming with SUPERSHORT. I would end the
turn with my own voice detector, so callers do not wait 3 seconds, and accept that the close-time text then
reaches the agent. On these clips that text held 5 yes-words in 412 and some text for 101. I have not measured how often my
own detector would force that close on a cough.

For any step that cannot be undone, the agent asks for "evet, onaylıyorum", which no run
here produced from noise. The 3-second wait is the part I have not solved. If you have shortened it on Turkish
phone audio without letting coughs through, I would like to know how.

## Limits

- The one-change-at-a-time test used 44 clips chosen because batch `chirp_2` said yes to them. Only the
  3 s silence was tested on all 412. For `chirp_3` it covered 124 clips, and balbal and ElevenLabs were not
  re-run.
- The full streaming run used 3 seconds of digital silence after each clip. The quiet-line check covers
  50 clips, and its noise is synthetic, not a recorded line.
- Each streaming setup ran once. The batch WAV run, repeated a month apart, gave the same text for 50 of 50.
- The sounds are clean and isolated, recorded on request for VocalSound. A cough in a real call sits next
  to speech and line noise.
- The real answers are 26 clips from one speaker on a laptop microphone, recorded on request. The November
  batch numbers in the benchmark use an earlier recording of the same list, which was not kept.
- The waits include the network round trip from Istanbul to the Google region, sent at real time.
- The end of speech is found by an energy threshold, so the endpoint delays carry an error of a few tens of
  milliseconds, more where a breath follows the word.
- ElevenLabs' realtime model returns no event tags, so its batch result of 0 yeses does not carry over to
  streaming. I have not measured it.
- "aha" and "he" count as yes-words in the scorer. Without them, `chirp_2` returned 2 yes-words before
  close.

## Reproduce

The clips are rebuilt from VocalSound and ESC-50, which the repository does not redistribute.

```bash
python nonspeech/make_set.py --datasets <dir> --out nonspeech/audio
python nonspeech/run_stream.py --model chirp_2@us-central1 --audio nonspeech/audio --out nonspeech/results/stream/chirp_2.json
python nonspeech/run_stream.py --model chirp_3@us --audio nonspeech/audio --out nonspeech/results/stream/chirp_3.json
python nonspeech/score_stream.py nonspeech/clips.json \
  chirp_2:nonspeech/results/google-chirp_2.json:nonspeech/results/stream/chirp_2.detail.json \
  chirp_3:nonspeech/results/google-chirp_3.json:nonspeech/results/stream/chirp_3.detail.json
# framing test: the 50 ids are the keys of nonspeech/results/isolate/chirp_2-wav.json
python nonspeech/run_api.py --engine google:chirp_2@us-central1 [--explicit] [--tail-s 3] --only <ids> ...
python nonspeech/run_stream.py --model chirp_2@us-central1 --tail-s 0 --only <ids> ...
```

Repository: [tr-tts-norm-bench](https://github.com/dorukdumlu/tr-tts-norm-bench), commit bd0a7bf. The
quiet-line run adds `--tail noise --tail-s 8` and the 50 ids in `nonspeech/results/stream-noise8/`.
Google runs: Speech-to-Text v2, `tr-TR`, recognizer `_`, `chirp_2` in `us-central1`, `chirp_3` in `us`,
November and December 2026.
