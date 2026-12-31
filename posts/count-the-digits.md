---
title: Count the digits before you answer: 11 of 165 numbers cut in half, then 1
date: 2026-12-27
slug: count-the-digits
status: published
part: Turn-taking
went_in: [person] 733 962 018 | with a pause after 733
came_out: [wrong] 733 | cut off in the pause
summary: Callers pause in the middle of long numbers, and a voice agent that waits half a second talks over them. An agent that knows how many digits to expect waits for the rest, without making the caller sit through a full second after every number.
description: A voice agent cut 11 of 165 long Turkish numbers in half. Counting the expected digits brought that to 0 or 1, with less waiting than a fixed second.
related_prs:
blocked:
notes:
  - All paths are in santral-numbers, commit 8ffea1d.
  - Live waits, 11/11, 10/10, 0/0, 2/2 from streaming/wait_live.txt. Rule committed at cb0d69e, before any request.
  - Average wait 0.575 s over all 1,341 turns is the simulated one, streaming/wait.txt.
  - Digit counting, 0/1, 0.582 s, 0.888 s, 0.727 s, 1.648 s from streaming/length.txt. Rule committed at a59b49c.
  - Smart Turn, 34, 16, 33, 9 and the waits from streaming/smart.txt, 1.2 s and the rule (10, 0.413 s) from streaming/smart_more.txt. Comparison committed at f994c0c.
  - The 11 cut turns come from 9 calls and are the same 11 in both rounds.
  - Intro turn is AJ_zJ4Zu4DNbvZ4_U007, 733962018, ecom_tracking. Nova ended it after "yedi yüz otuz üç" in both rounds.
  - Vapi default read in its docs on 2026-12-27.
related:
  - long-numbers-agreement
  - same-words-two-numbers
  - asr-nonspeech-streaming
---

A caller reads out an order number: "Yedi yüz otuz üç" (*seven hundred thirty-three*). Then they stop for a
moment. An agent that waits half a second starts talking now. The rest was going to be "dokuz yüz altmış iki, sıfır on
sekiz", so the order is 733962018 and the agent is off looking for 733.

You can make the agent wait longer. Then it also waits longer after every "evet" (*yes*), and the whole call feels
slow. But an agent that asked for a nine-digit number and got three digits does not have to guess from the silence. The
caller is not done.

So I tried it: let the agent count.

**Corrected on 31 December 2026, after publishing.** This post first said that digits were missing in all of the
roughly 8 turns where a counting agent waited the full 2 seconds. In some of them none were missing. Its short
description also said "less waiting", which is true only against a full second after every number.

## 165 turns with a long number

[ThinkVoice-Santral](https://huggingface.co/datasets/ThinkVoiceAI/ThinkVoice-Santral) is a public set of Turkish
calls to AI voice agents, recorded over a phone line at 8 kHz. I had used it in
[an earlier post](/blog/long-numbers-agreement/) to see which recognizers get long numbers right, but those systems got
the whole recording as a file. On a live call somebody has to decide when the caller has finished.

I took the 165 turns with a number of five or more digits and streamed them to Deepgram's nova-3 as if they were live
calls. I did it twice, because streams differ from run to run. With a silence of 0.5 seconds, nova-3 ended the turn
in the middle of the number in 11 of the 165, and in the same 11 the second time.

## Waiting a second after a number

The simplest fix does not need to know the question. Wait 0.5 seconds as before, but a full second when the last word was
a number word. That brought the 11 down to 2, in both rounds. A full second for everyone brought it to 0, but then
everyone waits a full second.

Most turns do not end on a number, so on average the rule adds only 75 milliseconds. I checked whether those 75
milliseconds would do the same job if every turn got them. They do not: 10 of the 165 were still cut.

Vapi has this rule as a setting, `onNumberSeconds`. Its default is 0.5 seconds, which is the wait that cut 11 numbers here.
I have not tested Vapi itself, and it may start counting at a different moment. I would still raise that number before
trying anything else.

## Smart Turn does not know what an order number is

A turn-taking model could make all this unnecessary. Smart Turn is open, it ships with Pipecat, and it listens to
the last eight seconds of audio to judge whether the caller is done. I ran version 3.2 on the same turns:

| How the turn ends | Numbers cut, of 165 | Average wait, all turns |
|---|---|---|
| 0.5 s of silence | 34 | 0.50 s |
| the same, but 1.0 s after a number word | 16 | 0.58 s |
| Smart Turn, Pipecat's default | 33 | 0.44 s |
| Smart Turn with a 1.2 s limit | 34 | 0.30 s |
| the same, but 1.0 s after a number word | 10 | 0.41 s |

These counts are higher than the 11 and 2 above because the silence is measured by Pipecat's detector here, not by
nova-3. It notices 0.2 seconds late that a caller has gone on, which explains part of the gap. I do not know what
explains the rest, so I would only compare the rows with each other.

Smart Turn answers fast: in about nine of ten turns it needs only 0.2 seconds of silence. On numbers it is no better
than half a second of plain silence. "Yedi yüz otuz üç" is a complete number and it can sound like one. The model has
no way to know that six digits are missing.

It does get along with the number rule. The last row lets Smart Turn decide, except after a number word, where "done"
has to wait for the full second. I added that row after seeing the others, so take it as a hint.

## Letting the agent count

Waiting a second after every number is wasteful when the number is already complete. If the agent knows the length, it can look
at the last word after 0.5 seconds of silence:

- not a number word: answer;
- a number word, and the number has the longest length you expect: answer;
- a number word, and the number has another length you expect, or too many digits: wait until 1.0 s;
- a number word, and anything else: the number is not complete, so wait until 2.0 s.

New speech or new words in that time cancel the end of the turn. "Bir" counts as a number word only after another one,
because it is also the article "a".

I fixed those values before running them on the stored nova-3 streams:

| What the agent does | Numbers cut, of 165, in two rounds | Average wait after these turns |
|---|---|---|
| waits 0.5 s | 11 and 11 | 0.50 s |
| waits 1.0 s after a number word | 2 and 2 | 0.89 s |
| counts, and knows the length | 0 and 1 | 0.58 s |
| counts, and knows the possible lengths, such as six or nine | 0 and 1 | 0.73 s |
| counts, but expects one digit too many | 0 and 1 | 1.65 s |

When the agent knows the length, counting is 0.31 seconds faster than the fixed second (95% interval 0.24 to 0.36). It
may also cut fewer numbers, but 1 against 4 over two rounds is too few to tell.

The last row is what happens when somebody types the wrong length into the config. No extra numbers are cut, but in 3 of
4 turns the caller sits through the full 2 seconds. That is why the length belongs next to the question that asks for
the number, and not in a global setting.

Counting has a useful side effect. In about 8 of the 165 turns the 2 seconds ran out because the count did not fit.
In some of them the caller had said everything and nova-3 had dropped a digit. In others the caller had repeated the
ending, corrected themselves or gone on to another number. Without counting, the agent would not have noticed. With
it, the agent can ask for the number again.

## If you want to try this

"Yedi yüz otuz üç" is four words and three digits, so convert the words before you count. Where you do not know the
length, use the one-second rule, with or without Smart Turn. And put a limit on the wait: on a noisy line the detector
can take noise for speech, and the agent would sit there waiting for words that never come.

**What to check:** call your own agent, start on a nine-digit number, and stop for a second after the third digit.

## Limits

- The 11 cut numbers come from 9 calls. The second round only shows that the result repeats.
- All three experiments use the same recordings, and what I saw in the first two shaped the last one. The set has no unused
  part, so I have not shown this on new callers.
- The callers are ten people playing a role, reading numbers from a card. The agent they talked to also cut in at some
  point, so the longest pauses may be missing.
- I did not time a real agent. The average waits are worked out from the rule and the words.
- "Knows the length" means the length in the transcript. Real callers sometimes give a different number than the one you
  asked for.
- I joined turns that were less than a second apart and filled the gaps with digital silence. A real line has noise.
- Some Turkish words [fit two numbers](/blog/long-numbers-agreement/#the-same-words-two-numbers), such as 720 453 and
  724 153. Both have six digits, so counting does not tell them apart.
- Smart Turn is unsteady when it is unsure. In 7 of 80 cases its answer changed when the audio started up to 32
  milliseconds earlier or later. I repeated the comparison with three changes to the audio, and each time the
  number rule cut about half as many numbers as Smart Turn.

## Reproduce

The code and results are in the `streaming` folder of [santral-numbers](https://github.com/dorukdumlu/santral-numbers),
commit `8ffea1d`: `WAIT.md`, `SMART.md` and `LENGTH.md`, with the rules I wrote before each run. You need a Deepgram key
for the nova-3 streams, which are not in the repository, and the dataset's audio files in `data/hf`, which `fetch.py`
does not download. Smart Turn runs on a CPU, but the comparison uses the words from those streams.

If you run a phone agent, I would like to know how long yours waits after a number.
