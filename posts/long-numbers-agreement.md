---
title: When Soniox and Deepgram wrote the same long number, it was right 126 times out of 128
date: 2026-12-23
slug: long-numbers-agreement
status: published
summary: I scored eight speech recognizers on the long numbers in Turkish phone calls. Many of the wrong ones had the right length, so counting digits does not catch them. When the best two systems wrote the same number, it was almost always right.
description: Eight recognizers on 167 long numbers from Turkish phone calls. When Soniox and Deepgram wrote the same number, it was right in 126 of 128 turns.
related_prs:
stats:
  - 126 of 128 | turns right when Soniox and Deepgram wrote the same long number
  - 142 of 162 | turns right when Deepgram alone wrote one
  - 107 of 261 | wrong long numbers that had the right number of digits
  - 19 of 41 | turns in noisy, colloquial calls where the two agreed
blocked:
notes:
  - All counts from santral-numbers at 8c79b18. Q1-Q3 in out/tables_corrected.txt, pairs in out/agreement.txt, first rule in out/tables_registered.txt.
  - Corrected on 2026-12-23 after publishing. The version before had 152 for Deepgram, 146 for Soniox and 127 of 128 (out/tables_after.txt, commit b728442).
  - Words with two numbers from out/two_readings.txt. The 720 turn is AJ_RSzXJdyPummU_U035, "Yedi yüz yirmi" alone is U033. The Soniox split is AJ_4e83UNgEXCZy_U028.
  - Rule committed at d42c89f, before scoring. First scoring and the changes to the rule at 0976615.
  - Intro turn is AJ_hjnoaNwwKL6p_U003. Soniox "Söyleyeyim, 241.800.", OpenAI "Söyleyeyim, 241 816.", Speechmatics "iki yüz kırk bin sekiz yüz". The other five are right.
  - The agreed errors are AJ_eYDCXYaZLE4p_U010 (price) and AJ_79VjzfTwjKGZ_U014, reference 78346102, six systems 78346502. Doruk listened on 2026-12-23 and hears 78 34 61 02.
  - Second reader, scripts/replicate.py, gives 149 of 172 for Deepgram and for Soniox, and 128 of 130 for the pair. It has the same correction.
  - Turn level and number level differ. Deepgram has 148 of 167 numbers and 142 of 162 turns.
  - Dataset CC BY 4.0, code and outputs MIT. Role cards are fictional according to the dataset card.
related:
  - same-words-two-numbers
  - count-the-digits
  - phone-asr-agreement
---

A caller on a phone line reads out a customer number: "iki yüz kırk bir sekiz yüz altı" (*two hundred
forty-one, eight hundred six*). That is 241806. Soniox writes "241.800". OpenAI writes "241 816". Both have
six digits, so a length check lets them through, and both could be somebody else's account.

Deepgram got that number right, and so did four other systems. An agent with one recognizer cannot tell
which case it is in. It has a six-digit number and no reason to doubt it.

I scored eight recognizers on 167 long numbers from Turkish phone calls. Soniox and Deepgram were the best of
them, with 148 right each. Then I looked at what happens when two systems write the same number. Those two
did that in 128 turns, and the number was right in 126 of them.

**Corrected on 23 December 2026, after publishing.** This post first said 152 for Deepgram, 146 for Soniox and
127 of 128 for the pair. It also said that word error rate was good enough for choosing a system. My number
reader had picked the wrong one of two numbers that share [the same words](#the-same-words-two-numbers).

In [an earlier post](/blog/phone-asr-agreement/), two Whisper models agreed on clips where I could not tell
what the caller said. I suggested checking with a model from another family, on the evidence of 51 clips.
This is a larger test of that advice, on calls I had no part in.

## The calls and the rule

The calls are from [ThinkVoice-Santral](https://huggingface.co/datasets/ThinkVoiceAI/ThinkVoice-Santral), a
Turkish call center set published this month. It has 1,759 caller turns from 104 calls to AI voice agents,
recorded over a phone line at 8 kHz. Ten native speakers followed role cards, so the customer numbers in it
are invented. The authors corrected the transcripts by ear.

They also published what eight systems wrote for every turn. I ran no recognizer. I took those outputs and
asked a question [their paper](https://arxiv.org/abs/2612.36347) does not: whether the whole number came
through.

A long number here is five or more digits in a row. It counts as right only if every digit is there, in
order, with nothing added. How it is written does not matter: "beş yüz yirmi yedi dokuz yüz on dört" and
"527 914" are the same number. I wrote this rule down and committed it before I scored any output.

## Eight systems on 167 long numbers

| System | Word error rate | Long numbers right, of 167 |
|---|---|---|
| Soniox stt-async-v6 | 9.44% | 148 |
| Deepgram nova-3 | 10.77% | 148 |
| Google gemini-transcribe-1 | 11.91% | 147 |
| ElevenLabs scribe_v3 | 12.35% | 136 |
| OpenAI gpt-transcribe | 13.73% | 127 |
| AssemblyAI stt-3-7 | 14.39% | 136 |
| Speechmatics enhanced | 15.42% | 109 |
| Whisper large-v3 | 18.89% | 124 |

<!-- lint: allow long-sentence -- markup for a figure, not prose -->
<figure class="fig">
<svg class="wide" viewBox="0 0 640 322" role="img" aria-labelledby="figw"><title id="figw">Eight recognizers, word error rate against long numbers right. Whisper has a higher word error rate than Speechmatics and more numbers right.</title><g font-size="15" fill="var(--muted)"><line x1="36" x2="632" y1="270.0" y2="270.0" stroke="var(--rule)"/><text x="30" y="275.0" text-anchor="end">100</text><line x1="36" x2="632" y1="225.2" y2="225.2" stroke="var(--rule)"/><text x="30" y="230.2" text-anchor="end">110</text><line x1="36" x2="632" y1="180.4" y2="180.4" stroke="var(--rule)"/><text x="30" y="185.4" text-anchor="end">120</text><line x1="36" x2="632" y1="135.6" y2="135.6" stroke="var(--rule)"/><text x="30" y="140.6" text-anchor="end">130</text><line x1="36" x2="632" y1="90.8" y2="90.8" stroke="var(--rule)"/><text x="30" y="95.8" text-anchor="end">140</text><line x1="36" x2="632" y1="46.0" y2="46.0" stroke="var(--rule)"/><text x="30" y="51.0" text-anchor="end">150</text><text x="36.0" y="293" text-anchor="middle">8%</text><text x="234.7" y="293" text-anchor="middle">12%</text><text x="433.3" y="293" text-anchor="middle">16%</text><text x="632.0" y="293" text-anchor="end">20%</text><text x="0" y="16">long numbers right, of 167</text><text x="632" y="316" text-anchor="end">word error rate</text></g><g font-size="16"><g><title>Soniox: word error rate 9.44%, 148 of 167 long numbers right</title><circle cx="107.5" cy="55.0" r="6" fill="#7a746b"/><text x="107.5" y="43.0" text-anchor="middle" fill="var(--muted)">Soniox</text></g><g><title>Deepgram: word error rate 10.77%, 148 of 167 long numbers right</title><circle cx="173.6" cy="55.0" r="6" fill="#7a746b"/><text x="173.6" y="80.0" text-anchor="middle" fill="var(--muted)">Deepgram</text></g><g><title>Google: word error rate 11.91%, 147 of 167 long numbers right</title><circle cx="230.2" cy="59.4" r="6" fill="#7a746b"/><text x="241.2" y="64.4" text-anchor="start" fill="var(--muted)">Google</text></g><g><title>ElevenLabs: word error rate 12.35%, 136 of 167 long numbers right</title><circle cx="252.0" cy="108.7" r="6" fill="#7a746b"/><text x="241.0" y="113.7" text-anchor="end" fill="var(--muted)">ElevenLabs</text></g><g><title>OpenAI: word error rate 13.73%, 127 of 167 long numbers right</title><circle cx="320.6" cy="149.0" r="6" fill="#7a746b"/><text x="331.6" y="154.0" text-anchor="start" fill="var(--muted)">OpenAI</text></g><g><title>AssemblyAI: word error rate 14.39%, 136 of 167 long numbers right</title><circle cx="353.4" cy="108.7" r="6" fill="#7a746b"/><text x="364.4" y="113.7" text-anchor="start" fill="var(--muted)">AssemblyAI</text></g><g><title>Speechmatics: word error rate 15.42%, 109 of 167 long numbers right</title><circle cx="404.5" cy="229.7" r="6" fill="var(--violet)"/><text x="415.5" y="234.7" text-anchor="start" fill="var(--ink)" font-weight="600">Speechmatics</text></g><g><title>Whisper: word error rate 18.89%, 124 of 167 long numbers right</title><circle cx="576.9" cy="162.5" r="6" fill="var(--violet)"/><text x="576.9" y="187.5" text-anchor="middle" fill="var(--ink)" font-weight="600">Whisper</text></g></g></svg>
<svg class="tall" viewBox="0 0 300 316" role="img" aria-labelledby="figw2"><title id="figw2">Eight recognizers, word error rate against long numbers right. Whisper has a higher word error rate than Speechmatics and more numbers right.</title><g font-size="12" fill="var(--muted)"><line x1="30" x2="292" y1="270.0" y2="270.0" stroke="var(--rule)"/><text x="24" y="275.0" text-anchor="end">100</text><line x1="30" x2="292" y1="225.2" y2="225.2" stroke="var(--rule)"/><text x="24" y="230.2" text-anchor="end">110</text><line x1="30" x2="292" y1="180.4" y2="180.4" stroke="var(--rule)"/><text x="24" y="185.4" text-anchor="end">120</text><line x1="30" x2="292" y1="135.6" y2="135.6" stroke="var(--rule)"/><text x="24" y="140.6" text-anchor="end">130</text><line x1="30" x2="292" y1="90.8" y2="90.8" stroke="var(--rule)"/><text x="24" y="95.8" text-anchor="end">140</text><line x1="30" x2="292" y1="46.0" y2="46.0" stroke="var(--rule)"/><text x="24" y="51.0" text-anchor="end">150</text><text x="30.0" y="290" text-anchor="middle">8%</text><text x="117.3" y="290" text-anchor="middle">12%</text><text x="204.7" y="290" text-anchor="middle">16%</text><text x="292.0" y="290" text-anchor="end">20%</text><text x="0" y="13">long numbers right, of 167</text><text x="292" y="310" text-anchor="end">word error rate</text></g><g font-size="13"><g><title>Soniox: word error rate 9.44%, 148 of 167 long numbers right</title><circle cx="61.4" cy="55.0" r="6" fill="#7a746b"/><text x="61.4" y="43.0" text-anchor="middle" fill="var(--muted)">Soniox</text></g><g><title>Deepgram: word error rate 10.77%, 148 of 167 long numbers right</title><circle cx="90.5" cy="55.0" r="6" fill="#7a746b"/><text x="90.5" y="77.0" text-anchor="middle" fill="var(--muted)">Deepgram</text></g><g><title>Google: word error rate 11.91%, 147 of 167 long numbers right</title><circle cx="115.4" cy="59.4" r="6" fill="#7a746b"/><text x="126.4" y="64.4" text-anchor="start" fill="var(--muted)">Google</text></g><g><title>ElevenLabs: word error rate 12.35%, 136 of 167 long numbers right</title><circle cx="125.0" cy="108.7" r="6" fill="#7a746b"/><text x="114.0" y="113.7" text-anchor="end" fill="var(--muted)">ElevenLabs</text></g><g><title>OpenAI: word error rate 13.73%, 127 of 167 long numbers right</title><circle cx="155.1" cy="149.0" r="6" fill="#7a746b"/><text x="166.1" y="154.0" text-anchor="start" fill="var(--muted)">OpenAI</text></g><g><title>AssemblyAI: word error rate 14.39%, 136 of 167 long numbers right</title><circle cx="169.5" cy="108.7" r="6" fill="#7a746b"/><text x="180.5" y="113.7" text-anchor="start" fill="var(--muted)">AssemblyAI</text></g><g><title>Speechmatics: word error rate 15.42%, 109 of 167 long numbers right</title><circle cx="192.0" cy="229.7" r="6" fill="var(--violet)"/><text x="203.0" y="234.7" text-anchor="start" fill="var(--ink)" font-weight="600">Speechmatics</text></g><g><title>Whisper: word error rate 18.89%, 124 of 167 long numbers right</title><circle cx="267.8" cy="162.5" r="6" fill="var(--violet)"/><text x="267.8" y="184.5" text-anchor="middle" fill="var(--ink)" font-weight="600">Whisper</text></g></g></svg>
<figcaption>Fewer word errors usually go with more numbers right. Whisper and Speechmatics break that the most: Whisper has more word errors and 15 more numbers right. The count starts at 100. The table above holds the same numbers.</figcaption>
</figure>

Word error rate finds the best systems here: the three with the lowest rate also have the most long numbers
right. It fails for one pair. Whisper has a higher word error rate than Speechmatics and gets 15 more long
numbers right. When I resampled the calls, the 95% interval for that difference was 2 to 16 points. The rule I
had committed says one such pair is enough to say that word error rate hides number errors. OpenAI and
AssemblyAI trade places too, but I cannot tell that difference from chance.

Word error rate also cannot say which number is wrong. Neither can a length check. Of the 261 long numbers
that the eight systems got wrong, 107 had the right number of digits. For Deepgram it was 11 of 19.

## What agreement catches

From here on I count turns, because an agent accepts or repeats a whole turn. 162 turns contain a long
number.

| Accept a long number when | Accepted | Right | Wrong |
|---|---|---|---|
| Soniox wrote one | 163 | 137 | 26 |
| Deepgram wrote one | 162 | 142 | 20 |
| both wrote the same one | 128 | 126 | 2 |

I had committed to this pair before scoring: the two systems with the lowest word error rate.

The 95% interval for 126 of 128 is 94.5% to 99.6%. For Deepgram alone, 142 of 162, it is 81.7% to 91.9%.

The price is asking again. In 43 turns at least one of the two wrote a long number and the other did not
match it. Deepgram was right in 16 of those 43 and Soniox in 11, so in 27 turns the caller would repeat a
number that one system already had.

There were two agreed errors.

In one the caller says "yetmiş sekiz otuz dört altmış bir sıfır iki", 78346102, in pairs. I listened to the
clip, and the transcript is right. Soniox and Deepgram both wrote 65 where the caller says 61.
So did AssemblyAI, Google, OpenAI and Speechmatics. Only ElevenLabs and Whisper wrote 61. Six systems made
the same mistake, so a majority vote of all eight would have accepted it too.

In the other nobody misheard. The caller bought chicken for "bir iki yüz, üç yüz liralık", about two or three
hundred lira. Both systems wrote those words without the comma, and my number reader made 1203100 out of them.

I scored all 28 pairs. The weakest was OpenAI with Speechmatics, right in 91 of 98 agreed turns. The
strongest was Deepgram with Whisper, right in all 107.

One pair comes from the same company: OpenAI's gpt-transcribe and Whisper, right in 104 of 106. That is in
the better half of the 28. So this data does not show that two systems from one company are a worse check. It
has only one Whisper model, so it cannot repeat my earlier test either.

## Noisy calls

The set marks some calls as challenging. The callers spoke colloquially from a noisy place, and the agent
asked for things that are hard to say over a phone. 41 of the 162 turns come from those calls.

| Calls | Turns with a long number | Soniox and Deepgram agreed | Right |
|---|---|---|---|
| Standard | 121 | 109 | 109 |
| Challenging | 41 | 19 | 17 |

17 of 19 is too few to be a rate. The larger effect is in the other column: on the hard calls the two did not
agree in 22 of 41 turns. An agent that asks again more than half of the time needs another way to get the number, such as
the phone's keypad.

## Compare digits, not text

Deepgram ran with numerals off and wrote words. Soniox wrote digits. To compare them you have to turn both
into digit strings. My first version, built on the text normalizer that the authors use for word error rate,
marked right answers as wrong for these spellings:

- **"Iki yüz kırk bir".** Deepgram sometimes starts a sentence with a plain capital I. Turkish lowercasing
  makes that "ıki", which is not a word, and 241 becomes 141.
- **"14 bin 800".** ElevenLabs and Speechmatics mix digits with the word for thousand. It was read
  as 14000800.
- **"84.09'da".** A case ending on the last group cut the 9 off.

Fixing these and four rarer ones took Deepgram from 150 of 169 to 152 of 167. The total changed because two
reference numbers had been misread too. The results of the first version are in the repository. The first two also
counted as errors in the authors' word error rates. Across all words, not only numbers, that was 0.1 points at most. I
[reported both](https://github.com/ThinkVoiceAI/ThinkVoice-Santral/issues/1) with a patch and the numbers per system,
and the authors fixed them and updated their tables the same day.

**What to check:** give your number parser "Iki yüz kırk bir", "14 bin 800 lira", "84.09'da" and "241.806", the way
Soniox groups digits. If one of them comes back wrong, two recognizers that heard the same thing will look like they disagree.

## The same words, two numbers

I found one more fault only after publishing this post. "Yedi yüz yirmi dört yüz elli üç" is 720 453 or
724 153. The words are the same, and what tells them apart is where the caller pauses. My reader always took the
longest number, 724153, in the transcript too.

If you ignore commas, 21 of the 162 turns have words like these. In 6 of them the longest number is the wrong one,
and one of the six is the chicken price above. Until 24 December 2026 this post said 14, because my script had skipped
seven turns with a comma after the units.

In another of the six, the caller had said "yedi yüz yirmi" on its own two turns earlier, so it is 720. All five systems that write
digits had it right, and I had counted all five as wrong.

Deepgram wrote words here. In 4 turns those words fit the right number, but a parser that takes the longest
number gets another one. Every word is correct, so word error rate does not show it. A system that writes digits
has to choose as well, and it can choose wrong. For "beş yüz üç, yüz yetmiş iki", which is 503172, Soniox wrote
"500'ü 372".

Agreement does not help when both systems write words. Deepgram and Speechmatics wrote the same number words
in 9 turns where two numbers fit.

**What to check:** give your number parser "yedi yüz yirmi dört yüz elli üç". If it returns one number without a
warning, have the agent read that number back digit by digit. Read back as words, both numbers sound the same.

## What I would do now

For a number that picks an account, an order or an amount:

- Send that turn to two recognizers, at least one of which writes digits. Accept the number when the digits
  match.
- Ask again when they do not match. After a second mismatch, switch to the keypad.
- Read the number back before anything that cannot be undone. Two agreed numbers in 128 were still
  wrong.

Only the turns where the agent has just asked for a number need this. I did not measure what the second
recognizer adds in delay or cost.

## Limits

The callers were playing a role, and there are ten of them. The set does not say who spoke which turn, so my
intervals for the pairs treat turns as independent. The real ones are probably wider.

Role cards repeat. The 167 long numbers are 90 different ones, and the 126 right turns hold 72.

Each system got a whole recorded turn as a file, on 16 or 17 December 2026. A live agent uses streaming models,
which can behave differently. I did not test any.

I listened to one clip, the misheard 78346102. In 2 of the 162 turns, five or more systems wrote the same number
and the transcript has another. That clip is one of the two, and its transcript was right. I have not checked
the other one.

I changed the scoring twice after seeing results: for the spellings, and for the words with two numbers. In four
transcripts I decided by hand which of the two numbers is right, and the repository gives the evidence for each.
As a check I wrote a second number reader that shares no code with the first. With the same corrections it gives
128 of 130 for Soniox and Deepgram.

Numbers under five digits, such as most prices and ages, are not in this post. My scoring of those is
rougher.

## Reproduce

The rule, the scripts and the result tables are in
[santral-numbers](https://github.com/dorukdumlu/santral-numbers), commit `3f72577`. It takes about a minute
and needs no API key:

```
git clone https://github.com/dorukdumlu/santral-numbers && cd santral-numbers
pip install numpy huggingface_hub
git clone https://github.com/ThinkVoiceAI/ThinkVoice-Santral data/code
git -C data/code checkout 710f922
python -X utf8 scripts/fetch.py data/hf
python -X utf8 scripts/score.py
python -X utf8 scripts/agreement.py
python -X utf8 scripts/two_readings.py
```

The dataset is by Uçar, Yavuz, Çufalcı, Hadimlioğlu and Kömeçoğlu, under CC BY 4.0. The transcripts of the
eight systems are in their [code repository](https://github.com/ThinkVoiceAI/ThinkVoice-Santral). If you run
two recognizers on live Turkish calls, I would like to know how often they agree.
