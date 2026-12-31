---
title: Turkish text to speech compared: which voices read numbers right
date: 2026-12-31
slug: turkish-text-to-speech-comparison
translation: turkce-tts-karsilastirma
status: published
part: Text to speech
went_in: 0718 | a verification code
came_out: [wrong] sinks | what a recognizer heard
summary: I had ElevenLabs, Google, Cartesia and Piper read 67 lines a bank's voice agent would say. ElevenLabs Flash came last out of the box and first with one setting changed. Google trips on the full stop, Cartesia on kuruş (Turkish cents) and Piper on dates.
description: ElevenLabs, Google, Cartesia and Piper read the same 67 Turkish lines. Which ones get dates, amounts and phone numbers wrong, and how to fix each one.
notes:
  - English version of posts/turkce-tts-karsilastirma.md. The sources of every number are in its notes; change both together.
related:
  - tts-numbers
  - cartesia-turkish-prices
  - one-dot-three-bugs
---
Give ElevenLabs Flash v2.5 the line "Doğrulama kodunuz 0718." (*Your verification code is 0718.*) and set the language
to Turkish. You will not hear a number. I had two speech recognition models transcribe it. One wrote "sinks", the other
"SYNX".

Write the code out as "sıfır yedi bir sekiz" (*zero seven one eight*) and the same voice reads it perfectly. Its Turkish
is fine. It trips on turning the digits into words.

A voice agent spends its day reading out dates, amounts, phone numbers and codes. So I compared Turkish voices on
whether they read numbers right, not on how pleasant they sound.

## How many of 67 lines each voice got right

I wrote the lines a bank's or an insurer's agent would say: dates, verification codes, phone numbers, IBANs, times,
interest rates, amounts, installment numbers. I left the digits in, the way a language model writes them. I downsampled
the audio to 8 kHz, as on a phone line, and had two speech recognition models transcribe it. If either one heard the
numbers right, the line counts as right.

| Voice | Lines right, of 67 |
|---|---|
| ElevenLabs Flash v2.5, normalization on | 64 |
| Google WaveNet E | 60 |
| Google Standard A | 60 |
| Google Chirp 3 HD, Charon | 54 (59) |
| Google Chirp 3 HD, Kore | 53 (58) |
| Cartesia Sonic 3, Kerem | 47 (49) |
| Piper, dfki-medium | 42 |
| ElevenLabs v3 | 33 (34) |
| ElevenLabs Multilingual v2 | 24 (27) |
| ElevenLabs Flash v2.5, default | 23 (25) |

The count in brackets also accepts decimals read without "virgül" (*comma*, the Turkish decimal point). An example is
"otuz dört yetmiş beş" (*thirty-four seventy-five*) for `34,75`. Many people say prices that way, but it was not on my
list of accepted readings.

I also sent the same lines with every number already written out in words. All seven voices I tried this with got 67 of
67. What separates them is the step that turns digits into words.

## What each voice gets wrong

| Lines right | Flash, default | Flash, setting on | Google WaveNet E | Google Chirp 3 HD Kore | Cartesia | Piper |
|---|---|---|---|---|---|---|
| Dates (8) | 0 | 8 | 8 | 8 | 6 | 0 |
| Codes starting with zero (6) | 3 | 6 | 6 | 6 | 5 | 6 |
| Phone numbers (6) | 0 | 6 | 5 | 4 | 3 | 6 |
| IBAN, policy and tracking numbers (5) | 0 | 5 | 4 | 4 | 5 | 1 |
| Times (8) | 4 | 5 | 7 | 7 | 5 | 4 |
| Percentages and decimals (7) | 2 | 7 | 7 | 4 | 4 | 6 |
| Amounts (8) | 1 | 8 | 7 | 4 | 1 | 6 |
| Ordinals, such as "3." for *third* (5) | 5 | 5 | 5 | 5 | 5 | 1 |
| Other (14) | 8 | 14 | 11 | 11 | 13 | 12 |

Do not choose by the total. If your agent books appointments, look at the rows for dates and times. If it collects
payments, look at amounts.

## ElevenLabs: one setting, from 23 to 64

In most of the lines that Flash v2.5 gets wrong by default, the number is missing or has turned into some other sound. I
listened to 15 of the 44 misses, picked at random, and did not hear the right number in any of them. Three had a wrong
number. In one, "1.250 kişi" (*1,250 people*) came out as "bir birki yüz elli kişi", and "birki" is not a word. In the
other 12 I could not make out a number at all.

The setting is `apply_text_normalization`, and its default is `auto`. ElevenLabs' [models
page](https://elevenlabs.io/docs/overview/models) says normalization is off by default for Flash v2.5 to keep latency
low. With `"on"`, the same voice went to 64 of 67. The three it still missed are times where it reads the zeros too,
such as "sıfır dokuz sıfır sıfır" (*zero nine zero zero*) for 09:00, instead of "dokuz" (*nine*).

It costs little. On lines with numbers, the first audio came 59 ms later over HTTP and 42 ms later over WebSocket.

Pipecat does not send this setting unless you set it, and the LiveKit plugin sends `auto`. In both, turning it on takes
one line:

```python
# Pipecat
tts = ElevenLabsTTSService(
    api_key=key,
    settings=ElevenLabsTTSService.Settings(
        model="eleven_flash_v2_5",
        voice=voice_id,
        language=Language.TR,
        apply_text_normalization="on",
    ),
)

# LiveKit Agents
tts = elevenlabs.TTS(
    model="eleven_flash_v2_5",
    voice_id=voice_id,
    language="tr",
    apply_text_normalization="on",
)
```

For numbers, ElevenLabs recommends Multilingual v2. In Turkish it got only 24 of 67.

## Google: a number at the end of a sentence becomes an ordinal

In Turkish, a dot after a number makes it an ordinal: "3. taksit" is "üçüncü taksit", the third installment. Google
applies the same rule to the full stop at the end of a sentence.

<!-- figure: tts-numbers-full-stop -->

Google reads "Kalan borcunuz 1250." (*Your remaining debt is 1250.*) with "bin iki yüz ellinci" at the end, *the
1250th*. I sent 20 sentences that end in a number to four Google voices, with the full stop and without it. In all 80
readings with the full stop, at least one of the two models heard an ordinal. Without it, neither heard any.

Language models end their sentences with a full stop, and the amount often comes last. So end the sentence on a word:
"Kalan borcunuz 1250 lira." Write times as `14:45`. For "14.45'te" (*at 14:45*) Google says "on dördüncü kırk beşte",
*at the fourteenth forty-five*. Also write "lira" instead of `₺`, because Google reads "₺250" as just "iki yüz elli"
(*two hundred fifty*).

## Cartesia: kuruş and long numbers

Cartesia Sonic 3 read one of eight amounts right. For "349,90 TL", 349 lira and 90 kuruş (Turkish cents), it said "üç
yüz kırk dokuz virgül dokuz" (*three hundred forty-nine point nine*). For "1250TL" it said "bir iki beş sıfır" (*one two
five zero*). It also swallowed the last digit of the phone number `0850 222 23 35`.

<!-- figure: cartesia-turkish-prices-sounds -->

These three recordings are from a separate test with another Cartesia voice. With the price written as "249 lira 90
kuruş", it was read right in both tries.

## Piper: dates and ordinals

Piper is free and runs on your own computer, but it leaves numbers to espeak-ng. It got all eight dates wrong.
"14.03.1988" came out as "on dört nokta sıfır üç nokta bin dokuz yüz seksen sekiz" (*fourteen point zero three point
nineteen eighty-eight*). "3. taksiti gecikmiş" (*the third installment is overdue*) became "üç taksiti gecikmiş" (*three
installments are overdue*).

## With a normalizer in front, Google, Cartesia and Piper reach at least 65

A normalizer is a small program that turns digits into words before the text goes to the voice. I tried three
open-source ones for Turkish: turkce-normalize, normalizer-tr and trnorm-js. I ran each of the three in front of the
four Google voices and Piper, and every run scored between 65 and 67. I tried Cartesia only with turkce-normalize, and
it went from 47 to 67.

I contribute to turkce-normalize, and I fixed some of the errors that these lines exposed in it.

## Before you put a voice into production

- **If you use ElevenLabs Flash v2.5:** set `apply_text_normalization` to `"on"`, and listen to the times yourself.
- **If you use Google:** do not let a sentence end in a number. Use a colon in times and "lira" for money.
- **If you use Cartesia or Piper:** put a normalizer in front.
- **Whichever you use:** have your agent read a date, a phone number, an amount with kuruş and a code that starts with
  zero. That is four sentences and takes a minute.

## Limits

- I wrote all 67 lines, and all of them are about banking or insurance. There are no addresses, license plates, units
  of measure or names.
- Each voice read each line once. The rows in the table by type hold 5 to 14 lines, so read nothing into a difference
  of one or two.
- Two speech recognition models decided what was read right. I listened to 15 of the lines ElevenLabs missed.
- I did not measure how natural the voices sound.
- The measurements are from December 2026. ElevenLabs' v4 model is not in this test.

## Reproduce

The lines, the saved results and the scoring code are in
[tr-tts-norm-bench](https://github.com/dorukdumlu/tr-tts-norm-bench). Scoring the saved results again takes no API key:

```bash
python asr/score_tts.py results/tts_input/asr
```

The command counts two lines fewer for each Google voice and one fewer for Flash with normalization on. Those are the
IBAN and, for Google, a policy number, read right in groupings the code does not know. I checked them digit by digit and
added them by hand.

The method, the intervals and the other commands are in [the full measurement](../tts-numbers/index.html).
