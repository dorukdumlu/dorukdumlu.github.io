# Writing rules

Every post makes one claim, backs it with a measurement, says where the measurement stops, and shows how
to repeat it when the data allows. The reader is a voice-AI engineer or someone hiring one. They will
check the numbers.

Drafts may start with an AI model. These rules keep the text plain and the claims checkable. Run
`python scripts/lint_prose.py` before every commit to a draft. The lint catches the mechanical tells;
the rest of this file is for a human read.

The reference for tone is
[One dot, three bugs](blog/one-dot-three-bugs/index.html): plain, first person, measured, with a
"What to check" line the reader can act on.

## Voice

**First person.** "I measured", "I listened", "I could not tell". Never refer to myself in the third
person.

> Bad: The clips were reviewed by a native Turkish speaker.
> Good: I listened to the clips.

**Check every "who did what" against the source.** Who listened, who labelled, who wrote the rule, who
ran the test. If the notes say a script labelled it, do not write "I labelled it by hand".

> Bad: I hand-labelled 201 clips.
> Good: 201 segments passed one of these rules. I listened to the disagreements by hand, and then to a
> random sample of 30 of the 201 automatic labels.

**No unearned social lines.** No thanks, no "happy to help", no "hope this helps", no "feel free to
reach out". One plain invitation at the end is fine when it asks for something specific.

> Bad: Thanks for reading! Feel free to reach out if you have questions.
> Good: If you build voice agents in a language that writes ordinals with a dot, I would like to know
> what your pipeline does with "3.".

## Claims

**No claim broader than the data.** Name the sample, the model and the condition. If it held on 30
clips of survey answers, do not write about "phone audio" in general.

> Bad: Whisper hallucinates on phone calls.
> Good: In 3 of 30 automatic labels, both Whisper models wrote a confident sentence where I could not
> tell what the caller said.

**Numbers carry their denominator.** "3 of 30", not "10%" alone. A percentage is fine next to its
count: "3 of 30 is 10%".

**Small samples get an interval.** Under about 100 items, give a 95% interval (Wilson for a proportion)
or say plainly that the count is too small to be a rate.

> Bad: The filter catches 100% of bad labels.
> Good: It never agreed with turbo when turbo was wrong (0 of 3). The counts are small, so this is an
> indication, not a measured rate.

**Say what broke.** Every result has a "broken" column or sentence. If a change fixed 270 cases and
broke 6, both numbers go in the same table.

**No hedge pairs.** "Arguably", "a judgement call", "to some extent", "it could be argued". Either give
the number or drop the claim.

> Bad: This is arguably a judgement call, but agreement is somewhat unreliable here.
> Good: Agreement between them is not two independent opinions.

**No over-claims.** "Clearly", "obviously", "proves". A sample shows something; say what and how often.

## Sentences

**Plain words.** "Use", not "leverage". "Show", not "showcase". "Important" only with the reason.

**Short sentences, one idea each.** The lint flags sentences over 30 words and paragraphs over 6
sentences.

> Bad: I ran a third model with a different architecture on the 51 checked clips and the 7 unintelligible
> ones: wav2vec2 XLS-R 300M fine-tuned on Turkish Common Voice, greedy CTC decoding, no language model,
> audio upsampled from 8 to 16 kHz.
> Good: I ran a third model with a different architecture on the 51 checked clips and the 7
> unintelligible ones. The model is wav2vec2 XLS-R 300M fine-tuned on Turkish Common Voice, with greedy
> CTC decoding, no language model, and audio upsampled from 8 to 16 kHz.

**No em dashes.** Use a full stop, a comma, a colon or brackets. An en dash inside a range ("21–49") is
fine.

> Bad: The rule passed — but only on read speech.
> Good: The rule passed on read speech. On phone audio it failed 3 of 30 times.

## Structure

**No signposting.** No "Three findings stood out", "Let's dive in", "In this post I will", "Here's the
thing". Start with the case.

> Bad: Let's dive into three key findings from my analysis.
> Good: Give a Turkish voice agent this line: "Kartınızın 3. taksiti yarın ödenecek."

**Sections open with the finding, not a question.** Headings state what the section is about or what
it shows. No rhetorical question as a heading or as the first sentence of a section.

> Bad: ## Does a model from another family help?
> Good: ## A third model from another family

**No bold claims inside sentences.** Bold is for a short lead-in label at the start of a paragraph or
list item ("**What to check:**", "**Fix it where it is first misread.**"). Never to stress a claim
mid-sentence.

**No rule-of-three for rhythm.** "Fast, reliable, and scalable" is three claims with no evidence. Keep the
one you measured. A list of three is fine when there are three things: three bugs, three layers.

**No "not just X but Y".** Say Y.

> Bad: This is not just a Turkish problem but a global one.
> Good: German, Danish, Norwegian, Finnish, Czech and Hungarian also write ordinals with a dot.

**No summary paragraph that repeats the post,** and no "Conclusion", "Summary", "Key takeaways" or "In
conclusion". If the post needs a closing section, make it concrete: what I would do now, what to check,
or a table of where each fix is.

**No generic closing advice.** "Always test your models", "data quality matters". If the advice is not
specific to what this post measured, cut it.

> Bad: In the end, it's crucial to always validate your data.
> Good: Have a person listen to a random sample of the automatic labels, every time. Without the 30-clip
> check I would not have known any of this.

**No emoji.** None.

## Required sections

Every post ends with:

1. **`## Limits`**: sample size, who or what labelled it, selection bias, what the data does not
   cover, and anything I found wrong in my own earlier numbers.
2. **`## Reproduce`**, where the data allows: the repository, the command and the commit. When the data
   cannot be shared (real callers' voices, client data), set `no_repro: <reason>` in the front matter
   and describe the method precisely enough to repeat on other data.

## Privacy and claims about others

- No client names. Write "a voice survey agent", not who it was for.
- No private data: no caller audio, no phone numbers, no transcripts that could identify someone.
- A post about an open pull request is published only after the PR merges, or after the maintainers
  decide on it. Frame upstream fixes as measured fixes, not as criticism of the project.
- No product or job-application context that is not public.

## Before publishing

- Doruk rewrites the intro and the closing paragraph in his own words.
- Every number is checked against its source file once more, and the source is named in the draft's
  `notes:`.
- `blocked:` in the front matter is empty.
- The lint is clean, or every `<!-- lint: allow ... -- reason -->` has a reason that a reader would
  accept.

## What the lint checks

`python scripts/lint_prose.py` checks `drafts/**/*.md` and `posts/**/*.md` by default, or any `.md` or
`.html` path given. For HTML it reads only visible text outside `<head>`, `<pre>`, `<code>` and tables.
It prints `path:line: rule: message` and exits 1 on any finding.

| rule | flags |
|---|---|
| `banned` | words and phrases in `scripts/banned_phrases.txt` (AI vocabulary, signposting, hedges, over-claims, social lines, third-person self-reference). Edit that file to change the list. |
| `em-dash` | `—`, ` -- `, or a spaced en dash |
| `not-just-but` | "not just/only/merely X but Y" |
| `question-heading` | a heading that ends with `?` |
| `rhetorical-opener` | a section whose first sentence is a question |
| `bold-claim` | bold text that is not a lead-in label at the start of a paragraph or list item |
| `triplet` | three adjectives in a row ("reliable, scalable, and efficient") |
| `summary-section` | a heading such as Conclusion, Summary, TL;DR, Key takeaways |
| `emoji` | any emoji |
| `long-sentence` | more than 30 words |
| `long-paragraph` | more than 6 sentences |
| `bare-percent` | a percentage with no "N of M" or "N/M" in the same or a neighbouring sentence (confidence levels such as "95% interval" are skipped) |
| `limits-section` | a markdown post with no `## Limits` and no `no_limits:` |
| `repro-section` | a markdown post with no `## Reproduce` and no `no_repro:` |
| `front-matter` | missing or malformed `title`, `date`, `slug`, `status`, `summary` |

Not checked by the lint, so check by reading: who-did-what claims, claims broader than the data,
missing intervals, rule-of-three lists that are not adjectives, generic closing advice, and whether
the post has one claim.

To keep a flagged sentence (for example a quotation, or a split that would move a count away from its
condition), put this on its own line above the paragraph:

```
<!-- lint: allow long-sentence -- splitting it separates the count from its condition -->
```

The renderer drops these comments from the HTML.
