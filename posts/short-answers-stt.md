---
title: I said twelve. The recognizer wrote 2.
date: 2026-12-23
slug: short-answers-stt
status: published
part: Speech to text
went_in: [person] on iki | twelve
came_out: [wrong] 2 | two
summary: I recorded 120 short Turkish answers, picked to be hard, and ran them through Whisper, ElevenLabs Scribe and Google Chirp 3. Most mistakes cost one more question. The dangerous ones still look like an answer.
description: 120 hard Turkish survey answers, recorded, through four recognizers. The reader gets 113 right from text, 97 through Google chirp_3, 78 through Scribe v2, 69 through Whisper.
related_prs:
blocked:
notes:
  - "on" clips r1-078, r1-241, r1-317, r2-165, r2-236: right for chirp_3+hints 5, chirp_3 4, whisper-turbo 3, scribe v2 3, scribe v1 2, whisper-large-v3 2. Recounted 2026-12-23.
  - Held-out first run 171/208, 28 re-ask, 9 wrong: turkce-cevap README at 54e0078, round 2 without the 92 answers that are also in round 1. With them, 263/300.
  - Corrected on 2026-12-31 after publishing. The scribe v1 runs sent model_id scribe_v1; the ElevenLabs changelog of 2026-11-30 says such requests are transcribed by scribe_v3. The saved outputs do not name the model.
  - All counts: tr-voice-demo bench/score.py on bench/out/*.jsonl, voice human-doruk, at commit 9feeede (2026-12-18).
  - Clean-text row: the same readers on the manifest text of the 120 clips (113 right, 5 re-ask, 2 wrong).
  - Per-recognizer right/re-ask/wrong: whisper-turbo 69/36/15, whisper-large-v3 68/42/10, scribe v1 77/36/7, scribe v2 78/33/9, chirp_3 92/22/6, chirp_3 + hints 97/16/7, chirp_3 streaming + hints 97/16/7.
  - Paired counts: chirp_3+hints right where scribe v2 is not, 23; the reverse, 4 (recounted 2026-12-23). Hints right where plain chirp_3 is not, 8; the reverse, 3.
  - Recounted 2026-12-23 from turkce-cevap 54e0078: plain chirp_3 right where scribe v2 is not, 18; the reverse, 4. Scribe v2 right where v1 is not, 12; the reverse, 11. 19 of the 120 texts equal a hint; all 15 MSWC words are hints. Consent is 18 clips; wrong values there: scribe v2 r1-006, whisper-large-v3 r1-063 (a no read as a yes), scribe v1 r2-013 (a yes read as a no).
  - Short answers (one or two words), 40 of the 120: right for whisper-turbo 22, scribe v1 20, scribe v2 22, chirp_3 30, chirp_3+hints 31.
  - Streaming equals batch on 119 of 120 transcripts (the other differs by a full stop): bench/out/google-chirp3-stream.jsonl against google-chirp3-hints.jsonl.
  - Latency: bench/latency.py --n 40, no phrase hints in its config, median 0.57 s, p90 0.63 s, max 0.66 s.
  - The 120 clips: bench/record.py pick(), 113 answers matching on/onu/ona/yok yok/pardon/aslında/hayır plus 7 random, from the 720 written answers.
  - The 720 answers were written by two separate model agents and labelled by meaning; see the tr-voice-demo README.
  - Other voices: tr-voice-demo bench/mswc.py report, commit 2d12947. 380 clips, 252 speakers; whisper-turbo 99/271/10, chirp_3 298/60/22, chirp_3+hints 327/31/22; hints right where plain is not 29, reverse 0; 143 Whisper transcripts match izlediğiniz|altyazı|teşekkür|hoşçakal; 10 of the 22 hinted wrong values match a digit followed by 00; with the last 0.4 s silenced 8 of the 10 read as the unit (scratch run 2026-12-21, tr-voice-demo README at 7c44d67).
  - Intervals are Wilson 95%.
related:
  - asr-nonspeech-streaming
  - turkish-number-words
  - phone-asr-agreement
---

The best score a Turkish caller can give is "on" (*ten*), and it is one syllable long. I recorded it five
times and sent the clips to four speech recognizers. On the worst clip, Whisper wrote "Altyazı M.K.", a
subtitle credit. ElevenLabs Scribe v1 wrote "Evet." (*yes*) and Scribe v2 wrote "[arka ses]" (*background
sound*). Google's `chirp_3` wrote nothing at all.

Given a list of phrase hints, `chirp_3` wrote "10" for that clip and got the other four too. Whisper turbo
and Scribe v2 each got three of the five.

I am building a Turkish survey agent with no language model in it. A rule-based reader turns each answer
into a number, a time or a yes. That is easy to test on text, and text flatters it, because nobody types
to a voice agent. So I read 120 answers into a laptop microphone and counted how many still came out right.

From the text, the reader got 113 of 120. From the transcripts it got between 68 and 97, and the 97 is
Google `chirp_3` with the hints. The mistakes that worry me are the ones that look like good answers. I
said "on iki" (*twelve*), the transcript said "2", and the reader had no reason to doubt it.

**Corrected on 31 December 2026, after publishing.** Where this post says Scribe v1, I sent ElevenLabs the
model name `scribe_v1`. Its [changelog](https://elevenlabs.io/docs/changelog/2026/11/30) of 30 November 2026
says requests with that name are transcribed by `scribe_v3`, so those results are probably Scribe v3.

## The test set

The agent asks six kinds of question. They are consent, a count ("how many glasses a day"), a choice from
a list, a score from 0 to 10, a clock time, and a drink. I have 720 written answers to those questions, each
labelled with what it means. Two model agents wrote them in the style of a transcript, with fillers,
self-corrections and off-topic replies.

I recorded 120 of the 720 myself, on a laptop microphone. They are the hard ones on purpose: 113 contain
"on", "onu", "ona", "hayır" or a self-correction such as "yok yok", and 7 were drawn at random. 75 of the 120 are
three words or shorter.

"On" is hard for a reason beyond its length. "Onu" is "ten" with a case ending, and it is also the word
for "it". "Onu veririm" can be "I would give a ten" or "I would give it". The reader does not guess: it
asks "On mu dediniz?" (*Did you say ten?*). That only works if the recognizer keeps the word. I wrote about
the same word in transcripts in ["Onu" is not 10](/blog/turkish-number-words/).

Each answer ends in one of three ways. The reader gets the labelled value (right), it asks again (re-ask),
or it takes a value the speaker did not say (wrong value). A re-ask costs one turn. A wrong value is a bad
row in the survey.

## Four recognizers on the same 120 clips

| 120 recorded answers | Word error rate | Right | Re-ask | Wrong value |
|---|---|---|---|---|
| The text I read out, no recognizer | | 113 | 5 | 2 |
| Whisper large-v3-turbo, local | 47.3% | 69 | 36 | 15 |
| Whisper large-v3, local | 50.4% | 68 | 42 | 10 |
| ElevenLabs Scribe v1 | 38.0% | 77 | 36 | 7 |
| ElevenLabs Scribe v2 | 29.5% | 78 | 33 | 9 |
| Google `chirp_3` | 25.6% | 92 | 22 | 6 |
| Google `chirp_3` with 31 phrase hints | 23.3% | 97 | 16 | 7 |

All runs are batch, in Turkish, with default settings. The word error rate is counted after digits are
spelled out, so "10" for "on" is not an error there.

<!-- figure: short-answers-stt-answers -->

Google with hints read 97 of 120 right, which is 81%, with a 95% interval of 73 to 87%. Scribe v2 read 78
of 120, which is 65%, with an interval of 56 to 73%. Scribe got no hints, so the fair pair is plain
`chirp_3`. On the same clips it was right and Scribe v2 was not on 18 answers, and the reverse happened
on 4.

The hints are one list for every question: the number words, "onu", "ona", "buçuk", "çeyrek", "evet",
"hayır", and short phrases such as "on iki", "on puan" and "onu veririm". 19 of the 120 answers are on the
list word for word. The hints made 8 answers right that plain `chirp_3` missed and lost 3 that it had. On
120 clips that difference could be chance. The 252 other voices below are a bigger test.

## 33 fewer word errors bought one more answer

The Scribe v2 row has a much lower word error rate than the Scribe v1 row: 114 of 387 words wrong against
147 of 387. It read 78 answers where v1 read 77. It got 12 that v1 missed, and missed 11 that v1 got.

The six rows come out in the same order by word error rate and by answers read, so the rate picked the
right winner here. It did not say how much a survey gains. By wrong values the order changes: Scribe v1
has 7, the same as Google with hints, and v2 has 9. Those counts are too small to rank anything.

More than half of Google's lead over Scribe comes from the short answers. 40 of the 120 clips are one or
two words long. Plain `chirp_3` read 30 of them right, Whisper turbo 22, Scribe v2 22 and Scribe v1 20. When Scribe could not hear a short clip, it
wrote a fluent Turkish word that was not said:

| I said | Whisper turbo | Scribe v1 | Scribe v2 | `chirp_3` with hints |
|---|---|---|---|---|
| on puan | İzlediğiniz için teşekkür ederim. | Var. | Var | 10 puan |
| kesin on | İzlediğiniz için teşekkür ederim. | İslam. | Selam. | kesin oldu. |
| on iki | Teşekkürler. | İyi, güzel. | İyi. | 2 |
| on birde | Birden. | İyi günler. | İlber | 1'den |
| dört | 4 | Lord. | Dört | 4 |
| yeşil | Yeşil. | İyi hisset. | Yeşil | yeşil |

<!-- lint: allow banned -- the phrase is the translation of what Whisper wrote -->
Whisper's "İzlediğiniz için teşekkür ederim" (*thank you for watching*) is a line from video subtitles.

Scribe v2 also tagged four answers as a sound, such as "[müzik]" for "onun hakkı on". When the question
wants a number, an invented word or a sound tag is the safe failure: the reader finds no number and asks
again. That costs a turn, and Scribe v2 needed 33 re-asks.

On the consent question an invented word is not safe. I said "yok yok sonra yapalım" (*no, no, we can do
it later*). Scribe v2 wrote "Yok yok sorun yok efendim" (*no, no, no problem*), and the reader took it as a
yes. Whisper large-v3 wrote "Aynen." (*exactly*) for "hayır" (*no*), and that became a yes too. 18 of the
120 clips are consent answers, and Google gave no wrong value on them.

## Four of Google's seven wrong values are dropped words

The dangerous failure is a transcript that still parses. Google with hints gave 7 wrong values. Two of
them are the reader's own mistakes, wrong on the written text too. The other 5 are these:

<!-- figure: short-answers-stt-lost -->

In four of the five the recognizer dropped a word, and three times that word was "on". No rule can repair
"2" back into "on iki". 7 of 120 is 5.8%, with an interval of 2.9 to 11.6%, on clips chosen to be hard.

One kind of wrong value I could fix in the reader. For "akşam on bire on var" (*ten to eleven in the
evening*), plain `chirp_3` wrote "Akşam 11.10 var.": a clock the speaker did not say, with the "var" left over.
The reader now takes a written clock followed by "var" as minutes to the hour. That fix came from these
clips, so the table above is after it, and the clips are development data from here on.

## 252 other voices, one word each

One speaker is one voice. I could not record other people, so I took single words from the Multilingual
Spoken Words Corpus. From its Turkish test split I used eleven number words, "evet", "hayır", "onu" and
"ona", as one-second clips cut out of Common Voice sentences. I took at most 40 clips a word: 380 clips from 252
speakers.

| 380 single words, 252 speakers | Right | Re-ask | Wrong value |
|---|---|---|---|
| Whisper large-v3-turbo, local | 99 | 271 | 10 |
| Google `chirp_3` | 298 | 60 | 22 |
| Google `chirp_3` with 31 phrase hints | 327 | 31 | 22 |

Google beat Whisper again. I did not run Scribe on these clips. `chirp_3` with hints read 327 of 380
right, which is 86%, with an interval of 82 to 89%. Its 22 wrong values are 5.8%, with an interval of 3.9
to 8.6%.

Here the hints earned their place. They made 29 clips right that plain `chirp_3` missed, and lost none.
All 15 words in this set are on the hint list, though. This shows that hints help with the words you put
in them, and says nothing about the words you leave out.

Whisper wrote a line from video subtitles for 143 of the 380 clips: "İzlediğiniz için teşekkür ederim",
"Altyazı M.K.", "Teşekkürler", "Hoşçakalın". The reader finds no number in those and asks again. That is
why Whisper has the fewest wrong values in this table and 271 re-asks.

10 of the 22 wrong values from `chirp_3` with hints are a hundred where a unit was said: "900" for "dokuz", "600"
for "altı". That is the clip and not the recognizer. I set the last 0.4 seconds of each of the 10 clips
to silence, and 8 came back as the unit. The word had been cut from a sentence that went on with "yüz".
Without those 8, the wrong values are 14 of 380, which is 3.7%.

The corpus has no "on". Its shortest keyword is three letters long. So this set supports Google over
Whisper, and says nothing about Scribe or about the word my own recordings were chosen for.

## Streaming gave the same transcripts, 0.57 seconds after the audio

An agent can stream, and the table is batch. I sent the 120 clips again through `chirp_3`'s streaming
call, in 100 ms chunks at real-time speed, with the same hints. 119 of the 120 transcripts were identical
to batch, and the other differed by a full stop.

On 40 of the clips I timed the final transcript from the moment the last chunk was sent and the stream
closed. The median was 0.57 seconds and the slowest was 0.66, with no phrase hints in that run. That is the
recognizer's share of the agent's reply time when the agent's own speech detector ends the turn. With a
detector in front, a yes-answer took a median of 1.3 seconds in
[an earlier test](/blog/asr-nonspeech-streaming/).

## What I would ship

- **Recognizer:** `chirp_3`, streaming, with the phrase list. Not Whisper for this: turbo gave 15 wrong
  values of 120 and large-v3 gave 10.
- **Confirm every number and time.** "Akşam on birde, doğru mu?" The 5 recognizer errors above all
  parse cleanly, so only the speaker can catch them.
- **Keep "onu" unclear.** The reader asks "On mu dediniz?" when it sees "onu" in a score answer. Of the
  22 clips with "onu", the word survived in 12 through `chirp_3` with hints and in 13 through Scribe v2.
- **Score recognizers on the answers.** Word error rate got the order right and hid that the two Scribe
  rows were one answer apart for this survey.

## The demo runs on this

I put the result into [a demo you can talk to](/work/voice-demo/): four questions about tea and coffee, in
Turkish, with `chirp_3` and a phrase list doing the listening. It sends each answer as one request, since
streaming changed nothing but a full stop.

Answer "onu veririm" to the score question and it asks if you said ten. Say "on birde" and it reads the
time back before it writes it down. For plain numbers I went lighter than my own advice above. The agent
repeats the number at the start of its next line and moves on. If it got you wrong, say "yok yok, dört" over
the next question and it goes back and takes the four.

What I am missing is other people. Whole answers in this post come from one voice, mine. If you speak
Turkish, give the demo your shortest answers. The transcript is on the screen, so if it is wrong, send me
what you said and what it wrote.

## Limits

- Whole answers come from one speaker, one laptop microphone, 120 clips, one run per recognizer. The
  ranking of Google over Scribe rests on 18 against 4 paired answers.
- The recordings are 16 kHz audio from a laptop, not a phone line. I expect a phone line to be worse and
  did not measure it.
- The 252 other speakers said single words inside sentences, and the clips were cut out by forced
  alignment. That is not an answer to a question. Scribe was not run on them, and "on" is not among them.
- The clips are a hard subset, picked for "on", "onu" and self-corrections. A typical caller's answers
  would read better than this.
- I read the answers from a screen. Read speech is cleaner than a real reply.
- Google got phrase hints in one row. Scribe supports keyterms and Whisper takes a prompt, and I used
  neither, so the best Google row is not like for like with the others. Plain `chirp_3` is: 92 against 78
  for Scribe v2.
- I did not run Scribe's realtime endpoint.
- The written answers and their labels were produced by model agents, not by survey respondents. I
  audited the labels of the first 420 and changed 4.
- The reader was changed after seeing these transcripts (the clock fix above and digit forms such as
  "7 buçuk"). The counts are after those changes. On 208 written answers it had never seen, its first run
  got 171 right and 9 wrong.
- Nothing here measures what happens after the confirm question: how many wrong values a caller lets
  through, and how many turns a survey takes.
- The 0.57 seconds includes the network from Istanbul to Google's `eu` endpoint and no speech detector.

## Reproduce

The transcripts are in the repository, so the first table needs no account and no audio. The script prints
shares of the 120 answers, and the table above has the counts:

```bash
python -X utf8 bench/score.py whisper-turbo whisper-large-v3-human \
  elevenlabs-scribe-v1 elevenlabs-scribe-v2 \
  google-chirp3 google-chirp3-hints --voice human-doruk
```

The recordings are my voice and are not in it. `bench/record.py` records the same 120 answers from any
speaker.

```bash
python -m pip install numpy soundfile sounddevice google-cloud-speech google-cloud-texttospeech requests
# the Google runs use your default credentials, the Scribe run reads ELEVENLABS_API_KEY
export PYTHONPATH=.   # transcribe.py does not find the survey package without it
python -X utf8 bench/record.py --speaker <name> --n 120
python -X utf8 bench/transcribe.py google-chirp3-hints --voices human-<name>
python -X utf8 bench/transcribe.py google-chirp3-stream --voices human-<name>
SCRIBE_MODEL=scribe_v2 python -X utf8 bench/transcribe.py elevenlabs-scribe --voices human-<name>
python -X utf8 bench/score.py google-chirp3-hints elevenlabs-scribe --voice human-<name> --show 20
python -X utf8 bench/mswc.py build   # after unpacking the MSWC Turkish test split, see the file's header
# lines already in the output file are skipped, so take my 380 out first
sed -i.bak '/"voice": "mswc"/d' bench/out/google-chirp3-hints.jsonl
python -X utf8 bench/transcribe.py google-chirp3-hints --voices mswc
python -X utf8 bench/mswc.py report google-chirp3-hints
```

Repository: [turkce-cevap](https://github.com/dorukdumlu/turkce-cevap), commit 54e0078. Google runs: Speech-to-Text v2, `tr-TR`, recognizer `_`,
`chirp_3` on the `eu` endpoint. ElevenLabs runs: requested as `scribe_v1` and `scribe_v2`, `language_code=tur`,
`tag_audio_events` on. Whisper: faster-whisper, beam 5. All on 17 and 18 December 2026.
