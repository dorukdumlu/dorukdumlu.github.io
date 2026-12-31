---
title: Two Whisper models agreeing is not a label on phone audio
date: 2026-12-08
slug: phone-asr-agreement
status: published
part: Speech to text
went_in: [person] [en] I could not tell | what the caller said
came_out: evet | yes, the label it got
summary: I labelled Turkish phone-call answers automatically, most of them because two Whisper models agreed. In a random check of 30 labels, 3 were clips where I could not tell what the caller said. The two models had agreed on 2 of the 3. By my parser a wav2vec2 model agreed with neither, but on one of the 3 its raw text contains "evet".
description: I labelled Turkish phone answers where two Whisper models agreed. In a random check of 26 such labels, I could not make out 2 of the clips myself.
related_prs:
no_repro: the clips are volunteers' voices and stay private; the method is described in full instead
blocked:
related:
  - long-numbers-agreement
  - short-answers-stt
  - turkish-number-words
---

**Corrected on 31 December 2026, after publishing.** This post first said that a wav2vec2 model caught every
bad label. On one of the 3 unintelligible clips its raw text contains "evet" (*yes*), glued to another word,
and my parser had missed it.

A caller on a phone line answers a voice agent. One Whisper model writes "üç" (*three*). A second
Whisper model writes "Çok teşekkürler, kendinize iyi bakın." (*"Thanks a lot, take care."*) for the same
audio. The agent repeats "üç" back, so my labelling rule accepts "üç" as the answer. When I listened to
the clip, I could not tell what the caller said.

I was building a small Turkish test set from real phone calls: callers answering a voice agent with
numbers and yes/no, over a G.711 line at 8 kHz. Common Voice Scripted Speech and FLEURS, two public Turkish
speech sets, are read speech recorded on microphones. They say little about how a recogniser handles
"yetmiş beş" on a bad mobile connection.

The source was test calls that volunteers made to a voice survey agent between July and December 2026,
recorded for evaluation alongside its production traffic.
I transcribed the caller side locally with two models, faster-whisper large-v3-turbo and
faster-whisper medium. Of 833 caller segments, 420 had no number or yes/no answer and were set aside.
For the rest I labelled automatically where I could:

- if both models produced the same numbers and yes/no answers, the turbo text became the label;
- if the agent repeated the caller's number back, that also counted as confirmation.

201 segments passed: 183 because the models agreed, and 18 only because of the read-back. I listened to 31 of
the other clips, mostly ones where the models disagreed. Then I listened to a random sample of 30 of the 201
automatic labels, to see how good they were.

## What the spot check found

In 27 of the 30 clips the numbers and yes/no answers were right. 2 needed a small text fix that did
not touch the entity.

In the other 3 clips I could not tell what the caller said. Each had a confident label anyway:

| turbo | medium | accepted because |
|---|---|---|
| "Anlamdan yaklaşık 75-80 yaşını, ne bileyim." (*roughly: "…about 75-80 years, I don't know"*) | "Allah'ım ben yaşlı 75-80 yaşındayım. Ne bileyim." (*"My God, I'm old, I'm 75-80. I don't know."*) | both models: 75, 80 |
| "Efendim? Evet benim. Eğiline." (*"Sorry? Yes, it's me." + a non-word*) | "Efendim? Evet, eminim. İyi günler." (*"Sorry? Yes, I'm sure. Good day."*) | both models: yes |
| "üç" (*"three"*) | "Çok teşekkürler, kendinize iyi bakın." (*"Thanks a lot, take care."*) | agent repeated "üç" back |

In the first two, the models wrote different sentences around the same number or "evet". The rule only
checks the number and the "evet", so the clips passed. In the third, the models did not agree at all. It
passed on the read-back alone.

The models had agreed on 26 of the 30 clips. I could not make out 2 of the 26 (8%, Wilson 95% interval 2% to 24%).
The other 4 had passed on the read-back alone, and I could not make out 1 of them.

This does not mean the labels are wrong. The first caller may well have said 75-80. It means I
cannot check them, and a test set that scores models against them is scoring against a guess.

Together, 3 of 30 is 10% (3.5% to 25.6%). Across all 61 clips I reviewed, including the disagreements, 7
of 61 (11%) were unintelligible to me. Another 3 were noise or the agent's own echo. That leaves the 51
checked clips used below.

## Why agreement fails here

Both models are Whisper. They share much of their training data and a decoder that prefers to output
a fluent sentence over silence or noise. So on unclear audio they are likely to make the same guess.
Agreement between them is not two independent opinions.

The two models were also not equally good. On the 24 checked clips outside the random sample,
mostly ones where the two disagreed, turbo had the entity right in 21 and medium in 1. When a strong
model and a much weaker one agree, that mostly tells you what the strong model already said.

The read-back rule has a different problem. The agent repeats what its own recogniser heard, so it
confirms what the agent understood, not what the caller said. On the third clip there was no clear
"evet" after the read-back, and silence on an unclear line is not a confirmation.

## A third model from another family

I ran a third model with a different architecture on the 51 checked clips and the 7 unintelligible
ones. The model is wav2vec2 XLS-R 300M fine-tuned on Turkish Common Voice
(`mpoyraz/wav2vec2-xls-r-300m-cv8-turkish`), with greedy CTC decoding, no language model, and audio
upsampled from 8 to 16 kHz. It labels each short frame of audio on its own and has no decoder that
continues a sentence. So it is much less likely to fill a gap with fluent text.

On its own it is a poor recogniser for this line. It got the entity right in 21 of 51 checked clips;
turbo got 48.

As a check on turbo it behaved differently:

- It agreed with turbo on 21 clips, and turbo was right on all 21.
- By my parser it never agreed with turbo when turbo was wrong (0 of 3). Nor did it agree on any of the 3
  unintelligible clips that had passed my rules. On those it wrote fragments such as
  "efendimevet hemi eyvime" and "ıplarlhaggiyanalın bide afka". The first fragment starts with "efendim"
  and "evet" written as one word. My parser missed that "evet", so on this clip the model may have heard
  a "yes" too.
- The cost: it disagreed on 27 of the 48 clips where turbo was right, mostly by producing no number
  or yes/no at all (21 of the 27).

So in this sample, a weak model from another family worked as a strict filter. By my parser it
confirmed none of the bad labels, but it sent more than half of the good ones back for human review. The
counts are small (21 of 21, 0 of 6), so this is an indication, not a measured rate.

## What I would do now

For a test set:

- Treat unintelligible audio as its own class instead of trying to label it. On this line it is about
  1 clip in 10, and a test set that drops it will overstate accuracy.
- Do not take the second opinion from the same model family. In this data a different family
  flagged a label that the Whisper pair had let through, at the cost of more human review.
- Have a person listen to a random sample of the automatic labels, every time. Without the 30-clip
  check I would not have known any of this.
- Never score a model against labels that are its own output (here, Whisper models against
  turbo-made labels).

For a live voice agent the same failure looks worse. The agent hears "üç" on a broken line and goes on
as if the caller said it. Repeating the number back helps only if the caller then says a clear "evet".
No answer, or an unclear one, should mean asking again or handing over, not proceeding.

## Limits

This is a small sample: 30 spot-checked clips, 51 checked clips in total, 36 speakers, and one call
list contributes 126 of the 220 final clips. The 10% figure has a wide interval. The content is survey
answers (age, city, yes/no), not banking amounts or IBANs. The wav2vec2 results depend on my entity
parser, which misses words the model glues together ("efendimevet"). And clips where one Whisper
model returned nothing were dropped before any of this, so the real share of hard audio is higher
than what I measured.

I set out to measure speech recognisers, and the first thing I measured was my own labels. The 3 of
30 will move as the set grows. My explanation, which I have not tested, is that two Whisper models share
much of their training data and the same kind of decoder. So on a bad line they can make the same guess.
When they agree on a number, check it with a person listening or with a model from another family, not
with a third Whisper.
