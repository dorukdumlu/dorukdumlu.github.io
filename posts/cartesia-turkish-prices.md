---
title: Cartesia read a two-decimal Turkish price like a price once in 14 tries
date: 2026-12-21
slug: cartesia-turkish-prices
status: published
summary: Cartesia sonic-3 read Turkish prices with two decimals the way a Turkish speaker would in 1 of 14 syntheses, and "249,90" in none of 8. Spelled out as "249 lira 90 kuruş" or in words, the price was read right in 4 of 4. The word timestamps I had set out to check were within a few tens of milliseconds of two reference models.
description: Cartesia sonic-3 read two-decimal Turkish prices right in 1 of 14 tries, spelled-out prices in 4 of 4. Its word timestamps are close to two reference models.
related_prs:
  - livekit/agents#6735
  - livekit/agents#9088
blocked:
notes:
  - Timing numbers: tr-tts-norm-bench cartesia/out/report.md (MMS, 189 of 201 words, default mode) and cartesia/out/second_ref.md (Whisper, 174 matched), run 2026-12-08. Doruk tried the blind edge clips and could not judge them by ear, so timing has no human check.
  - LiveKit matching: livekit_alignment() in measure.py, copied from livekit-plugins-cartesia 1.9.1 tts.py _recv_task, livekit/agents main a363a4e7e. Glued words: lk_repro.py, run by Doruk 2026-12-08, 3 of 4 changed sentences glued; the English sentences used a different voice (f786b574).
  - Price readings: cartesia/money_listen.csv, from Doruk listening on 2026-12-08. The two s20 readings ("Siparişinizin tutarı 249,90 lira.", one default, one normalized mode) from findings.md in the drafts repo.
  - 1 of 14 counts 14 syntheses of 7 texts; repeats are often identical, so they are not independent. Wilson 1.3–31.5% is given with that caveat.
  - chenghao-mou's test is a comment on livekit/agents#6735 (214 pairs, 210 returned audio, all 210 with timestamps). The warning text is in the PR body.
  - livekit/agents#9088 was open with no maintainer reply on 2026-12-21. The post only mentions it as open; it is not about it.
  - Fact check by a separate review pass on 2026-12-21; its fixes are applied (title, intro sentence, end-edge timing, 210 of 214, warning wording, controls, independence of repeats).
  - Overlap with tts-numbers: that post ran a different voice (Kerem) on the 67 bank lines and gives Cartesia one paragraph. This one is about the timestamps and two-decimal prices, and links to it.
related:
  - tts-numbers
  - number-check-blind-spot
  - one-dot-three-bugs
---

Send Cartesia's sonic-3 this line: "Siparişinizin tutarı 249,90 lira." (*"Your order total is 249.90 lira."*)
Once it said "iki yüz kırk dokuz virgül dokuz lira", two hundred forty-nine point nine. Another time it said
"iki yüz kırk", paused, and then said "dokuz virgül dokuz". On a phone line that can be heard as 240 and 9.9.

A Turkish speaker would read the price as "iki yüz kırk dokuz lira doksan kuruş", or "… virgül doksan".

<!-- lint: allow long-sentence -- markup for a figure, not prose -->
<div class="listen fig" data-listen>
<div class="row"><button type="button" data-src="/assets/audio/cartesia-prices/249-90-virgul.wav" aria-pressed="false">▶ First reading</button><dl><dt>sent</dt><dd>Siparişinizin tutarı 249,90 lira.</dd><dt>heard</dt><dd class="yes">… iki yüz kırk dokuz virgül dokuz lira</dd></dl></div>
<div class="row"><button type="button" data-src="/assets/audio/cartesia-prices/249-90-pause.wav" aria-pressed="false">▶ Second reading</button><dl><dt>sent</dt><dd>Siparişinizin tutarı 249,90 lira.</dd><dt>heard</dt><dd class="yes">… iki yüz kırk, dokuz virgül dokuz …</dd></dl></div>
<div class="row"><button type="button" data-src="/assets/audio/cartesia-prices/249-lira-90-kurus.wav" aria-pressed="false">▶ Spelled out</button><dl><dt>sent</dt><dd>Toplam tutar 249 lira 90 kuruş.</dd><dt>heard</dt><dd>… iki yüz kırk dokuz lira doksan kuruş</dd></dl></div>
</div>

I found this while checking something else, Cartesia's Turkish word timestamps. The timestamps were close to two
reference models. The prices were the problem.

## Prices

The 249,90 line was one sentence, so I wrote 12 price and decimal lines and synthesized each twice in the
default mode. I listened to all 24 and wrote down what I heard. "Read right" means the way I would expect a
Turkish speaker to read it to a caller.

| written | read right | what I heard instead |
|---|---|---|
| 249,90 lira, ₺249,90, 249,90 TL, 12,50 TL, 1.250,75 lira, 0,99 lira | 1 of 12 | "virgül dokuz", "virgül beş", "yedi beş", "dokuz dokuz"; "lira" moved before the number for ₺; "TL" read as "T" or not read |
| 249.90 lira (dot) | 0 of 2 | "iki dört dokuz, dokuz sıfır" |
| 3,5 kilo and %3,5 | 4 of 4 | |
| 249 lira 90 kuruş | 2 of 2 | |
| 249 lira | 2 of 2 | |
| the amount in words | 2 of 2 | |

The one right reading was "12,50 TL". Every reading of 249,90 was wrong, 8 of 8 counting the two
above. Over all 14 syntheses of two-decimal prices, 1 was read right. They come from 7 different texts,
and the two tries of the same text often came out identical. This is a clear pattern on a small sample,
not a measured rate.

Most of these readings keep the value, since 249,9 and 249,90 are the same number. They are still wrong for an
agent reading out a bill, and "sıfır, dokuz dokuz lira" is hard to follow on a phone. In a
[later test with 67 bank lines](../tts-numbers/index.html) and another Cartesia voice, the recognisers heard
"2450.75 TL", written with a dot, read digit by digit, like 249.90 here.

## What to send instead

Spell the price out before it reaches the TTS: "249 lira 90 kuruş", or the whole amount in words. Both were
read right in 2 of 2 tries. "3,5", as kilos and as a percentage, was read right in 4 of 4.

If your agent reads Turkish prices through Cartesia, listen to five of them before you ship.

## Word timestamps are within tens of milliseconds of two reference models

This is what I had set out to measure. My LiveKit pull request
[livekit/agents#6735](https://github.com/livekit/agents/pull/6735) removed a warning that said Cartesia word
timestamps only work in English, German, Spanish and French, unless you use a preview model. In the PR thread,
chenghao-mou tested 214 model and language pairs: all 210 that returned audio also returned word timestamps.
That shows timestamps arrive. It does not show they are right, so I measured that next.

I wrote 40 Turkish sentences, most of them chosen to be hard: long suffixed words, apostrophes on names,
dotted and dotless i, numbers, abbreviations and questions. A few plain and short ones are there as
controls. I synthesized each with sonic-3 and timed its words in the audio two ways. One is torchaudio's MMS
forced aligner, given Cartesia's returned words as the transcript. The other is the word timestamps Whisper
large-v3-turbo produces, from a different model family.

I left out words with digits, because "14:30'da" is spoken as several words. In the default mode that left
189 of the 201 returned words for MMS, and 174 that Whisper also heard the same way.

| pair, 174 words | start: median | start: p90 | end: median | end: p90 |
|---|---|---|---|---|
| Cartesia vs MMS | 24 ms | 65 ms | 36 ms | 97 ms |
| Cartesia vs Whisper | 50 ms | 221 ms | 53 ms | 142 ms |
| MMS vs Whisper | 75 ms | 232 ms | 25 ms | 87 ms |

At word starts, Cartesia is closer to each reference than the references are to each other. Most of that 75 ms
gap is Whisper putting starts 80 to 110 ms earlier than the other two, on average. At word ends the references
agree better, and Cartesia sits 10 to 30 ms outside their gap: 36 and 53 ms against 25 ms at the median.

So Cartesia's Turkish timestamps are within a few tens of milliseconds of two models. I cannot say which of
the three is closest to the real boundary.

LiveKit uses these timestamps to work out how much of the agent's reply the user heard before they cut in.
An error of a few tens of milliseconds is much shorter than a word. It moves that cut only when the user
interrupts right at a word boundary.

## Normalized timestamps break LiveKit's word matching on numbers

The LiveKit plugin matches each word Cartesia returns against the text it sent, with `sent.find(word)`. At the
first word it cannot find, it stops matching for the rest of that segment.

By default Cartesia returns the words as they were written, and all 40 sentences matched to the end. With
`use_normalized_timestamps=True` it returns the spoken form instead: "on dört otuz'da" for "14:30'da",
"doktor" for "Dr.". Matching then broke in 9 of 40 sentences, and every one of the 9 had a number or an
abbreviation.

The user can see the result. Running the real plugin on 5 sentences, the word before the first unmatched one
lost its space in 3 of the 4 that changed. The agent transcript read "Toplantıon dört otuz'da başlayacak…". It
happens in English too: "Your total istwo hundred and forty nine dollars…". The option is off by default, and
I have a fix open as [livekit/agents#9088](https://github.com/livekit/agents/pull/9088).

## Limits

- One model (sonic-3), one voice (`fa7bfcdc-603c-4bf1-a600-a371400d2f8c`), API version 2025-04-16,
  synthesized on 2026-12-08. The English glued-word examples used another voice. Other voices or a later
  model may read prices differently.
- I listened to the prices myself. One listener, and I knew what each line should say.
- The timing references are two models, not a person. I tried to judge word edges by ear from short clips
  and could not. The numbers say how close Cartesia is to those models, not to the real boundary.
- 40 timing sentences and 12 price lines, written by me, most chosen to be hard. They say nothing about how
  often a real agent's replies hit one of these cases.
- The 9 of 40 comes from a copy of the plugin's matching code, run on the saved timestamps. The glued words
  come from the real plugin, on 5 sentences.

## Reproduce

```bash
cd cartesia
python measure.py report   # rebuilds the timing tables from the saved files, no key or audio needed

# the full run: the scripts skip a sentence that has a saved .json, so remove those first
rm out/default/*.json out/normalized/*.json out-money/*.json
pip install torch torchaudio numpy aiohttp faster-whisper
python measure.py synth --voice fa7bfcdc-603c-4bf1-a600-a371400d2f8c
python measure.py align
python measure.py report
python second_ref.py
python money.py
python lk_repro.py   # needs livekit-agents and livekit-plugins-cartesia from livekit/agents main
```

Repository: [tr-tts-norm-bench](https://github.com/dorukdumlu/tr-tts-norm-bench), folder `cartesia/`, commit
[`e5b1ee3`](https://github.com/dorukdumlu/tr-tts-norm-bench/commit/e5b1ee3f1b559a427c178f738d23799a539633d9). It needs `CARTESIA_API_KEY` in the environment. The timestamps Cartesia returned and the reports are in
`cartesia/out/` and `cartesia/out-money/`, and what I heard is in `cartesia/money_listen.csv`. Apart from the
three clips above, the audio is not published.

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
