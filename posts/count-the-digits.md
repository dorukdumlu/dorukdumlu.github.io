---
title: Count the digits before you answer: 11 of 165 numbers cut in half, then 1
date: 2026-12-27
slug: count-the-digits
status: published
summary: Callers pause in the middle of long numbers, and a voice agent that waits half a second talks over them. An agent that knows how many digits to expect waits for the rest, without making the caller sit through a full second after every number.
description: A voice agent cut 11 of 165 long Turkish numbers in half. Counting the expected digits brought that to 0 or 1, with less waiting.
related_prs:
stats:
  - 11 of 165 | long numbers cut in half with 0.5 s of silence
  - 0 and 1 of 165 | cut when the agent counts digits, in two rounds
  - 0.58 s | average wait after a number when it counts, 0.89 s with a fixed rule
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

<!-- lint: allow long-sentence -- markup for a figure, not prose -->
<figure class="fig">
<svg class="wide" viewBox="0 0 640 230" role="img" aria-labelledby="figp"><title id="figp">Waveform of the order number: three digits, a pause of one second, then six more digits. The recognizer ends the turn 0.23 seconds before the caller goes on.</title><rect x="129.8" y="68" width="181.3" height="112" fill="var(--paper)"/><rect x="0.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="5.3" y="121.7" width="3.7" height="4.6" rx="1.6" fill="var(--violet)"/><rect x="10.7" y="107.2" width="3.7" height="33.6" rx="1.6" fill="var(--violet)"/><rect x="16.0" y="86.4" width="3.7" height="75.2" rx="1.6" fill="var(--violet)"/><rect x="21.3" y="79.7" width="3.7" height="88.7" rx="1.6" fill="var(--violet)"/><rect x="26.7" y="78.0" width="3.7" height="92.0" rx="1.6" fill="var(--violet)"/><rect x="32.0" y="94.2" width="3.7" height="59.7" rx="1.6" fill="var(--violet)"/><rect x="37.3" y="117.3" width="3.7" height="13.5" rx="1.6" fill="var(--violet)"/><rect x="42.7" y="112.8" width="3.7" height="22.5" rx="1.6" fill="var(--violet)"/><rect x="48.0" y="100.2" width="3.7" height="47.6" rx="1.6" fill="var(--violet)"/><rect x="53.3" y="93.2" width="3.7" height="61.5" rx="1.6" fill="var(--violet)"/><rect x="58.7" y="102.5" width="3.7" height="43.1" rx="1.6" fill="var(--violet)"/><rect x="64.0" y="115.9" width="3.7" height="16.3" rx="1.6" fill="var(--violet)"/><rect x="69.3" y="98.6" width="3.7" height="50.8" rx="1.6" fill="var(--violet)"/><rect x="74.7" y="92.9" width="3.7" height="62.3" rx="1.6" fill="var(--violet)"/><rect x="80.0" y="103.8" width="3.7" height="40.4" rx="1.6" fill="var(--violet)"/><rect x="85.3" y="121.7" width="3.7" height="4.7" rx="1.6" fill="var(--violet)"/><rect x="90.7" y="120.3" width="3.7" height="7.4" rx="1.6" fill="var(--violet)"/><rect x="96.0" y="114.5" width="3.7" height="18.9" rx="1.6" fill="var(--violet)"/><rect x="101.3" y="106.1" width="3.7" height="35.7" rx="1.6" fill="var(--violet)"/><rect x="106.7" y="107.3" width="3.7" height="33.3" rx="1.6" fill="var(--violet)"/><rect x="112.0" y="107.7" width="3.7" height="32.5" rx="1.6" fill="var(--violet)"/><rect x="117.3" y="108.3" width="3.7" height="31.5" rx="1.6" fill="var(--violet)"/><rect x="122.7" y="108.1" width="3.7" height="31.9" rx="1.6" fill="var(--violet)"/><rect x="128.0" y="119.4" width="3.7" height="9.3" rx="1.6" fill="var(--violet)"/><rect x="133.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="138.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="144.0" y="120.8" width="3.7" height="6.5" rx="1.6" fill="#7a746b"/><rect x="149.3" y="120.0" width="3.7" height="8.0" rx="1.6" fill="#7a746b"/><rect x="154.7" y="122.1" width="3.7" height="3.9" rx="1.6" fill="#7a746b"/><rect x="160.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="165.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="170.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="176.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="181.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="186.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="192.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="197.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="202.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="208.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="213.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="218.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="224.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="229.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="234.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="240.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="245.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="250.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="256.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="261.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="266.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="272.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="277.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="282.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="288.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="293.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="298.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="304.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="#7a746b"/><rect x="309.3" y="115.0" width="3.7" height="18.1" rx="1.6" fill="var(--violet)"/><rect x="314.7" y="82.5" width="3.7" height="82.9" rx="1.6" fill="var(--violet)"/><rect x="320.0" y="82.5" width="3.7" height="83.0" rx="1.6" fill="var(--violet)"/><rect x="325.3" y="98.8" width="3.7" height="50.4" rx="1.6" fill="var(--violet)"/><rect x="330.7" y="118.9" width="3.7" height="10.2" rx="1.6" fill="var(--violet)"/><rect x="336.0" y="114.7" width="3.7" height="18.7" rx="1.6" fill="var(--violet)"/><rect x="341.3" y="115.3" width="3.7" height="17.5" rx="1.6" fill="var(--violet)"/><rect x="346.7" y="101.4" width="3.7" height="45.2" rx="1.6" fill="var(--violet)"/><rect x="352.0" y="102.5" width="3.7" height="43.1" rx="1.6" fill="var(--violet)"/><rect x="357.3" y="109.6" width="3.7" height="28.8" rx="1.6" fill="var(--violet)"/><rect x="362.7" y="112.9" width="3.7" height="22.1" rx="1.6" fill="var(--violet)"/><rect x="368.0" y="92.1" width="3.7" height="63.9" rx="1.6" fill="var(--violet)"/><rect x="373.3" y="83.4" width="3.7" height="81.3" rx="1.6" fill="var(--violet)"/><rect x="378.7" y="100.4" width="3.7" height="47.3" rx="1.6" fill="var(--violet)"/><rect x="384.0" y="120.5" width="3.7" height="7.0" rx="1.6" fill="var(--violet)"/><rect x="389.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="394.7" y="112.0" width="3.7" height="24.0" rx="1.6" fill="var(--violet)"/><rect x="400.0" y="110.4" width="3.7" height="27.1" rx="1.6" fill="var(--violet)"/><rect x="405.3" y="109.0" width="3.7" height="30.0" rx="1.6" fill="var(--violet)"/><rect x="410.7" y="114.5" width="3.7" height="19.0" rx="1.6" fill="var(--violet)"/><rect x="416.0" y="119.7" width="3.7" height="8.5" rx="1.6" fill="var(--violet)"/><rect x="421.3" y="116.9" width="3.7" height="14.2" rx="1.6" fill="var(--violet)"/><rect x="426.7" y="122.7" width="3.7" height="2.7" rx="1.6" fill="var(--violet)"/><rect x="432.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="437.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="442.7" y="119.3" width="3.7" height="9.4" rx="1.6" fill="var(--violet)"/><rect x="448.0" y="116.0" width="3.7" height="16.1" rx="1.6" fill="var(--violet)"/><rect x="453.3" y="99.8" width="3.7" height="48.5" rx="1.6" fill="var(--violet)"/><rect x="458.7" y="93.5" width="3.7" height="61.0" rx="1.6" fill="var(--violet)"/><rect x="464.0" y="89.2" width="3.7" height="69.6" rx="1.6" fill="var(--violet)"/><rect x="469.3" y="103.4" width="3.7" height="41.1" rx="1.6" fill="var(--violet)"/><rect x="474.7" y="119.5" width="3.7" height="8.9" rx="1.6" fill="var(--violet)"/><rect x="480.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="485.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="490.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="496.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="501.3" y="122.5" width="3.7" height="3.0" rx="1.6" fill="var(--violet)"/><rect x="506.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="512.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="517.3" y="109.7" width="3.7" height="28.6" rx="1.6" fill="var(--violet)"/><rect x="522.7" y="100.2" width="3.7" height="47.7" rx="1.6" fill="var(--violet)"/><rect x="528.0" y="112.4" width="3.7" height="23.3" rx="1.6" fill="var(--violet)"/><rect x="533.3" y="120.9" width="3.7" height="6.2" rx="1.6" fill="var(--violet)"/><rect x="538.7" y="118.3" width="3.7" height="11.4" rx="1.6" fill="var(--violet)"/><rect x="544.0" y="106.7" width="3.7" height="34.7" rx="1.6" fill="var(--violet)"/><rect x="549.3" y="104.5" width="3.7" height="39.0" rx="1.6" fill="var(--violet)"/><rect x="554.7" y="101.1" width="3.7" height="45.8" rx="1.6" fill="var(--violet)"/><rect x="560.0" y="104.9" width="3.7" height="38.2" rx="1.6" fill="var(--violet)"/><rect x="565.3" y="108.4" width="3.7" height="31.2" rx="1.6" fill="var(--violet)"/><rect x="570.7" y="113.9" width="3.7" height="20.2" rx="1.6" fill="var(--violet)"/><rect x="576.0" y="119.9" width="3.7" height="8.2" rx="1.6" fill="var(--violet)"/><rect x="581.3" y="122.2" width="3.7" height="3.5" rx="1.6" fill="var(--violet)"/><rect x="586.7" y="118.9" width="3.7" height="10.1" rx="1.6" fill="var(--violet)"/><rect x="592.0" y="112.4" width="3.7" height="23.2" rx="1.6" fill="var(--violet)"/><rect x="597.3" y="116.2" width="3.7" height="15.6" rx="1.6" fill="var(--violet)"/><rect x="602.7" y="121.2" width="3.7" height="5.7" rx="1.6" fill="var(--violet)"/><rect x="608.0" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="613.3" y="117.9" width="3.7" height="12.2" rx="1.6" fill="var(--violet)"/><rect x="618.7" y="115.5" width="3.7" height="17.0" rx="1.6" fill="var(--violet)"/><rect x="624.0" y="120.4" width="3.7" height="7.1" rx="1.6" fill="var(--violet)"/><rect x="629.3" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="634.7" y="122.8" width="3.7" height="2.4" rx="1.6" fill="var(--violet)"/><g font-size="17" fill="var(--ink)" lang="tr"><text x="0" y="60">yedi yüz otuz üç</text><text x="311.1" y="60">dokuz yüz altmış iki, sıfır on sekiz</text></g><g font-size="16" fill="var(--muted)"><text x="220.5" y="200" text-anchor="middle">1.0 s of silence</text><text x="0.0" y="224" text-anchor="start">0 s</text><text x="177.8" y="224" text-anchor="middle">1 s</text><text x="355.6" y="224" text-anchor="middle">2 s</text><text x="533.3" y="224" text-anchor="middle">3 s</text></g><line x1="270.2" x2="270.2" y1="23" y2="180" stroke="#ff9ac8" stroke-width="2"/><text x="270.2" y="17" font-size="17" font-weight="600" fill="#ff9ac8" text-anchor="middle">the agent starts talking</text></svg>
<svg class="tall" viewBox="0 0 300 237" role="img" aria-labelledby="figp2"><title id="figp2">Waveform of the order number: three digits, a pause of one second, then six more digits. The recognizer ends the turn 0.23 seconds before the caller goes on.</title><rect x="60.8" y="81" width="85.0" height="112" fill="var(--paper)"/><rect x="0.0" y="135.1" width="3.4" height="3.8" rx="1.6" fill="var(--violet)"/><rect x="5.0" y="105.3" width="3.4" height="63.4" rx="1.6" fill="var(--violet)"/><rect x="10.0" y="91.0" width="3.4" height="92.0" rx="1.6" fill="var(--violet)"/><rect x="15.0" y="112.3" width="3.4" height="49.4" rx="1.6" fill="var(--violet)"/><rect x="20.0" y="116.9" width="3.4" height="40.3" rx="1.6" fill="var(--violet)"/><rect x="25.0" y="109.5" width="3.4" height="55.1" rx="1.6" fill="var(--violet)"/><rect x="30.0" y="115.9" width="3.4" height="42.3" rx="1.6" fill="var(--violet)"/><rect x="35.0" y="109.6" width="3.4" height="54.9" rx="1.6" fill="var(--violet)"/><rect x="40.0" y="133.7" width="3.4" height="6.5" rx="1.6" fill="var(--violet)"/><rect x="45.0" y="121.7" width="3.4" height="30.6" rx="1.6" fill="var(--violet)"/><rect x="50.0" y="120.2" width="3.4" height="33.5" rx="1.6" fill="var(--violet)"/><rect x="55.0" y="120.9" width="3.4" height="32.2" rx="1.6" fill="var(--violet)"/><rect x="60.0" y="133.2" width="3.4" height="7.7" rx="1.6" fill="var(--violet)"/><rect x="65.0" y="134.3" width="3.4" height="5.4" rx="1.6" fill="#7a746b"/><rect x="70.0" y="133.6" width="3.4" height="6.8" rx="1.6" fill="#7a746b"/><rect x="75.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="80.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="85.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="90.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="95.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="100.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="105.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="110.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="115.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="120.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="125.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="130.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="135.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="140.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="#7a746b"/><rect x="145.0" y="102.6" width="3.4" height="68.7" rx="1.6" fill="var(--violet)"/><rect x="150.0" y="100.9" width="3.4" height="72.3" rx="1.6" fill="var(--violet)"/><rect x="155.0" y="129.0" width="3.4" height="16.0" rx="1.6" fill="var(--violet)"/><rect x="160.0" y="118.1" width="3.4" height="37.9" rx="1.6" fill="var(--violet)"/><rect x="165.0" y="117.9" width="3.4" height="38.2" rx="1.6" fill="var(--violet)"/><rect x="170.0" y="110.4" width="3.4" height="53.3" rx="1.6" fill="var(--violet)"/><rect x="175.0" y="101.8" width="3.4" height="70.3" rx="1.6" fill="var(--violet)"/><rect x="180.0" y="134.1" width="3.4" height="5.8" rx="1.6" fill="var(--violet)"/><rect x="185.0" y="123.9" width="3.4" height="26.1" rx="1.6" fill="var(--violet)"/><rect x="190.0" y="123.9" width="3.4" height="26.3" rx="1.6" fill="var(--violet)"/><rect x="195.0" y="130.8" width="3.4" height="12.3" rx="1.6" fill="var(--violet)"/><rect x="200.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="205.0" y="133.1" width="3.4" height="7.8" rx="1.6" fill="var(--violet)"/><rect x="210.0" y="116.8" width="3.4" height="40.4" rx="1.6" fill="var(--violet)"/><rect x="215.0" y="103.6" width="3.4" height="66.8" rx="1.6" fill="var(--violet)"/><rect x="220.0" y="120.0" width="3.4" height="34.1" rx="1.6" fill="var(--violet)"/><rect x="225.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="230.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="var(--violet)"/><rect x="235.0" y="135.7" width="3.4" height="2.6" rx="1.6" fill="var(--violet)"/><rect x="240.0" y="125.2" width="3.4" height="23.6" rx="1.6" fill="var(--violet)"/><rect x="245.0" y="116.8" width="3.4" height="40.5" rx="1.6" fill="var(--violet)"/><rect x="250.0" y="132.1" width="3.4" height="9.8" rx="1.6" fill="var(--violet)"/><rect x="255.0" y="118.2" width="3.4" height="37.7" rx="1.6" fill="var(--violet)"/><rect x="260.0" y="115.4" width="3.4" height="43.2" rx="1.6" fill="var(--violet)"/><rect x="265.0" y="123.3" width="3.4" height="27.5" rx="1.6" fill="var(--violet)"/><rect x="270.0" y="133.6" width="3.4" height="6.9" rx="1.6" fill="var(--violet)"/><rect x="275.0" y="127.2" width="3.4" height="19.5" rx="1.6" fill="var(--violet)"/><rect x="280.0" y="130.5" width="3.4" height="13.0" rx="1.6" fill="var(--violet)"/><rect x="285.0" y="131.9" width="3.4" height="10.1" rx="1.6" fill="var(--violet)"/><rect x="290.0" y="129.8" width="3.4" height="14.3" rx="1.6" fill="var(--violet)"/><rect x="295.0" y="135.8" width="3.4" height="2.4" rx="1.6" fill="var(--violet)"/><g font-size="14" fill="var(--ink)" lang="tr"><text x="0" y="73">yedi yüz otuz üç</text><text x="145.8" y="54">dokuz yüz altmış iki,</text><text x="145.8" y="73">sıfır on sekiz</text></g><g font-size="13" fill="var(--muted)"><text x="103.3" y="210" text-anchor="middle">1.0 s of silence</text><text x="0.0" y="231" text-anchor="start">0 s</text><text x="83.3" y="231" text-anchor="middle">1 s</text><text x="166.7" y="231" text-anchor="middle">2 s</text><text x="250.0" y="231" text-anchor="middle">3 s</text></g><line x1="126.7" x2="126.7" y1="20" y2="193" stroke="#ff9ac8" stroke-width="2"/><text x="126.7" y="14" font-size="14" font-weight="600" fill="#ff9ac8" text-anchor="middle">the agent starts talking</text></svg>
<figcaption>The order number as it was recorded. nova-3, set to 0.5 s of silence, ended the turn at the pink line, 0.23 s before the caller went on. An agent that expects nine digits has three of them there, and waits. Recording: <a href="https://huggingface.co/datasets/ThinkVoiceAI/ThinkVoice-Santral">ThinkVoice-Santral</a>, CC BY 4.0.</figcaption>
</figure>

You can make the agent wait longer. Then it also waits longer after every "evet" (*yes*), and the whole call feels
slow. But an agent that asked for a nine-digit number and got three digits does not have to guess from the silence. The
caller is not done.

So I tried it: let the agent count.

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

Smart Turn answers fast: in about nine of ten turns it needs only 0.2 seconds of silence. On numbers it is no better than plain
silence. "Yedi yüz otuz üç" is a complete number and it can sound like one. The model has no way to know that six digits
are missing.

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

Counting is 0.31 seconds faster than the fixed second (95% interval 0.24 to 0.36). It may also cut fewer numbers, but 1
against 4 over two rounds is too few to tell.

The last row is what happens when somebody types the wrong length into the config. No extra numbers are cut, but in 3 of
4 turns the caller sits through the full 2 seconds. That is why the length belongs next to the question that asks for
the number, and not in a global setting.

Counting has a useful side effect. In about 8 of the 165 turns the 2 seconds ran out and digits were still missing.
In some of them the caller had said everything and nova-3 had dropped a digit. Without counting, the agent would have
gone on with a wrong number. With it, the agent can ask for the last digits again.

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
- Some Turkish words [fit two numbers](/blog/long-numbers-agreement/#the-same-words-two-numbers), and then the digit
  count can be wrong.
- Smart Turn is unsteady when it is unsure. In 7 of 80 cases its answer changed when the audio started up to 32
  milliseconds earlier or later. I repeated the comparison with three changes to the audio, and the order did not change.

## Reproduce

Everything is in the `streaming` folder of [santral-numbers](https://github.com/dorukdumlu/santral-numbers), commit
`8ffea1d`: `WAIT.md`, `SMART.md` and `LENGTH.md`, with the rules I committed before each run. You need a Deepgram key for the nova-3
streams. Smart Turn runs on a CPU, but the comparison uses the words from those streams.

If you run a phone agent, I would like to know how long yours waits after a number.
