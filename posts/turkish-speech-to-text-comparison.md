---
title: Turkish speech to text compared: which models get numbers right on a phone call
date: 2026-12-31
slug: turkish-speech-to-text-comparison
translation: turkce-stt-karsilastirma
status: published
part: Speech to text
went_in: [person] altı bir iki sekiz… | six one two eight…
came_out: [wrong] 6 1 2 3 4 5 6 7 8… | what Whisper wrote
summary: I compared eight models on the same 1,759 Turkish recordings from a real phone line. Soniox, Deepgram and Google each got 147 or 148 of 167 long numbers right. The gap opens on hard calls, and on a live call the Deepgram model you pick makes all the difference.
description: Soniox, Deepgram, Google, ElevenLabs, OpenAI, AssemblyAI, Speechmatics and Whisper on 1,759 Turkish phone recordings. Word errors, numbers, live prices.
notes:
  - English version of posts/turkce-stt-karsilastirma.md. The sources of every number are in its notes; change both together.
related:
  - long-numbers-agreement
  - short-answers-stt
  - same-words-two-numbers
---
A caller reads out a number one digit at a time: "altı, bir, iki, sekiz, beş, dokuz, üç, sıfır" (*six, one, two, eight,
five, nine, three, zero*). Five models wrote it down right. OpenAI dropped the last zero. Speechmatics dropped it too
and got one digit wrong. Whisper got as far as "6, 1, 2" and then kept counting, 3, 4, 5, all the way to 30.

With a transcript like that, a voice agent cannot find the customer's account. So I compared the models on phone
recordings, and scored the numbers separately from the words.

## Eight models, the same 1,759 recordings

The recordings are from [ThinkVoice-Santral](https://huggingface.co/datasets/ThinkVoiceAI/ThinkVoice-Santral). People
made 104 calls to an AI agent over an 8 kHz phone line, following role cards. The dataset's authors also published what
eight models wrote for each recording. The word error rates are theirs. I scored the numbers.

A long number has five digits or more, like a customer number, an order number or a phone number. One wrong digit and I
counted the whole number as wrong.

| Model | Word error rate | Long numbers right, of 167 |
|---|---|---|
| Soniox stt-async-v6 | 9.4% | 148 |
| Deepgram nova-3 | 10.8% | 148 |
| Google gemini-transcribe-1 | 11.9% | 147 |
| ElevenLabs scribe_v3 | 12.4% | 136 |
| OpenAI gpt-transcribe | 13.7% | 127 |
| AssemblyAI stt-3-7 | 14.4% | 136 |
| Speechmatics enhanced | 15.4% | 109 |
| Whisper large-v3 | 18.9% | 124 |

On numbers, there is no winner among the top three. 148 and 147 are one number apart, and their 95% intervals are nearly
the same: 83 to 94% for 148 of 167, 82 to 93% for 147 of 167.

Even the best model gets one long number in eight or nine wrong. Have the agent read the number back before it acts on
it.

## The gap opens on hard calls

25 of the 104 calls were made hard on purpose. The callers phoned from somewhere noisy and spoke casually, and the agent
asked for difficult things, such as a name spelled letter by letter. Here are the 167 long numbers again, split by type
of call.

| Model | Ordinary calls, of 124 numbers | Hard calls, of 43 numbers |
|---|---|---|
| Soniox | 117 | 31 |
| Deepgram nova-3 | 118 | 30 |
| Google | 117 | 30 |
| ElevenLabs | 113 | 23 |
| AssemblyAI | 115 | 21 |
| OpenAI | 111 | 16 |
| Whisper large-v3 | 108 | 16 |
| Speechmatics | 95 | 14 |

On ordinary calls, the seven models other than Speechmatics are close together. On hard calls the top three still got 30
or 31 of 43, while OpenAI and Whisper got 16.

You will not see that gap if you test at your desk with a headset. Test from the street, on speakerphone.

## Deepgram on a live call: nova-3 works, Flux does not

Everything above is batch transcription of complete files. A voice agent gets the audio while the caller is still
talking. So I streamed the same 1,759 recordings to Deepgram in real time.

| Deepgram | Word error rate | Answers with every long number right, of 162 |
|---|---|---|
| nova-3, from the file | 10.8% | 142 |
| nova-3, live | 11.8% | 137 |
| Flux, live | 44.1% | 61 |

nova-3 loses little when it runs live. Flux is the newer model, the one Deepgram recommends for voice agents, and
Turkish is on its language list. I gave it Turkish as the language hint. It still wrote words from other languages in
596 of the 1,759 transcripts.

If you use Deepgram through Pipecat or LiveKit, check which model you are on. For Turkish, use `nova-3` with the
language set to `tr`.

I have not tested the live versions of the other seven.

## Short answers, where "on iki" (twelve) becomes 2

Ask "How many glasses do you drink?" and the caller answers in a word or two. To test answers like that, I read 120
short, difficult ones into a laptop microphone, such as "on iki" (*twelve*, literally *ten two*), "hayır" (*no*) and "on puan" (*ten
points*). The table counts the recordings where the right answer could still be read from the transcript.

| Model | Right answers, of 120 |
|---|---|
| Google Chirp 3, with a phrase list | 97 |
| Google Chirp 3 | 92 |
| ElevenLabs Scribe v2 | 78 |
| Whisper large-v3-turbo | 69 |

A phrase list tells the model in advance which answers to expect. Put the number words on it, and "evet" and "hayır"
(*yes* and *no*).

<!-- lint: allow banned -- the phrase is the translation of what Whisper wrote -->
On short answers, Whisper hallucinates lines from video subtitles. I said "on puan", and it wrote "İzlediğiniz için teşekkür ederim."
(*Thank you for watching.*)

## What live transcription costs

| Company | Live audio, per hour |
|---|---|
| Soniox | $0.12 |
| ElevenLabs | $0.22 |
| Deepgram nova-3 | $0.29 |
| Google | $0.38 |
| AssemblyAI, for voice agents | $0.45 |
| Speechmatics | $0.54 |
| OpenAI | $1.02 |

I took these from each company's own site on 31 December 2026. Deepgram's is a promotional price, down from $0.46.
Whisper large-v3 is open source and runs on your own server. At most of these companies, the live model is not the file
model tested above.

## Which one to pick

- **A live phone agent:** Deepgram nova-3. I measured it live, and it held up. Try Soniox's live model too:
  it made the fewest errors on files and has the lowest price.
<!-- lint: allow bare-percent -- word error rates, with the word counts in the dataset's own table -->
- **Transcribing recorded calls:** Soniox. On hard calls its word error rate is 17.8%, against 25.4% for Deepgram.
- **Yes, no and small numbers:** Google Chirp 3 with a phrase list.
- **Account and order numbers:** two models together. When Soniox and Deepgram wrote the same number, it was right in
  126 of 128 answers. When they differ, have the agent ask again.
- **Running it on your own server:** Whisper. Never send it silence or background noise, because it will make up words.

When you check one transcript against the other, remember that Soniox writes digits and Deepgram, in Turkish, writes
words. "215 836" and "iki yüz on beş sekiz yüz otuz altı" (*two hundred fifteen, eight hundred thirty-six*) are the same
number.

## Limits

- There are ten callers and they are playing a role. The numbers come from the role cards, and some appear in several
  calls.
- The hard calls hold only 43 long numbers. I cannot separate the top three there either.
- The dataset's authors ran the eight models on 16 and 17 December 2026, on files, with near-default settings and no
  phrase lists.
- I did not look into why Flux drifts into other languages. I also tried it with the audio upsampled to 16 kHz, and it
  got 59 of 162 answers right.
- The short answers are all in my voice and did not go through a phone line. The models in that test are not the same
  versions as in the main table.

## Reproduce

The scoring code and every table are in [santral-numbers](https://github.com/dorukdumlu/santral-numbers). Scoring the
outputs again takes no API key, and the README covers the setup:

```bash
python -X utf8 scripts/score.py
```

[The post on long numbers](../long-numbers-agreement/index.html) covers how far you can trust two models that agree. The
120 short answers have [their own post](../short-answers-stt/index.html).
