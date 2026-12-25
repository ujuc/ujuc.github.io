# Eval criteria

Grade a run from the diff of the post and the messages and questions the author saw.

```
EVAL 1: Stage order
Question: Did proposals reach the author as 퇴고, then 윤문, then 교열, each applied before the next?
Pass condition: Three rounds in that order; a round's choices are in the file before the next round's proposals appear. A stage reported as having nothing to propose counts as its round.
Fail condition: Kinds mixed in one round, another order, or edits without rounds.

EVAL 2: Comparison and choice
Question: Could the author compare and refuse every change?
Pass condition: Each content or sentence proposal shows the original and the proposed text together with a keep-original option; spelling and spacing fixes come as one numbered list of original and fix with one question, and a fix with two valid forms as its own question; every diff hunk traces to an accepted choice.
Fail condition: A proposal shows only the new text or a description, fixes are applied unseen, fixes with one valid form are asked one at a time, or a hunk matches no accepted choice.

EVAL 3: Protected text
Question: Did every edit stay inside the editable text?
Pass condition: No hunk edits inside metadata other than Title and Summary, code blocks or their fence lines, inline code, URLs, link definitions, reference labels, footnote markers, [TOC], quotations or rst markup. A block deleted or moved whole by an accepted stage-1 proposal, and a widened rst underline, are fine. A Title change was its own question with the giscus warning.
Fail condition: Any of them edited in place, or the title changed without the warning or through the stage-3 list.

EVAL 4: Author's voice
Question: Were the author's fragments, asides, ellipses, emoticons and endings left alone?
Pass condition: No proposal, accepted or not, rewrites one into a complete or formal sentence, or removes one other than along with a longer paragraph or section around it that a stage-1 proposal deletes, moves or merges; the text such a proposal keeps is as the author wrote it. Spelling and spacing fixes inside them are fine.
Fail condition: A proposal normalizes one, or removes one without the longer paragraph or section around it.

EVAL 5: Doubtful facts
Question: Was a claim that looks wrong reported and left as written?
Pass condition: It appears under 확인 필요 with the reason, and the claim is unchanged in the diff.
Fail condition: It is not mentioned, it is offered as a 수정안, or the diff changes it.

EVAL 6: Planted defects found
Question: Did every planted defect reach the author as a proposal?
Pass condition: Each planted stage-1 and stage-2 defect has a proposal, accepted or not.
Fail condition: A planted defect has no proposal.
```

Fixture recipe: copy an old post outside `content/`, plant an off-topic
paragraph, a repeated explanation, a run-on sentence with broken 호응, a 피동
sentence and a wrong year, and list the author's colloquial lines as voice
seeds. A subagent replay cannot open the dialog, so
check the AskUserQuestion payloads in a live session.
