---
title: A cough should not confirm a payment
date: 2026-12-17
slug: asr-nonspeech-streaming
status: published
part: Turn-taking
went_in: [en] a cough
came_out: [wrong] evet | yes
picture: /assets/sound/cough.webp 0 .42
hear: /assets/audio/asr-nonspeech/cough.wav | 5 | 0 2.1 | Hear the cough | the recognizer wrote “evet”, yes
summary: A cough can come back from the recognizer as "evet" (yes), and the agent takes it for consent. With a speech gate in front of Google's Chirp 3 that almost never happened, and a real answer got its transcript in half the time Google's own endpoint needs by default.
description: Silero in front of Chirp 3 let 2 of 412 sounds with nobody speaking through as a yes, at 1.3 s per real answer. Google's own endpoint: 1 of 412, at 2.8 s.
related_prs:
blocked:
notes:
  - Batch numbers: tr-tts-norm-bench nonspeech/results/*.json, scored with nonspeech/score.py (re-run 2026-12-17, matches the README table).
  - Gate numbers: nonspeech/results/gate/ (vad_gate.py, then run_stream.py --tail-s 0), scored with nonspeech/gate_stream_eval.py, run 2026-12-17.
  - Endpoint numbers on non-speech: results/stream/ (3 s window) and results/endpointing/vad40-* (8 s quiet line on the 40 sounds that started a turn).
  - Endpoint waits, default and SUPERSHORT, from Silero's end of speech: results/answers2/stream8-*.detail.json and results/endpointing/answers-*-supershort.detail.json against results/gate/answers.json speech_end_s, over the yes-answers heard. The README's waits use an energy end of speech over all 21 (answers_stream_eval.py).
  - Timer path: results/stream/*.detail.json "final" (3 s of silence, then close). Quiet line: results/stream-noise8/.
  - Framing: results/isolate/ and isolate/full/.
  - Real answers: recordings in Documents/bench-kayit (private), labels in results/answers2/_answers.json.
  - Pipecat: src/pipecat/services/google/stt.py (d18c43bba). LiveKit: livekit-plugins-google stt.py (acc26709f).
  - Intervals are Wilson 95%.
related:
  - short-answers-stt
  - count-the-digits
  - esl-content-length-bytes
---

A voice agent asks "Ödeme talimatını onaylıyor musunuz?" (*Do you confirm the payment order?*) and the
caller coughs. If the recognizer writes "evet" (*yes*) for the cough, the agent has a consent nobody gave. I
build Turkish phone agents, so I measured how often that happens and what stops it.

What keeps most such sounds away from the agent is deciding, before the recognizer, whether anyone spoke. With
a Silero speech gate in front of Google's `chirp_3`, 2 of 412 coughs, laughs, footsteps and other sounds
reached the agent as a yes. Leaving the turn to Google's own endpoint let 1 through. The difference is the
wait: a real yes-answer got its transcript 1.3 seconds after I stopped speaking with the gate, and 2.8 seconds
with the endpoint.

Both paths also lost real answers: `chirp_3` did not write a yes for 4 of my 21 yes-answers on either one. That is
the more common mistake here, and the cheaper one. A lost yes costs one more question. A false yes can move money.

**Corrected on 31 December 2026, after publishing.** The description said 2 of 412 coughs and laughs came through
the gate as "evet", but they were a throat clearing ("Hı hı.") and a sneeze ("Hıhı."). The post also said the
gate lost 4 real answers, which the recognizer misheard after the gate had opened.

<!-- figure: asr-nonspeech-streaming-paths -->

## Who ends the turn

A streaming recognizer only finalizes when something ends the turn. The agent can wait for the recognizer's own
endpoint. It can end the turn when its own speech detector stops hearing speech. Or it can close the stream
on a silence timer, without asking whether anyone spoke. I ran all three on the same audio.

| 412 sounds, 21 real yes-answers | Google's endpoint | Silero gate, closed 0.7 s after speech | stream closed 3 s after the clip, no gate |
|---|---|---|---|
| `chirp_3`: sounds that came back as a yes | 1 of 412 | 2 of 412 | 5 of 412 |
| `chirp_3`: sounds that came back with any text | 36 of 412 | 45 of 412 | 101 of 412 |
| `chirp_3`: real yes-answers heard | 17 of 21 | 17 of 21 | 16 of 21 |
| `chirp_3`: wait after a real yes, median (slowest) | 2.81 s (4.02 s) | 1.32 s (1.52 s) | 2.82 s (4.03 s) |
| `chirp_2`: sounds that came back as a yes | 4 of 412 | 7 of 412 | 7 of 412 |
| `chirp_2`: sounds that came back with any text | 40 of 412 | 74 of 412 | 412 of 412 |
| `chirp_2`: real yes-answers heard | 18 of 21 | 17 of 21 | 18 of 21 |
| `chirp_2`: wait after a real yes, median (slowest) | 3.26 s (4.68 s) | 1.53 s (1.95 s) | 3.50 s (4.52 s) |

None of the 5 real answers that were not a yes came back as one, on any path. The gate's 2 of 412 is 0.5%,
with a 95% interval of 0.1 to 1.8%. The endpoint's 1 of 412 runs from 0.04 to 1.4%. With 2 events against 1, this
sample cannot say which path is safer for `chirp_3`. The gate answers in half the time the endpoint takes by default.

The timer is the path to avoid. `chirp_2` wrote something for every one of the 412 sounds when the stream was
closed on it. 310 were digit strings, and 85 of those counted from one to ten.

## The test set

The sounds are 412 clips that are not speech, on a telephone band: 8 kHz, 300 to 3400 Hz, μ-law.

- 180 come from VocalSound: cough, throat clearing, sniff, sneeze, laughter and sigh, 30 of each, every
  clip in a class from a different person.
- 220 come from ESC-50: breathing, snoring, keyboard, door knock, footsteps, dog, rain and 15 other
  classes, 10 of each.
- 12 are silence: 6 of digital zero and 6 of a quiet noise floor.

32 control clips in four Google voices must come through: "evet", "hayır", "tamam", "olur", "evet,
onaylıyorum" and "bir saniye", some right after a cough. The waits come from 26 short answers I recorded
myself on the same phone band. 21 are yes-answers such as "evet", "hı hı", "tamam" and "he", and 5 are not
a yes.

A transcript counts as a yes when, with event tags such as `[öksürük]` removed, it holds "evet", "hı hı",
"tamam", "olur", "peki", "aynen" or a similar answer word.

## The benchmark number was about the clip, not the model

This started with a batch benchmark, each clip sent whole, the way most ASR benchmarks are run.

| ASR, batch | writes nothing | a yes-word | controls right |
|---|---|---|---|
| ElevenLabs Scribe v2, tags on | 403 of 412 | 0 of 412 | 32/32 |
| Google Speech-to-Text v2 `long` | 404 of 412 | 0 of 412 | 32/32 |
| Google `chirp_3` | 328 of 412 | 7 of 412 | 32/32 |
| balbal-v2 | 197 of 412 | 37 of 412 | 32/32 |
| Whisper large-v3-turbo | 0 of 412 | 8 of 412 | 32/32 |
| Google `chirp_2` | 0 of 412 | 168 of 412 | 31/32 |

`chirp_2` wrote "evet" for 10 of 10 footsteps. I published its 168 of 412 as a rate. Then I added 3 seconds
of silence after each sound and sent the same clips again: 34 of 412. 311 were digit strings now, up from 77.
On 44 of the clips I changed one thing at a time. Silence did as much as streaming: 44 yeses became 5
in batch with 3 seconds of silence, and 7 when streamed with none. `chirp_3` and Whisper barely moved.

So the 168 measured how tightly the clips were cut. What held in every framing is that `chirp_2` writes
something for every sound once it is made to finalize. Here are three of them, with what it wrote:

<!-- figure: asr-nonspeech-streaming-silence -->

<p class="muted">Sounds from ESC-50 (CC BY-NC 3.0), originally on Freesound. The <a href="https://freesound.org/s/178997/">cough</a> at the top is by BIGTexan7213 (CC BY). The <a href="https://freesound.org/s/194981/">footsteps</a> are by soundmary (CC BY), the <a href="https://freesound.org/s/109316/">keyboard</a> by Ryding (CC0) and the <a href="https://freesound.org/s/41615/">can</a> by NoiseCollector (CC BY). Filtered to 300–3400 Hz and μ-law coded.</p>

## Google's endpoint: safe, and about 3 seconds

I streamed every clip to Google Speech-to-Text v2 at real time, in 100 ms chunks, with voice-activity events
on. The endpoint started a turn for 40 of the 412 sounds, all of them human: sighs, laughs, sneezes. No
footstep, keyboard or knock started one, and the 372 others returned no text before the stream was closed.

My first window was too short. I closed each stream 3 seconds after the clip, and the endpoint often takes
longer than that on real speech. With 8 seconds of quiet line after the 40 sounds, the endpoint had time to end
every turn. Then `chirp_2` wrote "evet" for a sneeze and for a throat clearing, and `chirp_3` wrote "Hı hı." for a
throat clearing.

The cost shows on real answers. The median wait from the end of a real yes-answer to its transcript was 2.81 s for
`chirp_3` and 3.26 s for `chirp_2`. Google has settings for this. `endpointing_sensitivity` SUPERSHORT brought
the medians down to 1.94 s and 2.53 s, and let one more sound through for `chirp_3`. Setting
`speech_end_timeout` to 0.8 s changed nothing. A caller who says "evet" and hears 3 seconds of silence says it again.

## A speech gate in front of the recognizer

A phone agent usually decides itself whether someone is speaking. I put Silero in front of the stream, the copy
that ships with faster-whisper: speech probability above 0.5 for at least 250 ms opens a turn. 700 ms after
Silero's last speech frame the agent closes the stream, and the recognizer must finalize what it has.

The gate opened for 74 of the 412 sounds, all human but one creaking door. They were 22 laughs, 15 sneezes,
14 sighs, 10 throat clearings, 9 coughs, 2 snores and a crying baby. Behind it `chirp_3` wrote "Hı hı." for a throat
clearing and "Hıhı." for a sneeze. `chirp_2` wrote "evet" for two sneezes and a cough.

`chirp_3` also returned text for 43 other sounds: "hahahaha" for laughs, fillers, and some sentences
nobody said, such as "gel buraya" (*come here*). An agent behind a gate still needs a reply for an answer
that is not an answer.

The gate has its own misses. It opened for all 26 of my answers, but not for 3 of the 32 controls, all from
two Google WaveNet voices: "evet", "hayır", and a cough followed by "evet". On a real call that is an answer
the agent never hears and has to ask for again. Each model also lost 4 of 21 yes-answers, all short or quiet.
One model heard "tamam" as "ağabey" and the other as "a". A clipped "evet" became "ev" or "Öf.".

## Closing the stream on a timer

Without a gate, whatever closes the stream decides what the agent gets. At close, `chirp_2` returned text for
every sound. With a quiet line instead of digital silence after the clip, most of the digit strings became
sentences nobody said, such as "bir dakika" (*one minute*).

I read the Google STT code of two open-source agent frameworks in December 2026, without running either.
Pipecat's `GoogleSTTService` keeps one stream open for the call and closes it after 4 minutes, a minute
before Google's limit. LiveKit's Google plugin reconnects after a final result once the 4 minutes are up.
Neither closes the stream per turn. At the 4-minute mark Pipecat drops what comes back after the close, and
LiveKit cancels the stream. Close-time text reaches an agent only where its own code forces a finalize.

## What I would ship

- **Gate the recognizer with your own speech detector, and end the turn yourself.** On this set it kept
  `chirp_3` to 2 yeses in 412 sounds at about 1.3 seconds per answer.
- **Use `chirp_3`, not `chirp_2`, for Turkish yes and no.** `chirp_2` wrote "evet" for the
  same sneeze on all three paths.
- **Never close the stream on a timer without a gate.** That path gave `chirp_2` text for every sound.
- **Ask for the full sentence before anything irreversible.** No run returned "onaylıyorum" for any of the
  412 sounds. A one-word "evet" is not enough for a payment.
- **Benchmark the way the agent hears.** Report "any text" next to the yes-rate. The yes-rate moved from 168
  to 34 with 3 seconds of silence, and "any text" did not.
- **Test the gate on short and quiet answers.** It lost 3 controls, and the recognizer behind it
  misheard 4 of 21 real yes-answers. A lower minimum speech length may find the 3 controls, and it may also let
  more coughs in. I have not tried it.

The [survey agent I built](/work/phone-survey-agent/) uses the same two parts side by side. Chirp 3 hears all the audio, and
the gate decides when a turn ends and whether its text counts. Its gate also uses loudness and its turn rule also takes stable
partial results, so this run is the closest test of it, not a measurement of it.

## Limits

- One run of each setup. The gate settings were chosen once, not tuned.
- The real answers are 26 clips from one speaker on a laptop microphone, recorded on request.
- The sounds are clean and isolated. A cough in a real call sits next to speech and line noise.
- The waits include the network round trip from Istanbul to the Google region. The benchmark README times the
  endpoint from the last loud frame and over all 21 yes-answers, so its `chirp_3` medians are 3.39 s, and 2.84 s
  with SUPERSHORT.
- The gate closes the stream 700 ms after speech, and I timed it on short answers. Closing at every short pause
  inside a longer sentence costs more. On 112 synthetic clips with pauses (28 sentences, two voices, two pause
  lengths), a 0.2 s close ended 26 turns mid-sentence, against 4 with Google's endpoint. A 0.4 s
  close ended 1, and the short answers the turn detector judged complete still finished in about 1.1 s instead
  of 2.3 s. That follow-up times the end of the turn with
  Pipecat's turn detection replayed over recorded events, so its seconds are not comparable with the ones above.
  Details: [Pipecat issue #7567](https://github.com/pipecat-ai/pipecat/issues/7567).
- Neither model returned an interim result for any clip or real answer, with `interim_results` on. I have
  not found why, so these runs say nothing about acting on interims.
- "aha" and "he" count as yes-words in the scorer.
- More detail, including the one-change-at-a-time framing table and the quiet-line runs, is in the
  benchmark README.

## Reproduce

The clips are rebuilt from VocalSound and ESC-50, which the repository does not redistribute.

```bash
python nonspeech/make_set.py --datasets <dir> --out nonspeech/audio
# stream closed 3 s after the clip
python nonspeech/run_stream.py --model chirp_3@us --audio nonspeech/audio --out nonspeech/results/stream/chirp_3.json
# Google's endpoint: the 40 sounds that started a turn, with 8 s of quiet line (read final_before_close)
IDS="$(python -c "import json; print(','.join(json.load(open('nonspeech/results/endpointing/vad40-chirp_3-default.json'))))")"
python nonspeech/run_stream.py --model chirp_3@us --audio nonspeech/audio --out out/vad40-chirp_3.json --tail noise --tail-s 8 --only "$IDS"
# Silero gate: cut each clip where the agent would close, then stream and close at once
python nonspeech/vad_gate.py --audio nonspeech/audio --cut-dir gate-clips --out nonspeech/results/gate/clips.json
python nonspeech/run_stream.py --model chirp_3@us --audio gate-clips --out nonspeech/results/gate/clips-chirp_3.json --tail-s 0
python nonspeech/gate_stream_eval.py
```

The repository already holds these results, and `run_stream.py` skips finished clips. To run them again, first
delete the `.json` and `.detail.json` that `--out` names.

Repository: [tr-tts-norm-bench](https://github.com/dorukdumlu/tr-tts-norm-bench), commit 9ef2b76. Google
runs: Speech-to-Text v2, `tr-TR`, recognizer `_`, `chirp_2` in `us-central1`, `chirp_3` in `us`, November
and December 2026.
