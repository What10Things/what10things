# Video critique and production feedback

Every cut intended for posting gets its own screening. A shorter edit can lose the line that makes a visual payoff work. Review each platform edition on its own timeline, even when it shares shots with another cut. Use the existing production agent, encoded video, FFmpeg and Git. The reviewer owns the verdict and the producer owns any repair.

## Review the cut

1. **Start with the viewer.** Write the promise of this particular video in one sentence. For an explainer, what will the viewer understand? For a skit, what expectation makes the punchline land? For a sleep film, what listening experience does the opening promise?
2. **Screen independently of the plan.** Play the final cut in sequence at phone size where possible. Record what you think is happening before checking the script. Revisit the opening, the first answer, turning points, joins, payoff and end card. Sample long-form work at every chapter boundary and use continuous audio analysis for jumps and silence. Scope any claims to the portions inspected.
3. **Separate what you can see, hear and measure.** Use muted picture for shot meaning, isolated sound for dialogue and mix, and combined playback for timing. Cross-check factual claims, visual geometry and archive context against the sources. Save the exact encode hash, actual method, inspected portions and evidence gaps. A contact sheet cannot establish lip sync or comic timing. Transcription can confirm words while voice performance remains unobserved.
4. **Record strengths worth repeating and weaknesses worth changing.** For each, give an edition-local time, observable detail, likely viewer effect, responsible role and specific action. A viewer effect is an editorial judgement until audience evidence exists. If one side has no defensible finding, say what was checked. Keep a flaw from a discarded cut attached to that cut's hash.
5. **Decide.** A wrong material claim, misleading picture, omitted payoff, missing required rights evidence or inaudible essential line calls for a repair before posting. Record the held cut, fix the same episode and review the new bytes. A small layout improvement or a hypothesis about pacing can go into the next applicable brief. Use the existing technical and platform requirements alongside this editorial judgement.

| Production role | What to look for in the finished cut |
| --- | --- |
| Research | Can the source support the precise words, quantity, chart or archive identification? Is a reconstruction identified where it matters? |
| Script | Can a first-time viewer say what was promised? Does each exchange add information or change an expectation? Does the ending deliver? |
| Director | Does the opening image work with the opening line? On a spoken action, can you see the action? Does each return to a shot advance the moment? |
| Set design | Does the location help explain the scene? Check scale, perspective, contrast, framing, props and room for captions on a phone. |
| Animation and performance | Do motion, object contact, eyelines, reactions and mouth movement suit the line? For host-led pieces, check that listening looks engaged. |
| Sound | Check voice identity, delivery, pauses, pronunciation and intelligibility against music and effects. Record listening conditions. |
| Edit | Check pacing, long holds, transitions, cutaways and callbacks. Does the shorter cut retain enough setup to understand each reveal? |
| Captions and packaging | Can a viewer read the critical word, value and unit while the action is visible? Does the opening deliver the title or cover promise? |

For a comedy scene, protect the setup, reaction and timing that make the payoff work. For a chaptered sleep video, inspect voice, sustained loudness, transitions, interruptions and repetition over long stretches. For a historical dialogue, inspect the hosts' performances and whether each cutaway shows the named action. Apply a book-series lesson elsewhere only when the evidence and format support it.

## Carry findings into the next brief

Keep one short active file per series under `briefs/`. Each instruction has a role, a specific direction, an observable test, a stable ID and a reference to the finding that prompted it. The [current book-series instructions](briefs/what10things-books.json) are a working example.

- Before drafting, take the snapshot below and give each affected role its instruction and test. Include relevant directions in the actual script assignment, storyboard, asset request, sound plan or edit brief. For a series starting from scratch, create a brief with its series ID and an empty instructions array. The first screening supplies its evidence.
- At screening, check every incoming instruction. Record `met` or `missed` with the actual time and evidence, `not-applicable` with the reason, or `unverified` with the missing evidence. A missed trial can still produce a publishable film. A material defect must be repaired.
- Keep a successful technique when the evidence supports it. Pick the most consequential correctable weakness for a trial on the next comparable production. Use explicit wording an individual role can act on. Limit simultaneous creative experiments so the outcome stays interpretable. Keep format-specific techniques local.
- When a trial works repeatedly on comparable cuts, fold it into the relevant standing role instructions and retire the trial. When it harms the intended effect, revert or narrow it. Use Git history and finding IDs to retain why it changed. Consolidate duplicate lessons and retire completed tests. One weak post or a single view count cannot establish cause.
- When available, use retention or drop-offs from the same platform, similar length and similar time since publication. Record age, sample size, metric and cut time. Reopen the relevant shot before changing a rule. Missing analytics can be checked later while production continues.
- Save the two cut critiques and the updated brief with the release. A held cut's record can be committed separately before the next episode without moving a publishing pointer. Preserve immutable records for superseded hashes. On a retry of the same hash, reuse its record. Reconcile a concurrent brief change against current main before committing.

## Apply the hook research to the film

For episodes carrying the `carry-hook-through-payoff` instruction, put `research_basis` on the chosen opening in the episode’s `treatments.json`. Give its `source` (dated account or niche sample with a retrievable reference), `observation` (the concrete pattern and what the source measured), and `application` (the original words or action the observation changed). Keep the five candidates and the existing scoring. A score records a creative judgement. Give research credit for caption openings as captions. Use actual cut or retention evidence for claims about speech or watch time. If a connector is unavailable, record the gap and identify the alternative evidence used.

Start with a payoff specific enough to film. Write the question someone would ask on seeing the opening action. Give them one useful answer early, then let the answer raise a new question, prediction or test. For the Geminids example, a meteor crossing a still sky gives “Where did that shooting star come from?” a subject. A second trail pointing back towards the same patch earns a new question: “So is there something *there* sending them out?” Turning the paper sky sideways can now answer that question. The fourth meteor gives the viewer a way to try the explanation themselves.

Each edition’s hash-bound critique includes a `hook_review`. Set `spoken_opening` to the exact chosen opening words retained at the start, `first_frame` to what is identifiable before the title gives it away, and `listening_evidence` to the actual listening observation or limitation. For `first_answer`, `reason_to_stay` and `payoff`, give edition-local `at_s` and `observed`. State the answer visible by ten seconds, what remains worth finding out, and what the viewer eventually sees that resolves the promise. Follow the first answer into the body and inspect the Short across its cuts. If the opening is unclear, the next beat repeats the answer, or the Short has cut the promised resolution, repair and rescreen that edition. When comparable same-age analytics arrive, match drops to these moments separately for each platform; retain the denominator, actual age and uncertainty.

## Worked example from 5 December

In both forecast editions the first line crossing zero is visible in the opening. The flap reveals competing outcomes at 5.74 seconds. Preserve this direct visual answer in the director’s next brief. The final display puts ten tiny charts in a two-by-five grid. At 4:11.4 in the TikTok and 2:11.67 in the Short, the colour split is easier to distinguish at phone size than each individual reading. The next set-design trial enlarges one example from each group before showing the complete count. These observations come from the encoded pictures. Audience response to the change is still unknown.

[Watch the TikTok cut](https://github.com/What10Things/what10things/releases/download/paper-shorts-media-7c/ensemble-freeze-forecast-7c49b696b66ad0fd.mp4) · [Watch the Short](https://github.com/What10Things/what10things/releases/download/paper-shorts-media-8d/ensemble-freeze-forecast-youtube-short-8d91d419f154e1f5.mp4) · [Original timed approval](https://github.com/What10Things/what10things/blob/c859b96899989b01161817f9ca6f8391d04c3e16/automation/popup_books/episodes/ensemble-freeze-forecast/approval.json)

## Files and commands

Use `reviews/<series>/<episode>/<edition>-<full-sha256>.json` for one cut. The [two forecast reviews](reviews/what10things-books/ensemble-freeze-forecast) show real data. Copy their structure. Use lowercase hyphenated series, episode and edition identifiers. Role keys are `research`, `script`, `director`, `set-design`, `animation`, `performance`, `sound`, `edit`, `captions` and `packaging`.

| Record field | Required contents |
| --- | --- |
| Identification | `series`, `episode`, `edition`, `sha256` for the actual encoded file |
| Screening | `review_method`, `limitations`, `decision` of `release` or `revise` and a brief explanation in `brief_decision` of what will carry forward |
| Findings | Each has a unique `id`, `role`, `at_s`, `observed`, `viewer_effect`, `action` and a `disposition` of `keep`, `improve` or `block`. If no defensible strength or weakness emerged, provide `no_strength_reason` or `no_weakness_reason`. |
| Follow-up | One entry per incoming instruction, with its `id`, `result`, `evidence` and an `at_s` for observed results. Use an empty array for the first cut produced without an incoming brief. |

At the outset of a new daily episode, run from the repository root with its actual slug in the shell variable.

```bash
python3 automation/video_critique/critique.py start what10things-books \
  "automation/popup_books/episodes/${slug}/critique-brief.json"
```

Commit the snapshot on the production-review branch alongside the planned episode. Save reviews and revised role instructions under `automation/video_critique/`, outside the renderer inputs. Put material held findings there before moving on, even if a day's release is skipped. When the original approval and integrity checks succeed, the daily release workflow checks both reports against the exact approved encodes, the actual edition durations and the incoming brief. The signed 5 December preview predates the first brief and has retrospective reviews for both editions.

For another production series, use the same `start` command with its own series ID and snapshot path. After screening, invoke the following from the producer immediately before handing that file to its publisher. The command computes the media digest, reads the encoded duration and checks the corresponding critique and incoming instructions.

```bash
python3 automation/video_critique/critique.py check "$series" "$slug" "$edition" "$mp4" "$snapshot"
```

Return the decision, one thing to preserve, the highest-priority weakness, the resulting role instruction and its next check in the production receipt. Link the full record. Use "scheduled" or "sent" only when the publisher's receipt supports it.
