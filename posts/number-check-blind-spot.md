---
title: My number check caught a small LLM's mistakes and missed most of its own fallback's
date: 2026-12-27
slug: number-check-blind-spot
status: published
part: Text to speech
went_in: 7719
came_out: yedi <i class="gp7" role="img" aria-label="missing word"></i> bir dokuz | one seven is missing
summary: I wrote a check that reads the numbers back out of a text meant for TTS and compares them with the source. It stopped almost every wrong reading by a small LLM. When it refuses a line, fixed rules read it instead, and it missed nearly every mistake those rules made.
description: A number check in front of TTS stopped 111 of 114 wrong readings by a small LLM and 4 of 57 by the rules it falls back to. Here is why.
related_prs:
blocked:
notes:
  - Every count is printed by score.py in the gist, from readings.tsv. Plan and label rules were written before any output was seen; Haiku was added after the first two results.
  - Rules, 57 wrong. 50 are an ordinal read as a plain number, 49 accepted (48 before a capital letter, one before a slash). 3 are a plain number read as an ordinal, one is the time 18.30 as a decimal.
  - 32 of the 114 wrong Qwen readings hold a digit. On the other 82 the check stopped 79 and Qwen objected to 63.
  - Labels by claude-opus-5-6, two runs, 894 of 900 the same. The six others were settled before the check's decisions on them were opened. No label was changed after that.
  - Two unsure labels, haiku on wiki-023 and rules on the chess line. If both were wrong, Haiku alone has 294 right, with check and rules 295.
  - Haiku on service-015, service-069, wiki-016 and wiki-134 also has a "?" note. If all six were wrong, Haiku alone has 291 right, with check and rules 294.
  - My 30 labels, 2026-12-27, 29 of 29 agree (Wilson 88 to 100%), one left blank.
  - Haiku is claude-haiku-5-5. Qwen is qwen2.5:7b-instruct, Q4_K_M, median 1.10 s per line. Intervals are Wilson 95%.
  - The dot rule in normalize() is the maintainer's (d9b3157, 0.1.0). The ordinal test in dogrula() is mine (d5e7fa8).
related:
  - tts-numbers
  - cartesia-turkish-prices
  - one-dot-three-bugs
---

I asked Claude Haiku 5.5 to write a line about policy 0001-4482-7719 in words, for a Turkish voice to read. It wrote
"Sıfır sıfır sıfır bir dört dört sekiz iki yedi bir dokuz". One seven is missing, and nothing in the sentence shows it.

<!-- figure: number-check-blind-spot-digits -->

I wrote a check for this kind of mistake. It reads the numbers back out of the words and compares them with the digits
in the source. It needs no reference reading and no second model. When it refuses a line, a rule-based reading can be
spoken instead.

I tried it on 300 lines of Turkish text. It stopped 111 of 114 wrong readings by a small language model. Then I ran it
on the rules it falls back to, and there it stopped 4 of 57.

Most of those 57 are one kind of mistake, an ordinal read as a plain number. Half of my lines were collected around
ordinals, so 57 is not a rate for normal text. On the 150 customer-service lines the rules made two mistakes,
and the check stopped one.

## The measurement

The customer-service lines are amounts, dates, codes and phone numbers. Claude Opus 5.6 wrote them for this test.
Almost all of the other 150 come from Turkish Wikipedia and Wikinews.

Three systems wrote the numbers out in words:

- Qwen 2.5 7B Instruct, 4-bit, run locally with Ollama at temperature 0.
- Claude Haiku 5.5, with the same instruction, in batches of 100 lines.
- The rules, `normalize()` from [turkce-normalize](https://github.com/seslen-tr/turkce-normalize) 0.1.18.

The check is `dogrula()`, which I wrote for the same package. The package and most of its rules are its maintainer's.

A reading is right when a listener would write down the same numbers, with ordinals as ordinals. Wording and suffix
slips do not count. If no number is wrong but some are still in digits, I count the reading as "digits left". Opus 5.6
labelled all 900 readings without seeing what the check had said.

| 300 lines written by | right | wrong number | digits left |
|---|---|---|---|
| Qwen 2.5 7B | 21 | 114 | 165 |
| Claude Haiku 5.5 | 295 | 3 | 2 |
| rules | 243 | 57 | 0 |

This is how many of each the check refused:

| refused by the check | right | wrong number | digits left |
|---|---|---|---|
| Qwen 2.5 7B | 2 of 21 | 111 of 114 | 165 of 165 |
| Claude Haiku 5.5 | 17 of 295 | 2 of 3 | 2 of 2 |
| rules | 6 of 243 | 4 of 57 | none |

Part of the Qwen result is easy. The check refuses any reading that still has a digit in it, and a one-line test would
do the same. That covers the 165, and 32 of the 114 wrong ones. On the other 82 the check stopped 79, with a 95%
interval of 90 to 99%.

Asking the model to check itself did worse. I gave Qwen each source line with its own reading and asked whether the
numbers matched. It objected to 63 of the same 82.

## The mistake it lets through

In Turkish, a dot after a number makes it an ordinal. "3. lig" (*"3rd league"*) is read "üçüncü lig". A dot also ends a
sentence, and the next sentence starts with a capital letter.

Names have capitals too. In "Türkiye 3. Lig takımı" (*"a team in Turkey's 3rd League"*) the right reading is still
"üçüncü". The rules take the dot for a possible full stop and say "üç", plain three. My check cannot tell which one is
meant either, so before a capital letter it accepts both. The package documents this, but I had not counted what it lets
through.

It let through 53 of the rules' 57 wrong readings:

| mistake | accepted |
|---|---|
| an ordinal read as a plain number, 48 before a capital letter and one before a slash | 49 |
| a plain number read as an ordinal, which the check never refuses | 3 |
| the time 18.30 read as a decimal, "eighteen point thirty" | 1 |

This is milder than a missing digit. The value is still 3, and the listener hears "three league". It is wrong all the
same, and Haiku makes it too. The one Haiku mistake that got through is "50. İngiliz filmi" (*"50th British film"*),
read as plain fifty.

## What would be spoken

When the check refuses a line, the caller hears the fallback, so I counted that too.

| what would be spoken | right | wrong number | digits left |
|---|---|---|---|
| Haiku alone | 295 | 3 | 2 |
| Haiku, or the rules when the check refuses | 296 | 4 | 0 |
| rules alone | 243 | 57 | 0 |

The check sent 21 Haiku lines to the rules. Four were bad readings, and all four came back right. The other 17 were
already right, and the rules got three of them wrong, each time an ordinal before a capital letter. So right lines went
from 295 to 296, and wrong numbers from three to four.

On the customer-service lines it did help. Haiku had two wrong numbers there: a postcode without its leading zero, and
the policy number above. With the check and the rules, all 150 were right.

With Qwen the check sent 278 of 300 lines to the rules. The totals are the same as for the rules alone, 243 right and 57
wrong. The model fixed one line, broke another, and took about a second per line on my GPU.

Most of the 17 right readings it refused are formats it does not know. Four have a short year said in full, such as
"2011-12" read as 2011, 2012. Two have euros and cents. Before I add them I need wrong examples of each, so that the
check does not start accepting mistakes.

## What to check in your own guard

**Count what it stops per source.** Over all three systems my check stopped 117 of 174 wrong readings. That average hides
111 of 114 for Qwen and 4 of 57 for the rules.

**Run it on your fallback.** Label the mistakes your fallback makes and count how many the guard stops. If the guard
accepts what the fallback gets wrong, a pass tells you nothing about the fallback.

**Count what would be spoken.** My check stopped two of Haiku's three wrong numbers, and one more wrong number would have
been spoken.

In my own check, the dot before a capital letter comes next. The rest of the sentence often settles it: Haiku got 49 of
the 50 lines right where the rules missed an ordinal. Version 0.1.19, released on 28 December 2026, already handles some
phrases, such as "5. Asliye Hukuk Mahkemesi" (*"5th Civil Court of First Instance"*).

## Limits

The rules' 57 is not a rate for normal text. 55 of them are in the half collected around ordinals, and many of those
lines share a template, such as footballers in the "2. Lig". I had also run an earlier version of the check on that half
while I wrote its ordinal test. The customer-service lines are new to the check and the rules.

One model did both labelling runs. It gave the same label to 894 of 900 readings, which shows that it is consistent, not
that it is correct. I labelled 30 readings myself without seeing its labels, 15 it had called right and 15 wrong. I left
one blank and agreed on the other 29.

The labels, the customer-service lines and the Haiku readings all come from Claude models, which may share mistakes. The
Haiku differences are only one or two lines, and a few labels there were unsure. One is the range "527-1204", which
Haiku read with no word between the two years, so it can also be heard as 527,204. If that counts as wrong, Haiku alone
has four wrong numbers too, the same as with the check and the rules. I added Haiku after I had seen the other two
results, because Qwen got so few lines right.

This is about text only. I made no audio.

## Reproduce

The lines, the readings, the labels and the scripts are in one
[gist](https://gist.github.com/dorukdumlu/05a95199e70a0eb60e0edfb1672a5b70). `score.py` runs the check again on all 900
readings and prints the counts:

```
pip install turkce-normalize==0.1.18
python score.py
```

To see the missed ordinal in two lines, where `True` means that the check accepts the reading:

```python
from turkce_normalize.dogrula import dogrula

dogrula("Türkiye 3. lig takımı.", "Türkiye üç lig takımı.")  # False
dogrula("Türkiye 3. Lig takımı.", "Türkiye üç Lig takımı.")  # True, and it should be "üçüncü"
```
