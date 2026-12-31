---
title: Every word was right and the number was still wrong
date: 2026-12-27
slug: same-words-two-numbers
status: published
part: Speech to text
went_in: [person] yedi yüz yirmi dört yüz elli üç
came_out: [en] 720 453 or 724 153 | both are possible
summary: The same Turkish words can be 720 453 or 724 153, and a small language model usually picks one without asking. A short function returns both. The agent reads one back digit by digit, and the other one if the caller says no.
description: The same Turkish words can be two different customer numbers, and French, Italian and Korean have it too. How often it happens on phone calls, a function that returns both numbers, and how to read them back.
related_prs:
blocked:
notes:
  - Rewritten on 2026-12-27 after a review. The function in the version before found nothing in 92 of 161 whole turns.
  - Opening turn AJ_RSzXJdyPummU_U035, scenario bank_dispute. "Yedi yüz yirmi" alone is U033. The set has no agent text.
  - 20, 17 calls, 5 and the digits, 94 of 106, in out/two_readings.txt and out/readings.txt. The one other reading is Soniox, "500'ü 372", AJ_4e83UNgEXCZy_U028.
  - 144,000 of 810,000, the table of 161 turns, 6 of 13, the 1,597 turns, 72,000 pairs, 0530, 9 turns with a mobile number and the test sentences in out/numbers_in.txt. The function is printed from parsers/numbers_in.py without a change.
  - Speechmatics, 23 turns, 12, 3 and 8, at the end of out/numbers_in.txt. 19 repeats in out/repeats.txt, the quote is AJ_L3YPcKsGBtQf_U026, the yes is AJ_TG6ucYXvvsar_U007.
  - The agent's words are not in the set, so what a caller answers to is a guess from the caller's turn.
  - Other languages in out/languages.txt, checked against num2words 0.5.14 (11.0% French with the written s, 13.8% Italian, 17.8% Korean and Turkish).
  - Table rows AJ_kEkCjrLHYcFs_U013, AJ_k4ptdqzvvvLM_U011, AJ_RSzXJdyPummU_U012.
  - Language models in out/llm.txt and llm/PROTOCOL.md, rule and prompts committed at 5c07875 before any answer.
  - Deepgram numerals, no Turkish in the list, French, Italian and Korean in it, developers.deepgram.com/docs/numerals, read on 2026-12-27.
  - damga documents its choice in CHANGELOG.md, "Known limitations", read at c0c0850. 0532 in out/parsers.txt. damga 1.0.6.
  - libphonenumber v9.0.46, TR mobile pattern accepts 530 223 45 67 and 532 123 45 67, checked on 2026-12-27.
  - Corrected on 2026-12-31 after publishing. The script takes a reading that matches the end of the number as right. Exactly compared, Deepgram is 125, 12, 14, 10 (AJ_BvHVvkpnKMJd_U010, 712268 for 40712268) and Speechmatics 11, 3, 9 (AJ_xDcE3MjMHRda_U012, 986107 for 42986107).
  - 18 real and 30 made-up sentences in llm/key.jsonl.
  - Pauses in out/pauses.txt, rule and bars in pauses/PROTOCOL.md, committed at 98dfb35 before measuring.
related:
  - long-numbers-agreement
  - count-the-digits
  - turkish-number-words
---

A caller on a bank's phone line reads a number back: "yedi yüz yirmi dört yüz elli üç on sekiz. Doğru mu?"
(*"Is that right?"*)

The caller means 72045318. Deepgram wrote every word correctly, and a parser can still turn those words into
72415318. An agent with that parser would tell the caller that the correct number is wrong.

"Yedi yüz yirmi, dört yüz elli üç" is 720 453. "Yedi yüz yirmi dört, yüz elli üç" is 724 153. The words are the same,
and Deepgram's text has no comma.

I found this in [my own number reader](/blog/long-numbers-agreement/#the-same-words-two-numbers), after I had
published results made with it. If the agent reads the number back in groups, both numbers sound the same, and the
caller can say yes to the wrong one.

**Corrected on 31 December 2026, after publishing.** In one of the 126 turns that the table below counts as
right, the number lacks its first two digits. The post also did not say that I made up 30 of the 48 sentences for the
language models.

## One word that fits two groups

Turkish says "yüz" for one hundred, without a "one" in front. "Dört yüz" is 400 and "yüz" alone is 100. After
"yirmi" (20), the word "dört" (4) can finish 24 or start 400, and both readings are complete numbers.

I took all 810,000 six-digit numbers whose halves are both 100 or more, and wrote each one as two groups of
three. 144,000 of the 810,000, 17.8%, share their words with another number.

French has it too: "sept cent trente quatre cent cinquante trois" is 730 453 or 734 153. The same count gives 117,000
of 810,000 in French, 115,200 of 810,000 in Italian and 144,000 of 810,000 in Korean. Spanish has none, because 400
is one word, "cuatrocientos". These counts come from grammar and describe the sound, except for some French pairs: for
example, standard French pronounces the t of "vingt" in 24 and not in 20. A transcript can still keep the numbers
apart, as the Italian spellings "settecentoventi" and "settecentoventiquattro" do. I have not looked at calls in
those languages.

## 20 turns in 17 calls

The calls are from [ThinkVoice-Santral](https://huggingface.co/datasets/ThinkVoiceAI/ThinkVoice-Santral), a
public set of Turkish calls to voice agents. The callers followed role cards, so the numbers are invented. 161 of
the turns have a number of five or more digits.

In 20 of the 161 the words fit two numbers if you ignore punctuation. A greedy parser puts as many words as it can
into each group. Three of the 20:

| Words | Greedy reading | Right number |
|---|---|---|
| elli üç yüz on yedi iki | 53 117 2 | 50 317 2 |
| beş yüz doksan üç yüz yetmiş dört | 593 174 | 590 374 |
| üç yüz elli sekiz yüz yirmi yedi | 358 127 | 358 127 |

The greedy reading was wrong in 5 of the 20 turns. That is too few for a rate, but neither reading is a safe default.
Word error rate does not show the mistake, because no word is wrong.

If your recognizer writes digits, use them. It heard the sound, and your parser did not. The recognizers that write
digits wrote 106 long numbers in these 20 turns, and 94 were right. Only one of the 12 errors was the other reading.
Deepgram can write digits too, but [its list of languages](https://developers.deepgram.com/docs/numerals) has no
Turkish.

Pauses alone do not settle it. In 308 places where grammar allows one split, the longer gap between words marked the
right split 243 times. Always guessing the same side was right 157 times.

## After 0530, the words often fit two mobile numbers

A Turkish mobile number is often read as 0530, then a group of three, then two pairs. "Sıfır beş yüz otuz iki yüz
yirmi üç kırk beş altmış yedi" is 0530 223 45 67 or 0532 123 45 67. Both have 11 digits and both start with a mobile
prefix. Google's [libphonenumber](https://github.com/google/libphonenumber) accepts both.

After 0530 or 0540, 800 of the 900 groups from 100 to 999 have words that also fit another mobile number. After 0532
to 0539 it is 100 of the 900, the ones that start with 1. After 0531 it is none. This counts all possible groups, not
calls. Only 9 of the 161 turns have a mobile number.

In every such pair, one number has a 1 right after the prefix, like 0532 123. I found no rule that forbids it, and no
proof that operators give out such numbers. If they do not, the 0530 reading is always the right one. So for a mobile
number, read back the 0530 one first.

## Return every reading

[damga](https://github.com/mihu-ai/damga) 1.0.6, an open Turkish tool, writes 0532 for the words above without a
warning. Its changelog lists the ambiguity as a known limitation. A parser that returns one number hides the problem.

This code finds the numbers in a sentence and returns every way to read each one with the fewest groups:

```python
import re, unicodedata

ONES = " bir iki üç dört beş altı yedi sekiz dokuz".split(" ")
TENS = " on yirmi otuz kırk elli altmış yetmiş seksen doksan".split(" ")

def fold(text):  # "Iki", "İki" and "iki" become the same word
    return unicodedata.normalize("NFC", text).translate(str.maketrans("Iİı", "iii")).lower()

def say(n):  # 453 -> "dört yüz elli üç"
    h, t, o = n // 100, n // 10 % 10, n % 10
    return " ".join(w for w in (ONES[h] if h > 1 else "", "yüz" if h else "", TENS[t], ONES[o]) if w)

GROUPS = {fold(say(n)): str(n) for n in range(1, 1000)} | {"sifir": "0"}
WORD = "|".join(sorted({w for g in GROUPS for w in g.split()}, key=len, reverse=True)) + "|bin"
END = r"(?:'?y?(?:[dt][iuü]r?|m[iuü]ş))?"  # "üçtü", "altıydı", "beşmiş"
RUN = re.compile(rf"\b((?:{WORD})+(?:[\s,.]*\b(?:{WORD})+)*){END}\b")
FILLER = re.compile(r"[\s,.]*\b(?:e+|i+|[ei]?h?m+|şey)\b[\s,.]*|\.{2,}|…")

def numbers(text, digits=5):
    """For each number with at least this many digits: every way to read it with the fewest groups, greedy first."""
    found = []
    for run in RUN.findall(FILLER.sub(" ", fold(text))):
        words, ways = re.findall(rf"(?:{WORD})(?:\s*[,.])?", run), [[()]]
        for end in range(1, len(words) + 1):
            here = [way + (GROUPS[g],) for start in range(max(0, end - 4), end)
                    if (g := " ".join(words[start:end]).rstrip(" ,.")) in GROUPS for way in ways[start]]
            fewest = min(map(len, here), default=0)
            ways.append([way for way in here if len(way) == fewest])
        found.append(sorted((way for way in ways[-1] if len("".join(way)) >= digits), reverse=True))
    return [ways for ways in found if ways]

def read_back(way):
    """("724", "153") -> "yedi iki dört, bir beş üç" """
    return ", ".join(" ".join(ONES[int(d)] or "sıfır" for d in group) for group in way)
```

`numbers("Numaram yedi yüz yirmi dört yüz elli üç.")` returns one number with two readings, the greedy one first:
`[[("724", "153"), ("720", "453")]]`. With a comma after "yirmi" only 720 453 is left. A longer number can have four
readings.

I ran it on the 161 turns, on the whole text that Deepgram wrote:

| Result | Turns | What the agent should do |
|---|---|---|
| one reading, and it is right | 126 | read it back |
| two readings, one of them right | 12 | read back the first, then the other |
| one reading, and it is wrong | 13 | read it back, so the caller can correct it |
| nothing found | 10 | ask for the number again |

The script counts a reading as right when it matches the end of the number. One of the 126 lacks the first two digits,
because Deepgram left out "kırk" (40). Compared exactly, 125 of the 161 are right and 14 are wrong.

It found two readings in 12 turns and not in 20, because a comma or a full stop settles the other 8. In 6 of the 14
wrong ones the number has the right length, so a length check does not catch them. In the 1,597 turns without
a long number it never returned two readings.

Call it when the agent has just asked for a number, and check the length if you know it. A price range such as "üç
yüz beş yüz lira" (*"three to five hundred lira"*) looks like one long number. "Bir dakika" (*"one minute"*) after
the number adds a 1. An ending that it does not know, as in "üçü", turns the last digit into 0. It skips a number
with "bin" (thousand). An empty list means that it could not read a number, not that the number is safe.

## Read one back, then the other

The agent has to read the number back anyway, because 14 other turns are wrong without a warning. So it needs no new
question. It reads the greedy reading digit by digit:

> Yedi iki dört, bir beş üç, bir sekiz. Doğru mu?
>
> (*"Seven two four, one five three, one eight. Is that right?"*)

If the caller says no, it reads the other one: "Yedi iki sıfır, dört beş üç, bir sekiz. Doğru mu?" Digit by digit,
all 144,000 numbers from the count above have only one reading. When two readings fit, a second no means that a word
was misheard. With four readings I would also stop after two. Then the agent asks for the number digit by digit.

With Deepgram's words, the first read-back is right in 9 of the 12 turns and the second in the other 3. So this costs
one more read-back in 3 of the 161 turns. I also ran the function on what Speechmatics wrote for the same calls. It
found more than one reading in 23 turns. The first was right in 12, one of them without its first two digits, and the
second in 3. In 8 none was right.

Some callers who reject a number say it again at once: "Yok, yanlış aldın. Beş yüz doksan dokuz sekiz yüz otuz altı
on elli iki." (*"No, you got it wrong. Five hundred ninety-nine..."*). In 19 places a caller says the same long
number, or a long amount, again later in the call. In 14 of them the words are the same.

So when the repeat gives the same readings and there is no yes, treat it as a no and read the other one. Check for the
yes first, because one caller confirms with "Evet" (*"yes"*) and the number. None of the 14 has two readings, so this rule is
untested.

This section is a correction. For the first hours on 27 December 2026 the post told the agent to ask which group is
right, a question I had not tried on anyone. It also said that a repeat always has the same words. In 5 of the 19 it
did not.

## A small language model picks one

If the transcript goes straight to a language model, the model has to notice that two numbers fit. I gave three
Claude models 48 sentences, 18 real turns and 30 that I made up. In 24 of them, 9 real and 15 made up, the words fit
two numbers. For each sentence the model could save the number or ask. Each model ran twice.

Haiku 5.5 saved a number in 42 of its 48 tries where two fit. It asked about as often, 5 of 48, when only one fits.
In 7 of the 42 it saved a third number that the words cannot be. "İki yüz elli dört yüz on yedi" is 250 417 or 254
117, and Haiku wrote 254 417, using "dört" twice. Sonnet 5.6 and Opus 5.6 asked in 95 of 96. They never asked when
only one number fits.

These are 24 sentences and one vendor's models, all in one prompt that offers "ask" as an option. That is too
little for a rate. It is enough that I would not leave this check to a small model.

## What I would do now

- Use the recognizer's digits when it writes them.
- If the number picks a record, look up every reading. When only one exists, confirm that one.
- Read every number back digit by digit, never in groups. In 6 of the 14 wrong ones a length check would not have helped.
- When the caller says no and a second reading is left, read that one back.
- After that, ask for the number digit by digit, once. If that fails too, use the keypad or a person.

**What to check:** give your parser "yedi yüz yirmi dört yüz elli üç", then the same words with a comma after
"yirmi". If the first gives one number and no warning, your agent has this problem. In French, try "sept cent trente
quatre cent cinquante trois".

## Limits

The callers were playing a role, and there are ten of them. Role cards repeat, so the 20 turns hold 15 different
numbers. In four of the five turns where the greedy reading was wrong, I decided the right number by hand from what
the caller says elsewhere. The repository gives the evidence for each.

I changed the function after I had seen these turns, so the table describes them. It is not a test on new calls. My
earlier post counted 162 turns with a long number. One of them is a price range, and I left it out here. On that turn
the agent would read back a number that nobody gave.

The counts of 810,000 treat every number as equally likely and as read in two groups of three. People also read
numbers in pairs or digit by digit.

The language models ran inside Claude Code, so its instructions and my own settings came before my prompt. My settings
ask Claude to say how sure it is, which may push it to ask. The pause timings come from one recognizer,
[zipformer-asr-turkish-v1](https://huggingface.co/oayk/zipformer-asr-turkish-v1). They are times between words, not
measured silences.

I have not tried this on callers, and I do not know how often a caller misses a wrong digit in a read-back. I also
did not listen to any voice reading these numbers aloud.

## Reproduce

The function, its tests and the result files are in
[santral-numbers](https://github.com/dorukdumlu/santral-numbers), commit `cf4ab04`. It needs no API key:

```
git clone https://github.com/dorukdumlu/santral-numbers && cd santral-numbers
git checkout cf4ab04
pip install numpy huggingface_hub
git clone https://github.com/ThinkVoiceAI/ThinkVoice-Santral data/code
git -C data/code checkout 710f922
python -X utf8 scripts/fetch.py data/hf
python -X utf8 scripts/two_readings.py
python -X utf8 parsers/numbers_in.py
python -X utf8 parsers/repeats.py
python -X utf8 parsers/languages.py
python -X utf8 llm/measure.py score
```

The last line counts the saved answers of the language models. It does not ask them again. The pause test also needs
the audio and the recognizer. The calls are by Uçar, Yavuz, Çufalcı, Hadimlioğlu and Kömeçoğlu, under CC BY 4.0.

If you have counted how often callers miss a wrong digit in a read-back, I would like to know the number.
