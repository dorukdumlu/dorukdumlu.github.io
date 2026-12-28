---
title: ElevenLabs Flash read 23 of 67 Turkish banking lines right. With one setting, 64
date: 2026-12-21
slug: tts-numbers
status: published
summary: I sent the lines a Turkish bank's voice agent would say, digits included, to ElevenLabs, Google, Cartesia and Piper. ElevenLabs Flash v2.5 got most of them wrong by default, and one setting fixes nearly all of those. Google has another problem: it reads a number before a full stop as an ordinal.
description: ElevenLabs Flash v2.5 read the numbers in 23 of 67 Turkish banking lines right by default, 64 with one setting. Google reads "1250." as "1250th".
related_prs:
stats:
  - 23 | of 67 lines with the numbers right, ElevenLabs Flash v2.5 with default settings
  - 64 | of 67 with apply_text_normalization set to "on"
  - 77 | of 80 readings ending in a number and a full stop heard as an ordinal, four Google voices
  - 65–67 | of 67 for Google and Piper with any of three normalizers in front
blocked:
notes:
  - 67-line table: tr-tts-norm-bench asr/score_tts.py results/tts_input/asr (pivot table at the end of its output), run 2026-12-21. Brackets are its lenient column.
  - Hand-accepted as right, not by the scorer: Google's IBAN and 2024-118734 in pairs of digits (id-02, id-03, each Google voice); ElevenLabs "on" IBAN grouped as thousands (id-02). Values checked digit by digit.
  - Period rate: asr/probe_period.py --score results/tts_input/period/*.json, balbal-v2 and Whisper large-v3-turbo, 77 of 80 each, 80 of 80 by either, 74 by both. dot-02 ("3480."): balbal "seksen iki" on 3 voices, Whisper "sekseninci" on all 4.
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
amounts and ordinals. A few are controls, with a plain number in a plain sentence. Each line comes with the
readings I accept.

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
`2024-118734` in pairs of digits, and ElevenLabs with `"on"` reads the IBAN in groups of three. I checked them
digit by digit, and the values are correct. That is 2 lines on each Google row and 1 on ElevenLabs `"on"`.

## ElevenLabs: the default gets 23 of 67

With default settings, Flash v2.5 got 23 of 67 lines right (95% interval 24–46%). A second voice got 21
(22–43%). Most of the misses are not near misses. The number is dropped, or it turns into some other sound.

"1.000 TL" came back as "bir dibin değil". "14.03.1988" came back as "on dört bin yüz sekiz". Some things the
default reads well: all five ordinals, `%15` and `14:45`. Written the other way round, `15%` failed.

A recogniser can be wrong, so I listened to 15 of the 44 misses, picked at random. In none of them did I hear
the right number (0 of 15, 0–20%). Three said a wrong number. One was a plain control sentence: "1.250 kişi" came out as "bir birki yüz elli
kişi". The other 12 were too garbled to make out a number at all, two more controls among them.

<!-- lint: allow long-sentence -- markup for a figure, not prose -->
<div class="listen fig" data-listen>
<div class="row"><button type="button" data-src="/assets/audio/tts-numbers/el-0718-default.wav" aria-pressed="false">▶ Default</button><dl><dt>sent</dt><dd>Doğrulama kodunuz 0718.</dd><dt>heard</dt><dd class="yes">Doğrulama kodunuz sinks.</dd></dl></div>
<div class="row"><button type="button" data-src="/assets/audio/tts-numbers/el-0718-on.wav" aria-pressed="false">▶ Normalization on</button><dl><dt>sent</dt><dd>Doğrulama kodunuz 0718.</dd><dt>heard</dt><dd>Doğrulama kodunuz sıfır yedi bir sekiz.</dd></dl></div>
</div>

The setting is `apply_text_normalization`, and it takes `auto`, `on` or `off`. ElevenLabs' own docs disagree
about the default. The
[normalization guide](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices#text-normalization) says "Normalization is
enabled by default for all TTS models". The [models page](https://elevenlabs.io/docs/overview/models) says it is
"disabled for Flash v2.5 to maintain low latency", and that you can turn it on with this setting. My Turkish
lines fit the models page.

With `"on"`, the same voice got 64 of 67 (88–98%). The three it still missed are times
read with the zeros spoken, such as "sıfır dokuz sıfır sıfır" for 09:00.

Turning it on costs little time. On lines with numbers, the first audio came 59 ms later over HTTP and 42 ms later over
the WebSocket. Those are medians, 50 and 40 pairs of requests, with `auto` at 202 and 326 ms. On lines without
numbers it added about 20 ms.

Both pages point to Multilingual v2 for reading numbers better. In Turkish it got 24 of 67
(25–48%), and v3 got 33 (38–61%). Neither got `language_code`: Multilingual v2 does not accept it, and I left
it out for v3. I only tried `"on"` with Flash, so I cannot say what it does for the other two.

## Google: a full stop after a number makes it an ordinal

In written Turkish, a dot after a number makes it an ordinal. "3. taksit" is "üçüncü taksit", the third
instalment. Google applies the same rule when the dot is the end of the sentence.

<!-- lint: allow long-sentence -- markup for a figure, not prose -->
<div class="listen fig" data-listen>
<div class="row"><button type="button" data-src="/assets/audio/tts-numbers/google-1250-dot.wav" aria-pressed="false">▶ With the full stop</button><dl><dt>sent</dt><dd>Kalan borcunuz 1250.</dd><dt>heard</dt><dd class="yes">Kalan borcunuz bin iki yüz ellinci.</dd></dl></div>
<div class="row"><button type="button" data-src="/assets/audio/tts-numbers/google-1250-nodot.wav" aria-pressed="false">▶ Without it</button><dl><dt>sent</dt><dd>Kalan borcunuz 1250</dd><dt>heard</dt><dd>Kalan borcunuz bin iki yüz elli.</dd></dl></div>
</div>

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

I reported it to Google as [issue 599361209](https://issuetracker.google.com/issues/599361209).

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
- One run per line, with no `seed`. I did not repeat any run, so I do not know how far the scores move between
  runs. Two voices for ElevenLabs Flash, one for the other ElevenLabs models and for Cartesia, four for Google.
- I measured latency on ten lines with one voice, from one machine on one evening, and only for ElevenLabs Flash.
  Your totals will differ with your network.
- "Right" means what two recognisers wrote down. Both score 67 of 67 on the spelled-out readings, but they can
  still mishear a line that is badly spoken. I listened to 15 random ElevenLabs misses, and to none of the misses
  from the other services.
- The 8 kHz phone band is harder than the 16 or 24 kHz the TTS produces. It is the same for every column.
- My scorer does not accept every correct reading. I added three by hand, listed above.
- Tested in December 2026. These services change their models without changing the model name.

## Reproduce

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
python asr/latency_elevenlabs.py --api http --out results/latency/elevenlabs-http.json   # and --api ws --rounds 8
```

Repository: [tr-tts-norm-bench](https://github.com/dorukdumlu/tr-tts-norm-bench), commit [`93eaa31`](https://github.com/dorukdumlu/tr-tts-norm-bench/commit/93eaa31c2cbdef676aa778167fe297d8f6f258da). ElevenLabs
and Cartesia keys come from the environment or a dotenv file (`--keys`). Google uses Application Default
Credentials.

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
