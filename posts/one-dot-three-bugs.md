---
title: One dot, three bugs: how a Turkish voice agent says "3."
date: 2026-12-04
slug: one-dot-three-bugs
status: published
part: The whole pipeline
went_in: 3. taksit | the third installment
came_out: <i class="x">üç</i> taksit | <i class="x">three</i> installments
summary: A Turkish ordinal is a number with a dot. Three parts of a voice agent pipeline misread it: the sentence splitter, the normalizer and the phonemizer. What broke, what I measured and fixed.
description: A Turkish ordinal is a number with a dot. A voice agent's sentence splitter, normalizer and phonemizer each misread it. What broke, what I measured and fixed.
no_limits: each bug says what its fix still gets wrong
no_repro: the last paragraph links the data, the scripts and the results
related:
  - tts-numbers
  - number-check-blind-spot
  - turkish-number-words
---

Give a Turkish voice agent this line: "Kartınızın 3. taksiti yarın ödenecek." In Turkish, "3. taksit" means *the
third installment*. The dot is the ordinal marker, the way "3rd" works in English. Depending on the stack, the agent
says "Kartınızın üç." ("Your card's three."), stops, and starts a new sentence: "taksiti yarın ödenecek." Or it
does not stop and says "üç taksit", *three installments*, which is a different amount of money.

The same dot was misread three times, by three different pieces of the pipeline. This post is about where each one
breaks, what I measured, what I sent upstream, and the parts I could not fix.

It is not only a Turkish problem. German, Danish, Norwegian, Finnish, Czech and Hungarian also write ordinals with a
dot ("am 3. Oktober"). If your agent speaks one of them, the same three places are worth checking.

**Corrected on 31 December 2026, after publishing.** This post first said that sentencex no longer ends a sentence
at a Turkish ordinal, which is true only before a lower-case word. It also left out the best result without rules on
the bank formats: Claude Opus 5.5, with 98 of 102.

## The pipeline

A streaming voice agent does roughly this with the text an LLM writes:

1. **Sentence splitter.** The LLM streams tokens. The framework cuts the stream into sentences and sends each one
    to TTS as soon as it is complete, so the first audio starts before the reply is finished.
2. **Text normalizer.** Digits become words: "3" becomes "üç" or "üçüncü".
3. **Phonemizer and TTS.** Words become sounds. Open-source voices such as Piper use espeak-ng for this step, and
    espeak-ng has its own number reader.

Each step sees "3." and has to decide what the dot means: the end of a sentence, a cardinal, or an ordinal. Each
of them got it wrong in its own way.

## Bug 1: the sentence splitter ends the sentence at the ordinal

Pipecat splits the stream with [sentencex](https://github.com/wikimedia/sentencex), Wikimedia's sentence segmenter.
Up to 1.0.36 it had no Turkish rules, so a dot after a number ended the sentence:

| `segment("tr", …)` | 1.0.34 | 1.0.37 |
|---|---|---|
| `Kartınızın 3. taksiti yarın ödenecek.` | `Kartınızın 3.` / `taksiti yarın ödenecek.` | one sentence |
| `Randevunuz Doç. Dr. Ayşe Kaya ile yarın.` | `Randevunuz Doç.` / `Dr. Ayşe Kaya ile yarın.` | one sentence |
| `Kartınız Bağdat Cad. No: 12 adresine gönderildi.` | `Kartınız Bağdat Cad.` / `No: 12 adresine gönderildi.` | one sentence |

A split sentence is not only a pause. TTS gets "Kartınızın 3." as a complete sentence that ends on a number, and
"taksiti yarın ödenecek." arrives as a separate one.

I added Turkish rules to sentencex ([#90](https://github.com/wikimedia/sentencex/pull/90)). An ordinal before a
lower-case word does not end a sentence, and neither does a list of abbreviations that come before a name, a street
or a number. Before a capital letter an ordinal is still cut: "3. Lig'e düştü" comes out as "3." and "Lig'e düştü".
A capital after a number can also start a new sentence. A second change makes codes such as `tr-TR` use the Turkish
rules ([#91](https://github.com/wikimedia/sentencex/pull/91)).

The library is written in Rust and ships to PyPI, npm, NuGet and crates.io, so one change reached every binding.
Then I bumped it in Pipecat ([#7154](https://github.com/pipecat-ai/pipecat/pull/7154), merged), with tests that fail
on the old version.

LiveKit Agents uses a different splitter, blingfire, and it has the same problem with abbreviations: "Bağdat Cad.
No: 12" becomes two sentences. My fix keeps a short, measured list of those abbreviations and costs 53 → 66 µs per
call on a 453-character reply ([livekit/agents#8932](https://github.com/livekit/agents/pull/8932), in review).

**What to check in your language:** run ten real sentences from your domain through your framework's splitter
and print the pieces. It takes five minutes.

```python
from sentencex import segment
for s in segment("tr", "Kartınızın 3. taksiti yarın ödenecek. Teşekkürler."):
    print(repr(s))
```

## Bug 2: the normalizer does not know it is an ordinal

If digits are turned into words before TTS, the normalizer has to know that "3." is an ordinal. A general number
library will not guess it: `num2words(3, lang="tr")` is "üç", and you only get "üçüncü" if you ask for
`to="ordinal"`. Something has to read the dot and the word after it.

I wrote a Turkish grammar for NVIDIA's rule-based normalizer, NeMo-text-processing
([#547](https://github.com/NVIDIA/NeMo-text-processing/pull/547), in review), which reads ordinals along with
money, dates and times. I also measured what happens without rules, on 102 sentences written for this test in the
formats a bank's voice agent produces. num2words reads 10 right. It writes a number as one word ("binikiyüzelli"),
and if you ignore the missing spaces it gets 31. Qwen 2.5 7B gets 17, Qwen 2.5 72B gets 43 and Claude Opus 5.5 gets
98. My grammar gets 85. All the numbers are in [tr-voice-eval](https://github.com/dorukdumlu/tr-voice-eval).

**What to check:** score your normalizer on the formats your own agent writes, not on a public benchmark. The
formats come from your templates and your backend, and there are fewer of them than you think.

## Bug 3: the phonemizer reads a cardinal

Say the text reaches espeak-ng with the digits still in it. espeak-ng reads "3. taksit" as "üç taksit". It already
has a switch for languages that write ordinals with a dot, `NUM_ORDINAL_DOT`, used by German and Hungarian; Turkish
did not set it.

[espeak-ng#2724](https://github.com/espeak-ng/espeak-ng/pull/2724) (in review) sets it for Turkish and adds the
ordinal word forms. To measure it I took every "number, dot, lower-case word" from 12,000 Turkish Wikipedia articles
and all of Turkish Wikinews: 6,154 occurrences.

- Of the 6,131 that are ordinals, the upstream build reads none as an ordinal; with the change, 6,129. The two
    left are "0.".
- The other 23 are not ordinals. They are page numbers and years at the end of a reference, followed by a
    lower-case word: "21–49. internet üzerinden", "1990. s. 110". Upstream read them right, as plain numbers. With the
    change they are read as ordinals.

That second point is not in my first description of the PR. I had counted every case as an ordinal. I found
the 23 a few days later, while looking at a different bug. I corrected the PR description and said so in a
comment, because a reviewer who finds a wrong number on their own stops trusting the others. For a voice agent the
23 do not matter: nobody asks it to read a bibliography. For a screen reader on Wikipedia they do.

### Before a capital letter it is harder

<!-- lint: allow bare-percent -- the share of a corpus whose size is given above -->
Lower case was the easy half. Before a capital letter, espeak-ng ends the sentence: "3. Lig" (*the third league*)
comes out as "üç." and a new sentence "Lig". That is 37% of all "number, dot, word" cases in the corpus: "2. Dünya
Savaşı", "9. Ordu", "1. Lig'e yükseldi".

The difficulty is that a capital after a number is often a real sentence end: "Yıl 2020. Sonra…" or "Academic Press,
2003. ISBN …". I wrote a rule: read an ordinal, unless the number looks like the end of a sentence or a reference.
That means a year from 1000 to 2099, a leading zero, the end of a range, or digits glued to the word before them.

I labelled two samples of 300 capitalised cases. The first is random. The second takes the 121 Wikinews cases that
were left and 179 random ones from Wikipedia. I wrote the rule against the first sample and kept the second aside:

| held-out sample | before | with the rule |
|---|---|---|
| ordinals (272) | 0 read as ordinals | 270 |
| not ordinals (19) | 19 read as plain numbers | 13 |

The other 9 cases in this sample can be read either way, so I did not score them. The rule broke 6 cases. I looked at
all 9 non-ordinals it got wrong across both samples. Five had a pattern I could use:

- a page number before `ISBN`, `ISSN`, `Bibcode`;
- a day before a month name, "27. Aralık 1912", German-style date writing that Turkish reads as "yirmi yedi Aralık".

espeak-ng already has a mechanism for this in Hungarian, where month names carry a flag in the dictionary. I gave
the Turkish month names and reference identifiers the same flag. Results:

- Both samples: the non-ordinals went from 16 to 18 of 19 and from 13 to 16 of 19.
- No ordinal was lost.
- On 3,714 of the 3,718 capitalised cases in the corpus, 17 readings changed, and every one of them was right.

The other four need to know what the text means: "ben de 44. Çocuk istemediğini söyledi" (an age, then a new
sentence), "28. Mehmet Çelebi" (part of a name), a volume number before a city, a film title. A phonemizer does not
have that information, and a rule written to catch them would break real ordinals. I left them.

### The bug the tests did not catch

My first version of that last fix looked up the next word with `TranslateWord()`, the function espeak-ng uses to
translate a word. All 34 test suites passed. Then I ran every capitalised case in the corpus through the old and
the new build and compared the phonemes. 377 readings had changed, where I expected about a dozen.

The change was a pause. `TranslateWord()` left state behind, and ordinals before a word with an apostrophe suffix
("3. Lig'e", "9. Ordu'nun") got a short break after the number. You would hear it as a hesitation, and no test looks for
that. A dictionary-only lookup fixed it, and the diff went down to the 17 intended changes.

That full-corpus diff is now the step I trust most. Tests check the cases I thought of. The diff checks the ones I
did not think of.

Here is what the three changes sound like. Each sentence is read by Piper's Turkish voice (`tr_TR-dfki-medium`),
once with espeak-ng as it ships and once with my branch, with noise off so that only the phonemes differ:

<!-- figure: one-dot-three-bugs-sounds -->

<p class="muted">Voice: Piper <code>tr_TR-dfki-medium</code>, trained on <a href="https://github.com/marytts/dfki-ot-data/">DFKI's Turkish recordings</a> (CC BY-NC-SA 4.0).</p>

## What I took from it

1. **Fix it where it is first misread.** The voice paused because a sentence splitter, two steps before TTS,
    decided the dot ended a sentence. Tuning the TTS would not have fixed it.
2. **Measure on text you did not write the rule against, and say what broke.** For each espeak-ng change
    above I say what it broke as well as what it fixed. The one time I did not count that, the number was wrong.
3. **Diff the whole corpus, not only the test cases.** It is a short script, and it found the bug the 34 test
    suites missed.

## Where each fix is

| layer | project | change | status |
|---|---|---|---|
| sentence splitter | sentencex | Turkish rules ([#90](https://github.com/wikimedia/sentencex/pull/90)), codes such as `tr-TR` ([#91](https://github.com/wikimedia/sentencex/pull/91)) | merged, released in 1.0.37 |
| sentence splitter | Pipecat | sentencex 1.0.37 ([#7154](https://github.com/pipecat-ai/pipecat/pull/7154)) | merged |
| sentence splitter | LiveKit Agents | abbreviations for blingfire ([#8932](https://github.com/livekit/agents/pull/8932)) | in review |
| normalizer | NeMo-text-processing | Turkish grammar ([#547](https://github.com/NVIDIA/NeMo-text-processing/pull/547)) | in review |
| phonemizer | espeak-ng | ordinals before a lower-case word ([#2724](https://github.com/espeak-ng/espeak-ng/pull/2724)) | in review |
| phonemizer | espeak-ng | ordinals before a capital, month and reference exceptions | [branch](https://github.com/dorukdumlu/espeak-ng/tree/tr-ordinal-capital), to be sent after #2724 |

For bugs 2 and 3, the data, the scoring scripts and the results are in
[tr-voice-eval](https://github.com/dorukdumlu/tr-voice-eval), except the month and reference fix and the script that
compares the whole corpus. The final numbers for that fix are in its
[commit message](https://github.com/dorukdumlu/espeak-ng/commit/aa91f966a8b5d94612707a9160249f6ffdb75751).
If you build voice agents in a language that writes ordinals with a dot, I would like to know what your pipeline does
with "3.".
