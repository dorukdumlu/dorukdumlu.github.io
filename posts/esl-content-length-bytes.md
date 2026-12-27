---
title: Ğ is two bytes: how one caller's name could drop another call's hangup
date: 2026-12-15
slug: esl-content-length-bytes
status: published
summary: FreeSWITCH's event socket counts Content-Length in bytes. A Node client that sliced by characters would lose the event carrying a Turkish name, the events after it up to the next command reply, and then again at that call's next event, on every call sharing the connection. It never showed up, because nothing in the engine's own data was Turkish. Here is how it fails, why the tests could not see it, and the fix.
description: FreeSWITCH counts Content-Length in bytes. A client counting characters would lose the event with a Turkish name, then the events after it, on every call.
related_prs:
blocked:
related:
  - asr-nonspeech-streaming
  - one-dot-three-bugs
  - count-the-digits
---

In November I reviewed the call engine I built for a Turkish phone-survey agent. One finding was in
the code that reads FreeSWITCH's event socket: it counted characters where the protocol counts bytes.

I have no failed call to show for it. Every value the engine put on a call was ASCII, and I found no
sign in the logs I still have that it ever fired. I am writing it up anyway because of how it
fails. One Turkish letter in one caller's display name would not only break that caller's event. It
would drop the events after it, from any call on the switch, until the next command reply, and that
reply as well. That call's next event would do it again.

## Bytes, not characters

FreeSWITCH talks to the rest of a voice agent over its event socket (ESL). Each message is a block of
headers, a blank line, and a body of exactly `Content-Length` bytes. FreeSWITCH [computes that number
with `strlen`](https://github.com/signalwire/freeswitch/blob/fb5399c99555dcaf145e67702714cf87bb227070/src/mod/event_handlers/mod_event_socket/mod_event_socket.c#L1447-L1452). In ASCII bytes and characters are the same number, so a client can count the wrong one
for months and never see it.

Turkish breaks that. "Ayşe Öztürk" is 11 characters and 14 bytes in UTF-8: ş, Ö and ü each take two.

## Where a Turkish letter could come from

The engine subscribed to events in JSON. In plain-text events FreeSWITCH [URL-encodes header
values, but not an event's own body](https://github.com/signalwire/freeswitch/blob/fb5399c99555dcaf145e67702714cf87bb227070/src/switch_event.c#L1546-L1655): `DETECTED_SPEECH` results and `BACKGROUND_JOB` output arrive as raw
UTF-8, and so do `api` responses. In JSON events the values arrive as they are, in UTF-8.

So the question is what goes into an event. Channel events carry the caller profile, including the
caller and callee names. Some event types
[also carry every variable on the channel](https://github.com/signalwire/freeswitch/blob/fb5399c99555dcaf145e67702714cf87bb227070/src/switch_channel.c#L2759-L2799): answer, hangup,
playback and a few dozen others, but not DTMF or background jobs.

Everything the engine set itself was ASCII: the call UUID, the numbers, the direction, a survey ID.
The one value it did not control was a display name from the carrier. I do not know how often the
carrier sent one with Turkish letters in it, and I found none in the logs I still have.

## What the old parser did

Both ESL connections set the socket to UTF-8 (`socket.setEncoding('utf8')`), appended each chunk to a
string and cut the body with `substring(start, start + contentLength)`. With 14 bytes and 11 characters
in the name, the parser reads three characters past the end of the body. They belong to the next
message.

Which characters, depends on FreeSWITCH's header order. [Command replies](https://github.com/signalwire/freeswitch/blob/fb5399c99555dcaf145e67702714cf87bb227070/src/mod/event_handlers/mod_event_socket/mod_event_socket.c#L2750) start with
`Content-Type`. [Events](https://github.com/signalwire/freeswitch/blob/fb5399c99555dcaf145e67702714cf87bb227070/src/mod/event_handlers/mod_event_socket/mod_event_socket.c#L1452) start with `Content-Length`. So after a Turkish event, the parser eats the start of the next
event's length line:

- The Turkish event's body now ends in "Con", so `JSON.parse` fails and the event is dropped.
- The next event has lost its `Content-Length`, so the parser reads its body as empty. That event is
  dropped too, and its JSON stays in the buffer.
- That leftover JSON runs into the first line of the message after it. If that message is another
  event, its length line is swallowed the same way.

The chain stops at the next message that starts with `Content-Type`: a command reply or an `api`
answer. The leftover JSON runs into its type line, and it is dropped as well.

The inbound connection had no event filter, so it carried every call on the switch. In the script
under Reproduce, call A is answered by Ayşe Öztürk. Calls B and C hang up a moment later. This is what it prints,
shortened:

| Sent | Read as text | Read as bytes |
|---|---|---|
| A: CHANNEL_ANSWER | lost | arrives |
| B: CHANNEL_HANGUP | lost | arrives |
| B: CHANNEL_HANGUP_COMPLETE | lost | arrives |
| reply to a command | lost | arrives |
| A: PLAYBACK_START | lost | arrives |
| C: CHANNEL_HANGUP | lost | arrives |
| reply to a command | lost | arrives |
| C: CHANNEL_HANGUP_COMPLETE | arrives | arrives |

Calls B and C did nothing wrong, and their hangups are gone. The reply ends the first chain. Then call A's next event
carries the same name and starts a second one.

On a busy switch the engine sends commands all the
time, so the chain would usually be short. On a quiet one it runs until the next command.

## What it would have cost

The engine's own code already records what a missing hangup does. A comment from an earlier, unrelated
failure says it in so many words: the dialer "never heard a hangup", and each such call held its seat
for an hour.

Each call also had its own outbound socket, subscribed with `myevents json`. There the event that
carries the name is the answer itself, so the answer is the event that would be lost. The engine
started streaming audio on the answer. Without it, a watchdog hangs up 90 seconds after the call was
set up. The person who picked up would hear silence until then, then a dropped call.

## The lost reply shifts the queue

The inbound client matched replies to commands in order: each reply went to the oldest command still
waiting. The reply at the end of the chain never reached its command. The client had no timeout, so
that caller waited for ever. Every later reply went to the command before its own, until the
connection dropped.

## One more way it could fail

The old parser URL-decoded every header value with `decodeURIComponent`, with no `try`. Once leftover
JSON runs into a header line, that line's value is a piece of JSON. If it holds a `%` not followed by
two hex digits, `decodeURIComponent` throws inside the socket's `data` handler. The engine treated an
uncaught exception as fatal and shut itself down. This follows from the code; I have not seen it.

## Why the tests could not see it

The unit tests ran the client against a mock ESL server. That mock could not have caught this, for
three reasons:

- No test had a body with a non-ASCII letter in it.
- The mock built `Content-Length` with `body.length`, which counts characters. With a Turkish body,
  client and mock would have made the same mistake.
- The mock wrote events with `Content-Type` first. FreeSWITCH writes `Content-Length` first, and that
  order is what makes one bad event take the next ones with it.

The fix added a reply with Turkish letters to the mock, with `Content-Length` from
`Buffer.byteLength(body)`, followed by a second reply. That test fails on the old client.

## The fix

**Read bytes, decode late.** The new reader keeps a `Buffer` and sets no encoding on the socket. It
finds the blank line, reads `Content-Length` from the headers and waits until that many bytes are in.
Only then does it decode the body as UTF-8.

**One reader for both connections.** The inbound and outbound clients had two copies of the same
parser. Both now use one `EslFrameReader`, so a fix cannot land in one and miss the other.

**A timeout on every command.** A command that gets no reply in 15 seconds is rejected, so its caller
is not left waiting. The entry stays in the queue, so a reply that turns up late is matched to it and
dropped. The test covers the rejection, not the late reply.

**Header values that do not decode stay as they are.** A bare `%` no longer throws.

The reader has five unit tests. They cover a Turkish body before a second message, a letter cut
between two chunks and a body that arrives in pieces after a CRLF header block. The last two cover a
reset and header decoding. The full suite of 5,755 tests passed with the change.

## What the timeout does not fix

A reply that is truly lost, not late, still shifts the queue. The timeout only stops the caller from
waiting. While replies are matched by order, one lost reply moves every later reply to the wrong
command.

The engine already sent its originates with `bgapi` and its own `Job-UUID`, and matched the
`BACKGROUND_JOB` result by that ID. The immediate reply to `bgapi` still went through the ordered
queue, though it carries a `Job-UUID` header too. Matching on that header would take those replies
out of the queue entirely.

## What to check

- Grep your ESL client for `setEncoding` and for `substring` or `slice` on the receive buffer.
- Look at how your mock server computes `Content-Length`, and in what order it writes the headers. A
  mock that uses `.length` and puts `Content-Type` first will pass a client with this bug.
- If you subscribe to JSON events, treat every channel event as carrying names you do not control.
- Search your logs for failures to parse JSON events. In this client every lost event logged a warning
  on the inbound connection. The outbound socket logged only the first, at debug level, so it was
  invisible there. The lost reply logged nothing.
- Splitting a letter across two TCP chunks is a separate trap. `setEncoding('utf8')` handles it.
  Calling `toString()` on each chunk does not.

## Limits

I found this in a code review, not from a failed call. The review rated it possible and did not
measure how often it fired; I have not measured it either. I do not know how often the carrier sent a
display name with Turkish letters. The header order and the encoding rules come from FreeSWITCH's
source. The chain of lost events comes from a parser written like the old one, not from a live switch.
The names in the examples are made up.

## Reproduce

Save this as `esl-repro.js` and run `node esl-repro.js` (Node 18 or later). It needs no FreeSWITCH.

```js
// One inbound ESL connection carries events for every call on the switch.
// Call A is answered by someone whose display name has Turkish letters; calls B and C hang up a moment later.
// FreeSWITCH frames events with Content-Length first and command replies with Content-Type first,
// and Content-Length counts bytes.
const ev = (name, call, extra = {}) => JSON.stringify({ 'Event-Name': name, 'Unique-ID': call, ...extra });
const event = (body) => `Content-Length: ${Buffer.byteLength(body)}\nContent-Type: text/event-json\n\n${body}`;
const reply = 'Content-Type: command/reply\nReply-Text: +OK\n\n';

const name = { 'Caller-Callee-ID-Name': 'Ayşe Öztürk' };   // on every channel event of call A
const sent = [
  ['A: CHANNEL_ANSWER', event(ev('CHANNEL_ANSWER', 'A', name))],
  ['B: CHANNEL_HANGUP', event(ev('CHANNEL_HANGUP', 'B', { 'Hangup-Cause': 'NORMAL_CLEARING' }))],
  ['B: CHANNEL_HANGUP_COMPLETE', event(ev('CHANNEL_HANGUP_COMPLETE', 'B'))],
  ['reply to a command', reply],
  ['A: PLAYBACK_START', event(ev('PLAYBACK_START', 'A', name))],
  ['C: CHANNEL_HANGUP', event(ev('CHANNEL_HANGUP', 'C', { 'Hangup-Cause': 'NORMAL_CLEARING' }))],
  ['reply to a command', reply],
  ['C: CHANNEL_HANGUP_COMPLETE', event(ev('CHANNEL_HANGUP_COMPLETE', 'C'))],
];

function parse(input, asText) {   // asText: setEncoding('utf8') and string slicing, as the old client did
  const seen = [];
  let buf = asText ? input.toString('utf8') : input;
  const headersOf = (block) => {
    const h = {};
    for (const line of block.split('\n')) {
      const i = line.indexOf(':');
      if (i > 0) h[line.slice(0, i).trim()] = line.slice(i + 1).trim();
    }
    return h;
  };
  for (;;) {
    const end = buf.indexOf('\n\n'); if (end === -1) break;
    const h = headersOf(asText ? buf.slice(0, end) : buf.subarray(0, end).toString('utf8'));
    const len = parseInt(h['Content-Length'] || '0', 10);
    if (buf.length < end + 2 + len) break;
    const body = asText ? buf.slice(end + 2, end + 2 + len) : buf.subarray(end + 2, end + 2 + len).toString('utf8');
    buf = asText ? buf.slice(end + 2 + len) : buf.subarray(end + 2 + len);
    const type = h['Content-Type'] || '';
    if (type === 'text/event-json') {
      try { const e = JSON.parse(body); seen.push(`${e['Unique-ID']}: ${e['Event-Name']}`); }
      catch { seen.push('lost: JSON.parse failed'); }
    } else if (type === 'command/reply') seen.push('reply to a command');
    else seen.push('lost: no Content-Type');
  }
  return seen;
}

const wire = Buffer.from(sent.map(([, m]) => m).join(''));
console.log('sent    :', sent.map(([name]) => name));
console.log('as text :', parse(wire, true));
console.log('as bytes:', parse(wire, false));
```

What stays with me is how ordinary the bug is. There is no race in it and no load. The word `length`
meant bytes on one side of a socket and characters on the other, and the test double agreed with the
client. The engine got away with it because its own data happened to be ASCII. If your agent hears
names with ç, ñ, ü or ø, the check takes five minutes. Send your client an event with one of those
letters in a name, then another call's hangup, and see whether the hangup arrives.
