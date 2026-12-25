---
name: edit-post
description: |
  content/blog/ 블로그 글을 퇴고(내용·구조), 문장 다듬기, 교열(맞춤법·형식) 순서로 검토하고 원문과 수정안을 비교해 고른 것만 반영한다.
  글 퇴고해줘, 교정해줘, 글 다듬어줘, 맞춤법 봐줘, 발행 전 점검, /edit-post 요청 시 사용한다. AI 티 제거나 번역투만 고치는 요청은 ujuc:humanizer가 맡는다.
argument-hint: "[글 파일 경로]"
---

# Edit post

Edits one blog post with its author. Every change is the author's choice between the original and a proposal.

Post: `$ARGUMENTS`. When that is empty, take the post the request names or the one open in the editor; ask when there is neither. Before stage 1, copy the post into the session scratchpad as the baseline for the final diff.

## Model guidance

Advanced fits: telling the author's voice from a defect is writing judgment. Stage 3 alone fits Standard. Recommend Frontier when a stage-1 proposal would change what the post argues.

## Editable text

Proposals quote and replace the prose a reader reads, wherever it sits: paragraphs, headings, list items, table cells, footnote text, link text and `Summary`.

`Title` is editable as its own question, never in the stage-3 list. The question says that giscus finds comments by page title, so a published post loses its thread.

No proposal edits inside the rest of the file: the other metadata lines, code blocks with their fence lines, inline code, URLs, link definitions and reference labels, `{filename}` links, footnote markers, `[TOC]`, quotations, and rst directives, link targets, roles and literals. A block that stage 1 deletes or moves takes them along whole, and its proposal names any link or footnote definition the cut leaves unused.

Something that looks wrong there, or a factual claim that looks wrong in the prose, goes under `확인 필요` in that stage's message: the quote and why it looks wrong. It gets no 수정안 and no question. Report what you notice while reading; look nothing up and test no link.

## Voice

The author writes 반말 in fragments, with trailing `...`, emoticons and endings such as `~될 듯.` and `~하는 중.`. That is the style, not a defect. A stage-2 수정안 keeps the author's register and ending and changes the fewest words that fix the defect. Fragments and one-line asides get stage-3 fixes only: no proposal rewrites one, and none removes one for any reason, 사족 included, except along with a longer paragraph or section around it. A stage-1 proposal that deletes, moves or merges such a paragraph or section leaves the text it keeps as written.

## Stages

Run the stages in order. In each: read the file as it is now, send the proposals, apply the chosen ones with Edit, then go on. A stage with nothing to propose says so in one line.

| Stage | Looks for | A proposal covers |
| --- | --- | --- |
| 1 퇴고 | 주제에서 벗어난 내용, 끊기는 흐름, 사족, 중복 설명 | a paragraph or section: delete, move or merge |
| 2 윤문 | 호응이 깨진 긴 문장, 피동·번역투, 반복되는 단어, 섞인 어조 | one sentence |
| 3 교열 | 맞춤법, 띄어쓰기, 오탈자, 문장부호, 문단·글머리 형식 | one word or mark |

A gap in the content is a note to the author, not a paragraph you write.

### Stages 1 and 2: one question per proposal

Ask with AskUserQuestion, in as many calls as the stage needs. The author may see only the dialog, so every option carries both texts in full in its `preview`:

```text
원문:
설정을 바꾸고 나서 배포를 했는데 적용이 안되어지는 문제가 있어서 확인을 해보니 캐시가 남아있어서 그런 것으로 보여진다.

수정안:
설정을 바꾸고 배포했는데 적용이 안 됐다. 확인해보니 캐시가 남아 있어서였다.
```

Put the option you recommend first. Add a second 수정안 only for a different fix, not a rewording. `원문 유지` is always an option, and the first one when the change is a matter of taste. An unanswered question keeps the original.

### Stage 3: one list, one question

Number every fix as `N. 원문 → 수정` and put the list in the `preview` of the first option. Options: `전부 반영`, `반영 안 함`. The question tells the author to write the numbers to leave out under Other. A fix with two valid forms gets its own question in the same call.

## Done

- `diff -u <scratchpad copy> <post>` shows only chosen changes, all inside the editable text. Revert any other hunk.
- `uv run cli build` exits 0. Fix a failure this edit caused; report one that was already there.
- The last message counts what was applied and kept per stage and repeats the `확인 필요` items and content notes.

## Gotchas

- An rst title or heading that gets longer needs its underline widened to match (a Hangul syllable counts as two columns). That is the one markup edit a proposal makes.

## Look up the rest

- Checks for evaluating a change to this skill → [evals.md](evals.md)
