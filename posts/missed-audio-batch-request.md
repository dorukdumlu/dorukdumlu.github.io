---
title: After a dropped connection, send the missed audio in one batch request
date: 2027-01-01
slug: missed-audio-batch-request
status: published
part: Speech to text
went_in: [en] live speech | after a 30 s outage
came_out: [wrong] [en] 24 s late | with the missed audio sent first
summary: When a voice agent loses its speech-to-text connection, it can keep the caller's audio and replay it after reconnecting. On Deepgram that loses no words, but it left live speech 3 to 5 seconds late after a 3 second outage and 24 to 25 after 30. Sending the missed audio as one batch request was just as accurate in 11 calls, and no live word came more than a second late.
description: Three ways to recover the audio of a dropped Deepgram connection, measured on 33 calls. Replay makes live speech late. One batch request returned the missed words in 2.6 to 6.6 seconds and did not hold up live speech.
related_prs:
blocked:
notes:
  - 33 calls on 2027-01-01. 27 with the word list (three cuts, three outage lengths, three methods) and 6 with the phone speech.
  - Missed words complete is counted from the reconnect to the first transcript of the last missed word. It includes the second of live audio that the missed audio runs into.
  - Backlog at the reconnect after a 3 second outage was 4.0 to 4.8 s (words) and 7.1 s (phone).
  - Live words more than 0.3 s late without replay only in the phone calls at 10 s. Two words, 0.63 and 0.98 s with the batch request, 0.66 and 0.97 s with the second connection.
  - Join margins, end of the last missed word minus the middle of the wrong live word. Batch 0.03, 0.03 and 0.34 s. Second connection -0.06, -0.03 and -0.05 s at the same places. The wrong word's times come from the second-connection calls.
related:
  - asr-nonspeech-streaming
  - esl-content-length-bytes
  - short-answers-stt
---

A voice agent's connection to its speech-to-text service can drop in the middle of a call. The caller keeps talking.
If the agent keeps that audio and sends it after reconnecting, no words are lost.

On Deepgram, the order matters. A new connection works through recorded audio only a little faster than people talk.
If the missed audio goes first, everything the caller says next waits behind it. After a 3 second outage, my client
heard the caller 3 to 5 seconds late. After 30 seconds, it was 24 to 25 seconds late.

So I sent the missed audio somewhere else: to Deepgram's batch endpoint, the one for recorded files, in a single
request. Live speech went straight to the new connection and stayed on time, apart from two words in one call. The
missed words were back 3 to 7 seconds after the reconnect.

## Why replaying is slow

Deepgram takes live audio at up to 1.25 times real time. Its
[recovery guide](https://developers.deepgram.com/docs/recovering-from-connection-errors-and-timeouts-when-live-streaming-audio)
says so. It also recommends replaying the missed audio on the new connection. At that speed the agent
gains a quarter of a second every second. Each second of missed audio takes about four seconds to catch up.

Missed audio is longer than the outage. Deepgram sends changing guesses while someone speaks, then a final
transcript. Everything after the last final transcript has to be sent again. In my calls, a 3 second outage left 4
to 7 seconds to send.

Outages this short happen. On 16 November 2026, new connections to Deepgram failed for
[13 seconds](https://status.deepgram.com/incidents/s5h5nk80k8s5) and some open streams were cut.

## The three ways

- **Replay.** The missed audio goes first on the new connection, then live audio. This is the guide's recipe.
- **Second connection.** Live audio goes to the new connection right away. The missed audio goes to another live
  connection, at 1.25 times real time.
- **Batch request.** Live audio goes to the new connection right away. The missed audio goes to the batch endpoint
  as one file.

I ran each of them three times on outages of 3, 10 and 30 seconds. The speech was 75 different English words from a
synthetic voice, one per second, at 16 kHz. I compared each transcript with that of a call that was never cut. A
missing, wrong or extra word counts as an error.

| Outage | Method | Calls with an error | Live speech late by | Missed words complete after |
|---|---|---|---|---|
| 3 s | Replay | 0 of 3 | 2.9 to 3.4 s | 4.1 to 4.9 s |
| 3 s | Second connection | 1 of 3 | on time | 4.8 to 5.5 s |
| 3 s | **Batch request** | 0 of 3 | on time | 2.6 to 3.0 s |
| 10 s | Replay | 0 of 3 | 8.6 to 9.1 s | 9.7 to 10.6 s |
| 10 s | Second connection | 2 of 3 | on time | 10.4 to 11.2 s |
| 10 s | **Batch request** | 0 of 3 | on time | 3.7 to 4.0 s |
| 30 s | Replay | 0 of 3 | 24.2 to 24.9 s | 25.7 s |
| 30 s | Second connection | 0 of 3 | on time | 26.4 to 36.0 s |
| 30 s | **Batch request** | 0 of 3 | on time | 4.0 to 6.6 s |

No method lost a word, and replay made no errors either. What the batch request saves is time.

"Late by" is the delay of the first live word, compared with the call that was never cut. "On time" means that no
live word was more than 0.3 seconds later than in that call. The last column counts from the reconnect.

With replay, the agent catches up slowly. After about 13 more seconds of live speech, the delay was only about 2.5
seconds shorter in every call. That is most of it after a 3 second outage. After a 30 second one, live speech was
still 22 seconds late.

## Phone audio

I ran the same test on a customer describing an insurance claim, in full sentences at 8 kHz. This voice is synthetic
too. I made one call per method for a 3 second outage and one for 10 seconds. None of the six had an error.

With replay, live speech was 5.3 and 10.8 seconds late. With the other two methods it was on time, except for two
words after the 10 second outage. Those came 0.6 to 1.0 seconds late with both. The batch request had the missed
words complete after 2.6 and 3.0 seconds.

## A word cut in half

Live audio on the new connection can start in the middle of a word. I made this happen in every call with the word
list, by starting it 0.1 to 0.3 seconds into a word. At 6 of 9 starting points, the first word came back wrong.
"Jacket" became "kid", and "feather" became "there".

I joined the two transcripts with two rules:

1. Let the missed audio run one second into the live audio, so that it holds the whole word.
2. Use the time Deepgram gives for each word. Keep the missed words that start before live audio does. Drop a live
   word if its middle falls before the end of the last missed word.

With the batch request, this removed all 6 wrong words. With the second connection it left 3 of them in, because
Deepgram put the end of the whole word slightly earlier there.

The margin is thin. In two of the batch calls, the wrong word was dropped by only 0.03 seconds. My words also have
silence between them, and only two of the batch calls were continuous speech. Test the join on your own audio.

## What I would build

1. Keep the audio since the last final transcript.
2. After reconnecting, send live audio on the new connection right away.
3. One second later, send the missed audio as one batch request.
4. Join the two transcripts by time.
5. Hold the agent's reply until the missed words are back, with a time limit. Otherwise a caller who was reading out a
   phone number gets an answer to half of it.

I have not tested step 5. It needs a whole agent and real callers. The batch request is not my idea either. At least
one other provider suggests it for its own API. I measured what it does on Deepgram.

Holding the reply changes what the caller gains. The first answer then waits for the missed words, 2.6 to 6.6 seconds
after the reconnect. Against replay, that saves 1.5 to 4.4 seconds after a 3 second outage, and 19 to 22 seconds after
30 seconds.

None of this helps until the agent notices that the connection is dead. Until then, it hears nothing at all.

## Limits

- One provider, one model (`nova-3`), one day, one machine. The batch times include the upload from my home
  connection, and the slowest 30 second request took 5.4 seconds.
- The counts are small. There are three calls per row in the table and one per cell for phone audio.
- Both voices are synthetic, without noise. Expect more errors from real callers with every method.
- The outage is simulated in my own client. After the cut, it ignores the first connection and opens a new
  one later. I have not built this into an agent framework.
- I ran the three second-connection calls at 30 seconds twice. The first time my script let the live connection go
  quiet, and Deepgram closed it. The second runs have 6 seconds of live speech instead of 15. In one of them the
  missed words took 36 seconds, and I do not know why.
- I measured through a small relay that held the key. The published script connects directly. I have tested that version
  only against a fake server.
- If Deepgram itself is down, the batch endpoint may be down too.

## Reproduce

The [scripts](https://gist.github.com/dorukdumlu/03321cd03017067e29051f4e693bd7ee) need a Deepgram key and Python
with `websockets`. One call at a 10 second outage for each method:

```bash
DEEPGRAM_API_KEY=... python replay.py recipe:7.0:10:.3 second:7.0:10:.3 batch:7.0:10:.3 > out.txt
python summary.py out.txt
```

The numbers in each argument are the cut, the length of the outage, and how far into a one second slot live audio
starts. Each word begins 0.06 to 0.09 seconds into its slot. The whole measurement used about 27 minutes of audio. I
do not share the voice recordings. The scripts that make them with the voices in Windows are included.
