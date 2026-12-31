---
title: ElevenLabs Flash read 23 of 67 Turkish banking lines right. With one setting, 64
date: 2026-12-21
slug: tts-numbers
status: published
part: Text to speech
went_in: 0718 | a verification code, read aloud
came_out: [wrong] sinks | all a recognizer heard
hear: /assets/audio/tts-numbers/el-0718-default.wav | 1.950 | 0 1.95 | Hear the code 0718 | all a recognizer heard was “sinks”
summary: I sent the lines a Turkish bank's voice agent would say, digits included, to ElevenLabs, Google, Cartesia and Piper. ElevenLabs Flash v2.5 got most of them wrong by default, and one setting fixes nearly all of those. Google has another problem: it reads a number before a full stop as an ordinal.
description: ElevenLabs Flash v2.5 read 23 of 67 Turkish banking lines right by default, 64 with one setting. Google reads "1250." as "1250th".
related_prs:
blocked:
notes:
  - 67-line table: tr-tts-norm-bench asr/score_tts.py results/tts_input/asr (pivot table at the end of its output), run 2026-12-21. Brackets are its lenient column.
  - Hand-accepted as right, not by the scorer: Google's IBAN and 2024-118734 in pairs of digits (id-02, id-03, each Google voice); ElevenLabs "on" IBAN grouped as thousands (id-02). Values checked digit by digit.
  - Period rate: asr/probe_period.py --score results/tts_input/period/*.json, balbal-v2 and Whisper large-v3-turbo, 77 of 80 each, 80 of 80 by either, 74 by both. dot-02 ("3480."): balbal "seksen iki" on 3 voices, Whisper "sekseninci" on all 4.
  - Doruk listened to 20 Gemini 3.1 readings on 2026-12-31: listening.json in that folder, 20 of 20 match both recognisers on number and currency. Currency figure: dot-06, runs 0 to 2, 8 kHz as measured.
  - Google 2026-12-31: asr/classify_period.py results/tts_input/period_2026-12-31/*.json (four voices, SSML, Gemini 3.1). Gemini 2.5 Flash row: audio of 2026-12-22, results/tts_input/period_alt/, balbal-v2 transcripts made 2026-12-31. Streaming has no SSML: Google's Chirp 3 HD page, read 2026-12-31.
  - ElevenLabs docs read 2026-12-21: api-reference/text-to-speech/convert (apply_text_normalization, default auto) and best-practices/prompting/normalization, which now redirects to overview/capabilities/text-to-speech/best-practices#text-normalization ("Normalization is enabled by default for all TTS models"). Both re-read 2026-12-21 before publishing; quote unchanged. The convert page also lists optimize_streaming_latency 4 as "text normalizer turned off for even more latency savings" (deprecated).
  - ElevenLabs models page (docs/overview/models) read 2026-12-22: "By default, normalization is disabled for Flash v2.5 to maintain low latency", and it recommends Multilingual v2 for numbers. Missed in the first version; added 2026-12-23.
  - Doruk listened to el-flash-v2-5-daniel zero-02 (0718) and money-02 (1.000 TL) on 2026-12-21; both garbled.
  - Listening sample: 15 of the 44 el-flash-v2-5-daniel raw misses, random.seed(20261221), ids and verdicts in tr-tts-norm-bench results/tts_input/listen_el_default.json. Doruk, 2026-12-21: 3 wrong number (ctrl-02, dec-04, money-06), 12 garbled, 0 right. Wilson 0/15: 0–20%.
  - Intervals: Wilson 95%.
  - Latency: tr-tts-norm-bench asr/latency_elevenlabs.py --score results/latency/*.json, run 2026-12-22, auto against on. HTTP 50 pairs per group, +59 ms (47 to 76) with numbers, +18 (10 to 26) without; WebSocket 40 pairs, +42 (5 to 61) and +22 (6 to 37). Median of paired differences, bootstrap 95%.
  - Fact check by a separate review pass on 2026-12-21; its fixes are applied. Prose rewritten 2026-12-21, numbers unchanged.
related:
  - one-dot-three-bugs
  - cartesia-turkish-prices
  - number-check-blind-spot
---

Ask ElevenLabs Flash v2.5 to say "Doğrulama kodunuz 0718." (*"Your verification code is 0718."*) with Turkish
set as the language. You will not hear a number. One speech recogniser wrote down "sinks", the other "SYNX".

Spell the code out as "sıfır yedi bir sekiz" and the same voice says it fine. Leave the digits in and set
`apply_text_normalization` to `"on"`, and it says it fine too. The default is `"auto"`.

I went in with a narrow question. Does a Turkish voice agent still need a text normalizer between the LLM and
the TTS, now that the big TTS services normalize text themselves? So I sent them lines the way an LLM writes
them, with digits and symbols, and checked what came out.

## The measurement

I reused the 67 lines from my [normalizer benchmark](https://github.com/dorukdumlu/tr-tts-norm-bench). They
are things a bank or insurer's agent says: dates, verification codes, phone numbers, IBANs, times, rates,
amounts and ordinals. A few are controls: plain sentences, most with a plain number. Five of the 67 lines have
no number at all, and they count as right for every voice. Each line comes with the readings I accept.

Each line went to the TTS in up to five forms. "As written" is the line with its digits. "Spoken" is my
accepted reading, already in words. The other three are what three open-source Turkish normalizers make of the
line.

I band-limited the audio to 8 kHz, as on a phone line, and had two recognisers transcribe it: balbal-v2 and
Whisper large-v3-turbo. A line counts as right when either of them heard its numbers right.

That puts a recogniser between me and the audio, so the "spoken" column is there as a control. Every voice I
ran it on scores 67 of 67. When one of those voices then misses a line in another column, the likely cause is
the audio, not the recognisers. The other rows say "not run".

| Lines right, of 67 | spoken | as written |
|---|---|---|
| ElevenLabs Flash v2.5, voice Daniel | 67 | 23 (25) |
| the same, normalization `"on"` | not run | 64 |
| ElevenLabs Flash v2.5, voice Matilda | not run | 21 (23) |
| ElevenLabs Multilingual v2, Daniel | not run | 24 (27) |
| ElevenLabs v3, Daniel | not run | 33 (34) |
| Google Chirp 3 HD, Kore | 67 | 53 (58) |
| Google Chirp 3 HD, Charon | 67 | 54 (59) |
| Google WaveNet E | 67 | 60 |
| Google Standard A | 67 | 60 |
| Cartesia Sonic 3, Kerem | 67 | 47 (49) |
| Piper, dfki-medium | 67 | 42 |

The numbers in brackets also accept a decimal read without "virgül" (*comma*), like "otuz dört yetmiş beş"
for `34,75`. People say prices that way, but my list of accepted readings does not include it.

Three readings my scorer rejects are in the table as right. Google reads the IBAN and the policy number
`2024-118734` in pairs of digits. ElevenLabs with `"on"` reads some groups of the IBAN as thousands, such as
"iki bin üç yüz kırk beş" for 2345. I checked them digit by digit, and the values are correct. That is 2 lines on each
Google row and 1 on ElevenLabs `"on"`.

I did not do this for the other rows. Piper reads the IBAN almost the same way as ElevenLabs with `"on"`, and
Cartesia reads two phone numbers with every digit right. Those three lines still count as misses.

## ElevenLabs: the default gets 23 of 67

With default settings, Flash v2.5 got 23 of 67 lines right (95% interval 24–46%). A second voice got 21
(22–43%). Most of the misses are not near misses. The number is dropped, or it turns into some other sound.

"1.000 TL" came back as "bir dibin değil". "14.03.1988" came back as "on dört bin yüz sekiz". Some things the
default reads well: all five ordinals, `%15` and `14:45`. Written the other way round, `15%` failed.

A recogniser can be wrong, so I listened to 15 of the 44 misses, picked at random. In none of them did I hear
a reading I accept (0 of 15, 0–20%). Three said a number I could make out. One of them, "sıfır elli TL" for
`0,50 TL`, is a line the brackets count as right. Another was a plain control sentence: "1.250 kişi" came out
as "bir birki yüz elli kişi". The other 12 were too garbled to make out a number at all, two more controls
among them.

<!-- figure: tts-numbers-code -->

The setting is `apply_text_normalization`, and it takes `auto`, `on` or `off`. ElevenLabs' own docs disagree
about the default. The
[normalization guide](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices#text-normalization) says "Normalization is
enabled by default for all TTS models". The [models page](https://elevenlabs.io/docs/overview/models) says it is
"disabled for Flash v2.5 to maintain low latency", and that you can turn it on with this setting. My Turkish
lines fit the models page.

With `"on"`, the same voice got 64 of 67 (88–98%). The three it still missed are times
read with the zeros spoken, such as "sıfır dokuz sıfır sıfır" for 09:00. On the lines with a number, it got
59 of 62 (87–98%), against 18 of 62 by default (19–41%).

Turning it on costs little time. On lines with numbers, the first audio came 59 ms later over HTTP and 42 ms later over
the WebSocket. Those are medians, 50 and 40 pairs of requests, with `auto` at 202 and 326 ms. On lines without
numbers it added about 20 ms.

Both pages point to Multilingual v2 for reading numbers better. In Turkish it got 24 of 67
(25–48%), and v3 got 33 (38–61%). Neither got `language_code`: Multilingual v2 does not accept it, and I left
it out for v3. I only tried `"on"` with Flash, so I cannot say what it does for the other two.

## Google: a full stop after a number makes it an ordinal

In written Turkish, a dot after a number makes it an ordinal. "3. taksit" is "üçüncü taksit", the third
instalment. Google applies the same rule when the dot is the end of the sentence.

<!-- figure: tts-numbers-full-stop -->

So *"Your remaining debt is 1250."* is read as *"Your remaining debt is the 1250th."* To see how often this
happens, I wrote 20 sentences that end in an amount, a count or a code. Each went to four Google voices twice,
with and without the full stop, and the same two recognisers transcribed them. With the full stop, each heard 77
of 80 readings as ordinals (90–99%), and at least one of them heard an ordinal in all 80. Without it, neither
heard any (0–5%).

balbal-v2's three exceptions are one sentence, "Bu ayki ekstre tutarınız 3480.", which it wrote as "seksen iki".
Whisper wrote "sekseninci" for the same audio. Whisper's three are readings it wrote in digits. The 67 lines show the same thing. Every
Google voice ended "Kartınızın son dört hanesi 4821." with "yirmi birinci" (*twenty-first*).

This matters because an LLM ends its sentences with a full stop, and an amount is often the last thing in the
sentence. The same rule turns "saat 14.45'te" into "saat on dördüncü kırk beşte". With a colon, `14:45` is read
correctly. Google also drops the lira sign, so "₺250" and "49,90₺" come out as bare numbers.

It is the dot from [One dot, three bugs](../one-dot-three-bugs/index.html), at the other end of the pipeline.
There, a sentence splitter took the dot in "3." for the end of a sentence. Here, the end of a sentence gets read
as "3.".

I reported it to Google as [issue 599361209](https://issuetracker.google.com/issues/599361209). Google asked whether I
had tried Gemini-TTS or SSML, and closed the issue a week later because I had not answered. I had tried both on 22
December. On 31 December I ran the four voices again, and SSML and a newer Gemini model.

| 20 sentences ending in a full stop | Date | Heard as an ordinal: Whisper, balbal-v2 |
|---|---|---|
| The same four voices, plain text | 31 December | 76, 78 of 80 |
| Gemini 2.5 Flash TTS, three runs | 22 December | 60, 58 of 60 |
| Gemini 3.1 Flash TTS preview, three runs | 31 December | 41, 41 of 60 |
| SSML `say-as` with `cardinal`, three voices | 31 December | 0, 0 of 60 |

SSML fixes it, but you have to find each number that ends a sentence and tag it before you send the text. Google's
streaming call for Chirp 3 HD does not accept SSML. I sent Google these numbers as a new issue,
[601957615](https://issuetracker.google.com/issues/601957615).

Gemini 3.1 looks better in that table than it is. Only 5 of its 60 readings were right. In 11 it added a currency
that I had not written. "Hesabınızdaki bakiye 26310." (*Your account balance is 26310.*) ended in dollars, lira and
euros in three runs of the same request. "Hasar dosyanızdaki ödeme 18750." (*The payment on your claim is 18750.*)
gained a second "bin" (*thousand*) in two of three, and became 18755 in the other. Without the full stop it still
added a currency in 10 of 60.

<!-- figure: tts-numbers-currency -->

I reported the added currencies separately, as [issue 601696661](https://issuetracker.google.com/issues/601696661).

## Cartesia and Piper

Cartesia Sonic 3 got 47 of 67 (58–80%). It read some amounts digit by digit, so "2450.75 TL" became "iki dört
beş sıfır yedi beş". It said `15%` as "on beş yüzde", and it skipped a digit in a phone number.

Piper passes the text to espeak-ng and got 42 of 67 (51–73%). All 6 dates written with dots came out with
"nokta" (*point*) between the parts: "on dört nokta sıfır üç nokta…". The two dates written with a slash and a
dash were wrong as well. It dropped the ordinal in all 4 cases written with a dot, so "3. taksiti" became "üç
taksiti". And "09:00" came out as "dokuz sıfır sıfır".

## With a normalizer first

I put the three normalizers in front of the four Google voices and Piper, and turkce-normalize in front of
Cartesia. Every one of those runs scored 65 to 67. I did not put a normalizer in front of ElevenLabs.

| Lines right, of 67 | turkce-normalize | normalizer-tr | trnorm-js |
|---|---|---|---|
| Google Chirp 3 HD, Kore | 65 | 66 | 65 |
| Google Chirp 3 HD, Charon | 65 | 65 | 65 |
| Google WaveNet E | 67 | 66 | 65 |
| Google Standard A | 67 | 66 | 65 |
| Cartesia Sonic 3, Kerem | 67 | not run | not run |
| Piper, dfki-medium | 67 | 65 | 65 |

Most of the lines still missed are the normalizers' own mistakes. trnorm-js reads `2024-118734` with "ila"
(*to*), as if it were a range. It also reads the tracking number `7340 1129 58` as thousands. normalizer-tr reads
`2024-118734` as two large numbers with "tire" (*dash*) between them.

Some misses were the TTS's. Given "sıfır beş üç iki" followed by six "sıfır" and a "bir", Chirp 3 HD Kore was heard
saying seven zeros. Both Chirp 3 HD voices added a digit to a long run of single digits at least once.

I am not ranking the normalizers here. They are within two lines of each other, the lines are mine, and
turkce-normalize includes fixes I contributed for failures on these same lines.

## What to check

- **ElevenLabs:** set `apply_text_normalization` to `"on"`. It added 40 to 60 ms on lines with numbers. Still
  listen to your own numbers: 64 of 67 is not 67. Neither Pipecat nor LiveKit turns it on for you.
- **Google:** do not let a number sit right before a full stop. End the sentence with a word, or spell the
  number out before it reaches the TTS. Write times with a colon, and write "TL" or "lira" instead of "₺".
- **Google, Cartesia, Piper:** with a normalizer in front, each of them got 65 of 67 or better.

In Pipecat the setting is not sent unless you set it, and LiveKit's plugin sends `auto`. This turns it on:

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

I read this in both projects' code in December 2026. The scores above come from the ElevenLabs API called
directly, not through either framework.

## Limits

- 67 lines from banking and insurance, all written by me. One line is worth 1.5 points. There are no
  addresses, units, plates or names.
- The 67 lines ran once per voice, with no `seed`, so I do not know how far those scores move between runs.
  Two voices for ElevenLabs Flash, one for the other ElevenLabs models and for Cartesia, four for Google.
- The three Gemini runs repeat the same 20 sentences with one voice, Kore, so they are not 60 separate tests. I
  listened to 20 of the 120 Gemini 3.1 readings, shuffled and without labels, 10 of them with an added currency. In
  all 20 I heard the number and the currency that both recognisers wrote. I have not listened to the other 100.
- I measured latency on ten lines with one voice, from one machine on one evening, and only for ElevenLabs Flash.
  Your totals will differ with your network.
- "Right" means what two recognisers wrote down. Both score 67 of 67 on the spelled-out readings, but they can
  still mishear a line that is badly spoken. I listened to 15 random ElevenLabs misses, and to none of the misses
  from the other services.
- The 8 kHz phone band is harder than the 16 to 24 kHz the TTS produces. It is the same for every column.
- My scorer does not accept every correct reading. I added three by hand, listed above.
- Tested in December 2026. These services change their models without changing the model name.

## Reproduce

Scoring the saved transcripts needs only Python. Making new ones needs librosa, soundfile, requests,
python-dotenv, websockets, google-cloud-texttospeech, faster-whisper and balbal, plus piper-tts for the Piper
row, on Python 3.11 or 3.12. The Whisper step is set to run on a CUDA GPU.

```bash
python asr/synth_input.py --voice tr-TR-Standard-A --source raw --out audio/raw/google-standard-a
python asr/synth_api.py --engine elevenlabs:eleven_flash_v2_5:onwK4e9ZLuTAKqWW03F9 --source raw --out audio/raw/el-flash-v2-5-daniel
python asr/synth_api.py --engine elevenlabs:eleven_flash_v2_5:onwK4e9ZLuTAKqWW03F9 --source raw --el-normalization on --out audio/raw-norm-on/el-flash-v2-5-daniel
python asr/transcribe.py balbal --audio audio/raw/google-standard-a --out results/tts_input/asr/raw.google-standard-a__balbal-v2.json
python asr/transcribe.py whisper --model large-v3-turbo --audio audio/raw/google-standard-a --out results/tts_input/asr/raw.google-standard-a__whisper-large-v3-turbo.json
python asr/score_tts.py results/tts_input/asr
python asr/probe_period.py --voice tr-TR-Standard-A --out audio/period/google-standard-a
python asr/transcribe.py balbal --audio audio/period/google-standard-a --out results/tts_input/period/google-standard-a__balbal-v2.json
python asr/transcribe.py whisper --model large-v3-turbo --compute-type float32 --audio audio/period/google-standard-a --out results/tts_input/period/google-standard-a__whisper-large-v3-turbo.json
python asr/probe_period.py --score results/tts_input/period/*.json
python asr/probe_period_alt.py --engine ssml --voice tr-TR-Wavenet-E --out audio/period_alt/ssml-wavenet-e
python asr/probe_period_alt.py --engine gemini --model gemini-3.1-flash-tts-preview --runs 3 --out audio/period_alt/gemini-3.1-flash-tts-preview-kore
python asr/classify_period.py results/tts_input/period_2026-12-31/*.json
python asr/latency_elevenlabs.py --api http --out results/latency/elevenlabs-http.json   # and --api ws --rounds 8
```

Repository: [tr-tts-norm-bench](https://github.com/dorukdumlu/tr-tts-norm-bench), commit [`b38471f`](https://github.com/dorukdumlu/tr-tts-norm-bench/commit/b38471fa9c1cd7751910421c41d8dceb686a8afd). ElevenLabs
and Cartesia keys come from the environment or a dotenv file (`--keys`). Google uses Application Default
Credentials.
