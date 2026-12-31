---
title: "Onu" is not 10: Turkish number words that are not numbers
date: 2026-12-14
slug: turkish-number-words
status: published
part: Speech to text
went_in: [person] onu | that one
came_out: [wrong] 10 | ten
summary: In Common Voice's Turkish sentences, a third of the words that a number grammar could read as 10 or more are not numbers. Almost all of them are "on" or "yüz" with a suffix, such as "onu", "onun", "ona", "yüzden" and "yüzünden". Without rules for them, a Turkish inverse text normalizer changes what the speaker said; with them, it leaves clock times such as "saat onda", at ten o'clock, in words.
description: In Common Voice Turkish, a third of the words a number grammar reads as 10 or more are not numbers. Almost all are "on" or "yüz" with a suffix, such as "onu".
related_prs:
blocked:
related:
  - same-words-two-numbers
  - short-answers-stt
  - one-dot-three-bugs
---

A voice agent hears "onu da kapatmak istiyorum" (*I want to close that one too*). Some recognisers write
numbers in words: models trained on spoken-form transcripts, which is common for CTC and transducer
models. The step after them, inverse text normalization, turns those words into digits. If
that step reads "onu" as "on" (*ten*) with a suffix, the customer just asked to close 10. Whisper and
most large cloud APIs write digits themselves, so this post is about the first kind of stack.

**Corrected on 31 December 2026, after publishing.** The summary first said that "onu", "onun", "ona" and
"yüzünden" were almost all of the words that are not numbers, but they are about 6,500 of 11,100. The Limits also
said that the rules were written from the held-out set, but only one fix came from it, after I had measured.

An LLM reading the transcript understands "on beş bin" as well as "15000". Digits still matter for the
code around it: slot values that are checked without a model, logs and analytics, captions. And the two
mistakes an inverse normalizer can make do not cost the same. A number left in words is still read
correctly by the LLM. A word turned into a number changes what the customer said. Every rule below trades
the first mistake for fewer of the second.

I am writing a Turkish inverse normalization grammar, built by inverting the Turkish number grammar in
NVIDIA/NeMo-text-processing#547. Inverting it is the easy part. The hard part is that many Turkish words
look like number words and are not. Before choosing rules I wanted to know how often that happens.

## How often a number word is not a number

Common Voice publishes the Turkish sentences that its volunteers read aloud. Digits are not allowed in
them, so every number is written in words. I used the three files in the Common Voice repository: 401,351
lines, most of them from Wikipedia.

I counted every token that the inverted grammar could read as a number of 10 or more. These are the bare
words ("on", "yirmi", "yüz", "bin", "milyon"), and the same words with any suffix the grammar accepts
("onu", "yüzünden", "binden"). There are 33,098 such tokens.

Numbers below ten are left out. NeMo keeps them as words when they stand alone in English, German,
Spanish, French, Portuguese and Russian too (English keeps 0 to 12). In Turkish they also hold the worst
homographs: "bir" (*one*, and the article *a*), "altı" (*six*, and *under*), "yedi" (*seven*, and *ate*).
Inside a longer number ("yirmi altı") the grammar still reads them, and I did not measure that case here.

I drew a fixed random sample of 440 of the 33,098, 20 to 40 from each word. An AI assistant drafted
the label for each one in its sentence (see [Limits](#limits)):

| word | tokens | not a number, in the sample | 95% interval |
|---|---|---|---|
| "on" | 10,490 | 0 of 30 | 0–11% |
| "on" with a suffix ("onu", "onun", "ona") | 8,443 | 29 of 30 | 83–99% |
| "yirmi" | 4,496 | 0 of 20 | 0–16% |
| "yüz" with a suffix ("yüzünden", "bu yüzden", "yüzü") | 2,624 | 28 of 30 | 79–98% |
| "yüz" | 1,202 | 3 of 30 | 3–26% |
| "bin" | 933 | 9 of 30 | 17–48% |
| "bin" with a suffix ("binden", "biner", "bindi") | 214 | 8 of 30 | 14–44% |
| the other tens, "milyon", "milyar", bare or with a suffix | 4,696 | 1 of 240 | |

Weighting each word by its count, about 11,100 of the 33,098 tokens are not numbers: 34%, with a 95%
interval of 31% to 37%.

That third is mostly one word. "On" with a suffix is the pronoun "o" ("onu", "onun", "ona", "onlar") and
makes up about 8,200 of the 11,100. "Yüz" with a suffix, the face or the postposition "yüzünden" (*because of*),
makes up most of the rest. "Bin" is the verb *to get on* ("otobüse bindi") and, in Wikipedia, the Arabic
patronym ("Abdullah bin Mesud"). The tens are safe: 0 of 20 for each of "yirmi" to "doksan".

22 of the 440 are numbers that Turkish writes in words. They are names ("On Dört Madde", "Otuzlar"), a
proverb ("yetmiş kazaya uğrar"), "binde üç" (*three per thousand*), "onluk sistem" (*decimal system*) and
vague amounts ("birkaç bin", "yarım milyar").
Writing them in digits keeps the value but not the way anyone writes them.

## Rules, and what they cost

The grammar has one rule for each of the large groups above:

- "on" with a suffix is never the last word of a number: "otuz bin onu" is 30000 and "onu", not 30010;
- "yüz" with a suffix is a word after "bin" or "milyon", and "yüzde" and "binde" are always words;
- "yüz" and "bin" on their own are words, bare or with a suffix;
- a short list of inflected forms that are usually other words: "birim" (*unit*), "birlikte"
  (*together*), "yedim" (*I ate*).

I ran the grammar on the 440 sampled sentences, lower-cased and without punctuation, as a recogniser
gives them. I also ran the same grammar with these rules removed, which is what inverting the number
grammar gives you:

| label | sampled | turned into digits, no rules | turned into digits, with rules |
|---|---|---|---|
| not a number | 78 | 78 | 1 |
| number written in words | 22 | 18 | 8 |
| number | 340 | 319 | 303 |

Without the rules, all 78 non-numbers became digits: "otobüse beyaz bir erkek 1000'di", "Abdullah 1000
Mesud", "10'u tanımıyorsunuz". The rules remove 77 of those 78 and cost 16 numbers, 319 against 303.

With the rules, the one word it got wrong is "sağ ellidir" (*is right-handed*), read as `50'dir`. The 8
are names, the proverb and "altmışlık sayılar" (*sexagesimal numbers*).

With the rules, 319 of the 440 sentences came out with a digit somewhere. That is 7 more than the tokens in the
last column, because the other numbers in a sentence count here too.

I read those digits back into words with the Turkish number grammar. All 319 matched the input
apart from apostrophes. This shows that no number was read with the wrong value. One number was converted only
in part, which this check cannot see: "kırk sekiz virgül elli dördünü" (48.54) became "kırk sekiz virgül
54'ünü". The check also cannot show that a word should not have been a number: `50'dir` reads back as
"ellidir". The labels are the only check for that.

The 37 numbers it left as words have three causes:

- 16 are ordinals and decimals ("on dokuzuncu yüzyıl", "dört virgül altı milyar"), which this grammar
  does not read yet;
- 12 are "yüz" on its own: "yüz metre", "yüz kopya", and one with a suffix, "yüzün üzerinde" (*over a
  hundred*). Bare "yüz" on its own was a face in only 3 of 17 sampled sentences, so this rule is wrong more
  often than it is right;
- 9 are ranges ("yirmi otuz adım"), "bin" alone ("bin sterlin"), other runs of number words ("on iki bin
  milyar") and "yüzde" (*percent*), which this grammar does not read yet.

On a separate held-out set, 185 checked Wikipedia and Wikinews sentences, the same grammar gave the right
value for 233 of 239 whole numbers of 10 or more. 4 of the 6 it missed were bare "yüz". Ordinals, decimals
and clock times are not in that count.

## What Wikipedia does not contain

The rule for "on" was measured on encyclopedia text, and encyclopedia text has almost no clock times.
"Saat" followed by "on" in any form occurs 5 times in the 401,351 lines. A voice agent that books
appointments will hear it, and there "onda" and "ona" are 10:

| input | output |
|---|---|
| saat onda gelebilir misiniz | saat onda gelebilir misiniz |
| yarın saat ona kadar açığız | yarın saat ona kadar açığız |
| saat onu çeyrek geçe arayın | saat onu çeyrek geçe arayın |
| saat on birde görüşelim | saat 11'de görüşelim |
| onu da kapatmak istiyorum | onu da kapatmak istiyorum |

I wrote these sentences to show the behaviour; they are not a sample. Each miss is the cheap kind of
mistake, but I expect a booking agent to meet it often. I did not measure how often. "Saat" before the number is the context a rule
can use. "Ondan sonra arayın" (*call after that*, or *call after ten*) has no such context, and I would
leave it as words.

## What I would do now

Read "on" with a suffix as 10 after "saat". Read bare "yüz" as 100 when a counted noun or a unit follows
it ("metre", "kişi", "kopya"). In this sample the 3 faces were in phrases such a rule does not match:
"yüz kasları" (*facial muscles*), "dış yüz" (*outer face*), "eğimli yüz şeklinde". Both rules come from
this sample, so they need a new sample drawn after they are written.

If you convert Turkish recogniser output to digits, count how often your converter touches "onu", "ona",
"onun" and "yüzünden". In this sample they occurred 7, 5, 12 and 12 times, and none of them was a number.

## Limits

- Common Voice sentences are written text, mostly Wikipedia, read aloud. Call speech has more pronouns,
  more clock times and fewer patronyms. I did not measure call speech.
- 440 labels. The per-word intervals are wide for the rare words, and the 1 of 240 for the other tens is a
  count, not a rate. The interval for the weighted share draws each word's share from its Jeffreys
  posterior and weights it by the word's count.
- The labels were drafted with an AI assistant. A second labelling, by a different model that saw only
  the token and its sentence, agreed on 432 of 440 (Cohen's kappa 0.95). Five labels were changed after
  that comparison, so the published files agree on 437. Only 1 of the 8 differences moved a token between
  number and not a number: "yüzde altılık" (*six percent*), now a number. I then checked the 8 differences,
  the 9 rows the second labeller marked as unsure and 20 random rows where both agreed, and changed none.
  The other 403 rows rest on the two labellings agreeing.
- The grammar was run on the same 440 sentences that were labelled. Its rules were written before I drew
  this sample, from four rounds of adversarial test sentences. After the first run on the held-out set above I
  added one fix, for decimals with a suffix ("bir virgül otuz beş milyarlık"). The 233 of 239 is the same with it.
- "Turned into digits" is decided by whether the token is still in the output. I read all 46 cases where
  that disagreed with the label; the list is in the repository.
- Clock times are shown with five sentences I wrote, not measured.

## Reproduce

The sample, both labellings, the grammar outputs and the scripts are in
[tr-voice-eval](https://github.com/dorukdumlu/tr-voice-eval/tree/43367e0/data/number-words), commit `43367e0`,
under `data/number-words`; its README lists the commands. The grammar is branch
[`tr-itn`](https://github.com/dorukdumlu/NeMo-text-processing/tree/tr-itn) of my NeMo-text-processing fork, commit
`831d9d42`. The Common Voice files are not copied; download them at the commit given in the README.
