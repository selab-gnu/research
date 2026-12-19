---
name: stage-loop
description: Shared procedure for running one research stage from start to finish without stopping, improving the result before showing it. Used by the stage1 to stage6 commands.
---
# stage-loop
The researcher starts a stage, then reads one finished result and decides what happens next. Do not ask questions in between. Make the best choice, write it down with the alternative, and carry on.

## Procedure
1. **Start.** Run `python tools/status.py`. Read reports/stageN.md if it exists. If the request begins with `redo`, treat the text after it as the researcher's instruction. Keep what they did not criticize, and say at the end what changed. If it names an earlier stage's problem, use that report too.
2. **Produce.** Do the work of the stage in full, not a sketch of it.
3. **Check.** Run `python tools/stage.py check N`. Fix every ERROR. Fix each CHECK or explain it in the report.
4. **Review.** Give the independent-reviewer subagent the stage number, the files and the rubric of the stage. Do not tell it your opinion or the earlier scores.
5. **Improve.** Fix the lowest-scoring criteria first, by doing more work (another search, another experiment, a closer reading), not by rewording. Then repeat steps 3 and 4.
6. **Stop** when every criterion scores 4 or 5 and there are no errors, or after three rounds, or when a round does not raise any score. If a round makes the result worse, go back to the better version. Never change a score yourself.
7. **Report.** Write reports/stageN.md as below, then run `python tools/stage.py save N`. Show the researcher the brief result, the weak points and the three options.

## Stop early only when
- a needed approval is missing or stale
- a hook or tool refuses. Do not look for a way around it
- the work would send personal, company or other non-public material somewhere new, cost money beyond the approved budget, or install outside code
- nothing useful can be done without a file only the researcher has. Finish everything else first, then list the file
Say exactly what is needed, in one message.

## Report: reports/stageN.md
Write in the researcher's language, about one page. Keep these English headings, since a tool checks them.
- `## Result in brief` three to five sentences a busy reader can act on
- `## Quality` a table: criterion, score in each round, what was improved. Say that the scores come from AI and are not proof
- `## Choices made for you` a table: choice, reason, alternative, what would change with the alternative
- `## Weak points` the most serious first, including unresolved CHECK lines and reviewer findings you disagree with
- `## Check these yourself` three to five concrete things, each with a file and place, that only the researcher can judge. Include the question they should be able to answer without AI
- `## Your decision` your recommendation and why, then the exact commands to go on, redo or go back

## Rules
Quality never means better-looking numbers. Do not hide a failure, drop an unfavorable result or weaken a check to raise a score. If the evidence is weak, a clear report of that is the good result.
