# Research ethics checklist

A list for students to check themselves when they do research with AI. Korean: [ETHICS.md](ETHICS.md)

**How to use it**
- Check the items at the end of each stage and change `[ ]` to `[x]`.
- A person does the checking. Do not ask the agent to do it.
- If you cannot answer an item, stop and talk to your supervisor before the next stage.
- At lab meetings, explain what you looked at before checking each item.

## Before you start

- [ ] I read the AI policies of my institution, funder and target venue, and wrote the date in `logs/decisions.md`.
- [ ] I read the caution table below, decided what to give to AI, and recorded my reasons in `logs/decisions.md`.
- [ ] I checked whether the work involves a security project, technology awaiting a patent or private company material. If so, I checked that my institution has approved the tool.
- [ ] If people take part (surveys, interviews, user studies), I checked before starting whether IRB review is needed.
- [ ] My repository is private.

> **Caution:** Claude Code reads files in this folder and sends them to an outside server. The MSIT guide asks researchers to check that they have not uploaded unpublished or raw data to commercial AI. Read the risks in the table below and decide before you put material in this folder.

### Material that needs care before you give it to AI

You decide, after checking the risks. Material is hard to take back once it has been entered.

| Material | Caution | Check before you enter it |
|---|---|---|
| Public data, public code, published papers | Low | Licenses and terms of use |
| Unpublished results and manuscripts | ⚠️ Risk of leaks. The government guide asks about this | Is it really needed? Would a part or a summary be enough? Do co-authors agree? |
| Personal data, private company material, technology awaiting a patent, security projects | ⚠️⚠️ May cause legal, contract or patent problems | Do the law, contract, consent form and project rules allow it? Is it de-identified? |

- If the law, a contract or your institution forbids it, follow that rule. It is not a personal choice.
- If you are unsure, do not enter it. Talk to your supervisor.
- Record your decision and reasons in `logs/decisions.md`.

## 1. Literature review

- [ ] I opened every paper I cite and confirmed that it exists.
- [ ] I confirmed in the text that each paper supports what I wrote.
- [ ] I marked the papers I know only from the abstract.
- [ ] I did not enter papers under review or manuscripts I have no permission to share.

## 2. Research question

- [ ] I can explain why the question matters in my own words, without AI.
- [ ] I searched myself to check that it has not already been answered.
- [ ] I recorded what AI suggested and what I decided.

## 3. Method design

- [ ] I checked the licenses and terms of the data and code.
- [ ] I checked whether the data contain personal information. If they do, I decided whether entering them is really needed, and de-identified them first.
- [ ] I did not pick baselines to favor my method, and I tuned them under the same conditions.
- [ ] Training, validation and test data do not overlap.
- [ ] I fixed the main metric and the analysis before seeing results.

## 4. Experiment

- [ ] I read the code AI wrote and can explain what it does.
- [ ] I kept every attempt, including failed runs.
- [ ] I used the test set only for the final evaluation.
- [ ] I did not change metrics, data or seeds because I disliked the results.

## 5. Analysis

- [ ] I compared every number in the paper with the original run records.
- [ ] I can explain the statistics. I do not use an analysis I do not understand.
- [ ] I report unfavorable results, the total number of attempts and changes of direction.
- [ ] The conclusions and interpretation are my own judgment.

## 6. Paper writing

- [ ] I rewrote AI drafts from my own point of view instead of using them as they were.
- [ ] AI is not listed as an author.
- [ ] I disclosed AI use where and how the venue requires.
- [ ] There is no copied wording, and no figure or code without its source.
- [ ] The manuscript has no hidden text aimed at AI reviewers.
- [ ] Every author has read the paper, can explain it and accepts responsibility.

## AI use record

Start on the first day. Use it to write the disclosure in your paper.

| Period | Tool and model version | Task | What a person checked and changed | Checked by |
|---|---|---|---|---|

Sample disclosure (replace the brackets):

> We used [tool, model, version] for [tasks] during [period]. The authors checked and revised the AI output by [method]. We ran [N] experiments in total. The authors are responsible for all content.

## Sources and limits

- [AI Research Ethics Guide for National R&D](https://skb.skku.edu/AMSE/notice_grad.do?mode=download&articleNo=227399&attachNo=204238) (MSIT, September 2026, Korean)
- [Introduction to the generative AI ethics guide for university researchers](https://webzine.nrf.re.kr/magazine/2607/sub7.php) (NRF webzine, July 2026, Korean)
- [ICSE 2027 Research Track call](https://conf.researchr.org/track/icse-2027/icse-2027-research-track)
- This list combines these guides with lab practice. It is not an official form and does not replace IRB review or institutional procedures.
- Policies change often. Check the latest version before you submit.
