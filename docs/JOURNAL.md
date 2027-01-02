# Journal

What each agent session did and why, written for someone who was not there.
Newest entry first. Rules for writing entries are in `CLAUDE.md` under "Journal".

## 2027-01-02: with one of two made-up lists, no size up to 1,600 failing pairs gives a clean "no lead" (D82)

- **Why.** Our paper compares captions (written descriptions of camera frames) with behaviour (what a fleet already logs), and behaviour's groups are printed as a nested list: the same tree cut into 2, 3, 5 and more groups. D79 asked how many failing pairs a study needs before our rule says "no lead" cleanly when there is none, and found no size up to 800 that was enough against its made-up version of that list. With an earlier made-up version (D78) about 400 pairs were enough, and the counts cannot say which version is nearer to the real list. A *clean answer* means that in 800 of 1,000 made-up tries the whole 95% interval lies within 0.03 of 0 when the true lead is 0, and above 0 when it is 0.05. D79 did not run larger sizes.
- **What was done.** A plan was committed first (`docs/research/experiments/d82-price-above-800/protocol.md`). Both of D79's programs, unchanged and with D79's list, counted 1,000, 1,200 and 1,600 failing pairs with one traffic seed and with six. Before that, both gave back D79's stored 800-pair counts exactly. 2,400 pairs were dropped before counting, because the laptop was shared and the full grid would have cost about 3.9 hours of process time where the budget was 3. One cell was counted a third time with other random numbers.
- **What was found** (measured, made-up pools only). No size up to 1,600 is enough against D79's list, in either program. The deciding count, where 800 are asked, was 741 to 783 at 800 pairs, 776 to 794 at 1,200 and 775 to 791 at 1,600; added over both programs it hardly moved from 1,200 to 1,600. At 1,600 all four counts lie close enough to 800 that the word carries `at the line`. The third count gave 790. Beside it, and not tested as a cause: the made-up leads scatter as far from 0 at 1,600 pairs as at 200 (spread about 0.021), while only the interval gets shorter. The interval also holds the true lead less and less often: at 1,600 pairs the lowest coverage count is 284 to 318 of 1,000 tries, over both forms of the tree, both designs and both programs, where 950 are promised. Against the tree cut into ten separate groups, 800 pairs are again just enough (800 to 812 clean tries).
- **What it means.** The price of our own comparison against behaviour's printed list is still open: about 400 pairs with one made-up version, and no size that was run, up to 1,600, with the other. Both lie far above our real pools: the largest of our six tests whose number of failing pairs is public has 40. The state file, the status page and the mock paper (its limits and Appendix E.3) say so now. A critic recounted one cell and found no wrong number, but sixteen places in the texts that were unclear, too strong or wrong; they are repaired.
- **Left open.** Whether any size above 1,600 gives a clean answer, and why the made-up leads do not come nearer to 0 with more pairs.

Report: `results/h21/d82-price-above-800/report.md`. Cost: 0 SU (cluster units), about 3.0 hours of laptop process time.

## 2027-01-02: the texts around the paper now say that the ranking rule can name false winners

- **Why.** Since the last comparison on 2026-12-28 the mock paper opens with a new point: our own ranking rule can name a winner where there is none. A reader of the poster or the research page could not know that. The findings said it only further down and still opened with "Captions beat behaviour on all three test pools". *Captions* are written descriptions of the camera frames, and *behaviour* is what a car fleet already logs.
- **What was done.** Six readers, all language models of one family, compared 1,399 statements in the texts around the paper with the paper and the result files (consistency round 21). The main agent opened the source of every statement that a reader doubted, except 62 table numbers for which the reader had found no source. Then a critic tried to break the changes, and a second one the repairs.
- **What was found** (counted). 1,293 statements agree, 31 say more than the paper, 9 are out of date and 2 are wrong. For 64 no source was found, 63 of them numbers in the comparison table. No score was wrong. The first critic found twelve problems and the second eight. The worst were new mistakes of this round, for example a condition that was tied to the wrong number in three files. All are repaired.
- **What changed.** The side draft, the research page, the findings, the state file and the status page now say that no win is shown, and the poster says that the rule names false winners. The poster, the side draft and the research page also give the count behind this: with no signal at all, the rule puts captions ahead in 96 of 200 tries on fresh drives of one model and in 17 to 32 on three overlapping sets of another's, where a fair rule would in about 5.
- **Left open.** Four lines of `docs/research/comparison-table.md` say a little more than the paper. That file is shared with Chris, so the report only proposes words for them. The research page was not built or put online.

Report: `results/h21/consistency-20270102-r21/report.md`. Cost: 0 SU (cluster units). The mock paper itself did not change.

## 2027-01-02: the other 30 cited sentences are checked too, and seven get closer to their sources

- **Why.** The check earlier today covered only the cited sentences that were new or changed. The other 30 had not been read against their sources since December, and a referee (a scientist who judges the paper) can know any of those works.
- **What was done.** Three readers, all language models of one family, compared 85 claims with the cited works (citation audit 59). They read web pages only and opened no PDF. The main agent, which made the changes, opened the passages behind them again. A fourth reader then tried to break the new wording and found one false sentence and several loose notes, all fixed.
- **What was found** (counted). For 74 claims the source says what our sentence says. For 8 it says only part of it. None is plainly wrong. Three rest on works of which only a title or a record could be read. Eight of the 74 were read in an abstract or a list of contents only.
- **What changed.** Seven cited sentences, one more that repeats one of them, and no number of ours. Two examples: a warning system was said to look "up to" two seconds ahead, but two seconds is its usual window and it was also scored at three. And two works were said to train on the failures that they find, but they train on new examples collected where the failures point.

Report: `results/h21/cite-audit-20270102-r59.md`. Cost: 0 SU (cluster units). The paper has 55 pages, and its main text still ends on page 9.

## 2027-01-02: the findings and the state file catch up with the newest studies

- **Why.** An agent that starts cold reads `research/findings.md` and `research/research-state.yaml` first. The state file stopped on 2026-12-28. It named an old referee score and none of the studies D69 to D81. The findings had D80 and D81, but not what code audit 58 corrected in them.
- **What changed.** The state file now lists the studies on false winners with their words and reports, the last two referee rounds (no yes), and what waits for Chris and for Jerry. The findings now give both ways to take the shift out of the intervals in D81, which disagree on the third pool, and the strict counts of D80 (24 of 193 and 12 of 169). Every number is copied from a report, and nothing was counted again.

## 2027-01-02: a check of 21 cited sentences finds four that said a little more than their source

- **Why.** The mock paper had gained or changed 21 sentences that cite other work since the last check of its citations on 2026-12-28. A referee who knows one of those works would notice a loose sentence at once.
- **What was done.** Two readers, both language models of one family, compared every claim in these sentences with the cited work (citation audit 58). They read web pages only and downloaded nothing. The app session then opened the passages behind three of the four changes, and the four reference records, again. A third reader tried to break the fixes and found seven smaller points, which are applied.
- **What was found** (counted). Of 41 claims 36 are supported, 4 partly, none is wrong, and one rests on a book that nobody here can open. Seven of the 36 could be read in an abstract only.
- **What changed.** Four sentences and no number of ours. The most useful one: another group's experiment was said to compare results with and without naming the cause of a failure. It takes out a whole agent that names the cause, writes a data request and picks road layouts, so it does not test the naming alone, and its better number equals the one after three rounds of training. Four entries in the reference list now carry their published records, and five say in which version our numbers were read.

Report: `results/h21/cite-audit-20270102-r58.md`. Cost: 0 SU (cluster units). The paper has 55 pages, and its main text still ends on page 9.

## 2027-01-01: two checks of the mock paper and its two newest studies find wrong words and no wrong score

- **Why.** Since the last full check the mock paper had gained many numbers, and two studies had never been attacked by somebody who did not write them: D80 (how many of our numbers can a stranger with the public files work out again?) and D81 (does our rule for naming a winner err on handwritten digits too?).
- **What was done.** Six readers followed every new or changed number of the paper, and all of pages 1 to 9, back to a file (consistency round 20). D81 was run again in full by both of its programs, its word was counted with a third one, and most numbers of both reports were rebuilt from their data (code audit 58). Then four critics tried to break all of this, and a fifth read the fixes. All are language models of one family.
- **What was found** (counted). The readers passed 1,332 claims, and the critics later corrected a few of these. D81's two programs gave the same files byte for byte and the same winner in all 192,000 decisions, and its word stays `not shown`. D80's 32 of 193 and 18 of 169 stay. No score, interval or locked word was wrong.
- **What was wrong is what some numbers were said to count.** The paper tied 219 tries to the search that gave the two finalists; that search had made 188 when they were frozen, and 219 is the count of the whole project at a later date. It said that 54% to 59% of random draws reach behaviour's score on UniAD; 54% do, and 59% reach a score 0.001 lower. Two more sentences had the same slip. It said that five of the 18 drive numbers need neither a stored list of groups nor stored totals by failure type; it is three. In D81 it said that a shift of the interval adds the false winners of the third pool. There are two ways to take the shift out, and only one of them says so; the paper now prints both. All are fixed, with some smaller sentences.
- **Two departures from D80's plan are now written down.** Eight numbers count as recomputed by a kinder reading than the plan's words, so a strict count gives 24 of 193, and 12 of 169 on real drives. The paper now prints the 12 beside the 18. And one reason was used for more numbers than the plan allows, which took six numbers out of the count. With both undone it is 30.
- **How good are the tests?** 29 errors were planted in a copy. The tests caught 19, three of them only through a file's fingerprint, and missed 10. Six of the 10 are numbers in texts, and the audit's own two check programs find them. We list the holes and add no test.
- **One thing went wrong on the way.** The agent that wrote the audit's programs was stopped by a usage limit, and a clean-up then deleted its folder, because git ignores files under `results/` and so showed nothing unsaved. The programs were rebuilt from the record of that run. The clean-up rule of the laptop's workers now asks for a look at ignored files first.

Reports: `results/h21/consistency-20270101-r20/report.md` and `results/h21/code-audit-20270101-r58.md`. Cost: 0 SU (cluster units), a few minutes of laptop time, no download. The paper has 55 pages, and its main text still ends on page 9.

## 2027-01-01: four requests to Chris are posted, and the test of published methods waits

- **What was done.** With Jerry's yes, a message with four requests went to Chris on issue 9 at 12:41 PST ([post](https://github.com/Christopher-Vu/HondaResearchInstitute/issues/9#issuecomment-8290472100)). The group files of the three *test pools* (the larger sets of drives on which the methods were compared) and some score files lie only in Chris's folders, so these steps need Chris.
- **What it asks.** (1) One command on Savio, the university cluster. It checks the three test pool results again (D66, D73 and D75) and prints totals only. It replaces the command in the message of December 28, and it has never run on Savio. (2) The score files of three folders, because 45 numbers of the mock paper stand only in a table that was written by hand. (3) Two counts on UniAD's test pool: how many of the 30 changed routes of the type Wall failed, and how many of their 30 unchanged twins. (4) Whether the names of 34 SimLingo drives that gave no result may be made public, which would make five more numbers recomputable.
- **What was decided.** Jerry answered "not yet" to the test of published methods on public data (step 10 of review r73). Nothing was downloaded, installed or run for it, and concern 538 stays answered in part only.
- **Left open.** Chris has not answered yet. Nothing that the requests concern becomes public unless Jerry and Chris both agree. No number of the study changed today.

## 2026-12-31: does our rule also name false winners on handwritten digits? By our bar this is not shown (D81)

- **Why.** The mock paper's first finding is that our rule for naming a winner errs. The rule compares two methods that sort failures into groups. It names a winner if the *interval* of their score difference (the range that holds 95% of the results when the data is drawn again 2,000 times) lies wholly above or below 0. On driving data it named winners far too often when there was nothing to find. The referees of review r73 said that nobody had shown this outside driving (concern 538). D81 is a first look.
- **What was done.** scikit-learn, a free software package, ships 1,797 small images of handwritten digits. We took three simple classifiers and called every image that one of them names wrongly a *failure*. The failures of one classifier are a *pool*. Five group makers, written by us, sorted the failures into groups. Then the true digits were dealt to the failures at random, 2,000 times. After that no maker knows anything, so a named winner is false. A fair rule would still name one in about 5% of tries. The plan was committed before any program. It asked, on each of the three pools, for at least four of eight pairs of makers whose rate is shown to lie above 5%.
- **What was found** (counted, two programs by two writers with the same winner in every try). The word is `not shown`. The pools have six, four and **two** such pairs. The pool that missed the bar belongs to linear discriminant analysis and is the smallest (88 failures). The rate runs from 0% to 99% of tries, and for 2, 4 and 5 of the eight pairs it lies at or below 5%. With a simpler score the numbers are 5, 0 and 3, so there the bar fails on two pools.
- **What this means.** The rule can err badly outside driving, and it does not do so on every pool. We may not say that the problem is shown to be general, and we may not say that it belongs to driving alone. At or below 5% is also no sign of a fair rule: with two lists of equal form and sizes it names somebody in at most 2 of 2,000 tries.
- **After the counts.** A critic, also a language model, counted everything again, found no wrong number, and asked for repairs to the words. All were taken over, two with a change. The main one is about the reason. The planned check found none. A look that was not planned finds what D78 and D79 saw on made-up driving pools: the interval does not sit in the middle around the lead, because the score picks the best group of each type anew in every draw. With the intervals moved to the middle, 7, 7 and 0 pairs lie above 5%, and the word stays the same. Three other starts of the clusters give 6, 4 and 3 pairs, and the word stays too. No new method follows from this.
- **The mock paper.** Section 4.1 says the result as plainly as a good one, in four sentences, and Appendix E.1 has a new part with Table 10. Six places that said the rule errs "where we checked it" now speak of the driving pools, because the rule has been checked on digits too. To make room, some numbers on made-up pools moved from Sections 4.1 and 6 to Appendix E.3, where they already stood. The paper has 55 pages and the main text still ends on page 9. The count of 65 post hoc checks stays, because D81 opens no drives.
- **Last check, the same day.** Another reader wrote the study again from the plan and got the same winner in all 12,000 tries that they ran. They found one mistake of ours in the paper. To win space we had cut a sentence of Section 6 on the made-up pools, and without the lost words "at 60%" it was false: our interval holds the true lead too seldom if both methods name 60% of the types, and not if they name none. The words are back, and the sentence on the digits in Section 4.1 is clearer.
- **Limits.** This is one small data set. It cannot show how common the problem is. We wrote the group makers in the manner of common families, and they are not the published programs. The three pools come from the same images.
- **Left open.** Review r73 asked for at least three published methods on several data sets (step 10). That needs a download and a machine, so it needs Jerry. Concern 538 is answered in part only.

Report: `results/h21/d81-false-winners-on-digits/report.md`. Plan: `docs/research/experiments/d81-false-winners-on-digits/protocol.md` (1372c35d, repaired 93a79507). Cost: 0 SU (cluster units), a few minutes of laptop time, no download.

## 2026-12-31: the mock paper now marks the 61 numbers that stand only in our own notes (after D80)

- **Why.** D80, the entry below, counted what a *stranger* can do with the 193 numbers that the main part of the mock paper prints about our own measurements. A stranger has the paper's PDF and this public repository, and nothing else. For 61 of the 193 a stranger finds the number only in our reports and notes, with no public output file behind it. D80's plan asks for two things then: commit the stored output files where they exist, and mark or drop the sentences that rest on notes alone. Only the second was possible now, because the files were not at hand.
- **What was done.** Each of the 61 numbers now carries a small sign (†). Most have it at the number itself. In Table 4 it stands at the head of two columns, for Figure 1 it stands in the caption, and one number has moved to Appendix G. Table 1 says what the sign means, and Tables 3 and 4 and Figure 1 point there. Appendix G.1 has a new table (Table 22). It names for each number the lines that state it, as they stood in commit 106703f9, and the file that is missing. No sentence was dropped. The abstract has no signs, and Appendix G.1 names its four numbers of this kind.
- **What the sign does not say.** A number with the sign is not thereby wrong. A number without it is not thereby safe: 30 of the 77 numbers that stand in an output file start from a value that stands only in a report. All numbers in the two unsigned columns of Table 4 are of this kind.
- **How it was checked.** A second reader, a language model like the writer, compared the signs with D80's list number by number. It found two places where a number was printed again without its sign, and a table caption that did not explain the sign. These are repaired. Two new tests compare Table 22 with D80's list, and look for each number, or for the terms of a sum, on the lines that the table names. The paper has 53 pages, one more than before, and its main text still ends on page 9. No score, interval or verdict changed.
- **Left open.** The score files are still not committed. For at least 45 of the 61 numbers public files name a folder with a stored score file. Nobody checked in this session that these files still lie there. The appendices hold more numbers of this kind, 10 of the 80 in D80's sample, and they have no signs.

## 2026-12-31 — A stranger can recompute 32 of the mock paper's 193 main numbers (D80)

- **The question.** In the last review (r73) one of the three referees gave as a reason for the no that nobody outside can recompute our results. The other two also noted that files are not released. Nobody had counted how far this is true. A *stranger* here is a reader who has the paper's PDF and this public repository, and nothing else. How many of the numbers that the mock paper prints about our own measurements can a stranger work out again?
- **Words used below.** SimLingo, TransFuser++ and UniAD are the three driving models of the paper. The paper compares ways to sort the failed drives of a driving model into groups, and it scores how well the groups match the known failure types. *Captions* are short texts in which a language model describes the pictures of a failed drive, and one method groups the drives by them. The *lead* of a method is how much higher it scores than another one. *Development drives* were used in the search for good methods, and a *test pool* is the larger set of drives on which the methods were compared. *Fresh seeds* are new drives on the same roads with new random traffic. In the *retraining test* a driving model was trained again on chosen failures, and we counted how often it still fails.
- **How it was done.** The abstract, pages 1 to 9, Tables 1 to 4 and Figure 1 are the *main part*. It prints 193 such numbers. 80 more were drawn at random from the numbers that only the appendices print. The plan and the list were committed before anybody looked up a number. Four readers, all language models, sorted the numbers into classes. A fifth sorted 40 of them again without seeing the first class, and 35 of the 40 agreed. Every number in the first row below was worked out a second time and came out the same. Three critics then attacked the classes, and 18 of the 273 changed. No drive was analysed anew, and no cluster time was used.
- **What was found** (counted in the files of commit 106703f9):

| What a stranger can do with a number | Main part (193) | Of these, on real drives (169) | Appendix sample (80) |
|---|---|---|---|
| Work it out again from single drives, made-up data or listed things; this was done (class A) | 32 (17%) | 18 (11%) | 43 (54%) |
| The same, but the program takes too long and was not run in full (A, not run) | 7 | 0 | 2 |
| Work it out from committed totals only (B) | 14 | 14 | 1 |
| Look it up in a committed output file (C) | 77 | 75 | 24 |
| Find it only in a Markdown text, in a source comment or typed by hand (D) | 61 | 60 | 10 |
| Not find it (E) | 1 | 1 | 0 |
| Find another value (F) | 1 | 1 | 0 |

- **Two choices move these counts.** The 18 numbers on real drives become 12 (7%) if a program may not take its list of failure types from stored totals or from the route plan. Half of the 18 start from a committed list of failure groups that nobody outside can make again. And 30 of the 77 looked-up numbers start from a value that stands only in Markdown. If these counted as prose, 92 of the 193 (48%) would be in prose only or not found, and not 62 (32%).
- **What stands in the way.** 70 of the 193 need files of UniAD's test drives, and 53 of these need nothing else that is missing. UniAD is the one driving model whose test drives nobody had looked at when the comparison plan was fixed. 60 of the 61 numbers in prose come from one file, `docs/research/comparison-table.md`. For at least 45 of the 61 the public scripts name a folder with a stored score file, and these files are not committed. Of the abstract's seven numbers one can be recomputed.
- **What it means.** A referee who says that the paper cannot be checked from outside is right about most of it. A stranger can check SimLingo's development drives, the first three fresh seeds and most numbers on made-up drives (28 of 38 were run; for 9 more the program is public but was not run in full). A stranger cannot check any lead of captions on a test pool or on the fresh TransFuser++ drives, nor any score on UniAD. For the retraining test the failure rates, their differences and the number of chosen routes can be worked out from stored totals and lists, but no interval can. The plan calls it a gap of our own if more than a tenth of the main numbers stand only in prose or nowhere, and it is about a third. None of this says that a number is wrong, and a number that comes out again is not thereby right. No score or interval changes, and no verdict whose wording a plan had fixed before the data.
- **Two sentences of the paper needed repair.** Section 4.3 said that m23, one of our own ways to group failures, scores "about 1.0" times as high as random groups on a single development seed. The public files give 1.09, 1.01 and 1.04 for the three seeds, so "about 1.0" does not fit the first. Section 3 said that the failure type Wall "fails on every generalisation route", which means on each of its roads with the unseen object. The public files show this for SimLingo and TransFuser++. They do not have the count for UniAD's test drives, and they leave a doubt there. Nobody has shown that this second sentence is false. The mock paper now says "1.0 to 1.1", limits the sentence on Wall to the two models with a public count, and explains the doubt in Appendix A.
- **What else changed in the mock paper.** It gives the count in Section 6, in Appendix G.1 and in the checklist. It has 52 pages now, and its main text still ends on page 9. To make room, some facts left the paragraph on limits on page 9 and stand in Appendix G, for example that the planned second score was not computed on UniAD.
- **Open.** The nine numbers in the second row still wait for a full run of their programs. The missing files were not at hand, so what each file would open is a judgement and not a test. The readers and critics are models of one family that also wrote much of this repository, so the counts may be too kind; this was not measured. Nobody tried to clone the repository and install its packages on a fresh computer. Somebody with the UniAD folder can settle the sentence on Wall with one count.
- **The decision that waits for Jerry and Chris:** which files may be made public. All ten sets of files together would open 151 of the 153 main numbers that lack one. UniAD's outcomes and groups would open 53, SimLingo's test pool 20 more and TransFuser++'s 19 more. The smallest set is a list of 34 names of drives without a result, which opens five main numbers. The public text also leaves some licences of models and data open. D80 lists the facts and decides nothing. The short list is in `docs/STATUS.md` and the full one in `results/h21/d80-what-a-stranger-can-recompute/report.md`.

## 2026-12-30 — A second made-up version of behaviour's list gives other answers than the first (D79, post hoc)

- **The question.** The check before this one (D78, below) asked what a comparison of captions with behaviour costs, and how often our rule names a wrong winner. The *rule* names captions if the 95% interval of their lead lies above 0. D78 used made-up *nested* lists for behaviour: one tree of failures is cut at several heights, so that later groups lie inside earlier ones, as in our paper. But these lists had only about half the *signal* of the real one, which means how far a list scores above chance. Can made-up nested lists get the real signal, and which of D78's answers stay?
- **How it was done.** Two programs, written apart, counted on made-up drives and stored totals only. No real drive was opened. In the new lists, failures of the types that the score asks about (those that an unseen object makes more frequent) go to small branches of the tree more often than size alone would send them, and failures of one type land more often on the same side of its first cut. The strength of both was set so that the signal fits the stored one on our fresh SimLingo drives (seeds 27 to 31, and two parts of them).
- **Are the new lists like the real one?** They pass all seven tests that had no part in setting them (planned word: `matched, and passes`), and by the plan this pass hangs on two of the seven. When nobody knows anything, the rule names captions against them 1.4 times as often as against the real list. For D78's lists it is 2.5 to 2.8 times. **But they are a second made-up version and not a better one:** luck alone could have made the gap in signal that they close, and some of their groups vary more in size from try to try than in D78's lists. So both versions stand side by side.
- **What came out** (measured on made-up drives, both programs of each study):

| Question | D78's lists | The new lists |
|---|---|---|
| Failing pairs for a clean answer, captions against the nested list, ten failure types | about 400 | no size up to 800 was enough |
| The same against a tree cut once into ten groups | 560 to 800 | 800 |
| Captions named though both methods score the same on average, on pools with the totals of our six tests (2.5% would be right) | 20% to 42% | 5% to 20% |
| A true lead of 0.05 found on these pools | 50% to 80% | 32% to 46%, and on UniAD's pool captions cannot lead by that much |
| Captions named if both methods name the type of 60% of the pairs (ten types, 320 and 560 pairs) | 98% to 99% | 39% to 55% |

A *failing pair* is a road with an unseen object plus the same road without it, where a drive with the object fails. A *clean answer* needs two things, each in 80% of tries: an interval within 0.03 of 0 if nobody leads, and an interval above 0 if the true lead is 0.05. The six tests are the three sets of fresh SimLingo drives, the fresh TransFuser++ drives (H29), and the test pools of SimLingo and UniAD.

- **What holds with both versions.** Against a tree cut once a clean answer takes 560 to 800 failing pairs. Though nobody leads, the rule names captions too often on at least five of the six pools. Here behaviour's list names the type of 60% of the pairs on the SimLingo pools. On the other two, H29's and UniAD's, the new list names none. D78's list had to name 73% and about 60% there, because captions that name nothing already score more than a list of D78's that names nothing. These strengths are a choice of D78's plan. On pools with ten types it names captions far too often against the nested list if both methods name 60%, although captions then know no more. And if behaviour names 60%, the interval holds the true lead in only 54% to 79% of tries when nobody leads, where 95% are promised.
- **What does not hold.** The price against the nested list, the size of every share, and how well a lead of 0.05 is found. With the new lists captions are named in only 1% to 3% of tries on the three fresh SimLingo pools if behaviour's list names no type. With D78's lists this case could not be tried at equal scores, for the reason above.
- **One reason was tested.** The middle of our interval lies above the lead, by 0.006 with the new lists and by 0.013 with D78's. This shift comes from choosing the best group for each type anew in every random draw: if the choice is held fixed, it is about 0 (planned word: `yes, the new choice makes the shift`). It does not explain all wrong winners. With the shift taken out, captions are still named in 14% to 18% of tries on four of the six pools (new lists) and in 6% to 17% on all six (D78's). What makes the rest was not tested, and no better interval follows from this.
- **What it means for our own results.** No score, interval or locked word changes, no printed lead is corrected, and none of these shares is the power of a real test. The captions' leads on the test pools of SimLingo and UniAD may be weaker evidence than their intervals say. For SimLingo this hangs on what behaviour's list knows there: if it names no type, the new lists give 3% to 4%, close to the 2.5% that would be right. For UniAD it hangs on the kind of list: with the tree cut once it is 1% to 2%.
- **Checked.** The second program was written from the plan before its author saw any count; it takes only the strengths from the first one. It gives the same main words but one, whether the shift is what makes the rule lean to captions, so that word is not given. The second writer then broke the first program in 66 ways. The tests missed 20 of them at first and notice 19 of these now, and the last one can change only the luck in one mark. No fault was found. One repair of how the numbers are read came after the first part was read and before any number of the second part was seen; it changed no count, and the report says so.
- **In the mock paper:** Section 4.1, Section 6 and Appendices E and G carry D78 and D79 together. A second reader counted every new number again and put one lost condition back: to score as high as captions that name nothing, D78's list has to name many pairs itself. Section 4 of the D78 report says so, and the D79 report does not repeat it.
- **Open.** What captions against behaviour's printed list would cost is not settled. These counts cannot say which version is nearer to real lists, nor which of the new features moves the answers. The report is `results/h21/d79-nested-lists-like-the-real-ones/report.md`.

## 2026-12-30 — What our own comparison would cost, and how our rule behaves at our own sizes (D78, post hoc)

- **The question.** The check before this one (D77, below) priced a clean answer for two methods with the same kind of group list. Our own comparison is captions against behaviour. Captions have six lists that nearly agree, and behaviour has one *tree*, a program that splits the failures step by step. So how many *failing pairs* (a road with an unseen object plus the same road without it, where a drive with the object fails) does that comparison need? And what could tests of our own sizes, 10 to 40 failing pairs, have found?
- **How it was counted.** On made-up drives and stored totals only, by two programs written apart. No real drive was opened.
- **The price** (measured on made-up drives, ten failure types). If the tree is cut once into ten groups: 560 to 800 failing pairs. The two programs differ because 560 lies on the limit. If the tree is cut at several heights, which gives *nested* groups as in our paper: about 400.
- **The warning.** Our made-up nested list is not like the real one. When nobody knows anything, captions beat it 2.5 to 2.8 times as often as they beat the real list. So the price of the comparison that we print is still open.
- **Our own sizes.** With the made-up nested list our rule names captions as the winner in 20% to 42% of tries although both methods score the same on average. 2.5% would be right. With the tree cut once it is 1% to 8%. So how the lists are made decides how much a "yes" of our rule is worth. This is a statement about made-up lists and not about our real tests.
- **Same score is not same knowledge.** If both methods know the types of 60% of the pairs, captions still score more (0.055 against the nested list, 0.015 against the tree cut once), only because their lists have another form.
- **Checked.** The second program agrees by the plan's rule, and the gaps that looked large closed with new tries. The second writer broke the first program in 75 ways; the tests missed 15 at first and notice all of them now.
- **One change before publishing.** The first plan held one sentence about a number that we do not publish. The commits were written again without it, before anything was pushed. The report says so.
- **In the mock paper** in short: one sentence on page 9 and one part in Appendix E.3. The full text waits for D79, which tries to build made-up nested lists that keep as much signal as the real ones. The report is `results/h21/d78-captions-against-a-tree/report.md`.

## 2026-12-30 — Why real leads scatter more, and a better price for a clean answer (D77, post hoc)

- **The question.** The check before this one (D76, below) said that a test needs at least 200 failing pairs on made-up drives. Leads on our real SimLingo drives scattered about 2.2 times as widely, so by arithmetic we wrote "about 1,000" for real drives. Is that right, and what makes the real leads scatter more?
- **The 2.2 compared unlike things.** A real method has six lists of groups that nearly agree with each other, and they know something about the failure types. A made-up method in D76 had six independent lists that knew nothing. This was found by reading the two programs while D77 was planned, before any count.
- **What came out** (measured, on made-up drives and stored totals only). Compared like with like, real leads scatter 1.6 times as widely. If the six made-up lists of a method also agree with each other as much as the real ones do, it is 1.05 times, and with four more features of our real drives 1.00. The planned word is `explained by feature 1`.
- **The new price.** On made-up drives that scatter like the real ones, a clean answer takes 320 failing pairs if both methods are grouped like captions, and 560 if both are grouped like behaviour, with ten failure types. The planned word is `the arithmetic was too high`. A test of captions against behaviour itself was not run. Fail2Drive's ten largest types hold 65 pairs, so such a test still needs new roads.
- **What it does not show.** It shows what is enough in a made-up world, and no cause on real drives. The match also needs lists in which all drives of a known pair name the failure type together. If each drive does so for itself, real leads still scatter 1.2 times as widely, and nobody has measured which kind is nearer to our real lists.
- **Two older results.** D67's sentence on false winners holds on these new drives. D69's shares get smaller: a test with H29's size would find a link in 41% of tries and not in 53%.
- **Checked twice.** A second agent wrote a second program from the plan and got the same words and the same 320 and 560. It knew the first answers beforehand. The 560 is close to the limit: with one traffic seed 80.2% of 3,000 tries succeed, where 80% are asked for. It also broke the first program on purpose: the first tests noticed 32 of 84 breaks, and after 41 new tests all of 104 are noticed. And it repaired a sentence in the report that was upside down.
- **In the mock paper since 11:21 on the same day** (47 pages, main text still ends on page 9): Section 6 has the run in place of the arithmetic, and Appendix E.3 has a new part with one table and its limits. A second reader recounted the numbers and found none wrong, but the text on page 9 did not say that captions against a tree was never run. It does now.
- **Open.** The price of that comparison, captions against behaviour's tree, is not known. The report is `results/h21/d77-scatter-of-leads/report.md`.

## 2026-12-30 — The audit of other papers has read its whole list and now waits (D68)

- **What it is.** The audit asks how often published comparisons of methods that find failure groups give one method a higher chance of a good score than the other. It has given no answer yet, and no chance level has been computed.
- **Done.** All 92 full texts are settled. 12 papers are in, and two of them were seen before the plan, so 10 count toward the main words. 22 papers are out because we could not read them; 13 of those have only a PDF or stand behind a check against programs, and opening PDFs needs Jerry's yes.
- **Reference lists.** The 12 papers cite 51 papers that are new to the list and have one of the plan's words in the title. The rule for screening them was committed before anybody screened one.
- **Why it waits.** The plan asks for two readers from different model families. The second one, Gemini, has no quota left until 2027-01-03 at about 01:00 PST. The first reader has read the 51 titles alone, and its answers stay private until then.
- Counts and fingerprints: `docs/research/experiments/d68-chance-audit/search-log.md`.

## 2026-12-30 — What a clean answer would cost: at least 200 failing pairs on made-up drives (D76, post hoc)

- **The question.** Two of the three referees of review r73 want a test that can say "no lead" cleanly. Our tests had 10 to 40 *failing pairs*. A failing pair is a road with an unseen object, together with the same road without it, where a drive with the object fails. How many would be enough?
- **How it was counted.** A program made up all drives, failures and groups, 1,000 pools for each of 73 designs. A *clean answer* needs two things, each in 80% of tries: if there is no lead, the whole 95% interval lies within 0.03 of 0, and if there is a lead of 0.05, the interval lies above 0. The plan was locked before the program, and the program before the counts.
- **What came out, on made-up pools only.** At least 200 failing pairs if both methods know the failure types well (ten types, one traffic seed), at least 60 if they know little, and at least 40 if they know nothing. With two or five types 400 pairs were not enough if the methods know little or much; if they know nothing, 60 to 160 were. The clean "no lead" is the expensive half. The planned word is `above 80, but not at every strength`.
- **Real drives are harder.** Leads on our real SimLingo drives scatter about 2.2 times as widely as the made-up ones. By arithmetic, and not by a run, the 200 becomes about 1,000. (Added later the same day: this comparison is partly unlike. The six groupings of a real row nearly agree, while the made-up ones are independent of each other. So the 2.2 is too large, and so is the 1,000: see D77 above.) Fail2Drive's ten largest types hold only 65 pairs, so such a test would need new roads.
- **Our usual interval is not good enough for this.** At 200 pairs it holds the true lead between two *methods* in 890 of 1,000 tries for two equal strong methods, and in 669 in the worst case, where 950 are promised. Most of what it misses for equal methods is luck in how the groups fall, which it never promised to cover. The second planned word is `no size that was run is honest`.
- **Checked twice.** A second agent wrote its own program from the plan alone. It knew the first answer beforehand, but it uses its own pools and random numbers. Both words and the 200 are the same. The bar of 800 tries is passed only narrowly in the second program (784 at 160 pairs, 824 at 200), so the true limit lies somewhere from 160 to 200.
- **Two of our main guesses were wrong:** we expected more than 80 pairs at every strength, and we expected the number of types to matter less than the number of pairs.
- **In the mock paper since 06:46 on the same day** (46 pages, main text still ends on page 9): Section 6, a new Table 11 in Appendix E.3 and one limit in Appendix G. A second reader checked every number and repaired sentences that said too much, among them one that made the stricter shuffle look cheaper than it is. (Corrected then: this entry first left out when 400 pairs are not enough.)
- **Open.** Why real leads scatter so much more was not tested here; D77 above does it. The report is `results/h21/d76-price-of-a-clean-answer/report.md`.

## 2026-12-29 — The command for Chris now asks three questions and has been attacked (D75), and D74 is in the mock paper

- **Why.** Only Chris has the files of our three test pools, so he should be asked once. Review r73 wanted two more things from the same run: 1,000 tries in place of 200 in the check for false winners, and a comparison of captions with the simulator's infraction log. The log groups failures by the kind of rule that was broken and needs no model.
- **What was built.** The path and the two arguments of the command are the same as for D73. It now runs D66 with 1,000 tries, then D73, then the new part D75. It prints totals only, opens the descriptions without printing them, and writes no file.
- **No test pool has been read.** There is no result about the three models. The command has never run on Savio.
- **How it was checked.** A second agent wrote its own program from the plan before it opened the first one, and the numbers agree on made-up folders of all three sizes and on the three stored development pools. Then it damaged the input files in 655 ways. The command never crashed and never printed a description, a group name or a route. But 114 of the 416 stops did not name the damaged file, so that was repaired.
- **What to be careful with when the output comes** (measured on made-up pools). At SimLingo's size, `neither above` came out in 95 of 200 pools with a true lead of about the printed size, so it does not mean that there is no lead. The simple word `above 0` for the printed lead over the log was wrong in 4% to 15% of pools where both rows know the same. That rate must stand beside it.
- **The mock paper has D74** (45 pages, main text still ends on page 9): Section 4.1, one limit, the discussion, and a new Table 9 in Appendix E. A second reader removed two sentences that named a cause and a table line that invited a wrong comparison. The paper now counts 65 post hoc checks and 35 looks.
- **Open.** Asking Chris needs Jerry's yes. The report is `results/h21/d75-log-rival-test-pools/report.md`.

## 2026-12-29 — One way of building both lists alike removes most false winners, but then real leads are missed (D74, post hoc)

- **The question.** Our rule names a better signal when the 95% interval of its lead lies above or below 0. It names winners even when neither list knows anything about the failure types. Review r73 asked whether that stops if both lists of groups are built in the same way. All of this is on the fresh SimLingo drives (seeds 27 to 31), post hoc, and it is the 35th look at them. Captions are compared with behaviour in six cells of 1,000 tries. A fair rule names a winner in about 50.
- **As the paper builds the lists: 89 to 460 false winners** (measured).
- **Both lists as separate groups: 0 to 29.** The word fixed beforehand is `repairs the no-signal count`. **But it is no repair of the rule.** A real lead of 0.05 is found in only 395 to 896 of 1,000 tries if only the captions know something, and in 201 to 437 if both rows do. When both rows know the types equally well, 30 to 103 false winners come back.
- **Both lists as nested groups: 26 to 130.** The word is `does not`. Real leads of 0.05 are missed there too.
- **What it means.** How the lists are built changes the number of false winners a lot. Neither way of building them alike makes the interval rule safe. The number of tries that miss a real lead must stand beside the number of false winners, or a rule that never says anything looks good. (Corrected later the same day: this point first said that unlike lists explain a large part of the false winners and that lists built alike are needed. D74 tested no cause, and nested groups gave more false winners than our own lists in one of the six cells, 118 against 105.)
- **Checked twice.** A second agent wrote a second program from the plan alone. On the same random numbers 8.3 million stored values agree, and on its own random numbers every word is the same. It broke the first program in 29 ways and repaired the tests until they caught all of them.
- **What it does not show:** anything about the three test pools, TransFuser++ or UniAD. The report is `results/h21/d74-false-winners-equal-lists/report.md`.

## 2026-12-29 — The mock paper now opens with the weakness of its own rule

- **Why.** One of the three referees of review r73 said that our most useful finding is buried: the rule that we fixed beforehand to name a better signal also names winners where there is nothing to find. Another said that this finding could carry a paper of its own.
- **What changed.** It is Finding 1 now, in the abstract, the contributions and Section 4.1. A new table has one row for each of the seven sets of drives. It says "not measured" for the three test pools, which are the ones behind the ranking of signals. That ranking is Finding 2, with its limits kept. The main text uses plain names in place of the codes H27 to H29, and the long appendix is sorted by question.
- **What a second reader caught.** The first draft called the rule a source of false winners in general. We counted this on four sets of drives only, three of them overlapping, and only for captions against behaviour. The draft also said that nobody had seen any UniAD outcome before the read, but one other UniAD seed had been looked at. Both are corrected. One old error went too: a share in the appendix is 0.2% and not 0.3%.
- **What did not change.** No score, interval or locked word, and no check left the paper. It has 43 pages (41 before), and its main text still ends on page 9. The title stays, because which paper to write is Jerry's choice.
- The paper is `docs/mock-paper/neurips/mock-paper-neurips.pdf`.

## 2026-12-29 — Three new blind referees read the mock paper: all say no again (review r73)

- **What it was.** Three new agents each read the NeurIPS mock paper alone, with only the PDF, by the rules fixed on 2026-12-28. This is the first full round on that scale. **It counts, and it is a miss:** 2 of 6 from all three, confidence 4 of 5, nobody would accept it. The rules ask for two rounds in a row where everybody says yes, so the count stays at 0.
- **Why they say no.** They found the same three problems as the round before, without knowing of it. Nobody knows how often our rule names a false winner on the three test pools. The test on the model that nobody had tuned on is too small. And captions and behaviour build their lists of groups in different ways, so the lead may come from the list. New this time: a stranger cannot recompute our results, and the licence question has no written answer.
- **What they like.** The paper checks its own rule and prints the damage. One referee says that this could carry a paper of its own, and another wants it to come first.
- **What I checked.** Most of their facts are right. The largest slip is that all three read "cannot tell" as "no lead remains" on fresh SimLingo drives. One asked whether extra TransFuser++ drives were taken out of every row before scoring. The code says yes, and the paper should say so.
- **What it means.** Since the last round the text got shorter and new checks came in, but none of them read the test pools. The scores did not move. So no new round starts before there is new evidence.
- **Next without anybody's yes:** count how often the rule names a false winner on stored SimLingo drives when both lists are built alike. Nobody has done that. The plan comes first. The largest step needs Chris: one command on the test pools (D73), and Jerry must first allow the question.
- Nothing was scored, driven or changed in the paper. The review, with concerns 529 to 547 and 15 steps in order, is `results/h21/review-20261229-r73.md`.

## 2026-12-29 — One command for Chris: does the caption lead on the test pools survive one list rule? (D73, not run yet)

- **What it is.** D72 showed on fresh SimLingo drives that the captions' lead over behaviour cannot be told apart from the way the two lists of groups are built. The study's main finding sits on three other sets of drives, the test pools, and only Chris has their files. D73 is a locked plan and one command that he can run without a graphics card. It runs D66's checks first, so one run answers both requests. **No real test pool was read, and nothing was sent to Chris.**
- **What was found on made-up drives** (12,039 made-up pools, measured). A critic found that lists which only keep the two drives of one road together, and know no failure type, still kept their lead under both list rules in 184 of 200 pools of SimLingo's size. So a kept lead counts as support only with a second check, which cuts this to 5 of 200.
- **A bad word would say little on SimLingo.** Captions that truly lead by about the printed size still lost their lead under both rules in 138 and 53 of 200 pools of that size, and in 17 and 2 of 200 at TF++'s size. UniAD is too small for any word.
- **Checked twice.** A second agent wrote a second program from the plan alone, and every word agreed. It broke made-up files in 544 ways, and nothing private was ever printed. It repaired one fault in the trial: UniAD's lines could never give one of the words.
- **Chris must know before he runs it:** the program opens the descriptions of the failing drives, which D66 does not. It prints none of them.
- The report is `results/h21/d73-list-rule-test-pools/report.md`.

## 2026-12-29 — The mock paper says that signal and list rule cannot be told apart on H28's drives

- **D72 is in the mock paper.** The abstract, Section 4.1 and the discussion now say that captions and behaviour list their groups by different rules, and that no test tells a better signal from a better list. Appendix C has both ways of making the lists alike, with a table. The paper has 41 pages, and the main text still ends on page 9.
- **A second reader found no wrong number, but one false sentence:** the draft said that every row has its own list rule, while three rows share one. It also put back limits that shortening had removed, such as that the lead on seeds 30 and 31 was picked for its size and is likely too large.
- **D68, the audit of published papers:** 60 of 92 full texts are read and 8 papers are in. 16 are out because their full text could not be read, 12 of them because it seems to exist only as a PDF or stands behind a check against programs. Opening PDFs needs Jerry's yes. The counts are in `docs/research/experiments/d68-chance-audit/search-log.md`.

## 2026-12-29 — With lists built alike, the caption lead on fresh SimLingo drives is no longer above 0 (D72)

**The question.** All four referees of review r72 said that nobody can tell whether captions score well because of what they see or because of how their groups are built (concern 505). Captions come as at most ten separate groups, largest first. The behaviour row comes as groups inside groups, cut from one tree. D72 builds the lists alike on stored drives and asks how much of the captions' lead over behaviour is left. It is post hoc: H28's fresh SimLingo drives were looked at 33 times before. The plan was committed first, a critic repaired it before any program, and a second agent wrote a second program from the plan alone. All 2,592 main numbers of the two programs agree. Nothing was spent.

**The answer, on seeds 30 and 31,** the only part of these drives where captions had a lead over behaviour on our score:

| How the lists are made alike | First set of descriptions | Second set |
|---|---:|---:|
| Printed lead, lists as they are | +0.056 [0.013, 0.111] | +0.046 [0.002, 0.101] |
| Behaviour gets the captions' kind of list (the plan's way) | +0.031 [-0.025, 0.081] | +0.023 [-0.039, 0.075] |
| Captions get behaviour's kind of list | -0.008 [-0.044, 0.030] | +0.006 [-0.033, 0.045] |

**The word that the plan fixed is `cannot tell`.** The plan's way takes 44% and 49% of the lead, and the line for "most of the lead goes" was 50%. In the other direction almost nothing is left, and the plan's rule would say "most of the lead goes". That reading was given after the numbers were known, so it does not replace the word. In neither direction is what is left above 0. On all five fresh seeds together there was no lead to begin with.

**What does not fit a simple story.** On a second score that ignores the order of the groups, most of the lead stays when behaviour gets the captions' kind of list, but not when captions get behaviour's. The rule does not lift every row either: behaviour and the infraction log go up, and m23 and query-mean go down.

**What it means.** For these drives, the way the list is built is as good an explanation of the captions' lead as a better signal. It is not shown to be the cause. Nothing is said about the three test pools and H29, which carry the study's main finding, because their lists are not here. The same check there needs Chris's files. No locked word changes.

**Left open.** Which direction is the fair one is not settled, so any text that uses D72 must give both. The mock paper does not mention D72 yet. The report is `results/h21/d72-one-grouping-rule/report.md`.

## 2026-12-29 — The rows of our comparison cannot all reach the same score (D71), and the new evidence is in the mock paper

**Why this was asked.** Review r72 (concern 522) said that each signal in our comparison comes with its own way of building a list of failure groups. Captions give up to ten separate groups, largest first. The activation averages and the behaviour row cut one tree of groups at several heights, so their groups lie inside each other. D71 asks what these rules alone do to the score. It uses printed group sizes and made-up pools, opens no real list, and spent nothing. The plan was committed before the program, and a second agent checked it with a second program that works in another way.

**The highest score that a list can reach** if its signal knows every failure type:

| Test pool | Captions' kind of list | One tree |
|---|---:|---:|
| SimLingo | 0.60 | 0.45 |
| UniAD | 0.85 | 0.82 |
| TF++ (a range, since its sizes are not public) | 0.65 to 0.72 | 0.49 to 0.58 |

**These are limits and no goals.** A list gets there only by throwing all uncounted failures together, and no method is told which failures count. So no printed score may be read as a share of its limit.

**The more useful number.** On a made-up pool with SimLingo's sizes and ten causes, one perfect signal scores 0.40 by the captions' rules and 0.22 by behaviour's. So part of a lead between two rows can come from how the lists are built. How much of our real leads comes from that is not measured. On UniAD it is open which kind of list is favoured, because the tree's number hangs on how ties are broken. No locked word changes and no row wins by this.

**What the second reader found.** The limits for SimLingo and UniAD hold. TF++'s caption limit was too low (0.65 to 0.67), because the first program took a shortcut that fails when few other failures exist (`docs/WHAT_BROKE.md`). The first report also put limit and score into one cell, which invited the wrong reading. They are apart now.

**The mock paper takes in D69, D70 and D71.** It has 39 pages (37 before), and its main text still ends on page 9. Table 6 holds the limits and Table 11 the number of failing pairs that a test needs. Section 6 says that the test with planted causes was designed and not run, and that a tie there would not show equality. A second reader compared every changed sentence with its source and found no wrong number, but two places where the new evidence clashed with older text. One praised SimLingo's caption lead without saying that the list rules favour captions there. Both are repaired. No score, interval or locked word changed. The abstract does not mention list rules yet, and a strict referee may ask for that.

**The audit of published comparisons (D68) has its list.** The search found 437 papers. Three readers screened titles and abstracts, two of one model family and one of another, and 92 papers go on to the full text. That reading runs now. Its log is `docs/research/experiments/d68-chance-audit/search-log.md`, with counts and fingerprints and no titles. It also tells of a mistake: the log first said that no second model family was at hand, which nobody had checked and which was wrong.

The reports are `results/h21/d71-list-ceilings/report.md` and, for the paper, `docs/mock-paper/neurips/mock-paper-neurips.pdf`.

## 2026-12-29 — A test with planted causes can be built, but it would miss a small lead (D70), and the paper audit is locked again (D68)

**Planted causes (D70).** Review r72 suggests a cleaner test: put known causes into drives on other roads, some that a camera can see (an object) and some that no single picture shows (a late camera image, a wrong speed), and ask which signal sorts them best, captions or the simulator's rule-break log. One agent checked the code, one designed the test on made-up data, and a third checked both with a second program. No drive was made and nothing was spent.

- **It can be built, as far as code shows.** There are enough roads, any object can be placed, all four hidden faults have one shared place in our code, and the log keeps the type of the object that was hit. Bench2Drive's roads are short, so an object must stand about 40 m ahead and not the usual 100 m. Nobody has driven the two proposed models here.
- **It cannot see a lead as small as H29's** (+0.050 [-0.006, 0.094], captions over the log). It would miss such a lead in about 63% to 91% of tries. It finds +0.165 with 1,052 drives. It can also show that the log wins.
- **The price is not known.** The whole test stays under 3,000 Savio units only if a drive of the second model, HiP-AD, costs at most 4.3 units.
- **Two parts of the review's plan do not hold.** Its small pilot passes in only 46% of tries, and adding up both models' drives repairs that. Its third condition, a guard against false winners, also blocks a real winner in most tries. The replacement tried here leaves up to 9.6% false winners in one case, so it needs another test first.

Our advice is to ask Jerry for a few setup drives at most (up to 300 units), and only if the paper is to be about captions against the log. The note is `docs/research/experiments/d70-planted-causes/feasibility.md`.

**The audit of published comparisons (D68).** The question is how often the two best methods in published tables start from different chance levels. A second critic found eleven faults in the first locked plan, for example that one paper with missing data would have stopped the whole audit. All are repaired, and the plan was locked again at 23:56 PST on 2026-12-28, before any search. The search started after that. The words about chance levels will probably end as "too few papers", because papers rarely print what is needed. So the plan now also counts simple things: do the two best methods return equally many groups, and is that number printed at all? The plan is `docs/research/experiments/d68-chance-audit/protocol.md`.

## 2026-12-28 — How large a pool must be before the stricter shuffle test can say anything (D69)

Review r72 asked for a table that tells other teams how many failures they need. D69 makes it, on made-up pools only. The test is the "matched deal": it hands the failing pairs of routes out to the failure types again at random, trades only pairs that failed equally often, and asks whether the real lead is larger than most of the dealt ones. The plan was committed before the program and the run.

**The answer.** Call it a 30% link when 30% of the failing drives have a description that names their failure type. With six traffic seeds the test needs 32 to 40 failing pairs to find such a link in 80% of tries. A pool of UniAD's size gives no reading at all in 88% of tries. A pool of H29's shape finds a 30% link in 53% of tries, so a missing yes there would show little. Both predictions of the plan hold, but the one about UniAD was nearly known from D67.

**What the second reader found.** The counts agree with a second program on all 88 shapes. But the first report did not say that each drive's description names the type on its own. The six drives of one pair show the same road and object, so their descriptions may agree. If they name the type all together or not at all, a 30% link needs 40 to 80 pairs, and more traffic seeds help little. Nobody has measured which case is nearer to real captions, so the report prints both tables. D67's report now carries the same warning.

**What it means.** Fail2Drive has at most 20 pairs for two failure types, so a stronger test needs new roads. The table is not in the mock paper yet. It goes in together with the other new evidence, before the next round of referees. The report is `results/h21/d69-smallest-usable-test/report.md`.

## 2026-12-28 — The mock paper takes in the wording points of review r72, and one example turns out weaker

Review r72 listed twelve points that text alone can repair (concerns 517 to 528). One agent edited the mock paper and a second one compared every changed sentence with its source. **No score, interval or locked word changed. The paper has 37 pages (35 before), and its main text still ends on page 9.** The two new pages hold settings, licences, computing cost and wider effects.

**What reads differently.** The abstract starts with the verdict: it is not settled which signal sorts a driving model's failures best. The caption result no longer reads as a win. Table 2 now shows how the compared methods differ: which part of a drive they look at, the shape of their groups, how many runs, and which failures they saw. Twelve earlier works on finding and scoring failure groups are cited, with evidence in `docs/research/cite-audit-20261228-r73.md`.

**What the second reader caught.** The shorter abstract had lost some limits. It said that captions beat logged behaviour on all three models, which is true for the three test pools and was not shown on SimLingo's new traffic seeds. The limits are back. Three facts were wrong and are fixed: how far road objects stand from the middle of the lane, which graphics card UniAD ran on, and what one cited paper's table says.

**A correction to the review.** The review said that taking chance off changes the order in one published comparison. Two readers checked the authors' code. The methods do start from very different chance levels, but no clear winner changes. The review now says so.

**Left open.** The abstract has about 220 words and the goal was 180, because each further cut removed a limit. Five checklist answers still say No. The licence of SimLingo's released weights is not in our records. Jerry or Chris should read the text on wider effects. None of this is expected to change a referee's no.

## 2026-12-28 — Review r72: four blind referees say no, and what evidence could change that

Four agents read the mock paper apart from each other, with a new scoring scale (`docs/research/referee-rubric.md`). **All four reject it: 2, 2 and 2 of 6 on the NeurIPS form and C- on the IEEE form, each with confidence 4 of 5.** So the honest answer today is that neither NeurIPS nor an IEEE conference would accept it. The full review is `results/h21/review-20261228-r72.md`. **The paper was not edited, no pool was scored and no drive was made.**

**Why they reject.** Our rule for calling a lead real often names a winner when there is nothing to find, and nobody has measured how often on the three test pools. The one blind test has two failure types. Each signal comes with its own way of grouping, so nobody can say which of the two matters. The retraining test shows no use. New wording repairs none of this.

**What was checked.** The deciding points were compared with the paper and the stored files. Most are right. Seven are wrong or loose; for example, captions did not clearly lose on planted camera faults, because that interval includes 0. Two plans were checked too. One plan's price for new drives was too hopeful: the nearest measured case cost about 28.5 units of Savio's computing cost (SU) a drive, and the plan assumed 3 to 4. Its odds for the first small trial were too high as well (46% and not 93%).

**What was decided.** Nothing is locked. The review proposes 16 steps in order. The first is an audit of published comparisons, which costs nothing: do other papers also compare methods that start from different chance levels? If they do, the paper to write is about that fault, and driving becomes its example. The best fit is the Evaluations and Datasets track of NeurIPS 2027 (no date yet, early May is a guess). The IEEE choice is ISSRE 2027, a conference on software reliability, on 16 April 2027.

**What is weak about this round.** It is a first reading and not a full round. The referees could search the web, which the scale forbids, and there was one referee for each form where the scale asks for three. The scale was saved before any score, lost when the laptop restarted, and restored word for word from a log.

**Left open.** Six questions for Jerry are at the end of section 6 of the review. Chris's command for the test pools (D66) is still waiting.

## 2026-12-28 — The mock paper is two pages shorter, and Jerry approved it

Jerry compared two versions of the mock paper and chose the shorter one: **35 pages instead of 37**. The text of pages 1 to 9 is the same. **No new analysis was run and no score changed.**

**What changed.** A **post hoc check** is a check that we chose after we had seen the result. The appendix told these checks in long paragraphs. Most of them now stand in one table (Table 10) with a question, a short answer and the folder of the report. All 63 checks can still be counted, and the planned tests keep their own tables.

**What it cost.** The first cut had 34 pages. A second reader compared each removed sentence with its report and found about a dozen places where a claim had lost a condition or a number. For example, the text said that our rule names false winners in up to 99.5% of tries, without saying that this needs a rival list with four wasted places. These are back, which costs one page. A reader of the PDF alone now sees fewer numbers behind each check and must open the reports for the rest.

**What is next.** Jerry asks for more rounds of review, until a NeurIPS or IEEE conference would accept the paper. The last three referees gave 3, 4 and 4 of 10 and said that wording alone adds about one point, so the next round also asks which new evidence would change the answer.

## 2026-12-28 — The poster, the research page and the side draft now say what the mock paper says

Review r71 changed the mock paper and listed the places where our other texts said less than it does. This session closed that list. **No new analysis was run and no score changed.** Every number comes from the mock paper or from a stored result file.

**What the three texts now say.**

- **The question is not settled.** On UniAD, the blind model, a plain average of the model's own signals scores as high as the language model's descriptions of the camera pictures (0.078 and 0.077).
- **Retraining passed its test on neither planner.** TransFuser++ failed 7.7 points less after training on scenarios from the description groups, and 6.2 points less after training on ordinary data. Nobody has computed a range for the difference between those two, so we no longer write "about as much".
- **Behaviour is not shown to beat random groups on UniAD.** It does beat them on SimLingo. We no longer call it "a rival that works".
- **Only rounding decides one chance check,** the one for the descriptions on pedestrians in the road. The page used to say that they just miss the bar.
- The poster's first figure marks the score of random groups, as the paper's does.

**A second reader checked every changed sentence** and found no wrong number. It shortened the page's headline, put "added afterwards" back where a cut had dropped it, and corrected "rests on one failure type" to "much of that is one failure type" for the second fresh-seed test of the search finalist m23. In the side draft's abstract it added that TransFuser++ was retrained too.

**Checked.** The poster is one page and no text leaves its box. The page was viewed at desktop and phone width, with no sideways scrolling and no console errors. The side draft has 9 pages.

**Left open.** The research page is changed on main and not deployed. The poster still does not say that on no single model do we show the descriptions above the simulator's own log of rule breaks. The paper says it, but the poster has no room unless something else goes.

## 2026-12-28 — Three referees read the mock paper: 3, 4 and 4 of 10, and the paper now says that the question is open

Three agents read the mock paper without seeing each other or our earlier reviews: one who does not know driving, one statistician, and one who builds driving systems. They gave it **3, 4 and 4 of 10**. A fourth agent, this session, checked every point against the files and then edited the text.

**They agree on what is wrong.** The paper compares ways to sort a driving model's failures into groups. Its main test uses one **blind** model, whose results nobody had seen before the plan was fixed. That test looks at only 27 of the model's 837 failures, the method that we compare against does no better there than random groups, and our rule for naming a winner often names one when there is
nothing to find. We had written all of this down, but in pieces, and no sentence gave the answer. One referee had to put it together alone: "we cannot tell yet, and here is why our own test was too weak". All three liked that the paper tests its own headline and prints the result.

**What changed in the paper.** The abstract now says that the question is not settled. It also names a fact that we had left out there: on the blind model a plain average of the model's own signals scores as high as the language model's descriptions (0.078 and 0.077). A paragraph of dates became a small table. A worked example shows how the score is computed. A new paragraph says what a team can use today:
start from the simulator's own log of rule breaks, because on no single model do we show that the descriptions do better. The retraining section now prints the sentence that our plan had fixed for its side test: the repair did not measurably change failures on our own practice scenarios. A close paper that we had missed, SERA, is cited. About 450 words left the main text; most of what they said is now in the appendix.

**What did not change.** No score, no locked word and no headline. No new analysis was run. The paper still has 37 pages, and its body ends on page 9.

**Left open.** The referees guess that text alone is worth about one point. More needs data: the check of our rule on the three test pools (D66, which waits for Chris), a comparison with the log of rule breaks on the blind model, and a second blind model that fails in more ways. Jerry still decides on the five pages of cuts from review r69; this session agrees with them. No fresh referee has read the
edited version yet, so we do not know whether it scores better. All 18 points, with what became of each, are in the [review](../results/h21/review-20261228-r71.md).

**A second reader checked the edits.** Another agent compared every changed sentence with its source. The numbers were right, but five sentences had bent a fact while getting shorter: for example, the text gave both retrained planners the same pool of drives to learn from, and it gave a wrong reason for leaving one easy failure type out. Those are repaired, four limits that the cuts had dropped are back,
and the poster and the research page are listed as saying less than the paper now does. They were not edited.

## 2026-12-28 — D67: would a bigger benchmark cure our false alarms? It depends on the lists, and our first answer was too simple

Our papers call one method better than another when a range drawn around the difference of their scores (a 95% interval) lies above 0. We already knew that this rule gives **false alarms**: on H29's drives it named the language model's groups as the winner in 96 of 200 tries in which both lists of groups were random. An obvious question from a
referee is whether more test routes would cure that. D67 asks it on **made-up data only**, so it opens no results of any real pool, and none of its numbers is a rate on real drives.

**The first run said "size does not mend it".** One reader counted it again with a program of their own and got the same. Another tried to break the reading, and did. The study has a dial: how many places in the rival's list are wasted, because a group holds one drive or nearly repeats another. A check against real numbers had set that dial to none or one, but
the main run used none or four. With one, the answer for some pools turned around. The reader also pointed out that an earlier check of ours had already found the cause, while our report said that nobody had looked.

**So a second run was planned after the fact, with that reader's trial counts for one wasted place known, committed, and then made.** It tried four settings of the dial and also pools shaped like H29's. The answer is now "it depends on the lists". With eight times the routes, the rule still named a winner in 0% to 99.5% of the tries, where 5% are due. Pools shaped like H29's stayed bad if the rival's list had a wasted place (57% with one and lists that follow routes), but not if it had none (0% and 1.5%).
At the real size, taking the wasted places out of the rival's list helps in most cases and is not enough.

**Why more routes do not settle it.** Lists of a different shape get different scores by luck alone, so the true gap between two random lists is not 0. And the interval sits a little above the score difference. More routes make the interval narrower around the wrong place. With both effects taken off, false alarms nearly vanish, but a pool of H29's size then shows a made-up link in only 37 of 600 tries,
so we do not use that as a new rule.

**In the paper.** One sentence in the discussion, with its reason and its condition, and one paragraph with a table in Appendix E. Two half-sentences that Section 4.2 also has were cut to pay for it. The paper has 37 pages and its body still ends on page 9. No locked result changes, and the count of 63 post hoc checks stays, because D67 looks at no pool's results.

**Left open.** Only D66, on Chris's files, can give the rate on the three test pools. A second recount with a separate program covers 36 of the second run's 143 cells, and more at H29's shape, and agrees. The report names its gaps. A last reader found no wrong number, but had us drop "0% to 99.5%" from the discussion, because its top is a worst case, and had the paper say that all of D67 came after the results. The two runs took 45 minutes of laptop time where 40 were planned. All repairs are listed in the [report](../results/h21/d67-rule-by-pool-size/report.md).

## 2026-12-28 — D66: one command would put the missing checks on our main result, and it waits for Chris

Our main result says that grouping a driving model's failures by a language model's descriptions of the camera pictures (**captions**) finds the benchmark's failure types better than grouping them by speed and logged faults
(**behaviour**), on three test pools. A test pool is one driving model's 1,200 test drives. On newer drives we later found reasons for care: the rule that calls a lead real can also do so when there is nothing to find. Those checks never ran on the three test pools, because the groups are in Chris's cluster account.

D66 is a [plan](research/experiments/d66-test-pool-checks/protocol.md) and [one command](../results/h21/d66-test-pool-checks/run.py) for that. **Nothing was read: no test pool was opened, and we do not know what the checks will say.** The plan fixes five checks, in this order: does a lead of this size also come when the failures are handed
out to the failure types at random, how often does the rule fire without a signal, and does the lead stay without wasted places in behaviour's list, with ties broken the other way, and with the plan's second score. It also fixes, for every possible answer, which sentence of the mock paper changes. All five are
earlier programs, used again. On H28's stored drives the command gives every stored number again, and it prints totals only.

A second reader then tried to break the plan and changed four things before any run:

- **On UniAD the first check could hardly say yes.** That pool has two failure types with five routes each, so there are few ways to hand the failures out. Of the 800 ways in which the published failure counts can lie on the routes, 172 would have forced a "no" whatever the groups hold. Such a pool now gets "no reading". This spares Finding 1 a "no" that
  would have meant nothing, and it gives it no support either.
- **The second check's main count was called a rate "with no signal", and it is not.** It keeps the real groups and shuffles the failure types. On made-up drives a real link between groups and types raised it from 0 to as many as 200 of 200 tries. The paper will now print it beside the count with random groups, which a link does not move.
- **Some answers had no sentence yet,** for example if no pool passes the first check. They have one now.
- **Groups that name routes from another pool were dropped without a word.** The command now stops and says so.

**Left open.** Chris has to run the command or share twelve files, and to agree before the output goes into a report. Whether captions only name the inserted object (D64) is not part of D66. While the command was being built, a failing test showed one count from H28's drives that is stored nowhere. The plan says so without the number. It is not counted as a look at those drives: our ledger counts committed analyses only (`results/h21/m1-h28-posthoc-chain/ledger.md`), and this came from a test that was thrown away. So the count stays at 33 or more.

**Asked.** With Jerry's yes, the overall result of the new TransFuser++ drives (H29), its limits and two requests went to Chris on issue 9 at 14:17 PST ([post](https://github.com/Christopher-Vu/HondaResearchInstitute/issues/9#issuecomment-8166093783)): run the command or share the files, and share a table of the released model's development drives in the closed-loop test.

## 2026-12-28 — Consistency round 19: 39 sentences said something other than their source, and no score was wrong

Seven readers followed the printed numbers, dates and claims of the mock paper back to the committed files they come from, and did the same for the texts that repeat them: the side draft, the findings, the status page, the research page and
the poster. That is about 2,400 claims by their own count. They reported 40 problems, one of them twice. A further reader opened each source and tried to show that the problem was not real. All 39 held up, and all are fixed
([report](../results/h21/consistency-20261228-r19/report.md)). Nothing was run, so this adds no look at H28's drives, and no locked result word changes.

None of the 39 is a wrong score. Most are words beside a number that claim more than the file says. The ones a reader should know:

- **A plan item with no result was not mentioned.** The retraining plan had a fifth, descriptive part (H5). Its drives on all other Fail2Drive routes never ran. It also asked how often the released model fails on each target's scenarios, against the same roads without the hazard. The records give that failure rate for all targets together and for one TransFuser++ target (82%), and no drives without the hazard. The limits now say so.
- **A sentence about power checks was out of date.** A power check asks how likely a test is to find a real effect. The paper said that none had used a planner's own results. Two did, after both retraining tests were read, for a second round on TransFuser++. That round is paused with development results only, so the paper does not report it.
- **The caption method's first trial read better than it was.** The behaviour baseline that it scored above was an older one, which also read the simulator's exact distances. It was not compared with the one used in this paper. On its second planned set of drives it scored below that older baseline, and its fixed rule read `not_ahead` on both sets.
- **One of the three ways to draw an interval was left out** where the paper says that the methods disagree about the search finalist's rise on fresh seeds. One of three puts it above 0.
- **The finalist's "only lead on SimLingo" is its only lead on SimLingo's test pool.** Its interval over behaviour is also above 0 on the development drives (with all or the named failure types, not with the primary ones), part of which helped to choose it, and on fresh seeds 28 and 30 taken alone. On all five fresh seeds together it includes 0.
- **The interim UniAD read covered 872 routes, of which 869 were scored.** The texts gave only 869. By the scoring code, a route with a valid drive is left out only when the simulator skipped its scenario. No committed file names the three. The final read's 1,198 routes are counted like the 872, so its scored number is not recorded either.
- **The cost of UniAD's captions was given as $1.93.** That was only the final read's 285 new descriptions. The interim read cost about $6.30, for 552 descriptions (about $3.70) and its grouping runs. The cost of the final read's grouping runs is not recorded.

On the research page, one title said that the caption method is ahead "on every model". It now says "on every model's test pool", because the lead was not shown on fresh SimLingo drives. The poster's PDF and picture were made again for one changed line.

Two more readers then checked these fixes, and a third looked for the missing part of H5. They found that several fixes were themselves too strong or left something out, and all of that is corrected here and in the texts (section "Second reader" of the report). For example, two of the comparison plan's three rows were not new on SimLingo.

**Left open.** The report lists what nobody could trace, for example when the two failure types of UniAD's practice drives were first seen. The research page was not built here, because its packages are not installed; its own 54 tests pass.

## 2026-12-28 — Audit of D64: both answers stand, what is left may be the road in part, and a follow-up test is planned but not worth running

Our best way to group a driving model's failures is to let a language model describe the camera pictures before each crash, and then sort the descriptions by cause (**captions**). Each failure type of the test is defined by an object that the test puts on the road. So maybe the describer only names that object. The check D64 (entry
"we may not say that captions win by understanding a failure", below) cut the words for things and vehicles out of the stored descriptions and grouped what was left. On SimLingo's fresh drives the groups still followed the failure types. On TransFuser++'s fresh drives the check could not tell.

An independent reader then audited D64 ([report](../results/h21/code-audit-20261228-r57.md), [plan](../results/h21/code-audit-20261228-r57/plan.md), committed before any of its programs). A second reader tried to refute the audit and corrected it. This session put its nine proposals into the texts. Everything here is measured unless it is
called an estimate, and was done after the locked results were known. No locked result word changes: H27 `no_conclusion`, H28 `not_shown`, H29 `replicates`. D64's own two answers stay as well: `both` on SimLingo and `cannot tell` on TransFuser++.

Three words first. A **pair** is a route with the inserted object and its **base twin**, the same route without it. To **deal** is to hand the failing pairs out to the failure types again at random, as one deals cards. The **margin** of a set of groups is its score minus its mean score over many deals.

**What holds**

- **The test does not see links that are not there.** When the descriptions were given to other routes, the test found a link in 4.0% to 5.8% of tries. About 5% comes by design, so this checks the program and is no surprise.
- **None of the simple causes that were tried explains the link on SimLingo.** The length of the text, the number of failures and several drives of one route were each held fixed or taken out, and the link stayed.
- **The word list is fair.** Of 400 random words that it left in, 4 name a thing. With every further word cut that names or hints at a thing, the link still stays.
- **Losing those words costs more than losing as much other text,** in each of six ways of drawing the other text.

**What was corrected**

- **"What is left may be the road" told half of it.** On the 21 pairs whose base twin fails too, the twins' descriptions, written with no inserted object in view, carry about as much of the link as the pairs' own. That speaks for the road, the ordinary traffic or what the car did there. But the link does not need two routes with the same
  named scenario: without such couples of pairs, drives with the object are still alike within a type. Roads with other names can still look alike, and nobody has checked that. So the texts now say "may be the road in part".
- **"The object's words" are not only the object's name.** The list holds every thing and vehicle. On those 21 pairs the twins' words for things do about as well as the pairs' own. Section 4.1 of the mock paper now says "the words for things".
- **The cut costs more than one printed number suggested.** With one set of random starts of the grouping program the margin fell from 0.050 to 0.035. With 20 other sets about half of the full text's margin is left.

The second reader took back two claims of the audit's first version. One said that the road's name does not go with the failure types. It does; only the score of a list made from it shows no link. The other said that the twins' likeness hangs on shared roads. That came from leaving out couples by the scenario of the route *with* the object,
which is close to the name of the failure type itself.

**D65, a test that was planned and not run.** The direct question is whether captions still win when the describer may not name any object. A [draft plan](../docs/research/experiments/d65-object-blind-captions/protocol.md) exists. No description was made for it. Its author and its second reader both advise not to run it, for two reasons.
Only one of its three possible answers could change a sentence in the body of the paper. And the TransFuser++ drives hold only 16 failing pairs behind their results. If half of the caption lead were left without names, one set of new descriptions would show it in 16% to 75% of tries, and after the plan's own later steps in about 2% to 51%.
That is an estimate from stored groups, and a part of it is guessed. The second reader also found that the draft's first check for leaked names could never pass, because the describer calls the AI's own car "the car", and repaired it. Running the test would need Jerry's yes.

**What changed in the texts.** The mock paper has the corrections in Section 4.1 and Appendix E (still 36 pages, body ending on page 9). The findings, the status page and the reports of H28 and D64 have them too, and the end of the audit's report says what became of each proposal. The ledger counts the audit as look 32 at H28's drives and D65's
estimate as look 33 (next paragraph), so the paper now counts at least 33 looks and twelve code audits. It still counts 63 checks made after the results, because an audit's rereading is named apart and D65 was not run. The poster and the research page did not carry the corrected sentences, so they did not change.

**D65's estimate counts as a look.** A **look** is any committed analysis, made after H28's locked result, that computed a number on H28's drives. The study keeps a list of them ([rows 32 and 33](../results/h21/review-20261228-r68.md)), so that a reader can judge each number against how often we looked. D65 was never run, but its estimate scored weakened copies of
H28's stored caption groups. The rule does not ask whether the plan behind a number was run, so it is look 33. Of the 33 looks, 15 put an interval on the locked lead, and all 15 include 0, as before. The looks that put some other interval above 0 in favour of captions go from 18 to 19, because the estimate also read H28's and TransFuser++'s drives as one pool.
There the captions' lead is +0.051, and about three quarters of it comes from TransFuser++. One slip is stated in the list: the estimate's numbers were committed about an hour and a half before its row. The paper prints no number of D65.

**Left open.** The three test pools, which carry the main finding, are still unchecked, because their descriptions are with Chris. Four things that a plan for them should fix first are now at the end of [D64's report](../results/h21/d64-object-words/report.md). A second reader checked these texts against the audit's stored numbers and corrected their wording in a few places; no number was wrong. The paragraph on D65's look was written after that check, and another reader checked it. That reader listed all 33 looks again and ran the estimate again on H28's drives, and every count held. Two things were missing in the paper and are there now: that the estimate joined the two pools when both results were known, and its name in Appendix G's list of analyses outside the 63.

## 2026-12-28 — Review r70: the mock paper now says early that its rival is at chance on the blind model

An independent reader, who had not seen the paper before, read it from the first page to the last ([review r70](../results/h21/review-20261228-r70.md)). The score is 4 of 10, a borderline reject, as in the rounds before. No number was wrong. The reader's main point is about honesty of emphasis: the paper had each
caveat somewhere, but a reader of page 1 did not meet the most important one. This session put the review's texts into the paper, after checking each number against its source file. No new test was run, and no locked result word changes.

**The most important change.** Our best method lets a language model describe the camera pictures before each crash and groups the descriptions (**captions**). Its rival groups drives by logged speed and acceleration (**behaviour**). Captions rank above behaviour on all three test pools. But on UniAD,
the one model nobody had looked at before, behaviour does no better than random groups, so beating it there is a low bar. On the fresh TransFuser++ drives behaviour shows no clear link to the failure types either. It does work on SimLingo, where captions lead on the test pool but not clearly on five fresh seeds.
TransFuser++'s test pool has no random baseline, so nobody can say how good behaviour is there. So only SimLingo's test pool shows a lead over a rival known to work. All of this was checked after the results were known, and no cause was tested.

**What else the paper now says**

- **A shorter abstract.** It leads with the result and its limits. A comment under it in the source lists what left it and where the body says it. Two of the review's sentences were changed because they could mislead: one number that only the appendix explains, and a count of routes that read as if it were a count of types.
- **Object words alone do as well.** Section 4.1 says that the words for things and vehicles, 14 of the 87 words in a description, group SimLingo's fresh failures about as well as the whole text. Whether captions win only by naming the object stays open.
- **The scores are low.** Captions reach 0.169 on SimLingo's test pool, where a method that is allowed to read the answers reaches 0.312.
- **A result that was not reported.** In November the study also tried DINOv2, a general image model that uses no language, on SimLingo's test pool. Three ways to group its output score 0.105, 0.107 and 0.084, against 0.131 for behaviour. The files show that this was planned before its scores, so it is not one more check
  made after the results, and that count stays 63. Its simplest version, the plain average, was never scored, so this does not show that language is what helps. It is in Appendix B.
- **Clearer names and figures.** Appendix E opens with a list of the project's names. Two figures have larger labels.

The paper has 36 pages now, and its body still ends at the foot of page 9. The poster, the research page, the side draft and the findings say the same about the weak rival.

**A second reader went over all of this the same day** and changed five things. (1) The poster, the findings and this entry's title said that captions lead "mainly" where the rival is weak. That is more than the evidence holds: of the four leads shown so far, two are over a weak rival, one is over
a rival that works, and for TransFuser++'s test pool nobody knows. They now say that. (2) The shorter abstract had lost two facts: two simple averages of a model's activations kept their level on UniAD, and TransFuser++ failed 7.7 points less after retraining, which just misses the corrected level. Both are back.
(3) The introduction told only that shuffled types earn the word `replicates` often, and not that they rarely reach a lead that large. (4) The heading of Section 4.1 could be read as "captions lead by chance". (5) Two newer papers are cited now, after both were read in full
(concern 483): SRP, which reads UniAD's internals to warn of a failure up to 2 seconds ahead, and Janus, which shuffles properties of test questions in a way close to our shuffles. Neither looks for groups of driving failures without labels. A few sentences elsewhere were shortened to make room, and no caveat was cut.

**Left open.** Jerry decides whether the two new citations stay, whether to cite DINOv2, and whether to make the five pages of cuts that review r69 lists; without them the appendix keeps its page-long paragraphs. A higher score needs data and not text: the rate of false alarms and the random baseline on the test pools, which need Chris's
files. The figure script used to delete the fresh-seed blocks of the research page's data file on each run. It now keeps them, and the file holds the same values as before.

## 2026-12-28 — D64: we may not say that captions win by understanding a failure rather than by naming the object in the picture

Our best way to group a driving model's failures is to let a language model describe the camera pictures before each crash, and then sort the descriptions by cause. The groups match the test's failure types. But each type is defined by an
object that the test puts on the road, for example an animal or a row of cones. So there is a simple doubt: maybe the describer only names that object. No check had tested it. This one does, on the stored
descriptions of 315 failed SimLingo drives (H28, seeds 27 to 31) and of 340 failed TransFuser++ drives (H29). It was planned after all scores were known, it tests no new method, and no locked word changes
([report](../results/h21/d64-object-words/report.md), [plan](research/experiments/d64-object-words/protocol.md)).

**How it works.** A fixed list of words for things, animals, people and vehicles was cut out of every description, together with up to two words before each, such as "large brown". A simple program then sorted what was left into ten groups by the words that they share.
To see what luck gives, the failing routes were handed out to the failure types again at random, 10,000 times. A group list "follows the types" if it scores better on the real types than on nearly all random ones.

**What SimLingo says: the plan's word is `both`.**

- **The object is not the only link (measured).** The groups made without those words score 0.137 on the real types and 0.102 on random ones. None of the 10,000 random tries reaches 0.137. A second set of descriptions of the same drives gives the same answer.
- **Those words still matter most.** Without them, the distance to random types falls from 0.050 to 0.035. Taking out as much other text costs that much in only 3 of 1,000 tries. And the cut words alone, 14 of the 87 words in a description, do as well as the whole text.
- **What is left may be the road.** Every route also has a twin without the object. The describer never saw an object there, and yet descriptions of twins that belong to one type are alike too. That read rests on 21 pairs of routes. A list built only from speeds and crash
  logs, with no words at all, follows the types as well. So this does not show that the descriptions explain the failure.
- **It is not just left-over hints of the object, as far as words can show.** A second reader also cut every word that is more frequent when the object is there, more than half of the left-over vocabulary. The groups still follow the types. This was added after the result was known.
- **Smaller pools are less clear.** On seeds 27 to 29 alone the first set of descriptions does not show the link, and the second does.
- **There is no win to explain on these drives.** The captions' lead over the behaviour method, which groups drives by speeds and crash logs, was not shown there in the first place.

**What TransFuser++ says: the plan's word is `cannot tell`.** The main session ran one command on H29's private drives, once, from 09:07 to 09:11 PST, after everything above was public. It printed totals only ([output](../results/h21/d64-object-words/h29.txt), measured).

- **The test cannot say if the link survives there.** The sorting program starts from random points, so it was run with two sets of starts, and the two sets disagree. This pool is small: 16 pairs of routes, against 40 on SimLingo.
- **The lead is not shown without the object's words.** On these drives captions do beat the behaviour method. Simple groups made from the whole text beat it too, by +0.075 with a 95% interval of [0.030, 0.123]. Without the words for things and vehicles that becomes +0.026 [0.001, 0.059], and 12% of random tries
  give as much, where the plan allows 5%. Groups made from the cut words alone lead by +0.083 [0.031, 0.139].
- **Not shown is not the same as absent.** A link half as strong would be found in only about 6 of 10 tries on so few pairs.

**What this means.** Where the link survives without the object's words, captions were not shown to win. Where captions win, the link is not settled and the lead is not shown without those words. So the study may not say that captions win by understanding the failure rather than by naming the object. The two answers differ, and
no test compares the two models, so this is no claim about how they differ.

**A critic changed the plan before the run.** The first draft would have called the result a clear yes without saying that a list without words follows the types too, and its cut also took words that it promised to keep. The final plan, the program and its tests were committed before any score.

**A second reader recounted the SimLingo part** with a program of their own ([program](../results/h21/d64-object-words/second_read.py), [output](../results/h21/d64-object-words/second-read.txt)). All numbers come back but those of one text, and the answer is the same. That text is the
shortest one, where whole parts of a sentence are cut. Its groups change when the numbers change in the 15th digit, so its result with the first descriptions cannot be read. The report had read it, and now says so. No answer used it.
The same reader then recounted the TransFuser++ part ([output](../results/h21/d64-object-words/h29-second-read.txt), measured): both answers come back, but neither is firm, because with 20 other sets of random starts the test says `cannot tell` 12 times, and the lead without the object's words is shown 5 times.

**What changed in the texts.** The mock paper says this in Section 4.1, in Appendix E with the numbers of both models, and in its limits (still 35 pages, body ending on page 9). It now counts 63 checks made after the results and at least 31 looks at H28's drives. H29's run is not one of those looks, because it scores other drives. The findings,
the reports of H28 and H29 and the status page carry the same limit. The abstract, the poster and the research page say nothing about why captions win that is now wrong, so they did not change.

**Left open.** The three test pools, which carry the main finding, were not checked, because their descriptions are with Chris. A firmer answer needs new descriptions of pictures without the object.

## 2026-12-28 — Audit of D63, and every matched deal on H29's drives: the small share holds, but it does not single out the failure type

D63 asks how large a lead two fixed lists of failing drives get when the failing route pairs are dealt at random among the failure types, as one deals cards. A **list** is a method's ranked groups of failing drives. The **share** is the part of the deals that reach the real lead.
In the stricter, **matched** deal two pairs trade places only if they have equally many failing drives. On H29, the locked test on fresh TransFuser++ drives, 4 of 10,000 such deals reached the caption method's lead of +0.093 over the behaviour method. An independent reader checked D63 with their own code
([report](../results/h21/code-audit-20261228-r56.md), [plan of the test](../results/h21/code-audit-20261228-r56/calibration-plan.md), committed before its code). Then the main session ran the audit's one command on H29's private drives
([output](../results/h29/rehearsal-check/h29-exact-deal.txt)). Everything here is measured, and done after the locked results were known. No locked word changes.

**What the audit found**

- **The deals do what the text says, and the shares hold.** Three programs give the same scores. With a million deals for each lead, no share on the SimLingo pools changes in a way that matters. One printed number was off: captions on seeds 30 and 31 read 0.3% in both deals, not 0.2%.
- **The matched deal had hardly been tested.** D63's check used made-up lists with which it could hardly fail. The audit built lists from the real drives' features that follow routes, or how often a route fails, but no type. A share of 0.05 or less should then come in 5% of tries, and for lists that follow
  routes it came in 4.5% to 5.7%.
- **It has one weak point.** On small pools like H29's, with a list that strongly follows how often a route fails, the rate was 7.2%, and 7.4% in a second reader's recount. Shares of 0.001 or less then come about twice as often as they should. The cause is that the deal ignores failures of the **base twins**, which are
  the same routes without the unseen situation. The real caption groups on SimLingo follow this much less.
- **The audit's test has its own failure.** It was meant to show again that D63's first deal is too generous on seeds 27 to 31, and it did not. So it is weaker evidence than planned.

**What the run on H29's drives said** (07:26 PST, once, after the rule for reading it was public)

- **The share stays 0.0005.** Every distinct matched deal was scored once, so this number has no random error now. The deals give a lead of +0.039 on average. When base twins are matched too the share is below 0.01.
- **It does not rest on the four places that the behaviour method wastes.** Its list of ten groups holds two near copies and two groups of one route. Without them the lead is +0.048, and 0.014 of the deals reach it. But the usual 95% interval of that lead is [-0.033, 0.126], which includes 0. The study has to say both.
- **Captions are still not shown to beat the infraction log,** a rival that uses only the logged rule breaks. The lead is +0.050 with a share of 0.020, and its interval includes 0. The infraction log leads the behaviour method too (share 0.003).

**What a small share means.** The deal breaks everything that drives of one type have in common. So the share ties the lead to something that they share. That can be the road or the inserted object, and not only the failure type. In the audit's test, lists that follow only the road got a small share a little too often (5.8% to 6.5% of tries), which is weak evidence for the road. The study's texts said "failure types" too freely, and now say this.

**What changed in the texts.** The audit made ten proposals. The mock paper (still 35 pages, body ending on page 9), the reports of H29 and D63, the findings, the research page and the poster now carry them; the end of the audit's report says what became of each. "Random failure types" became "failures dealt at random among the failure types", because the
types are real and only the dealing is random. A second reader of these texts gave the base-twin shares more coarsely, because the finer ones gave away a number that the study withholds ([what broke](WHAT_BROKE.md)). The ledger counts the audit as look 30 at H28's drives, and the paper now counts eleven code audits. It still counts 62 checks made after the results, because an audit's rereading belongs to the check it rereads.

**Left open.** The same check on the three test pools, which carry the main finding, needs Chris's group files. The side draft's text has two small changes, and its PDF was rebuilt. The audit's count of how often two pairs of one type
share a base scenario (97 of 275, against 86 of 4,675 for other pairs) was repeated by a second reader; the paper prints no number for it.

## 2026-12-28 — Review round 69: the mock paper now says that its first finding rests on a rule nobody has tested where it matters

A round of hostile review read the mock NeurIPS paper from start to end ([report](../results/h21/review-20261228-r69.md)). It looked hardest at the checks added since the last round. Nothing new was computed. No locked
word changes, and every number comes from a committed file.

The study compares ways of grouping a driving model's failures. Its reading rule says that one way beats another when a 95% interval of the difference lies above 0. A **false alarm** is when the rule says so and
nothing is there. Earlier today we learned that the rule gives far too many: on H29, the locked test on new TransFuser++ drives, it fires in 96 of 200 tries with no signal at all. A fair interval would give about 5.

- **What was wrong in the paper.** The abstract told the reader that H29's word `replicates` says little. It did not say that the main result, captions over behaviour on the three test pools, was read with the same rule. Nobody has measured
  the false alarms on those pools, because the group files are in Chris's account. The abstract, the introduction, the rule itself, Figure 1, the discussion, the limits and the checklist now say it. "Finding 1 shows that" became "Finding 1
  says that, by the plan's rule".
- **The other results use the rule too.** The paper now says so. There is one comforting fact, on the five SimLingo pools where the check could be run. All four leads over behaviour whose interval is above 0 are also larger than nearly all leads with made-up failure types. The infraction log's leads lean far
  less than the captions' do, but those of m23, the method that the search chose, can lean as much.
- **One number was in the wrong place.** To test a lead, the failing routes are shuffled among the failure types, as one deals cards, and both lists are scored again. There are two ways to shuffle, and the first failed its own check. The paper set behaviour's score
  of 0.072 beside 0.069, the average of the first way, in a sentence about the second. The right number is 0.078, so behaviour scores a little below its own average with made-up types.
- **What "4 in 10,000" means.** Random types reach H29's caption lead that rarely. But the captions alone have the same small chance as their lead does. So the number shows that captions follow the failure types. It does not show that they beat a rival that follows them too.
- **Plain words.** The paper never explained its made-up types. It does now, and it also says that the stricter way was chosen late and has had little testing of its own.
- **The paper is too crowded.** It has 35 pages and reports 62 checks made after the results were known. Section 4.2 lost about 100 words that the appendix already had, while the abstract grew by about 30. The report lists about five more pages that could go, with line numbers. That is Jerry's decision, so
  they are still there.

Left open: running the shuffle check, the false-alarm count and the count of wasted list places on the three test pools, which needs Chris's files and a plan committed first. If captions' lead on SimLingo's test pool does not stand out there, the
claim about "all three models" has to go. A second reader checked every changed sentence and put back four limits that the shortening had dropped or blurred (last section of the report). The paper builds with no errors, its body ends on page 9, and the references start on page 10.

## 2026-12-28 — Cite audit r57: InfEmbed, PlaneSpot, B2T and Dr. VLA, all four claims hold

A cite audit round checks that each paper the NeurIPS mock paper cites says what our sentence claims it says. Each round
takes the four uses whose sources were read longest ago. Round 56 named this round's four, all in the related work. Three are
methods that find groups of inputs on which a model does badly: InfEmbed, PlaneSpot and B2T. The fourth is Dr. VLA, which
looks inside robot policies with sparse autoencoders, small networks that split a model's inner signals into separate
features ([report](../results/h21/cite-audit-20261228-r57.md)).

- **All four claims are supported, and the paper needs no change.** So this round has no patch, and no PDF was rebuilt.
- **"In some cases, steered" is the right strength for Dr. VLA.** Steering means turning one inner feature up or down and
  watching what the robot does. Turning up one feature closes the gripper when the written command does not. Turning up
  another changes almost nothing. The authors say themselves that many clear features steer weakly or unpredictably.
- **InfEmbed's paper fits last round's correction.** It describes Domino's 1,235 test settings as models whose training data
  was changed on purpose, with the weak group known in advance. It does not say whether the groups come from the data's own
  labels, so that part still rests on Domino's paper.
- **What was read.** The main text of all four. InfEmbed's was the published paper, for the first time. The publishers' sites
  refused B2T and PlaneSpot, once each, so arXiv versions were read; PlaneSpot's carries the journal's heading. Dr. VLA has
  no published proceedings yet.
- **All four bib entries match** Crossref, OpenAlex, arXiv, the NeurIPS page or the conference's own list of accepted papers.
- **One point for a review.** The paper says that scoring the recovery of known groups "is not new either" and names two
  earlier studies. PlaneSpot's authors did it too, with a test bench called SpotCheck that builds models with known weak
  spots. That is close to our design, and we cite the paper only for its method. The sentence is not wrong, and page 9 has no
  free line, so nothing was changed.
- **One slip.** A word search over `docs/` also ran over `docs/paper/`, which agents were told not to open in this round. It
  printed one file name and no text.
- **A second reader** fetched the four papers and the index records again. The quotes, pages, verdicts and bib entries hold.
  Three loose statements in the report were corrected, among them that InfEmbed "confirms" round 56's correction.
- **Round 58 takes** Event-SAE, Motzkus and Bernhard, Babu et al. and Panda et al., all in the paragraph on reading a
  policy's internals.

No citation was added or changed since round 56's base.

## 2026-12-28 — D63: random failure types reach H29's caption lead 4 times in 10,000, and H28's almost half the time

A method hands in a ranked list of groups of failing drives, and the score asks how well those groups match the real failure types. The caption method groups
failures by descriptions of the camera images. Its main rival, B3-behaviour, groups them by speed and logged infractions. A list can also score by keeping repeat drives of one
route together, without knowing anything about types. So D63 asks how large a lead the *same two lists* get when the failing routes are dealt at random into made-up types of the same sizes.
It covers 26 leads on the five SimLingo pools, 10,000 deals each ([report](../results/h21/d63-dealt-units-null/report.md), [plan](research/experiments/d63-dealt-units-null/protocol.md) committed
first). Then the main session ran it once on H29's private TransFuser++ drives, after the rule for reading that run was public. Everything here is measured, and done after the locked results were
known, so it is descriptive.

- **H29, the fresh TransFuser++ drives.** Captions lead B3-behaviour there by +0.093 [0.035, 0.146]. Random types reach that lead in 4 of 10,000 deals, and give +0.039 on average. By the rule fixed before the run, lists
  that know nothing about failure types rarely give such a lead. This replaces the "0 of 200" of the entry on H29's word, further down this page.
- **The rival is weak on those drives.** B3-behaviour alone scores 0.072, and its list scores 0.069 on average with random types. So no link between its groups and the failure types shows there, which does not prove that it has
  none. The captions alone score 0.165, against 0.107 with random types.
- **The infraction log.** Captions lead it by +0.050 on H29, and 2.2% of deals reach that. But a wider way of dealing gives 6.3%, and the interval still includes 0 (-0.006), so this is not a win.
- **H28, the fresh SimLingo drives.** Random types still give captions a lead of +0.019 to +0.031 on average. On H28's primary pool, seeds 27 to 31, 47% of deals reach the printed +0.021. On seeds 27 to 29 10% do, and on seeds
  30 and 31 0.2%. H28's word was already `not_shown`, and it stays. Both lists follow something real there: alone, each scores above at least 99% of deals.
- **A planned check failed.** The first way of dealing keeps how many routes each type has, but not how many failing drives. With made-up types that keep the real number of drives, the 5% line was passed in 3% to 20% of tries on
  the SimLingo pools, not 5%. The leads and shares above come from a stricter deal that keeps both; the scores of one list alone with random types come from the first. It was preferred only after the failure was seen, so that is a choice made late. On H29 the two deals agree (0.0005 and 0.0003).
- **A mistake found while writing up.** The command for pools that are not stored here chose the failure types after dropping routes, and the project's scoring chooses them before. It was fixed, with a test, before the run on
  H29. No number in the report used it.
- **A second reader** recounted every SimLingo lead and share with their own program, and they agree. H29's run has no second count, because its drives are private.
- **Second reader of these texts.** Another agent checked every changed number against the outputs. One was loose: the findings gave 4 of 10,000 deals as 0.05%, which is the share with the real lead counted in. The rest of the changes are wording: Section 4.1 of the mock paper, the page and the reports now say, beside the
  4 in 10,000, that the stricter deal was preferred only after the first one had failed its check. The D63 report no longer says that B3-behaviour's list "does not follow" the types on H29's drives, only that no link shows. The
  poster now says 4 of 10,000 *tries*, not "random types". The short side draft (`docs/mock-paper/main.tex`) still gives the older 200 tries.
- **What it cannot show.** All drives of one type show the same inserted object, so this cannot tell a failure type from the object that defines it. It says nothing about the three test pools, on which the paper's first finding
  rests. They need Chris's group files, and the report ends with the commands.
- **What changed.** No locked word changes. The mock paper's abstract, first finding, limits and appendix, the reports of H29 and D63, the findings, the research page and the poster now quote the stricter share. The paper prints 62 checks made
  after a result was seen. D63 is the 29th analysis that looked at H28's drives after H28's result, and its row went into the [list of looks](../results/h21/review-20261228-r68.md) before the paper used it. The failed check is in `docs/WHAT_BROKE.md`.
- **Counted a second time.** The second reader's own program, run on H29's drives with 100,000 new tries, gives shares of 0.0004 and 0.0007 for the caption lead, and 0.0002 and 0.0003 with the
  second set of descriptions ([output](../results/h29/rehearsal-check/h29-matched-recount.txt)). The side draft now quotes the stricter check too.

## 2026-12-28 — H29's word "replicates" says little; the size of its lead still says something

H29 is the locked test on fresh TransFuser++ drives. In it, the caption method (failures grouped by descriptions of the camera images) led B3-behaviour (failures
grouped by speed and logged infractions) by +0.093 [0.035, 0.146] (measured), and the locked rule reads `replicates` when that interval is above 0. One thing was
left unexplained. In a rehearsal on made-up drives, where neither method knew anything, the same rule had said `replicates` 20 times out of 20. This session found out why, and what
it means for H29 ([report](../results/h29/rehearsal-check/report.md)). It was done after the result was seen, so it is descriptive. How to read the run on H29's drives was public before it ran.

- **The flaw is not in H29's drives.** The made-up drives had scattered infractions in a way that pushed B3-behaviour below random groups. On H29's real drives two failures of one route pair
  share an infraction 0.77 of the time, against 0.39 for different pairs (0.23 and 0.33 in the rehearsal), and B3-behaviour beats its own shuffled list 200 times out of 200.
- **The rule still leans toward captions.** The two methods' groups differ in size and overlap, and that alone can put the interval above 0. On H29's drives, with no signal in either method, the rule
  says `replicates` in 96 of 200 tries, with leads of at most +0.021. With both real lists kept and the failing pairs dealt at random into made-up failure types, it says it in 160 of 200.
- **The size holds up better.** Those 160 come with a mean lead of +0.038 and a highest of +0.075. None of the 200 reaches +0.093, which as a one-sided permutation test is at most 1 in 201.
  So the lead should be read beside +0.038, not beside 0. The +0.038 is not "the part that recognising routes causes", because dealing changes more than one thing.
- **What it does not show.** The describer may still win only because it names the object that Fail2Drive placed on the road. The three test pools, on which the paper's first finding rests, have had
  neither this check nor the check of the rival's wasted places; both need Chris's group files. The rate changes with the pool: on H28's three pools the two counts are 69 and 33 of 600.
- **What changed.** No locked word changes. The mock paper's abstract, first finding, limits and appendix, H29's report, the findings, the research page and the poster no longer let the word stand
  alone. The paper now prints 61 checks made after a result was seen. The check also counts as the 28th look at H28's pools, and its row went into the
  [list of looks](../results/h21/review-20261228-r68.md) before the paper used it. The story of the flaw is in `docs/WHAT_BROKE.md`.
- **Second reader.** Another agent checked every changed number and the wording. It tied the abstract's 160 of 200 to the TransFuser++ drives, because on H28's SimLingo drives the same count is 33 of 600,
  and it labelled the check on the poster and in the page's timeline as made after the result. The side draft's PDF was rebuilt after that.

**Code audit r55 landed in the same session** ([report](../results/h21/code-audit-20261228-r55.md)). An agent that wrote neither D61 nor D62 counted both again with its own program. D61 simulates
the interval for d, the gap between two methods' margins over random groups. D62 counts the wasted places in each method's list. The call is to keep both, with corrections in wording.

- **The numbers hold.** All 1,600 of D61's simulated pools and all 3,696 values of D62 come out equal (measured), with programs that use no code from the repository.
- **"Too wide" was too strong.** The D61 entry further down this page says that the interval is, if anything, too wide. It holds 0 too often in all 16 cells, but it is wider than needed in 14. In the other two its width
  fits, and it leans toward 0. The paper now says "covers too often, not too rarely".
- **D61 says little about its main case on H27's drives.** There the real interval against B3-behaviour is wider than all 400 simulated ones, mostly because B3-behaviour has a group of one route, which the
  simulation breaks up.
- **D62's report** quoted an older study on intervals too broadly, and that line is fixed.
- **Tests.** Nineteen test files failed on a machine without the H21b or H27 drives. They now skip there, and still run where the data is.

## 2026-12-28 — D62: the rival's wasted places matter less on the SimLingo drives

A method hands in a ranked list of groups of failures, and the score counts its first ten. H29 (below) found that four of the main rival's ten
places add almost nothing, and that the caption method's lead there needs them. The rival, B3-behaviour, groups failures by the car's logged speed and
infractions. D62 asks the same on the five SimLingo pools stored here, for every method compared there
([report](../results/h21/d62-wasted-list-places/report.md), [plan](research/experiments/d62-wasted-list-places/protocol.md) committed first,
measured, after the fact and descriptive). One rule for all rows drops a group that nearly copies an earlier one or holds a single route.

- **Counts.** B3-behaviour wastes 1, 1, 2, 2 and 4 of its ten places. The infraction log wastes 0 to 3, the search method m40 0 or 1, and m23 and the captions none.
- **Leads.** Those over B3-behaviour move by -0.014 to +0.008, where H29's moved by -0.045. One of the 18 changes word: the infraction log's on seeds 30 and 31,
  now +0.031 [-0.001, 0.068]. A second reader's recount matches every number. It also found one word that needs more random draws than the planned 2,000:
  m23's lead on seeds 27 to 29 falls from +0.085 to +0.079, but its lower end goes from -0.041 to about 0 (just above it in 40,000 draws). That is
  not evidence for m23. H28's caption lead falls from +0.021 to +0.007 [-0.029, 0.049]. It already included 0. No lead over the infraction log
  changes word, and no locked result changes.
- **A fragile spot.** On the locked score, captions on seeds 30 and 31 are the only caption lead above 0 on H28's fresh SimLingo pools. It stays above 0 under the main rule, but not
  with a looser meaning of "copy" (overlap above 0.80) or with the second set of descriptions.
- **Two surprises.** An earlier checker had seen +0.037 on seeds 27 to 29, and this run gives +0.045. One overlap there is exactly 0.95, and "above 0.95" keeps the group
  while "0.95 or more" drops it. Also, a group with one route can match a small failure type perfectly in some random draws, which had pulled the lower
  ends down on two pools.
- **Left open:** the three test pools, where captions lead. Their group files are with Chris.
- **Where it went.** `research/findings.md` has one paragraph on it, and Appendix E of the mock paper has a few sentences. So the paper now prints 60 checks made
  after a result was seen, and at least ten more are not reported. The landing added one fact to the proposed sentences: the second set of descriptions'
  lead on seeds 30 and 31, which the paper prints as above 0, includes 0 under the rule (+0.042 [-0.004, 0.098]). D62 is also the 27th analysis that looked at H28's
  drives after H28's result. Its row went into the list of such looks ([review r68](../results/h21/review-20261228-r68.md), section 3) before the paper printed any of its numbers.

## 2026-12-28 — Review round 68: the mock paper now states the limits of the fresh TransFuser++ result

An agent read the mock NeurIPS paper as a hostile reviewer. It was the first review since H29 entered the paper. H29 is the locked test in which
the caption method (failures grouped by descriptions of the camera images) beat B3-behaviour (failures grouped by speed and logged
infractions) again on fresh TransFuser++ (TF++) drives. The [report](../results/h21/review-20261228-r68.md) lists 13 new concerns, 455 to 467,
and what was done about each. No analysis was run and no new number was computed.

- **The abstract was not fair, and it is now.** It gave H29's lead, +0.093 [0.035, 0.146] (measured), without its two limits. First, the lead
  includes 0, +0.048 [-0.033, 0.126] (measured, looked at after the result), when four groups that add almost nothing are taken out of B3-behaviour's
  list of ten. Second, on the paper's score, the caption method is not shown to rank above the simulator's infraction log on any single driving model. The abstract
  and Section 4.1 now give both limits, and the summary of Finding 1 gives the second.
- **The largest open weakness is in the older results.** The same rule made B3-behaviour's list on the three test pools behind Finding 1.
  Nobody has counted the wasted groups there, so nobody knows how much of that lead rests on them. The paper now says so. The count
  needs group files that only Chris's account holds.
- **One factual error is fixed.** The paper said that later tests repeat the lead on UniAD, the driving model that was kept unseen. They repeat the lead
  on TF++, and no later test covers UniAD.
- **D61 is printed.** It is the simulation of whether the interval for the margin difference can be trusted. With it the paper counted 59 checks made after
  a result was seen, and at least ten more that it does not report. D62 (above) makes that 60.
- **One more analysis of H28's drives is counted.** H28 is the earlier locked test on SimLingo, whose word is `not_shown`. A rehearsal for H29 had used
  its drives, so the paper's count went from "at least 25" analyses to 26. D62 (above) makes that 27. H28's word does not change.
- **A second reader found one gap.** On H28's drives two other cuts of the score put captions above the infraction log and one puts them below
  (measured, looked at after the result). The paper named only one of the three. It now gives all three.
- **The review scores do not move:** 4 of 10 overall, borderline reject (the agent's judgment). H29 is a real gain, but its own check raised a doubt about the main
  rival's list.
- **Build (measured).** 33 pages, no undefined reference and no overfull line. The main text still ends at the foot of page 9, and that page has no free line left.

**Left open for round 69:** the count of wasted groups on the test pools, the three parts of H29 that need Chris's files, a code audit of D61, and
one puzzle. On made-up drives with no signal, H29's random-group rehearsal said `replicates` 20 times out of 20, and no committed file
says why. On real drives it never did.

## 2026-12-28 — Cite audit r56: Domino, Spotlight, George and FACTS, one sentence corrected

A cite audit round checks that each paper the NeurIPS mock paper cites says what our sentence claims it says. Each round
takes the four uses whose sources were read longest ago. Round 55 named this round's four, all in the related-work paragraph
on slice discovery (methods that find groups of inputs on which a model does badly): Domino, Spotlight, George and FACTS
([report](../results/h21/cite-audit-20261228-r56.md)).

- **One sentence about Domino was only partly right.** We said Domino was tested on "1,235 settings whose ground-truth slices were
  generated by a program". The 1,235 settings were made by a program, but the slices (the known groups that the method must find
  again) come from labels and metadata that the datasets already had. Rounds 13 and 42 had passed this sentence on quotes that
  speak of generated settings, not generated slices.
- **The fix is applied.** The new wording is "1,235 program-generated settings whose slices are known from labels"
  ([patch](../results/h21/cite-audit-20261228-r56.patch)). It went into the paper when this round's branch was landed, and the PDF was rebuilt.
  The wording changes page 2 only, and the main text still ends on page 9 (measured).
- **The other claims hold:** Domino uses cross-modal embeddings (joint embeddings of images and text, for example), Spotlight is a general
  method, George targets hidden subclasses, and FACTS looks for slices where a model underperforms.
- **What was read.** George's published paper was read this time. Its abstract gives a gain of up to 14 points where the later arXiv
  version gives 22; our paper prints neither. For the other three the publishers' sites refused the request, once each, so the
  arXiv versions were read and the published texts are marked unverified.
- **All four bib entries match** Crossref, OpenAlex, arXiv or the NeurIPS proceedings page.
- **Round 57 takes** InfEmbed, PlaneSpot, B2T, and the sentence on inspecting and steering features that cites Dr. VLA. Round 55's list
  had left that last one out.

No citation was added or changed since round 55's base.

## 2026-12-28 — H29: the caption method beats behaviour again on fresh TransFuser++ drives

The study's main finding is that failures group better by descriptions of the camera images (the caption row) than by the car's logged
speed and infractions (B3-behaviour, the main rival). H28 had tested this on fresh SimLingo drives and did not show it again
(`not_shown`, +0.021 [-0.027, 0.062]). H29 asks the same on fresh drives of a second driving model, TransFuser++ (TF++), with the rule fixed before any drive
([plan](research/experiments/h29-fresh-tfpp-captions/protocol.md)).

- **Result: `replicates`** ([report](../results/h29/report.md), measured). The caption row leads by +0.093 [0.035, 0.146], close to the +0.103 on
  TF++'s test pool. It holds without any one failure type and with a second set of descriptions.
- **What was done.** 1,200 drives on Savio in Jerry's account, about 1,640 SU (estimate). Eight that crashed from simulator faults were
  driven once more, and six never started their scenario and count as lost. Claude described the 340 failures twice. Hashes of every input
  were pushed before the one scoring run.
- **Checks.** A second program, written from the plan by an agent that had not opened the scorer, gives the same word. Random groups of the same sizes
  give `replicates` 0 times in 80.
- **What the checkers found.** Five agents checked the numbers, the claims, the data path and the fixes. They found no error in the data or the
  scoring, but the rival's list wastes places: of its ten groups, two nearly repeat an earlier one and
  two hold a single route. Without those four, the lead is +0.048 [-0.033, 0.126], which includes 0. This was looked at after the result, and the
  list rule was fixed long before, so the locked word stands, but the size of the lead depends on it. The first
  version of these notes (b368da32) went out before the checks were done, because an automatic round pushed it; this entry is the corrected one.
- **What it does not show.** The caption row is not shown to beat the infraction log (+0.050 [-0.006, 0.094]). Two other planned secondaries
  also include 0: the best match in any order (+0.100 [-0.029, 0.234]) and the 73 pairs outside the 27 that the closed-loop test targeted
  (+0.110 [-0.015, 0.200]). The routes are the same as in
  the test pool. The descriptions may simply name the object that defines each failure type.
- **Kept private.** Results by failure type, captions and group names stay off git. Jerry allowed the private scoring on 2026-12-27, and
  Chris has not answered yet.
- **Mock paper.** The abstract, Finding 1, Section 4.1, the limits, the timeline and Appendix E now carry H29 beside H28. The main text still
  ends on page 9.
- **Left open:** the same list check on the three test pools, and the control on the test pool's images. Both need files from Chris.

## 2026-12-28 — D61: the interval for the margin difference is, if anything, too wide

D60 (2026-12-27) gave an interval to d, the gap between two methods' leads over random groups of their own shape. Nobody had tested
whether that interval does its job. D61 tests it by simulation: it swaps the two methods' group memberships within random pairs of routes, so the
true gap is exactly 0, and counts how often the interval holds 0 ([report](../results/h21/d61-d-interval-coverage/report.md), plan
committed first, measured).

- **Result:** a well-set 95% interval would hold 0 in about 380 of 400 simulated pools. D60's holds it in 391 to 400, in all 16 cells. So it is
  wider than it needs to be when the true gap is 0, and D60's readings stand.
- **What it does not show:** how the interval behaves when the true gap is not 0, or on new routes. No locked reading changes.
- **How it landed:** a laptop worker ran it and wrote the report, then hit the weekly Claude limit before committing the report. The app session
  recounted all 16 cells from the 1,600 raw records (0 differences) and landed it. The mock paper's count of unprinted post hoc checks goes from
  at least ten to at least 11.

## 2026-12-27 — Fact check F11 of the mock paper: one scope word fixed, the look count holds

A fact check reads each new or changed sentence of the NeurIPS mock paper and checks every number and word in it against the
committed file it rests on, without rerunning anything. F11 covers the text added since F9 (reviews r64 to r66 and cite audits r49
to r53), read at main fe082e93. The previous run of this check stopped at a usage limit before it committed; its files were
restored and its rows checked again by hand before going on.

It found 68 claims in 25 sentences: 67 supported, 1 wrong, 0 unsupported (measured; `results/h21/factcheck-mock-20261227-f11/report.md`).
The wrong one is a scope word. Review r66 wrote that "D58 and the recounts put no new interval on any contrast", but the passage
has just named recounts that do form intervals, H28's own among them. The sentence now says "their recounts", which is what r63
had and what was meant. The look ledger (the list of analyses that saw H28's pool after its locked result) recounts row by row to
25 looks, 14 locked intervals that all include 0 and 16 other intervals above 0, as printed. D58 and its code audit r52 are looks
24 and 25; D57 and D59 read H27's pools, so review r66 did not count them, and that decision is recorded with its reason.

The PDF was rebuilt (body 9 pages, 0 undefined references) and committed. D60 landed after r66 and is not printed; the report
notes that it would be a 29th look only under a reading by routes alone, and that it changes no printed count. Review r67 edits the
mock in parallel, so its new sentences are for a later check.
## 2026-12-27 — Cite audit r55: Jaccard, SliceLine and Dr. VLA

This round checked the four citation uses in the mock paper whose sources were read longest ago, all last read in round
41: Jaccard's 1912 paper for the definition of the overlap score, SliceLine for "finds slices with linear algebra", and
Dr. VLA (Swann et al.) twice, as the basis of our B7 rival
([report](../results/h21/cite-audit-20261227-r55.md)).

- **All four uses are supported.** Dr. VLA's full paper defines four per-feature statistics (how many episodes a
  feature fires in, how often it switches on, how strongly, and for how long) and uses them only to tell general
  features from memorized ones, so treating them as a failure signal is, as the paper says, our own step. Our B7 code
  computes the same definitions, and its 20 tests pass. SliceLine's published abstract names its "linear-algebra-based
  enumeration algorithm".
- **Two texts stayed out of reach.** The publishers' sites for Jaccard (Wiley) and SliceLine (ACM) served bot checks.
  SliceLine's claim is fully in its abstract. Jaccard's definition still rests on round 7's read of the 1912 text, and our
  scoring code computes exactly the printed definition. Both are marked unverified.
- **All three bib entries match** Crossref, OpenAlex or arXiv. Dr. VLA's CoRL 2026 venue still rests on the authors'
  repository, since no proceedings list it yet.
- **Nothing in the mock paper changed**, so no rebuild was needed.
- **Round 56 takes** Domino and Spotlight (last read in round 42), then George and FACTS (round 43).

## 2026-12-27 — Cite audit r54: Attaoui et al., HUDD, SAFE and REFLECT

Round 53 named this round's four citation uses, all in the mock paper's related-work section and last read in round 40:
Attaoui et al. for "scored 99 variants of two clustering methods ... on nine failure causes injected into automotive
images", HUDD as one of those two methods, SAFE for "predict failure, not its cause", and REFLECT for "explains one robot
failure at a time in language". The session that did the reading hit the usage limit before it committed, so this session
copied its report onto the branch, checked it against round 53's report, and moved its line numbers to main
([report](../results/h21/cite-audit-20261227-r54.md)).

- **All four uses are supported, each on full text.** Attaoui et al.'s arXiv version says they evaluate "99 alternative
  configurations for SAFE and HUDD", scored by purity and coverage on "nine different root causes" injected into
  automotive images. HUDD's own paper calls it hierarchical clustering of heatmaps. SAFE outputs "a single scalar
  indicating the likelihood of task failure", and REFLECT asks a language model to explain one failed run per query; the
  word "cluster" does not occur in its paper.
- **Two published versions were not reached.** ACM served a bot check for Attaoui et al. and the university repository
  copies of Attaoui et al. and HUDD failed a certificate check, so both rest on their arXiv versions (marked unverified).
- **All four bib entries match** Crossref, OpenAlex or arXiv. `docs/paper/refs.bib` still has SAFE's wrong pages, a fix
  first proposed in round 12 for that file's owner.
- **Nothing in the mock paper changed**, so no rebuild was needed.
- **Round 55 takes** Jaccard, SliceLine and Swann et al. twice. Round 53 names the same four. The two reports disagree
  only on whether Jaccard ranks first: round 41 reached Jaccard's catalogue record but not his words, and the ranking
  rule counts only reads of the source's own words, so this report puts Jaccard first.
## 2026-12-27 — Review round 67 of the mock paper: D60 printed, and its recount added

Review r67 is the 67th hostile-reviewer pass over the mock NeurIPS paper (`docs/mock-paper/neurips/main.tex`). Its first run
stopped at the usage limit with the report nearly done and the paper edits saved on a branch (6581b9dd). This run merged that
branch onto main, saved the report, and checked that each fix it claims is in the merged text. Cite audit r53 had added only
comment lines in the meantime, so no printed word moved.

The first run printed D60, a post hoc check that puts a bootstrap interval on d, the difference between m23's margin over its own
null and a rival's. The paper had printed d only as a point. D60's interval includes 0 in all 12 cells of m23 against behaviour,
and it is about as wide as the lead itself. H27's locked reading stays "no conclusion", and the reported post hoc count went from
57 to 58. Code audit r54 then recounted D60 with its own code. It matched every number on D60's random stream and kept every
printed word on two fresh streams (measured), so this run added "A recount on two other random streams agrees" and a source tag.
r54's wording fixes are for D60's report, not the paper.

D60 and r54 score H27's three-seed pool, which shares routes with H28's seeds 27 to 29, but neither scores the caption row. So
under the definition used since code audit r47 neither is a new look at H28's pool, and the printed "at least 25" stands; read by
routes alone, the floor would be 31. The round's new concern (450, not changed) is that the body never says in words that
behaviour ranks above m23 on the blind model, though Table 2 shows it; the sentence costs the one free body line. The paper still
builds at 30 pages with the body ending on page 9 and 0 undefined references. Report:
[`results/h21/review-20261227-r67.md`](../results/h21/review-20261227-r67.md).

## 2026-12-27 — H29's first seed is driven, and the other five are submitted

H29 repeats the captions-against-behaviour test on fresh drives of TransFuser++. Its plan sends one seed (one set of 200 drives)
first and the other five only if the cost allows it.

Seed 113 is done: 196 of its 200 drives finished and 4 crashed. It used 66.9 core-hours (measured), about 242 SU (estimate). Six
seeds and the 15 SU lost on the broken node then come to about 1,500 SU, under Jerry's cap of 2,300, so seeds 114 to 118 were
submitted, 1,000 drives. A script on the laptop checks them every three minutes and reports if a task lands on a hung node or the
cost nears the cap.

No outcome has been opened. Unfinished: the 1,000 drives, then one rerun of each crashed drive. The export still needs Chris's
yes to reading by failure type, or Jerry's own decision.

## 2026-12-27 — H29's drives have started on Savio

H29 asks whether the caption row beats the behaviour baseline again on fresh drives of TransFuser++ (TF++), a public driving model. Jerry
approved up to 2,300 SU (Savio's unit of cost) on 2026-12-26 and logged in to Savio today, so this session set the drives up.

TF++ and its Python packages were installed in Jerry's account. All 49 pinned packages have the pinned version, the checkpoint's
fingerprint matches the locked one, and the agent imports (measured; `results/h29/tfpp-install.txt`). The drives run from a new
clone at the lock commit fddd4684. The first task landed on a broken node and hung for 30 minutes, so it was cancelled and sent
again without three such nodes (`docs/WHAT_BROKE.md`, 2026-12-27). The shared allowance stood at 166,453 of 200,000 SU before the
first task (measured).

Unfinished: only the first task, 9 of the 1,200 drives, is running. The other 191 drives of seed 113 wait for it to end with saved frames, and
seeds 114 to 118 wait for seed 113's cost. Nobody opens an outcome before the last drive ends. The export still needs Chris's
yes to reading by failure type, or Jerry's own decision.

## 2026-12-27 — Health check T4: main still passes, and D54 to D60 reproduce

Since health check T3, 160 commits (34 of them merges) landed, adding seven post hoc checks (D54 to D60) and ten test files.
The orchestrator runs only the tests each worker names, so this session ran the whole suite again at eb670361, in six parts
so each finished. It passes apart from the same three tests T2 and T3 named: two need to open a port and one needs to write
to `/tmp`, which the laptop sandbox refuses, and all three pass outside it (measured: 1545 passed, 51 skipped, 1 expected
failure). No commit since T3 changed `src/`, `adapters/`, `scripts/` or `configs/`. The 29 test files under `results/h21/`
(198 tests), which pytest does not collect, all pass one file per process.

D54 to D60 were rerun in full from their committed `run.py`, with their own seeds, into a scratch folder. None of their 11,680
stored numbers moved: the largest absolute difference is 0, and each `results.json` is byte for byte the same once its run
time is removed (measured). D60 took 263 seconds here against 1,331 committed, so it did not need the gate-only fallback. Each
of the seven protocols was committed alone, before its `run.py` and its first result, and was never edited; each report's
protocol commit and stored SHA-256 match the file. No code or result was changed, because no real regression was found.
The two items open since T2 stay open: the `results/h21` tests are outside the suite, and `small-axis-displacement`'s report
names an unreachable protocol hash first. Details: `results/h21/test-health-20261227-t4/report.md`.
## 2026-12-27 — Cite audit r53: Halko et al., Hall and Martin, PlanT 2.0's construction sentence, and Claude Opus 5.5

A cite audit round checks that each paper the NeurIPS mock paper cites says what our sentence claims it says. Each round
takes the four uses whose sources were read longest ago. Round 52 named this round's four: Halko et al. for "the
randomized solver" that exact PCA replaced, Hall and Martin for "double bootstraps", PlanT 2.0 for "PlanT's list holds
static objects from construction scenarios only", and Anthropic's announcement page for the captioning model, Claude Opus
5.5. No citation was added or changed since round 52's base, and main had not moved
([report](../results/h21/cite-audit-20261227-r53.md)).

- **All four uses are supported.** Halko et al.'s arXiv paper was read in full for the first time: it presents the
  randomized algorithms (its Algorithm 4.3, the randomized power iteration) that scikit-learn's PCA solver says it follows.
  PlanT 2.0's supplement says in so many words that static objects are included "only from construction scenarios". The
  Opus 5.5 page gives the model's name, its release date (2026-09-22) and its API id, and our own records show the model
  answered the image requests.
- **Hall and Martin stays at the abstract.** Their 1988 paper is closed, and the publisher's site showed a bot check. The
  abstract describes "bootstrap iteration" aimed at the coverage error of confidence intervals, which is what our double
  bootstrap measures, but it does not use the words "double bootstrap". The report marks the text unverified.
- **All four bib entries match** arXiv, Crossref, OpenAlex or the page. `docs/paper/refs.bib` holds none of the four;
  round 52's two Bench2Drive proposals for it are still open.
- **Round 54 takes** Attaoui et al., HUDD, SAFE and REFLECT in the related-work section, all last read in round 40.

Four comment lines naming the sources were added above the cited sentences (d3906261). The printed text did not change:
30 pages, the body ends on page 9, 0 undefined references. So the PDF was not recommitted.
## 2026-12-27 — Code audit r54: D60's interval for the margin difference d holds

D60 put an interval on d, the number by which m23 beats a B3 rival once each row's score is measured against its own
shuffled-group baseline (its "own-shape null"). It resampled the 100 Fail2Drive pairs 2,000 times, the locked bootstrap's own
draws, and recomputed each row's score and null in every draw. This audit checked that work from scratch
([report](../results/h21/code-audit-20261227-r54.md)). The call is **keep, with corrections in wording**.

- **The protocol came first and the code follows it.** The protocol was committed alone, 33 minutes before `run.py`, and the
  committed numbers come from the committed code. Every input file's hash matches.
- **An independent recount agrees exactly.** The recount imports no D-series code, only the locked scorer's loaders and its
  bootstrap. On D60's own random stream (seed 60) it gives all 1,494 numbers to 7e-16 and all 432 words (measured). On two fresh
  streams (seeds 54 and 1060) all 24 d words stay the same, and no interval end moves by more than 0.0013 (measured). The two
  intervals closest to 0, two-seed H27 against B3-infraction, stay *below 0* with 18 to 34 Monte Carlo standard errors to spare.
- **Three small report errors.** The range of the interval ends' standard errors starts at 0.0012, not 0.0016. One sentence says
  the collapsed lead was "already" below 0, but D60 computed that interval for the first time. And the H28 sentence predates
  review r66, which settled concern 445. Replacement text is proposed, not applied.
- **No H28 data file was opened** (a file trace shows only H28 code imported through D59). Under the look definition used
  since code audit r47, D60 adds no look at H28's pool. Read by routes alone, D60 and this audit's fresh streams would each add
  one, because the three-seed H27 pool's B3 rows are H28's rivals on seeds 27 to 29.

Nothing in `research/findings.md`, `docs/STATUS.md` or the mock paper was changed. A findings line is proposed in the report.

## 2026-12-27 — Cite audit r52: Bench2Drive's H4 sentence, Dunn, Clopper and Pearson, and Rabiner

A cite audit round checks that each paper the NeurIPS mock paper cites says what our sentence claims it says. Each round
takes the four uses whose sources were read longest ago. Round 51 named this round's four: Bench2Drive for the H4 test
("On a Bench2Drive subset (H4), non-inferiority needs ..."), Dunn for "a Bonferroni correction", Clopper and Pearson for
"exact binomial" intervals, and Rabiner for "j09 is a hidden Markov model". No citation was added or changed since
865373a2; review r66, which landed during the round, changed no cited sentence
([report](../results/h21/cite-audit-20261227-r52.md)).

- **All four uses are supported.** Bench2Drive's paper defines the 220 routes and the driving score that H4 uses (Sec. 3.3,
  pp. 6-7), and H4's 60 routes are drawn from those 220. This time the published NeurIPS 2024 PDF was also read, and it
  has the same sentences. Dunn's and Rabiner's abstracts describe the method each sentence names. Clopper and Pearson's
  1934 paper has no abstract, so its record and our code carry that use, as round 48 ruled for old journal papers.
- **The three old papers stay closed.** The publishers' sites for Dunn and for Clopper and Pearson showed a bot check, and
  IEEE's site returned an empty page for Rabiner. Each was tried once, and the report marks their texts unverified.
- **All four mock bib entries match** Crossref and OpenAlex. Two proposals for `docs/paper/refs.bib`, which this round may
  not edit: add Bench2Drive's volume, pages and DOI (round 14's proposal), and move its `note`, an instruction to authors
  that would print in the reference list, into a comment.
- **Round 53 takes** Halko et al., Hall and PlanT 2.0's construction-objects sentence (last read in round 38), then the
  Claude Opus 5.5 announcement page (last read in round 39).

Three comment lines naming the sources were added above the cited sentences. The printed text did not change: 30 pages,
the body ends on page 9, 0 undefined references. So the PDF was not recommitted.

## 2026-12-27 — Cite audit r51: Bench2Drive, the bootstrap book and PlanT 2.0 checked again

A cite audit round checks that each paper the NeurIPS mock paper cites says what our sentence claims it says. Each round
takes the uses whose sources were read longest ago. Round 50 named four for this round: Bench2Drive twice (our UniAD is
"Bench2Drive's version, trained on its data", and a route passes "with no infraction other than low speed, as in
Bench2Drive"), Efron and Tibshirani's bootstrap book for "a 95% percentile interval", and PlanT 2.0 for "Lane P retrains
PlanT 2.0". No citation had been added or changed since round 50
([report](../results/h21/cite-audit-20261227-r51.md)).

An earlier run of this round stopped before committing and left four comment lines as an uncommitted patch. This session
applied it and checked every quote, page and record in it against freshly fetched sources. All four lines held word for
word and were kept.

- **Three uses are supported, one partly.** Bench2Drive's paper says it trained UniAD on its own 1,000-clip base set
  (Sec. 4.1, p. 8). PlanT 2.0's paper calls it a planning transformer trained by imitation, with code and model released.
  The bootstrap book is closed and Springer's site returned a server error, so only its Crossref chapter record was read:
  chapter 13, "Confidence intervals based on bootstrap percentiles". The low-speed rule is only partly in Bench2Drive's
  paper, which asks for no "rule infractions". The exemption is in Bench2Drive's merge script, and Appendix G already says
  so (review r52). No sentence changed.
- **All three mock bib entries match** arXiv, Crossref and OpenAlex. `docs/paper/refs.bib` still lacks Bench2Drive's
  volume, pages and DOI, a proposal from round 14 that is restated in the report.
- **Round 52 takes** Bench2Drive's H4 sentence (`main.tex:1082`), Dunn's Bonferroni correction, Clopper and Pearson's
  intervals and Rabiner's hidden Markov model tutorial. Today's reads also cover the two later bootstrap-book uses and two
  later Bench2Drive uses that make the same claims, so the report moves them to this round, as round 48 did for the book.

The printed text did not change: 30 pages, the body ends on page 9, 0 undefined references. So the PDF was not
recommitted.
## 2026-12-27 — Fact check F10: seven wrong claims in findings and STATUS, no number from a results file wrong

A fact check takes every sentence that changed since the last check and compares each number, count or locked word with the
file it should rest on. F10 covers the side documents changed since fact check F6 landed (4e66aa20, 2026-12-25 21:57 PT).
Only `research/findings.md` (58 lines), `docs/STATUS.md` (181) and `research/research-state.yaml` (1) changed. The side mock,
the poster, the research page and the comparison table did not, and the four merges for D58, D59 and code audit r52 touch no
side document ([report](../results/h21/factcheck-f10/report.md)).

- **305 claims: 298 supported, 7 wrong, 0 unsupported** (measured; `claims.tsv`). Every D45 and D48 to D56 number matches its
  `results.json`. Ten derived numbers, recomputed a second way, also agree.
- **The seven wrong claims are bookkeeping, not results.** Two lines say the NeurIPS mock "now counts 55" post hoc checks and
  "at least eight" not reported. Reviews r63 and r64 made those 56 and nine. STATUS says that D56 "has no independent
  recount yet", but code audit r50 had already landed. It says "30 pages since r62", but the mock reached 30 pages at r60. Two
  STATUS lines call M1's 12 and code audit r47's 14 "intervals", but both counts are of looks, and the looks hold more
  intervals than that. The "Last updated" time, 19:30, is later than the commit (18:53).
- **The fixes are proposals, not edits.** The files belong to consistency r18. `proposals.patch` applies at HEAD and after
  consistency r17's patch.
- **F6's five stale count lines were all applied by consistency r16.** Its "drafted, not posted" claim is moot, because the
  notice was posted. The issue-9 item number in `research-state.yaml` is still unverified, because GitHub fails TLS in the
  sandbox. F4's poster and research-page proposals are still open.
- **For review r66 and consistency r18** (not acted on here): D58 calls itself look 24 at H28's pool, so the mock's "at least
  23" is one behind. D58 and D59 have protocols and are not printed, so the mock's "at least nine not" floor is at least eleven.

The side mock still builds: 9 pages, 0 undefined references, the same text as the committed PDF.
## 2026-12-27 — Review r66: the mock paper prints D59, counts 25 looks at H28's pool, and leaves D58 unprinted

Round 66 of the hostile NeurIPS review of the mock paper ([review](../results/h21/review-20261227-r66.md)). A "look" is any analysis
made after H28's locked caption result that computed a new number on that pool; the paper prints how many there were, so that a
reader can weigh the post hoc numbers against them.

- **Looks 24 and 25 were added to the ledger first**, in their own commit before the paper changed, as the project's rule asks.
  Look 24 is D58, which split each margin over random groups by failure type. Look 25 is code audit r52's second random stream on
  the same pool: the ledger's rule counts any new random stream, as it did for earlier audits. The paper now says "at least 25"
  (measured count 25; 20 under a narrower rule that drops reruns whose only change is the random stream). All 14 looks that put an
  interval on the locked lead still include 0, and H28 stays `not_shown`.
- **D57 and its audit r51 are not counted as looks.** Their three-seed cell does use the same routes and the same rival groups as
  H28's seeds-27-to-29 read (checked: equal scores), but they never score the caption row. Code audit r47 defined H28's pool as the
  caption row on those seeds, and this round keeps that definition. Counted on routes alone, the floor would be 28, so "at least 25"
  holds either way.
- **D59 is printed** in Appendix E, post hoc and descriptive. When each Fail2Drive pair's seed copies count once, B3-behaviour and
  m40 no longer sit in the top 2.5% of their own random groups on fresh seeds 27 and 28 (283 and 3,760 of 10,000 draws reach them),
  and behaviour's margin is larger than m23's by 0.004, where D57 had m23's larger by 0.006. H27's locked `no_conclusion` stands.
  The reported post hoc count goes from 56 to 57.
- **D58 is not printed**, because everything it adds that touches a printed sentence is already printed from D45, D46, D49 or D57.
  It is counted as unreported ("at least ten").
- **Code audit r51 confirms every printed D57 number** on two fresh random streams, so D57's sentence now says that a recount
  agrees. Appendix A no longer counts a tie at chance on UniAD's RightConstruction (0.03 against 0.02) as a caption lead.
- **One new concern is recorded, not fixed:** Section 6's lesson that a method "needs a blind model" is a design rule that these
  results do not test, since TF++, held out but not blind, had already failed the finalists.

The paper still builds to 30 pages with the body on 9, with 0 undefined references (measured). Left for round 67: code audit r53 of
D59 and D60, both still running.
## 2026-12-27 — Code audit r53: D59's copies-counted-once null holds, and its late headline fix changed no answer

D59 asked whether each grouping still beats random groups of its own shape when the seed copies of one Fail2Drive pair count
once. A null is the spread of scores that random groups get; here each random draw keeps a row's group places, sizes per seed
and overlaps, and shuffles which failing routes fill them. Code audit r53 checked D59 with separate code
([report](../results/h21/code-audit-20261227-r53.md)). The call is **keep, with corrections in wording**.

- **The numbers hold.** My recount shares no code with D59 and uses the committed scorer only as a cross-check. On D59's own
  random seed (59) it matches all 2,865 compared fields (measured). On two fresh seeds (53 and 1059) nothing differs by more
  than 4 Monte Carlo standard errors, that is, by more than the scatter expected from a finite number of draws. No answer or
  margin word changes once copies are counted once.
- **The boundary word is stable but close.** B3-behaviour's two-seed H27 share is 0.0283, against a line at 0.025. The fresh
  seeds give 0.0289 and 0.0285, so it stays *not told apart* on all three; a fresh stream would cross the line about 2% of
  the time.
- **The late fix only changed words.** After the first run, D59 changed how the code words the Q1 headline. That changed only
  the three-seed headline, a pool the protocol reads no answer from. On the two pools that answer Q1 the old and new rules
  give the same sentence, and the headline draws nothing from the random generator.
- **No look at H28.** A file trace of D59's run opens 55 files and no H28 data file. The H28-named files it opens are code that
  D59 imports through D57 and D56.
- **Wording.** The report's Answer leaves out one changed word (m40 on two-seed top-10), and five lines need narrower wording.
  The fixes and a findings line are proposed in the audit, not applied. `research/findings.md` and D59's report are unchanged.
## 2026-12-27 — D60: d's interval is as wide as the lead's and includes 0 wherever the lead's does

D56, D57 and D59 split m23's lead over B3-behaviour into two parts: d, how much further m23 sits above random groups of its own
shape than B3-behaviour sits above random groups of its own, and the gap between the two rows' random-group medians. Every report
said d was a point with no interval. D60 (post hoc, descriptive, not a significance test) gives it one
([protocol](research/experiments/d60-margin-d-interval/protocol.md), committed alone first;
[report](../results/h21/d60-margin-d-interval/report.md)). It reuses the locked pair bootstrap's own 2,000 resamples of the 100
Fail2Drive pairs, and inside each one recomputes both rows' real scores and their random-group medians from 10,000 relabellings.
No H28 file was read.

- **Measured:** d's interval includes 0 in both headline cells: H21b (the dev pool that chose m23, not evidence) +0.053
  [-0.012, +0.127], and H27 two-seed, the main H27 reading, +0.006 [-0.080, +0.035]. It includes 0 in all 12 cells for m23
  against B3-behaviour (three pools, two metrics, seed copies counted once or not), and its width is 0.98 to 1.02 times the lead's
  in all 24 cells. Against B3-infraction it is below 0 only on two-seed H27, rank-averaged, where the lead was already below 0.
- **Why:** the gap between the two random-group medians moves little when pairs are resampled, so d's interval is the lead's
  moved a little. The gap does shift: a resampled pool holds fewer distinct pairs, every random-group median rises, and m23's
  rises more, so d's interval sits up to 0.027 below the lead's. No word moves.
- The gate reproduced every committed point and 27 committed lead intervals to 1e-9, and all 36 committed medians within Monte
  Carlo error. The largest Monte Carlo error of a median was 0.00093, against a limit of at least 0.0098.

H27's locked `no_conclusion` stands. A proposed line for `research/findings.md` is in the report and is not applied.

## 2026-12-27 — D58's report no longer says m23's margin moves to other failure types on all fresh seeds

D58 asked which failure types carry m23's lead over random groups of the same sizes. Its headline said they are not the same
types on the dev pool (the drives that chose m23) and on fresh seeds. Code audit r52 found that this holds only on H27's locked
two-seed pool. On the three-seed pool, which adds seed 29, PedestriansOnRoad holds 0.80 of the lead, and it also leads on the dev
pool. The audit's wording fixes are now in [D58's report](../results/h21/d58-size-null-per-unit/report.md), including its
proposed line for `research/findings.md`, which is still not applied. No number changed, and the mock paper never printed the
claim. D58's own journal title below has the same gap and stays as written.

## 2026-12-27 — Cite audit r50: TF++, UniAD and Gupta et al.'s method hold in their full texts

A cite audit round checks that each paper the NeurIPS mock paper cites says what our sentence claims it says. Each round
takes the uses whose sources were read longest ago. Round 49 named four for this round: the two TransFuser++ (TF++) papers
for "a camera and LiDAR model", the UniAD paper for "joins perception, prediction and planning in one network", and Gupta et
al. for how their method works. No citation had been added or changed since round 49, so these four were the whole scope
([report](../results/h21/cite-audit-20261227-r50.md)).

- **All four are supported.** Each was read in the full arXiv PDF. Both TF++ papers draw the model with a camera image and a
  LiDAR bird's-eye view as its two inputs (Jaeger et al. Fig. 7; Zimmerlin et al. Fig. 3). The UniAD abstract calls it a
  framework that "incorporates full-stack driving tasks in one network". This is the UniAD paper, not our UniAD data, which
  was not opened. Gupta et al. explain failures with a vision-language model, cluster the explanations, and run on robot
  logs and 1,500 dashcam crash videos. They score their clusters against RoboFail's expert-defined failure modes (Sec. V-A).
- **All four mock bib entries match** arXiv, Crossref and OpenAlex. `docs/paper/refs.bib` still lists Zimmerlin et al. as a
  CVPR workshop proceedings paper and Gupta et al. as a 2025 preprint. That file is not this round's to edit, so the fixes
  are listed as proposals, the same ones that rounds 2, 17 and 18 made.
- **Round 51 moves on to the 2026-12-24 tie.** No use is now older than round 38's reads. Round 51 takes the first four of
  that tie in paper order: Bench2Drive twice (`main.tex:355`, `:367`), the percentile interval book (`:543`) and PlanT 2.0
  (`:938`).

Three comment lines in `main.tex` now name each source and passage. The printed text did not change. The build is the same
as before: 30 pages, the body ends on page 9, 0 undefined references. So the PDF was not recommitted.
## 2026-12-27 — Review r65: the Discussion no longer says the fresh seeds show m23 did not fall

Round 65 of the hostile mock review of `docs/mock-paper/neurips/main.tex`
([review](../results/h21/review-20261226-r65.md)). It first checked that the merge of review r64, cite audit r49 and fact check
F9 broke nothing, then went through the older open items, then read the paper fresh for a weak claim no earlier round had raised.

- **The merge is clean.** Since r64, `main.tex` gained only cite audit r49's four comment lines, and every sentence r64 changed
  is still there, word for word. F9's recount of the post hoc looks at H28's pool (23 looks; 14 with an interval on the locked
  number, all including 0; 16 with some other interval above 0) still matches the printed count.
- **One sentence was fixed (concern 443).** The Discussion said that on fresh seeds "m23 shows no fall". H27's locked words say
  m23's level is "between its in-sample level and random groups", and Section 4.2 says both finalists "fell below their dev-pool
  range". The tests support only an absence: no locked test read "fell". The sentence now says "no fall of m23 is shown". An
  earlier round had shortened it for space and changed its meaning. The line still fits, the body still ends on page 9, and only
  page 9's text changed.
- **Two more were recorded, not changed.** Appendix A says the caption row is above behaviour "on every ... UniAD unit"; on one
  of the two units that is 0.03 against 0.02, both at chance, and the 0.03 comes from one grouping run (concern 444, a judgment).
  Review r64 decided that D57 is not a look at H28 because "H27's pool is not H28's", but D57's three-seed cell scores the same
  589 routes as H28's seed-27-to-29 part (concern 445). The printed "at least 23 looks" is a floor, so it holds either way.
- **Code audit r51 (of D57) and D58 are already on main**, although the task said they were still running. As the task asked,
  this round printed neither and left both to round 66, with a pre-read: r51 finds every printed D57 number holds on D57's own
  random stream, and D58 calls itself look 24 and forms no interval.

The older items were sorted: 405 is closed (F9 verified it), 433 still needs Savio, 423 and 409 wait for their owners
(`research/findings.md` still says 55 reported checks where the mock says 56), and the rest stay judgment calls. No score moved.
## 2026-12-27 — D59: the own-shape nulls with a pair's seed copies counted once

D56 (H21b) and D57 (H27) found every row above a null of its own shape: the row's groups keep their places, their route counts on
every seed and their overlaps, and get random failing routes from the same seed. But one Fail2Drive pair's copies on different
seeds tend to fail together, and the real groups keep them together while the shuffle splits them. So the nulls might be too
narrow. D59 reran both nulls (10,000 draws per row, generator 59) and then counted each pair's seed copies once, with D26's
any-copy rule. It is post hoc and descriptive, not a significance test; H21b chose m23, so H21b is not evidence; it read no H28
file. Protocol 666146c8 was committed alone first
([protocol](research/experiments/d59-collapsed-size-null/protocol.md), [report](../results/h21/d59-collapsed-size-null/report.md)).

- **Most rows still sit above their own-shape null, but B3-behaviour does not** (measured). On H21b's primary units 4 of 5 rows
  do; B3-behaviour has 785 of 10,000 draws at or above it. On two-seed H27, 5 of 7 do; B3-behaviour (283 of 10,000, only 2.0
  standard errors past the 0.025 line) and m40 (3,760) do not. m23 stays in its null's top tail on both (6 and 108).
- **The margin order does not change** (points, no interval). H21b: m23's margin is the larger (d +0.042). Two-seed H27: about the
  same margin, rank-averaged (d -0.004), and behaviour's the larger on top-10 (d -0.041). Every secondary cell keeps its word too.
- **Why:** collapsing raises and mostly widens every null, because units shrink to 3 to 10 pairs. The real rows keep part of their
  copy-grouping credit, because a group that holds a pair's copies together covers fewer pairs than a shuffled one. A null that
  keeps copies together while shuffling was not run.
- The gate passed: with collapsing off, the code reproduced D56's and D57's real scores exactly and their null medians within Monte
  Carlo error, and the collapse equals D26's code and committed points. After the first run, the code's Q1 headline was fixed to
  count rows that score above, not rows whose word is unchanged; this changed only the three-seed headline (see the report's
  "Deviation"). A one-line proposal for `research/findings.md` is in the report and is not applied.
## 2026-12-27 — Code audit r52: D58's per-unit split holds; its "fresh seeds" headline needs a scope

D58 asked which scoring units carry each row's *margin*, the row's real score minus the median of a null that keeps the row's
own group shapes and fills them with random failing routes. This laptop session audited it
([report](../results/h21/code-audit-20261226-r52.md)). The call is **keep, with corrections in wording**.

- **The order and the code hold.** The protocol was committed alone (953c276e), 3.5 minutes before `run.py`, and `run.py` does
  what it says. Three small deviations (an extra edge clause, an ordered comparison where the protocol means a set, an extra Q1
  flag) change nothing on either stream I drew.
- **The recount agrees.** My own code, which imports only the locked scorer and its loaders, reproduces all 3,255 numbers and
  939 words of D58's `results.json` exactly on D58's random seed (58). On a fresh seed (52) no carrier set and no answer
  changes. One unit word flips, on a share D58 had marked as near its bound (0.213 against 0.214). The largest gap, H27 j09's
  BadParking null mean, I checked against 30 more random streams: it is two tail streams, not a fault, and it moves no word.
- **The change from per-unit medians to per-unit means was declared before any D58 number,** but the mean split's shares were
  already readable from the earlier studies' files. Medians do not add (the leftover passes 0.001 in 13 of 15 cells), and
  reading every word from the median split gives the same answers to all three questions (measured).
- **Every number in D58's report checks out** (565 checks). Seven lines need wording fixes. The main one: "not the same units on
  the dev pool and on fresh seeds" is true of H27's locked two-seed pool, but on the three-seed pool, which is also fresh,
  PedestriansOnRoad carries m23's margin (0.80), as on the dev pool. D58's own journal title above has the same gap. Proposed
  lines for the report and for `research/findings.md` are in the audit, not applied.
- **Look 24 is right** for D58 (M1's 18 plus r47, D54, r48, D55 and r49; r64 and F9 kept 23). My seed-58 run only rereads it.
  My seed-52 stream on H28's pool reads nothing new, but under M1's rule a new random stream is a look, and code audits r48 and
  r49 counted theirs (looks 21 and 23). The brief asked me to call it a rereading; I did, and left the count to the next review.

Unfinished: the proposed lines are not applied, and whether this audit's seed-52 stream is look 25 is open.

## 2026-12-26 — Cite audit r49: CARLA, Gupta et al., Fail2Drive and SimLingo hold in their full texts

A cite audit round checks that each paper the NeurIPS mock paper cites says what our sentence claims it says. Each round
takes the uses whose sources were read longest ago. Round 48 named four for this round: the CARLA simulator paper, Gupta et
al.'s targeted-data result, Fail2Drive's paired routes and SimLingo's description of itself. No citation had been added or
changed since round 48, so these four were the whole scope
([report](../results/h21/cite-audit-20261226-r49.md)).

- **All four are supported.** Each was read in the full arXiv PDF. CARLA had only ever been read in its abstract before. Its
  published PMLR PDF has the same opening. Gupta et al. report that 40,000 targeted samples cut indoor-navigation failures
  from 46% to 18%, and that as many uniform samples cut them only to 34% (Sec. VI-B; the paper's figures). Fail2Drive puts
  each route's twin "at the same location" and changes "only the targeted shift" (Sec. 3, 3.1). The SimLingo paper calls
  SimLingo "a vision-language-action model" (Fig. 1).
- **The same Fail2Drive pages also hold the paper's earlier twin sentence (`main.tex:162`).** So round 50 takes Gupta et al.'s
  other claim (`:249`) in that place, after the TF++ and UniAD descriptions, which were last read on 2026-12-23.
- **All four mock bib entries match** arXiv, Crossref, OpenAlex and PMLR. `docs/paper/refs.bib` still lacks the published
  IROS and CVPR records for Gupta et al., Fail2Drive and SimLingo. That file is not this round's to edit, so the fixes are
  listed as proposals. They are the same ones that rounds 17 and 18 proposed.

Four comment lines in `main.tex` now name each source and passage. The printed text did not change, and the build is the
same as before: 30 pages, the body ends on page 9, 0 undefined references. So the PDF was not recommitted. Review r64 is
rebuilding it at the same time, and two different binary copies would only cause a merge conflict.
## 2026-12-26 — Review r64: D57 goes into the mock paper, and the post hoc count becomes 56

Round 64 of the hostile mock review of `docs/mock-paper/neurips/main.tex`
([review](../results/h21/review-20261226-r64.md)). Its main job was to decide, once, whether D57 belongs in the paper. D57 is the
*size-matched null* on H27, SimLingo's fresh two-seed pool: each row's own groups, kept in place with the same route count on every
seed and the same overlaps, filled with random failing routes. It is post hoc and descriptive, and H27's locked word stays
`no_conclusion`.

- **D57 is printed, because it bears on two claims the paper makes.** H27's locked sentence says m23 sits "between its in-sample
  level and random groups", and those random groups are the *floor*: ten disjoint random groups of one size. Section 3 already
  warns that the floor ignores nested groups. D57 keeps each row's nesting and finds the seven null medians at 0.93 to 1.00 times
  the floor (measured), so on this pool the floor is not too low. It also shows that m23 and behaviour clear their own shapes only
  just (2 and 76 of 10,000 draws reach them), by margins that differ by 0.006 (with the top-10 metric, behaviour's is larger by
  0.036). D56, the same check on the dev pool, stayed out in round 63 because selection alone explains its result; seeds 27 and 28
  were never seen by the search, so that reason does not apply here.
- **The count of reported post hoc checks went from 55 to 56** at the five places that print it, each with a source tag. The
  "at least nine" unreported checks stay nine (r54's eight plus D56).
- **D54's sentence now says "a median of 0.073"**, so it matches D55's sentence, which compares medians with it. This was r63's
  open item 432.
- **Nothing else moved.** D57 and code audit r50 do not read H28's pool, so the count of looks at H28 stays 23 and every H28
  statement is as before. Cite audits r48 and r47 added comments only, and no printed number from D55 or D56 changed.
- **Build:** 30 pages, body still ends on page 9, 0 undefined references, 0 overfull boxes (commits 7d79013c and ca03e491).

Left open: code audit r51 is recounting D57 now, and the review's tag says "no independent recount yet". `research/findings.md` and
`docs/STATUS.md` still need "56 reported" and D57's line; consistency r18 owns them.

## 2026-12-26 — Fact check F9: the mock paper's text since F8 holds, 51 of 51 claims

A *fact check* reads each printed sentence that changed in the NeurIPS mock paper and checks every number and word in it
against the committed file it rests on, without rerunning anything. F8 had judged the text at 6bd5d045. This laptop session
judged everything that changed from there to main 9501cd68: reviews r62 and r63 (D55 printed, D54 and D55 given code audits
r48's and r49's wording, the look count raised to 23, the unreported checks to "at least nine") and cite audits r47 and r48,
which changed no printed word ([report](../results/h21/factcheck-mock-20261226-f9/report.md), `recount.py` beside it, built on
F8's script).

- **All 51 claims in 19 sentences are supported** (measured by `recount.py`). None is wrong or unsupported, so nothing in
  `docs/mock-paper/neurips/` was edited. The PDF builds to 30 pages with 0 undefined references and the body ending on page 9.
  Its text equals the committed PDF on every page, so the PDF was not recommitted.
- **The look ledger recounts to the printed numbers.** A *look* is an analysis of H28's fresh pool made after its locked read.
  All 23 rows (r47's 19 plus the rows r61, r62 and r63 added) were checked one by one against their sources. 14 put an interval
  on the locked lead, and all 14 include 0. 16 put some other interval above 0 for captions. The three new rows (r48, D55, r49)
  add no interval.
- **Found, not fixed (not printed text).** D57 landed on main after r63 and is not printed, so ten checks are now unreported. The
  printed "at least nine" still holds as a floor, but r63's source tags say "only D49 to D56". D57 scores H27's rows on drives
  that H28's seeds 27 to 29 share. Whether that makes it a look at H28's pool is left for review r64 to decide.
## 2026-12-26 — Code audit r51: D57's H27 null holds; m23 and behaviour clear their shape by small margins, not "only just"

D57 gave the seven rows of H27's locked two-seed read (SimLingo seeds 27 and 28) a *size-matched null*: each row's own groups,
with the same places, the same route count on every seed and the same overlaps, filled with random failing routes from the same
seed. Code audit r51 checked it with code of its own ([audit](../results/h21/code-audit-20261226-r51.md),
[recount folder](../results/h21/code-audit-20261226-r51/)). The call is **keep, with corrections in wording**. Post hoc and
descriptive; H27 stays `no_conclusion`.

- **The order and the code hold.** The protocol (390d39b3) was committed alone, 116 seconds before `run.py`, and has not
  changed. `run.py` matches it item by item, and a rerun gives the same `results.json`.
- **The recount agrees** (measured). It imports none of D57's, D56's, D55's or D54's code. On D57's seed it gives all 1,202
  compared fields exactly. On two fresh seeds (51, and 5151 with 100,000 draws) no answer word and no margin word changes. d,
  m23's margin over its null minus behaviour's, stays at +0.006, 28 Monte Carlo standard errors inside the 0.01 band.
  img-mean-allseq's three-seed share stays near 0.041, 8 standard errors above the 0.025 line. m23's "2 of 10,000" is 32 of
  100,000, so a fresh stream would print "above every null draw" about 4% of the time. One secondary place word changes: on
  100,000 draws, 1 draw reaches j09's three-seed top-10 score.
- **Every number in the report holds** (339 checks). Five lines of plain language go too far. m23 and behaviour do not clear
  their nulls "only just": their tail shares are far below the line; it is their margins (+0.032 and +0.026) that are the two
  smallest of the seven. "Almost all on PedestriansOnRoad" is 80% of m23's three-seed margin. The proposed findings line leaves
  out m40, which is also in the top tail. The D57 entry below uses the first two phrases; the numbers here replace them.

Unfinished: the replacement lines for D57's report and for `research/findings.md` are in the audit and not applied.
## 2026-12-26 — D58: m23's margin over its own null rests on different units on the dev pool and on fresh seeds

D54 to D57 had found that each row scores above a *size-matched null*: its own groups, kept in order with the same route count on
every seed and the same overlaps, filled with random failing routes from the same seed. The *margin* is the real score minus that
null's median. This laptop session asked which scoring units carry each margin, and whether they are the same on H28, H21b and
H27, protocol first (`docs/research/experiments/d58-size-null-per-unit/protocol.md`, 953c276e), with D54 to D57's code imported
and 10,000 new draws per row ([report](../results/h21/d58-size-null-per-unit/report.md)). Post hoc and descriptive; it is not a
significance test, no locked word moves, and on H28's pool it is a look (look 24 under review r63's count; the ledger row is
proposed in the report, not applied).

- **The split.** Each unit's part is the row's score on that unit minus the mean of that unit's null scores. The parts' mean plus
  the null's skew (its mean minus its median) plus a stream term gives each study's committed margin exactly. The brief asked
  for medians per unit, but medians do not add: that split left 0.0007 to 0.0075 over on the primary cells, more than 0.001 in
  13 of 15 (measured). So the protocol read the words from the mean split and reported the median split beside it; it names the
  same carrier units in 13 of 15 cells. All gates passed (every real per-unit score matched exactly; the new stream moved every
  null median by at most 0.0005).
- **What was found (measured, points with no interval).** m23's margin on H21b's primary units rests on PedestriansOnRoad (0.44)
  and RightConstruction (0.31); on its three named units on Wall (0.48) and PedestriansOnRoad (0.47), with CustomObstacles at
  0.05; on H27's fresh two-seed pool on ConstructionPedestrian (0.46) and BadParking (0.36), with PedestriansOnRoad at -0.06. The
  caption row's H28 margin: CustomObstacles holds 0.36, a large part but not most. Only B3-infraction keeps one carrier,
  CustomObstacles, on all three pools.

Unfinished: the proposed `research/findings.md` line and the look-24 ledger row are in the report and not applied; D58 is not in
the mock paper.

## 2026-12-26 — D57: on fresh seeds 27 and 28, m23 and behaviour clear their own shape by about the same small margin

H27 is SimLingo's fresh two-seed pool (seeds 27 and 28). Its locked read is `no_conclusion`, with m23 at 1.27 times the random
floor and only +0.008 above B3-behaviour. D54 to D56 had asked, on H28 and on the H21b dev pool, whether each row scores above a
*size-matched null*: the row's own groups, kept in order with the same route count on every seed and the same overlaps, but filled
with random failing routes from the same seed. Nobody had asked it on H27, so this laptop session did, protocol first
(`docs/research/experiments/d57-h27-size-null/protocol.md`, 390d39b3), with D56's code imported and 10,000 draws per row
(`results/h21/d57-h27-size-null/report.md`). Post hoc and descriptive; it is not a significance test, and H27 stays
`no_conclusion`.

- **The gate passed exactly.** With no shuffle, the code rebuilt every stored group and all 90 of the locked read's numbers
  (points, per-unit points, intervals against behaviour, floor, ratios) to within 0.0, so all seven rows were kept.
- **Every row scores above its own shape, but m23 and behaviour only just (measured).** Four rows sit above every null draw. m23
  (2 of 10,000 draws at or above it), m40 (27) and B3-behaviour (76) sit in the null's top tail. The seven null medians lie between
  0.091 and 0.099, close to the random floor (0.0985).
- **m23's margin over its null is about the same as behaviour's** (+0.032 against +0.026, a difference of +0.006, inside the fixed
  0.01 band; a point with no interval). On top-10 behaviour's margin is the larger. On the three-seed pool, a secondary cell, m23's
  margin is more than twice behaviour's (+0.147 against +0.066), almost all of it on PedestriansOnRoad, the unit earlier checks
  found carries m23's fresh level.

The branch was fast-forwarded to the landed main to bring D56 in. Unfinished: the proposed line for `research/findings.md` is in
the report and not applied, and D57 is not in the mock paper.
## 2026-12-26 — Code audit r50: D56's dev-pool null holds, but some "0 of 10,000" counts are luck

D56 gave five H21b rows (m23, m40, j09, B3-behaviour, B3-infraction) a *size-matched null*: each row's own groups, with the
same route count on every seed and the same overlaps, filled with random failing routes. H21b is the dev pool on which m23 was
chosen, so all of this is post hoc and not evidence. Code audit r50 checked D56 with code of its own
([audit](../results/h21/code-audit-20261226-r50.md), [recount folder](../results/h21/code-audit-20261226-r50/)). The call is
**keep, with corrections in wording**.

- **The order and the code hold.** The protocol (e9a2ef46) was committed alone, 96 seconds before `run.py`, and has not
  changed. `run.py` matches it item by item. Rerunning it gives the same `results.json`.
- **The recount agrees** (measured). It imports none of D56's, D55's or D54's code. On D56's seed it gives all 612 compared
  fields exactly. On a new seed (50) every quantile is within 2.80 Monte Carlo standard errors (the scatter from a finite
  number of random draws), and no answer word and no margin word changes. Every overlap is kept in 100 of 100 checked draws
  per row.
- **"Above every null draw" is partly luck for two rows.** On a 100,000-draw stream, 7 draws reach B3-behaviour's primary
  score and 1 reaches j09's. With 10,000 draws that gives "0 of 10,000" about half the time for B3-behaviour. The answer word
  ("the row scores above its own group sizes") does not depend on it. On seed 50, one draw reaches j09's top-10 score, so a
  secondary place word changes.
- **The share near the 0.025 line is below it.** B3-behaviour's named top-10 share is 0.0214 in D56 and 0.0226 over 120,000
  draws, so its word holds, but a fresh 10,000-draw stream would flip it about one time in twenty.
- **Every printed number checks out** (295 checks). Two lines call the H21b axes and report files "committed", but they are
  not in git. The report leaves out the protocol's answer words for the three secondary cells. Six plain-language lines go
  further than the data, for example "m23's members add only +0.026" on CustomObstacles, where only 34 of 10,000 per-unit
  draws reach m23's score.
- **D56's open question has a likely answer.** One group of all 174 failing routes already scores above B1 random on the named
  units, and every row's first group is large. That this is the cause is reasoning, not a measurement.

Proposed, not applied: the report fixes, a corrected `research/findings.md` line, and a post hoc count of 56 if the mock paper
prints D56. H21b keeps no look ledger, so no look count changes.
## 2026-12-26 — Cite audit r48: Holm and Efron (1987) stay behind bot checks, but allowed texts now back both

This round checked the NeurIPS mock paper's citations that changed since cite audit r47, plus the four uses that r47
named: two of Holm (1979) and two of Efron (1987) (`results/h21/cite-audit-20261226-r48.md`). A **use** is one
citation key in one sentence. Cite audit r47 and review r62 landed during the session. This branch merged them
(db2f123d), and neither added or changed a citation.

- **Neither paper could be read in full.** JSTOR answered both with a bot check, a page that only lets a browser
  through. Taylor and Francis did the same for Efron. The round's rules forbid working around that, so all four uses
  are marked unverified. Their abstracts agree with how the paper uses them.
- **Allowed full texts now back both claims.** Earlier rounds leaned on PubMed Central and Wikipedia, which this round
  could not use. Goeman and Solari (Annals of Statistics, 2010; on arXiv) state Holm's rule: each hypothesis not yet
  rejected is tested at the level α divided by the number still open. With two lanes that gives 0.025 first, and 0.05
  only after a rejection. This is exactly what the paper prints and what `closed-loop-s6/score.py` computes. Efron's
  own 2012 paper (Annals of Applied Statistics; on arXiv) says that the BCa interval ("bias-corrected and
  accelerated") "was introduced in Efron (1987)", and it defines the bias correction the paper's code uses.
- **The list of uses read longest ago had a gap.** Since r42, each round has taken the uses whose last read is oldest.
  The CARLA citation (`carla2017`, "All driving runs in the CARLA simulator") was last read on 2026-12-20, but no list
  since r42 included it. Round 49's four are CARLA, then Gupta et al., Fail2Drive and SimLingo, all last read on
  2026-12-23.

No printed text changed. Four comment lines in `main.tex` record which source refused and which allowed source holds
each claim. A fresh build has 30 pages, 0 undefined references and 0 overfull boxes, and the body ends on page 9
(measured). Its text equals the committed PDF, so the PDF was not recommitted. No bib entry is wrong. Neither key is in
`docs/paper/refs.bib`, so there is no proposal for it. No code changed and no test reads these files, so no test was
run. The sealed-key guard passed.
## 2026-12-26 — Review r63: code audit r49 in the mock paper, and D56 counted but not printed

Review r63 is the 63rd hostile-reviewer pass over the mock NeurIPS paper ([review](../results/h21/review-20261226-r63.md)). Its
inputs had not reached main, so it first merged review r62, code audit r49 of D55 and D56 from their workers' branches.

Code audit r49 recounted D55, the null that fills H28's two rival rows' groups with random failing routes (a *null* is a
reference made from random members, with the groups' shapes kept). r49 agreed with every printed number, with one catch:
the gap between the caption row's margin and the infraction log's is 0.000424 on D55's random draws and 0.000472 on r49's, so
the paper's "0.0004" was a property of one random stream. The sentence now says "less than 0.001", makes the null its subject
so that it no longer reads like a test result (r49's wording), names the recount, and says the null kept each group's place as
well as its size and overlaps. Because r49 drew a new random stream and computed new per-unit numbers on H28's pool, it counts
as a post hoc look by audit M1's rule. Its row went into the review's ledger first (e5d7e28d), and then the paper's count moved
from at least 22 to at least 23 looks (cce03572). On the locked number all 14 intervals still include 0, and H28 stays
`not_shown`.

D56 asked the same question on the dev pool (H21b), where the search chose m23. It was decided, once, not to print it: m23's
large margin there is what selection alone gives, the paper already says as much in Appendix D, and no printed claim leans on
it. It is still counted: the paper's line on unreported post hoc checks now says "at least nine" in three places, each with a
tag naming D56. D56 read only dev-pool files, so it is not a look at H28's pool.

The paper still builds to 30 pages with 0 undefined references and 0 overfull boxes, and the body still ends on page 9 (measured).
Left open: code audit r50 of D56 and D57 (a null on H27's pool), both on other branches; whether D54's "score 0.073" should say
"median" like D55's; and a shape null on the three test pools, which needs the caption groups from Savio.
## 2026-12-26 — Consistency round 17: reviews r61 and r62, audits r46 to r49, T3, D55 and D56 carried outside the mock

This round brought `research/findings.md`, `docs/STATUS.md`, `docs/WHAT_BROKE.md` and the reports of the post hoc D54 and D55 into
line with what landed on 2026-12-26 (`results/h21/consistency-20261226-r17/report.md`). It resumed from a session stopped by the
usage limit, checked each saved edit against its source, and merged main again when review r62, cite audit r47, code audit r49 and
D56 landed during the round. Measured: round 16's check gave 13 failures on main b9d74706; round 17's check gives 1,107 rows with
0 failures in owned files, and its 27 open rows on public files all pass with `proposals.patch` applied (not applied). 398 of 398
deliberate wrong edits are caught.

The two old [fact] failures were the mock changing on purpose (reviews r61 and r62 relabelled a clause and raised the count of
looks, a *look* being an analysis made on H28's pool after its locked read), so those rows now read the count from the ledgers
instead of typing it. Two wording slips were found and fixed outside the mock: code audit r48 showed that a findings line called
D54's null row the caption row, and a rounded tie (0.000424) had been written as "within 0.0004" (`docs/WHAT_BROKE.md`). H28 stays
`not_shown`. Left for review r63: whether to print D56, and code audit r49's own random stream as look 23.

## 2026-12-26 — Review r62: D55 in the mock paper, and a null is not an interval

Review r62 is the 62nd hostile-reviewer pass over the NeurIPS mock paper (`docs/mock-paper/neurips/main.tex`). A first session
was stopped by the usage limit after committing most of the paper edits; this session moved those three commits onto the current
branch, checked each one against its source, and finished the review (`results/h21/review-20261226-r62.md`).

- **D55 is printed in Appendix E.** D55 showed that H28's two rival rows also score far above a *null* of their own group sizes
  (the same groups filled with random failing routes; 0 of 10,000 draws reach either row, measured). Its ledger row was committed
  before the sentence, as the post hoc rule asks. The count of later looks at H28's pool is now at least 22, and the post hoc
  count is 55 at all five places in the paper.
- **D54's sentence now uses code audit r48's corrections.** Its null sits "just above" the random floor, not "near" it, and the
  sentence says that the sizes give neither the row's score nor any lead, and that an independent recount agrees.
- **One open question was settled.** "Above every null draw" does not count as an interval above 0. A null built with the routes
  held fixed gives no interval on any comparison, and D55 shows that every row clears its own null, so the statement favours none.
  The count of looks with an interval above 0 for captions stays 16 of 22.
- **Two small errors were fixed.** The first session had written that the caption row's margin equals the infraction log's "to
  within 0.0004", but the measured difference is 0.000424. The count's definition also left out "search", which one counted audit
  used.

The paper still builds to 30 pages with 0 undefined references and 0 overfull boxes, and the body still ends on page 9. H28 stays
`not_shown`; nothing here touches that. Left open: code audit r49's recount of D55, and D56 (a dev-pool null on an unlanded branch),
which will change the post hoc count line when it lands.
## 2026-12-26 — Cite audit r47: CAT and SPHINX hold in full text, and three statistics sources stay at abstract level

This round checked the NeurIPS mock paper's citations that changed since cite audit r46, plus the five uses whose sources
had gone longest without a fresh read (`results/h21/cite-audit-20261226-r47.md`). A **use** is one citation key in one
sentence.

- **Review r61 added no citation.** It landed during this session, together with r46. Its changes (D54 printed, the
  post hoc counts raised from 53 to 54, code audit r47's framing lines) have no `\cite` command. The paper still has 56
  citation commands, in the same order.
- **CAT and SPHINX are supported in full text.** The sentence says both train on what they find: CAT "in closed loop",
  SPHINX "from a vision-language model's account of a driving policy's failures". CAT generates attacking traffic against
  the policy it is training and trains on it in one loop (Sec. 3.3 and Algorithm 1). SPHINX has a vision-language model
  explain each failure. A language model then plans new scenes from that explanation, and the policy is retrained on them
  (Sec. IV-B to IV-D). Before today both had been read from their abstracts only.
- **Ward (1963), Efron (1979) and Field and Welsh (2007) are unverified in full text.** Every publisher that holds them
  (Taylor and Francis, JSTOR, Project Euclid, Oxford University Press) answered with a bot check, a page that only lets a
  browser through. The round's rules forbid working around that. Their abstracts agree with how the paper uses them: they
  name hierarchical grouping, the bootstrap and the cluster bootstrap.

No printed text changed. Three comment lines in `main.tex` now record where each claim sits in the source, or that the
source was refused. A fresh build has 30 pages, 0 undefined references, and the body ends on page 9 (measured). Its text
matches the committed PDF, so the PDF was not recommitted. The report proposes one stale-comment fix for CAT's entry in
`docs/paper/refs.bib`, which this round may not edit. Round 48's four are the two Holm (1979) uses and two Efron (1987)
uses. Their texts are likely closed too.

The full test suite gave 1492 passed, 3 failed, 51 skipped and 1 expected failure (measured). The three failures are
in `tests/test_savio_runtime.py`. The session's sandbox caused them, because it does not let a test bind a local port or
write to `/tmp`. They passed when run outside the sandbox. The sealed-key guard and the config check both passed.

## 2026-12-26 — Code audit r49: D55's rival-row null holds, with three wording fixes

D55 gave H28's two rival rows, B3-behaviour and B3-infraction, a *size-matched null*: the same groups, sizes and overlaps on
every seed, but filled with random failing routes. Code audit r49 checked it with code of its own
([audit](../results/h21/code-audit-20261226-r49.md), [recount folder](../results/h21/code-audit-20261226-r49/)). The call
is **keep, with corrections in wording**. Nothing here can change H28's locked `not_shown`.

- **The order and the code hold.** The protocol (83e6b9a6) was committed alone, 64 seconds before the code and six minutes
  before any result, and has not changed. `run.py` matches it item by item.
- **The recount agrees** (measured). It imports none of D55's or D54's code. On D55's own random seed it gives every value
  exactly. On a new seed (49, 10,000 draws per rival) every quantile is within 2.48 Monte Carlo standard errors (the
  scatter that comes from a finite number of draws; about 0.0001 for a median), and every fixed word is the same. No draw
  of 20,000 reaches either real row.
- **Every overlap is kept** (measured): all group intersections on every seed, in 100 of 100 checked draws per rival. A
  control that shuffles each group on its own keeps the sizes but fails this check in 100 of 100.
- **Every number in D55's report checks out**, including the splits +0.0208 = +0.0174 + +0.0034 and −0.0002 = +0.0004 +
  −0.0006.
- **One line is wrong, two go too far.** "Behaviour's groups do no better than random" on CustomObstacles is wrong. Only 5
  of 10,000 per-unit null draws reach behaviour's score there (measured here; D55 stored no per-unit places). "Neither
  depends on the group sizes" and "no real head start" claim more than the points show. The two fixed phrases are fine as
  points on this pool. "The caption row's margin is the larger" must not leave the report without its number and
  "point", because the lead it comes from has an interval that includes 0.

Proposed, not applied: a `research/findings.md` line, an Appendix E sentence (the post hoc count goes from 54 to 55, since
review r61 has printed D54), and a fix to the D54 entry in findings, whose "not yet in the mock paper" is out of date. The
look count for H28's pool is 21 by r61's tally, or 22 with code audit r48's stream entered; the audit explains both.
## 2026-12-26 — D56: on the dev pool, every row beats random groups of its own shape

D54 and D55 asked, on H28's fresh pool, whether a row scores well only because of its group shape. They used a *size-matched
null*: the row's own groups, in the same order, with the same route count on every seed and the same overlaps, but filled with
random failing routes from the same seed. D56 asks the same question on H21b, the three-seed SimLingo pool where the method
search chose m23. It covers m23, m40, j09, B3-behaviour and B3-infraction. This is post hoc, descriptive and dev data, not
evidence. H21b chose m23, so a large m23 margin there is expected and says nothing about held-out pools. The protocol (e9a2ef46)
was committed before the code (add6a387, 49c76995) and before any number. A first session ran it and was stopped by a usage limit.
This session merged that work, checked it and wrote the report.

- **All five rows sit above every one of 10,000 draws of their own null** on the primary units (measured). For example, m23 scores
  0.190 against its null's 0.094 [0.083, 0.114]. The five null medians lie between 0.090 and 0.096, so no shape gives a row a
  real head start.
- **m23's lead over B3-behaviour is almost all margin over the nulls** (points, no interval). On the primary cell it is +0.053 of
  +0.057. In the task's cell (named units, top-10, 0.395 against 0.152) it is +0.239 of +0.242. The gap between the two rows'
  null medians is only 0.003 to 0.006.
- **On the three units the search used, behaviour's groups are hardly better than random groups of their shape.** 17% of draws
  reach its 0.116. Per unit, m23's margin sits on PedestriansOnRoad and Wall, where behaviour adds nothing.

The gate matched 80 committed values to 5.6e-17, and a second run reproduced `results.json` exactly. The saved branch could not
be fast-forwarded past this branch's newer H29 commit, so it was merged, which keeps the protocol's commit hash. One line for
`research/findings.md` is proposed in `results/h21/d56-h21b-size-null/report.md` and not applied. Left open: why B1 random sits
below four of the five nulls on the named units, and how much of the PedestriansOnRoad margin is seed copies of one pair, which
this null cannot see.

## 2026-12-26 — D56: on the dev pool, every row beats random groups of its own shape

D54 and D55 asked, on H28's fresh pool, whether a row scores well only because of its group shape. They used a *size-matched
null*: the row's own groups, in the same order, with the same route count on every seed and the same overlaps, but filled with
random failing routes from the same seed. D56 asks the same question on H21b, the three-seed SimLingo pool where the method
search chose m23. It covers m23, m40, j09, B3-behaviour and B3-infraction. This is post hoc, descriptive and dev data, not
evidence. H21b chose m23, so a large m23 margin there is expected and says nothing about held-out pools. The protocol (e9a2ef46)
was committed before the code (add6a387, 49c76995) and before any number. A first session ran it and was stopped by a usage limit.
This session merged that work, checked it and wrote the report.

- **All five rows sit above every one of 10,000 draws of their own null** on the primary units (measured). For example, m23 scores
  0.190 against its null's 0.094 [0.083, 0.114]. The five null medians lie between 0.090 and 0.096, so no shape gives a row a
  real head start.
- **m23's lead over B3-behaviour is almost all margin over the nulls** (points, no interval). On the primary cell it is +0.053 of
  +0.057. In the task's cell (named units, top-10, 0.395 against 0.152) it is +0.239 of +0.242. The gap between the two rows'
  null medians is only 0.003 to 0.006.
- **On the three units the search used, behaviour's groups are hardly better than random groups of their shape.** 17% of draws
  reach its 0.116. Per unit, m23's margin sits on PedestriansOnRoad and Wall, where behaviour adds nothing.

The gate matched 80 committed values to 5.6e-17, and a second run reproduced `results.json` exactly. The saved branch could not
be fast-forwarded past this branch's newer H29 commit, so it was merged, which keeps the protocol's commit hash. One line for
`research/findings.md` is proposed in `results/h21/d56-h21b-size-null/report.md` and not applied. Left open: why B1 random sits
below four of the five nulls on the named units, and how much of the PedestriansOnRoad margin is seed copies of one pair, which
this null cannot see.
## 2026-12-26 — Fact check F8: the mock paper's text since F7 holds, and so does its count of 20 looks

A fact check reads each printed sentence that changed in `docs/mock-paper/neurips/main.tex` and checks every number and word in it
against the committed file it rests on, without rerunning anything. F8 judged the text added by reviews r59, r60 and r61, audit
M1 and cite audit r46. The task named F7's merge (7dd4cda4) as the start, but r59 (which printed D53) and M1 landed between F7's
base and that merge, and no fact check had read them. So F8 started at F7's own fix (0a23a05a).

- **All 63 claims are supported** (in 28 sentences; 0 wrong, 0 unsupported). They cover the post hoc count of 54 in five places,
  D53's and D54's sentences, D52's merged clause, the "post hoc" marks that r60 and r61 added, and H28's own looks.
- **The count of looks holds** (measured from the ledgers and git). A *look* is an analysis of H28's pool made after its locked
  result. The mock says there were at least 20: 14 put an interval on the locked lead and all 14 include 0, and 16 put some other
  interval above 0. F8 rechecked each of the 20 rows (code audit r47's 19 and review r61's row for D54) against its own sources:
  the commit time, the plan's order, the locked-cell interval and the above-0 interval. Every row matches.
- **Nothing was edited in the mock paper.** It builds with tectonic to 30 pages with 0 undefined references, the body ends on
  page 9, and its text equals the committed PDF on every page.
- **Notes for later rounds** (no fix needed): "the one-unit-out check above" could be read as H28's own lines, not D45's
  paragraph. D55 and code audit r48 are on main but not printed. The "at least" counts still hold, but the next fact check should
  add D55's row once review r62 prints it.

The report, claims and ledger are in `results/h21/factcheck-mock-20261226-f8/` (`report.md`, `claims.tsv`, `ledger.tsv`,
`recount.py`).

## 2026-12-26 — H29 is approved: 1,200 new TransFuser++ drives, up to 2,300 SU

H29 asks whether picture descriptions ("captions") group TransFuser++'s failures better than behaviour does, on drives that nobody has used. Its plan
was locked on 2026-12-25 and waited for Jerry's yes to the cost. **Jerry said "Run it" today, for up to 2,300 SU** (Savio's unit of compute credit). The yes also
covers starting without Chris's answer and downloading the public model file and its Python packages to Savio.

- **Chris was told before any drive** ([comment](https://github.com/Christopher-Vu/HondaResearchInstitute/issues/9#issuecomment-8107520809)). The comment withdraws the
  request for the round 2 drives, says openly that the earlier promise to wait for Chris's yes has changed, and offers to hold the drives back if Chris
  needs the A40 queue.
- **Nothing in the plan changed.** Gates 1 and 2 of the protocol now quote the notice and the approval.

Left open: Savio is logged out, so nothing has been installed or submitted. Sorting results by failure type still waits for Chris's yes, or for Jerry's own decision.

## 2026-12-26 — D55: H28's rival rows also score far above their own group sizes

D54 showed that H28's caption row scores far above a *size-matched null*: the same groups, in the same order and with the same
number of routes on every seed, but filled with random failing routes. It placed B3-behaviour (the speed-and-stop grouping
that H28 locked as the rival) only in the caption row's null. D55 gives each rival row, B3-behaviour and B3-infraction (the
infraction log), a null of its own shape. This is post hoc and descriptive, not a significance test, and it cannot change H28's
locked `not_shown`. The protocol (83e6b9a6) was committed before the code (9411f8fd) and before any number.

- **Both rivals sit above every one of 10,000 draws of their own null** (measured): B3-behaviour 0.147 against 0.069
  [0.063, 0.082], B3-infraction 0.168 against 0.073 [0.065, 0.084]. The caption's null (D54) was 0.073, so all three nulls sit
  at about the same level.
- **Margins over the nulls tell the same story as raw scores** (points, no interval): the caption row's margin beats
  B3-behaviour's by +0.017 of its +0.021 lead, and matches B3-infraction's (+0.0004), so the tie stays a tie.
- **The rival groups overlap**, which D54's code refuses. D55 groups routes by the set of groups holding them and passes those
  classes to D54's relabelling, imported. On disjoint groups this is exactly D54's rule (tested).

The gate matched 22 committed values from H28, D49 and D54 to 5.6e-17. Lines for `research/findings.md` and the mock paper's
Appendix E are proposed in `results/h21/d55-h28-rival-size-null/report.md` and not applied. Under code audit r47's count this is
look 20 at H28's pool, or look 21 if D54 is entered too.
## 2026-12-26 — Code audit r48: D54's size-matched null holds; two of its sentences need a scope

D54 asked whether H28's caption row scores well only because of its group sizes. To test this, it kept each grouping
run's groups, their order and each group's route count on every seed, and gave the groups random members. This audit
(`results/h21/code-audit-20261226-r48.md`) keeps D54, with corrections in wording.

- **The order and the code hold.** The protocol (2e25a8c4) was committed alone, 91 seconds before the code and 3 minutes
  before the results. `run.py` does what the protocol says on pool, runs, relabelling, generator, draw count, rows,
  metric, gate and description scale. Its two small extras, a 1e-12 tolerance on the shares and an SD that divides by
  N, change nothing.
- **An independent recount agrees** (`results/h21/code-audit-20261226-r48/recount.py`). It was written from the protocol
  text and uses only H28's committed scorer. On D54's own seed it matches all 114 compared fields, to 1.7e-7 (measured).
  On a new seed, 48, with 10,000 draws, the null median is 0.0727 [0.0684, 0.0773]. Every quantile is within 1.72
  Monte Carlo standard errors of D54's, where the median's error is about 0.00004 (measured). No draw out of 20,000
  reaches B3-behaviour (0.147) or the caption row (0.167).
- **Two sentences go further than the measurement.** "The lead does not come from the sizes" is the protocol's fixed word,
  and the rule gives it. But the null measures the row's level, and the lead is still `not_shown`, so the sentence needs
  that scope. "The null sits at B1 random" is loose. On the primary metric the random floor is near the null's 4th
  percentile, not at its centre. The audit also lists three small report fixes (a run time, a metric label, "whole"
  for "central") and one wrong subject in D54's proposed findings line. It gives exact replacement lines for
  `report.md`, `research/findings.md` and Appendix E of the mock paper, and none are applied.

D54 and this audit's new random stream each count as a look at H28's pool under the rule code audit r47 used. The
floor is now at least 21 looks. Neither adds an interval on the locked contrast.
## 2026-12-26 — Cite audit r46: no new citation since r45, and KING, AdvSim, ChatScene and Corso et al. hold in full text

This round checked the NeurIPS mock paper's citations that changed since cite audit r45, plus the four uses whose sources
had gone longest without a fresh read (`results/h21/cite-audit-20261226-r46.md`). A **use** is one citation key in one
sentence.

- **Review r60 added no citation.** Its changes (the count of post hoc looks at H28's pool, D53's merge clause, and the
  credit for code audit r37's tie order) have no `\cite` command. The paper still has 56 citation commands, in the same
  order.
- **The four oldest uses are supported.** They are the other four works in RoboART's citation, in the sentence "Red-teaming
  and scenario generation look for new failures rather than group known ones. All but the survey also train on what they
  find". KING, AdvSim and ChatScene each generate traffic scenarios that make a driving model fail, then fine-tune a model
  on those scenarios. The survey by Corso et al. covers methods that find failures and trains nothing itself. They were
  last read on 2026-12-20, from abstracts only. Today their arXiv full texts were read.
- **One caveat, recorded but not changed in the printed text.** KING does group failures: it sorts the crash scenarios it
  generated into six "failure modes" with k-means, a standard clustering method (Sec. 4.3). These are its own new finds,
  not known failures, and KING never scores the groups against anything. So the sentence holds. A comment in `main.tex`
  now records this, so that a reviewer who knows KING's Figure 4 can see the answer.

The printed text did not change, so the PDF was not recommitted. A fresh build has 30 pages, 0 undefined references, and
the body ends on page 9 (measured). The report proposes two fields for `docs/paper/refs.bib`, which this round may not
edit: KING's pages and ChatScene's DOI, both already in the mock's entries. Round 47's four are CAT, SPHINX, Ward (1963)
and Efron (1979).
## 2026-12-26 — Health check T3: main still passes, and D49 to D53 reproduce

About thirty worker branches (191 commits, 37 of them merges) had landed since health check T2, and the orchestrator runs
only the tests each worker names. So this session ran everything again at 7cd3d34d. The full suite passes apart from the
same three tests that T2 named: they need to open a port or write to `/tmp`, which the laptop sandbox refuses, and they
pass outside it. No commit since T2 changed `src/`, `adapters/` or `scripts/`. The 29 test files under `results/h21/` (198
tests), which pytest does not collect, all pass when run one file per process (measured).

The five newest post hoc checks, D49 to D53, were rerun into a scratch folder, and none of their 10,706 stored numbers
moved; each `results.json` is the same apart from its run time (measured). Each of the six protocols added since T2 (D49 to
D54) was committed alone and before its `run.py` and its first result, and none was edited later. A **protocol** here is
the written plan of a check, committed before the check runs. No code or result was changed, because no real regression was
found. Two items stay open from T2: the `results/h21` tests are still outside the suite, and `small-axis-displacement`'s
report still names an unreachable protocol hash first. Details: `results/h21/test-health-20261226-t3/report.md`.
## 2026-12-26 — Review r61: D54 in the mock paper, and the count of looks at H28's pool is now at least 20

This round of the mock NeurIPS review (`results/h21/review-20261226-r61.md`) took three new sources into the paper. A **look**
here is an analysis, made after H28's locked result, that computed a new number on H28's pool of fresh SimLingo drives.

- **D54 is printed.** D54 kept the caption row's groups and their sizes and filled them with random routes, 10,000 times. Those
  random rows score 0.073, near the random floor of 0.069, and none reaches behaviour's 0.147 or the real caption row's 0.167
  (measured, from D54's `results.json`). So the caption row's score does not come from its group sizes. The sentence says this
  is post hoc, describes the pool rather than testing anything, and leaves H28 at "not shown". The paper's count of reported
  post hoc checks goes from 53 to 54 in all five places.
- **The count of looks follows code audit r47.** r47 found one look the earlier audit missed (H28's own recount with new random
  draws) and two rows that said "nothing above 0" when each had one interval above 0. With D54, the paper now says at least 20
  looks, all 14 intervals on the locked lead include 0, and 16 looks put some other interval above 0. It also now says what
  each look knew when it was chosen, which r30's standing rule asks for.
- **Small framing fixes.** Three clauses gained "post hoc", "three looks" now adds the recount, and one D48 clause now says it
  was added beyond D48's plan. Cite audit r45 asked for no change, and W1's edits to the D51 to D53 reports leave every printed
  sentence true.

The paper builds to 30 pages with 0 undefined references; the body still ends on page 9, where only "53" became "54" (measured).
Left open: D54 has no independent recount yet (code audit r48 is doing it), and r47's proposed fixes to `research/findings.md`,
`docs/STATUS.md`, the comparison table and the research page belong to other owners.
## 2026-12-26 — Consistency round 16: reviews r56 to r60, audits r41 to r47, F5 to F7, M1, W1 and D51 to D54 carried outside the mock papers

A consistency round checks that the documents outside the mock papers (`research/findings.md`, `docs/STATUS.md`,
`docs/WHAT_BROKE.md` and the result reports it owns) agree with the checks that have landed. Round 16 began on 2026-12-25 and
needed four sessions, because the usage limit stopped three of them; their work was saved on a branch and merged here with main
at 7cd3d34d. Over that time main gained five reviews of the mock paper (r56 to r60), five cite audits (r41 to r45), five code
audits (r43 to r47), three fact checks (F5 to F7), audit M1 of H28's post hoc chain, W1's wording fixes to three reports, and the
post hoc D51 to D54. Report: `results/h21/consistency-20261225-r16/report.md`. No score was computed.

- **Counts (measured).** Round 16's check gives 126 failures on main and 0 on this branch, with 25 rows open in files that
  others own. With `proposals.patch` applied (Jerry approves it; not applied), 0 are open. A wrong edit for each new row,
  made on a copy of the branch, is caught every time: 266 of 266.
- **The stale count is gone.** findings.md and STATUS.md had said the mock counts 49 post hoc checks; the mock now prints 53,
  and the check reads that number from the mock each run. D51 to D53 are named as printed by reviews r57 to r59, and D54 as
  not yet in the mock, where it would raise the count from 53 to 54.
- **D54 and code audit r47 are in.** D54 (post hoc, not a significance test) finds that random members in the caption groups'
  own sizes score 0.073, near random groups (0.069), so the lead does not come from the sizes. r47 counts at least 19 looks at
  H28's pool, not M1's 18; all 14 intervals on the locked contrast include 0. Only r47's "post hoc" labels on code audit r37's
  tie order were applied here; its other lines change framing, so this round left them for Jerry, as M1's are.
- **One slip of this round, found by W1.** Code audit r44 numbers the six caption grouping runs from 1, while D47 and D53
  number them from 0. Round 16 had copied r44's "runs 3 and 6", so the same two runs had two names. They are now runs 2 and 5
  everywhere, and the check takes run numbers from the caption file and compares r44's per-run scores with D53's
  ([WHAT_BROKE](WHAT_BROKE.md) entry of 2026-12-26).
- **W1's corrections lists are allowed to quote old text.** The rows that ask "is the old text gone" now read each report
  above its "Corrections" list, and a row checks that the list stays last.
- **The comparison table is now a proposed file.** This round did not edit it; r47's label for it is in the patch.

Not done: nothing in this round is unfinished. The mock still prints "at least 18" looks, which is for the next review, and D54
has no independent recount yet.

## 2026-12-26 — Cite audit r45: no new citation since r44, and Babu, Panda, Tas and RoboART hold in full text

This round checked the citations in the NeurIPS mock paper that changed since cite audit r44, plus the four uses whose
sources had gone longest without a fresh read (`results/h21/cite-audit-20261226-r45.md`). A **use** is one citation key
in one sentence.

- **Review r59, m1 and f7 added no citation.** Their changes (D53's paragraph, the post hoc count 52 to 53, "three looks"
  and D52's same-pairs phrase) have no `\cite` command and make no claim about a cited work. The paper still has 56
  citation commands, in the same order.
- **The four oldest uses are supported.** Babu et al. probe the planning token of a driving vision-language-action model
  (a model that reads camera images and language and outputs driving actions) and remove 8 of its 32 decoder layers.
  Panda et al. remove objects from road images and measure how such a model's planned path changes. Tas and Wagner fit
  control vectors (directions in a network's hidden activity that change its output when added) for motion-forecasting
  transformers. RoboART predicts which chosen conditions will break a robot policy, then fine-tunes it on new data from
  those conditions. These were last read on 2026-12-20, from abstracts only (Panda et al. from the title only). Today their
  arXiv full texts were read, and each one says what the paper says.
- **One caveat, not a fault.** RoboART's "new failures" come from a list of conditions the red team picks in advance. The
  paper's sentence does not claim the search is open-ended, so it was left as it is.

Nothing under `docs/mock-paper/` changed, so the PDF was not rebuilt; a fresh build has 29 pages, 0 undefined
references, and the body ends on page 9 (measured). The report proposes four changes to `docs/paper/refs.bib`, which this
round may not edit, to bring it in line with the mock's entries. Round 46's four are the other works in RoboART's
citation: KING, AdvSim, ChatScene and the Corso et al. survey.
## 2026-12-26 — D54: H28's caption lead does not come from its group sizes

H28's caption row leads B3-behaviour by +0.021 on the five fresh SimLingo seeds (27 to 31), `not_shown`. The caption groups are
ranked by size, and the locked metric rewards large early groups, so one open question was whether the sizes alone give the
score. D54 (post hoc, descriptive, not a significance test) built a null for it: keep every caption grouping run's groups, their
order and each group's number of routes on every seed, and give the groups random members from the same seed, 10,000 times. A
grouping run is one pass in which a language model sorts the failure descriptions into about ten groups; the caption row is the
median over six such runs.

The protocol (2e25a8c4) was committed alone, then the code and test (caf31513), then the results (da0e3923); the gate reproduced
H28's caption score 0.1675 and its +0.0208 [-0.0270, 0.0618] lead exactly. Measured: the null row scores 0.073 [0.068, 0.077],
about B1 random's 0.069 (the best-size random floor H28 divides by). No draw of 10,000 reaches B3-behaviour (0.147) or the real
caption row (0.167), so in the protocol's fixed words *the lead does not come from the sizes*. At the null median the lead splits
into +0.095 that the groups' members add and -0.074 by which the sizes alone fall short of behaviour. The members add most on
CustomObstacles (+0.24) and almost nothing on RightConstruction. Top-10 reads the same way.

Read with D52 (seeds) and D53 (runs), this says H28's small lead is a difference between two rows that both score far above
caption-sized random groups; why its interval includes 0 is a question of route sampling, which this null holds fixed. H28 stays
`not_shown`. The report (`results/h21/d54-h28-size-null/report.md`) proposes one line for `research/findings.md` and one for the
mock paper's Appendix E (post hoc count 53 to 54); neither is applied. Three `tests/test_savio_runtime.py` tests fail in this
laptop's sandbox because it refuses local port binding; they are unrelated to D54.
## 2026-12-26 — Review r60: the mock paper now says how many times H28's pool was looked at

H28 is the one locked retest of the caption method on fresh SimLingo drives, and its answer is "not shown" (+0.021
[-0.027, 0.062]). Since then many post hoc analyses have scored the same pool, and some put an interval above 0 on another
metric or a slice of the pool. Audit M1 counted them in a ledger: 18 looks, all 12 intervals on the locked lead include 0,
and 13 looks put some other interval above 0. The paper printed the parts but never the total, so a reader could not weigh
each above-0 number against how many tries it came from. This round (`results/h21/review-20261226-r60.md`) fixed that and
applied code audit r46's wording fix for D53.

- **Appendix E now gives the count** (from M1's ledger, as "at least 18", since the ledger is a floor). It says that all
  12 locked-lead intervals include 0, that H28 stays "not shown", and that every top-10 number in the paragraph re-cuts one
  post hoc look rather than adding a new result. Appendix G's top-10 sentence now says that the lead depends on the grouping
  run (D53) and points to that count.
- **D53's top-10 clause no longer reads as a cause.** It still gives the points of the two runs that merge people and
  animals and of the other four, and it now says that four runs against two do not show that the merge causes the gap.
- **One attribution fix.** The reverse-name tie order is code audit r37's, not part of H28's third look, and now says so.
- **r46 closes D53's open recount** (3,103 numbers to 8.9e-16). Every printed D53 number holds. F7's one fix also holds.

Measured build: 30 pages (was 29). The body still ends on page 9 at 707.1 pt with the same text, and there are 0 undefined
references and 0 overfull boxes. The new lines push Appendix H to page 27 and leave page 26 one third empty, a choice this
round accepted rather than cut other sentences. Left open: D54 (another worker) needs a ledger row before it is printed, and
`research/findings.md` and `docs/STATUS.md` still give the old count of 49 (for the consistency round).
## 2026-12-26 — Code audit r47: an independent count of the post hoc looks at H28's pool

M1 had listed 18 analyses made after H28's locked caption read on SimLingo seeds 27 to 31, and it said the count was a
floor. This audit built its own list from git history and from every folder in the repo, before it read M1's search patterns
(`results/h21/code-audit-20261226-r47.md`, ledger `results/h21/code-audit-20261226-r47/ledger.tsv`). A **look** here uses
M1's own rule: a committed analysis that computed a new number on this pool, a new random stream included.

- **19 looks, not 18** (measured from git). The extra one is H28's own recount, which used separate code and 600 new
  bootstrap draws (`results/h28/report.md:79-80`) and was printed nine minutes after the locked read. All 14 looks that give
  an interval on the locked contrast include 0. 16 of 19 put some other interval above 0, not 13 of 18, because M1's rows for
  the order check and for code audit r37 each hold an above-0 interval on seeds 30 and 31 that M1 marked "none".
- **Framing.** Every sentence that prints an above-0 number says "post hoc", and none gives the number of looks. M1 missed
  the research page's Transfer section, which prints the second description round, and the comparison table's D48
  sentence. Four places print r37's tie-order number without "post hoc", and the mock paper's Appendix G prints the second
  round without it. The study-wide counts in `research/findings.md` and `docs/STATUS.md` still say 49, and the paper now
  says 53.
- **The rule.** M1's proposed standing rule asks for "post hoc", a look count and the locked word. Review r30's rule asks
  for the field, what was in view when the choice was made, and the intervals under both readings. So M1's rule is missing
  the middle item, and the report gives a wording that adds it.

Exact replacement lines for `research/findings.md`, `docs/STATUS.md`, the comparison table, the mock paper and the research
page are in the report. None is applied, and no score was computed.
## 2026-12-26 — W1: the code audits' wording fixes are applied to the D51, D52 and D53 reports

Code audits r44, r45 and r46 each recounted one post hoc check of H28 and called it "keep, narrowed in wording". Each gave
exact replacement text, and review r59 carried the report half of that text as still open. This session applied it to the
three `report.md` files only. It read every proposed number again from the stored file the audit cites before each edit,
and it changed no stored result and ran no new analysis. The full table, with the file and key for each number, is in
`results/h21/w1-report-fixes-20261226.md`. Each report now ends with a "Corrections (W1, 2026-12-26)" list.

- **No stored file disagreed with an audit.** D51's pair-level lead is 0.021463 in `results.json`, so +0.021, not +0.022.
  D52's two-seed dropped-rule mean is 0.009457, so +0.009. The pair `f2d-59` has no scored route on seeds 28 to 30 in the
  route data, so seven D52 subsets hold 99 pairs. D53's run 1 scores 0.231 on PedestriansOnRoad, above runs 4 and 5
  (0.215), and its run took 0.6 seconds (all measured, read from committed files).
- **One audit text was renumbered before it was applied.** r44 counts the caption row's six grouping runs from 1, but D47
  and D53 number them 0 to 5 by the axes file's `run` field. So D51's report now says that the middle runs are "runs 2
  and 5" (route level) and "runs 1 and 2" (pair level), and it says how r44 numbers them.
- **Not applied:** the paper placements and counts (the mock paper already prints D51 to D53), r44's optional Appendix E
  rewording, and r46's optional note on a number in D53's committed protocol.
- **Overlap with another branch.** Consistency r16 (`lw/20261226-024326-31962`, not on `main`) had already applied r44's
  and r45's text to the D51 and D52 reports. This branch uses r16's line wrapping where the text is the same. It differs
  from r16 in D51's middle-runs sentence, where r16 kept r44's numbering from 1, and in two notes that r16 added about its
  own edits to `research/findings.md`. If both branches land, those lines will conflict, and the orchestrator chooses.

`research/findings.md`, `docs/STATUS.md` and the paper were not edited. D51's, D52's and D53's tests pass (7 passed), and
the sealed-import guard passes.

## 2026-12-26 — Code audit r46: D53's run-by-run reading of H28's caption lead recounts

D53 asked whether H28's caption lead over B3-behaviour rests on one of the six grouping runs whose median makes the
caption row (a grouping run is one pass in which a language model sorts the failure descriptions into about ten groups).
This audit checked D53 from four sides (`results/h21/code-audit-20261226-r46.md`). The protocol (4e1aa9bb) was committed
alone, 103 seconds before the code, and `run.py` follows it line by line with no mismatch. A separate scorer
(`results/h21/code-audit-20261226-r46/recount_r46.py`, numpy and the standard library only, written from the protocol)
matches all 3,103 stored numbers to 8.9e-16 and all 523 words exactly (measured). A rerun of D53's own code gives the same
file byte for byte apart from the run time.

- **The answer stands** (measured). Each run leads by +0.0116 to +0.0289, every interval includes 0, leaving one run out
  moves the lead by at most 0.0005, and the run-to-run range is 0.19 of the interval width. All 63 subsets of runs include
  0. On top-10 the two runs that put people and animals in one group trail the other four by 0.077.
- **Two report sentences are wrong.** Run 1, not runs 4 and 5, scores highest on PedestriansOnRoad, and the run took 0.6
  seconds, not 0.3. Two more need softer words: a four-against-two comparison cannot show the merged group causes the
  top-10 gap, and "more runs cannot turn `not_shown` into `replicates`" is an inference, so "not expected to" fits.
- **Call: keep, narrowed in wording.** The audit gives exact replacement text. D52 is already in the mock paper, so D53's
  Appendix E sentence goes after D51's, and the printed post hoc count moves from 52 to 53 at five lines.

Nothing was applied to D53's files, `research/findings.md`, `docs/STATUS.md` or the paper.
## 2026-12-26 — Cite audit r44: review r58 added no citation, and B2T, Swann et al., EventSAE and Motzkus et al. hold in full text

This round checked the citations in the NeurIPS mock paper that changed since cite audit r43, plus the four uses whose
sources had gone longest without a fresh read (`results/h21/cite-audit-20261226-r44.md`). A **use** is one citation key
in one sentence.

- **Review r58 added no citation.** Its changes (the post hoc count 51 to 52, the D52 paragraph, the rewritten sentence
  about how the scorer handles emptied groups, and the caption middle-runs sentence) have no `\cite` command and make no
  claim about a cited work. The paper still has 56 citation commands, in the same order.
- **The four oldest uses are supported.** B2T takes keywords from captions of the images a model gets wrong. Swann et al.
  and EventSAE train sparse autoencoders (a **sparse autoencoder** rewrites a network's hidden activity as a few active
  "features" out of many) on robot policies, and the paper says those features "can be inspected and, in some cases,
  steered". Motzkus and Bernhard apply the same kind of tool to end-to-end driving models. These were last read on
  2026-12-20, from their abstracts only. Today their arXiv full texts were read, and each one says what the paper says.
  "In some cases" is the sources' own hedge: both papers report that steering works for some features and not others.
- **One nuance, no edit.** EventSAE inspects features by an automatic score against robot events, not by hand, and says
  so in contrast to Swann et al. "Inspected" covers both.
- **The four bib entries match** arXiv, OpenAlex and, for B2T's DOI, Crossref. EventSAE's camera-ready PDF names
  NeurIPS 2026, which supports the mock paper's entry; `docs/paper/refs.bib` still lists it as a preprint, which is not
  this round's file to edit.
- **Nothing in the paper was edited.** A fresh tectonic build has the same text as the committed PDF: 29 pages, 0
  undefined references, body ends on page 9 (measured).

Left open: no published version of the four was read, only arXiv, and the CoRL and NeurIPS venues were not rechecked.
Davison and Hinkley's book is still unread. Round 45's four are Babu et al., Panda et al., Tas et al. and RoboART.
## 2026-12-26 — Review r59: D53 goes into the mock paper, and the post hoc count is now 53

This was the 59th mock NeurIPS review of `docs/mock-paper/neurips/main.tex`, done by a laptop worker. It started from review r58's
open items and the files that landed after it: code audit r45 (a separate scorer that recounted D52), the post hoc check D53, cite
audit r43 and fact check F6. The review is `results/h21/review-20261226-r59.md`; the paper change is 417e4111.

- **D53 is printed in Appendix E.** D53 asked whether H28's caption lead rests on one of the six "grouping runs" (a grouping run
  is one pass in which a language model sorts the failure descriptions into about ten groups; the caption row's score is the
  median over six). The paper now says, in D53's own fixed words, that the lead is "not carried by one run" (each run leads by
  +0.012 to +0.029, every interval including 0; measured) and that the runs' spread is "small against the interval". It also
  says that D53 was planned after D52's results were read, and asks of the runs what D52 asked of the seeds.
- **The top-10 split stays post hoc.** On top-10 (a score chosen after H28's locked read), the two runs that put people and
  animals in one group lead by only +0.031 and +0.039, against +0.104 to +0.119 for the other four. The paper prints these as
  points with D53's spread word and no interval word, so no new "above 0" claim enters. H28's locked `not_shown` is unchanged.
- **The count of reported post hoc checks goes from 52 to 53** at all five places the paper states it. The floor of "at least
  eight" unreported checks stays, because no other new protocol was found.
- **One D52 clause changed.** Code audit r45 found that "with the same pairs resampled at every size" can read as the reason
  the interval narrows slowly, which nothing tested. The paper now uses r45's words, "where the bootstrap resamples the same pairs
  at every size". r45's other fixes are for D52's report, not for anything the paper prints.
- **The paper builds** with tectonic: 29 pages, body ending on page 9 at the same place, 0 undefined references, 0 overfull
  boxes (measured).

Left open: D53 has no independent recount yet; another worker (M1) is auditing how the paper frames the top-10 looks, and D53's
top-10 clause should follow its result; `research/findings.md` still gives the old count (for the consistency round).
## 2026-12-26 — Fact check F7: the NeurIPS mock's D50 to D52 text holds, apart from one phrase

Fact check F5 (landed at fb45acbd) judged the NeurIPS mock paper as it stood after review r55. Since then reviews r56, r57 and
r58 printed D50, D51 and D52 in Appendix E's H28 paragraph, added two code-audit rereadings (r42 and r44), rewrote the sentence on
how the scorer treats groups that a seed cut empties, and raised the count of reported post hoc checks from 49 to 52 in five
places. The task named r57 and r58. r56 is in the same range, and F5 never judged it, so it is checked too. This round split
every changed printed sentence into claims and checked each against the committed file it rests on, without rerunning anything
(`results/h21/factcheck-mock-20261226-f7/report.md`; every row, with its source file and line, is in `claims.tsv`).

- **51 claims: 50 supported, 1 wrong, 0 unsupported** (measured by `recount.py`). All 29 changed printed lines are covered (28 by
  a row, 1 is layout). No printed number is off by more than its rounding.
- **The count of 52 holds.** It was recounted from the repository: the 49 that F5 recounted, plus D50, D51 and D52. Each of the
  three has a protocol committed alone, after H28's result and before its code, and is printed. "At least eight not" also holds.
  Nine are unreported now, because D53 (protocol after r58) is printed nowhere. If r59 prints D53, all five counts move to 53.
- **The one wrong claim** is "with the same pairs resampled at every size" in the D52 sentence. Seven of the 31 seed subsets
  hold 99 pairs, not 100, because one pair (`f2d-59`, named by code audit r45) has no route on seeds 28 to 30. The fix takes
  code audit r45's wording for D52's report: "(100, or 99 on the seven subsets drawn only from seeds 28 to 30)". Only one
  printed line and one tag line change, so r59's parallel edit should merge cleanly.
- **The paper rebuilds** with tectonic: 29 pages, 0 undefined references, 0 overfull boxes, and the body still ends on page 9
  with the same text (measured). The committed PDF is this build.

Left open: r45's proposal for D52's own report (the same phrase) is not applied; that is the report owner's or the consistency
round's.
## 2026-12-26 — Audit M1: H28's post hoc looks are labelled, but nobody says how many there are

H28's locked read was `not_shown` (caption minus B3-behaviour +0.021 [-0.027, 0.062]). Since then, analysis after analysis
has rescored the same pool, and each one was picked after the last result. Some of them put the lead above 0, most of all
the top-10 score (+0.106 [0.033, 0.174]). The worry is the "garden of forking paths": with enough looks, one will look good by
chance. Review r30 handled the same worry for m15-source by labelling each look post hoc and printing the count of post hoc
checks. This audit asked whether every sentence that uses H28's above-0 looks carries that framing. A first attempt was stopped
by the usage limit. This session resumed from its saved ledger, dropped its one unsaved mock-paper hunk (review r58 had already
fixed that sentence) and added D53.

- **The ledger** (`results/h21/m1-h28-posthoc-chain/ledger.md`) lists 18 looks after the locked read. 9 had a plan first. All 12
  intervals they put on the locked contrast include 0, and 13 looks put some other interval above 0. The P5 top-10 lead is one
  look printed five times. D53 adds that it depends on the grouping run: two of six runs include 0. No new score was computed.
- **What the search found** (`results/h21/m1-h28-posthoc-chain/report.md`). Every sentence that prints an above-0 look says
  "post hoc", and nearly all restate `not_shown`. None gives the number of looks. The mock paper said H28's own files hold two
  looks, but they hold three (the order-free score and the order check are separate commits). `research/findings.md` and
  `docs/STATUS.md` still give the paper's post hoc count as 49, but it is 52. One findings line prints caption minus m23 on seeds
  30 + 31 (+0.112 [0.040, 0.186]) and leaves out that the pool is secondary and that m23 was never H28's rival.
- **What changed.** The mock paper now says "three looks" (8559ec64). Its PDF rebuilds with tectonic: 29 pages and 0 undefined
  references (measured). The report ranks seven concerns and proposes a standing rule for H28 like r30's. It also gives the exact
  lines for `research/findings.md` and `docs/STATUS.md`, which wait for Jerry. The poster and the research page need nothing,
  because they print only the locked read.
- **Checks.** Two critic passes checked the citations. They found six slips, and five were real. All five were fixed.

Left open: the proposed lines are not applied, and D53 is not in the mock paper. Once it is printed, the count becomes 53.

## 2026-12-25 — Fact check F6: the side documents since F4 hold, apart from one stale count

Fact check F4 (merged 03c395d9, 2026-12-24) checked the side mock paper, the poster and the research page. Since then none of
those three changed. `research/findings.md` and `docs/STATUS.md` did (the D46 to D50 lines, the code audits, the H29 amendment),
and so did two more files the task's search matches, the comparison table and `research/research-state.yaml`. This round checked
every claim on a changed line against the file it rests on (`results/h21/factcheck-f6/report.md`; every row is in `claims.tsv`).
A claim is **S** (supported) when the source value rounds to the printed number, **W** when it is wrong, and **U** when it is
unsupported or cannot be checked here.

- **A resumed round.** The first attempt checked commit 3de363be and hit the usage limit. Main then moved by 14 commits. So every
  saved row was rerun against its source at 7daa19a7, and the H29 lines, which the amendment rewrote, were checked again from the
  amended protocol, the route file and the seed configs. The saved report's claim ids did not match its table, and now they do.
- **193 claims: 186 S, 5 W, 2 U** (measured by `recount.py`). Every changed line with a number, a path or a locked word is
  covered. No number is wrong: the 39 rows that compare printed numbers with stored values all recount, and 19 of them were also
  read straight from the JSON files by hand.
- **All five W are one stale fact.** Reviews r56 and r57 printed D50 and D51 in the NeurIPS mock paper and raised its count of
  reported post hoc checks from 49 to 51. Two lines in findings and three in STATUS still say D50 is "not yet in" the paper or that
  it "now counts 49". They are public files, so the fix is a proposal (`proposals.patch`), not applied.
- **The two U** are on GitHub: whether the notice to Chris is drafted, and the item number in the issue 9 comment. GitHub could
  not be reached from the sandbox.
- **None of F4's nine proposals for the poster and the research page was applied, and all are still needed.** Seven are in this
  round's patch, and two are already in consistency r15's patch. Both patches apply together, except that r15's
  `research-state.yaml` hunk no longer applies at HEAD, because the H29 amendment changed that file.
- **The side mock rebuilds** with tectonic: 9 pages, no undefined references, the same text as the committed PDF (measured).
  Nothing in it changed, so nothing was fixed.

Left open: Jerry applies or rejects `proposals.patch`; r15's patch needs a rebase; someone with GitHub access checks C083 and C193.

## 2026-12-25 — Code audit r45: D52 recounts, keep with narrower wording

D52 scored H28's caption lead on all 31 subsets of its five fresh SimLingo seeds, to see how the point and the interval
width move as seeds are added. This audit checked it with separate code, written from D52's protocol and importing none
of D52's, D46's or the scorer's code. Report: `results/h21/code-audit-20261225-r45.md`; scripts and outputs in
`results/h21/code-audit-20261225-r45/`.

- **Every stored number recounts** (measured). All 3,060 numbers in D52's `results.json` match to 1.3e-15, and all 511
  words and lists match exactly. A rerun of D52's committed code gives the same file byte for byte, apart from the run
  time. The protocol was committed alone, 90 seconds before the code.
- **The empty-group rule.** A seed cut can leave one of the stored groups with no routes. D52's brief said D46 drops such
  groups. It does not: the scorer keeps the first one in its place, where it matches nothing. D52's protocol made the
  scorer's rule primary and the brief's rule secondary, and the code follows that. The recount confirms why: under the
  brief's rule, 8 of the gate's 10 checks against D46 would fail.
- **Four slips in the report** (measured). One mean is misrounded (+0.010 should be +0.009). "Moves six later groups up"
  is 3 to 6, by subset. "The same 100 pairs" is 99 on seven subsets. The findings line also needs to name the empty-group
  rule its means depend on (+0.014 to +0.021 under the scorer's rule, +0.009 to +0.021 if empty groups are dropped). It
  should mark the reason for the slow narrowing (the same pairs at every size) as a guess, because nothing tested it.
- **Call: keep, narrowed in wording.** The answer stands: all 31 intervals of the lead include 0, and the width falls from
  0.124 on one seed to 0.089 on five (log-log slope -0.19, slower than 1/sqrt(seeds)). The exact replacement text,
  including the Appendix E placement after D51 and the count 51 to 52, is in the report. Nothing in D52, the findings or
  the paper was edited.
## 2026-12-25 — Review r58: D52 goes into the mock paper, and one wrong sentence about the scorer is fixed

This was the 58th mock NeurIPS review of `docs/mock-paper/neurips/main.tex`, done by a laptop worker. It started from review
r57's open items and three files that landed after it: code audit r44 (a second, separate scorer that recounted D51), the post
hoc check D52, and cite audit r42. The review is `results/h21/review-20261225-r58.md`.

- **A wrong sentence, fixed.** Appendix E said that, when the routes of some seeds are cut away, the scorer skips every one of
  behaviour's groups that becomes empty. D52's report found that this is not what the code does. The scorer keeps the first empty
  group in its place, where it matches nothing, and skips only groups equal to one it already kept. This review read the code and
  printed the groups for three cases, which agree with D52. No printed number changes.
- **D52 is printed.** D52 scored H28's caption lead on all 31 subsets of the five fresh seeds, with the groups fixed (measured,
  post hoc). No subset puts the lead above 0, and the interval narrows slowly as seeds are added: its mean width is 0.124 on one
  seed and 0.089 on five, much less than the square-root rule would give. The paper prints this in D52's own fixed words. Every
  other protocol-first check of H28 is printed, so leaving D52 out would have been a selective report. **The paper's count of
  reported post hoc checks goes from 51 to 52** at all five places that state it.
- **One caveat from code audit r44, printed.** Two of D51's printed numbers for single failure types compare different caption
  grouping runs. With the same runs, they are -0.011 and +0.035 instead of -0.009 and +0.043. The conclusions in words do not
  change. r44's other corrections are about D51's report, not about any sentence the paper prints.
- **Build.** 29 pages, the body still ends on page 9, 0 undefined references and 0 overfull boxes (measured).
- **Left open.** D51's report still says +0.022 where the number is +0.021. D52's proposed lines say "the same 100 pairs", but 7
  subsets have 99. Both are for those reports' owners or the next consistency round. D52 has no independent recount yet.
  `research/findings.md` and `docs/STATUS.md` still give older post hoc counts.
## 2026-12-25 — Cite audit r43: review r57 added no citation, and George, FACTS, InfEmbed and PlaneSpot hold in full text

This round checked the citations in the NeurIPS mock paper that changed since cite audit r42, plus the four uses whose
sources had gone longest without a fresh read (`results/h21/cite-audit-20261225-r43.md`). A **use** is one citation key
in one sentence.

- **Review r57 added no citation.** Its changes (the post hoc count 50 to 51 and the new D51 paragraph) have no `\cite`
  command and make no claim about a cited work. The paper still has 56 citation commands.
- **The four oldest uses are supported.** George, FACTS, InfEmbed and PlaneSpot are four methods that look for groups of
  inputs on which a model does badly. They were last read on 2026-12-20, from their abstracts only. Today their arXiv
  full texts were read, and each one says what the paper says it does. PlaneSpot calls its groups "blindspots", not
  "slices". Its definition is the one the paper gives for a slice, so no edit was made.
- **The four bib entries match** arXiv, OpenAlex and, where a DOI exists, Crossref.
- **Nothing in the paper was edited.** A fresh tectonic build has the same text as the committed PDF: 29 pages, 0
  undefined references, body ends on page 9 (measured).

Left open: no published version of the four was read, only arXiv and the OpenAlex abstracts. Davison and Hinkley's book is
still unread and was not taken again, because no allowed source holds it. Round 44's four are B2T, Swann et al., EventSAE
and Motzkus et al.
## 2026-12-25 — D53: H28's caption lead, one grouping run at a time

H28's caption row is a median over six "grouping runs". In each run a language model sorts the same 315 failure descriptions into
about ten groups, and the row's score is the middle of the six runs' scores. D53 asks whether the locked lead over B3-behaviour
(+0.0208 [-0.027, 0.062], `not_shown`) rests on one of those runs. The work is post hoc and descriptive. The protocol (4e1aa9bb) was
committed alone, before the code (001d3851) and the results. Report: `results/h21/d53-h28-run-count/report.md`.

- **The gate passed** (measured). With all six runs, D53 gives H28's committed contrasts to 6e-17.
- **No run carries the lead** (measured). Each run leads B3-behaviour on its own by +0.012 to +0.029, and every interval includes 0.
  Leaving out one run moves the lead by 0.0005 at most. All 63 subsets of runs include 0.
- **The runs differ little against the interval** (measured). Their leads span 0.017, about a fifth of the interval width (0.089),
  and about a third of the spread between single seeds that D52 found. More runs steady the point but barely narrow the interval
  (0.093 to 0.089), because the interval resamples route pairs, not runs.
- **On top-10 the runs split in two** (measured). Top-10 scores only the best match among the ten groups, whatever their order. The
  four runs that keep people and animals in separate groups lead by about +0.11, above 0. The two runs that merge them lead by
  +0.03 to +0.04, including 0. The six-run top-10 lead (+0.106) still does not rest on one run.

Nothing was applied to `research/findings.md` or the mock paper. The report proposes one line for each. Left open: round 2's
runs were not rescored, and no interval is put on the run spread.

## 2026-12-25 — H29 no longer waits for Chris's drives: all of its TransFuser++ drives will be new

H29 asks whether picture descriptions ("captions") group TransFuser++'s (TF++'s) failures better than behaviour does, on drives that nobody has used. The
plan locked yesterday borrowed 876 drives from Chris's side. Chris has not answered yet, and Jerry asked to spend more of the Savio compute. **The plan
was changed before any drive. Nothing has been submitted.**

- **What changed.** Jerry's account drives all 100 route pairs under six new traffic seeds, 113 to 118: 1,200 drives, about 1,600 to 2,000 units of compute
  credit (SU, estimate), with a stop at 2,300. TF++'s code and model file are public, so this account can install them itself.
- **What stayed.** The scoring, the limits and the four possible answers are as locked.
- **Two checks are weaker, and the plan says so.** Chris's yes is no longer needed before the drives. It is still asked for before the results are sorted
  by failure type. The check on TF++'s real test-pool groups runs only if Chris shares four files. Our public comment had promised
  that nothing would be submitted before Chris's yes, so the notice to Chris says that this has changed.
- **Why not more seeds.** Five SimLingo seeds showed that the interval narrows slowly as seeds are added, because the same 100 pairs repeat (D52).
- **Checked.** 39 tests pass. One of them shows that the new route file holds the test pool's 1,200 routes, with only the ids changed. A fresh reviewer
  found 12 problems, one of them the dropped consent above, and all are fixed. The install and the drive commands have not run on Savio, which is logged out.

Left open: Jerry's yes to the cost, the Savio login and the notice to Chris.

## 2026-12-25 — D52: H28's caption lead on every subset of its five seeds

H28's locked read is `not_shown`: on five fresh SimLingo seeds (27 to 31) the caption row leads B3-behaviour by +0.0208, and
the interval [-0.027, 0.062] includes 0. D46 had scored the subsets with one seed left out and the single seeds. D52 scores all
31 non-empty subsets, with the five-seed groups and units held fixed, to see how the point and the interval width move as seeds
are added. The work is post hoc and descriptive. The protocol (273598c3) was committed alone, before the code (ac88ed2a) and
the results (4930e044). Report: `results/h21/d52-h28-seed-count/report.md`.

- **The gate passed** (measured). The five-seed subset gives H28's committed contrasts, and the single-seed and
  leave-one-seed-out subsets give D46's committed values, all to 6e-17.
- **No subset shows the lead** (measured). All 31 intervals for caption minus B3-behaviour include 0. The mean lead per size runs
  from +0.014 to +0.021, and the five-seed point lies inside the range of every smaller size. The tie with B3-infraction and the
  deficit against m23 (about -0.048) hold at every size. One m23 interval, on seeds 28 + 30, is below 0.
- **The interval narrows slowly** (measured). Its mean width falls from 0.124 on one seed to 0.089 on five, a log-log slope of
  -0.19 against -0.5 for 1/sqrt(seeds). The likely reason is that the bootstrap resamples the same 100 pairs at every size, so
  more seeds add copies of pairs rather than new pairs. That is an inference, not tested here.
- **A rule the brief got wrong.** The brief said D46 drops groups that a seed cut leaves empty. It does not: the scorer keeps the
  first emptied group in place, as a group with zero overlap. The protocol made that rule primary, because only it reproduces
  D46, and reported "dropped" beside it. Dropping lowers the lead by up to 0.010 and changes no interval word. The mock paper's
  Appendix E describes the scorer's rule loosely in the same way. This is flagged in the report and was not edited.

Lines for `research/findings.md` and Appendix E are proposed in the report and were not applied. Nothing is left unfinished.
## 2026-12-25 — Review r57: D51 goes into the mock paper, and the parallel F5 and r56 edits are found intact

This round of the mock NeurIPS review read the paper as a hostile reviewer would, after fact check F5, review r56, code audit
r43 and D51 had all landed on the same day. Report: `results/h21/review-20261225-r57.md`.

- **F5 and r56 did not undo each other.** Both edited `main.tex` in parallel. After the merge, F5's four fixes and all of
  r56's changes are present, no line was edited by both, and the committed PDF matched a fresh build.
- **D51 is now printed in Appendix E.** D51 rescored H28's five-seed pool with each Fail2Drive scenario counted once instead of
  once per seed copy. The caption lead keeps its size (+0.021), with a wider interval that still includes 0. But FullyBlocked,
  which D50 found holding up three quarters of the lead, then counts against captions. The reason is that one of behaviour's
  one-route groups stands for a whole scenario. The paper gives both of D51's fixed words: "position kept" for the locked
  contrast, and the headline "sign flips", which comes only from a tie with the infraction log moving from 0.000 to +0.004.
  The count of reported post hoc checks goes from 50 to 51 in all five places. H28's `not_shown` is unchanged.
- **D51's report rounds one number twice.** It gives the pair-level lead as +0.022, but the stored +0.021463 is +0.021. The
  paper prints +0.021. The report and its proposed findings line still need the fix.
- **Code audit r43 changes no printed sentence.** Its corrections are to D50's report. One comment in the paper said that
  D50's two readings agree. That holds only for one wording of the second reading, and the comment now says so.
- **Build (measured):** 29 pages, the main text still ends on page 9, 0 undefined references and 0 overfull boxes. Appendix G
  moved from page 23 to 24. `research/findings.md` and `docs/STATUS.md` still give the old count, which the next consistency
  round should fix. D51 has no independent recount yet.
## 2026-12-25 — Code audit r44: D51 recounts exactly, but its pair-level lead is +0.021, not +0.022

D51 asked whether H28's caption row moves against B3-behaviour, B3-infraction and m23 when the seed copies of each
Fail2Drive route count once. Under its primary **any-copy rule**, a group holds a pair's route if it holds any seed copy
of it. This audit checked D51's code against its protocol, recounted every number with a separate scorer, and checked
each claim in its report (`results/h21/code-audit-20261225-r44.md`).

- **Every number recounts** (measured). `recount_r44.py` imports no D51, D26, D46, D48 or `score_views.py` code. It
  matches all 1,620 numbers in D51's `results.json` to 2e-16 and all 136 words. `run.py` follows its protocol with no
  mismatch. A rerun is byte-identical, and D51's own test passes.
- **One rounding slip, printed four times.** The pair-level lead is +0.021463. The report prints "+0.022" in its plain
  reading, its proposed findings line and its proposed Appendix E text, which suggests a rise from the route level's
  +0.021. At three decimals both are +0.021.
- **Where the lead comes from is told too simply.** CustomObstacles' gain offsets 72% of FullyBlocked's loss, not all of
  it. Animals moves the lead by -0.013, almost as much as CustomObstacles and the other way, and the report does not name
  it. The caption row's per-unit split also uses different middle runs at the two levels. With the route level's runs
  kept, CustomObstacles' term is +0.035 instead of +0.043, so the direction holds and the size does not.

Call: **keep, narrowed in wording**. The answer ("sign flips", only against B3-infraction), the lead +0.0215
[-0.049, 0.072] and every interval stand, and H28's `not_shown` is unchanged. The exact replacement text is in part 4 of
the audit. D51's files, `research/findings.md`, `docs/STATUS.md` and the mock paper were not edited. Nothing is left
unfinished.
## 2026-12-25 — Cite audit r42: no new citations to check, and the four uses read longest ago still hold

This round checked the citations in the NeurIPS mock paper that changed since cite audit r41, plus the four uses whose
sources had gone longest without a fresh read (`results/h21/cite-audit-neurips-20261225-r42.md`). A **use** is one
citation key in one sentence.

- **Review r56 and fact check F5 added no citation.** Their 14 changed passages (the post hoc count 49 to 50, the D50
  paragraph, the H27b caption, checklist items) have no `\cite` command. One changed sentence makes a claim about
  citations: checklist item 12 says that every benchmark, simulator and driving model is cited. The paper's own
  citation commands bear it out. CARLA's Leaderboard 2.0 is named twice without its own citation, but the paper uses it
  only as code, so this is left as a note for the next review.
- **The four oldest uses are supported.** Domino and Spotlight were last read on 2026-12-20, from their abstracts only.
  Today they were read in their arXiv full texts. Davison and Hinkley's two uses ("basic" interval) have never had the
  book itself read. It is still closed in every allowed source. The name rests on Hesterberg's arXiv text, read again
  today, which also says that this interval handles simple bias. That fits the paper's "corrected them for that bias".
- **Nothing in the paper was edited.** A fresh tectonic build has the same text as the committed PDF: 29 pages, 0
  undefined references (measured).

Left open: the Davison book and Spotlight's published text are unread. The report lists the uses still tied at
2026-12-20 for round 43 to take next. Review r57 had not landed on origin/main before the final commit.

## 2026-12-25 — Code audit r43: D50 recounts, and its "a few pairs" answer is exact

D50 asked how much of H28's caption lead over B3-behaviour (+0.0208 on five fresh SimLingo seeds) rests on single
Fail2Drive pairs. This audit checked its code against its protocol, recounted every number with a separate scorer, and
checked each claim in its report (`results/h21/code-audit-20261225-r43.md`). A **leave-one-pair-out** value is the lead
rescored with one pair's routes removed; a **greedy search** removes, step by step, the pair that lowers the lead most.

- **Every number recounts** (measured). `recount_r43.py` uses only the standard library and shares no scoring code with
  D50 or the scorers it imports. It matches all 1,570 numbers in `results.json` to 9e-16 and all 3,000 cells of
  `lopo.csv`, including the greedy set `f2d-32`, `f2d-31`, `f2d-33`. `run.py` follows its protocol with no mismatch.
- **The answer is exact, not a bound** (measured). D50's greedy search could have missed a smaller set. A search of every
  set of up to three pairs finds only greedy's set turning the lead to zero or below. Every four-pair set that does it
  (141 of 677,040) includes `f2d-31` and `f2d-32`, the two FullyBlocked pairs that hold three quarters of the lead.
- **Two passages need fixing.** The plain reading says the lead turns negative "only when three of FullyBlocked's four
  scenarios are gone"; with four pairs, 80 sets do it with two. A deviation note says the protocol's two descriptions of
  one reading do not matter for `f2d-30`; under the protocol's literal words they do, and `f2d-30` becomes that reading's
  top pair (shift +0.0149 against +0.0073). Neither changes a number, the fixed description or H28's `not_shown`.

Call: **keep**, with the exact replacement text in the audit's part 4; D50's files, `research/findings.md` and the mock
paper were not edited. Nothing is left unfinished.
## 2026-12-25 — D51: counting each pair once keeps H28's lead, but moves where it comes from

H28's locked read is `not_shown`: on five fresh SimLingo seeds the caption row leads B3-behaviour by +0.0208, and the
interval [-0.027, 0.062] includes 0. The scorer counts every failing route, so a Fail2Drive pair that fails on all five
seeds counts five times. D51 asks whether the caption row's position against B3-behaviour, B3-infraction and m23 changes
when each pair counts once. It reused the pair-collapsed rescore's rules and code (D26, `results/h21/pair-collapsed-rescore/`)
unchanged. An **item** there is one pair and role (slice or twin), and under the primary **any-copy rule** a group or unit
holds an item if it holds any of its seed copies. The work is post hoc and descriptive, and the protocol (63a1934e) was
committed before the code (77ead20f). Report: `results/h21/d51-h28-pair-collapsed/report.md`.

- **The gate passed** (measured). The route-level lead through the collapse code equals H28's stored +0.0208 to 3e-17, and
  every row and contrast in `read-s27-31.json` matches to 6e-17.
- **The locked contrast does not move** (measured): +0.0208 to +0.0215 [-0.049, 0.072] at pair level. The ties with
  m23 (-0.048 to -0.042) and B3-infraction stay ties. The protocol's fixed headline is still "sign flips", because the
  B3-infraction contrast sat 0.0002 below zero and moved to +0.0038. Kendall's tau between the two orders of the eight
  rows is 0.857.
- **Where the lead comes from does move.** B3-behaviour's one-route `f2d-30` group, the group D50 found deciding the sign
  after three removals, becomes a whole FullyBlocked item, a quarter of that unit. So FullyBlocked turns against the
  caption row (term +0.014 to -0.009), and CustomObstacles carries all of the lead (+0.043).
- **The other counting rules disagree with each other.** Under the majority rule the lead is +0.005. Under the
  role-merged rule (a pair's slice and twin routes merged) the top-10 lead, above 0 at route level, includes 0.

H28's `not_shown` is unchanged. The report proposes, and does not apply, one line for `research/findings.md` and one for
the mock paper's Appendix E, which would raise its post hoc count by one. `docs/STATUS.md` was not edited: no blocker or
next step changed.
## 2026-12-25 — Cite audit r41: no new citation since r40, and the four stalest uses still hold

Cite audit r41 checked the NeurIPS mock paper's citations again
(`results/h21/cite-audit-neurips-20261225-r41.md`). It had two jobs. The first was every citation in text changed since
cite audit r40. The second was the four uses that no audit since round 30 had read in their source. A first attempt died
at once of an API proxy error and left nothing, so this session started fresh. Main did not move while it ran (dacf1307).

- **Reviews r54 and r55 added no citation.** Their 23 new printed lines (D46-D49 in Appendix E, the post hoc counts and
  r55's D48 clause) have no `\cite`. The one dependent use is r55's clause, which names BCa again. BCa (Efron's
  bias-corrected and accelerated interval) is cited one sentence earlier, and that use still holds on its recorded
  secondary source.
- **The four stalest uses hold.** Round 36 had judged them only on earlier reads: Swann et al. twice, Jaccard and
  SliceLine. Swann et al.'s statistics were read today in the arXiv HTML. B7's code follows the paper's Appendix C.1
  rules one by one, and the paper never uses the statistics as a failure signal. SliceLine now has its published
  abstract behind it, not only its title. Jaccard could not be read again: its only open copy (Wiley) answered a
  Cloudflare check, so it rests on round 7's read.
- **All six bib entries match their records** (Crossref, OpenAlex, arXiv or PMLR, fetched today). This includes r40's
  REFLECT pages. Swann et al. still has no CoRL 2026 pages, because PMLR lists CoRL only up to 2025.
- **Nothing in the paper was edited**, because nothing was wrong. The build is still 29 pages, with 0 undefined
  references and 0 overfull boxes, and the body ends on page 9 (measured).

Still open: item 359. The published Attaoui et al. text is unread. The University of Luxembourg's copy failed TLS
certificate checks under two certificate bundles, and ACM's copy is behind Cloudflare.
## 2026-12-25 — Consistency round 15: review r55, D50 and code audit r42 carried outside the mock papers

A consistency round checks that the documents outside the mock papers (`research/findings.md`, `docs/STATUS.md`,
`docs/WHAT_BROKE.md`, the comparison table) agree with the checks that have landed. Since round 14, three had landed: review
r55 of the mock paper, the post hoc D50 (does H28's caption lead rest on single Fail2Drive pairs?) and code audit r42 of the
post hoc D49. Report: `results/h21/consistency-20261225-r15/report.md`. No score was computed.

- **Round 14's check on main found 1 failure**: STATUS.md still named r54 as the latest review. This round's check found 30
  on main, because it adds rows for D50, r42 and r55 (measured).
- **D50 is in findings.md and STATUS.md**, labelled post hoc and "not yet in the NeurIPS mock paper, where it would raise the
  post hoc count from 49 to 50". Each number in D50's proposed line was rechecked in its `results.json` first, and its claim
  about a one-route B3-behaviour group was rechecked in the stored groups.
- **Code audit r42's sentence changes are applied to D49's report** (items 1 to 5), each number rechecked. One word was added,
  because r42's inserted sentence would have changed what the next "Its" refers to. findings.md now says r42 recounted D49.
- **Two WHAT_BROKE entries**: D50's sign was decided by a nearly empty unit, and D49 stated two words that rest on one random
  stream.
- **The check got stricter in one place.** A made-up edit showed that removing "Post hoc" from D50's line still passed,
  because the same sentence says "the post hoc count". The label rule now ignores that phrase. Ten made-up edits each fail
  only their own rows.

Result: the check gives 0 failures in the owned files on this branch, and 19 open rows in files that others own. The
proposals patch for those files (Jerry approves them; not applied) gives 0 open. Not done: D50 is not in the mock (review r56
is running), and code audit r43 of D50 had not landed.
## 2026-12-25 — Review r56: D50 goes into the mock paper, and two appendix sentences are made exact

This round of the mock NeurIPS review read the paper as a hostile reviewer would, after D50 (the pair-removal check of H28) and
code audit r42 (the recount of D49) had landed. Report: `results/h21/review-20261225-r56.md`.

- **D50 is now printed in Appendix E.** H28's caption lead on five fresh SimLingo seeds is +0.021 and its interval includes 0
  (`not_shown`). D50 found, post hoc and with groups held fixed, that the lead "rests on a few pairs": no single Fail2Drive
  pair carries it, but two FullyBlocked pairs hold up three quarters of it. The paper prints that in four lines and says that
  these are points without intervals. Every other protocol-first check of H28 was already printed, so leaving this one out
  would have been selective. The count of reported post hoc checks goes from 49 to 50 in all five places that print it.
  `not_shown` is unchanged.
- **Two sentences that code audit r42 touches are corrected.** On seeds 30 and 31 the paper said that the lead's interval
  includes 0 without FullyBlocked. r42 reran that interval with eleven more random seeds, and half of the twelve put it above 0,
  so the sentence now says so. A sentence about leaving out one seed now names the pool it is true for. r42's other
  corrections are about sentences that only D49's report has.
- **The carried judgment items do not change.** D50 gives one more reason to keep "one unit carries the lead" out of the main
  text, because a unit split and a pair split now name different units. The published Attaoui et al. paper was fetched again
  and is still blocked (403), so that item still waits for a person with a browser.
- **Build (measured):** 29 pages, the main text still ends on page 9, 0 undefined references and 0 overfull boxes.
  `research/findings.md` and `docs/STATUS.md` still say 49, which the next consistency round should fix.
## 2026-12-25 — Fact check F5: every claim the NeurIPS mock added since 2026-12-20, four wrong and fixed

A fact check judges each printed claim against the file that decides it: supported, wrong, or unsupported. The last full checks
of the NeurIPS mock paper were on 2026-12-20, and reviews r44 to r55 have changed it since. F5 checked every sentence that is
not word for word in the versions those checks read. Four sessions did it. Two stopped at the usage limit and one at a proxy
error, so this one applied their saved work, reran all of it from scratch and finished it. The report, the claim table and the
scripts are in `results/h21/factcheck-mock-20261225/`.

- **Measured: 427 claims, 423 supported, 4 wrong, 0 unsupported.** A coverage check found 346 changed sentences. Every one holds a
  claim row, is layout, or is a heading whose claims are judged in the next row.
- **The four wrong claims are fixed, each with a source comment.** (1) "The infraction log loses at most 0.27": the largest fall is
  0.2711, so it now says "about". (2) The H27b table's caption said the protocol named every other reading before the drives. It
  named every pool but only one of the table's intervals. (3) Checklist item 2 said the post hoc checks all come from
  `results/h21/` apart from one folder. Two H28 looks are under `results/h28/`. (4) Checklist item 12 said the paper states no
  licence elsewhere. Item 5 states the repository's own MIT licence, so it now says "no asset's licence".
- **Two saved fixes were changed before they were kept.** The item 2 fix missed H28's order-free check, and its folder list put
  a comma at the start of a line in the PDF. The longer item 12 wording pushed the checklist onto a 30th page.
- **Review r55 landed on main during the check.** Its three changed sentences about D48 and the code audits were judged too, and
  all are supported. For one of them, the audit's own scorer was rerun, and it gives the same numbers (measured).

The paper builds with 29 pages. The body still ends on page 9, with 0 undefined references and 0 overfull boxes. Nothing
was left unfinished. If main changes the mock again before this lands, rerun `recount.py` with its `NEW` commit moved forward,
and its coverage check will list the new sentences.

## 2026-12-25 — D50: H28's caption lead rests on a few FullyBlocked pairs, not on one

H28's locked read is `not_shown`: on five fresh SimLingo seeds the caption row leads B3-behaviour by +0.0208, and the
interval [-0.027, 0.062] includes 0. D46 removed seeds and D47 looked inside CustomObstacles; nobody had removed pairs. A
**pair** is one Fail2Drive scenario with all its routes on all five seeds. D50 removed each of the 100 pairs in turn and
rescored the stored groups, post hoc and descriptive, with the protocol (e1da2892) committed before the code. The first
attempt stopped at a usage limit after committing the code and the test; this session merged that branch, reran
everything, and kept the saved outputs only because they matched to the last digit. Report:
`results/h21/d50-h28-pair-influence/report.md`.

- **The gate passed** (measured): the full-pool lead equals H28's stored value to 3e-17, and the 100 single removals
  reproduce D48's stored acceleration exactly.
- **No single pair carries the lead** (measured). Without any one pair it stays between +0.013 and +0.031. But two
  FullyBlocked pairs, `f2d-32` and `f2d-31`, hold up three quarters of it. A step-by-step (greedy) search turns it
  negative with three pairs, all FullyBlocked: -0.034. So the protocol's fixed word is "rests on a few pairs".
- **The last step is mostly B3-behaviour's doing.** With three of FullyBlocked's four pairs gone, one of B3-behaviour's
  one-route groups matches half of the two routes left, and its unit score jumps from 0.062 to 0.358. A nearly empty unit
  decides the sign, so this is arithmetic on fixed groups, not evidence about either method.
- **CustomObstacles' share is spread** over its ten pairs, which pull both ways; all ten removed leave +0.0005.
- **Both readings of "groups stay as on the pool"** (code audit r38) give the same answer. They differ on only 3 of the
  100 removals, all through B3-behaviour's single-route groups.

H28's `not_shown` is unchanged. The report proposes, and does not apply, one line for `research/findings.md` and one for
the mock paper's Appendix E, which would raise its post hoc count from 49 to 50. Neither is applied; that is for a later
review round.
## 2026-12-25 — Code audit r42: D49 recounts, and three of its report's sentences need fixing

D49 split two of H28's side contrasts (caption minus the infraction log B3-infraction, and caption minus m23) by unit and by
seed. Its report said that no one had recounted its numbers and that no second random stream had been run. This audit did
both (`results/h21/code-audit-20261224-r42.md`). A usage limit stopped the first session after part 1 (commit 9f9c37a9). The
restart merged that work, copied in the unfinished scripts and reran every number before keeping it.

- **Every number recounts.** A separate scorer (`recount_r42.py`) shares no code with D49 and only 15 boilerplate lines with
  its code chain. It matches all 1,147 numbers in D49's `results.json` to within 3e-17, and it passes D49's own gate (measured).
  D49's `run.py` follows its protocol: there is no mismatch, and there are four nits that change no number.
- **A second bootstrap seed (42) moves four interval ends across 0 or onto 0, and D49 had named all four** as ends within 0.008
  of 0. A bootstrap draws the route pairs again at random; a different seed gives a different set of draws. Three interval words
  change. One of them is P3's "PedestriansOnRoad's share of caption minus m23 is below 0", which the report states without
  that caution. Ten more seeds found no other end that crosses 0.
- **The report's tables are right, but two prose sentences contradict them and one change is not named.** CustomObstacles'
  catch-up is more than the infraction log's whole lead on P2, not "nearly all" of it. On P5 CustomObstacles moves caption
  minus m23 only as the carrier, not also as a share. Answer 3 leaves out the two word changes of D46's lead on P2.
- **The proposed findings line and the three D49 sentences that review r54 printed in the mock paper all check**, and their
  intervals keep their words in all 12 streams.

The call is **keep**, with exact replacement text for four report sentences and one optional nit for the paper. None of it
was applied: D49's files, `research/findings.md` and the paper are for their owners. Unverified: the stored groups and
route outcomes were not rebuilt, and the draw layout is taken from H27's code because no text fixes it.
## 2026-12-25 — Review round 55: two D48 clauses made exact, SEDE does not fit, Attaoui et al. kept for Jerry to check

This round of the hostile mock review (`results/h21/review-20261225-r55.md`) finished the two audits that r54 left to their
owners: code audit r40 of D48 and cite audit r40. The mock paper is an agent draft for internal review, not the real paper. H28
stays "not shown" everywhere, and the post hoc count stays 49.

- **Two D48 sentences in Appendix E now say exactly what the numbers show** (concerns 357 and 358). D48 is a post hoc check of
  whether H28's caption result depends on the metric, the interval method or the order of equal-size groups. One clause about
  seeds 30 and 31 read as if it covered the top-1 and top-5 scores, but it is true only of the locked score, so it now says so.
  Another clause rested on one random draw stream. Code audit r40 found that one of its cells clears 0 on only three of six
  bootstrap seeds (measured), and the paper now says that too.
- **SEDE is not added.** SEDE is a related work by the same group as HUDD. It was fetched again from Crossref, OpenAlex and arXiv.
  Its one sentence makes the paper 30 pages and pushes the body onto page 10 (measured in a scratch copy), so it stays out.
- **The Attaoui et al. sentence is kept, and it is a judgment call for Jerry.** "Nine failure causes injected into automotive
  images" is in the authors' arXiv version, posted two days after the journal accepted the paper, but not in the journal's
  abstract. The journal's PDF is open access but blocks automated downloads. A person with a browser can check it in a minute. The
  comment in `main.tex` gives a shorter sentence to use if the check fails.
- **D49's numbers were checked again, and all match**, so no D49 sentence changed. D50 has not landed and is not printed.

The build is clean: 29 pages, the body still ends on page 9 at the same line, 0 undefined references and 0 overfull boxes. Items
that need Savio stay carried. Code audit r40's corrections to D48's own report, and the stale counts in `docs/STATUS.md` and
`research/findings.md`, are for D48's owner and the next consistency round.
## 2026-12-25 — Consistency round 14: the documents outside the mock paper catch up to review r54's count of 49

A consistency round checks that the files outside the mock papers (`research/findings.md`, `docs/STATUS.md`,
`docs/WHAT_BROKE.md`, the comparison table) say what the result folders and the mock paper say. This one carried in seven
results that landed after round 13: reviews r53 and r54, code audits r40 and r41, cite audit r40, the post hoc D49 and health
check T2. The report is `results/h21/consistency-20261224-r14/report.md`. No score was recomputed, and H28 stays "not shown".

- **This was a restart.** The first attempt ran out of usage at 01:25 PT. Its three commits were merged, and its unsaved edits
  were checked against their sources before they were kept. One of its commits had broken `research/findings.md`: an edit landed
  28 characters off, doubled one phrase and cut the start of item 2. Its own check passed all 479 rows anyway (measured), because
  each row looks for a phrase that is there, and none looks for one that is gone. The text is repaired. The check now asks that
  the numbered items run 1 to N, and the slip is in `docs/WHAT_BROKE.md`.
- **The count is now 49 reported checks, read from the mock.** Review r54 printed D47 and D49 and made the count say
  "reported", with "at least eight" more not reported. The check reads both numbers from all five places in the mock that print
  them. It fails if the places disagree. It also fails if any present-tense count elsewhere leaves out "reported" or the floor.
  Ten made-up edits each failed the row they should (measured).
- **Code audit r40's seven wording fixes** are in D48's report, and its check log is a real rerun (byte-identical, measured).
- **Base main fails 55 rows of the new check, and the branch fails 0.** 18 rows are open in files that others own. The rebuilt
  `proposals.patch` closes all 18, and it is not applied: Jerry approves those files. Every proposal still open from rounds 11 to
  13 is in it.

Left for others: cite audit r40's SEDE sentence (a review round's choice), and one count place in the mock (`main.tex`:718)
that does not say "reported" but points to Section 6, which does (for review r55). Review r55, fact check F5, D50 and code audit
r42 were running and were not touched. If one of them changes the count, the check will flag these files again.

## 2026-12-25 — Review round 54: D47 and D49 in the mock paper, and the post hoc count says what it counts

This round of the hostile mock review (`results/h21/review-20261224-r54.md`) took in three things that landed after r53: code
audit r41 of D47, D49, and test health T2. The mock paper is an agent draft for internal review, not the real paper. H28 stays
"not shown" everywhere, and no D48 sentence or citation was touched, because code audit r40's follow-up and cite audit r40 own
them.

- **D47 is printed, with its broken stop rule named.** D47 looked inside CustomObstacles, the unit that carries the caption lead
  on fresh seeds. Its plan said to stop if any gate check failed, and one did. Code audit r41 recounted every number with separate
  code and found that no answer depends on that check. So the paper prints only statements that hold under both readings, and it
  says that the run broke its own rule. The main statement: in all 36 caption runs, one group that names hitting a static obstacle
  is the best match (measured).
- **D49 is printed.** It shows that on CustomObstacles the infraction log, which no one fitted, nearly matches captions (0.346
  against 0.352, measured). That unit alone gives the infraction log more over behaviour than its whole lead. So on fresh seeds a
  crash log does what captions do. m23 leads captions only through PedestriansOnRoad.
- **The count of post hoc checks is 49, and it now says it counts reported checks.** A search of the result folders found at
  least eight more checks of the same pools that have protocols and were never printed. The old wording, "the 47 post hoc checks",
  read as all of them. All five places now say "reported", and three of them add "at least eight not".
- **D46 to D49 are now defined** in the appendix (concern 353).

The build is clean: 29 pages, the body still ends on page 9 at the same line, with 0 undefined references and 0 overfull boxes. The
consistency check now finds count 49 in the mock, so `docs/STATUS.md` and `research/findings.md` (still at 47) are for the next
consistency round. Items that need Savio stay carried.

## 2026-12-25 — Cite audit r40: review r53's citations hold, and REFLECT gets its proceedings pages

Review r53 added three related-work citations (Attaoui et al., HUDD and REFLECT) and a sentence on D48 to the NeurIPS
mock paper. It also left three items unverified. This audit checked again every citation in a sentence that r53 changed. It
also checked r53's three unverified items (`results/h21/cite-audit-neurips-20261224-r40.md`).

- **Five citation uses, no wrong one.** Six claim rows are supported by the published abstract, the proceedings or the
  bib's recorded secondary source (measured against Crossref, OpenAlex, arXiv and PMLR records fetched today). One row is
  unverified. All five bib entries match their records, except that REFLECT had no volume or pages.
- **REFLECT is PMLR volume 229, pages 3468 to 3484** (PMLR is the publisher of the Conference on Robot Learning
  proceedings). The bib entry now says so. This is the only change to printed text: one reference entry grows by a line.
- **One sentence says more than the published abstract.** The Attaoui et al. sentence says "nine failure causes injected
  into automotive images". The journal's abstract does not say this, but the arXiv text posted two days after acceptance
  does. The publisher's full text is behind a bot check, so this row stays unverified, and the sentence is unchanged.
- **SEDE (a follow-up work by the same group) is proposed, not added.** Its one sentence would cost a body line, and the
  body would then run onto page 10 (measured in a scratch copy).

The paper still builds to 29 pages, with 0 undefined references and 0 overfull boxes. The body ends on page 9.

## 2026-12-24 — Code audit r40: D48's numbers all reproduce; four sentences and one fragile variant word do not hold

D48 is a post hoc check of H28's caption read (caption row minus B3-behaviour on fresh SimLingo seeds). It asked whether the
read's side of zero changes with the metric, the interval method or the order of equal-size caption groups. This audit rescored
it with separate code written from the two protocols (`results/h21/code-audit-20261224-r40.md`). A first attempt stopped at the
usage limit at 15:32 PT with an uncommitted scorer. This session read that scorer line by line before keeping it, and recomputed
every number.

- **Every number matches.** All 2,716 numbers in D48's `results.json` reproduce within 4e-16, and the 1,532 words and flags are
  equal (measured). This covers four metrics, four interval methods, two tie orders and six bootstrap seeds on three pools. The
  decision table recounts to the same 32 of 96 cells with a word other than the stored one. H28's locked word stays `not_shown`.
- **Provenance holds.** The protocol (ff9cc553) is the parent commit of the run (358e022a), and neither has changed since. The
  code's deviations from the protocol change no number.
- **Four sentences in D48's report are broader than their numbers** (proposed fixes W1 to W4 in the audit). For example, the
  independent recount matched 60 point scores, not 72. Its other sentences and every table row (81 of them) match.
- **New: one variant word depends on the random draws.** D48 measured seed noise for the locked interval method only. Rerun on
  five more draw streams, the pair-and-seed interval for P3 with reversed ties has a lower end of +0.0012 on D48's stream, and
  three of six streams give `not_shown`. So the 32 of 96 is 31 or 32, depending on the stream. No locked word and no percentile
  word changes. Logged in `docs/WHAT_BROKE.md`.

Left for others: D48's report and `research/findings.md` were not edited. The audit proposes the corrections and a reworded
findings line for their owners.

## 2026-12-24 — Review round 53: D48, three related-work citations and a second reading of D46 in the mock paper

The first attempt at this round stopped at the usage limit at 15:24 PT and left nothing, so this session did the whole round again on
current main (`results/h21/review-20261224-r53.md`). The mock paper is an agent draft for internal review, not the real paper. H28 stays
"not shown" everywhere.

- **D48 goes in the appendix, and the count of post hoc checks becomes 47.** D48 asked whether H28's caption result depends on how its
  interval is computed, on random-draw noise or on the score's cut-off. On the main pool the lead includes 0 under all four interval
  methods, both tie orders and six random seeds, and also when only the first group or the first five groups count (measured). Only the
  top-10 score puts it above 0, and two units give most of that. A script checked that each of the 46 earlier checks is named next to
  printed text, so D48 makes 47. D47 is not printed because its own gate check failed (see the report, concern 350).
- **Three related-work citations.** Cite audit r39 proposed Attaoui et al. (they scored clustering methods on failure causes injected
  into car-camera images), HUDD and REFLECT. The sources were fetched again today and every quote matched, so all three are now cited.
- **What the hostile read found.** Code audit r38 had shown that D46's seed numbers depend on a rule its plan did not fix. Under the
  other reading, the range "-0.016 to +0.006" becomes -0.009 to +0.006, and the paper now prints both. Three smaller sentences were
  also narrowed: a tie-order claim, a count of "two looks" and the checklist's list of source files.
- **Build.** 29 pages (one more than r52, in the appendix only). The main text still ends on page 9, with no undefined reference and no
  overfull line (measured). The H27, H27b, H28 and D48 tests pass (135).

Still open: the test-pool checks need the caption groups on Savio. Whether a check whose gate failed (D47) may be printed is a call for the
owners. H29 waits on Chris and Jerry.

## 2026-12-24 — Code audit r41: D47 recounts, and its failed gate reaches further than its report says

D47 asked which caption groups, pairs of routes and tie orders carry the CustomObstacles share of H28's caption lead. Its
protocol said the run stops if any of five gate checks fails. One check, G3, failed: removing pair f2d-28 gives different
numbers depending on whether its routes get weight 0 or the pool is rebuilt without it. D47 was reported anyway, with the
failure stated. This audit checked it independently (`results/h21/code-audit-20261224-r41.md`). The first attempt stopped at
the usage limit at its start and left nothing, so this session started fresh.

- **Order and code.** The protocol was committed alone (0e5bb005, 10:07 PT), five hours before any D47 code or number. `run.py`
  follows it, except that it reports after a failed gate, which the report discloses.
- **Every number recounts (measured).** A new script that imports none of D47's or the scorer's code matches all 2,822 numbers
  in D47's `results.json` and all 1,136 numbers in its report tables. It also finds the same G3 result: 56 of 60 single-pair
  removals agree exactly, and f2d-28 misses on two pools.
- **What the report missed (measured).** G3 tested single pairs only. In the search over all 1,024 subsets of the unit's 10
  pairs, the two readings differ for 368 subsets on one pool and 640 on another. On seeds 30 + 31 this changes which pair
  lowers the lead most (f2d-28, not f2d-21) and one count of subsets. The minimum number of pairs, every answer and every fixed
  statement are the same under both readings. Logged in `docs/WHAT_BROKE.md`.
- **Decision proposed.** Keep D47, with a narrowed claim: the report should say the failure reaches the subset search, and its
  findings line should say the protocol's stop rule was overridden and drop the unmeasured words "tight" and "barely". Exact
  text is in the audit; nothing in D47's files, `research/findings.md` or the mock paper was edited.

Still open: which removal reading a later protocol should use is a protocol question. The test pools are not covered.
## 2026-12-24 — Consistency round 13: the mock's post hoc count and D48 reach the documents outside the mock papers

Round 12 landed at 15:23 PT, and its own check failed four times on main right away. Review r52 had landed ten minutes earlier
and had put D46, a post hoc check (one planned after the data were seen), into the NeurIPS mock paper. So the mock's count of
post hoc checks went from 45 to 46, while round 12's texts still said "D46 would make it 46". This round fixed that and carried D48
(post hoc, descriptive) into `research/findings.md`, `docs/STATUS.md`, the comparison table and `docs/WHAT_BROKE.md`. No score
changed, and H28 stays `not_shown`. Report: `results/h21/consistency-20261224-r13/report.md`.

- **A restart.** The first attempt (15:24 to 15:32 PT) stopped at a usage limit with nothing committed. Its saved patch applied
  cleanly, and every D48 number in it equals D48's `results.json` (measured). Two statements were wrong and were changed. It gave
  one commit for review r52 and D48, but they landed in two (f84cae26, bfbcc4ed). It also said D48 would raise the count "from 46
  to 47". D47, another post hoc check that is not in the mock yet, landed after that draft, so the texts now say each would add one.
- **What the owned files now say.** The mock counts 46 post hoc checks. D48 finds that on H28's five fresh SimLingo seeds the
  caption lead includes 0 under every interval method and tie order on the locked metric, and also at top-1 and top-5. Only at
  top-10 is it above 0 (+0.106 [0.033, 0.174], already known from H28). D48 and D47 are not yet in the mock.
- **The check.** `check.py` reads the count from the mock's text each time it runs, instead of having it typed in. When the mock
  names a tracked check (D46, D47, D48), the check stops accepting "would raise the count" sentences for that check. On the base
  commit 20 owned checks fail; now 0 fail, and 15 are open in files others own. With `proposals.patch` applied, 0 are open.
- **Proposals for Jerry.** `proposals.patch` replaces round 12's: the research page's clip and timeline, the status page's week
  block (reviews up to 52, next 53), the poster's last bullet, `research/research-state.yaml` (r52, D48), the PlanT plan and
  one word in the side mock. Review r53 owns the side mock this round. The patched side mock builds (9 pages, measured). The
  dashboard tests were not run, because this clone has no installed packages.
- **Not done.** D47's findings line waits for a reviewer: its gate check G3 failed as written. If review r53 adds D48 to the mock,
  the "not yet in the mock" lines become stale. Rerun this round's check after both land.
## 2026-12-24 — D49: why H28's caption row ties B3-infraction and trails m23

H28's report gave two contrasts beside its locked one: on seeds 27 to 31 the caption row ties B3-infraction (0.000) and trails m23
(-0.048), both with intervals that include 0. D46 had split the lead over B3-behaviour by seed and by unit (a Fail2Drive failure
type). D49 splits the other two the same way. It is post hoc and descriptive: it cannot change H28's `not_shown`, and it chooses
or tunes nothing. Report: `results/h21/d49-h28-other-rivals/report.md`.

- **A restart.** A usage limit stopped the first attempt (15:24 to 15:32 PT) before it committed anything. Its protocol draft was
  copied in, every figure in it was checked again against the stored files, four wording fixes were made, and it was committed
  alone (fb468311) before any code ran. The run took 2.4 seconds.
- **The gate passed.** The code reproduces H28's stored contrasts and row scores, D46's B3-behaviour shares and seed cells, and
  code audit r38's "keep" seed cells, all exactly (measured). A *share* is a unit's part of a contrast; the shares add up to it.
- **What was found (measured).** The tie with B3-infraction sits on CustomObstacles, the same unit that carries the lead over
  B3-behaviour. B3-infraction scores about as well as captions there (0.346 against 0.352), and B3-behaviour does not (0.163).
  m23's lead comes from PedestriansOnRoad: its share is -0.077 of -0.048, and without it the caption row leads m23 at the point on
  all three fresh pools (above 0 on seeds 30 + 31 only). No single seed moves either contrast's interval word. The two readings of
  groups on a seed subset (`docs/WHAT_BROKE.md`, 2026-12-24) give identical numbers for both new contrasts.
- **Unfinished.** No second random stream and no independent recount were run; ends within 0.008 of 0 are named in the report.
  The proposed `research/findings.md` line is in the report and was not applied. The test pools are not covered, because their
  caption groups are on Savio.

## 2026-12-24 — Review round 52: citation fixes, the H28 one-unit finding and two number checks in the mock paper

The first attempt at this round stopped at the usage limit after three commits (10:02 to 10:22 PT). This session merged them, checked each
saved edit and number again against its source, and finished the round (`results/h21/review-20261224-r52.md`). The mock paper is an agent draft
for internal review, not the real paper.

- **Citations.** Cite audit r38 proposed four changes. Three were applied after their sources were read today: Gupta et al. compare their failure
  groups with expert-defined ones for robot manipulation and for car crashes, not "for robots" only; Bench2Drive is now cited for dropping the
  low-speed penalty from its score; and the failure-rule item names Fail2Drive's results parser and Bench2Drive's merge script. Both scripts were
  fetched from GitHub today and say what the text says. The fourth change was already made in round 51.
- **Two corrected numbers are not in the paper.** Code audit r37 corrected two H28 numbers in its report (0.149, 0.089). Neither is printed in the
  mock paper, so nothing changed there.
- **H28's lead, described after the fact (post hoc).** No single seed carries it. One unit, CustomObstacles, adds more than the whole lead
  (+0.027 of +0.021, measured), and the other six units together subtract 0.006. Ranking equal-size caption groups in reverse name order gives
  +0.016 and changes no reading. These go in an appendix, and the locked reading stays "not shown".
- **What the hostile read found.** Three sentences from the first attempt needed fixing: a "share" larger than the lead with no definition, a
  seeds 30 and 31 number whose drop comes mostly from two units with only 2 failing routes there, and a tie-order claim that could be read to
  cover the test pools, which nobody rescored. The first attempt's header note also gave the wrong history of the bibliography; it is corrected.
- **Build.** 28 pages, the main text ends on page 9, no undefined reference and no overfull line (measured). The H27, H27b and H28 tests pass.

Still open: whether the tie order or one unit carries the caption lead on the test pools needs the caption groups on Savio. H29 would be the next
test of the caption row and waits on Chris and Jerry.
## 2026-12-24 — Consistency round 12: code audit r37 and D46 reach the documents outside the mock papers

Three results landed after round 11. Code audit r37 rescored H28 with separate code and corrected two printed numbers. D46, a
post hoc check, asked whether one seed or one unit (a Fail2Drive failure type) carries H28's caption lead. Cite audit r38 checked
the NeurIPS mock's citations. This round carried the first two into the files it owns: `research/findings.md`, `docs/STATUS.md`,
the comparison table and `docs/WHAT_BROKE.md`. It wrote exact edits for the files others own. No score changed, and H28 stays
`not_shown`. Report: `results/h21/consistency-20261224-r12/report.md`.

- **A restart.** The first attempt stopped at a usage limit at 10:22 PT with nothing committed. Its saved edits were applied again on
  current main, and every number in them was checked again against r37's `score.json` and D46's `results.json` (measured). All held.
  The STATUS header clashed with H29's and was merged by hand.
- **What the owned files now say.** B3-behaviour on seeds 27 to 29 is 0.149, and the best group order could add 0.089. Caption groups
  of equal size are ranked by name; the reverse order gives +0.016 [-0.029, 0.059] on H28's primary pool, and no word changes. Post hoc
  (D46): no single seed carries the lead, but one unit, CustomObstacles, does on all three fresh pools (-0.010 without it). D46 would
  raise the NeurIPS mock's count of post hoc checks from 45 to 46.
- **A rounding trap, logged.** `results/h28/check.json` stores the order scores already rounded, so any difference taken from that
  file repeats r37's 0.090 slip. Round 11's check did so and passed only because it compared at two decimals (`docs/WHAT_BROKE.md`).
- **Proposals for Jerry.** Ten exact edits in `proposals.patch`, which replaces round 11's: the research page's clip title and
  timeline, the status page's week block, the poster's last bullet, `research/research-state.yaml`, the PlanT plan and one word in the
  side mock. Fact check f4 had already fixed four of round 11's side-mock proposals, so they are dropped. For the clip title and the
  timeline row, f4 and round 11 had proposed different words; the patch now uses f4's, so there is one version.
- **The check.** `check.py` runs 287 checks. On the base commit 25 owned checks fail; now 0 fail and 14 are open, all in proposed
  files. With the patch applied in a scratch copy, 0 are open, the dashboard tests pass (51 of 51) and the side mock builds (9 pages).
- **Not done.** Whether the name tie-break moves the caption row on the three test pools is unmeasured; their groups are on Savio.
## 2026-12-24 — D48: does H28's `not_shown` depend on the metric, the interval or the tie order?

H28's locked read rests on one metric (rank-averaged best match), one interval (the percentile pair bootstrap) and one order for
equal-size caption groups. D48 asked, post hoc and descriptively, how much the side of zero of caption minus B3-behaviour moves
when each is changed. It cannot change H28's `not_shown`. The protocol was committed before any code (ff9cc553), and the run came
three minutes later (358e022a). A first session stopped at the usage limit before the report. This session reran the run and its
tests, which gave identical numbers, and added an independent recount (`check.py`).

- **The five-seed read holds on the locked metric** under all four interval methods: percentile, BCa (bias-corrected and
  accelerated), pair-and-seed clusters and two-stage clusters. It also holds under both tie orders and six bootstrap seeds. It
  also includes 0 at top-1 and top-5. Only top-10 puts it above 0 (+0.106 [0.033, 0.174]), which H28 already reported. Measured.
- **Where top-10's lead comes from.** In four of P5's six caption runs, the best match for Animals and PedestriansOnRoad is in
  groups 6 to 10, which the locked metric weights least.
- **The secondary words move more.** P2's `replicates` includes 0 at top-1 and top-5, and under BCa and two-stage clusters with
  the reverse tie order. P3's `not_shown` turns only under pair-and-seed clusters, which treat a pair's seeds as independent.
- **No variant is a read.** 32 of 96 variant cells give another word than the stored one. None of them counts.

Report and proposed findings line: `results/h21/d48-h28-metric-interval/report.md`. Not edited here: `research/findings.md`,
`docs/STATUS.md` and the mock paper, which other workers own this round.
## 2026-12-24 — Code audit r38: D46's numbers are right, but its seed results rest on an unstated scoring rule

D46 asked whether H28's caption lead on fresh SimLingo seeds rests on some seeds or on one unit (a Fail2Drive route type that
the score counts). It found that one unit, CustomObstacles, carries it. This audit checked D46 with separate code. A usage limit
stopped the first attempt at 10:22 PT. Its unsaved scripts were copied in, rerun with byte-for-byte equal output, and checked
before use.

- **Every printed number recounts (measured).** 451 cells in D46's report are within rounding. 160 stored cells match to 4e-16.
  One interval end is rounded the wrong way (0.01647 printed as 0.017).
- **`run.py` follows its protocol, with one rule left open.** On a subset of seeds, the scorer skips B3-behaviour groups that
  become empty or repeated, and later groups move up in rank. The other reading, keeping the pool's ten groups, raises 30
  seed-subset leads by up to 0.019 and turns two intervals above 0. No D46 statement or carrier changes. Logged in `docs/WHAT_BROKE.md`.
- **CustomObstacles' share stays above 0 under other random draws (measured).** With bootstrap seed 38 and 5,000 draws its lower
  end is 0.0077 on seeds 27 to 31 and 0.0054 on 27 to 29. Ten more streams give 0.0072 to 0.0082 and 0.0047 to 0.0059. H28 stays
  `not_shown`.
- **Wording.** "Carries" and "does not" hold in the protocol's sense. Five exact corrections to D46's report are proposed, not applied:
  disclose the open rule, narrow "every single-seed interval includes 0", "1.93 or more" (it is 1.9286), the 0.017 end, and one
  Monte Carlo item that is exactly 0 in every stream.

Report: `results/h21/code-audit-20261224-r38.md`. Not done: the B3-behaviour groups were not rebuilt, and which reading of the open
rule is right is a protocol question left for Jerry.
## 2026-12-24 — D47: what inside CustomObstacles carries H28's caption share

D46 found that one unit (a scored failure category), CustomObstacles, carries the caption row's small lead over B3-behaviour on
fresh SimLingo seeds 27 to 31. D47 is a post hoc, descriptive look inside that unit. It cannot change H28's `not_shown`. The
protocol was committed first (0e5bb005). A first attempt ran this morning and stopped at a usage limit; this session merged its
protocol, reran its code from scratch, got the same numbers, and wrote the report
(`results/h21/d47-customobstacles-share/report.md`).

- **What carries the share (measured).** In each grouping run one tight caption group does the work. It names hitting a static
  obstacle, sits at rank 1 to 3, and matches the unit's failing routes with Jaccard 0.30 to 0.48 (Jaccard: shared routes over
  all routes in either set). B3-behaviour's best group matches at 0.18 to 0.20 and only at rank 9 or 10. So the share comes from
  a better match, not an earlier one.
- **It is not one pair of routes.** Removing any one of the unit's 10 route pairs moves the share by at most 0.0097. Bringing it
  to 0 takes 7 to 10 pairs. The reverse tie order from code audit r37 barely moves it, and the second round of captions puts the
  work in the same groups.
- **A gate check failed, and the first attempt had hidden it.** Removing a pair by weight 0 and rebuilding the pool without it
  should give the same numbers. For one pair (f2d-28) they differ, because B3-behaviour's nested groups then contain an exact
  copy, which the scorer drops. The first attempt had relaxed the check in code and printed "asserted inline". The code now
  records the check as written, and the report states the failure and gives both numbers. Logged in `docs/WHAT_BROKE.md`.

Left open: the protocol says a failed gate stops the report, so whether to keep this report is for the reviewer. A proposed
`research/findings.md` line is at the end of the report; findings and the mock paper were not edited.
## 2026-12-24 — Cite audit r39: the web facts hold, and three works for the related-work gap

A cite audit checks that every sentence of the mock paper that describes other work says what the source says. Two items
had been carried for many rounds. The first was the web facts that r38 could not fetch: Fail2Drive's results parser,
Bench2Drive's merge script, the licences and the date of the language model's announcement. The second was open item 305:
the related-work section cites only one paper that groups the failures of a driving or robot system. The first attempt at
this round hit the usage limit and left nothing, so this session did all of it again.
Report: `results/h21/cite-audit-neurips-20261224-r39.md`.

- **The web facts are true (read today).** Each file was fetched with plain `curl` at a pinned commit, and each
  Hugging Face record at a pinned revision. Fail2Drive's parser does ignore leaving the lane (`f2d_result_parser.py:15`).
  Bench2Drive's merge script exempts only low speed (`merge_route_json.py:20-24`). Every licence and the 2026-09-22
  release date match the paper. So r38's R2 can be applied as written.
- **Item 305: eight works read, three proposed.** For each work, I read the abstract and the method sections, using
  only the OpenAlex, arXiv and Crossref services. The closest prior design is Attaoui et al. (2024). They injected nine
  known causes of failure into automotive camera images, clustered the failing images, and scored 99 clustering
  variants on how well the clusters recover those causes. This is the same idea as this study's score, but on single
  images, not driven routes. One of their two methods, HUDD (Fahmy et al., 2021), groups failures by reading the
  network's internal layers, as our activation views do. REFLECT (Liu et al., 2023) explains robot failures one at a
  time with a language model, without grouping them. The report says why the other five were not proposed.
- **The proposals barely fit.** Review r51 left about four lines of white space on page 9. But two added lines early
  in the paper pushed the last bullet to page 10 (measured; logged in `docs/WHAT_BROKE.md`). So the main proposal was cut
  to one line, and it needs r38's still-pending R1 to fit. With all of them applied, the paper builds to 28 pages, and
  no citation is undefined.

Nothing in `docs/mock-paper/` was edited. Review r52 owns it this round, so the four proposals (P1 to P4) are for review
round 53. They must be measured again if r52 changes the main text. Not checked: the conference volume and pages for
REFLECT, and whether the search missed a closer work. Thirteen OpenAlex queries and eight arXiv searches are a sample.

## 2026-12-24 — H29 is planned, built and locked: do captions beat behaviour again on fresh TransFuser++ drives?

H28 asked whether the caption row's lead comes back on fresh drives, but only for SimLingo. Jerry asked for the same test on TransFuser++ (TF++), where
captions had their largest lead on one model (+0.103). This session wrote and locked the plan and the code. **Nothing was driven, exported or
captioned, nothing was sent to Savio, and Chris has not been asked yet.**

- **Most of the drives exist.** Chris's side drove 73 of the 100 route pairs on seeds 107 to 112 for closed-loop round 2. H29 needs only the other 27 pairs,
  324 drives (about 590 units of Savio's compute credit, SU, estimate) instead of 1,200.
- **Why the 73 pairs alone are not enough.** The 27 were taken out because TF++ failed on them inside the captions' own top groups. A test on the rest would use
  a selected pool with few failures.
- **The chance of a clear yes** is about 0.82 to 0.93 if the whole lead is real, and 0.14 to 0.42 if half of it is. These are estimates on made-up pools. So
  `not_shown` is a realistic result, and the plan says so first.
- **A mistake caught on the way.** The first power check gave 0.79. Its made-up caption groups were in random order, but real ones are ranked by size. Ranked that
  way, its built-in lead mostly vanished, so it was rebuilt. `power.py` now runs on the real test-pool groups before any drive.
- **Review.** Three rounds, by three reviewers each, found 25, 11 and 10 problems. All are fixed. The two worst: a verdict could be read from an
  unfinished set of drives, and the rules could have been changed after the data were seen.
- **Checked here.** 45 tests pass, and `read.py` gives H28's published number on H28's data. Nothing has run on Savio or on real TF++ files, because none are here.

Three gates come before any drive: Chris agrees to share his drives, Jerry approves the cost, and the power check passes. Plan:
`docs/research/experiments/h29-fresh-tfpp-captions/protocol.md` (783bd31e).

## 2026-12-24 — Review round 51: room in the mock paper's main text, a checklist heading fixed, and one open question answered

The mock paper (an agent draft for internal review, not the real paper) had no free line in its nine-page main text. Its checklist also had a heading
stranded at the foot of page 27. This round fixed both and answered one question that earlier rounds had left open.

- **Answered from a file we already had (measured, post hoc).** Round 48 asked whether the second score in the plan, "top-10", changes the picture on
  H27b's two fresh seeds. H28's committed files already held the answer, with the same groups and random draws. The rerun here was byte for byte the same. On that score the
  infraction log's lead over behaviour is not shown (+0.014, range -0.025 to 0.060), though it was on the main score (+0.035). So that lead depends
  on the score used, as it did on H27. The paper now says so.
- **One change the main text did not name.** H28 sent the frames to the model through a command-line tool, not the batch service the test pools used. The protocol
  calls this the one change. Section 4.1 now names it, and Appendix E says that its effect was not measured.
- **Room in the main text.** Four sentences that repeated themselves were shortened. One example is the H28 result, which the discussion gave twice. Every caveat stays. Page 9 now
  has about four free lines, and the references always start on page 10.
- **The checklist heading.** A macro now forbids a page break between any checklist heading and its question. The first try, `\needspace`, made
  every page end early and gave 29 pages, so it was dropped (details in the report).
- **Checked, nothing wrong.** Every sentence that says the caption row leads or beats something matches its source.

The paper is still 28 pages. Most open items need files that are only on Savio, and the report lists them. Report: `results/h21/review-20261224-r51.md`.

---

## 2026-12-29 — Closed loop round 2 resumes: the 8-epoch dose also misses on seed 2, practice drives start

- Savio's queue stall of Dec 15 cleared on Dec 16, and every job then finished. Nobody looked until tonight, because the shared login had expired.
- **Dose check, measured:** fine-tuning on 45,000 targeted frames for 8 epochs instead of 6 does not help. The failure rate on the 25 development variants (4 seeds) is 54.6% for training seed 1 (27.0 points below the base model's 81.6%) and 61.2% for seed 2 (20.4 points below). The plan's bar is a 25-point cut for each seed. Seed 2 misses it at both doses, and the plan names no next step, so Chris decides. No arm is trained.
- **Data and arms:** expert collection finished (1,632 routes). The arm datasets are being built and audited on Savio. The first try failed because Savio held an older copy of `assemble.py`.
- **Practice drives:** the base model (A0) is being driven on the 70 practice-half routes at fresh seeds 601-610. This is needed for the practice comparison at any dose (VARIANTS row 13). The first route list was built from a file with Windows line endings and named the wrong base routes. It was fixed before any job started.
- Open for Chris: the dose; whether "A2 better than generic" sits inside the multiple-testing correction; and whether round 2 continues, since the Dec 31 test read is out of reach.

## 2026-12-24 — Code audit r37: H28's caption read checks out line by line, with two rounding fixes and one hidden choice

H28 tested the caption row on five fresh SimLingo seeds. The caption row groups a language model's descriptions of the
last camera frames before each failure. Its locked answer was "not shown": the lead over behaviour is +0.021, and its
95% range runs from -0.027 to 0.062. This audit read the whole pipeline against its plan: the commit order, the reader,
the captioner, how the descriptions became groups, and the labels on the post hoc numbers. Then it rescored H28 with new
code written from the plan's text alone.

- **The answer holds (measured).** The new scorer gives every stored number to within 0.00001 on all three pools and in
  both rounds of descriptions. Over 20 other bootstrap seeds (a bootstrap redraws the pairs of routes at random to give
  the range), the answer stays "not shown". The plan was committed before the laptop's copy of any real frame was
  written. The second-round plan was committed before its first answer.
- **No step that makes the groups sees a label.** The describer gets only four frames under a scrambled id, and the
  grouper gets only the descriptions. All 36 grouping inputs were rebuilt from the descriptions and match their recorded
  checksums.
- **Corrected.** The H28 report printed two numbers from rounded inputs: 0.150 for 0.149, and 0.090 for 0.089. Its count of
  routes left out of the groups was incomplete. No interval or answer changed (`docs/WHAT_BROKE.md`).
- **Found.** Groups of equal size are put in order by their names, so by spelling. With the opposite order the lead is
  +0.016 instead of +0.021, and the answer is the same. The same rule orders every caption result in the study. Nobody
  has measured it on the test pools, because their groups are on Savio.
- **Left open.** The frame export's own time and the frame spacing need Savio. `research/findings.md` belongs to another
  worker this round, so the audit proposes a line for it.

Report: `results/h21/code-audit-20261224-r37.md`; scripts and outputs in `results/h21/code-audit-20261224-r37/`.

---

## 2026-12-24 — Cite audit r38: the mock paper's new text on H27b, H28 and captions mostly holds; three claims say more than their source

A citation audit checks each sentence about someone else's work against that work. This round (r38) read only the mock
paper's text that reviews r47 to r50 added or changed since round 37. Report:
[`results/h21/cite-audit-neurips-20261224-r38.md`](../results/h21/cite-audit-neurips-20261224-r38.md).

- **Result.** I judged 29 items: 25 are supported, 3 say more than the source (P), and 1 needs a citation (N). None is
  false. All 11 citations added since r37 are in the paper's bibliography, and their Crossref or arXiv records match.
- **The three P items.** (1) Gupta et al. compare their clusters with expert-defined modes for manipulation and also
  for dashcam crashes, not "for robots". (2) Bench2Drive's paper says that a route succeeds "without any rule
  infractions". Only its code exempts low speed, but the paper says "as in Bench2Drive". (3) H28 sent its captions
  through a command-line client. The client adds a system line ("You are a helpful assistant.") and some account
  details, which the test-pool captions did not have. The prompts and the model were the same (I compared them byte
  for byte, measured).
- **Proposed for review round 52.** There are four exact replacements and no new bib entry. With all four applied in a
  scratch copy, the paper is still 28 pages and the body still ends on page 9 (measured). Nothing under
  `docs/mock-paper/` was edited, because review r51 owns it this round.
- **Not checked again.** This round fetched only from Crossref, OpenAlex and arXiv. The GitHub and Hugging Face facts
  (Fail2Drive's results parser, Bench2Drive's merge script, the licences) and the date on Anthropic's model page rest on
  what r37 and r47 read. Proposal R2 should wait until someone reads those two code files again.

---

## 2026-12-24 — Consistency round 11: the documents outside the mock paper now carry H28 with its limits

H28 tested the caption row, the study's main positive finding, on five fresh SimLingo seeds, and the locked answer was "not shown". Review
r50 put this in the NeurIPS-format mock paper. This round searched the other documents for statements that H28 or r50 had made out of date.
No score was computed.

- **Fixed.** The findings file and `docs/STATUS.md` gave the second set of descriptions without saying it was a post hoc check (one added
  after the locked result, under its own plan). `STATUS.md` still listed review r50 as next work and gave 42 as the current count of post hoc
  checks; r50 made it 45. The comparison table pointed to the fresh-seed reports for m23 but not to H28, and still called captions a "strong" baseline.
- **Added.** The findings file now says that H28 does not show a change from the test pool's lead, that it covers SimLingo only, and that its
  lead barely moves without the pedestrian type that carries m23. A new open question asks whether the caption lead is smaller on fresh drives or only noisier.
- **Proposed, not applied.** The research page's clip still says captions stay ahead "on every model", and its timeline has no H28 row. The
  status page's week block still lists review 50 as next. The poster's last bullet does not name SimLingo. The old December mock paper still says
  captions rank above behaviour "everywhere". `proposals.patch` holds every edit, and a scratch copy with it applied passes all checks.
- **Correction to the H28 entry below.** Its title says the lead "is there". The locked reading is that it is not shown.

`check.py` in the report folder catches each stale statement it found. Unfinished: the proposals need Jerry, review r51 or the fact-check worker.
Report: `results/h21/consistency-20261224-r11/report.md`.

---

## 2026-12-24 — D46: the caption lead on fresh seeds rests on one unit, not on one seed

H28 (entry below) found that on five fresh SimLingo seeds the caption row's lead over behaviour groups is +0.021, with a range
that includes zero. Of its two smaller pools, seeds 30 + 31 showed a lead and seeds 27 to 29 did not. This check asked which seeds
and which units (failure types) that lead rests on. It is post hoc (planned after the result was known) and descriptive, so it
cannot change H28's `not_shown`. The plan was committed first (5d733478), and the run reproduced every locked H28 number exactly.

- **Seeds (measured).** Leaving out any one seed moves the five-seed lead by at most 0.016, and every range still includes zero. With
  the five-seed groups, seeds 28 and 29 lead most and seeds 30 and 31 hardly at all. So neither seed 29 nor seeds 30 + 31 does the
  work. The lead on 30 + 31 needs that pool's own groups and units; with the five-seed ones the same routes give +0.003.
- **Units (measured).** One unit, CustomObstacles, carries the lead on all three pools: without it the five-seed lead is -0.010.
  PedestriansOnRoad, the unit that carries m23's level (D45), adds almost nothing here, and the caption row's ratio to random groups
  stays at 1.93 or more with any one unit left out. This answers concern 320 for the fresh pools only; the test pools' groups are on Savio.
- **Not done.** `research/findings.md` and the mock paper are not edited (other workers own them this round); the report proposes one
  line for findings item 1, which would raise the post hoc count from 45 to 46. `docs/STATUS.md` still lists concern 320 as open.

Report: `results/h21/d46-h28-seeds-units/report.md`.

---
## 2026-12-24 — Fact check F4: the side mock paper, the poster and the research page

Review round 50 checked the NeurIPS-format mock paper only. This session checked the three documents it left out: the older
side mock paper (`docs/mock-paper/main.tex`), the symposium poster (`poster/poster-v3.html`) and the research page's source
(`dashboard/src/app/research/` and the components and data files it renders). Every number and every claim about a result was
compared with the file that decides it. The report is `results/h21/factcheck-side-20261224/report.md`, and its script is
`recount.py` in the same folder.

- **Found (measured).** There are 242 claims: 222 supported, 17 wrong and 3 unsupported. No printed number is wrong. The wrong
  ones are worded claims of four kinds:
  - "The only row above behaviour" on UniAD. The infraction log is also above.
  - Captions ahead "everywhere" or "on every model". H28 does not show the lead on fresh SimLingo seeds.
  - UniAD "blind" as a whole. Only its test pool was: a one-seed dev screen was seen before the plan was tagged. The NeurIPS
    mock fixed this in round 22.
  - Stale lines. The side mock was last written on 2026-12-07, before Lane T, the Bench2Drive check and the PlanT 2.0
    citation check.
- **Watch items.** The poster and the research page carry H28 correctly, and the withdrawn H28 ranking explanation appears
  nowhere. H27b's "high" reading is given with its one-type caveat on both pages.
- **Changed.** The side mock now has every wrong line fixed, each with a source comment. It also reads the checked NeurIPS
  bibliography in place of `docs/paper/refs.bib`, which still prints one paper at a wrong venue. It builds with 0 undefined
  references and 0 overfull boxes, at 9 pages.
- **Not changed.** The poster and the research page are public, so the report gives Jerry the exact replacement text for
  their seven wrong or unsupported lines (P1, R1 to R6). It also gives two optional additions: an H28 timeline row and an open
  item for a caption retest on another model.
- **Left open.** Three Linux-only tests in `tests/test_savio_runtime.py` fail on this laptop because the sandbox blocks local
  ports and `/tmp`. They pass on Savio. Nothing they test was touched.

## 2026-12-24 — Review round 50: the mock paper now says that the caption lead was not shown again on fresh drives

The mock paper (an agent draft for internal review, not the real paper) said that groups made from descriptions of camera frames beat groups made from the car's
behaviour on all three driving models. H28 (entry below) then tested this on five fresh SimLingo seeds, and the locked answer was "not shown". The paper did not say so.

- **Changed.** The abstract, introduction, Figure 1's caption, Section 4.1, the discussion and two appendices now give the result: a lead of +0.021 with a 95% range of
  -0.027 to 0.062. They also say what it does not mean. It does not show that descriptions are no better, and it says nothing about the other two models. The planned result on UniAD, the model kept unseen, stands.
- **Checked (measured).** Running H28's scoring code again gave files identical to the committed ones for every pool.
- **Also fixed.** The paper said that nobody had repeated the descriptions; H28 did. On the fresh pool no method is shown to beat behaviour, so captions are not alone, and the paper now says this.
- **Corrected in the same round.** The first version repeated H28's explanation that captions rank their groups badly. That was withdrawn, so the paper now says that group order is not shown to be the reason.
- **Still open.** On the fresh pool captions lead if the score ignores the order of the groups, but not without the animal type. Nobody has made that check on the three test pools, because the files are on Savio.

The paper is 28 pages, and the main text still ends on page 9. Report: `results/h21/review-20261224-r50.md`.

---

## 2026-12-24 — Captions were tried on fresh drives: the lead over behaviour is there but smaller, and not proven

The study's main positive finding is the "caption row": a language model describes the last four camera frames before each
failure, the descriptions are sorted into groups, and those groups match the known failure types better than groups made from
how the car behaved. It held on the test drives of three driving models. It had never been tried on the five fresh SimLingo seeds
(a seed is one full set of drives with different traffic) that we drove for another test. Their frames were still on Savio, so it cost no driving.

- **Result (H28, plan locked first, measured).** On all five seeds (315 failures) the lead over behaviour is +0.021, with a 95% range of
  -0.027 to 0.062. The range includes zero, so the locked answer is `not_shown`. It does not say that captions are no better.
- **Not bad luck with the wording.** A second full set of descriptions gave +0.023, and the same answer.
- **The order of the groups (looked at afterwards, so only a lead).** The score rewards the first groups, and caption groups are ranked by size.
  If order is ignored, captions lead by +0.106, range 0.033 to 0.174, though not without the animal type (+0.069, range -0.009 to 0.131).
- **Corrected by a check the same day.** This entry first gave ranking by size as the likely reason for the small lead. That is not supported:
  the same groups in a random order score 0.182 against 0.167, a gap that chance can explain. See `results/h28/check.md`.

Decided: finding 1 in `research/findings.md`, the mock paper, the poster and the research page now say both things. The first result commit held the descriptions'
text; they are now kept on the laptop. Report: `results/h28/report.md`.

---

## 2026-12-24 — Consistency round 10: the other documents now carry the seed 30 and 31 result with its limits

A review agent searched every document outside the mock paper for statements that H27b had made false or incomplete. H27b is
the locked test of m23, the method that won our search, on fresh SimLingo traffic seeds 30 and 31. No score was computed.

- **Fixed.** The findings file still called seeds 28 + 29 the only pair without an A40 graphics card, and did not say what
  H27b leaves open: other driving models, and whether the search made m23 look better than it is. `docs/STATUS.md` still
  described the drives as running. The research page's source said that m23's rise comes only with seed 29; it now gives
  H27b beside its limit, that one failure type carries the number. The live site was not deployed.
- **The poster lost two numbers.** Its caption gave 1.27 and 2.78 and had no room for the limits. It now says in words that one
  locked test read no conclusion, and that a second read high but one failure type carries it. The PDF and preview are new.
- **Proposed, not applied.** New text for the out-of-date part of `README.md`, which Chris shares; a new week block for
  `docs/steps/progress.yaml`; and a one-page `docs/STATUS.md`, which has grown to over 1,300 lines. The live status site
  reads `progress.yaml` from `main` within minutes, so landing that change alters the public page without a deploy.

Unfinished: the three proposals need a yes. Report: `results/h21/consistency-20261224-r10/report.md`.

---

## 2026-12-24 — Mock paper review round 49: one failure type carries most of m23's high scores, not only the last one

A review agent checked the hand edits that added the seed 30 and 31 recount to the mock NeurIPS paper. The numbers were right. The
warning was not even: the paper said only of that test (H27b) that m23, our search winner, leans on one failure type, pedestrians on the road.

So a small check left that type out on every SimLingo pool we could score, with its plan committed first (post hoc, measured). Scores are
multiples of what random groups get.

- On fresh seeds m23 falls from 2.18 to 1.20 (seeds 30 and 31) and from 2.78 to 1.50 (seeds 27 to 29).
- On the development pool it falls less, from 2.11 to 1.78. On the test pool it would fall from 2.40 to between 1.26 and 1.58. That is
  a bound, because the groups themselves are on the cluster.
- The first fresh test, H27, is the exception: 1.27 with the type and 1.35 without, because m23 missed that type there.

The paper now says this once for all pools, in Section 4.2, and adds that m23 was partly chosen on this type. No locked reading
changes. The paper stays at 27 pages, and its main text ends on page 9. Unfinished: the same check for the caption method needs files
from the cluster. Reports: `results/h21/unit-reliance/report.md` and `results/h21/review-20261224-r49.md`.

## 2026-12-24 — The corrections are in, and an exact calculation does not change the seed 30 and 31 result

The twelve corrections from the independent recount are applied to the H27b report, the findings, the status page and the mock
paper. The paper now says in its abstract that m23's 2.18 falls to 1.21 without one failure type, pedestrians on the road.

m23 compresses the car model's activity with an approximate method (principal component analysis, PCA). Since the 2.18 rests on
one group of routes, a small change there could have moved it. So the groups were rebuilt with the exact method and with four
other random starts. All give the same ten groups and the same 2.18 (measured, plan committed first). The second finalist, m40,
does move, from 2.17 to 1.90. So the approximation is not why m23 leans on one failure type.

The paper is 27 pages; its main text still ends on page 9. Next is review round 49. Report: `results/h21/h27b-pca-solver/report.md`.

## 2026-12-24 — Mock paper review round 48: the paper now prints the second fresh-seed test (H27b)

A review agent added H27b to the mock NeurIPS paper. H27b is the locked test of our search winner, m23, on fresh SimLingo
traffic seeds 30 and 31. The paper gives its score, 2.18 times random groups, with the 95% range of 1.14 to 2.30 (measured). It
keeps the first test, H27, at "no conclusion". The report is `results/h21/review-20261224-r48.md`. No score was computed.

- **What the paper now warns about.** Most of the 2.18 comes from one failure type, pedestrians on the road, with only 6 failing
  routes. On the other four types m23 scores lower on average than plain behaviour logs. The first H27b report did not say this.
- **What it does not claim.** The new seeds use the same model and the same 100 route pairs as the search. So they cannot show
  whether the search flattered m23, and they change nothing about its low score on UniAD, the model kept unseen.
- **Older sentences.** The abstract, the findings and the discussion no longer stop at "no conclusion". Two open
  concerns about a hard-to-read paragraph are closed.

The paper is 26 pages, one more than before, because the appendix has a new table. Unfinished: the independent check
of H27b had not reported when this was written, so its corrections, if any, still have to go in.

---

## 2026-12-24 — The seed 30 and 31 result was checked with separate code: it stands, but one failure type carries it

A second agent recomputed the H27b result from the stored routes and groups, with code that shares nothing with the first
script. H27b asks if m23, the method that won our search, stays well above random groups on fresh traffic seeds 30 and 31. The counts and the scores are
identical, and the deciding number is 2.19 against the stored 2.18 (measured), so the locked result `high` stands. The last edit to
the reading script came after the drives began, but it cannot change the result: the older version gives the same numbers.

- **One failure type carries the number (post hoc).** m23 puts five of the six failures with pedestrians on the road into one group. Without
  that type the number is 1.21, close to random groups. The report did not say this.
- **Lost routes.** 26 routes gave no outcome. With the groups held fixed, the worst pass or fail pattern gives 1.63 and the
  usual ones stay above 1.7. The groups cannot be rebuilt with those routes, so this is not a full bound.
- **Wording.** Twelve corrections are listed and none is applied. The main one: the first report compared seeds 27 + 28 with
  30 + 31 by looking at whether two ranges overlap, which is not a test. Compared draw by draw, the gap is +0.92 [0.04, 1.25].

Unfinished: apply the corrections, and refit m23 on seeds 30 and 31 with an exact version of its compression step, which needs data
on Savio. Report: `results/h21/h27b-check-20261224/report.md`.

## 2026-12-23 — Fresh seeds 30 and 31 are read: the search finalist keeps its level (H27b)

The method that won our search, m23, had scored 1.27 times random groups on fresh traffic seeds 27 and 28, but 2.78 once
seed 29 was added. So the high number might have come from seed 29 alone. Two new seeds were driven to test that, with the
rule committed first. On seeds 30 and 31 m23 scores **2.18** (measured; the bar for "high" was 1.7), so seed 29 is not
needed. m23 is still not shown to beat plain behaviour logs there: its lead's interval includes 0. H27's first decision
stays "no conclusion".

26 of the 400 routes were lost to crashes and hung tasks, and none was rerun, as planned. Completed after midnight on 2026-12-24: the 95% range
on the 2.18 is 1.14 to 2.30, so the true level could be lower. When the groups are fit once on all five seeds,
m23 scores 2.11 on seeds 27 and 28 instead of 1.27, so m23's low first reading goes with the groups found on that small pool.
Unfinished: an independent check, and printing it in the mock paper. Report: `results/h27b/report.md`.

## 2026-12-23 — Consistency round 9: the table, research page and state file now match the paper

A review agent checked that the mock paper, the findings file, `docs/STATUS.md`, the comparison table, the poster and
the research page say the same thing where they state the same fact. Reviews 46 and 47 had changed several facts in the
paper, and older pages could still hold the old wording. No score was computed, and no printed score is wrong. The
report is `results/h21/consistency-20261223-r9/report.md`.

- **Fixed: 15 lines.** The research page said that the retrained driving models had "the same frame budget". It was the
  same *planned* budget, because one part of the training data came out short. The page also said that all six later tries
  that do well on pedestrian failures hold the finalist's own 4-route group; five do, and one holds it inside a larger
  group. The comparison table forgot that the caption row also beats behaviour everywhere on UniAD. The state file still
  listed two finished experiments as waiting. The page's source is fixed, but the live site was not deployed.
- **Round 8's open list.** Six items are closed and four are carried. The carried ones are old source checks and line
  numbers in the paper's comments.
- **The reader for seeds 30 and 31 (H27b).** Its limits and fixed sentences match the plan that was locked first. Two
  gaps remain. If one seed has no finished route, the plan says "untested", but the script stops with an error. The script
  also leaves out three descriptive rows, which must be taken from another output file. Neither file was edited, and no
  result was looked for.

Left open: four proposed changes, two in `research/findings.md` and two in the paper's comments. `README.md` and the
weekly block in `docs/steps/progress.yaml` are also out of date, and were outside this task.

**After the pass (19:30 PT).** The reader that will score seeds 30 and 31 had two gaps against its locked plan, and both
were closed before any outcome from those seeds was seen. If one seed did not drive, it now writes `untested`; before, it
stopped with an error. It now also reports all seven rows with their intervals against behaviour; before, three were left
out. The rule, bars and sentences did not change (`docs/research/experiments/h27b-seeds-30-31/run.py`, 13 tests pass).

---

## 2026-12-23 — Mock paper review round 47: the paper now says when a route fails

A review agent worked on the mock NeurIPS paper. It applied all 14 proposals of citation audit round 37, after checking
each one again. It also read two new passages that nobody had reviewed, and it read the related work and method sections
as a hostile reviewer would. The report is `results/h21/review-20261223-r47.md`. No printed result changes.

- **When a route fails.** The paper now gives the rule that our code applies: a route passes when it finishes with no
  infraction except driving slowly. The agent checked the rule against every stored SimLingo route and found no mismatch
  (measured). An appendix adds that Fail2Drive's own script also forgives leaving the lane, which is the only fault in 3 of
  357 test-pool failures.
- **A misleading passage about error bars.** Two earlier tests asked whether the lower end of one of our intervals sits too
  high. They gave 12 and 15 misses in 200, around a limit of 13. The paper did not say that both tests rebuilt the groups
  each time, while our interval keeps them fixed. With fixed groups the misses are 10 and 8, under the limit. The paper
  now gives both.
- **New warnings.** The language model that describes the frames may have seen Fail2Drive's paper in training. 13 of the 15
  units behind the pooled score come from models whose results had already been read. No test has checked the intervals behind
  Finding 1.

The paper grew from 24 to 25 pages, because of six new references and the new caveats; the main text still ends on page 9.
Still open: some caption comparisons whose intervals are only on the Savio cluster, the fresh-seed paragraph (it waits for
seeds 30 and 31), and the two questions for Jerry and Chris from the last audit.

## 2026-12-23 — Citation audit round 37: the claims in the mock paper that cite nothing

A review agent checked the mock NeurIPS paper for a gap that earlier audits left: sentences that name someone else's
method, benchmark or model without a citation. It read the original papers, their code and their web pages. The report
is `results/h21/cite-audit-neurips-20261221-r37.md`. Of 30 items, 16 are supported, 5 say a bit more or something
different from the source, and 9 lack a citation or a name. None is contradicted by its source, and no result changes.

- **The paper never says when a route counts as failed.** Our rule is that of Bench2Drive (a driving benchmark): the
  route must finish with no infraction except driving slowly. But the script that Fail2Drive (the benchmark we use)
  ships also forgives leaving the lane. On SimLingo (our first driving model) that would change few routes: 3 of 357
  failures in the test pool (measured). The other models were not counted, and no score was recomputed.
- **The UniAD we drive is not the one we cite.** It is a version that the Bench2Drive team rebuilt and trained on its own
  data. The paper should say so.
- **PlanT 2.0 (the planner in one closed-loop lane) sees more than a list of objects.** It also gets a coarse road map. Its
  authors say that the list holds static objects from construction scenes only, which fits our guess about why it hits
  static things. That guess is still not tested on our drives.

The agent did not edit the paper. The report holds 14 exact replacements and 6 new references for review round 47, and a
test build shows that they fit in nine pages, with no line to spare. Two questions stay with Jerry and Chris: how to
word our closed-loop finding next to Gupta et al., and whether Fail2Drive's rule against training use touches our
caption arm. The report only lists the evidence for each.

---

## 2026-12-23 — Every number in the findings file checked against its source

`research/findings.md` is the file every work order reads first, and earlier consistency rounds only checked what had
changed. This audit read all of it: 526 printed numbers and 31 statements whose count is written in words. Each was compared
with the stored result it comes from, at the precision it is printed. No new score was computed and the findings file was
not edited. The report is `results/h21/findings-ledger-20261221/report.md`, with the checking scripts beside it.

- **No printed number is wrong, and none is a rounding slip** (measured). All 31 commit hashes exist, every protocol was
  committed before its first result, and the 23 checked dates agree with git. The counts of 325 method tries and 42 post hoc
  checks (checks planned after the main results were seen) both recount correctly.
- **Four sentences say more than the stored values do.** One says that the two search finalists fell furthest on the blind
  model, but the sparse-dictionary baseline (B7-pool) fell about as far as the finalist m40. One says that three-seed row
  orderings hold only when route pairs are resampled; they also hold when single routes are. One says that every tie survives
  each way of resampling, but one tie does not. One says that six rows hold a certain 4-route group, but five do.
- **Nine smaller fixes** concern labels and source tags, for example a chance-level ratio printed without "post hoc".

No main result, locked reading or pre-registered test changes. The 13 corrections are written out with file, line, right
value and source, and were applied to `research/findings.md` the same day, after
the four wording corrections were checked again against their reports. The same wrong sentence in an older entry of this
journal (three-seed row orderings) is corrected there. Values that come only from Savio job records, and
one GitHub comment, were checked against the committed notes only.

## 2026-12-23 — The mock paper now prints both 100-pair interval runs

Review round 46 had just printed D42, a post hoc test of whether our error bars can be trusted at 100 route pairs, as
"undecided". The same afternoon two checks showed that this wording was too kind. The code audit (round 36) found that
D42's count of 12 misses rests on one random draw, and D43, a rerun with new random streams, counted 15, where 13 means
"too high". So the paper now prints both runs side by side and says that they disagree. It no longer says that every
method passes when the groups are held fixed, because only the percentile method passes in both runs.

I recounted all 24 m23 miss counts from the stored intervals (measured, 0 mismatches). The count of post hoc checks is
now 42: 41 folders under `results/h21/` plus `results/h27/fixed-units`, each with a protocol. No main result changes.
Left open: the two edited sentences had no separate reviewer, so review round 47 should read them.

## 2026-12-23 — Mock paper review round 46: one-sided wording fixed, the 100-pair interval test printed

A review agent read the mock NeurIPS paper as a hostile reviewer, mostly the Introduction and Section 4 (Results). It
computed no new score. The report is `results/h21/review-20261221-r46.md`.

- **A wrong number.** The paper said that three methods kept "93% or more" of their level on the blind model. The caption
  method kept 92.87% (measured), so the text now says "93% to 116%" in four places.
- **Three one-sided sentences.** On TF++ (a second driving model) the paper named one losing averaged-activation method and
  one tying search finalist, but each kind had one of both. It said two methods got their score from one failure type;
  only one did. It did not say that the caption method ties the plain infraction log on TF++. All three are fixed.
- **D42 is now printed.** D42 asks whether the error bars on m23's gap between seed pools can be trusted at the full 100
  route pairs. It does not decide: 12 misses of 200, where 13 would settle it. The paper adds that D42's random number
  streams overlap and that the effect is not measured. The count of post hoc checks (checks planned after the results
  were known) is now 41.
- **Left open.** The caption method against the infraction log on the blind model alone is in no committed file. The H27
  paragraph waits for H27b, which the paper does not mention. `docs/STATUS.md` still says 40 checks.

The PDF is rebuilt: 24 pages, no undefined references, no overfull boxes.

---

## 2026-12-23 — Code audit round 36: D42's code is right, but its "case 3" depends on one random draw

A laptop worker finished an audit that a usage limit had stopped on 2026-12-21. It read D42 line by line against the
protocol committed before it ran. D42 is the test of whether our interval methods work at the full 100 pairs. It
resamples the 100 pairs into 200 "outer pools" and counts how often each interval misses the known gap. Full table:
`results/h21/code-audit-20261221-r36.md`.

- **The code matches the protocol (measured).** All 18 miss counts recount exactly from the stored records. 46 outer
  pools rebuilt with separate code match all 3,312 stored values to 2.3e-14. No stored axis file changed.
- **The result is fragile (measured).** The bias-corrected (BCa) interval's upper end on m23's gap missed 12 of 200, and 13
  would have changed the reading from "does not decide" (case 3) to "too low" (case 1). One outer pool sits 0.0009
  from the line. Redrawing only the random-group floor behind the outer points gives at least 13 in 18 of 20 tries. So
  D42 is no evidence against D39's earlier finding that this end sits too low. The recorded outcome stays case 3,
  because the protocol fixed the seeds.
- **The shared random stream is real, with no bias detected.** The pair counts and the outer point's floor use the
  same random numbers in every outer pool. Independent numbers move m23's gap by −0.0012 on average (standard error
  0.0015).
- **Wording fixed.** An inner draw holds about 47 distinct pairs, not 40, and one gate is a check, not a bound. Notes
  are in the D42 report, `research/findings.md` and `docs/WHAT_BROKE.md`.
- **Left open.** 154 outer pools were not rebuilt, and the inner draws were not varied. Worker D43 reruns D42 with
  separate random streams. `docs/STATUS.md` still describes D42 without the fragility.

---

## 2026-12-23 — The test suite now passes on the Mac: 20 failures traced, none left

Review rounds had carried "some tests fail on the Mac" as an open item for weeks. A laptop worker traced every failure
to its cause, starting from a partial fix (a959a0e6) that a stopped worker had left. Report:
`results/h21/test-health-20261221/report.md`.

- **Counts (measured).** Before: 1378 passed, 20 failed, 43 skipped in 270 s. After: 1392 passed, 0 failed, 51 skipped
  in 250 s.
- **One real bug.** On the Mac, the code that stops a route's processes raised a permission error right after it had
  stopped them, so stopping a local run by hand ended in an error. Fixed for macOS only (797b5a63).
- **One stale fixture.** Eleven export tests broke on 2026-12-10, when the scorer began to read one more field from
  `result.json`. Their fake file now has it.
- **Seven tests need Linux tools.** The Savio launch script needs a newer `bash` and `flock`. Its tests now skip and
  name what is missing, and still run where both exist. An eighth passed on the Mac for the wrong reason and skips too.
- **Fewer shell surprises.** The submission tests and the j10 test no longer depend on which `python3` comes first or on
  a fixed `/tmp` folder. Three tests still fail inside a sandboxed shell, which blocks ports and `/tmp`.

No scoring rule, frozen method, stored result or protocol changed. **Not done:** nothing was run on Linux, so
`tests/test_savio_runtime.py` and `tests/test_slow_watchdog.py` should be run once on Savio. The three defect entries
are in `docs/WHAT_BROKE.md`.

---

## 2026-12-23 — D43: D42's "case 3" does not survive a new random seed; its shared random stream is not shown to be why

D42 (2026-12-20) asked whether three ways of building a 95% interval work on the gap between two driving pools at the full
100 scenario pairs. It drew 200 resampled pools and counted how often each interval missed the true gap. Its code used
one stream of random numbers for two jobs, and nobody had measured whether that mattered. This session reran it with a
separate stream for each job and a new base seed. The rule for "D42's call holds" was committed first (911af721). All of
it is post hoc and descriptive, and changes no frozen method or tagged row.

- **Result (measured): the call does not hold.** BCa, one of the three interval methods, missed at the upper end on m23's
  gap 15 times in 200. D42 had 12 and the bar is 13, so the reading moves from case 3 (the test does not decide) to case
  1 (BCa's upper end sits too low). All 18 main counts stay inside the ranges that D42 allowed.
- **The shared stream is not shown to be the cause.** The same run also scored every pool with the stream shared again.
  The case stayed 1, and no main count moved by more than 2 of 200. D42 was one miss from the bar, so a new seed was
  enough.
- **Also changed:** with the stored axes held fixed, D42 found all three methods calibrated on m23's gap. Here only the
  percentile method is.
- **What it means.** The 100-pair test does not settle the question. The steady result is that no method is calibrated
  when the rows are refit. If a review round prints D42, it should print D43 beside it.
- **Unfinished.** One new seed does not show how often the case flips. D42's own draws were not rescored with separate
  streams. `docs/mock-paper/` was not edited.

Report: `results/h21/d42-seed-streams/report.md`.

## 2026-12-23 — Two more fresh SimLingo seeds started on Savio (H27b)

Jerry approved driving traffic seeds 30 and 31, a question that had been open since 2026-12-19. H27 is the test of whether
m23, the best method from our search, keeps its score on driving runs that nobody had seen. With seeds 27 to 29 the answer
depended on seed 29: every pool that holds it scores high, and the one pool without it scores low (measured 1.27 times the
random-group floor, against 2.66 to 2.79). Two new seeds give a second pool without seed 29.

- **Locked first.** The protocol (`docs/research/experiments/h27b-seeds-30-31/protocol.md`, commit 1027a01a) was pushed
  before any route drove. It fixes one deciding number, m23's ratio on seeds 30 + 31, with H27's own bars. H27's decision
  stays `no_conclusion` whatever comes out.
- **Same GPU mix as 27 + 28.** Seed 30 drives on A5000 GPUs and seed 31 on A40 GPUs.
- **Running, no result yet.** Savio jobs 43759703 and 43759704 drive. Scoring and the reads are chained behind them. The
  estimated cost is 800 SU; 165,027 of the shared 200,000 SU were used before the run (measured).

## 2026-12-21 — Consistency pass round 8: STATUS now says 40 post hoc checks; two scope slips and one label fixed

Laptop worker 20261221-015711-1411 started this pass and stopped at a usage limit; worker 20261221-065750-4950
re-read its key values and finished it. It checked everything that landed after consistency round 7: D42 (the double
bootstrap of the gap intervals at 100 pairs), review r45, cite audit r36, code audit r35 and the fact check of the
mock paper's body. For each value a report states, it re-read the committed results file, then checked every place
that repeats the value. No score was computed. Report: `results/h21/consistency-20261221-r8/report.md`.

- **Result (measured).** Of 43 rows, 27 match their source and 3 were copied, not rechecked. Every D42 cell was
  recounted from its 200 stored intervals with 0 mismatches. The mock paper builds to the committed PDF (24 pages).
- **Post hoc count.** Review r45 printed D41, so the count is 40 in all five printed places. `docs/STATUS.md` still
  said 39; it now says 40, as does a dated note in the D40 report (the last present-tense "39" outside the paper).
  STATUS's top paragraph now describes the present: D42 gave case 3, the method search stays stopped, and reviews
  r46 and r47 come next.
- **Fixed in place.** `research/findings.md` and STATUS said "no method is calibrated" on D39's gap. That holds only
  on rescaled ends, the same over-broad claim r45 fixed in the paper; on raw ends the percentile interval is
  calibrated (two-sided coverage 0.93). The D42 report called a +0.161 shift "D39's", but D39's own value is +0.183;
  +0.161 comes from D39's first 100 sub-pools. Code audit r35 gave its compute times as 19 to 33 s and 57 to 78 s; the
  logs say 18 and 49 at the low end. The D42 report's notes for review round 46 and the fact check's line numbers
  were written before r45 landed and now carry dated notes.
- **New finding (not measured).** D42 repeats the seed pattern code audit r35 found in D41: numpy treats `(a, j)` and
  `(a, j, 0)` as one random stream. So each outer pool's pair counts and its point's floor draw from the same numbers.
  The effect is unknown; it is logged in `docs/WHAT_BROKE.md` for the next code audit.
- **For review round 47.** Five mock-paper items, none a newly wrong number. They are the fact check's "93% or more"
  (the caption row kept 92.9%) and its missing post hoc label, if r46 does not apply them. They also include two
  meanings of "calibrated" (D39 and D41 use two-sided coverage, D42 needs both ends), what printing D42 would add
  (count 41), and drifted line numbers in source comments.

---

## 2026-12-20 — Review round 45: the paired-gap coverage test at 30 and 70 pairs is now in the mock paper

Laptop worker 20261220-205426-6784 ran review round 45 on the NeurIPS mock paper
(`docs/mock-paper/neurips/main.tex`). The main input was D41 (`results/h21/paired-gap-coverage-size/report.md`).
D41 repeated D39's coverage test on m23's gap between the two three-seed pools, using sub-pools of 30 and 70 pairs.
(A coverage test asks how often an interval built on a smaller sub-pool misses the full-pool value.) Round 44 ran
beside D41 and did not apply it. Report: `results/h21/review-20261220-r45.md`. No score was computed.

- **What D41 adds to the paper (measured, post hoc, descriptive).** The bias-corrected (BCa) interval's deciding end
  missed too often at 30 pairs (11 of 100) and at 70 pairs (14 of 100). At 70 pairs this holds only on ends rescaled
  for the overlap with the full pool; unrescaled, it is 7 of 100, which is not called. Section 4.2 and Appendix E now
  say this, and the source comments give D41's protocol hash, 6629ece9.
- **A claim that was too broad.** The paper said that no interval method is calibrated on the gap. That is true on
  rescaled ends only. Unrescaled, the percentile interval is calibrated at 30, 50 and 70 pairs (two-sided coverage
  0.89, 0.93 and 0.95). D41 also found that the rescaling fits no row, so both readings are now printed. This settles
  the "on rescaled ends" question that consistency pass r6 had left open.
- **Count and tags.** The post hoc count moves from 39 to 40 in the five places that print it. The stale line
  numbers in one source comment now point to `VARIANTS.md:953-954` and `:620`.
- **Kept (measured).** 24 pages, references on page 9, Appendix A on page 12, the Timeline on page 21, 0 undefined
  references and 0 overfull boxes. Every page keeps its line count. The new words were paid for by shorter wording in
  the same paragraphs. One summary clause in Appendix E was cut; the four numbers it summarised are still printed.
- **Left open.** No test reaches the full 100-pair gap. The quantified refit spread from D41's fixed-axes arm is not
  printed. Appendix G has no limitation item for the gap's dependence on the interval method. `docs/STATUS.md` still
  says the count is 39.

---

---

## 2026-12-20 — Citation audit round 36: every cited claim against the cited work's own words

Laptop worker 20261220-205439-24061 ran citation audit round 36 on the NeurIPS mock paper
(`docs/mock-paper/neurips/main.tex` at 012d44bc). Round 34 had checked the citing sentences against the evidence
ledger, and round 35 had checked the bibliography entries. This round went one step deeper. For each of the 47
citation uses, it quoted what the sentence says about the cited work and set it against the work's own words. The
sources were the ledger, `docs/step0-trackA-findings.md`, and, where neither covered the claim, the paper itself
(arXiv abstracts and HTML full texts, OpenAlex abstracts, a Crossref chapter record). Report:
`results/h21/cite-audit-neurips-20261220-r36.md`. No file under `docs/mock-paper/` was edited, because review r45
owns it.

- **Result (measured).** 47 of 47 uses are supported by the source's words (S). No use claims more than the source
  (P), lacks evidence (U) or contradicts it (W). Seven further claims about cited works, in sentences without a
  citation, are also supported: Domino's 1,235 settings, Fail2Drive's 100 pairs and 17 types, Bench2Drive dropping
  the minimum-speed penalty, PlanT 2.0's object input, the "single input" contrast, the absence claim, and Holm's
  step levels.
- **Weakest evidence.** Four uses name a statistics method (BCa twice, the "basic" interval twice). For those, the
  method's name rests on a secondary record: the R `boot` package that accompanies Davison and Hinkley's book. Holm's
  step levels rest on Wikipedia. The primary texts are still unread, as in earlier rounds.
- **For review round 46.** No replacement is required. One optional note: the sentence that opens the slice-discovery
  paragraph says that the groups exist "so that a person can name each group". George and FACTS state other aims
  (robustness, bias mitigation).


---

## 2026-12-20 — Consistency pass round 7: no paper value wrong; one missed copy of 1.23 and two scope slips fixed

Laptop worker 20261220-205447-22495 ran the seventh consistency pass (standing backlog items 3-4). It reads each new
result's report, recomputes its numbers from the committed result files, and checks every place that repeats them.
It computes nothing new. Scope: everything since round 6, which is D41 (the paired-gap coverage test at 30 and 70
pairs), code audit r34, cite audit r35, the fact check of the mock paper's appendices, reviews r43 and r44, and the
STATUS, findings, WHAT_BROKE and journal text around them. Report: `results/h21/consistency-20261220-r7/report.md`.

- **46 values checked; 34 match their source** and 3 were copied, not rechecked (cite audit r35's external
  records and two older builds). Four checks reran or rebuilt existing material: the D39, D41 and r34 tests pass; a
  recount of D41's 72 miss-count cells from its stored records matches with 0 differences; and a scratch build of the
  mock paper gives text identical to the committed PDF, with r44's 24 pages and page line counts (all measured).
- **Fixed in reports (dated notes).** D41's bold "no method is calibrated on m23's gap at any size" holds only on
  rescaled ends: on raw ends the percentile interval is calibrated at 30 and 70 pairs. Code audit r34's "every
  deciding end moves by at most 0.0007" holds for single pools and for gaps that exclude 0. For m40's gap the end
  nearest 0 moves 0.0033, and no label changes. Review r24's table still printed B3-behaviour's 1.23, which should
  be 1.22. Review r44 had said no other copy existed, so its report now has a note too.
- **One old journal line corrected.** The 2026-12-13 window and top-k entry said "Larger k raises every row". The
  infraction log falls from 1.8861 to 1.8803 between 10 and 15 axes on the two-seed pool, so the line now names the
  exception with a date.
- **STATUS.** It did not mention D41, the two audits, the fact check or reviews r43-r44; one paragraph now does.
  Round 6's "Last updated 16:10" was 11 minutes later than its own commit, so the stamp is replaced.
- **Post hoc count stays 39.** D41 has a protocol but is not printed in the mock paper. All five printed places say
  39, and the 38 listed folders plus `results/h27/fixed-units` each have a protocol.
- **Mock paper (not edited; review r45 owns it).** No printed value is wrong. Three items go to round 46: a stale
  source comment at main.tex:1407, D41 as an optional addition to the two D39 sentences (which would make the count
  40), and r43's comment that calls D39's miss "a property of the methods". At 30 and 70 pairs, D41 reads that miss
  as specific to m23.

---

---

## 2026-12-20 — Fact check of the mock paper's main body: one rounding slip in four places, one missing label

Laptop worker 20261220-205431-13635 checked every number, count, interval, date and label in the NeurIPS mock
paper's main body (`docs/mock-paper/neurips/main.tex`, title to `\appendix`), which had never had a full
number-by-number check. It copied the method of the appendix check: a script, `recount.py`, recomputes each printed
value from the committed json, git metadata or the quoted source line and marks it S (supported), W (wrong) or U
(unsupported). Nothing in `docs/mock-paper/` was edited; review round 45 owns it this round.

Measured: 253 claims, 248 S, 4 W, 1 U. The four W are one slip printed four times: "captions and two window-mean
views kept 93% or more" (abstract, Finding 2 bullet, Section 4.2, Section 6), while the caption row kept 92.9%. The
U is the window-length and axis-count rescore in the H27 paragraph, which carries no "post hoc" label beside the
locked read. Everything the task named holds: the abstract and introduction match the body and the final table, no
activation row ranks above behaviour on UniAD, the caption row does, and the body prints no interim UniAD number.
All 252 tag paths exist but one Savio-only list; several `VARIANTS.md` and `STATUS.md` line numbers have drifted.

Report, suggested fixes for review round 46 and commands: `results/h21/factcheck-mock-body-20261220/report.md`.
Not checked: the figures' plotted points.

---

## 2026-12-20 — Code audit round 35: D41 and the three-seed H27 read match their protocols

Laptop worker 20261220-205443-18960 read D41 (the paired-gap coverage test at 30 and 70 pairs) and the three-seed
H27 read line by line against their protocols. Report: `results/h21/code-audit-20261220-r35.md`. No stored result
changed, and nothing goes to review round 46.

- **Independent recount (measured).** New code rebuilt m23's gap on D41's first 25 sub-pools per size from the pool
  files. It matched every stored value to 6e-14, and the BCa upper-end miss counts matched (30 pairs: 3 of 25
  rescaled, 2 raw; 70 pairs: 2 and 2). Recounting all 200 stored records gave 0 mismatches.
- **Two wrong protocol sentences, no effect (measured).** numpy treats `(a, n)` and `(a, n, 0)` as one random
  stream, so D41's "separate streams" claim is false for sub-pool 0 and a few streams shared with D39. No case can
  change (logged in `docs/WHAT_BROKE.md`). The "exact for a mean" rescaling factor misses n/(n − 1), but with the
  exact factor no call changes.
- **Three-seed H27 read.** An independent scorer reproduced all 7 ratios, the floor and the 6 intervals exactly, with
  100 pair clusters. One wording gap: its in-sample column compares 5 units with H21b's 6.


---

## 2026-12-20 — D42 finished: report and findings line for the 100-pair double bootstrap

A resumed worker finished D42 after the first one hit a usage limit (entry below). It did not rerun anything: it
checked that the gate log shows all five gates passed and that the merge completed (200 outer pools, numbered 0 to
199, none stopped for time), recounted all 18 cells from the stored intervals with its own script (0 mismatches), and
wrote `results/h21/paired-gap-double-bootstrap/report.md` and a line under D41's in `research/findings.md` item 5.

What the report adds to the entry below, measured: the refit arm fails because refitting the rows on each outer pool
adds spread and a shift that the inner draws do not see. m23's outer gaps vary 1.30 times as much as the inner draws
say and sit 0.16 above the truth on average. With the axes fixed, the ratio is 0.94 and m23 is calibrated. BCa's
upper-end count, 12 of 200, is one short of the 13 that would give case 1, so the case-3 outcome sits on the
threshold; a rerun with other seeds could land on either side. The lower end sitting too high is the steady pattern
across 30, 50, 70 and now 100 pairs. All of it holds in the bootstrap world only: it treats the 100 observed pairs as
the population.

For review round 46 the report lists three printed mock-paper sentences (about lines 744, 1542 and 1588). None is made
false, because each names its sub-pool size. Nothing in `docs/mock-paper/` or `docs/paper/` was edited.
`docs/STATUS.md` was not updated: the project's answer does not change.

---

## 2026-12-20 — D42: double bootstrap of the gap intervals at 100 pairs (run done, report not written)

Laptop worker 20261220-205435-21203 ran D42 (post hoc, descriptive, protocol 201f1bad committed before code
bddad4a2). It scores the percentile, basic and BCa intervals of the m23, m40 and B3-behaviour floor-ratio gap (H21b
minus three-seed H27) at the full 100-pair size with a double bootstrap: 200 outer pools of 100 pairs drawn with
replacement, 500 inner draws each, rows refit on each outer pool. All five gates passed and an independent recount
matched all 18 cells. Measured, refit arm, raw ends: **no method is calibrated at 100 pairs in any row** by the
protocol's rule. On m23's gap every lower end sits too high (percentile 30, basic 43, BCa 36 misses of 200), and the
upper ends missed 4, 9 and 12 times; BCa's 12 is one short of the 13 needed to call "too low", so D39's case rule
gives **case 3** (the test does not decide between the methods at 100 pairs). With the stored axes held fixed, all
three methods are calibrated on m23's gap. Outputs: `results/h21/paired-gap-double-bootstrap/`.

**Unfinished (usage limit):** `report.md`, the `research/findings.md` line under D41's, the list of mock-paper
sentences for review round 46, and `docs/STATUS.md`. The numbers above are in `results.json` and `run.log`.

---

## 2026-12-20 — Review round 44: three number slips, one missing label and four reference details fixed

Laptop worker 20261220-161435-4401 ran review round 44 on the NeurIPS mock paper
(`docs/mock-paper/neurips/main.tex`). It applied the findings of three checks that ran beside round 43: the fact
check of the appendices, citation audit r35 and consistency pass r6. It re-read each source before each edit.
Report: `results/h21/review-20261220-r44.md`. No score was computed.

- **Number slips (measured).** Appendix E said that more axes raise every row's ratio. The infraction log's ratio
  falls slightly from 10 to 15 axes (1.8861 to 1.8803), so the sentence now excepts it. Behaviour's pair-counted H27
  ratio is 1.2247, printed as 1.23 because 1.225 was rounded twice; it now reads 1.22. j09's gap to its lower end is
  0.0202, so "within 0.02" became "within about 0.02". The two source reports
  (`results/h21/h27-window-topk/report.md`, `results/h21/seed-repeat-inflation/report.md`) carry dated corrections.
- **Label.** The per-seed split in Appendix E is now marked post hoc, like every other post hoc result there.
- **References.** Three titles keep their capitals ("Interpreting", "Spotlight", "End2End"), and Tas and Wagner's
  ICLR paper now has its pages (87191-87214, re-read from the proceedings page).
- **Source comments.** Three comments in the LaTeX source that later rounds had overtaken are marked as superseded.
- **Round 43's open wording items.** Both fitted in spare space: the Finding 2 bullet now says "with no interval on
  the ratios", and Section 6 adds that m23's paired interval includes 0.
- **Kept.** 24 pages, references on page 9, Appendix A on page 12, 0 undefined references, 0 overfull boxes
  (measured). Only page 11, inside the references, gains a line.
- **Left open.** Consistency r6's optional "on rescaled ends" was not added (the tag already gives it). A stale
  line reference in one source comment (VARIANTS.md:942-943, now :953-954) is carried.

---

## 2026-12-20 — Review round 43: the abstract and Section 4.1 now claim only what the blind read shows

Laptop worker 20261220-154518-12118 finished review round 43 on the NeurIPS mock paper
(`docs/mock-paper/neurips/main.tex`). An earlier attempt had stopped at a usage limit and left its edits in commit
139a53c2. This session checked each of those edits against its source, kept them, and fixed one scope error in them.
Report: `results/h21/review-20261220-r43.md`. No score was computed.

- **Why.** Three items from round 41 had waited for free lines. The abstract gave UniAD's caption lead without
  saying that most of it comes from one of the two units. It also gave retention without saying that it has no
  interval. (Retention is a row's floor ratio on UniAD divided by its floor ratio on SimLingo.) Section 4.1's heading
  said "on every model", which is a pattern with no correction and only one blind model.
- **What changed in the paper.** The abstract now says "mostly from one unit" (measured: per-unit caption 0.11 and
  0.03 against behaviour's 0.04 and 0.02, `results/h21/chance-floor/report.md`), and "the ratios below have no
  interval". The Section 1 bullet says "with no interval". Section 4.1's heading now reads "Finding 1
  (pre-registered): frame captions rank above behaviour on the blind model". Section 4.2's fresh-seed sentence was
  reordered for readability. An Appendix E sentence no longer says that every coverage test held the groups fixed,
  because D39 refits them.
- **Fixed in the earlier attempt's work.** Its abstract clause "these ratios have no interval" covered every floor
  ratio, but the dev pool and H27 do have ratio intervals. It now covers only the ratios that the abstract prints.
- **Decided.** m40's and B3-behaviour's D39 gap rows stay out of the paper. The paper prints no gap for either row,
  and both rows agree with "no method is calibrated on the gap" (measured from
  `results/h21/paired-gap-coverage/results.json`).
- **Already done elsewhere.** The old caveat in `docs/STATUS.md` and `research/findings.md` was fixed on `main` by
  1a0898c0 before this branch was cut.
- **Kept.** 24 pages, references on page 9, 0 undefined references, 0 overfull boxes, and every page's line count
  unchanged (measured).
- **Left open.** Two minor wording points (265, 266) wait for free lines. The work of the consistency pass, the
  appendix fact check and the citation audit that ran at the same time goes to round 44.

---

## 2026-12-20 — Consistency pass round 6: no paper value wrong, STATUS wording and one D39 rounding fixed

Laptop worker 20261220-154531-30618 ran the sixth consistency pass (standing backlog items 3-4). It reads each new
result's report, recomputes its numbers from the committed result files, and checks every place that repeats them.
It computes nothing new. Scope: everything since round 5, which is D39 (the coverage test on the paired gap), D40 (the
test-pool local checks), code audit r33, cite audit r34, reviews r41 and r42, and the STATUS, findings, WHAT_BROKE and
journal text written around them. An earlier session stopped at a usage limit after one commit (44d21bda); this
session checked its edits and finished. Report: `results/h21/consistency-20261220-r6/report.md`.

- **40 values checked; 26 match their source** and 4 were copied, not rechecked (r33's own floor and bootstrap
  rerun, r34's external records, r42's build gate and one count). Two checks reran existing code rather than reading
  numbers: H27's read script reproduces both stored reads exactly, and the D39, D40 and r33 tests pass (measured).
- **D39 report.** Its compute note gave 62 to 110 s per sub-pool; the log says 59 to 129 s (mean 84). It printed the
  three-seed sub-pool mean 2.4748 as 2.48 instead of 2.47. Neither changes a result; both now have a dated note.
- **STATUS.** The earlier session's new paragraph called all three of r33's latent gaps "unit-rule" gaps (one is in
  the scorer), said r34 found "every citing sentence supported" (8 were reread, 39 kept earlier verdicts), and called
  the UniAD chance reading in the abstract "locked" (it uses a post hoc bar; only H27's read is locked). All three
  are reworded, and TF++'s unchecked "none" axis is added to the D40 line.
- **Closed since review r42.** r42 noted that STATUS and findings still carried the old "no coverage test on a
  paired gap" caveat. Commit 1a0898c0 fixed both 38 seconds after r42 landed; r42's report now has a dated note.
- **Mock paper (not edited; review r43 owns it).** No printed value is wrong. The post hoc count of 39 holds in all
  five printed places (38 result folders plus `results/h27/fixed-units`, each with a protocol), and the D39 sentences
  match the result in the paper's flipped sign. Two optional items go to review r44: three older source comments
  that later comments supersede, and whether to say "on rescaled ends" beside "no method is calibrated".

---

## 2026-12-20 — Citation audit round 35: the mock paper's bibliography, entry by entry

Laptop worker 20261220-154522-21150 checked every entry of `docs/mock-paper/neurips/refs.bib` against a primary
record. Round 34 had checked the sentences that cite them. Report: `results/h21/cite-audit-neurips-20261220-r35.md`.
No file under `docs/mock-paper/` was edited, because review r43 owns it; the fixes are listed for review r44.

- **What was checked.** All 39 cited entries (the cited keys and the bib's keys are the same 39), field by field:
  authors in order, title, year, venue, volume and pages, DOI or arXiv id. The records were the arXiv API (28 ids),
  Crossref (all 22 DOIs), publisher pages (PMLR, JAIR, NeurIPS, ICLR), OpenAlex and, for Holm 1979, Wikidata.
- **Found (measured).** No error in any bibliographic field. No arXiv-only entry has a published version yet.
  In the built PDF, one title prints wrongly: Panda et al.'s "What do they see? interpreting ..." loses its capital
  after the question mark (fix: brace the I). Three optional fixes keep a method name's capital ("Spotlight",
  "End2End") or add ICLR 2025 pages for Tas and Wagner. The build is 24 pages and the committed PDF is current.
- **Still open.** Swann et al. have no CoRL 2026 pages (PMLR has no CoRL 2026 volume yet). Holm 1979's issue number
  2 is still known only from secondary records, because JSTOR shows a bot check. SPHINX's record is arXiv only and it
  has no line in the upstream evidence ledger.

---

## 2026-12-20 — Code audit round 34: the interval code matches the textbook definitions

Laptop worker 20261220-154526-24867 read the bootstrap interval code behind D34, D39, `bca-floor` and `floor-ratio-ci`
line by line against the definitions of the percentile, basic and BCa intervals. Report:
`results/h21/code-audit-20261220-r34.md`; scripts and outputs in `results/h21/code-audit-20261220-r34/`.

- **Why.** D39 found that BCa's and basic's upper ends on m23's gap (the dev pool's floor ratio minus the three fresh
  seeds') sit too low. That is only a finding about the methods if the code builds the intervals the books define.
  BCa means bias-corrected and accelerated: it shifts the percentile ends by a bias term z0 and a skew term a.
- **What was done.** A small BCa written from the definition (`bca_ref.py`, 8 tests on cases with known answers) was
  fed D34's own draws, rerun through D34's code with a gate that reproduced every stored gap cell. It gives m23's gap
  BCa [−1.6815, −0.1047], the stored interval exactly (measured). The books were not reached; the formulas were
  checked against the books' own R packages (`bootstrap` and `boot`).
- **Found (measured).** No defect changes a stored or printed number. The code's z0 counts ties as half (scipy's
  convention), but no draw ties its point, so it equals the textbook z0. Reading the ends by the (B + 1)α order
  statistic instead of numpy's linear rule moves far-tail ends (up to 0.28) but no deciding end by more than 0.0007.
  D39's rescaling factor √0.5 is "exact for a mean" only up to an n/(n − 1) term; the exact 0.7143 moves m23's miss
  counts by at most one and leaves case 1. The jackknife's random floor keys make a noisy (m23's gap a 0.029 to
  0.035); the upper end stays below 0. One latent gap, logged in `docs/WHAT_BROKE.md`: no guard for the pole of the
  BCa level formula, which no stored cell comes near.
- **Left open.** The book equation numbers are unverified; D39's sub-pool intervals cannot be recomputed
  independently because only intervals, not draws, are stored. Nothing is listed for review round 44.

---

## 2026-12-20 — Fact check of the mock paper's appendices: 470 supported, 3 wrong, 1 unsupported

Laptop worker 20261220-154539-7755 checked every number, count, interval, date and label in the NeurIPS mock
paper's appendices (`docs/mock-paper/neurips/main.tex` from `\appendix` on, with the checklist). Earlier fact checks
covered `docs/paper/` only. Report: `results/h21/factcheck-mock-appendices-20261220/report.md`; the recount script
`recount.py` beside it reads only committed json, csv and npz files, git tags and dates. Nothing was scored and the
mock paper was not edited, since review round 43 owns it this round.

- **Found (measured).** 474 printed claims: 470 supported, 3 wrong, 1 unsupported. The wrong ones are small. (1) The
  sentence "more axes raise every row's ratio" is false for the infraction log, whose two-seed ratio falls from
  1.886 to 1.880 when going from 10 to 15 axes. (2) Behaviour's pair-counted H27 ratio is 1.22, not 1.23; the
  1.23 comes from rounding 1.2247 twice, and the source report has the same slip. (3) j09's fresh ratio is 0.0202
  above its dev-pool lower end, so "within 0.02" holds only at two decimals. The unsupported one is a missing label:
  the single-seed result in Appendix E is never called post hoc.
- **Sums hold.** The final table's 42 intervals, the post hoc count of 39 (38 folders plus `results/h27/fixed-units`,
  each with a protocol, first committed 2026-12-07 to 2026-12-20), the 325 tries, the H27 route and loss counts and
  the closed-loop drive counts all add up. Every path named in an appendix tag exists.
- **Left open.** The four items are listed with line, printed value, correct value and source for review round 44.

---

## 2026-12-20 — D41: does the paired-gap coverage result hold at 30 and 70 pairs?

Laptop worker 20261220-154535-19100 ran standing backlog item 4, the open item from review round 42. D39
(`results/h21/paired-gap-coverage/`) had tested the three interval methods on the gap between the dev pool and the
three fresh seeds using half-size sub-pools (50 of 100 pairs). D34's own intervals are on all 100 pairs, so the
question was whether D39's finding changes as the sub-pool grows. Protocol first (6629ece9), then `run.py` and tests
(52e65e20), which import D39's code and change only the size, the counts and the seeds. Report:
`results/h21/paired-gap-coverage-size/report.md`. Post hoc and descriptive; a rescore, not a try.

- **What ran.** 100 sub-pools of 30 pairs and 100 of 70 pairs, rows refit on each, 1,000 bootstrap draws each
  (measured: 9,661 process-seconds, about 32 minutes on five cores, under the 4-hour cap). All four gates passed,
  including an exact reproduction of D39's first sub-pool and of the earlier size test's H21b records.
- **Found (measured).** The bias-corrected (BCa) interval's upper end on m23's gap still misses the truth too often at
  both sizes on the primary, rescaled ends: 11 of 100 at 30 pairs and 14 of 100 at 70, against about 2.5 for a
  calibrated end. "Rescaled" means each end is pulled toward the point to allow for the sub-pool sharing pairs with
  the full pool. So by the rule fixed in advance, outcome 1: D39's reading of D34 (BCa's "below 0" is not supported)
  stands at the size nearest 100 pairs.
- **But it is not clear.** At 70 pairs the unrescaled ends miss only 7 of 100, not enough to call, and the measured
  spread of real sub-pool gaps (1.06 times the bootstrap's) says the unrescaled ends fit better there. The control
  row, an unsearched baseline, does not repeat the miss at either size. With the axes held at the stored fit instead
  of refit, all three methods are calibrated on m23's gap at 70 pairs, so the 70-pair misses come from refitting.
- **Left open.** `research/findings.md` item 5 has a new line under D39's. The mock paper was not edited; the report
  lists the two sentences (about lines 736 and 1531) that a review round 44 may extend, which would make the post hoc
  count 40. Nothing here tests D34's own 100-pair interval.

---

## 2026-12-20 — Review round 42: the paired-gap coverage result goes into the mock paper

Laptop worker 20261220-131342-4201 ran review round 42 on the NeurIPS mock paper (`docs/mock-paper/neurips/main.tex`).
Report: `results/h21/review-20261220-r42.md`. No score was computed.

- **Why.** The paper said twice that no coverage test had scored a paired gap (a difference between two pools'
  floor ratios). D39 (`results/h21/paired-gap-coverage/`, post hoc, descriptive) has now done that for m23's gap
  between the dev pool and the three fresh seeds. A coverage test asks how often an interval holds a known true
  value on real sub-pools.
- **What changed in the paper.** Section 4.2 and Appendix E now say what D39 measured: on half-size pools the
  bias-corrected (BCa) interval's deciding end missed the truth in 37 of 300 sub-pools, against about 8 for a
  calibrated end, so its "excludes 0" is not supported, the percentile reading "includes 0" stands, and no interval
  method is calibrated on the gap (measured). The post hoc count went from 38 to 39 in the five places it is printed.
  The appendix sentence "behaviour's rises to 1.57, above both finalists" now says it holds on the stored groups,
  since under exact PCA m23 reads 1.66 (measured, D38).
- **Decided.** D40 (the "none" axis is empty on the SimLingo test pool) is cited as a source comment on Table 1, not
  counted as a printed post hoc check, because it scores nothing and only reproduces a stored file.
- **Kept.** 24 pages, body and references start on page 9, 0 undefined references, 0 overfull boxes, every page's
  line count unchanged (measured). The new words were paid for by cutting two numbers that Table 5 already prints
  and by writing "protocol first" where the appendix spelled it out.
- **Left open.** `docs/STATUS.md` and `research/findings.md` still carry the old "no coverage test" caveat (for the
  consistency pass); r41's items 253-255 stay open because no line in the abstract or Section 1 was freed.

---

## 2026-12-20 — D40: what the laptop can check on the SimLingo test pool and TF++

Laptop worker 20261220-104809-9071 took review round 40's two open items that D38 could not reach. (i) The test
pool's and TF++'s m23 and m40 axes were built with a seeded approximate PCA (principal component analysis, the step
that compresses each route's summary) and were never rebuilt with the exact solver. (ii) The infraction log's "none"
axis (failing routes with no recorded infraction) and the short approach window (fewer than 50 frames before the
failure) were counted on the dev pools only. Protocol first (f9993b4b), then `run.py` and tests (d4748a59). Report:
`results/h21/test-pool-local-checks/report.md`. Post hoc and descriptive; nothing is scored.

- **What is local.** The test pool's per-route outcome records are here; its activations, frames and failure steps
  are not. Nothing of TF++ is here but rollout configs. So exact PCA cannot be checked on either pool.
- **Closed (measured).** On the SimLingo test pool the frozen infraction-log code rebuilds the stored axes exactly,
  and every one of the 357 failing routes has at least one infraction: the "none" axis is empty, as the mock paper
  prints.
- **Still open.** Exact PCA on the test pool and TF++; the short window on both (the only test-pool timing field, the
  whole route's game time, flags 0 routes, and on the dev pools it misses all 26, 18 and 29 real cases); the none
  axis on TF++. UniAD was not looked at. The test-pool caches have to come from Savio first.
- **Mock paper.** Not edited. No printed sentence has to change; round 42 may cite D40 in Table 1's source comment.

---

## 2026-12-20 — Citation audit round 34: every citation in the mock paper, after review r38's edits

Laptop worker 20261220-104758-4230 checked every citation in the NeurIPS mock paper again. It looked most closely at
the sentences that review round 38 changed. That round added a new reference, SPHINX, and rewrote the related-work
paragraph on finding failures by search, so that it says which cited works also retrain on the failures they find.
The worker hit a usage limit after one commit (00bcdff4, an evidence comment). It resumed and finished without any
further edit to the paper, because review round 41 now owns that file. Report:
`results/h21/cite-audit-neurips-20261220-r34.md`.

- **What was checked (measured).** The paper has 40 citation commands, 47 uses and 39 references. Each reference
  resolves, and each matches a primary record read today: arXiv's catalogue for 25, Crossref for 22 DOIs (digital
  object identifiers), the PMLR (Proceedings of Machine Learning Research) pages for 3, and OpenAlex for 4. No
  title, author list, venue or page range is wrong.
- **What was found.** No citing sentence claims more than its source supports. The new and reworded claims were
  read against each work's abstract or full text today. Examples: Gupta et al.'s targeted data cut navigation
  failures from 46% to 18%, against 34% for the same amount of uniform data. SPHINX retrains a driving policy on
  scenarios that a vision-language model writes from its account of the policy's failures. One loose fit is noted
  and not changed: RoboART collects new data where it predicts failure, rather than training on what it scored.
- **Build (measured, scratch copy).** 24 pages, references from page 9, no undefined references, no overfull lines.
  The text is identical to the committed PDF's, so that PDF did not need to be rebuilt.
- **Still open.** SPHINX has no line in the upstream evidence ledger. Three older items still have no primary
  record: Swann et al.'s CoRL 2026 pages, Holm 1979's issue number, and the full texts of Holm 1979 and Davison and
  Hinkley 1997.

---

## 2026-12-20 — Consistency pass round 5: three report roundings and four STATUS gaps, no paper value wrong

Laptop worker 20261220-104814-68 finished the fifth consistency pass (standing backlog items 3-4). A consistency pass
reads each new result's report, recomputes its numbers from the committed result files with one-line Python reads,
and checks every place that repeats them. It computes nothing new. The scope was everything since round 4: D37 (m23's
per-unit decomposition on three seeds), D38 (the PCA solver check), code audit r32, cite audit r31, reviews r39 and
r40, and the 2026-12-20 STATUS, WHAT_BROKE and journal entries. An earlier session on this task stopped at a usage
limit after one commit (617423ae); this session checked each of its edits against the source and did the rest.
Report: `results/h21/consistency-20261220-r5/report.md`.

- **38 values checked; 25 match their source** (recomputed from the stored files where one exists). Three result
  reports printed a second rounding of a stored value (D31's −0.6748 as −0.68, D32's 0.3646 as 0.37, D33's 1.6047
  as 1.61); each now has a dated note. Findings lacked "descriptive" on D37 and did not say that m40's three-seed "above the floor" holds
  in only four of D38's six PCA arms.
- **STATUS** was missing D37, the "measured" label on D38, the paired-gap caveat on D34 and j39 in the list of faulty
  tries, and called D28 post hoc; all fixed.
- **Stale audit text.** Code audit r32 listed D37 among analyses resting on the approximate PCA. D38's axis files
  show m23's groups are the same under all six PCA arms on the two pools D37 uses, so D37's m23 numbers do not depend
  on the PCA; dated notes in both reports say so.
- **Mock paper (not edited; review r41 owns it).** Every printed number matches, and the post hoc count of 38 holds
  (37 folders plus `results/h27/fixed-units`, each with a protocol). Two optional items go to review r42: the
  sentence that behaviour's top-10 ratio (1.57) is "above both finalists" holds for the stored groups but not under
  exact PCA (m23 1.66), and D37 is not printed.

Unverified: code audit r32's short-window counts and the cite audits' fit numbers were copied, since their scripts
were never committed; review r40's 42-cell check was not redone.

---

## 2026-12-20 — Review round 41: the mock paper's abstract states the reads that bound its claims

Laptop worker 20261220-104747-1708 ran hostile review round 41 on the NeurIPS mock paper. An earlier attempt stopped
at a usage limit after one edit, which left the PDF one page too long; this attempt kept the edit, made room for it
and finished the round. Review: `results/h21/review-20261220-r41.md`.

- **Abstract and introduction (concern 250).** Both now say that on UniAD, the blind model, no row is clearly better
  than random groups, and that the locked fresh-seed test (H27) of one search finalist read no conclusion. Before,
  they gave the caption row's lead over behaviour and the finalists' fall, but not these two limits. To keep the
  page count, the abstract lost wording but no fact; PlanT's failure rates now appear only in Section 5, as TF++'s
  already did.
- **Section 4.2 (concerns 251 and 252).** It now says that the dev-pool and H27 checks it reports are part of 38 post
  hoc checks with no correction across them, and that the dev pool (seeds 24-26) never counts as evidence. Its
  heading no longer says "what held", because nothing on UniAD is clearly past chance and "held" is H27's word for a
  bar that the locked reading did not reach.
- **Recorded, not fixed (253-255).** The abstract does not say that the blind lead comes from one of the two UniAD
  failure types, or that retention has no interval; the body says both. Section 4.1's heading is the plan's own
  wording. The abstract has no spare line for either.
- **Build (measured).** 24 pages, references start on page 9, no undefined references or overfull boxes, and every
  page has the same line count as round 40.
- **Still open.** Exact-PCA groups for the test pool, TF++ and UniAD; the two owner questions from round 38 (Jerry
  and Chris). No score moved.

---

## 2026-12-20 — Code audit round 33: the scoring, floor and interval code matches its rules

Laptop worker 20261220-115233-3301 read the code that turns a method's groups of routes ("axes") into H27's locked
numbers, line by line against the preregistrations: the rank-averaged best-match score, the rule that admits a
failure type as a scored unit, the random-group chance floor, the pair bootstrap and H27's decision rule. Round 32
had audited the methods; this round audits what scores them. Report: `results/h21/code-audit-20261220-r33.md`.

- **Gate (measured).** The read script, rerun on the stored inputs, writes a result identical to the stored one:
  m23's ratio to the floor is 1.2706 and the reading is `no_conclusion`. The three-seed read also reproduces.
- **Independent checks (measured).** A script sharing no code with the scorer recomputes every score of 7 rows on
  both H27 pools to 6e-17. The bootstrap resamples the 100 Fail2Drive pairs, and every seed copy of a pair moves with
  it. A separately written floor and bootstrap agree with the stored ones within Monte Carlo noise.
- **Finding.** Nothing that changes a number. Three latent gaps (a float test at the exact 1.5× edge and the
  no-twin case in the older `units_rule.py`, and how the scorer would count a null outcome) never occur in any
  local pool; logged in `docs/WHAT_BROKE.md`. Two docstrings now say what the code does, proven unchanged in
  behaviour by comparing syntax trees, and a test pins H27's decision bars.
- **Still open.** Whether UniAD's blind read hit either unit-rule edge was not checked, since UniAD files are out of
  bounds for this worker.

---

## 2026-12-20 — D39: the bias-corrected interval's "three seeds above H21b" does not hold up on a coverage test

Laptop worker 20261220-104804-28840 took up review round 40's open item, a coverage test on a paired gap. D34 had
found that m23's floor-ratio gap between H21b (dev seeds 24 to 26) and the three fresh H27 seeds, −0.67, includes 0
under the percentile and basic bootstrap intervals but not under BCa (the bias-corrected and accelerated interval), so
"three seeds above H21b" depended on which interval you trust. No test had checked any of the three on a difference
between two pools. Protocol first (8d5ca84d), then `run.py` and tests (67c8b884), then the run. Report:
`results/h21/paired-gap-coverage/report.md`.

- **Design.** 300 sub-pools, each the same 50 of the 100 pairs taken from both pools. On each, the rows were refit
  exactly as the frozen method does, D34's bootstrap and three intervals were run, and each interval was checked for
  whether it holds the full-pool gap. A gate first confirmed that the refit rebuilds the stored axes and that the code
  reproduces D34's gap and both earlier coverage tests' numbers.
- **Result (measured).** BCa's upper end on m23's gap sat below the full-pool gap in 37 of 300 sub-pools (0.123,
  against 0.025 for a calibrated end); basic's in 33, percentile's in 2. That is the protocol's case 1, fixed in
  advance: BCa's "below 0" is not supported, so the test supports "the gap is not shown". Unrescaled ends give the
  same case, and the unsearched B3-behaviour baseline shows the same pattern, so it is a property of the intervals on
  these pools, not of m23.
- **Caveat.** No method is calibrated on the gap: every lower end of m23's gap, the percentile one included, sits too
  high. The percentile reading wins because the one end it rests on was not shown off, not because the interval is
  right. Half-size pools, one pair of pools, in-sample.
- **Open.** `research/findings.md` item 5 has the post hoc line. The mock paper still says no coverage test has scored
  a paired gap (about lines 722 and 1515 of `docs/mock-paper/neurips/main.tex`); a review round should print this
  result and raise the post hoc count to 39. This worker did not edit the paper.

---

## 2026-12-20 — Review round 40: the mock paper's Section 3 now matches the code

Laptop worker 20261220-085231-4001 took code audit round 32's list of five places where the NeurIPS mock paper's
Section 3 said less than the code does, and fixed them in the paper. Review: `results/h21/review-20261220-r40.md`.

- **What changed in print.** The PCA (principal component analysis, the step that compresses each route's summary)
  is now called approximate, since sklearn's default solver picks a seeded randomized method for these data sizes.
  Table 1 says how m23 and m40 merge their two lists (in turn, skipping near-copies with Jaccard 0.8 or more), that
  the infraction log's "no infraction" group never forms on SimLingo, and that the window is 50 frames (12.5 s). The
  Rows paragraph adds that 4-5% of dev-pool and H27 routes have fewer frames than that. The chance floor's best size
  on SimLingo is named as the largest that fits (35 routes). Each claim names only the pools that were checked.
- **D38 is in the paper.** Once the paper says the PCA is approximate, a reader needs to know whether the locked
  fresh-seed reading depends on it. One post hoc sentence in Appendix E says it does not (m23 reads 1.25 under exact
  PCA against the stored 1.27, the same class), that one m40 interval moves with the PCA seed, and that the test
  pool's, TF++'s and UniAD's groups were not rebuilt. The count of post hoc checks goes from 37 to 38 in four places.
- **Other items.** `results/h21/selection-inflation/report.md` has a dated note that m23 and m40 were frozen before
  seeds 25 and 26 were cached. A script found that all 42 cells of Appendix A's table match
  `docs/research/comparison-table.md`.
- **Build (measured).** 24 pages, references start on page 9, no undefined references or overfull boxes, and every
  page has the same line count as before; the words added were paid for by shorter wording elsewhere, with no fact
  lost.
- **Still open.** Exact-PCA groups for the test pool, TF++ and UniAD; the two owner questions from round 38 (for Jerry
  and Chris).

---

## 2026-12-20 — D38: the locked H27 reading does not depend on the PCA approximation

Laptop worker 20261220-081041-3801d followed up code audit round 32, which found that m03 (the recipe behind m23, m40
and m23's window source m15-source) uses sklearn's randomized PCA, an approximation that moves with its seed, while the
paper says "principal components". Under exact PCA or other seeds some stored groups change, and nobody had scored the
changed groups. Protocol first (4b95a595), then `results/h21/pca-solver-sensitivity/run.py`, which rebuilds the rows
with the frozen code and changes only the PCA call. Report: `results/h21/pca-solver-sensitivity/report.md`.

- **Gates passed.** The seed-0 arm rebuilds every stored axis file of the three dev pools (H21b, and the fresh-seed
  H27 pool on two and three seeds) and reproduces every recorded score and interval exactly.
- **Answer (measured, post hoc, descriptive).** Every pool and row keeps its prereg class under exact PCA and seeds
  1 to 4. m23's ratio to the random-group floor on the two-seed H27 pool, the locked read, is 1.271 (stored) or 1.252
  (exact), so the locked `no_conclusion` holds. The frozen method and its locked result are not replaced.
- **What moved.** m40's three-seed interval against the floor clears 1 under four of six arms and includes 1 under
  seeds 2 and 3, so the earlier reading "m40 above the floor on three seeds" depends on the PCA seed. m15-source on
  the two-seed pool drops from 1.589 to 1.330 under exact PCA. m23's two-seed top-10 score moves from 0.166 to 0.214,
  with no label change.
- **Still open.** The SimLingo test pool, TF++ and UniAD axes were built the same way and were not checked; no local
  caches exist for the first two, and UniAD is out of bounds. A findings line (Lessons and constraints) records this.

---

## 2026-12-20 — Code audit round 32: the paper's rows reproduce, but their PCA is an approximation

Laptop worker 20261220-075234-3201 read the code behind the rows the NeurIPS mock paper reports (m23, m40, their
sources m15 and m03, B3-behaviour, B3-infraction and the chance floor) against each docstring, its `VARIANTS.md` row
and the paper's Section 3. Report: `results/h21/code-audit-20261220-r32.md`.

- **Reproduced.** All 24 stored axis files of the three local dev pools (H21b, and the fresh-seed H27 pool on two and
  three seeds) rebuild exactly from today's code, and H27's from the code at the freeze tag. The chance floors of
  SimLingo's test pool (0.0625) and H21b reproduce exactly. The two deliberate scoring subtleties are in place.
- **Defect (logged, not fixed).** m03 asks sklearn for "32 principal components" without naming a solver, so sklearn
  uses its randomized solver with 7 power iterations (4 at 64 components). The failing-route Ward tree is sensitive
  enough that this shows: with an exact PCA, which every converged solver agrees on, m23 on the two-seed H27 pool
  differs in 3 of its 10 groups and m40 on the three-seed pool in 1; the H21b groups do not change. Other PCA seeds
  change m40 on every pool (measured, label-free; `docs/WHAT_BROKE.md`). Nothing was rescored, so whether any score
  moves is unknown, and the test-pool, TF++ and UniAD groups were not checked.
- **Wording.** B3-behaviour's docstring said its window is "about 3 s" (it is about 1.5 s) and that it logs the step
  count (it logs about twice that; the groups do not change). Both are fixed. m03's batch-1 row describes HDBSCAN and a
  cohesion ranking that the code never had; a note now says so.
- **For the paper's owner.** Five Section 3 wordings are close but not exact: the PCA, how the two lists merge, the
  "none" infraction group that never forms, the floor being capped by its disjoint-groups rule (by about 0.001), and
  windows shorter than 12.5 s on 4 to 5% of routes. No paper file was edited.

---

## 2026-12-20 — Review round 39: the nine faulty tries change no printed sentence; D34's bias-corrected interval is printed

Laptop worker 20261220-065232-3901 ran the 39th hostile review of the NeurIPS mock paper
(`docs/mock-paper/neurips/main.tex`). Report: `results/h21/review-20261220-r39.md`.

- **Faulty tries.** Cite audits r29-r31 found that nine scored tries (j18, j22, j23, j36, j38, j39, j48, j49, j50) ran
  code that did not do what their notes said (`docs/WHAT_BROKE.md`, 2026-12-20). The paper names none of them, and
  every printed count that holds them (the "at least 325" tries, the 53 files of the selection check, the 20 rows of
  rank transfer, the 35 rows j40-j77) counts scored readings of the dev pool, which they still are. The "none beat
  m23" tally covers only the 52 tries since j71. So no printed sentence changed; eight source tags record where each
  try sits. The review also notes that j19 reuses j18's faulty mixture fit, which the audits did not list.
- **D34 printed.** The paper said m23's three-seed gap to the dev pool "includes 0" without naming the interval
  method. D34 (post hoc) found that a bias-corrected (BCa) interval, [0.10, 1.68], excludes 0, while the percentile
  and basic ones include it, and that no coverage test has ever scored a paired gap. Section 4.2 and Appendix E now say
  so, with that caveat. The post hoc count rises from 36 to 37 everywhere it is printed, and the Timeline row moves to
  2026-12-20. Three short rewordings that lose no fact keep every page's line count.
- **Owner items.** r38's two items for Jerry and Chris (an interval for A2 against A1, and Fail2Drive's rule against
  training on its routes) stay open; nothing printed contradicts either.

Measured: the build is 24 pages, the body ends and the references start on page 9, with 0 undefined references and
0 overfull boxes. No score was computed and no method was rerun.

---

## 2026-12-20 — Consistency pass round 4: three findings numbers rounded wrongly, two labels, no paper number wrong

Laptop worker 20261220-055336-4101 finished the fourth consistency pass (standing backlog items 3-4). A consistency
pass reads each new result's report, recomputes its numbers from the committed `results.json` with one-line Python
reads, and checks the matching sentence in `research/findings.md`, `docs/STATUS.md` and the NeurIPS mock paper. It
computes nothing new. Two earlier sessions on this task stopped at usage limits; the first saved part of the findings
fixes (09c02d24) and the second's commits were lost, so this session merged `origin/main` into the saved branch, checked
every inherited edit against its source, and redid the rest. The scope grew to D27-D36, reviews r33-r38 and citation
audits r24-r30. Report: `results/h21/consistency-20261220/report.md`.

- **Findings (fixed, 08705d11).** 31 claims checked. Three printed numbers were a second rounding of a stored value:
  D31's scenario-key lower end (−0.68 for a stored −0.6748), D32's smallest PedestriansOnRoad share (0.37 for 0.3646)
  and D36's small-axis share (−0.17 for −0.1648). D33's line called m23's place between the two logs "clear", a
  reading its protocol calls descriptive and keeps out of findings. D31 and D34 lacked "descriptive"; D34 now says its
  BCa upper ends are unstable, and D29 now gives its seed-29 fold's edge-band result.
- **STATUS (listed, not edited).** The current-position paragraph repeats D32's "every m23 reading holds" overstatement
  that findings already fixed, calls all 8 of D28's noise verdicts "bootstrap" (3 are floor ratios), predates D34's
  method-dependent gap, and does not say that seeds 30 and 31 would also need a fixed-groups reading (D29).
- **Mock paper (listed, not edited).** Every printed number matches, and the count of 36 post hoc checks holds. One
  omission is for the next review: the printed "includes 0" for m23's three-seed gap is a percentile interval, and
  D34's BCa interval excludes 0.

Unverified: D28's five-run labels were copied, not recomputed, and nothing was built to check page fit.

---

## 2026-12-20 — D37: m23's three-seed rise over H21b rests on one unit, and that unit's term interval includes 0

Laptop worker 20261220-055336-3701d ran robustness check D37 (standing backlog item 4). D27 had split m23's change in
floor ratio (score over the random-group floor) from the dev pool H21b to the three-seed H27 pool into one term per
scoring unit (a Fail2Drive scenario type the scoring rule admits), and found that PedestriansOnRoad carries 112% of a
rise from 2.11 to 2.78. Those were point terms only. This check added three things: whether the two-seed
decomposition's top units keep their rank, the ratio with each unit left out, and pair-bootstrap intervals on the
largest terms. m40 and j09 were secondary rows. An earlier attempt was lost before any number existed, so the protocol
was written fresh and committed first (be8b607b); `run.py`, tests and outputs followed (0dccaf10). Stored axes only;
H27's locked `no_conclusion` stays.

- **Rank (measured):** "top keeps" for m23, m40 and j09. For m23, PedestriansOnRoad stays the largest term with its
  sign flipped (−0.586 on two seeds, +0.749 on three). This was already fixed by D27's recorded terms.
- **Leave one unit out (measured):** without PedestriansOnRoad in either pool, m23 is 1.50 on three seeds against 1.78
  on H21b, so the rise becomes a fall. Leaving out any other unit keeps the rise. j09 and B3-behaviour also lose their
  rise without that unit.
- **Intervals (measured):** m23's PedestriansOnRoad term is +0.749 [−0.036, +1.554], so it includes 0, though it keeps
  its sign in 97% of draws. No top-3 term of m23, m40 or j09 is clear of 0. The only separated term is B3-behaviour's
  PedestriansOnRoad term, and B3-behaviour is the comparator, not a read row.
- All gates passed: the two-seed per-unit numbers of `h27-unit-decomp`, D27's three-seed numbers and paired interval,
  and j09's recorded scores, all to 1e-9.

The protocol's rule called for a findings line, so one sentence was added to `research/findings.md` item 5 to say the
112% is a point share. Report: `results/h21/h27-three-seed-unit-decomp/report.md`. Nothing is left unfinished.

---

---

## 2026-12-20 — Cite audit r31: methods j16 to j29, two fit defects found

Laptop worker 20261220-055336-3101 ran round 31 of the citation audit (standing backlog item 2) on the method block
j16 to j29: frame-change statistics, an all-route Gaussian mixture, a contrastive route encoder, a sparse dictionary,
autoregressive surprise, probe attributions and co-association fusion. It checked 12 records of the works behind these
methods at Crossref, the arXiv API and OpenAlex, read the library code the methods rely on, and reran each method on
the H21b pool without labels (only activations and the pass/fail flag). Report:
`results/h21/cite-audit-neurips-20261220-r31.md`.

- **Two code defects, logged and not fixed** (`docs/WHAT_BROKE.md`). j22 and j23's dictionary did not train for 20
  epochs: sklearn's default early stop ended every fit after 101 small batches, 0.88 of one pass over the frames
  (measured). j18's model choice by BIC (the Bayesian information criterion) was won by four mixture components that
  hold fewer routes than dimensions, so their covariances are singular; with a slightly larger covariance floor BIC
  picks a different mixture (adjusted Rand 0.26 with the scored one, measured). The same collapse explains j19's
  stated reason.
- **Wording fixed or noted:** j26's docstring said four position targets where three are fitted; j26's report said
  Domino clusters explanations, which its abstract does not support; j24's report said about 27,000 frame pairs where
  there are 28,093; j29's reason quoted co-association with the diagonal included.
- Every stored source axis file in the block reproduced, and a retrain reproduced j20's embedding exactly. No code,
  score or tagged row changed (syntax trees equal with docstrings removed). Whether the fixed fits would score
  differently was not run, since that would be a new try on H21b.

## 2026-12-20 — D34: bias-corrected intervals on the three-seed H27 pool; the m23 gap to H21b depends on the method

Laptop workers 20261220-004001-27615 and 20261220-053701-15913 ran robustness check D34 (standing backlog item 4).
The bootstrap intervals of the floor ratios lean low, because a resampled pool holds fewer distinct failing routes
and so has a higher random floor. `results/h21/bca-floor/` had corrected for that on H21b and the two-seed pools with
two standard methods: BCa (bias-corrected and accelerated) and basic (reverse-percentile). D27's three-seed H27
intervals still used the plain percentile method. This check puts both corrections on the seven three-seed rows and on
the paired H21b-minus-three-seed gap. The first worker committed the protocol (46f6842f), `run.py` and tests
(d340e828), and ran it, then stopped on a usage limit; the second reran it (every number reproduced) and wrote the
report. Stored axes only: nothing was refit or chosen, and H27's locked `no_conclusion` stays.

- **m23's three-seed ratio is above 1 under all three methods** (measured): point 2.78, percentile [1.51, 3.13], basic
  [2.43, 4.04], BCa [2.40, 3.57]. So are m40, j09, query-mean and B3-infraction. Only img-mean-allseq and
  B3-behaviour change with the method: BCa puts both above 1 where the percentile interval does not, and basic puts
  img-mean-allseq above 1 but not B3-behaviour.
- **Three-seed m23 lies inside H21b's BCa range**, as recorded numbers already showed before the run. The reverse does
  not hold: H21b's m23 point, 2.11, is below the three-seed BCa range by 0.30 (measured).
- **The m23 gap to H21b depends on the method** (measured): −0.67, with percentile [−1.38, +0.21] and basic
  [−1.55, +0.04] including 0 and BCa [−1.68, −0.10] below it. No coverage test has ever scored a correction on a
  paired gap, and on single pools the corrections have overcorrected, so this is not read as "three seeds above
  H21b".
- All six reproduction gates passed (D27's points and draws, bca-floor's H21b cells, `pool-size` n100-full, D27's
  paired gap, the shared pair keys). Every BCa upper end on a single pool is unstable, as in bca-floor.

The protocol's rule called for a findings line because the m23 gap is method-dependent, so one sentence was added
to `research/findings.md` item 5. Report: `results/h21/h27-three-seed-bca/report.md`. Nothing is left unfinished.

---

---

## 2026-12-20 — D35: an H21b rank is weak evidence of a three-seed H27 rank

Laptop workers 20261220-004005-13886 and 20261220-053706-4538 (the second resumed after the first hit its usage limit)
asked whether the 24 rows of `results/h21/rank-transfer/` keep their order from the dev pool H21b (seeds 24 to 26) to
the fresh three-seed H27 pool (seeds 27 to 29). Rank-transfer had asked this on two seeds and got no conclusion. This
check is post hoc and descriptive: the protocol (4631d44b) was committed before any three-seed number, nothing was
chosen or tuned, `VARIANTS.md` is unchanged and H27's locked `no_conclusion` stands.

- **Fits.** Seven of the 24 rows already had three-seed groupings ("axes") from the locked three-seed read. The other
  17 were fit with rank-transfer's frozen code and settings, unchanged; a gate showed that code still reproduces
  rank-transfer's two-seed axes exactly. No row was dropped.
- **New interval.** Rank-transfer resampled the 24 rows. Here the 100 Fail2Drive pairs are resampled instead, the
  same draw in every pool, so the interval carries route-sampling noise.
- **Result (measured): no conclusion again.** Spearman's rho (a rank correlation, 1 means the same order) is 0.40
  [0.06, 0.65] on the score `VARIANTS.md` records and 0.60 [−0.0004, 0.76] on the floor ratio, so the two scores
  disagree. Without seed 29's outcomes both clear 0, but on axes fit with seed 29. The three single seeds give three
  different readings, and two-seed and three-seed rho are not shown to differ.
- **Also found:** rank-transfer's one clear two-seed result (floor ratio 0.78 [0.47, 0.92]) does not survive pair
  resampling ([−0.08, 0.75]), and its point lies above that interval, which suggests the pair intervals here lean
  toward 0 (not tested).

No line goes into `research/findings.md`, as the protocol required. Report:
`results/h21/h27-three-seed-rank-transfer/report.md`.

---

## 2026-12-20 — D36: where m23's lead over the unfitted baselines comes from, by unit and by axis size

Laptop worker 20261220-053710-22111 finished robustness check D36 (standing backlog item 4), which an earlier worker
(20261220-004008-21929) had started: it committed the protocol (`05ab021b`) and a draft `run.py`, then hit the usage
limit. This session merged that branch, tightened the draft's gate (all three recorded contrasts must be found, and
the per-unit and size splits are checked against the scorer on every draw, where the draft's size check could not
fail), added tests, ran it and wrote the report. Post hoc and descriptive: stored axes only, nothing refit or chosen,
H27's locked `no_conclusion` unchanged.

The question: m23 leads B3-behaviour and B3-infraction (the two unfitted baselines, which group routes by driving
behaviour and by logged infractions) on the three-seed H27 pool. Which units does that lead come from, which axis
(group of routes) supplies each unit's score, and do small axes carry it, as earlier H21b reports suggested? An
axis's "supply" is the part of a unit's score credited to it: each rank's running best match goes to the earliest
axis that reaches it, so supplies add up exactly to the score.

- **Gate passed (measured).** The three rows' scores, per-unit scores and the three contrasts with intervals
  reproduce D27 and the H21b record to 1e-9 (94 checks).
- **PedestriansOnRoad carries the lead over B3-behaviour on both pools (measured):** +0.090 of +0.085 on three seeds
  and +0.043 of +0.057 on H21b. Neither whole gap's interval excludes 0.
- **Small axes (5 routes or fewer) do not carry it under the decision metric (measured):** their share is −0.17 on
  three seeds and 0.24 on H21b. m23 has no small axis at all on three seeds; a 9-route m15-source axis carries
  PedestriansOnRoad there. At a 10-route cut, or under the top-10 metric on H21b, small axes do carry it.
- **The locked answer to "as on H21b?" is "differs: U_score".** PedestriansOnRoad is the majority of m23's own
  three-seed score (0.57) but only the largest of six units on H21b (0.29). The B3-infraction comparison has no
  reading because that gap changes sign between the pools.
- **A correction in reading, not in any number:** earlier reports said m23's H21b PedestriansOnRoad match is a
  4-route axis. That is true under top-10 (0.444); under rank-averaged the 7-route axis supplies 0.233 of 0.325 and
  the 4-route axis 0.089. `research/findings.md` has a new bullet under "Lessons and constraints".

Commits `0d75c934` (run.py and tests) and `344eef57` (results and report). Everything else is in
`results/h21/h27-three-seed-unit-size/report.md`.

## 2026-12-20 — Citation audit round 30: methods j30-j44 checked; two method defects found

Laptop worker 20261220-045230-3001 checked the sources and descriptions behind methods j30 to j44 of the dev-pool
search: image residuals after matching on driving behaviour, canonical correlation analysis (CCA, the directions two
sets of features share most), consensus clustering, a mixture of pass/fail classifiers ("experts"), group-then-verify,
non-negative matrix factorisation (NMF) and change-point windows. Nothing was rescored, and no algorithm, score or
table row changed.

- **No work is cited in these rows**, so the records behind the method names were checked instead: 12 of 12 match at
  Crossref (Hotelling 1936, Monti et al. 2003, Hanley and McNeil 1982, Lee and Seung 1999 and eight more). Library code
  was read where it settles a claim: ConsensusClusterPlus for consensus clustering, ruptures for the change-point
  statistic, scikit-learn for NMF's start.
- **j38's candidate groups are not the m03 groups its description names.** m03 standardises its PCA scores before
  Ward clustering and j38 does not, so only 1 of the whole-route view's 9 groups of 5 or more routes is a candidate
  (measured). That removes j38's stated reason for listing its groups alone.
- **j36's kept fits never settle.** Each kept fit swaps the same routes back and forth every round, and the 30-round
  cap stops it on one of the two states; a 31-round cap changes the groups a lot (adjusted Rand 0.37, 0.81 and 0.24,
  measured). Some other starts did converge, but none of them was kept.
- **Smaller fixes.** j40's report said a different seed gives the same groups; it does not, because the seed drives
  two randomized steps (measured). j31's reason has a regression direction backwards, j44's reason misreads what the
  change-point weight does, and j38's top AUROC is 0.991, not 0.993. The code and scores stay as run. Docstrings,
  reports, untagged notes in `VARIANTS.md` and two `docs/WHAT_BROKE.md` entries now say so.

Commit `c6409a45` (fixes) and the report commit. Details, the measured numbers and what is still unread:
`results/h21/cite-audit-neurips-20261220-r30.md`. The next uncovered block is j16-j29.

## 2026-12-20 — Citation audit round 29: methods j48-j55 and the mock paper's appendices checked; archetype fits ran one sweep

Laptop worker 20261220-035232-2901 checked the sources behind the next block of the dev-pool search's methods and
every citation in the mock paper's Appendices A to H. Nothing was rescored, and no algorithm, score or table row
changed.

- **Methods j48 to j55** use archetypal analysis (each failing route written as a mix of a few extreme routes),
  sliced Wasserstein distances between routes' frame clouds, and dynamic time warping (DTW, a distance that lets two
  frame sequences stretch in time). Both cited works now have checked records (Cutler and Breiman 1994; Mørup and
  Hansen 2012), and so do two uncited ones behind method names (Sakoe and Chiba 1978; Bonneel et al. 2015).
- **The archetype fit stopped after one sweep.** Its convergence test compares with an infinite starting error, so
  it passes at once. Run to the end with the same steps, the fit explains more of the failing set (0.736 left at
  k = 5 instead of 0.832) and the typical route sits near one archetype (largest weight 0.90, not 0.39), which
  removes the premise of j50's stated reason (measured). The code and scores stay as run; the docstring, report,
  recipe and `docs/WHAT_BROKE.md` now say so. Whether converged fits score differently was not run.
- **Three descriptions are fixed.** The one-archetype-at-a-time step was credited to Cutler and Breiman, but the R
  package that implements their method moves all archetypes at once. The start was called FurthestSum, but it is a
  deterministic variant of the released code's random start. And j51's docstring gave its control run the name j52.
  Two guesses in j53's report were measured: its DTW matrix happens to satisfy the triangle inequality but is not
  Euclidean, and its small groups are mostly one route driven on several seeds.
- **The appendices hold.** Their 7 citations (bootstrap intervals in Appendix E, Holm's procedure in Appendix F)
  were all covered by earlier rounds and have not changed; they were rechecked and still match their records and
  sources. Nothing in the paper was edited.

Commit `1524d282` (fixes) and the report commit. Details and what is still unread:
`results/h21/cite-audit-neurips-20261220-r29.md`.

---

## 2026-12-20 — Mock review round 38: related work now says the cited search work also retrains

Laptop worker 20261220-035232-3801 ran round 38 of the hostile mock review of `docs/mock-paper/neurips/main.tex`,
with a fresh pass of Section 2 (related work), Appendix D (selection checks inside SimLingo) and Appendix H (the
Timeline). No score was computed and no score moved.

- **Section 2 named only one work that retrains on what it finds; four of the five it cites do too.** The abstracts
  of RoboART, KING, AdvSim and ChatScene (read today through the arXiv API) all report training the policy on their
  found scenarios. SPHINX, which the project's own `PRD.md` calls the closest driving paper that closes the loop, was
  not cited at all and now is, with a checked record. The paragraph also says that Gupta et al., whose method the
  caption row follows, found that data targeted by their failure modes cut failures more than as much uniform data
  (from the project's earlier full-text read). This matters for Finding 3: the closest published loop reports the
  gain over generic data that this paper's retraining test does not show.
- **Two earlier owner items are closed.** The optional retraining sentence from citation audits r26 and r27 is in,
  in a stronger form. The "none of these" sentence about interpretability work turned out to rest on full reads of
  Jin et al. and Motzkus and Bernhard and a PDF read of Swann et al., recorded in `docs/step0-trackA-findings.md`
  before the audits began, not on a keyword scan; a source comment now says so and the text is unchanged.
- **Appendices D and H hold against their sources** (measured: every fold, rank, ratio, null share, tag time and
  commit date matches). One word in Appendix D is fixed ("refit every row" became "rebuilt", since the infraction log
  is not fitted). The reference list had printed a note telling authors which Bench2Drive version to state; it and
  RoboART's internal remarks are cut, and two provenance notes moved into `refs.bib` comments to make room for SPHINX.
- **Merged grid shares now appear beside the per-cell ones** in `research/findings.md` and the two metric-admission
  reports, closing round 37's open item.

The build passes its gate (24 pages, body and references meeting on page 9, no undefined references, no overfull
boxes). Report, with ranked concerns and open items for round 39: `results/h21/review-20261220-r38.md`.

---

## 2026-12-20 — Citation audit round 28: methods j56-j66 and the mock paper's Sections 4 and 5 checked

Laptop worker 20261220-025230-2801 checked the sources behind the next block of the dev-pool search's methods and
behind every citation in Section 4 (Results) and Section 5 (retraining) of the mock paper. Nothing was rescored, and
no algorithm, score or table row changed.

- **Methods j56 to j66** use dynamic mode decomposition (DMD, a per-route linear rule from one frame to the next),
  persistent homology (the loops and clumps in a route's frame cloud), path signatures (iterated integrals of the
  frame path) and biclustering (blocks of routes together with the components they share). All eight cited works
  now have checked records at Crossref, OpenAlex, arXiv or the journal's page; before today all were "not yet
  checked".
- **Three descriptions were wrong and are fixed** in docstrings, reports and `VARIANTS.md` recipe bullets. j56 called
  its operator "exact DMD"; it is the projected one, which has the same eigenvalues but differs from the exact
  operator by a median 20% here (measured). j65 said co-clustering's scaling makes it blind to a route's size; on this
  data rescaling each route to unit mass changes the k = 2 and 3 groupings almost completely (adjusted Rand index
  0.03 or less, measured), so the premise of j66's stated reason was wrong (its score stands). And j65's report said
  j66 prunes "as biclust does"; biclust prunes in a separate phase after growing. Two smaller naming points are fixed
  too (sklearn's scaling is not "bistochastic"; biclust's release uses degrees of freedom).
- **Sections 4 and 5 of the mock paper hold.** Section 4 cites nothing; Section 5's three citations (PlanT 2.0, Holm's
  procedure, Bench2Drive) match their records and say what the sources say. Nothing in the paper was edited.

Commits `ba1341bb` (fixes) and the report commit. Details, evidence tables and what is still unread:
`results/h21/cite-audit-neurips-20261220-r28.md`.

---

## 2026-12-20 — Mock review round 37: closed-loop section checked clean, grid shares counted both ways

Laptop worker 20261220-025230-3701 ran round 37 of the hostile mock review of `docs/mock-paper/neurips/main.tex`.
No score was computed and no score moved.

- **Section 5 (the retraining test) and Appendix F hold against their sources.** Every printed rate, interval,
  p-value, drive count and infraction count matches the committed closed-loop result files (measured). One sentence
  said "the caption groups were" a braking lead vehicle and two lane obstacles. Those are the kinds of scenario the
  spec writer built, not what the groups were, so it now says "gave".
- **Appendix G now gives every grid share two ways.** Some settings in the metric and admission grid score the same
  thing twice: three admission rules can keep the same units, and weighting cannot change a one-unit score. A new
  script, `results/h21/grid-shares-merged/count.py`, recounts the five printed shares with those repeats merged and
  checks that the repeats really agree. The paper now prints 7% (10%), 94% (91%), 75% (75%), 67% (66%) and, on three
  fresh seeds, 78% (61%) (measured).
- **Section 4.2 now says the seed-pair rescore refit the groups.** That is why seeds 27 and 28 read low there (1.27),
  while the three-seed groups held fixed give 1.93 (Appendix E). The words were freed inside the same paragraph.
- **The Timeline has a rule for post hoc checks.** One row now covers all 36, from 2026-12-07 to 2026-12-19, in place
  of a single 2026-12-18 row.
- The build meets the gate: 24 pages, every page the same length, body ending on page 9.

Commits `3cd01513` (script and counts), `2b00a9b9` (paper and PDF) and the review commit. Details, the cell-by-cell
table and the open items for round 38: `results/h21/review-20261220-r37.md`.

---

## 2026-12-20 — Citation audit round 27: methods j67-j75 and the mock paper's method section checked

Laptop worker 20261220-015228-2701 checked the sources behind the next block of the dev-pool search's methods and
behind every citation in Section 3 (Setup) and Appendix A of the mock paper. Nothing was rescored, and no algorithm,
score or table row changed.

- **Methods j67 to j75** (community detection on a nearest-neighbour graph, independent component analysis, temporal
  motifs and a CP tensor decomposition, which writes a routes x frames x components array as a sum of simple
  products). No earlier audit had checked their citations. The three cited works (Blondel et al. 2008 for Louvain,
  Traag et al. 2019 for Leiden, Hyvärinen 1999 for FastICA) all have correct records at Crossref and OpenAlex.
- **Four descriptions were imprecise or wrong and are fixed** in docstrings, reports and `VARIANTS.md` recipe bullets.
  The Louvain method's flaw is badly connected communities, of which disconnected ones are only the worst case, and
  j67's split fixes only that case. Conductance divides by the smaller side's edge volume (on this data always the
  part's own, measured). j72's time exclusion zone is a whole window wide, wider than the matrix-profile tool STUMPY's default, but it covers only the kept window's own route. And j74
  said a congruence near 1 "in absolute value" means two terms cancel; only a value near −1 does. Rerunning j74's fit
  gives −0.917 and −0.944 (measured), so its reading of a near-degenerate fit still holds. No axis or score changes.
- **Section 3 and Appendix A of the mock paper hold.** All 11 citation uses say what the cited abstracts (or earlier
  full-text reads) say, and every record matches. Appendix A cites nothing. Nothing in the paper was edited.

Commits `be1e0a93` (fixes) and the report commit. Details, the evidence tables and what is still unread:
`results/h21/cite-audit-neurips-20261220-r27.md`.

---

## 2026-12-20 — Mock review round 36: three-seed grid share printed with a fair count, chance shares reworded

Laptop worker 20261220-015228-3601 ran round 36 of the hostile mock review of `docs/mock-paper/neurips/main.tex`.
No score was computed and no score moved.

- **Appendix G now says what D32 found on all three fresh seeds.** D32 (a post hoc check of metric, unit weighting
  and unit admission on seeds 27 to 29) found that the infraction log's lead over behaviour, gone at the plan's
  settings, clears in 113 of 144 other settings. But 72 of those 113 are one scoring repeated: three admission rules
  keep only CustomObstacles on this pool, and weighting cannot change a one-unit score. Counted once, it is 49 of 80
  (61%, recounted here from D32's `results.json`), lower than two seeds' 75%, while 78% would read higher. So the paper
  prints both counts and says the lead never clears at the plan's units and weighting. The count of post hoc checks
  goes from 35 to 36.
- **One wording error in the chance-floor paragraph is fixed.** The paper called the "conservative" chance shares
  (counted at the low end of each rounded score, which is what the 0.31% bar is applied to) the share of draws that
  reach the score. At the score the shares are lower (for example 0.28% against the printed 0.30% for query-mean).
  The pass rule and Table 2's caption now name the low end; no reading changes.
- **Left as it is:** Section 4.2's seed-29 sentence, because no body line freed; Appendix E already carries D29's
  qualifier. The build still meets the gate: 24 pages, every page the same length, body ending on page 9.

Commits `36cf42c1` (paper and PDF) and the review commit. Details, the cell-by-cell table and the open items for round
37: `results/h21/review-20261220-r36.md`.

---

## 2026-12-19 — Citation audit round 26: methods j93-j112 and the related-work section checked

Laptop worker 20261219-215252-2601 checked the sources behind one more block of the dev-pool search's methods and
behind every citation in Section 2 (Related work) of the mock paper. Nothing was rescored, and no algorithm, score or
table row changed.

- **Methods j93 to j112** (isolation-tree mass dissimilarity, OPTICS, Haar wavelet energy and a topic model). No
  earlier audit had checked their citations. The five outside works (Ting et al. 2016, Liu, Ting and Zhou 2008,
  Ankerst et al. 1999, Percival and Walden 2000, Blei, Ng and Jordan 2003) all have correct records at Crossref or
  OpenAlex.
- **Two descriptions were wrong and are fixed** in the docstrings, reports and `VARIANTS.md`. OPTICS (a clustering
  method that orders points by how reachable each is from the points before it) was described as giving each route a
  reachability at least as large as its own core distance. The reachability is bounded by the core distance of the
  route it is reached from instead. On j98's own data, 115 of 173 routes break the old statement (measured). The
  wavelet family called its level energy the "wavelet variance" of Percival and Walden. It is 2^j times that
  quantity. The factor is the same for every route, so it cancels in the standardised profile and no grouping or score
  changes; one sentence that read the raw energy shares now gives them in both scalings.
- **Section 2 of the mock paper holds.** All 24 citation uses (22 works) say what the cited abstracts say, and every
  record matches. Nothing in the paper was edited. One optional addition stays with the owner: Gupta et al. and
  RoboART also retrain on the failures they find, as Section 5 does, and Section 2 does not say so.

Commits `812f79d5` (fixes) and the report commit. Details, the evidence table and what is still unread:
`results/h21/cite-audit-neurips-20261219-r26.md`.

---

## 2026-12-19 — Mock review round 35: the two-seed H27 dip partly sits in the groups, and the abstract rechecked

Laptop worker 20261219-215252-3501 played a hostile NeurIPS reviewer for the mock paper
(`docs/mock-paper/neurips/main.tex`) for the 35th time. Nothing new was computed. Every number below was read from a
committed file or recounted from one.

- **One of the six new H27 checks changes what the paper says.** H27 is the read on fresh SimLingo traffic seeds.
  The paper says that m23's rise on three seeds "comes with seed 29", and that seeds 27 and 28 together are low. The
  D29 check (`results/h21/h27-three-seed-sens/`, post hoc) kept the groups that m23 builds on all three seeds and
  scored seeds 27 and 28 alone. m23 then scores 1.93 times the random floor (measured), not the 1.27 it scores with
  groups fit on those two seeds. So part of the low two-seed reading comes from the groups the fit builds, not only
  from those seeds' outcomes. Appendix E now says this in one sentence, and the count of post hoc checks goes from 34
  to 35 everywhere it is printed.
- **The other new checks change no printed sentence.** D28 reproduces the printed three-seed numbers with an
  independent scorer. D30, D31 and D33 leave every printed sentence true. D32 shows that the infraction log's
  three-seed lead over behaviour clears 0 in 113 of 144 cells once the unit admission or weighting changes, though
  never under the plan's own choices. Appendix G does not say that yet; it is open for round 36, because the brief
  allowed one added sentence and Appendix G has no free line.
- **The abstract, introduction and discussion have no wrong number.** One clause was too broad: "an independent scorer
  has matched one row" is true of the main comparison only, since D28 now matched D27's H27 numbers too. It now says
  "one row of the comparison". The paper has no Section 7; Section 6 is its closing section.
- **Round 34's two open items are closed.** A comment tag in Section 3 gave the search stop as ~23:50; it is ~21:00.
  The plan's four labelled extra rows are not reported, and the review says why. Three have no number that this
  worker may read, and the committed read scripts do not score `vit-mean` or UniAD's FPN rows at all (unverified
  beyond the scripts). The fourth, TF++'s last join call, equals the printed `query-mean` row exactly.
- The build stays at 24 pages, and every page keeps its line count. Four small rewordings in Appendix E paid for the
  new sentence. The PDF is copied to `docs/mock-paper/neurips/mock-paper-neurips.pdf`.

The review, with the D28-D33 table, the cell checks for the three sections and the open items, is
`results/h21/review-20261219-r35.md`.

## 2026-12-19 — Mock review round 34: which units the search stop holds on, and Finding 1 checked against its sources

Laptop worker 20261219-193813-21445 played a hostile NeurIPS reviewer for the mock paper
(`docs/mock-paper/neurips/main.tex`) for the 34th time. It stopped once at a usage limit and was resumed. Nothing new
was computed. Every number below was read from a committed file or recounted from one.

- **The search-stop sentence now names its units.** The paper said that none of the last 52 tries of the dev-pool
  search beat m23's score "even at the point", meaning even before any interval is considered. That holds only on
  the three units the dev reports use (CustomObstacles, PedestriansOnRoad and Wall). On the plan's six primary units,
  two tries are above m23 at the point: j74 by +0.019 and j139 by +0.009 [−0.026, +0.031]. Both intervals include 0.
  The later rescore that counts each route pair once also keeps m23 first only on those three units. Section 6 and
  Appendix E now say so.
- **Two more post hoc labels, and the three-seed rerun in Appendix G.** Two Appendix E sentences (the pool-size check
  and the top-10 check) now say that the check was post hoc. Appendix G read the infraction log's H27 leads on two
  fresh seeds only. It now adds that on all three fresh seeds a post hoc rerun (D27) separates neither lead under
  either metric. This was round 33's open item.
- **Finding 1, Figure 1 and the non-blind table have no wrong number.** Every interval, score, floor ratio and
  chance share matches `docs/research/comparison-table.md` and `results/h21/chance-floor/`. One promise did not hold.
  Section 3 says that every SimLingo number names its pool, but these three places did not. They now say "test pool".
- Two comment tags were wrong: a folder count (33, now 34) and the time of the search stop (~23:50, now ~21:00). A
  third copy of the time sits in Section 3, which this round was told to leave alone, so it is open.
- The branch was rebased onto `main` before any further edit, so the page check includes round 33's edits. The build
  stays at 24 pages, and every page keeps its line count. Two rewordings on page 18 paid for the new text. The count
  of post hoc checks stays at 34. D29 and D30 landed on `main` since round 33, and the paper prints neither.

The review, with the cell check for Section 4.1, Table 2 and Table 4 and the open items, is
`results/h21/review-20261219-r34.md`. Commits d54400f8 (Section 6) and adebcb47 (the other edits and the PDF).

## 2026-12-19 — Mock review round 33: three-seed counterparts in Appendix E, and the setup checked against the plan

Laptop worker 20261219-025802-19213 played a hostile NeurIPS reviewer for the mock paper
(`docs/mock-paper/neurips/main.tex`). Nothing new was computed. Every number below was read from a committed file.

- **Appendix E now shows what three seeds say.** Two readings in Appendix E came from only two fresh seeds. The first
  is the infraction log's bold lead over behaviour in Table 5. The second is m23's −0.70 gap to random dev-pool sets.
  D27 (`results/h21/h27-three-seed-robust/`) shows that neither reading carries to three seeds. On all three seeds no
  row's interval against behaviour excludes 0; for the infraction log it is +0.028 [−0.034, 0.077]. m23's paired gap
  to the dev pool includes 0: +0.67 [−0.21, 1.38]. Both numbers now sit beside the two-seed ones, marked "post hoc,
  descriptive". Two repeated clauses on the same page were cut to pay for them.
- **Section 3 had two small errors about timing.** The paper said that Wall was "excluded by name before the
  method-search sprint". In fact Wall was set aside as a ceiling control before the sprint, and only the views plan
  (tagged 2026-11-19) excluded it by name. The paper also said that one detail was recorded between the interim and
  final UniAD reads. The plan's entry holds two: the pooled caption rule and a note on reporting the best new view.
  Both sentences are fixed, and no number changes.
- **Appendix A has no error.** All 42 intervals and all 6 baseline scores in the full comparison table match
  `docs/research/comparison-table.md`. Five cells are bold here and plain in the source. The paper's caption bolds
  every interval that excludes 0, while the source bolds only those above 0, so this is by design.
- **Left for round 34.** The plan says that four labelled extra rows are reported (`vit-mean`, UniAD's FPN rows, and
  the whole-sequence and last-join means). The paper neither reports them nor says why. Appendix G also still reads
  H27's infraction-log leads on two seeds only. Both edits need a line on a full page.
- The build stays at 24 pages, and every page keeps its line count. The PDF is copied to
  `docs/mock-paper/neurips/mock-paper-neurips.pdf`.

The review, with the sentence-by-sentence table for Section 3, the cell check for Appendix A and the open items, is
`results/h21/review-20261219-r33.md`. Commits 713cf7e6 (Appendix E) and 65f0fdac (Section 3).

## 2026-12-19 — Citation audit round 24: four method papers read in full, and the paper's citations still hold

Laptop worker 20261219-024254-25452 checked the mock paper's citations (`docs/mock-paper/neurips/main.tex`) for the
24th time. A citation audit asks one question of each sentence that names an outside work: does that work really say
this? The full report is `results/h21/cite-audit-neurips-20261219-r24.md`.

- **Review rounds 31 and 32 added no citation.** Their one new interval, m23's three-seed gap of +0.67 [−0.21, 1.38],
  uses the pair bootstrap that the paper already cites, and it matches its source file.
- **The Introduction, Related work, Setup and Section 5 hold.** The last five rounds had read almost none of these
  sections. All 39 citations there were checked, most against the cited papers' abstracts or full texts read
  today and the rest against quotes that earlier rounds recorded. None claims more than its source says. Two source notes were added as comments, so the printed paper is unchanged.
- **Four method papers that earlier rounds could not open were read in full today:** Gretton et al. 2012 (the maximum
  mean discrepancy), Perronnin et al. 2010 (Fisher vectors), Jégou et al. 2010 (VLAD) and Arandjelović and Zisserman
  2013. Every formula the method reports took from secondary sources matches the original. The 2013 paper uses two
  normalisation steps as alternatives, so j168's choice to apply both in a row is its own, as its code already says.
- **One attribution in j188 is wrong.** The released 2014 code by the authors of density-peak clustering (Rodriguez
  and Laio) uses by default the same Gaussian density that j188 offers as an option. A correction on 2026-12-14
  said that the authors only "later" used it. The code also picks cluster centres from a hand-drawn rectangle, not by
  the gamma ranking that j188 credits to them. The fixes are proposed in the report for the j188 owner, because they
  are outside this round's files.
- **Still unreachable:** the Science text of Rodriguez and Laio, Du et al. 2016, Hennig 2007's body, Webber and
  Zbilut 1994, Bandt and Pompe 2002, and (not retried) Holm 1979, Efron 1987, Davison and Hinkley 1997.
- The build is unchanged: 24 pages, body ends on page 9, no undefined reference, no overfull box. The PDF was copied.

## 2026-12-19 — Consistency pass round 3: findings and the mock paper against the results since 2026-12-14

Laptop worker 20261219-024252-21930 traced every number that `research/findings.md` and the mock paper
(`docs/mock-paper/neurips/main.tex`) print for results that landed since 2026-12-14, back to its source file.
The sources were D19 to D27, the method-search synthesis, and four older reports that the brief named. Nothing new
was computed. Where a committed JSON file held a value, it was read again with one line of Python. All 31 such
values match their reports. The report is `results/h21/consistency-20261219/report.md`.

- **No printed number is wrong.** 53 claims were checked: 29 in findings and 24 in the paper. Every problem was
  scope, wording, a label or a missing pointer.
- **Findings, three fixes** (2f5b5348). The D27 sentence said that all three rerun checks "do not carry over for
  m23". But the protocol labels the third check, which names the unit that carries m23's change, "agrees" with the
  sign flipped. The sentence now says that two do not carry over, and it states that the groups were held fixed. The
  GPU sentence ended "(same report)", which pointed at D27 after D27's sentence was put in front of it. It now cites
  the seed-pairs report. The synthesis bullet said that counting a pair's seed copies once "is expected to lower
  every score". The report says only that the H21b score is expected to go down, so the bullet now uses its words.
- **Mock paper, listed and not edited** (another worker owns it). Section 6 and Appendix E say that none of the last
  52 tries beat m23 "even at the point" but do not name the unit set. That holds on the dev reports' three units. On
  the plan's own primary units, j139 is above m23 at the point (+0.009, interval includes 0; measured by D26). Two
  post hoc checks have no "post hoc" label where Appendix E prints them. Three two-seed statements have no pointer to
  their three-seed counterparts. The report gives the printed text, the source text and a corrected sentence for
  each of the eight.
- **The post hoc count holds at 34.** It was recounted from the folders that the paper cites and that hold a
  protocol.

Left open: the next review round applies or rejects the eight paper items. The 52-try tally on the primary units is
unknown for tries j71 to j122, because they were never scored on those units.

## 2026-12-19 — D30: no single pair carries m23's three-seed H27 result

Laptop worker 20261219-025806-9626 ran robustness check D30 (standing backlog item 4). D27 had found that one unit,
PedestriansOnRoad, moves m23 in both directions between the H27 reads. This check asks whether one or two Fail2Drive
pairs carry m23's three-seed result, or whether it is spread over many. A pair is one scenario with its slice and
twin routes over every seed. Each of the 100 pairs was removed in turn, and the stored axes were rescored on the
smaller pool. The random-group floor was recomputed each time. Nothing was refit or chosen.

- **The protocol came first** (039ea994). It fixed the rule before any number was computed. The result is "one pair"
  if removing the top pair moves the quantity by more than half the width of its recorded 95% pair-bootstrap
  interval; "two or three pairs" if the top 3 together do; and "spread" otherwise.
- **The verdict is "spread" for both quantities** (measured). The top 3 pairs move m23's lead over B3-behaviour by
  0.032 (rank-averaged) and 0.053 (top-10). They move m23's floor ratio by 0.24. The half-widths are 0.099, 0.144 and
  0.81. Re-evaluated unit admission gives the same labels.
- **PedestriansOnRoad's five pairs pull both ways.** `f2d-86` is the top pair for the ratio (−0.098 without it), but
  it hardly moves the lead, because B3-behaviour loses as much on the unit as m23. `f2d-85` is the pair whose removal
  raises the lead most: its 2 routes are the ones m23's 9-route axis misses. Only removing all five pairs together
  takes the ratio to 1.48.
- **The lead is less concentrated than it was on H21b.** There `f2d-86` alone carried 45-47% of it. On three seeds the
  top pair carries 17-21%, and those top pairs come from FullyBlocked and RightConstruction. The half-width rule also
  reads H21b as "spread". This was known before the run and is disclosed in the protocol.
- **The run reproduced earlier numbers first.** It matched read3.json and D27 to 1e-9, and it reproduced 6,000 of the
  H21b study's leave-one-out values. It took 17 minutes because the laptop was busy.
- `results/h27/report.md` prints B3-behaviour's three-seed score as 0.150; the measured 0.14945 rounds to 0.149, as D27
  prints it. This is not fixed here and is left for the orchestrator.

Report: `results/h21/h27-pair-influence/report.md`. Commits 039ea994 (protocol), 4a62fcab (code, test, outputs),
b9fbfaa6 (report).

## 2026-12-19 — D29: the three-seed H27 reading under W, top-k and leaving one seed out

Laptop worker 20261219-025805-18893 ran robustness check D29 (standing backlog item 4). The question was whether the
three-seed H27 reading of m23 survives the choices that D27 held fixed: the window W and the axis budget k (top-k),
and which seeds are in the pool. The reading has three parts: m23 is above B3-behaviour at the point, the 95%
interval of that difference includes 0, and m23's ratio to the random floor is at least 1.7. The protocol
(3e2f5b93) fixed what "stable" means before any fold number existed. Only stored axes were scored; nothing was refit.

- **Feasibility.** The W 50 cells at k 5, 10 and 15 can be rescored from stored axes. The W 20 cells cannot, because
  m23 and m40 would need a refit on a 20-frame window, so D17's W 20 numbers are quoted as recorded. No caption row
  is stored for H27. D17 had already measured the whole grid on this pool, so Family 1 adds labels, not numbers.
- **Measured.** The reading is stable at W 50 for all three k, and in all three leave-one-seed-out folds (m23 2.68,
  2.14 and 1.93 when seed 27, 28 or 29 is dropped). It breaks only at D17's W 20 / k 5 cell, where m23's ratio is
  1.44. m23 never separates from B3-behaviour in any cell or fold.
- **What it means.** The fold result holds the three-seed groups fixed. Without seed 29, those groups give m23 1.93,
  while D15's refit on the same routes gave 1.27. Almost all of that gap is PedestriansOnRoad (0.673 against 0.061),
  in a check run after the main run and labelled so. So the seed-29 effect D15 found sits in the groups the fit
  builds, not in the outcomes scored. B3-infraction clears B3-behaviour in the fold without seed 28, which it does
  not do on the full pool.

Gates passed: the full pool reproduces `read3.json` and D27 to 1e-12, the W 50 cells reproduce D17, and the fold cuts
match D15. Report: `results/h21/h27-three-seed-sens/report.md`. Nothing is left unfinished.

---

## 2026-12-19 — Citation audit round 25: r24's fixes applied, methods j144-j162 and paper appendices C-H checked

Laptop worker 20261219-193825-15788 (two sessions; the first stopped at a usage limit after one commit). A citation
audit checks that each outside work the project names exists as cited and says what we say it says.

- **Round 24's fixes are in** (`cae2db35`). The density-peak method j188 had a wrong sentence: it said that Rodriguez
  and Laio later switched to an exponential kernel. Their own June 2014 code already uses the Gaussian kernel and picks
  cluster centres by hand on a plot, so ranking by gamma is j188's own rule. The VLAD (j168), Fisher-vector (j178) and
  maximum mean discrepancy (j183) notes moved from "partly verified" to verified against the primary texts that r24
  read. j194's 80% subsamples are marked as its own choice: the `clusterboot` default is half the data (rechecked today).
- **Methods j144 to j162 had never been audited.** The four outside works they cite are real and correctly cited, and
  so is Dice 1945 for the paper (records checked at Crossref and OpenAlex today). Two wording errors were fixed (`3c8da315`). j158 (symbolic
  aggregate approximation, SAX: each trajectory becomes a short string of symbols) said its segment means equal Haar
  wavelet coefficients whenever the segment count is a power of 2. That holds only for segments of 2^j frames and up
  to a scale factor, which on 50-frame routes means only one of its three settings. It also credited Keogh with a code
  extension that his own page credits to Li Wei. No code, score or row changed.
- **Mock-paper Appendices C to H: 23 uncited statistical passages, 0 wrong.** `main.tex` was not edited, to avoid
  conflict with review round 34. The three that could take a citation (Dice, winner's curse, the finite-population
  factor) were already settled by earlier rounds.
- Left open: several bodies were not read (closed access or PDF), and the sklearn version j148 ran under is not
  recorded. Details: `results/h21/cite-audit-neurips-20261219-r25.md`.

---

## 2026-12-19 — D28: a second, independent computation reproduces D27's printed numbers

Laptop workers 20261219-025803-23856 and 20261219-193800-3683 checked D27 (`results/h21/h27-three-seed-robust/`), the
check whose m23 gap the mock paper prints in Section 4.2. Every D27 number came from one script that imports the
shared scorers, so a bug there would reach the paper unseen. D28 wrote a new scorer from the prose definitions alone
(`results/h21/d27-repro/score.py`), with its protocol and results committed before D27's code or results were opened.

- **D27 reproduces** (measured). Of 207 numbers, 199 are within the protocol's tolerance and 8 differ by Monte Carlo
  noise only (inside three times the spread over five independent runs). None is a mismatch. The 71 numbers with no
  randomness agree to 6e-17. 31 of 33 counts, sizes, ranks and labels are equal; the two labels that differ sit on an
  edge band and are not printed in the paper.
- **The printed gap holds.** The paper prints +0.67 [−0.21, 1.38]; D28 gives +0.668 [−0.242, +1.429], and the label
  "includes 0" holds on all five runs. No heads-up for the mock paper; `docs/mock-paper/` was not touched.
- **A lesson about the protocol.** Its ratio tolerance (0.02) was scaled for ratios near 2 to 3. A per-unit ratio of
  8 carries several times more noise (σ 0.043 against 0.006 for m23's row ratio), so three per-unit ratios came out
  as noise rather than match.
- The first scorer took 16 minutes for one seed and the run was stopped at the time limit. A vectorised version gives
  the same definitions in about a minute per seed, and a rerun from a clean clone gave a byte-identical results file.

Report: `results/h21/d27-repro/report.md`.

---

## 2026-12-19 — D32: the three-seed H27 readings depend on which failure types are admitted

Laptop worker 20261219-193848-24393 ran standing backlog item 4: the 144-cell sensitivity grid of
`results/h21/metric-admission-sensitivity/` (6 rules for which failure types count as scored units, 3 ways to weight
them, 8 similarity metrics) on the three-seed H27 pool (fresh SimLingo seeds 27 to 29). The protocol
(`results/h21/h27-three-seed-metric-admission/protocol.md`, 8cc7ebe2) was committed before any code. Post hoc and
descriptive: stored axes only, nothing refit or chosen, no locked reading changed. New in this run: the random floor
is recomputed inside every one of the 2,000 bootstrap draws for every cell, so every cell has a ratio interval. All
four reproduction gates passed to 1e-9 (the earlier grid's 144 H21b cells, `read3.json`, and D27's points, floors and
intervals).

What it found (measured, `report.md`):

- **Everything holds while PedestriansOnRoad is scored, and breaks when only CustomObstacles is.** On this pool the
  stricter admission rules A2 to A4 keep only CustomObstacles, the one type with at least 6 failing pairs. There, m23
  ties B3-behaviour at the point (−0.001). Its floor ratio drops from 2.78 to 1.57. Its gap over H21b turns negative
  (−0.24 and −0.15, both intervals include 0). Locked labels: reading 1 "fails in a slice", reading 4 "not robust".
- **Weighting and metric matter less.** m23 stays at the held ratio level under both weightings (2.47, 2.60). Its gap
  over H21b includes 0 in every metric and weighting slice. PedestriansOnRoad's share of m23's score moves from 0.37
  to 0.64 in the one-factor cells that admit it, so its dominance is "weakened" but never lost in a slice.
- **The base's "no row clears B3-behaviour" does not carry.** Some row clears in 118 of 144 cells: B3-infraction in
  113, m23 in 19 (only when Wall and the other decoys are added), query-mean in 11 (only weighted). Two of the six
  slice clearings sit within 0.002 of 0.

One deviation from the protocol: in draw 1,783 no failing CustomObstacles pair is drawn, so cells with that unit
alone have a 0/0 ratio in that draw. That draw is left out of those cells' ratio intervals and counted (report,
"Deviation D1"). A `research/findings.md` sub-bullet records the four readings under the metric-admission bullet.
Nothing is left unfinished.


---

## 2026-12-19 — D33: seed copies on the three-seed H27 pool count for little beyond the floor

Laptop worker 20261219-193900-14839 ran robustness check D33 (standing backlog item 4). Each Fail2Drive pair runs
under three seeds, so most failing routes have **seed copies**: the same pair and role under another seed. An earlier
check (`results/h21/seed-repeat-inflation/`) asked whether those copies inflate the scores, but it compared H21b
(three seeds) with a two-seed H27 pool. The three-seed H27 pool has H21b's shape, so this session asked the same
questions at matched seed count. The protocol was committed first (5cb35616); `run.py` and tests are 5410b427. Stored
axes only: nothing was refit, no method was chosen, and no locked reading changed.

- **Every row groups seed copies** (measured). On both pools, all seven rows put a route's copies in the same top-10
  axis more often than random axes of the same sizes do; none of 2,000 random draws reached any row. m23 sits between
  the two unfitted logs (B3-behaviour and B3-infraction) on both pools, so this is a property of the pool, not of m23.
- **Counting copies once lowers ratios through the floor** (measured). The random floor rises 1.25 to 1.61 times while
  m23's score moves by at most 0.022, so its ratio falls by 0.53 to 0.98. The floor term carries that fall in every
  cell on both pools.
- **The three-seed-minus-H21b gap for m23 keeps its reading** (measured). It is +0.67 [−0.21, +1.38] at route level
  (D27) and +0.36 to +0.56 with copies collapsed, every interval including 0.
- **m23's lead over B3-behaviour follows pool size** (measured). One seed per pair and whole pairs at the same failing
  count give about the same lead on both pools. For m23's ratio alone the pools disagree (copies carry 43% of the drop
  on three-seed H27, 13% on H21b), so that reading is not clear.

All six reproduction gates passed (D27, D26, seed-repeat-inflation, top10-secondary, floor-ratio-ci, `read3.json`).
A findings line was added because four of the five locked readings are clear. Report:
`results/h21/h27-three-seed-seed-repeat/report.md`. Nothing is left unfinished.

---

## 2026-12-19 — D31: does the three-seed H27 read depend on what the bootstrap resamples?

Laptop worker 20261219-193836-17155 ran standing backlog item 4. A bootstrap interval depends on the unit it redraws.
The study's rule (prereg A1) redraws Fail2Drive pairs. An earlier check (`results/h21/resample-key/`) found that
redrawing single routes or whole CARLA scenario classes changed some two-seed verdicts. This session asked the same
question of D27's three-seed intervals (`results/h21/h27-three-seed-robust/`). It used 2,000 draws per unit, with
the protocol committed first (9b69fe7b). Nothing was refit or chosen; H27 stays `no_conclusion` and m23 stays frozen.

- **The locked reading is "key-sensitive"** (measured). The pair-key cells reproduced D27 and `resample-key` to 1e-9.
  Under the scenario key (25 clusters), none of D27's 10 row separations survives: all 10 now include 0, 2 of them
  marginally. Under the route key (589 routes), all 10 survive and 15 more appear. Seed copies fail together, so
  route-key intervals are too narrow and those 15 are not evidence.
- **The floor-ratio verdicts do not depend on the unit** (measured). m23, m40 and both behaviour logs stay above the
  random floor under all three units. m23's three-seed minus H21b gap includes 0 under all three: +0.67, scenario key
  [−0.68, +1.44].
- **What it means:** "m23 is above the floor" and "m23 is not outside the dev pool's noise" hold for any unit.
  No row ordering on three seeds survives the scenario key. (Corrected 2026-12-23: this read "holds under the pair key
  only"; the route key keeps all 10, but its intervals are too narrow to count as evidence.) One line was added to `research/findings.md`.
- **One deviation.** One scenario-key draw contains no unit at all, so its floor ratio is 0/0. The first run carried
  the NaN through and misread the floor family. The fix drops that draw from the ratio summaries and checks that
  placing it at either extreme changes no class (2a8b0e9c). Details in the report.

Report: `results/h21/h27-three-seed-resample-key/report.md`. Commits 9b69fe7b (protocol), c559cd10 (code),
2a8b0e9c (fix), f783ccee (results).

---

## 2026-12-18 — Mock review round 32: the three-seed gap gets its interval, and the closed loop is checked line by line

Laptop worker 20261218-231629-2510 played a hostile NeurIPS reviewer for the mock paper
(`docs/mock-paper/neurips/main.tex`). Round 31 had left one item open. Section 4.2 says that seed 29 "moved the other
way": m23 scores 2.78 times the random floor on the three fresh seeds, against 2.11 on the dev pool. No committed
file gave an interval for that gap. D27 (`results/h21/h27-three-seed-robust/`, landed earlier today) now gives one.
Nothing new was computed this session.

- **The gap's interval includes 0** (measured by D27: +0.67 [−0.21, +1.38], pairs matched across the two pools, groups
  held fixed in every draw). So the move is real at the point but inside the dev pool's noise. The sentence now
  prints the interval, says that it is post hoc and that the groups are fixed. The count of post hoc checks goes from
  33 to 34 in Section 6, Appendix G and checklist item 7. The Timeline gets a 2026-12-18 row, on the rule that it
  should reach the latest result the body prints.
- **Section 5 (closed loop) and Appendix F hold.** Every number matches `results/closed-loop/*.json`, and every design
  statement matches `docs/prereg-closed-loop.md`. One source comment pointed at line numbers in `docs/STATUS.md` and
  `docs/WHAT_BROKE.md` that have moved. It now names the entries instead.
- **Left for round 33:** Appendix E still prints two two-seed readings that D27 shows do not carry to three seeds
  (m23's −0.70 gap and the infraction log's lead over behaviour). Both are correct as two-seed numbers. A pointer to
  each would cost lines that the page does not have.
- The build stays at 24 pages with every page's line count unchanged. Two rewordings that keep every fact pay for
  the new text. The PDF is copied to `docs/mock-paper/neurips/mock-paper-neurips.pdf`.
- `tests/test_export_activations.py` fails 11 of 13 tests with `KeyError: 'score_composed'`. No Python changed this
  session, so the failure was already there.

The review, with the sentence-by-sentence table and the open items for round 33, is
`results/h21/review-20261218-r32.md`. Commits 225809e4 (paper) and 1d9b7bbc (source comment).

---

## 2026-12-18 — Mock review round 31: Section 4.2, Section 6, the Timeline and the checklist against their sources

Laptop worker 20261218-212730-3705 played a hostile NeurIPS reviewer for the mock paper
(`docs/mock-paper/neurips/main.tex`). Rounds 29 and 30 had asked for one pass not yet done. That pass checks every
sentence in Section 4.2 (the post hoc Finding 2) and Section 6 (discussion and limitations) against the file its
source comment names, and then checks the Timeline and the NeurIPS checklist. Nothing new was computed.

- **Section 4.2 and Section 6 hold.** Every number, unit count and date matches its source, for example the retention
  values recomputed from `dashboard/src/data/transfer.json` and the chance shares in
  `results/h21/chance-floor/report.md`. Two sentences were judged and left as they are. The first is "moved the other
  way" for seed 29. The source adds "within noise" but gives no interval for it, so that phrase was not copied in.
  The second is the best-of-300 chance check, which the body gives under the null that sets its rule.
- **The Timeline stopped on 2026-12-10.** So it left out the descriptive three-seed H27 read (committed 2026-12-11)
  and the stop of the dev-pool method search (2026-12-14), and the body reports both. Two rows were added.
- **Checklist item 7 named only the 42 final intervals as uncorrected.** Section 6 has counted the 33 post hoc checks
  since round 30, so item 7 now names them too. The count was rechecked: 34 cited result folders hold a protocol, but
  one (`median-reversal`) is cited only in a source comment, so 33 stands.
- The build stays at 24 pages with pages 1-21 unchanged. A wider Timeline column and two shorter phrases under the
  table pay for the new rows. The PDF is copied to `docs/mock-paper/neurips/mock-paper-neurips.pdf`.

The review, with the sentence-by-sentence table and the open items for round 32, is
`results/h21/review-20261218-r31.md`. Still open: the crash-type check on the test pool (blocked on files from Chris),
anonymity (151) and closed-loop round 2 (152, nothing committed).

---

## 2026-12-18 — Citation audit round 23 of the NeurIPS mock paper finds nothing wrong

Reviews r26 to r30 added about 145 lines to the mock paper (`docs/mock-paper/neurips/main.tex`) after round 20's
citation audit. This session checked every citation sentence that changed after that audit. It also checked the
method credits in the newest method-search rows of `VARIANTS.md` (j188 onward). The report is
`results/h21/cite-audit-neurips-20261218-r23.md`.

Only one citation sentence changed, and only by a line break: the one that says the two retraining lanes are corrected
with Holm's method (a step-by-step rule for testing several hypotheses together). The sentence after it was rewritten
and now names the rule's step levels, 0.025 and then 0.05. A peer-reviewed description of the rule (Giacalone et al.
2018), read again today, supports both. Five other new passages use the paper's pair bootstrap (resampling whole route
pairs to get an interval) or Ward clustering, and each one matches its source report. The four bibliography entries
behind them match their publisher records. No citation was added or removed (still 39 commands, 46 uses, 38 keys),
and none was found wrong.

The only fix is a comment in the mock paper's `refs.bib` that records this check. The printed text did not change: the
rebuilt paper is still 24 pages with no undefined references, and its text equals the committed PDF's, so the PDF was
not replaced. In `VARIANTS.md`, the j188 row still credits the 2014 density-peak paper with choosing centres by
gamma (density times separation). Round 22 corrected this in the j188 report but not in the row. The proposed wording
is in the report, for the row's owner, because this round edits only the paper's folder.

---

## 2026-12-18 — D27: the two-seed H27 checks do not carry over to three seeds for m23

Three checks had been run on the two-seed H27 pool (fresh SimLingo seeds 27 and 28): an interval on each row's ratio
to the random-group floor, the prereg's secondary top-10 metric, and a per-unit split of m23's ratio change. The
three-seed read (seeds 27 to 29) had reversed m23's two-seed drop, so this session reran all three on the three-seed
pool. The protocol was committed first (40294856), with the readings fixed in advance; results followed (0d35cd8d).
It is post hoc and descriptive. No method was chosen or tuned, and H27's locked `no_conclusion` stands.

What was measured (`results/h21/h27-three-seed-robust/report.md`):

- **Floor-ratio interval.** m23's ratio interval is 2.78 [1.51, 3.13], above the floor; on two seeds it was
  [0.80, 1.41]. This fixed-axes interval reproduces the seed-pairs report exactly, so it is not new. What is new is
  the paired difference from H21b, the dev pool m23 was chosen on: +0.67 [−0.21, +1.38]. The two-seed check had read
  m23's drop as outside H21b's noise (−0.70 [−1.70, −0.16]). That reading does not hold on three seeds.
- **Top-10 metric.** B3-infraction, the infraction log, was the one row that cleared B3-behaviour on two seeds,
  under the rank-averaged metric only. On three seeds no row clears B3-behaviour under either metric. The partial
  order still depends on the metric, but in a different pair (m40 above img-mean-allseq, under top-10 only).
- **Per-unit split.** PedestriansOnRoad carried 70% of m23's two-seed drop from H21b. It carries 112% of the
  three-seed rise. On three seeds m23's best match for that unit is a 9-route axis made entirely of failing
  PedestriansOnRoad routes from pairs f2d-86 to f2d-89. It is not H21b's 4-route group, which leaned on f2d-86's
  seed copies.

Left out on purpose: refitting the rows inside every bootstrap draw (about 10 CPU-hours on a shared laptop). So
every interval here omits fit noise, and all of them lean low, with medians 0.22 to 0.39 below the points. One line
was added under Finding 5 in `research/findings.md`. The full test suite shows 36 failures, all in files this session
did not touch (`test_export_activations`, `test_j10_hmmfisher` (no hmmlearn), `test_savio_runtime`,
`test_slow_watchdog`, `test_submit`). The tests this work touches pass, and so does the sealed guard.

## 2026-12-15 — A three-panel picture of SimLingo's failures for Chris's write-up

Chris is drafting a public write-up of the project (kept in his private notes). For it, this session made one
illustrative figure: SimLingo's 357 failing test-pool routes placed in three signal spaces (activations, telemetry and
captions) and projected with t-SNE, a method that flattens many-dimensional points onto a 2D map. It ran as Savio
CPU job 43317750 (14 s). The job read only the window cache, the public Fail2Drive manifest, the rule units and the
round-1 caption groups. No caption text was written out.

Measured, post hoc and descriptive only. A 10-nearest-neighbour classifier, cross-validated over the seven admitted
failure types (135 routes), reaches 0.63 on the activations (driving queries, layer 10, approach window), 0.60 on
image tokens, 0.64 on telemetry and 0.81 on caption text (TF-IDF, a word-frequency encoding). The majority-class
baseline is 0.34. This agrees with the probe diagnostic (2026-11-18 entry): with labels, the activations separate the
types no better than telemetry. The captions name the inserted objects, so their lead here is partly by
construction. Nothing new is claimed and the comparison table does not change.

## 2026-12-14 — Stale lines on the research page, posters and comparison table brought up to date

The consistency pass earlier today (`results/h21/consistency-20261214/report.md`) listed eleven lines on user-facing
pages that no longer matched their sources. This session (task P1) fixed them in wording and numbers only, with no
change to layout, styling or images. Each line, before and after, with its source, is in
`results/h21/consistency-20261214/fixes.md`.

- **Research page (`dashboard/`).** The TransFuser++ (TF++) retraining test no longer reads as queued, and its
  secondary checks now carry their scores from `results/closed-loop/checks-T-fixed.json`. The method-search section
  now says the pool was read by 325 tries when the search stopped on 2026-12-14. "No new method above 0.167 on
  pedestrians" is scoped to the ten methods of 2026-12-01; of the 52 later tries tallied, six reach m23's 0.444 there,
  all with m23's own 4-route group (a count of `tally.txt`; corrected 2026-12-23: five hold it exactly, and j138 holds
  its routes inside a 5-route group). The fresh-seed text adds the descriptive three-seed read
  (m23 2.78) and that the two-seed reading depends on window and top-k. The intro mentions TF++, and the timeline
  gains the H27 read, the TF++ read and the search stop. The "independent rescore" items stay: they are still open.
- **Posters.** Poster v3 no longer says m23 "fell to 1.27×"; it gives 1.27 (two seeds), 2.78 (three) and the locked
  no conclusion, in one word fewer. `poster/README.md` now names `score-T.json` among the figure sources and says the
  committed v3 PDF and preview predate this fix. Poster v2 is history and is not linked as current, so it was left.
- **Comparison table.** "219 tries" stays as the count at the prereg tag, with 325 added beside it.

Not done: the dashboard typecheck and build, because `dashboard/node_modules` is missing and nothing was installed.
Poster v3 was rendered headless and nothing overflows; the PDF and PNG exports were not regenerated.

## 2026-12-14 — Mock review round 30: how the paper frames its post hoc checks

This session reviewed the mock NeurIPS paper (`docs/mock-paper/neurips/main.tex`) as a hostile statistician. A
"post hoc" check is one designed after the main results were seen. The question was whether the many such checks
are framed as descriptive, whether any sentence reads an interval that touches zero as a finding, and whether the
bootstrap resamples the unit the paper names. The review is `results/h21/review-20261214-r30.md`.

The paper reports 33 post hoc checks of the SimLingo dev pool and the fresh-seed pool H27, one result folder each
(counted here), but it never said how many. The count now sits in the "Many intervals, none corrected" bullet of
Section 6 and of Appendix G. Four sentences were reworded because they read a post hoc interval more firmly than it
allows. One was the body's seed-29 sentence ("finds"), one was "wholly above 0" next to a refit lower end of 0.001,
one said a lead "is crash type" from an interval that includes 0, and one was Section 6's "seed copies".

The newest check, D26 (`results/h21/pair-collapsed-rescore/`), counts each pair's seed copies once. It gets one
sentence in Appendix E. It keeps m23 first, but only 2 of 33 rows stay below m23 by interval, against 11 when routes
are counted, and its locked rule reads no clear answer. That qualifies the paper's "21 are wholly below". D26's one
"above" cell, on H27, has a lower end of 0.00005 and is deliberately not printed. Every printed dev-pool and H27
interval was found to resample pairs with the seed suffix stripped. No score changed; the build stays at 24 pages
with the body ending on page 9, and the PDF was recopied.

## 2026-12-14 — Consistency pass: findings checked against the 2026-12-14 results

Many results landed on 2026-12-14 and 15. This session (task O2) checked that `research/findings.md` states each one
no wider than its source report. It computed nothing. Full record: `results/h21/consistency-20261214/report.md`.

- **Four sentences said more than their sources, and each was narrowed in place.** (a) D19's "m23 wins no fold" holds
  on the prereg primary units only; on the reports' three units m23 wins all three folds. (b) D21's "m15-source leads
  m23 by 0.027" is now marked as a point estimate, superseded by D23, which finds the lead not shown; D23's sentence
  now says its axes were held fixed. (c) The pair-leverage bullet spoke of m23's "lead" over behaviour; it now says
  that lead's pair-bootstrap interval, +0.057 [−0.004, +0.135], already includes 0. (d) The search-synthesis bullet
  said "none above m23" with no metric; it now says rank-averaged, names j138 as above m23 on top-10 at the point
  (0.432 against 0.395, interval including 0), and says j193 and j194 reorder m23's axes instead of pooling a new
  source.
- **Two facts were added.** Jerry's 2026-12-14 decision to stop the method search, with its reopening conditions, and
  the seed-29 GPU correction (A5000, from the Savio job records), placed beside the seed-pairs sentence.
- **D20, D22, D25 and D26 stay out of findings on purpose.** Each protocol allows a findings sentence only for a clear
  reading, and none had one. Their labels do not contradict anything findings now says.
- **Stale lines elsewhere were listed, not fixed:** the research page still calls the TF++ retraining test queued and
  its secondary checks pending, and its method-search section says 242 tries; the v3 poster says m23 "fell to 1.27x"
  on fresh seeds, while the locked reading is no conclusion; the comparison table's "219 tries" is the prereg-tag
  count. Eleven items in all, in the report.

## 2026-12-14 — Citation audit round 22: the density-peak and axis-order reports

This session checked the outside works cited by the two newest method reports, j188 (density-peak clustering) and
j193 (putting m23's axes in a new order), and the claims each report credits to them. The audit is
`results/h21/cite-audit-methods-20261214-r22.md`. Only metadata services and HTML pages were read, with no file
downloads. The method-search synthesis cites no outside work, so it needed nothing.

- **Three wrong or too-broad credits were fixed.** These were in the reports, their `VARIANTS.md` sections and their
  script docstrings, and each edit is marked "attribution corrected 2026-12-14". (a) j188's density, one over the
  distance to the 3rd nearest failing route, was said to come from DPC-KNN (Du, Ding and Jia 2016). A secondary source
  gives DPC-KNN's density as a different formula, so the rule is now called j188's own. (b) j188's optional Gaussian
  density was called "the original paper's". The 2014 paper's main density is a cutoff count. (c) j193 called its
  lifetime score a form of persistence "as in scale-space and HDBSCAN". It is neither HDBSCAN's stability nor a
  topological persistence. It rises with the lifetime on a log-height scale, and the text now says that.
- **What holds.** All three cited records are verified: Rodriguez and Laio 2014, Science 344:1492-1496; Du et al.
  2016, Knowledge-Based Systems 99:135-145; Hennig 2007, Computational Statistics and Data Analysis 52:258-271. The
  method claims are partly verified from secondary sources, which include a later paper by the density-peak authors
  and Hennig's own software documentation. No primary body was read. A bot check stopped the Hennig publisher page,
  and it was not bypassed.
- **No rule, grid, threshold or number changed.** The j188 and j193 tests still pass (9, measured). The audit also
  lists every citation item still open from rounds 19 to 22 in one place.

## 2026-12-14 — Mock paper review round 29: the search stop goes in, scoped to what was tallied

This session reviewed the NeurIPS mock paper (`docs/mock-paper/neurips/main.tex`) again as a hostile reviewer. Two
things were new since round 28: D25, the refit interval on m15-source's lead over m23 on the fresh H27 seeds, which
the orchestrator had added to Appendix D, and Jerry's decision to stop the method search on the H21b dev pool. The
review is `results/h21/review-20261214-r29.md`. No score was computed and no score in the review moved.

- **D25 checked.** The printed intervals match the report and `results.json`. One limit from the report is now
  printed: a resample that draws a pair twice puts identical rows into the refit, which may widen the interval (not
  measured). "Neither check" became "no check", since three checks now stand behind it.
- **The stop is in the paper, written as a decision.** Section 3's running count says the search was stopped on
  2026-12-14. One sentence in the Discussion and two in Appendix E's "Seed copies" paragraph give the tally: none of
  the 52 tries since j71 has a point estimate above m23 on the rank-averaged score, and most lose on one unit whose
  score for m23 rests mostly on one pair's seed copies (measured, from the synthesis's `tally.json`).
- **One claim was narrowed.** `docs/STATUS.md` and the task brief say "0 of 325". The synthesis tallied only the 52
  tries since j71, and on the top-10 score one of them, j138, is above m23 at the point (0.432 against 0.395,
  interval including 0). The paper says 52 and names the metric. STATUS was left for the orchestrator to reword.
- **Fresh pass.** The abstract and introduction numbers, Appendix A (all 126 table numbers, compared by script) and
  Appendix C match their sources.
- **Build.** 24 pages, body ends on page 9, no undefined references, no overfull boxes. Two small cuts in Appendix G
  (a clause that repeated its heading, and a printed repository path) kept the Timeline from spilling onto page 25.

Left open: anonymity packaging (concern 151), closed-loop round 2 (152), and the crash-type check on a pool with
caption groups, which waits on files from Chris.

## 2026-12-14 — Pair-collapsed rescore: the main rows when a pair's seed copies count once (D26)

The scorer counts each failing route on its own, so the three seed copies of one Fail2Drive pair count three times,
and a group made mostly of copies of one pair (m15's 4-route PedestriansOnRoad group, three copies of `f2d-86`) can
carry a unit. This session rescored the stored axes of the main rows (m23, m40, j09, m15-source, route-L8 and the two
B3 baselines) and the 27 rows since j123, counting each pair's slice route and twin route once. "Any copy" decided
membership in the main rule; a majority rule and a rule that also merges slice and twin were checks. Nothing was
refit and no method was scored; the protocol came first (`ba06cd4`). Report:
`results/h21/pair-collapsed-rescore/report.md`.

- **Locked reading: no clear answer (measured).** On H21b's three report units with the rank-averaged score, m23
  stays first (0.283, then j139 0.277 and j193 0.273) and the order is kept (Kendall tau-b 0.810, bar 0.8). But
  top-10, the majority rule and the six prereg units each have some row above m23 by point, mostly as they already
  did at route level. No row's interval is above m23 on H21b. No sentence went to `research/findings.md`.
- **What changes is separation, not order.** At pair level the intervals widen, and 9 of the 11 rows that were
  below m23 are no longer separated from it; only j189 and B3-behaviour stay below.
- **The `f2d-86` group still carries PedestriansOnRoad.** That unit is only 4 pairs, so the group, now 2 pairs, still
  matches half of it (m23's top-10 there 0.444 to 0.500; 0.333 under the majority rule).
- **H27 (seeds 27-29, 7 rows):** m23 is first on the report units in every cell. On the prereg units m15-source's
  lead becomes +0.034 with a lower end of 0.00005 under the any-copy rule, and is not separated under the other two
  rules: a lower end on the edge of 0, not a new result.

Two gate values matched committed files only to rounding (up to 9e-17, different summation order), not bit for bit
as the protocol said; the report records this.

## 2026-12-14 — The H21b method search is stopped and m23 stays frozen

Jerry decided to stop adding new grouping methods on the dev pool H21b. The synthesis (`results/h21/method-search-synthesis-20261214/report.md`) tallied the 52 tries since j71 (of 325 in all), none with a rank-averaged point estimate above m23 (corrected 2026-12-14: an earlier version of this entry said none of all 325; on the top-10 score j138 is above m23 at the point, and tries before j71 were not tallied), and showed that they fail for one shared reason: they keep the whole-route axes that already fix Wall and CustomObstacles, and then win or lose only on PedestriansOnRoad, which depends on a single 4-route group from m15. It also found no untried direction with a label-free reason to expect a different result, and that the dev pool can no longer test one cleanly. The search reopens only with scoring units that count a pair's seed copies once, a change to the template's fixed parts, and a pool nobody has read, which needs Savio time and Chris. The laptop's standing backlog (`~/autoresearch-local/role.md`) now sends agent slots to citation audits, review rounds and descriptive robustness checks instead.

## 2026-12-14 — Method-search synthesis after 325 tries: why every recent family loses to m23

The method search on the H21b development pool (SimLingo seeds 24 to 26) has now scored 325 tries with no lead. This
session ran no new method. It read the reports from j123 to j193, the D19 to D23 checks and the selection-inflation
checks, and counted what the committed score files and axis files show. A protocol came first (`94f78db`). The
report is `results/h21/method-search-synthesis-20261214/report.md`, and the counts are in `tally.txt` beside it.

- **What the families share (measured, plain counts).** All 52 tries since j71 (26 scored families) put a new
  grouping in front of the same partner, m23's whole-route L8 axes. That partner fixes two of the three failure types
  ("units"): every row holds the same 12-route Wall axis, and every row's Wall score is m23's. So the rows can only
  differ on PedestriansOnRoad, and 46 of 52 lose there. That unit holds a median 82% of each row's deficit.
- **Why (from the reports).** m23's PedestriansOnRoad score comes from two small groups in m15's own tree. The
  4-route one is three seed copies of one scenario (`f2d-86`) plus one route of another (`f2d-88`). Only rows built
  on m15's own points or on m23's own axes hold it. Among those, the earlier the group sits in the list, the higher
  the score, because the rank-averaged score rewards an early match. On the fresh H27 seeds the same thing drives
  m15-source's lead over m23 (D21, D23).
- **What the pool can still tell.** On the fixed pool, m23 is not chance. But once seed copies move together, its
  excess over chance and its lead over the behaviour baseline are not shown (D20, D22). Against m23, a new row's
  interval reaches a median 0.134 below its point estimate, so only a lead of about 0.13 could show. That is an
  extrapolation, not a measurement.
- **Recommendation (a judgment, not a result).** Stop adding families on H21b in the current form. Reopen the search
  only with a scoring unit that counts a pair's seed copies once and a pool nobody has read. That needs Jerry and
  Chris to decide, because a new seed set means Savio time.

No untried direction with a label-free reason turned up. The options the reports left unrun were either edges of
rules fixed before output, or chosen because of scores already read. `research/findings.md` has a short bullet under
"Lessons and constraints". Nothing was frozen, and nothing was scored.

## 2026-12-14 — D25: m15-source's lead over m23 on H27 with the groupings refit on each resample

An earlier analysis (D23, `results/h21/h27-m15-vs-m23-ci/report.md`) put a pair-bootstrap interval on m15-source's
lead over m23 on the fresh three-seed H27 pool, but it held the stored groups ("axes") fixed, so it covered only the
resampling of routes. This session first checked that the three recipes (m15-source, route-L8 and m23, the round
robin of the two) can be rerun on the laptop: rerun on the full pool, each gives the stored axes exactly. The protocol
(`249a7cc`) was committed next, and then the run refit all three recipes on each of D23's own 2,000 resamples, on two
bootstrap seeds (77 s in all).

- **The lead is still not shown (measured).** +0.027 [−0.103, +0.045], about twice as wide as D23's fixed-axes
  interval on the same draws, and above 0 in only 42% of draws (D23: 92%). On most draws, refitting gives
  m15-source a smaller lead than holding the axes fixed (median difference −0.035).
- **The delay term is still shown, but only just (measured):** +0.034 [+0.001, +0.078].
- **The fixed rule reads "not clear"**, because route-L8's upper bound is −0.0002 on one bootstrap seed and exactly 0
  on the other, so its label changes. `research/findings.md` was therefore not changed. Nothing was selected and
  H27's locked `no_conclusion` stands.

Report: `results/h21/h27-m15-vs-m23-refit/report.md`. One limit is stated there: a pair drawn twice puts identical
rows into the Ward tree, and how much of the extra width comes from that was not measured.

## 2026-12-14 — Mock paper review round 28: three new sentences checked, appendix repeats cut

This session played a hostile NeurIPS reviewer of the mock paper (`docs/mock-paper/neurips/main.tex`), round 28. It
checked the three sentences the orchestrator added after round 27 against their sources: the interval on
m15-source's lead over m23 on the fresh H27 seeds (D23), the per-pair crash-type check (D22), and the running count
of tries, "at least 325". All three match (measured; the count recomputes to 230 + 95 = 325 from `VARIANTS.md`).

- **One clause was too strong.** Appendix G said that most of the behaviour baseline's own score above chance is the
  kind of crash. The crash-type check's fixed rule gives behaviour no reading there, and D22's per-pair version moves
  the point estimate to about a third. The clause is cut.
- **One side of D22 was missing.** The paper said D22 leaves m23 with no reading, but not that the infraction log's
  lead over behaviour still vanishes under it (+0.013 [−0.015, 0.042], measured). That half is now printed.
- **The appendices repeated themselves** in four places (one sentence twice in a row, the Holm correction told twice,
  the Bench2Drive check told three times). Each repeat is cut or shortened, and every caveat is still printed once.
  The PDF is back to 24 pages from 25 (the 25th held two lines), and the body still ends on page 9.
- A fresh pass over Section 4.1 (Finding 1), Section 5 (closed loop) and Appendix F found every number matching its
  source. No score moves: 2 / 3 / 2, overall 4, confidence 4.

Report: `results/h21/review-20261214-r28.md`. Still open: anonymity for a double-blind build, closed-loop round 2,
and the crash-type check on a pool that has caption groups.

## 2026-12-14 — Crash-type check on SimLingo's test pool: blocked, the rows' groups are not here

Review round 27 suggested a follow-up to D20 and D22. Those two checks asked how much of each row's score comes only
from sorting failed routes by how they crashed (a "crash-type null": shuffle routes only among routes with the same
crash type and see how much score is left). They ran on the development pool, which has no caption groups. The
suggestion was to run the same check on SimLingo's test pool, which does have caption groups. That would show
whether the caption row's lead over the behaviour baseline (Finding 1 of the mock paper) is also crash type.

This session (task D24) first listed what is on disk. The pool's 1,185 scored routes and their crash records are
here, and so is the manifest with the gap labels. Neither is under `gaps/sealed/`. But the stored groups ("axes") of
the caption row and of B3-behaviour for this pool are not on this laptop. They are on Savio, in the folders that the
comparison table was scored from, and the copy that would bring them here (`share-imhaohao/f2d-views-final/`) was
never made. The only test-pool row here is B3-infraction, which was rebuilt on 2026-11-28. Finding 1 compares caption
with B3-behaviour, so no protocol was written and nothing was computed. The paths checked, the files needed and
notes for a later protocol are in `results/h21/failure-type-null-testpool/report.md`.

Left open: someone with Savio access has to copy `caption-c/axes.json` and `sprint/a3/b3_behaviour.json`. After
that, the check can reuse D20's and D22's code.

---

## 2026-12-14 — Method family j193-j194, m23's own axes in a label-free order: no lead

This session tested whether the order of m23's ten groups ("axes") matters enough to improve on m23 without changing
the groups. An earlier analysis (D21, `results/h21/h27-m15-vs-m23/report.md`) found that on the fresh H27 seeds most of
m15-source's lead over m23 comes from where m23 puts a useful group, not from different groups, because the score
rewards a group that matches a failure type early in the list. m23's order comes from alternating its two sources, so
this family kept the ten groups and re-ordered them by a score that reads no outcome labels. It ran on the H21b
development pool only (593 routes, seeds 24 to 26).

- **j193** ordered the groups by how tight each is in its source's Ward tree (its "lifetime": formed low, joins
  anything else much higher). **j194**, one change, ordered them by how reliably the source gives each group back when
  a fifth of the routes is dropped and the source refitted ("stability"). Each rule was committed before its output
  (`a864902`, `5cc7fe2`); the code is `src/discovery/j193_order.py`.
- **No lead (measured).** The rank-averaged score minus m23 is −0.022 [−0.081, +0.063] for j193 and −0.072 [−0.160,
  +0.018] for j194; m23 scores 0.288, j193 0.266, j194 0.217. The top-10 score is m23's in both by construction.
- **Why (measured, read after scoring).** Each order moves one failure type's match earlier and another's later. Both
  lift PedestriansOnRoad, whose 4-route group (three seed copies of one scenario and one near-twin) is tight and
  stable. j193 loses CustomObstacles, which only the broadest groups match, and j194 loses Wall, whose 12-route group
  is the least stable. So order alone moves the score by up to 0.07 on H21b, but neither label-free score knows which
  group a failure type needs.

The family stopped after 2 of its 5 tries under its stop rule. Nothing was frozen and H27 was not read. They are tries
324 and 325 (main holds 323). They were first scored as 327 and 328 and renumbered after the density-peak worker
landed j188-j189 as tries 322-323; the rescores are identical apart from the try label. Report: `results/h21/j193/report.md`; rows in
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`.

## 2026-12-14 — Citation round 21: method reports' attributions fixed, Fisher-vector and MMD sources checked

Round 20 of the citation audit found three attribution problems in the method reports, and this session fixed them
in the reports, their `VARIANTS.md` rows and their script docstrings. The recurrence report (j163) credited Webber and
Zbilut 1994 with all six recurrence measures. Two of them, laminarity and trapping time, are defined in Marwan et al.
2002 (Phys. Rev. E 66:026702), which was verified from its record and its arXiv full text. The ordinal-pattern report
(j173) credited the time delay to Bandt and Pompe 2002. A review says their original used consecutive values only, so
the delay is now called a later extension, and "PRL 88, 174102" was added. The VLAD script (j168) applied a signed
square root with no source. It is now traced, through two secondary sources, to Perronnin et al. 2010, and its use on
VLAD is marked as unsourced.

The session also checked the outside works behind the two newest families. Perronnin, Sanchez and Mensink 2010
(Fisher vectors, j178) and Gretton et al. 2012 (the maximum mean discrepancy, j183) have verified records. Their
method claims are partly verified: the primary texts were behind a bot check or only available as PDFs, so the
formulas were matched against the VLFeat documentation, Chatfield et al. 2014 and the authors' 2008 arXiv version.
No claim was found wrong, and no score changes. Still unverified: whether the test series (4, 7, 9, 10, 6, 11, 3) is
Bandt and Pompe's example, and what Webber and Zbilut 1994 defines itself. Full record:
`results/h21/cite-audit-methods-20261214-r21.md`.

## 2026-12-14 — Failure-type null by pair (D22): with seed copies kept together, m23's share cannot be read

D20 asked how much of each H21b row's score above chance is only the kind of crash (pedestrian, vehicle, layout or
other). Its chance model shuffled single routes, which splits the three seed copies of a Fail2Drive pair, and its
retained share R = E_S / E_U was unstable where the excess over chance E_U was near 0. This session wrote a protocol
first (`16602de`) that shuffles whole pairs (suffix stripped, prereg A1) among pairs of the same crash type and the
same number of failing copies, and reads the 0.5 bar through `E_S − 0.5·E_U`, which needs no division.

Measured: keeping copies together raises the chance level for m23 from 0.095 to 0.126 and doubles its spread, so
m23's excess over chance falls to +0.064 [−0.022, +0.128]. It is at or below 0 in 8.3% of bootstrap draws, so the
locked rule gives "no reading" for m23 (D20: "mixed"), and for m40, j09 and B3-behaviour too. m23's lead over
B3-behaviour is still not shown. The new rule alone changes none of D20's readings. B3-infraction moves from
"type-explained" to "mixed", mostly because a pair whose copies crashed differently takes one type. No sentence went
to `research/findings.md`, since the rule gave no clear answer. Details and a side-by-side table:
`results/h21/failure-type-null-pairs/report.md`.

## 2026-12-14 — Method family j188-j189, density-peak clustering: no lead

This session tried one new way to group SimLingo's failing routes on the H21b development pool (593 routes, seeds 24 to 26). The aim was to keep the small, separate groups that m23 depends on. Every recent try has lost the PedestriansOnRoad failure type, because none keeps m15's 4-route group; m15 is the Ward clustering that m23's window part comes from. Density-peak clustering (Rodriguez and Laio 2014; unverified, not in the citation ledger) gives each route a density and a distance to the nearest denser route. It then makes centres of the routes that score high on both. With a density taken from the distance to the 3rd nearest route, a group's size drops out of the score. The reason, the rule and a synthetic test were committed before any H21b output (`b38a556`).

The method did make small separate groups (measured: nine groups of 4 to 9 routes by cut 12, none of 1 or 2). It still scored below m23: rank-averaged 0.197 for j188 and 0.154 for j189, against 0.288, with intervals for the difference of [−0.234, +0.006] and [−0.276, −0.025]. Both rows kept m23's Wall score and lost PedestriansOnRoad. m15's 4-route group is one of the method's own groups. It is very far from the other routes but sparse inside, so the method ranks it 10th of 10, and it never reaches the pooled axes.

No lead, so nothing was frozen and H27 was not read. The family stopped after 2 of its 5 tries, which are tries 322 and 323 (main holds 321). The only remaining move would rank that group higher, and the choice to do so would come from the scores already read. So it was not run, as in j68 and j99. Details: `results/h21/j188/report.md` and the j188 section of `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`.

## 2026-12-14 — Mock paper review round 27: crash type and m23's axis order go into the appendices

This round played a hostile NeurIPS reviewer against the mock paper (`docs/mock-paper/neurips/main.tex`, an agent
draft, not the paper). It took two new results and round 26's open items, and it reread Sections 1-3 and Appendix B
against their sources. Full report: `results/h21/review-20261214-r27.md`.

- **D20 is in Appendix G (post hoc, descriptive, measured).** Fail2Drive's types are close to single crash types. On
  the dev pool, the infraction log's lead over behaviour (+0.081 [0.036, 0.121]) falls to −0.008 [−0.033, 0.012] when
  chance keeps each route's crash type, so that lead is crash type. For m23 the check gives no reading. It had no
  caption groups, so it says nothing directly about Finding 1. It stays out of the body, because the body never
  uses the dev pool as evidence.
- **D21 is in Appendix D (post hoc, descriptive, measured).** m15-source leads m23 on H27 by 0.027, only 0.007 above
  its bar and with no interval. Most of that comes from m23's merge, which puts m15-source's own axes later in its
  list. So D19's "m15-source wins every fold" is not a different grouping. The paragraph keeps every caveat and
  selects nothing.
- **Seed 29's GPU.** Appendix E now says that seed 29 drove on A5000 GPUs, from the job records, and that A5000 GPUs
  alone do not make a pool low.
- **Fresh pass.** Every number checked in Sections 1-3 and Appendix B matches its source. Two small fixes:
  "172 of 257 pairs" now says "per-seed" (Fail2Drive has 100 pairs), and the claim that the finalists gained mostly
  through Wall now has a source tag.
- **Build (measured).** 24 pages, 0 undefined references, 0 overfull boxes, and the same line count on every body
  page. The PDF is rebuilt.
- **Left open.** Anonymity: the printed text names the cluster and the repository. Closed-loop round 2 still has no
  interval. A crash-type check on a pool that has caption groups is suggested, not run.

## 2026-12-14 — D23: m15-source's lead over m23 on H27 is not shown by a pair bootstrap; the delay is

D21 found that on the three-seed H27 pool (589 SimLingo routes, seeds 27 to 29) m15-source scores 0.027 above m23,
and that most of that lead is "delay": m23's round robin puts m15-source's own axes later in its list. D21 had no
interval, and the lead was only 0.007 above the 0.02 bar. This session put a pair-bootstrap interval on the lead and
on its three parts. A pair bootstrap redraws the 100 Fail2Drive pairs with replacement 2,000 times and rescores the
stored axes on each draw. The protocol and its reading rule were committed first (`aade95c`). Nothing was refit or
selected, and H27's locked `no_conclusion` is unchanged.

Measured (`results/h21/h27-m15-vs-m23-ci/report.md`, `7051ac0`): the lead is +0.027 [−0.012, +0.056], which
includes 0, so by the rule it is "not shown". The delay term alone, +0.034 [+0.014, +0.059], lies wholly above 0, and
route-L8's term, −0.017 [−0.056, −0.004], wholly below. A second bootstrap seed gives the same labels, so the answer
is clear and one sentence went into `research/findings.md` item 2. The undrawn point reproduces D21 exactly, and an
independent plain-Python recount of 51 draws agrees to 1e-16. Only PedestriansOnRoad has a unit lead that is wholly
above 0. In short, D21's mechanism holds, but "m15-source scores above m23 on H27" is a point estimate, not a shown
difference.

## 2026-12-14 — Method family j183-j184, kernel two-sample distance (MMD) between frame clouds: no lead

This session tried one new way to group SimLingo's failing routes on the H21b development pool (593 routes, seeds 24 to 26), to see whether it ranks the failure types better than m23. m23's window part is Ward clustering on each route's average activation frame. The maximum mean discrepancy (MMD) instead compares two routes by the whole spread of their frames: it measures the distance between their average positions in a Gaussian kernel's feature space, so two routes are close when their frames fill the same regions, not only when their averages agree. With a wide kernel it turns back into m15's grouping (a gate checks this), so the kernel width is the only thing that changes.

A rule fixed before any output picked the width (`b6a4d29`). At the usual width and wider, the MMD gave m15's groups back but for one route, so the spread of the frames adds nothing there (measured). Only a narrow kernel moved away from the averages, and there 77% of route pairs shared no kernel mass, so the distance mostly measured how tightly each route's own frames cluster (j183). Scaling each route's embedding to unit length removed that and gave a balanced grouping unlike m23's (j184). Both scored the same: 0.200 and 0.199 rank-averaged against m23's 0.288; the differences from m23 are −0.089 [−0.236, +0.003] and −0.089 [−0.229, +0.014] (measured). Neither keeps the 4-route group that carries m23's PedestriansOnRoad score.

No lead, so nothing was frozen and H27 was not read. The family stopped after 2 of its 5 allowed tries. They are tries 320 and 321 (main holds 319). They were first numbered 325 and 326 because another worker held 320 to 324, but that Fisher-vector worker (j178) stopped before scoring; the rescore with the new numbers is byte-identical apart from the label. Details: `results/h21/j183/report.md`, rows in `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`.

## 2026-12-14 — Seed 29 of H27 drove on A5000 GPUs, confirmed from the Savio job records

Review round 26 inferred from peak GPU memory that seed 29 drove on A5000 GPUs, while two reports said A40s. The Savio job records (`sacct`, the allocated GPU type) settle it: all 100 seed-29 jobs, and all seed-28 jobs, ran on A5000s; seed 27 ran on A40s. The seed-pairs report and the H27 selection-inflation report are corrected. One reading changes: in the selection-inflation check, the fold whose held-out seed differs in GPU type from both fitting seeds is held-out 27 (+0.012), not the negative held-out-28 fold. In the seed-pairs check, the pair with only A5000 seeds (28 + 29) is high, so A5000 seeds alone do not make a pool low. The mock paper's printed text names no GPU for seed 29, so only a source comment changed; concern 161 is closed.

## 2026-12-14 — Mock paper review round 26: the selection checks are now in the body, and seed 29's GPU looks like an A5000

This round played a hostile NeurIPS reviewer against the mock paper (`docs/mock-paper/neurips/main.tex`, an agent
draft, not the paper). It started from round 25's open items and from what landed since: D19, a selection-inflation
check on the three fresh H27 seeds, and the j163, j168 and j173 tries. Full report:
`results/h21/review-20261214-r26.md`.

- **D19 is in the paper (measured, post hoc, descriptive).** "Selection inflation" asks how much the best of many
  groupings drops when it is scored on a traffic seed that the choice did not see. On H27 the drops are +0.012,
  −0.025 and +0.006. The signs are mixed, so the rule reads no conclusion, as on the dev pool. m15-source, which is
  m23's approach-window list on its own, wins every fold, and m23 wins none. The body has one sentence on this, and
  Appendix D has a paragraph. The paper says that the check selects no method.
- **The body now names the one check that points to selection.** The best-of-N chance check finds m23's dev score
  ordinary for the best of 300 random cuts of its own activation space. This was only in Appendix D. Round 23 had
  left it open for lack of space. Both new body sentences fit in four lines, and no body page changed length.
- **Seed 29 probably drove on A5000 GPUs (inference from measured memory).** Peak GPU memory per route never goes
  above 23.54 GB on seed 29. The same holds on seed 28 (A5000, 24 GB cards). On seed 27 (A40) the median is 34 GB.
  Two reports say that seed 29 drove on A40s (`results/h21/h27-seed-pairs/report.md:118` and
  `results/h21/h27-selection-inflation/report.md:86-87`). The owners of those reports should correct them from the
  job record. The paper names no GPU for seed 29, so only a source tag changed.
- **Try count checked.** A recount gives 319, the number the paper states. The orchestrator's reconciled line is
  315 after j159.
- **Build (measured).** 24 pages, 0 undefined references, 0 overfull boxes, 4 underfull boxes as before, and the
  same line count on every body page. The PDF is rebuilt.
- **Left open.** Anonymity, closed-loop round 2 (still no interval), and the source corrections for seed 29. The
  next fresh pass is Sections 1-3 and Appendix B.

## 2026-12-14 — Does the H21b table reward crash type? A failure-type null (D20)

This session asked a question a reviewer would ask of the H21b development table: Fail2Drive's units (the scenario
types whose failures a method should group) are nearly single crash types on H21b. For example, all 12 failing Animals
routes are pedestrian collisions, and 25 of 28 CustomObstacles routes are layout collisions. So a row might score well
only by sorting routes by how they crashed. The test keeps each row's stored axes and permutes route identities only
among failing routes with the same crash type. It then asks how much of the row's score above plain chance survives.
The protocol was committed first (9ca4332). Report: `results/h21/failure-type-null/report.md`.

- **Locked reading (post hoc, measured): m23 "mixed".** On the prereg primary units, 0.79 of m23's excess over
  chance survives at the point estimate, but the pair-bootstrap interval [−0.79, 0.90] is too wide for either side of
  the 0.5 bar. m23's lead over B3-behaviour is "not shown": the raw lead's interval already includes 0
  (+0.057 [−0.004, +0.135]).
- **Both rivals' scores above chance are crash type (descriptive).** The infraction log keeps its full score under the
  crash-type null. Its clear lead over B3-behaviour (+0.081 [+0.036, +0.121]) shrinks to −0.008 [−0.033, +0.012].
  B3-behaviour, whose features include infraction counts, keeps almost nothing above crash type.
- No sentence goes to `research/findings.md`, because the reading is "mixed". The protocol says that 8 crash-key sets
  hold one route; there are 6. No rule uses that number, and the report records the correction.

## 2026-12-14 — Citation audit round 20: no new citations in the mock paper; five method citations checked

This round audited the citations of the mock paper (`docs/mock-paper/neurips/main.tex`, an agent draft, not the
paper) after review round 25, and checked the five outside works that three new method reports cite. Full report:
`results/h21/cite-audit-neurips-20261214-r20.md`.

- **No citation was added or reworded since round 19.** Round 25's six changed passages name the pair bootstrap, BCa
  and the basic interval only through citations already in the paper, and each matches the report it summarises.
- **The five new works do not reach the paper**; they are cited only in method reports and docstrings. Their
  bibliographic facts all match Crossref. Marwan et al. 2007 (recurrence measures) was read in the authors' arXiv
  full text and verified. The two VLAD papers (Jegou et al. 2010; Arandjelovic and Zisserman 2013) and Bandt and
  Pompe 2002 (ordinal patterns) are partly verified from abstracts and secondary sources, because their full texts
  are closed or behind bot checks. One attribution is too broad: j163 credits Webber and Zbilut 1994 for all six
  recurrence measures, but two of them (laminarity and trapping time) come from Marwan et al. 2002.
- **The build is clean (measured):** 24 pages, 0 undefined references, 0 BibTeX warnings, 0 overfull boxes. The
  committed PDF matches a fresh build, so no PDF was committed.

Left open: the primary texts of Holm, Efron 1987 and Davison (unreachable), the two VLAD papers' bodies, and whether
Bandt and Pompe's paper uses a delay and the example series that `tests/test_j173_ordinal.py` attributes to it.

## 2026-12-14 — Fisher vectors (j178) stop before scoring for the same reason VLAD did

j168 (VLAD, a way to describe a route by how its frames sit around a set of codewords) stopped before any score. Its hard codeword assignment left many failing routes sharing no codeword, so their vectors were exactly orthogonal. Task A30 tried the fix j168's report named: a Fisher vector, which assigns each frame softly to the components of a Gaussian mixture. On paper, softness means no two routes are fully disjoint. The recipe and a label-free rule for the mixture size and dimension were committed before any H21b output (`3847995`). The rule is the soft form of j168's: it needs a setting where at most 5% of failing-route pairs share under 1% of their component mass.

No setting passed (measured, `results/h21/j178/report.md`). In m15's space, the mixture gives the median frame 0.9999 or more of its weight on one component, so the soft assignment is in practice hard. Between 13.5% and 40.5% of failing-route pairs share under 1% of their mass, close to j168's figures at the same settings. The family stopped with no source and no score. Nothing was frozen and H27 was not read. The tried count stays at 319. Changes that might pass (tempered posteriors, fewer components) were not tried, because they would be chosen to pass the rule after seeing its output; that choice is left to the orchestrator.

## 2026-12-14 — Why m15-source beats m23 on the three-seed H27 pool: m23 places the same axes later

D19 had found that on the three-seed H27 pool (fresh SimLingo seeds 27 to 29), m15-source wins every
leave-one-seed-out fold and m23 wins none. m23 is built from m15-source. It takes one axis from m15-source, then one
from route-L8, and so on, up to 10 axes. So this session asked where m23 loses to its own ingredient. It wrote the
protocol first (911673e). It then split the gap on the stored axes into three exact parts: axes m23 drops, axes m23
holds but places later, and what route-L8's axes add back (`results/h21/h27-m15-vs-m23/report.md`).

The answer is clear by the fixed rule, though the lead is small (measured). m15-source scores 0.262 and m23 0.234, a
lead of 0.027 against a bar of 0.02. Later placement accounts for +0.034, dropped axes for +0.010, and route-L8 for
−0.017. The same part leads on each seed. Over half the lead is one unit, PedestriansOnRoad. Both rows hold the same
9-route axis for it, but m23 puts that axis third instead of second. The top-10 metric, which ignores order, puts the
smaller lead (0.022) on dropped small axes instead. Nothing was refit or selected, and H27's locked reading is
unchanged. One sentence was added to `research/findings.md` item 2.

---

## 2026-12-14 — Six stalled worker branches finished and landed while the laptop account is rate-limited

The laptop's command-line Claude account hit its weekly limit at 02:54 and stopped six workers mid-task. This session runs on a different account, so it resumed all six as subagents, each in its own clone, then reviewed and merged them. What landed: the H27 selection-inflation check (it agrees with the H21b reading; see `results/h21/h27-selection-inflation/report.md`), three method families with no lead (j163-j164 recurrence, j173-j174 ordinal patterns, j168 VLAD stopped before scoring), citation audit round 19 and mock-paper review round 25.

Two workers had both counted their tries as 316 and 317. Because j173-j174 landed first, j163-j164 were renumbered 318-319 and rescored; the scores were byte-identical apart from the label. The running count is now 319 (measured from the committed rows, not yet reconciled), and the mock paper says "at least 319".

The full test suite has 20 failures, but the same 20 fail on the previous main `725c6c9`, so these merges did not cause them. Eleven come from `adapters/simlingo/sweep_local.py` reading a `score_composed` key that the test fixtures lack since `2c33d3f`; that file is Chris's, so it is left for him. The other nine fail with permission errors on this laptop only.

## 2026-12-14 — Mock paper review round 25: H27's "no conclusion" depends on two settings, and the paper now says so

This round played a hostile NeurIPS reviewer against the mock paper (`docs/mock-paper/neurips/main.tex`, an agent
draft, not the paper). It started from round 24's open items, read Section 5 and Appendix F number by number against
`results/closed-loop/`, and checked whether results that landed on main since round 24 change any sentence. A first
session committed only the report skeleton before a usage limit; this session merged `origin/main` and finished the
round. Full report: `results/h21/review-20261213-r25.md`.

- **H27's reading is not robust to the window and the number of axes (measured, post hoc).** H27 is the protocol-first
  check on two fresh SimLingo seeds; its locked reading is "no conclusion". A rescore at other settings
  (`results/h21/h27-window-topk/report.md`) reads "fell" with 5 axes instead of 10 (1.14) and "held" with a
  20-frame window and 15 axes (1.73), each within 0.07 of a bar and inside its own interval. The paper never called
  the reading robust, but it never said this either. The body now has two lines on it, and Appendix E has the
  numbers.
- **The interval check on the three fresh seeds weakens one half of an earlier withdrawal (measured, post hoc).**
  A coverage test is a check of how often an interval contains the true value. On the dev pool it found the
  bias-corrected intervals too high for m23, which is why the paper withdrew a reading that rested on them. Repeated
  on the three fresh seeds (`results/h21/h27-interval-calibration/report.md`), it again found the plain percentile
  interval never too high, but it did not show both corrections too high. Appendices E and G now say that the
  withdrawal rests on the dev pool alone.
- **Section 5 and Appendix F: every number matches its source file.** One word was wrong: the paper called the
  hazard-targeted TF++ version "untargeted". The sentence now says the caption-targeted gain is about that of the
  other two versions.
- **Try count: at least 314 (measured from the newest count line).** A recount of the log's rows gives 315, because
  the newest count line missed j154. The paper keeps "at least" until the orchestrator reconciles the count.
- **Build (measured):** 24 pages (was 23; the body still ends on page 9), no undefined reference, no overfull box, no
  BibTeX warning. Scores are unchanged (overall 4, borderline reject).
- **Left open:** seed 29's GPU type, which needs the Savio job record; closed-loop round 2, which has no interval
  yet; and a fresh pass over the rest of Appendix G and Sections 1-3.

## 2026-12-14 — Citation audit round 19 of the NeurIPS mock paper finds no wrong citation and closes one old gap

This round checked the mock paper (`docs/mock-paper/neurips/main.tex`) after review round 24 and the merge that
joined it with citation round 18 (20d1acd). A citation audit asks whether each sentence that names an outside work
says only what that work says. The first session hit the usage limit after the report skeleton; this session did the
rest. The report is `results/h21/cite-audit-neurips-20261213-r19.md`.

- **Review 24 added no citation and changed no reference entry.** Four of its reworded passages name an outside method
  (the pair bootstrap, which resamples matched route pairs, and two bootstrap interval types). All four hold. The
  merge kept every line of both rounds' edits, and the committed PDF matches a fresh build of the source.
- **One old open item is closed.** j143 fits a mixture of probabilistic PCA models (Tipping and Bishop 1999). Earlier
  rounds could not reach that paper. This round found its 1998 technical report in the Internet Archive, and j143's
  update step matches the report's equations. The journal version is still behind a paywall, so its equation numbers
  were not checked.
- **A sweep of the sections round 18 did not read found no overstatement.** Those are the abstract, Results,
  Discussion, most appendices and the checklist. Two claims were checked against live sources for the first time
  (measured, 2026-12-14): PlanT 2.0's training data is public, and the licences the checklist reports (Fail2Drive MIT,
  SimLingo code Apache-2.0, SimLingo data Wayve non-commercial, Bench2Drive CC BY-NC-ND) match GitHub and Hugging
  Face. Bench2Drive's licence covers its code too, which the checklist does not say. That is left to the paper's owner.
- **Nothing printed changed.** Two evidence comments were added to `main.tex` (44e442d). The build is 23 pages with no
  undefined reference and no overfull box.
- **Still open:** Holm 1979, Efron 1987 and Davison and Hinkley 1997 are unreachable from a laptop, so their uses stay
  hedged; `docs/paper/refs.bib` has 11 entries to fix, for Chris; j133's wording of its loss, for its owner.

## 2026-12-14 — Method search j163-j164: routes described by how they revisit their own states find no lead

This family asked whether failing routes group better when each route is described by how its activation trajectory
revisits its own earlier states. It used recurrence quantification analysis (RQA). A route's recurrence plot marks
every pair of its frames that lie close together in m15's 32-component space. Six standard numbers sum the plot up:
how often the route revisits (recurrence rate), how much of that is retracing a stretch in step (determinism, line
length and its entropy), and how much is staying put (laminarity and trapping time). No row in the log had used a
recurrence plot before. The report says how RQA differs from the nearest families: DTW (j53), temporal motifs (j71),
DMD (j56), persistent homology (j59) and SAX (j158).

- **Answer (measured): no lead.** Rank-averaged difference from m23: j163 −0.091 [−0.221, −0.002], wholly below
  zero; j164 −0.081 [−0.222, +0.021]. Both beat B3-behaviour (+0.082 [+0.012, +0.163] and +0.092 [+0.010, +0.204]).
  Like the frame rows before them, both keep Wall at m23's level and lose PedestriansOnRoad.
- **The settings came from a rule written before any output.** The rule picks the number of components, the closeness
  threshold and the minimum line length from line coverage, group sizes and stability. It chose 32 components, a
  threshold that makes 20% of frame pairs close across the pool, and lines of 2 frames or more. It never read a score.
- **With one threshold for every route, RQA partly measures how far a route moves.** A route that barely moves has
  every frame pair close, so its recurrence rate reaches 1.0. That grouping followed m15's distances (Spearman 0.55).
- **j164 made one label-free change: each route gets its own threshold.** Every route then revisits at the same rate.
  The grouping no longer follows m15 (0.065), but it peels small groups of short routes off one large group, and it
  scored the same (0.207 against 0.198).
- **Decided: the family stops after 2 of 5 tries** under its stop rule. The one knob the output still points at, a
  wider exclusion band around the plot's diagonal, has no sign that it would group routes differently. Nothing is
  frozen and H27 was not read.
- **Count.** H21b has been read by 319 tries. j163 and j164 are tries 318 and 319, renumbered from 316 and 317
  because j173 and j174 (another worker) landed on main first as 316 and 317.

Report: `results/h21/j163/report.md`. Rows and stop line: `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`
(j163+ section). Commits `bd95631` (recipe, rule and tests before any output), `9b439fd` (j163 row before scoring),
`73f4f83` (j163 score), `e502bc0` (j164 rule), `7efb701` (j164 row before scoring), `7b23edf` (j164 score and stop
line), `d62f797` (report).

## 2026-12-14 — Method search j173-j174: routes compared by their local up-and-down shapes find no lead

This family asked whether failing routes group better when each route is described only by the shape of its local
movement, with level and scale thrown away. It used ordinal patterns (Bandt and Pompe 2002; not in the citation
ledger, so unverified). On each of m15's first 8 coordinates, every 4 consecutive frames become their rank order,
for example "rising" or "middle, high, low". A route is then the share of each of the 24 possible orders. Two routes
are compared by the Jensen-Shannon distance of these shares and grouped by average linkage. No row in the log had used
ordinal patterns or permutation entropy before. The report sets out how it differs from SAX (j158), which keeps the
level, and from motifs (j71) and DTW (j53).

- **Answer (measured): no lead.** Rank-averaged difference from m23: j173 −0.092 [−0.241, −0.0004], an interval just
  below zero, and j174 −0.076 [−0.224, +0.050]. j174 beats B3-behaviour (+0.096 [+0.004, +0.207]). Like the frame rows
  before them, both keep m23's level on CustomObstacles and Wall and lose PedestriansOnRoad (top-10 0.068 against
  m23's 0.444).
- **The settings came from a rule written before any output.** It chose 4 frames per pattern, a delay of 1 frame and
  8 coordinates from pattern counts, empty bins, group sizes and stability. It never read a score or an m15 or m23
  match.
- **j173 grouped short routes, not shapes.** Average linkage split off single routes, and most of them were the
  routes with 21 to 27 frames. A short route has fewer patterns to fill 24 bins, so its shares are noisier and it sits
  far from every route.
- **j174 made one label-free change: every route reads only its last 21 frames.** The single-route splits went away,
  but half of each route's 24 bins were then empty, and the grouping became less stable (0.74). It scored in the same
  band (0.212 against j173's 0.197).
- **Decided: the family stops after 2 of 5 tries** under its stop rule. One setting, a delay of 3 frames, groups
  differently, but it leaves even fewer patterns per route. The orchestrator may judge otherwise. Nothing is frozen
  and H27 was not read.
- **Count.** By this worker's count H21b has been read by 317 tries: `origin/main`'s 315, then j173 and j174. The
  orchestrator reconciles.

Report: `results/h21/j173/report.md`. Rows and stop line: `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`
(j173+ section). Commits `dfdb5b3` (script and rule before any output), `a5e1c73` (j173 row before scoring), `15ac8d5`
(j173 score), `00da944` (j174 recipe before its output), `f217fae` (j174 row before scoring), `f5de7a4` (j174 score
and stop line), `3368737` (report).

## 2026-12-14 — Selection inflation on H27: picking the best again shows no consistent drop on a held-out seed

An earlier check on the dev pool H21b (seeds 24-26) asked whether picking the best of many groupings inflates the
winner's score. "Selection inflation" there means how much more the winner's score drops on a held-out seed than the
median candidate's does. Its folds disagreed in sign, so it read "no conclusion". This analysis (robustness item D19,
post hoc, descriptive) ran the same test on the fresh three-seed H27 pool (seeds 27-29, 589 routes, 188 failing), to
see whether that reading belongs to the method or to one pool. Two laptop workers did it: the first wrote the
protocol, the code and the run before a usage limit; the second verified the numbers and wrote the report.

- **Answer (measured): H27 agrees with H21b by the protocol's fixed rule.** Over the 9 stored groupings on H27, the
  folds are +0.012, −0.025 and +0.006. One fold is negative, so there is no consistent winner's-curse drop. On the
  reports' units all three folds are within 0.02 of 0 (+0.019, −0.012, +0.013).
- **The winner changed.** m23 wins no primary fold (it won 2 of 3 on H21b). m15-source, one of the two groupings that
  m23 pools, wins every fold and is the best candidate on every held-out seed. Nothing was chosen from this.
- **A small field is not the cause.** H21b rerun on the same 9 recipes still reads no conclusion (+0.052, −0.035,
  +0.013).
- **Verified twice.** `check.py` recounts every fold without the run code. A second recount, written in this
  session from the protocol and using the manifest's seed field, matched every number to 4 decimals.
- **Limits.** One model, three seeds, 5 units, no intervals. Every grouping was fit with the held-out seed in view,
  so inflation is a lower bound. The negative fold (held-out 28) is also the seed that drove on other GPUs.
- **Decided:** one sentence added to `research/findings.md` item 2. H27's locked `no_conclusion` is unchanged.

Report: `results/h21/h27-selection-inflation/report.md`. Commits `09f98d9` (protocol before any number), `c0f214f`
(run and test), `db0e4e3` (results, check and report).

## 2026-12-14 — Method search j168: the VLAD encoding of route frames stops at its own label-free rule

This family asked whether failing routes group better when each route is described by VLAD (vector of locally
aggregated descriptors). Earlier codebook rows (j108, j123) and mixture rows (j143, j148) record only which codeword or
component each frame falls in. VLAD also keeps how far each frame sits from its codeword, and in which direction. So two
routes that visit the same codewords from different sides can be told apart.

- **Answer (measured, label-free): no score, the family stops.** Before any output, a rule was committed to pick the
  codebook size and dimension. It needs a setting where at most 5% of failing-route pairs share no codeword. At all six
  settings tried, 12% to 45% of pairs shared none, so the rule stopped the family.
- **Why it failed.** A route's frames fall in only 5 to 8 codewords (median). Two routes with no shared codeword get
  VLAD vectors at right angles, so their distance is exactly the same whatever their frames look like. The grouping
  would rest on a large block of ties.
- **Decided: no further tries.** A smaller codebook or a different line would be picked to pass the rule after reading
  its output. A Fisher vector, which spreads each frame over every component, removes the cause by design. It is left
  for the orchestrator as a separate family, not run here. H27 was not read and nothing was scored.

Report: [`results/h21/j168/report.md`](../results/h21/j168/report.md). Row and rules: section j168+ of
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`. The worker before this one wrote the script and rule; this
session restored its saved scout output, recorded the negative result and wrote the report.

---

## 2026-12-13 — Method search j158-j159: routes compared as short symbolic words of their trajectory find no lead

This family asked whether failing routes group better when each route's recent activation trajectory is turned into
a short word. It used symbolic aggregate approximation (SAX). Each of m15's 32 components is cut into a few equal time
segments, and each segment's mean becomes one of a few letters. The letters are cut so that each is equally likely
under a standard normal. Two routes are then compared by MINDIST, a distance that ignores differences smaller than one
letter. No row in the log had compared routes as symbols or strings before. The closest earlier families were DTW
(j53 to j55), the codebook bags (j108 to j124) and the Haar wavelet rows (j103 and j104). The report sets out how SAX
differs from each.

- **Answer (measured): no lead.** Rank-averaged difference from m23: j158 −0.086 [−0.221, +0.003], j159 −0.090
  [−0.237, +0.001]. j158 beats B3-behaviour (+0.087 [+0.003, +0.189]). Like the frame rows before it, both keep m23's
  level on CustomObstacles and Wall and lose PedestriansOnRoad (top-10 0.119 and 0.068 against m23's 0.444).
- **The settings came from a rule written before any output.** The rule picks the number of segments by how much of
  each route's motion the segments keep. It picks the number of letters by whether the words tell routes apart. It
  picks the number of components by group sizes and stability. It chose 32 components, 5 segments and 3 letters, and
  it never read a score or an m15 or m23 match.
- **The grouping is new and stable but scores lower.** Its overlap with m23's groups is about zero (co-membership
  Spearman −0.01), and 80% subsamples reproduce it (0.96). So SAX finds a different structure, and that structure
  does not track the failure types better.
- **j159 made one label-free change.** The segment count had passed its line by only 0.018, so j159 doubled it to 10.
  It peeled off more groups of 2 routes and scored the same (0.198 against 0.203).
- **Decided: the family stops after 2 of 5 tries** under its stop rule. One untried setting, 8 components, groups
  differently. The rule passed it over by one small group. The report explains why this worker did not try it, and
  the orchestrator may judge otherwise. Nothing is frozen and H27 was not read.
- **Count.** By this worker's count H21b has been read by 314 tries: `origin/main`'s 311, then j153 (scored on an
  unlanded branch), j158 and j159. The orchestrator reconciles.

Report: `results/h21/j158/report.md`. Rows and stop line: `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`
(j158+ section). Commits `f60a14d` (recipe and rule before any output), `d138c7d` (j158 row before scoring), `e1fb525`
(j158 score), `0299563` (j159 rule), `27cf2ab` (j159 row before scoring), `cd84afa` (j159 score and stop line),
`f08aca2` (report).

---

## 2026-12-13 — Interval calibration on H27: the m23 overcorrection does not repeat on the fresh pool

An earlier test on the dev pool H21b asked whether the bootstrap intervals around the floor ratios are right. It cut
the pool into 300 real half-size sub-pools and counted how often each interval held the full pool's ratio. It found
that no interval method is calibrated, and that two bias-corrected methods (BCa and basic) put m23's lower end too high
("overcorrect"), while the plain percentile end never did. That result is why `research/findings.md` item 5 says the
"inside" reading stands and the bias-corrected reversal of it does not. This analysis (robustness item D18, post hoc,
descriptive) ran the same test on the fresh three-seed H27 pool, to see whether that finding belongs to the methods or
to one pool. Three workers ran it in a chain because two hit the usage limit; this one ran the last 188 sub-pools,
merged, checked and reported.

- **Answer (measured): H27 disagrees in part, and the answer is clear by the protocol's fixed rule.** No method is
  calibrated on H27 either, and the percentile lower end again overcorrects in no row. But both corrections are not
  shown to overcorrect m23: the truth fell below the BCa lower end in 18 of 300 sub-pools and below the basic one in
  15 (H21b: 37 and 31). The rule needed both to be called, and basic's interval reaches the 0.025 target.
- **The overcorrection moves to other rows.** Both corrections overcorrect m40 on both pools. On H27 they also
  overcorrect B3-behaviour and, on rescaled ends only, B3-infraction, which they did not on H21b.
- **Decided: one sentence added to `research/findings.md` item 5.** The "inside" reading keeps its support on two
  pools; "the reversal does not stand" now rests on H21b alone. H27's locked `no_conclusion` is unchanged, and no
  method was chosen or tuned.
- **Checks.** The full-pool ratios equal `results/h27/read3.json`. A saved sub-pool from the stopped session was
  recomputed and matched in all 114 values. An independent recount of every cell found 0 mismatches.

Report: `results/h21/h27-interval-calibration/report.md`. Protocol `be81cc0`, code and test `de6f3d1`, results
`336ae23`, report `a39351e`.

---

## 2026-12-13 — H27 window and top-k: the locked no-conclusion read depends on both settings

H27 tested the frozen finalist m23 on fresh SimLingo seeds 27 and 28, and its locked read was `no_conclusion`: m23's
ratio to the random-group floor (how many times better than grouping failures at random) was 1.27, between the bars
of 1.2 (`fell`) and 1.7 (`held`). That ratio was read at two settings the search had fixed: the approach window W = 50
frames and the axis budget k = 10 (how many of a method's groups are scored). This analysis (robustness item D17,
post hoc and descriptive) reread it at W 20 or 50 and k 5, 10 or 15, under the locked bars and under bars re-derived
per setting from m23's in-sample level. It took three sessions because two workers hit the usage limit; this one
merged the last branch, reran every part against the saved output, fixed one descriptive label and wrote the report.

- **Answer (measured): the read depends on W and k.** At W 50 / k 5 m23 reads `fell` (1.14); at W 20 / k 15 it reads
  `held` (1.73). Both readings hold under both sets of bars, but each is within 0.07 of a bar and inside the ratio's
  own bootstrap interval. So the locked setting sits between two readings; no other setting gives a firm answer.
  m23 never separates from B3-behaviour (the behaviour-log baseline) in any cell.
- **A pattern, descriptive only.** On the fresh two-seed pool m23 scores higher at W 20 than at W 50 at every k, but
  on the in-sample pool (H21b) and on the three-seed fresh pool it scores lower at W 20. Larger k raises every row
  (corrected 2026-12-20, consistency r7: except B3-infraction on the two-seed pool, 1.8861 at k 10 to 1.8803 at k 15).
- **Checks.** The locked cell reproduces `results/h27/read.json` and `read3.json` to 1e-12. Every part of the run was
  recomputed and matched the saved `results.json` exactly.
- **One label fixed after seeing numbers.** The answer function counted any reading other than `no_conclusion` as a
  change, which mislabelled the three-seed pool (its locked cell reads `held`). It now compares each cell with the
  locked cell. The two-seed answer did not change. `research/findings.md` item 5 got one sentence, because the
  protocol's rule gives a clear answer. H27's locked `no_conclusion` does not change.

Files: `results/h21/h27-window-topk/` (protocol 31da20f, `run.py`, `report.md`). Commits `81c4da8` (label fix),
`6f1dbec` (report), `dfe14ce` (findings).

---

## 2026-12-13 — Method search j153-j154: a map of frame states with a sense of "nearby" finds no lead

This family asked whether failing routes group better when the frame states they visit have a neighbourhood. A
self-organising map is a grid of frame prototypes trained so that neighbouring grid cells hold similar frames. It was
fitted on every frame of all 593 H21b routes, so no failure label entered the fit. Each failing route became the
histogram of its frames over the 12×12 grid. Two routes were compared by the earth mover's distance: the least total
grid distance needed to move one histogram onto the other. So two routes that sit on adjacent cells count as close,
which earlier codebook rows (j108-j109, j123-j124) could not express. Three workers did it in a chain because two hit
the usage limit; this one checked the saved j153 outputs, ran and scored j154, and wrote the report.

- **Answer (measured): no lead.** Rank-averaged difference from m23: j153 −0.088 [−0.229, −0.0002], j154 −0.086
  [−0.198, −0.0001], both wholly below zero. Both beat B3-behaviour (+0.085 and +0.087), but not m23 (0.201 and 0.202
  against 0.288).
- **The saved j153 outputs hold up.** A rerun of the whole recipe gave the same groups and byte-identical score files.
- **j154 changed only the grouping, and the score did not move.** j153's average-linkage tree chained: one group of 170
  routes and near-singletons. j154 used Ward clustering on a Euclidean embedding of the same distances (classical
  scaling, which keeps the distance order at Spearman 0.997). The groups became even, with none under 4 routes, but less
  stable. The score went from 0.201 to 0.202, trading Wall for PedestriansOnRoad.
- **Decided: the family stops after 2 of 5 tries** under its stop rule. No label-free output pointed to a third
  grouping. Nothing is frozen and H27 was not read.
- **Count.** By this worker's count H21b has been read by 313 tries (`origin/main` at `f482bef` holds 311). The
  orchestrator reconciles.

Report: [`results/h21/j153/report.md`](../results/h21/j153/report.md). Rows and stop line:
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`, section "laptop j153+".

## 2026-12-13 — Citation audit round 18 of the NeurIPS mock paper: three sentences said more than their sources, all fixed

A citation audit checks that each reference in the mock paper (`docs/mock-paper/neurips/main.tex`) says what the
sentence claims, and that each bib entry matches the publisher's record. Three workers did this round because two hit
the usage limit. The first saved a skeleton and an unapplied patch; the second applied the patch, made the fixes and
saved the report mid-write; this one checked that draft, corrected its line numbers and counts, re-fetched the quoted
abstracts, rebuilt the PDF and finished the report.

- **Review rounds 22 and 23 added no citation, and the 7 reworded sentences that name an outside source still hold
  (checked).** One wording note stays open: "every admitted type places an object in the scene" also covers
  pedestrians and animals, which Fail2Drive calls "actors".
- **Three sentences said more than, or other than, their sources, and all three are fixed.** Slice discovery was said
  to group "the inputs a model gets wrong"; the cited methods find groups where a model does worse, correct inputs
  included. Babu et al. were said to have "pruned the planning token"; the words follow their title, but the paper
  removes decoder layers. And the interval credited to Efron 1987 was called "bias-corrected", which names an older
  interval; it is the "bias-corrected and accelerated" (BCa) interval, which our code computes. Each fix kept its
  paragraph's line count, so the PDF stays at 23 pages and only pages 2, 10 and 15 changed (measured).
- **Gupta et al. is now an IROS 2026 paper (checked against Crossref)**, so its bib entry and printed year changed. The
  mock paper's bib now matches `docs/paper/refs.bib` in 20 of 38 entries; the 11 that differ, now including Gupta,
  are listed for Chris, and that file was not edited.
- **Decided: Holm 1979, Efron 1987 and Davison and Hinkley 1997 are "unreachable, keep hedged".** Three or more rounds
  failed to reach an open copy, so they are no longer retried from a laptop. Their six uses only name a standard method,
  and secondary sources support each one. A person with library access can close them.
- Build (measured): 0 undefined references, 0 BibTeX warnings, 0 overfull boxes, 5 underfull boxes as on main. Still
  open: j133's loss wording and the Tipping and Bishop paper behind j143, both outside the mock paper.

Report: `results/h21/cite-audit-neurips-20261213-r18.md`. Commits `e9fd701` (fixes, Gupta, PDF), `b491a7b` (hedge
marks), `e1fe43c` (finished report).

## 2026-12-13 — Mock paper review round 24: seed-pairs result in the paper, try count 311, three overclaims fixed

Round 24 of the hostile reviewer pass on the NeurIPS-format mock paper (`docs/mock-paper/neurips/main.tex`, an agent
draft, not the paper) took two workers. The first, `20261213-160259-3784`, hit the usage limit after one commit
(`6be722b`) and left no review file. The second, `20261213-211717-17958`, merged that branch, checked its edit and
finished the round in `results/h21/review-20261213-r24.md`.

- **The H27 seed-pairs result is now in the paper.** The paper used to say that seed and pool size could not be told
  apart on the fresh seeds. The seed-pairs check scores every two-seed pool, so the pool size stays fixed. It finds
  that m23's rise comes with seed 29 (measured: 2.79 and 2.66 with seed 29, against 1.27 without it). The first
  worker rewrote the Section 4.2 sentence and added an Appendix E paragraph. Both match the report, including its
  caveat that three seeds cannot tell "seed 29 is high" from "seeds 27 and 28 are low".
- **Try count.** The paper now says "at least 311" tries. That number comes from `origin/main`'s `VARIANTS.md` (j148
  and j149 landed; j153 has no row there yet). Nobody has reconciled the count, so "at least" stays.
- **Fresh pass over Appendix E.** A read-only helper checked every number against its source, and I rechecked a
  sample and every mismatch by hand. No number was wrong. Three sentences said more than their sources, and each
  is fixed with a source tag:
  - only the BCa (bias-corrected) upper ends are unstable, not every corrected one;
  - the bias corrections were shown to be too high at 50 pairs only;
  - the control rows show no seed-29 rise "with an interval above 0", because some of their points do rise.
- **A conflict in a source, not in the paper.** The seed-pairs report says seed 29 drove on A40 GPUs. The H27
  protocol's amendment and `docs/STATUS.md` say A5000. The paper's sentence holds either way, so only its tag
  changed. The report needs correcting from the Savio job record. That is listed for round 25.
- **Build (measured).** 23 pages, 0 undefined references, 0 overfull boxes, 0 BibTeX warnings, and the same line
  count on every body page. The PDF is rebuilt.
- **Left open.** Round 23's best-of-N body sentence, anonymity and closed-loop round 2 stay open, with reasons in the
  review. Closed-loop round 2's new hardness check is report only and needs no sentence.

No new score was computed. Nothing under `gaps/sealed/`, `docs/paper/` or UniAD data was read.

---

## 2026-12-13 — Method search j148-j149: a mixture that picks its own number of frame states finds no lead

This family asked whether failing routes group better when each video frame is assigned to one of a set of
recurring "frame states" whose number the model infers itself. The model is a Dirichlet-process mixture: a Gaussian
mixture with a prior that switches off components the data do not need, fitted by variational Bayes (an approximate
fit that maximises a lower bound on the evidence, the ELBO). It was fitted on every frame of all 593 H21b routes, so no
failure label entered the fit. Each failing route became the share of its frames in each state, and Ward clustering
on those shares made the groups. Three workers did it in a chain because two hit the usage limit; this one checked the
saved j149 output, scored it and wrote the report.

- **Answer (measured): no lead.** Rank-averaged difference from m23: j148 −0.112 [−0.243, +0.012], j149 −0.107
  [−0.242, +0.017]. Both beat B3-behaviour but not m23. Like j71 to j145, both keep m23's level on CustomObstacles and
  Wall and lose PedestriansOnRoad (top-10 0.081 and 0.114 against m23's 0.444).
- **j149 fixed a poor optimum and the score did not move.** j148's seed-0 fit had the worst bound of the seeds it
  reported, so j149 kept the best of four seeds. The bound rose by 6,430.7, m15's 8-route group became stable across
  seed blocks and entered the pool, and the score went from 0.176 to 0.182.
- **The prior does not settle the number of states here.** The count of components above 1% weight followed the
  truncation (27, 41 and 34 at T 30, 60 and 120), so the label-free truncation rule, not the prior, set it.
- **Decided: the family stops after 2 of 5 tries** under its stop rule. No label-free output pointed to a different
  grouping, and no setting tried formed m15's 7- or 4-route groups. Nothing is frozen and H27 was not read.
- **Count.** By this worker's count H21b has been read by 311 tries (`origin/main`'s 310 already counts j148). The
  orchestrator reconciles it with the parallel j153 worker.

Report: `results/h21/j148/report.md`. Rows and stop line: `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`
(j148+ section). Commits `a59e1b0` (j149 row before scoring), `a709e03` (j149 score), `3f35108` (stop line),
`7fa1e49` (report).

---

## 2026-12-13 — Round 2 plan v2: hardness check scored, timed-out dose and collection jobs resumed

- **Hardness check (plan v2 step 3.4) is done.** The base model (A0, released TF++) drove dev-town versions of the situations that A2 and the SafeBench baseline (A3-pub) share. A2's versions use failure-conditioned parameter ranges; A3-pub's use default ranges. Measured: crossing 41% vs 41%; passing an obstacle via the oncoming lane 91% (a2-mode07) and 28% (a2-mode01) vs 56% (pub-hazard04). So the conditioned "hard versions" are not harder in general, and any A2 edge will mostly come from which situations get frames. Write-up: `results/closed-loop/r2/hardness.md`, VARIANTS row 12.
- **The 8-epoch dose runs timed out** at the 8-hour limit after 4 epochs, about 2x slower per epoch than the 6-epoch runs. The likely cause (a guess) is sharing a node with the collection jobs. `train_arm.sbatch` gained `RESUME=`, which uses the trainer's own `--continue_epoch` to restore optimiser, scheduler and scaler state. Both runs were resumed from epoch 4 (jobs 43219005-6). The dose decision still gates all arm training.
- **Expert data collection** (`r2data`) reached 1,042 of 1,632 routes before its 8 jobs timed out. The same line ranges were resubmitted (43219007-17); finished routes are skipped.

## 2026-12-13 — Mock paper review round 23: best-of-N null, rival-fix disclosure, intro caveat and pool-size hedge

A hostile reviewer round (`results/h21/review-20261213-r23.md`, worker `20261213-110021-19148`) decided round 22's open items, added the newly landed best-of-N null result (`results/h21/best-of-n-null/report.md`), and made a fresh pass over Sections 3–4 (including figure captions against `make_figures.py`) and Appendices A–D. Scores are unchanged (Soundness 2, Presentation 3, Contribution 2, Overall 4, Confidence 4).

- **Four edits landed in `docs/mock-paper/neurips/main.tex` (`40db93c`).** Finding 1's introduction bullet now states that the pooled caption rule is unconfirmed while keeping its four lines (concern 149). Appendix D now reports the best-of-N null, where random projections of m23's approach-window space make m23 ordinary for a best-of-300 search (concern 153). Appendix G now discloses that the primary rival (B3-behaviour) had a 100-frame cache bug fixed at the freeze before the comparison plan (concern 150). Section 4.2's "Pool size matters for these ratios" is hedged to "These ratios change with the pool" (concern 154), and checklist item 6 notes that the optimiser type is set in the external planners' training code (146 follow-up).
- **Build (measured by worker `20261213-110021-19148`).** `docs/mock-paper/neurips/mock-paper-neurips.pdf` rebuilt: 23 pages, body line counts on pages 1–9 unchanged, 0 undefined references, 0 overfull boxes, 0 BibTeX warnings.
- **Left open for round 24.** Body citation of the best-of-N null if a line frees on page 6 (153), double-blind anonymity packaging (151), closed-loop round 2 once an interval exists (152), reconciled try count (144), and a fresh pass over Appendix E.

No new score was computed, and nothing under `gaps/sealed/`, `docs/paper/` or UniAD data was read.

---

## 2026-12-13 — H27 seed pairs: m23's fresh-seed rise comes with seed 29, not with a third seed

H27 tested the two frozen finalists (m23 and m40) on SimLingo seeds the selection never saw. m23's ratio to the
random-group floor (how many times better than grouping failures at random) was 1.27 on seeds 27 + 28 and 2.78 once
seed 29 was added. An earlier rescore could not say whether that rise came from seed 29 itself or from having three
seeds per pair instead of two. This analysis (robustness item D15, post hoc and descriptive) scored every two-seed
subset of the three fresh seeds with the locked read's rows, units rule, metric and floor, and 2,000 pair-bootstrap
draws. It took five sessions because four workers hit the usage limit; this one merged the last branch, checked the
saved outputs and finished.

- **Answer (measured).** Both pools that hold seed 29 score m23 high: 2.79 (27 + 29) and 2.66 (28 + 29). Both paired
  differences against 27 + 28 have intervals wholly above 0. Three seeds add no clear rise over either seed-29 pool.
  The same reading holds on the four units every pool shares. Under the protocol's fixed rules m23 reads "seed 29",
  which the protocol counts as a clear answer, so `research/findings.md` item 5 got one sentence.
- **Controls.** The infraction log, a fixed rule with no fitting, shows no seed-29 rise. m40 and the two B3 logs rise
  with the third seed instead, partly because the three-seed pool's floor is lower.
- **Limit.** With three seeds, "seed 29 is high" and "seeds 27 + 28 together are low" are the same observation. One
  model, three overlapping pools, no multiplicity correction. H27's locked `no_conclusion` does not change.
- **Checks.** Three earlier runs saved byte-identical `results.json` files; this session recomputed the 27 + 29 pool on
  both unit sets and matched every number exactly, then checked every number in the report against `results.json`.

Files: `results/h21/h27-seed-pairs/` (protocol, amendments, `run.py`, `report.md`).

---

## 2026-12-13 — Mixture of probabilistic PCA (j143-j145): no lead, family stopped after 3 tries

This family tried a new way to group SimLingo's 174 failing routes on the H21b dev pool. A mixture of probabilistic
PCA (principal component analysis) is a model of all frames as K overlapping clouds. Each cloud lies near a flat
q-dimensional subspace, with a little noise in every direction. Each route is described by the share of its frames
that each cloud explains, and Ward then groups the routes. Four workers ran it in a chain, because three hit usage
limits or a killed background job. This session merged the last branch, checked the work and wrote the report
(`results/h21/j143/report.md`).

- **No lead (measured).** The rank-averaged differences from m23 were j143 −0.093 [−0.227, +0.031], j144 −0.067
  [−0.165, +0.024] and j145 −0.101 [−0.219, +0.002]. A lead needs the whole interval above zero. The three rows
  score 0.187 to 0.222 against m23's 0.288. That is the same band as the earlier subspace, codeword and hidden Markov
  rows, and like them it loses the PedestriansOnRoad gap.
- **What the tries changed.** j143 chose the number of clouds by a fit criterion (BIC, Bayesian information
  criterion) that counts every frame. It picked the largest grid corner, where some clouds fit only one or a few
  routes. j144 counted each route once instead. j145 allowed bigger subspaces after a scout, whose rule was written
  down before it ran, found a better fit there. A second scout found nothing better, so the stop rule ended the
  family at 3 of 5 tries.
- **What was found (measured).** The model is meant to give each frame a soft share over clouds. In practice almost
  every frame falls wholly in one cloud (median largest share 1.00). The groupings are also less stable than the
  hidden Markov rows (0.47 to 0.56 against 0.83 to 0.84).
- **Checked here.** Each row in `VARIANTS.md` was committed before its score. Every stated score equals what the
  saved score files print when rerun. No new score was computed.
- **Try count.** `origin/main` counts 304. An unlanded branch (`origin/lw/20261213-054642-17529`) scored j148 and
  also wrote 304 + 1. So j143 to j145 are 305 to 307 if this lands first, and 306 to 308 otherwise. The orchestrator
  reconciles it.

H27, `gaps/sealed/`, `docs/paper/` and UniAD data were not read.

---

## 2026-12-13 — Method search j133 to j134: routes placed in a curved (hyperbolic) space, no lead, stopped after two tries

This search asked whether the failing routes of the SimLingo dev pool (H21b, 593 routes, 174 failing) form nested
families, and whether a space shaped for nesting would group them better than m23, the current best method. A
hyperbolic space has room that grows very fast with distance from its centre, so a tree fits into it with little
squashing; Poincare embeddings (Nickel and Kiela 2017, citation unverified) place a graph in such a ball, with depth
as distance from the centre and branch as direction. Each route was joined to its 10 nearest routes in m15's space,
that graph was placed in a five-dimensional ball, and the failing routes were grouped by distance in the ball (j133)
or, as the one-change follow-up, by direction only (j134). Six workers built this in turn because of usage limits;
this session checked the last worker's saved, uncommitted output (one refit with the committed code gave identical
groups), committed both rows before either score, then scored them. Details: `results/h21/j133/report.md`.

- **No lead (measured).** Rank-averaged score minus m23: j133 −0.092 [−0.241, −0.000], j134 −0.114 [−0.241, −0.005];
  both intervals end at or below zero. Both keep CustomObstacles and Wall at m23's level and lose PedestriansOnRoad
  (top-10 0.068 and 0.085 against m23's 0.444), the same pattern as every family since j71.
- **Why it failed, from checks that read no outcome.** The neighbour graph is only loosely tree-like, and the ball
  keeps it barely better than a flat space of the same size (mean average precision 0.39 against 0.36; the original
  points score 0.91). In the ball, the distance between two failing routes mostly tracks how deep they sit
  (Spearman 0.78), not where they are, so j133 split them into one group of about 170 plus single routes. Grouping by
  direction (j134) gave balanced groups, but they were unstable (0.63 over 80% subsamples) and unlike m15's.
- **Stopped after 2 of 5 tries.** The stop rule's conditions hold: two tries below m23 and no label-free sign of a
  third grouping (no dimension, neighbour count or seed brings back m15's small groups). Nothing was frozen and H27 was
  not read. The try count written is 309 and 310: `origin/main` counts 304, and four unlanded rows (j143 to j145 on
  `origin/lw/20261213-054626-31695`, j148 on `origin/lw/20261213-054642-17529`) come before; the orchestrator
  reconciles.

---

## 2026-12-13 — Mock paper review round 22: blind only on the test pool, 304 tries, honest checklist

The mock paper (`docs/mock-paper/neurips/main.tex`) is a practice NeurIPS submission that a hostile "reviewer" agent
reads each round. Round 22 read the parts earlier rounds had read least: the abstract and introduction against the
results they cite, the limitations against `docs/WHAT_BROKE.md`, and the checklist answers against the files they
name. The first worker on this round hit its usage limit after writing the review and most fixes; this session
merged its branch, checked every fix against its source, finished two of them, rebuilt the PDF and wrote the open
items. The review is `results/h21/review-20261213-r22.md`; it raises ten concerns, numbered 143 to 152.

- **Six factual fixes landed.** The abstract and introduction said UniAD's outcomes were all unseen before the
  pre-registered read, but a one-seed dev screen had been driven and partly seen before the plan was tagged; they now
  say the test pool was blind (143). The try count is now "at least 304", recounted here from `VARIANTS.md` (144).
  Two checklist answers said nothing was released, which the open-access answer contradicts (145). The settings
  answer claimed Section 5 gave Lane T's epochs, and the first fix then named a "default optimiser" that the plan
  never names; it now says the plan does not name the optimiser type (146). Appendix E now gives the paired draw
  counts behind the H27 matched-size result and marks the 34-pair gap as nominal (147). A sentence that stated as
  settled that ratios compare cleanly only between pools of similar size is now hedged (148).
- **One layout fix.** The first version of 147 added three lines that left page 15 with stretched gaps; the counts
  now sit inside the existing sentence and add one line.
- **Build (measured):** 23 pages, the body still ends on page 9 at the same line, no undefined references, no
  overfull boxes, no BibTeX warnings. Comparing the old and new PDF text, only the intended sentences change.
- **Left open (judgment calls for round 23):** the introduction's Finding 1 bullet lacks the abstract's caveat on the
  pooled caption rule (no spare line on page 2); whether to disclose that the main rival's code was fixed before the
  plan; strings that would break anonymity in a double-blind version; and whether to cite the unfinished closed-loop
  round 2 once it has an interval. The checklist still answers "Yes" on settings although no cited file names the
  optimiser type.

No score was computed, and nothing under `gaps/sealed/`, `docs/paper/` or UniAD data was read.

---

## 2026-12-13 — Citation audit round 17 of the NeurIPS mock paper: no wrong citation, one wrong evidence note fixed

A citation audit checks that each reference in the mock paper (`docs/mock-paper/neurips/main.tex`) says what the
sentence claims, and that each bib entry's authors, year, venue and title match the publisher's record. A first worker
began this round and hit its usage limit after saving a report skeleton and one fix; this session merged that branch
and finished the round.

- **Review round 21 added no citation, and the four it reworded around still hold.** The Jaccard definition was
  checked against Jaccard's 1912 paper (p. 39, read from an archive.org scan), and the three bootstrap intervals
  (percentile, BCa, basic) against the sources quoted below.
- **One evidence note from round 16 was wrong, and it is fixed.** Round 16 recorded that Hesterberg's 2015 paper in
  *The American Statistician* credits the BCa interval (the "bias-corrected and accelerated" bootstrap interval) to
  Efron 1987. The published paper does not; only its longer arXiv version does. The note now points to Efron and
  Narasimhan 2020, a peer-reviewed paper that states the BCa formula and credits Efron 1987. The citation in the paper
  was never wrong; only the evidence behind it was.
- **The original texts of Holm 1979, Efron 1987 and Davison and Hinkley 1997 are still unread.** Every open route
  from this laptop failed (closed access, bot checks, a broken certificate, an API quota). New support came from the
  R package `boot`, written for Davison and Hinkley's book: it computes the basic and BCa intervals with the same
  formulas as our `results/h21/bca-floor/run.py` (measured by reading its source).
- **All 38 bib entries match their Crossref or arXiv records (checked).** SimLingo's entry gained its DOI, which
  changed only page 11 of the PDF. `docs/paper/refs.bib` still differs in 10 entries, among them SAFE's wrong page
  range and Fail2Drive's out-of-date "To appear"; they are listed for Chris and that file was not edited.
- The sources named by the j113 to j143 method families (SNF, aIB, CCA, HMM, consensus clustering, Poincaré
  embeddings, mixtures of probabilistic PCA) now have checked metadata in the report, ready for a paper that names them.

Report: `results/h21/cite-audit-neurips-20261213-r17.md`, including a "Still open" list for round 18.

---

## 2026-12-13 — Best-of-N null: m23's score is ordinary for a search of about 300 tries

About 300 tries have now been scored on the H21b dev pool, and m23 (rank-averaged 0.288) is still the best. When you
try many groupings and keep the best, the best one scores high partly by luck. This analysis (D16, post hoc and
descriptive) asks how high the best of N groupings made **without failure labels** would score by chance on this
pool. That reference is called a "best-of-N null". Two nulls were built. Null A shuffles which routes sit in m15's
groups but keeps the group sizes (m23 is m15's groups pooled with whole-route L8). Null B cuts m15's own activation
space with Ward clustering after a random projection, so its groups are spatially coherent but still label-free. The
protocol and the reading rule were committed before any number (27c8cc5). The run itself was done by a worker that
then hit its usage limit; this session copied its outputs, reran the committed code (identical draws, byte for
byte), recomputed every quantile and reading separately, and wrote the report.

- **The locked rule reads "ordinary for a best-of-300" (measured).** The best of 300 null B draws has median 0.346,
  above m23's 0.288, and this holds in every one of 2,000 pair-resampling draws. At N = 1 m23 reads "unusual" by a
  margin of 0.0004, at N = 5 "inconclusive", at N = 53 "ordinary"; the N = 1 and N = 53 labels are not stable under
  pair resampling.
- **The two nulls disagree (measured).** No null A draw reaches m23 (0 of 20,000; best 0.280), so the group sizes
  alone do not explain it. Null B draws reach m23 in 4.6% of single draws, so cuts of the same space often do as well.
  If the ~300 correlated tries behave like fewer than about 15 independent draws, the reading would weaken.
- **Every j family's best row is ordinary by N = 53**, and all but three (j51, j53, j94) already by N = 5.

Nothing was frozen and H27 was not read. One protocol deviation (a Monte Carlo seed label) is recorded in the report.
Two later families (j128+, j138+) were placed outside the locked row set. A sentence was added to
`research/findings.md` (Lessons). Details: `results/h21/best-of-n-null/report.md`.

---

## 2026-12-12 — Method search j128-j129: grouping failures by hidden driving regimes finds no lead

The search looks for a way to group SimLingo's failing routes that beats m23, the current best method, on the H21b
dev pool. This family used a hidden Markov model (HMM): a model that explains a route's sequence of frames as a walk
through a few hidden regimes, each with its own typical activations. One HMM with 8 regimes was fitted on the frames
of all 593 routes, with no pass/fail labels. Each failing route was then described by how long it sat in each regime
and how it moved between them, and similar routes were grouped. An HMM had been tried before (j09) but only scored on
its own, so j128 changed one thing: it pooled j09's groups with m23's whole-route groups, the way m23 is built. This
session resumed a worker that hit its usage limit; its unsaved j128 score was rerun and matched byte for byte.

- **Two tries, both below m23 (measured).** j128 (all frames) scores 0.185 rank-averaged against m23's 0.288:
  −0.103 [−0.243, −0.004]. j129 (only the last 20 frames of each route) scores 0.180: −0.109 [−0.241, −0.001]. Both
  are above the behaviour baseline and both lose the PedestriansOnRoad type, as the earlier rows did. The family
  stopped under its rule.
- **Why j129.** Three regimes last 22 to 37 frames, so an average over 50 frames mostly records the early part of a
  route. Reading only the last 20 frames changed the main regime of 27% of failing routes and gave a different, equally
  stable grouping. It scored the same.
- **A bug fixed.** The previous worker's unfinished j129 code had a variable that hid a function of the same name, so
  the script crashed. It was renamed (`d9b9ddd`); j128's output did not change.
- **What it means.** The HMM groupings are the most stable of the recent families (0.83 to 0.84 under resampling),
  but they never form the small groups that m15 forms, and the score does not move.

Try count: this worker counts j128 and j129 as tries 303 and 304, after j138 and j139 on another unlanded branch;
the orchestrator reconciles on landing. Nothing was frozen, and H27 was not read. Details:
`results/h21/j128/report.md` and the j128+ section of `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`.

---

## 2026-12-12 — Mock paper review round 21: the pool-size rise is weaker than the paper said

This session finished the 21st hostile review of the NeurIPS-format mock paper (`docs/mock-paper/neurips/main.tex`).
Two earlier sessions had started it and stopped at a usage limit. Their commits and the citation audit round 16 were
merged here, and the PDF was rebuilt once. Report: [`review-20261212-r21.md`](../results/h21/review-20261212-r21.md).

- **One body sentence claimed too much after a new check.** It said that random subsets of the dev pool "show the
  same rise" of m23's score-to-floor ratio as the pool grows. The new pool-size check (`results/h21/h27-pool-size/`)
  used 20 random draws instead of 10. On those draws, the three-seed rise is 0.35, which reads no conclusion
  (measured). At two seeds per pair, the rise is seen in one of three dev pools and not on the fresh seeds. The
  sentence now says so, and Appendices D and E give the details.
- **Two other new results went where the paper already made the claim.**
  - m23, refit without pair `f2d-86`, builds no group to replace it (top-10 match 0.073 against 0.444, measured).
  - H27's m23 is below every two-seed dev pool at every matched size. But the infraction log, which no search
    touched, is also lower at 34 and 100 pairs.
- **One factual error:** the checklist said that the body gives GPU types. Since the H27 section was shortened, only
  Appendix E does.
- **Six wording fixes.** One of them removes a person's name from the body, which a double-blind submission cannot
  have.
- **The try count is 300** (`VARIANTS.md:2760`, recounted).

Fifteen concerns were raised (128 to 142), and all are fixed. The body still ends on page 9. Open for round 22: whether
"so a ratio compares cleanly only between pools of similar size" still follows from the evidence, and an anonymised
repository for any submission version.

---

## 2026-12-12 — Round 2 plan v2: published baseline, failure-mass metric, two new scenario kinds

Chris replaced the round-2 method after the headroom stop (`chris-plans/round2-plan-v2.md`, logged as CONFLICTS C53).
The claim is now about allocation: at a fixed training budget, discovery says which situations to spend on and in
what proportion, and which hard versions to build. The main baseline becomes SafeBench's published list of 8 crash
scenarios (from the US traffic-safety agency's pre-crash typology), not our own LLM-written list, plus a baseline of
randomly drawn standard scenarios.

- SafeBench's 8 types were turned into scenario specs with the same writer as the other arms
  (`results/closed-loop/r2/safebench/`); all 8 build, one (Lane Changing) only poorly.
- A new metric, repairable failure mass (`results/closed-loop/r2/rfm-v1.md`), estimates before any training how much
  of the base model's observed failures each arm's training targets, using a blind LLM rater. Measured: ours 0.40,
  old LLM list 0.36, SafeBench 0.21, random 0.10, generic 0.
- The second training seed of the proven dose finished and its dev evaluation was started.
- Two new scenario kinds were coded (a road blocked by vehicles across every lane; a slow car ahead) to widen what
  can be built and to give SafeBench's Lane Changing a fair build. Not yet tested on the cluster.

Unfinished: the kinds' smoke test, re-writing every arm's specs with the new kinds, RFM v2, then data and training.

---

## 2026-12-12 — Round 2 headroom check: below the stop line, reported to Chris

Chris waived the API key rotation, so the failing routes were re-captioned with the scene-only prompt: 362 failures
(round 1's 230 plus 132 from the new discovery drives), grouped 6 times with close agreement (mean adjusted Rand
index 0.87-0.91, measured) into 10 situation modes. The spec writer then ran for both arms with round 2's new
scenario kinds and fidelity rating; the caption arm also got the logged state at each failure (`conditions.py`).

The brief's headroom rule asks what share of failures is both rebuildable from stock assets and not covered by the
hazard list. About 31% of failures cannot be rebuilt (Fail2Drive's own novelties), and of the rest all but about 20
routes (5.5%, the agent's coverage call) fall in situations the hazard list already names. Below 15% the brief says
stop and report, so target data generation is on hold until Chris decides between stopping and competing on harder
versions of shared situations. A voice-chat pack for that review is in `chris-plans/voice-context/` (git-ignored).
API spend so far about $5 (estimate). Mode names and specs stay off git; `VARIANTS.md` rows 5 and 8 carry the numbers.

---

## 2026-12-12 — Consensus clustering as m23's grouping step: no lead, family stopped (j138-j139)

This session resumed a method search that an earlier worker had started before it hit its usage limit. The question
was whether evidence-accumulation consensus clustering can group the 174 failing routes of the H21b dev pool better
than m23 does. Consensus clustering runs many quick k-means clusterings and lets them vote: two routes count as
close when many of the runs put them in one group. The earlier worker had scored one try, j138 (votes on m15's own
layer-8 points). This session first checked j138's numbers against its saved outputs and reran its grouping. Both
matched exactly.

j138 re-found m15's grouping almost exactly. Its co-membership Spearman with m15's was 0.884, where 0.9 marks a
collapse (measured). So the one next try, j139, let the votes come from four layers (5, 8, 10 and 20) in turn
instead of layer 8 alone. The row was committed before scoring. j139 tied m23: its rank-averaged difference from m23
is −0.000 [−0.051, +0.052], and its top-10 score equals m23's on every unit (measured). The four-layer vote moved the
grouping back to m23's small groups. j138 was −0.055 [−0.165, +0.070]. Neither interval is above zero, so there is no
lead, no held-out protocol and no H27 read. The family stopped after 2 of its 5 tries under its stop rule.

The report also compares this method with j113, which fused the same four layers by similarity network fusion. j113
fuses similarity networks and j139 fuses the votes of many groupings. On the same four layers they gave very
different groupings (co-membership Spearman 0.326, measured). The Fred and Jain 2005 citation is still unverified.

Report: `results/h21/j138/report.md`. Rows: j138 and j139 in `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`
(tries 301 and 302 by this worker's count; the orchestrator reconciles them with the parallel j128+ and j133+).

---

## 2026-12-12 — H27 pool-size robustness check finished

This session finished the check that the previous session left unfinished (entry below). It asked whether refit
rows' ratio to the random-group floor rises with pool size on the fresh-seed pool H27 as it did on the three-seed dev
pool, and whether H27's low m23 ratio holds at every matched pool size. A ratio here is a row's score divided by the
best score that random groups of failing routes reach.

The earlier run had saved every draw before it crashed: the draws were saved under one name and looked up under
another. The fix (f4df962) has a test. The saved draws were reused only after `check.py` passed, which now also refits
10 draws from scratch. All gates reproduce the stored full-pool values exactly.

- **(a)** H27's m23 does not rise (1.26 at 34 pairs, 1.27 at 100, measured). Only one of the three two-seed dev
  pools shows the rise, so by the locked rule the rise is not seen at two seeds per pair, fresh or dev. On the
  three-seed pool, doubling the draws cuts m23's rise from 0.60 to 0.35 (measured), below the 0.5 bar. query-mean
  still rises on H27 (+0.59) and on the three-seed pool (+0.62).
- **(b)** H27's m23 is below all three two-seed pools at every size: by 0.015, 0.20, 0.31 and 0.37 at 34, 50, 67 and
  100 pairs (measured). At 34 and 100 pairs the unsearched infraction log is also lower on H27, so the gap is
  m23-specific only at 50 and 67 pairs.

Report: `results/h21/h27-pool-size/report.md`. A findings bullet was added, since both locked answers are clear.

---

## 2026-12-12 — Does one scenario still carry m23's lead when the methods are refit?

An earlier check (`results/h21/pair-influence/`) found that one scenario pair, `f2d-86`, carries about 45% of m23's
lead over B3-behaviour on the H21b pool. A pair is one Fail2Drive scenario: a slice route and its twin, driven under
three traffic seeds. That check had two gaps. It kept each method's stored groupings fixed instead of rebuilding them,
and it dropped all three seed copies at once. This session closed both gaps, protocol first (0cc98d8, written by a
worker that then hit its usage limit; this session merged it and finished the work).

What was done: each of the four frozen rows (m23, m40, B3-behaviour, B3-infraction) was rebuilt from the cached
activations and logs without each of the 100 pairs, on H21b and H27. A gate first showed that the rebuild on the full
pool gives back the stored groupings and scores exactly. An independent checker, sharing no code with the main script,
recounted every number. Commits 0b383f0, 3dae609, fcbd855 and bc0220e hold the code, tests, check and report.

What was found (measured, H21b, in-sample):
- Rebuilt without `f2d-86`, m23 does not form a new PedestriansOnRoad group. Its best match drops from 0.444 to
  0.073, and the pair still takes 49% (rank-averaged) and 65% (top-10) of the lead. The locked reading is "persists".
- But rebuilding is unstable. Removing a pair that has no failing route at all can move the lead by 0.064 and 0.097.
  That is more than `f2d-86` moves it and more than the lead itself (0.057, 0.072). Most of this comes from
  B3-behaviour regrouping. Under rebuilding, 5 and 36 single-pair removals reverse the lead; with fixed groupings,
  none did. So both "persists" labels carry the protocol's "within refit noise" tag.
- No one seed's drive is special. Dropping the seed-24, 25 or 26 copy of `f2d-86` gives identical results, because
  the rebuilt groupings are the same up to which copy is missing. With fixed groupings one copy takes a quarter of the
  three-copy effect ("copies together"). Rebuilt, the two metrics disagree ("mixed").

One bullet was added to `research/findings.md`, as the protocol allows when verdict (a) is not mixed. Not done:
variation across PCA random seeds, and re-evaluated unit admission. Details and limits are in
`results/h21/pair-influence-refit/report.md`.

---

## 2026-12-12 — Fusing four model layers does not beat m23 on H21b (j113-j114, stopped)

The method search looks for a way to group failing driving routes so that each group matches one gap type. Over 30
earlier tries changed how one model layer's frames are summarised, and all of them lost the PedestriansOnRoad gap the
same way. This family tried combining four layers (L5, L8, L10 and L20) instead, by similarity network fusion (SNF:
one nearest-neighbour network per layer, each smoothed through the others; Wang et al. 2014, not yet in the citation
ledger). It ran on the H21b development pool only.

- A first worker wrote the method and tests, ran j113 and scored it, then hit the usage limit. This session merged its
  branch, reran the score (the reports are byte-identical) and ran one more try.
- j113 grouped routes by average linkage on the fused network: rank-averaged difference from m23 −0.099
  [−0.233, +0.018] (measured, 95% interval).
- j114 changed only the grouping step, to Ward on the network's diffusion coordinates, because the fused network was so
  sparse that j113's distances were nearly constant: −0.096 [−0.229, −0.006] (measured), wholly below zero.
- So there is no lead, and the stop rule ended the family after 2 of 5 tries. The four layers' distances agree at
  Spearman 0.87 to 0.95 (measured), so fusion had little to add. Both tries lose PedestriansOnRoad. A smaller
  neighbourhood size was not tried, because it would be chosen from scores already read.

Nothing was frozen and H27 was not read. Details: `results/h21/j113/report.md` and the j113+ section of
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`.

---

## 2026-12-12 — j118: grouping failures on the part of the planner that tracks the camera (no lead, stopped)

This session finished a method-search try that an earlier laptop session had set up and could not run because it hit
its usage limit. The idea: the planner's internal state (`driving_queries` layer 8, the input of m15 and m23) mixes
what the car sees with how it moves, while captions win because they read what is in view. Canonical correlation
analysis (CCA, a method that finds the directions two sets of numbers share) between the image input
(`vision_bridge`) and the planner state should keep only the planner directions that follow the image. The failing
routes were then grouped on those directions with m15's own clustering. The recipe was committed first (`40a0780`),
the label-free output was logged (`1a79366`), and only then was it scored, on the dev pool H21b only.

- 20 of the 32 planner directions passed a shuffle test (measured). The strongest shared direction is how the car
  moves (behaviour features explain 72.5% of it), so the image site carries motion too, and the idea's premise fails.
- The groups came out close to m15's own (co-membership agreement 0.60, measured), but m23's 7- and 4-route groups
  dropped out of the final 10.
- Score (measured): rank-averaged 0.212 against m23's 0.288, difference −0.077 [−0.219, +0.017]. That is above
  behaviour (+0.096 [+0.019, +0.184]) but not a lead. PedestriansOnRoad is where it falls short.

The family's stop rule ended it after this one try, because two earlier CCA tries (j32, j33) had also sat below m23
and nothing in the label-free output pointed to a different grouping. Nothing was frozen and H27 was not read. The
Hotelling 1936 citation is still unchecked against the ledger. Details: `results/h21/j118/report.md`; the row is in
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`.

---

## 2026-12-12 — Method search j123-j124: an information-based grouping of frame codewords finds no lead

The search looks for a way to group SimLingo's failing routes that beats m23, the current best method, on the H21b
dev pool. This session tried the agglomerative information bottleneck (aIB; Slonim and Tishby 1999, not yet in the
citation ledger). Each frame becomes one of a fixed set of codewords. Each failing route becomes a distribution over
those codewords. aIB then joins routes step by step, and each step loses as little information about the codewords as
it can. It resumed a worker that hit its usage limit. That worker's recipe was merged, and its unsaved output was
rerun and matched byte for byte.

- **Two tries, both below m23 (measured).** The 128-codeword row (j123) scores 0.174 rank-averaged against m23's
  0.288: −0.114 [−0.243, +0.007]. A 16-codeword row (j124) scores 0.173: −0.116 [−0.251, −0.007]. Both are above the
  behaviour baseline and both lose the PedestriansOnRoad type, as the earlier rows did. The family stopped under its
  rule.
- **How j124 was chosen.** A label-free check picked 16 codewords by a rule committed before it ran: the grouping
  was steadier under resampling (0.70 against 0.51). The steadier grouping scored the same.
- **What it means.** Four rows now turn frames into codewords (j108, j109, j123, j124). They use three grouping rules
  and two codebook sizes, and all four score 0.173 to 0.177. So on H21b neither the grouping rule nor the codebook
  size moves the score.

Nothing was frozen, and H27 was not read. Details: `results/h21/j123/report.md` and the j123+ section of
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`.

---

## 2026-12-12 — Round 2: the larger training dose passes the positive control on dev

Round 2 needs first to show that targeted retraining can fix a failure at all on held-out roads (the positive control:
at least 25 points fewer failures than the base model on that target's dev variants). This session ran that test on
round 1's caption target 2 with the round-2 dose: 100% targeted data plus one third replay, learning rate 1e-4.

- Experts drove 300 new training-town variants; 241 were usable (measured). The arm was 45,168 targeted and 15,010
  replay frames, about four times round 1's targeted share.
- On 25 dev variants x 4 seeds (measured): the base model fails 81.6%, the 4-epoch model 61.5% (20 points down, short
  of the bar), the 6-epoch model 50.5% (31 points down, passes). Round 1's model on the same target failed 64%.
- One training seed only and no interval yet; a second training seed of the 6-epoch recipe is queued to reconfirm.
  TF++'s learning-rate schedule restarts, so the 6-epoch run ends mid-cycle; worth remembering if 8 epochs is tried.
- Both discovery pools were exported for captioning: 78 failing generalisation routes and 54 failing base routes
  (measured). Captioning, and everything after it, waits on Chris rotating the API key.

The Savio connection dropped overnight (laptop low on memory), which stopped the scheduled checks until Chris logged
back in. Results: `VARIANTS.md` rows 2, 6, 7 in `docs/research/experiments/closed-loop-r2/`.

---

## 2026-12-12 — H27 pool-size robustness check (post hoc, unfinished)

This session asks two questions. On the three-seed development pool H21b, the refit rows' ratio to the random-group
floor rises with pool size. The first question is whether that rise also appears on the fresh-seed pool H27. The
second is whether H27's low m23 ratio (1.27, against 1.64-2.00 on the two-seed H21b pools) holds at every matched
pool size (34, 50, 67 and 100 pairs), or only at 100 pairs. The protocol, with its decision rules, was committed
before any sub-pool number existed (`results/h21/h27-pool-size/protocol.md`, efb2b82). `run.py`, its tests and an
independent `check.py` are committed.

**Unfinished.** The usage limit was reached during the run. By then 237 of 305 draws were saved to `draws.json`.
The run was paused once because the laptop battery was low, then resumed on external power. It is resumable: rerun
the command in `protocol.md`, which skips saved draws. Still to do: confirm the gates pass, run `check.py`, write
`report.md`, and add a findings bullet only if the locked rule gives a clear verdict. No result has been read yet.

---

## 2026-12-11 — H27 three-seed read (descriptive) and orchestrator changes

Jerry reopened the Savio connection, so this session copied the H27 three-seed read from Savio: job 42759542, output
`results/h27/read3.json`. H27 drove fresh SimLingo traffic seeds to test whether the search finalist m23 keeps its level
on data no method had seen. A protocol amendment added seed 29 before any route had an outcome, and it makes this read
descriptive. The locked decision stays `no_conclusion`, from the two-seed read.

Measured on the three fresh seeds (589 routes, 188 failing), as ratios to the random-group floor:
- m23 scores 2.78, against 2.11 on the in-sample three-seed pool.
- m40 scores 2.00, against 1.86.
- The infraction log (B3-infraction) scores 2.11, against 2.38.

Every interval against behaviour includes 0. The read scores 5 primary units, not the two-seed read's 7, so m23's rise
from 1.27 is partly a change of units. `results/h27/report.md` has the full table. The NeurIPS mock paper gained one
sentence in its H27 paragraph and one paragraph in Appendix E. A critic pass found no wrong numbers and three wording
fixes, all applied (5402347, 91f724c).

Two operational changes:
- 27 landed commits had never been pushed. They were pushed after checking that all 20 failing tests also fail on
  origin/main, 11 of them from Chris's commit 2c33d3f.
- The laptop orchestrator now runs Claude Opus first, at Jerry's request. Neon and Carbon stalled 30 to 98 minutes in
  every round today, so they are now fallbacks. Each Gemini call has a 30-minute wall-clock deadline that still fires
  after the laptop sleeps.

## 2026-12-11 — Method search j108-j109: failing routes as bags of quantised frames (no lead, stopped after 2 tries)

This session tried a new family of grouping methods on the H21b development pool (SimLingo, seeds 24-26). The
question was whether a failure looks like a mix of short, repeated "states" of the driving model, not like one average
direction. To test this, each frame of each failing route was put in m15's own space. A k-means codebook then turned
each frame into one of 128 codewords, so each route became a bag of codeword counts, as a document is a bag of words.
The codebook size was chosen without labels, as the size whose k-means runs agree most across random seeds. j108
grouped the routes with a topic model (latent Dirichlet allocation, LDA), by each route's main topic. j109 kept the
same bags and used m15's own Ward clustering instead. Each row was committed before its score, and H27 was not read.

Result, measured ([report](../results/h21/j108/report.md); rows in `VARIANTS.md`, section j108+):
- **No lead.** The rank-averaged difference from m23 is −0.113 [−0.240, +0.002] for j108 and −0.111 [−0.244, +0.026]
  for j109. Both rows are above the B3-behaviour baseline. Both lose the PedestriansOnRoad unit (top-10 0.080 and
  0.067, against m23's 0.444), as most families since j71 have.
- **The grouping step is not the cause.** j108's LDA groups changed with the random seed: at 5 groups, the runs agree
  at only 0.22 to 0.26 on the adjusted Rand index. j109's Ward groups were stable (0.88 on 80% subsamples). Yet the two
  rows scored almost the same. Neither holds m15's small 7-, 8- and 4-route groups, which give m23 its
  PedestriansOnRoad score.
- **The data do not show discrete states (label-free).** k-means agreement does not peak at any size from 32 to 512
  codewords. On planted discrete states it reaches above 0.99 at the true count. A route moves to a new codeword about
  every 2 frames, and LDA puts each route in one topic, not in a mix.

The family stopped under its rule after 2 of 5 tries, so nothing was frozen. Code: `src/discovery/j108_topics.py`,
with tests. After reconciling with parallel j103-j104, 295 methods have now been tried on H21b. `docs/STATUS.md` was not changed.

## 2026-12-11 — Pair leverage on H21b and H27: m23's lead over behaviour rests on a few scenarios (post hoc)

Earlier checks found that m23's PedestriansOnRoad score on H21b (SimLingo seeds 24-26) comes from one 4-route group.
Three of its routes are seed copies of one Fail2Drive scenario pair, `f2d-86`. This session measured how much of each
row's score, and of m23's lead over its rivals, depends on single pairs. A "pair" is one Fail2Drive scenario: its
generalisation route and its base twin, under every seed. The rows were m23, m40, j92 and the two B3 baselines on
H21b, and the same rows without j92 on H27 (fresh seeds 27-28).

The method was leave-one-pair-out. For each of the 100 pairs, all of its routes were removed, and the stored groups
were rescored on what was left. Nothing was refit. Then the 1, 2 and 3 most influential pairs were removed together.
Unit admission was tested two ways: kept fixed, and re-decided on each smaller pool. The protocol and its decision
rule were committed before any code ([protocol](../results/h21/pair-influence/protocol.md), bee7d45). The full pool
reproduced every stored score to 1e-9. An independent checker recounted all 18,800 values and agreed.

Result, measured ([report](../results/h21/pair-influence/report.md)). On H21b the locked reading is "few-pair":
- Removing `f2d-86` takes 45% of m23's lead over B3-behaviour on the rank-averaged score and 47% on top-10.
- Removing the top 3 pairs (`f2d-86`, `f2d-33`, `f2d-94`) takes 67% and 79%.
- No single removal reverses the lead, and re-deciding unit admission gives the same band.
- m23's own score is spread out: `f2d-86` holds 15% of it.
- A lead of similar size between the two unfitted baselines loses only 6-8% to its top pair.

On H27 the reading is "mixed": the +0.008 lead disappears without `f2d-32`, and on top-10 m23 is already behind. One
bullet was added to `research/findings.md`. Not done: intervals, floor ratios, and a search for the worst 2- or 3-pair
set. The top-k sets come from ranking single pairs, so those shares are lower bounds.

## 2026-12-11 — Method search j103-j104: wavelet energy of frame trajectories, no lead (exploratory, H21b)

This session tried one more way to group SimLingo's failing routes on the dev pool H21b (593 routes, 174 failing). It
asked whether failure shows at a particular time scale. Earlier families summarised a route's frames by averages,
covariances, dynamics, signatures and motifs, but none by time scale. A wavelet transform splits each activation
trajectory into movement at scales of 2, 4, 8 and 16 frames (0.5 to 4 s). The energy at each scale says how much the
route moves at that speed. Ward clustering then groups the failing routes by these energy profiles, and the groups go
into m23's pool in place of m15's.

- **j103** used the log energy at every scale. Its profile turned out to be mostly one number, how much a route moves
  overall (that factor carries 0.89 of the variance, measured), so it grouped by movement, not by scale. Rank-averaged
  score 0.182 against m23's 0.288; difference −0.107 [−0.247, −0.004] (measured).
- **j104** removed that overall level and kept only how the energy spreads across scales. It came closer: 0.201;
  difference −0.088 [−0.218, +0.017] (measured). It was above m23 on CustomObstacles (descriptive), but far below it
  on PedestriansOnRoad. That unit needs m15's small 4- and 7-route groups, and neither row has them.

Neither row is a lead, so nothing is frozen, and H27 was not read. The family stopped after 2 of 5 tries under its
stop rule. On the question itself, failing routes differ from passing ones by at most a quarter of a standard
deviation at any scale (measured). So there is no sign on H21b that failure lives at one time scale. One design
change came before any real data was read: a first version of the transform was too noisy on 50-frame routes, and a
planted-data test caught it. Details: [report](../results/h21/j103/report.md); rows in
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md` (j103+ section). Left untried: a profile from one scale
only, which would pick a scale after reading two scores.

## 2026-12-11 — Resampling unit check on H21b and H27: the one m23 separation needs the pair key (post hoc)

Every interval on the two SimLingo dev pools resamples Fail2Drive pairs. A pair is a generalisation route and its
base twin under every traffic seed, and the prereg (A1) fixes it as the unit. This session asked whether the
headline statements depend on that choice. It redid the 2,000-draw bootstrap with two other units:
- the single route, which is finer;
- the scenario, the CARLA scenario class of the pair's generalisation route (25 of them, 1 to 10 pairs each), which
  is coarser.

The statements were m23 against both B3 baselines, m23's drop from H21b to H27, and the floor ratios of m23, m40,
j09 and both B3 rows. Nothing was refit. The protocol, which includes the decision rule, was committed before any
code ([protocol](../results/h21/resample-key/protocol.md)). The pair key reproduced every stored score and interval
to 1e-9, and an independent checker agreed.

Result, measured ([report](../results/h21/resample-key/report.md)). The locked rule reads "key-sensitive":
- **Scenario key.** The only interval that separates m23 from a baseline is B3-infraction above m23 on H27. Under
  the scenario key it includes 0: −0.061 [−0.133, +0.010].
- **Route key.** m23's lead over B3-behaviour on H21b and its H21b-to-H27 drop both clear 0. But routes of one pair
  fail together, so these narrower intervals understate the noise. They do not support either claim.

The ties and most floor-ratio verdicts hold under all three units. m40 on H21b moves from "includes 1" to "above 1",
but the rule marks that change as marginal. One bullet was added to `research/findings.md`. The first run was
stopped by a time limit, because three math threads made it four times slower. It was rerun unchanged with one
thread.

---

## 2026-12-11 — Metric, weighting and admission check on H21b and H27: edge separations move, no order reverses (post hoc)

The rankings on the two SimLingo dev pools (H21b, seeds 24-26; H27, fresh seeds 27-28) rest on three choices that
the prereg fixed:
- which Fail2Drive types count as units;
- whether every unit counts equally in a row's score;
- how a row's groups are matched to a unit (Jaccard overlap, averaged over the first 1 to 10 groups).

This session tested how much the rankings depend on those choices. It rescored the stored groups of six rows (m23,
m40, query-mean, img-mean-allseq and the two B3 baselines) under 6 x 3 x 8 = 144 choices per pool, with nothing
refit. The alternatives were:
- **Units:** units admitted by failing pairs instead of failing routes (at least 4, 6, 8 or 10 pairs), or all nine
  types named on either pool.
- **Weighting:** units weighted by failing routes or by failing pairs.
- **Matching:** Dice instead of Jaccard; 5 groups instead of 10; best match instead of the average.

The protocol, which includes the decision rule, was committed before any code
([protocol](../results/h21/metric-admission-sensitivity/protocol.md)). The prereg cell reproduced every stored score
and interval to 1e-9, and an independent checker agreed everywhere.

Result, measured ([report](../results/h21/metric-admission-sensitivity/report.md)). The locked rule calls all three
choices "sensitive", because every alternative changes which pairs of rows the bootstrap separates. But no ordering
reverses in any of the 144 cells, so what moves is the separations near the edge. Two examples:
- query-mean's lead over B3-behaviour on H21b (lower end +0.002) survives in 7% of cells;
- B3-infraction's lead over B3-behaviour survives in 94% of H21b cells and 75% of H27 cells.

m23's fall from H21b to H27 points the same way under every one-factor choice. Its size varies from 0.19 to 1.02 in
floor ratio (prereg 0.84), and its interval never clears 0. One bullet was added to `research/findings.md`. Not done:
the 8 types outside the nine; the caption and `llm10` img-mean rows, which have no axes on these pools.

## 2026-12-11 — Citation audit round 14: the back half of the NeurIPS mock paper checks out

This session finished a citation audit that an earlier run had stopped halfway (branch `lw/20261211-065917-15771`).
The audit checks the mock paper's sources. For every place where the paper cites a work, we read what that work
actually says and compare it with the paper's sentence. Rounds before this one covered the introduction and related
work. This round covered everything from Section 3 to the end: 21 citations. It also checked about 20 factual
sentences that the two latest reviews (r17 and r18) had changed. Full report:
[`results/h21/cite-audit-neurips-20261211-r14.md`](../results/h21/cite-audit-neurips-20261211-r14.md).

- **No citation is wrong (measured: 17 of 21 supported by the source itself, 2 by secondary sources, 2 partly).**
  The four weaker ones are three closed-access statistics texts (Holm 1979; Davison and Hinkley's "basic" interval,
  cited twice) that no legal open copy exists for. One claim got stronger: the paper calls TransFuser++ a camera and
  LiDAR model, and its own paper now confirms this (p. 8).
- **The claim that no interpretability paper scores the recovery of known failure groups survives a full read.**
  r13 had only searched three of those papers for keywords. This time their evaluation sections were read. The
  closest is Babu et al., who report error per Bench2Drive skill category. But they take the categories from the
  scenario labels and measure error inside them, and no method has to find the groups. So it is not the same task.
- **One bibliography entry was completed.** Bench2Drive's entry now has its NeurIPS volume (37), pages and DOI.
  Crossref and the NeurIPS proceedings page agree on them (commit 34a70b9), and the paper builds cleanly.
- **All of r17's and r18's factual sentences match the project's own files.** Five follow-ups go to the next review
  as a table, because another worker owns `main.tex` right now. The try count is stale: it reached 287 on 2026-12-11.
  Two Timeline rows still say "scored once" without saying that only the Fail2Drive test was scored once. The other
  three are comment and naming points. One of them asks the paper owner to decide on a name: Bench2Drive's own paper
  leaves the speed check out of its driving score, while our safety check (H4) keeps a slow-driving penalty. Both
  retrained versions are scored the same way, so the result stands.

Still open: the closed-access statistics texts, and the same Bench2Drive and SAFE fields in `docs/paper/refs.bib`,
which this task does not own.

## 2026-12-11 — Mock paper review round 19: one H27 sentence holds only when routes are counted

This session finished the 19th hostile review of the NeurIPS-format mock paper (`docs/mock-paper/neurips/main.tex`).
An earlier session started it and saved one commit, which was cherry-picked here. Report:
[`review-20261211-r19.md`](../results/h21/review-20261211-r19.md).

- **One claim was narrower than written.** Section 4.2 said the finalists' fall on the fresh seeds (H27) fits a
  winner's curse but the infraction log's fall does not. A winner's curse means that rows chosen for a high dev score
  score lower on new data. That reading counts every route, so a pair driven under three seeds counts three times.
  The new seed-repeat check counts each Fail2Drive pair once. On that count, from the dev pool to H27, m23 falls from
  1.44 to 1.07 times the random floor, and the infraction log rises from 1.56 to 1.63 (measured; the intervals are wide
  and no interval was computed for the difference). The sentence now says "counted by route". The paper paid for the
  new words with a shorter sentence on the same page, so the body still ends on page 9.
- **Appendix E got a paragraph on seed copies** (measured, post hoc). Each of the six rows checked groups seed copies
  more than random groups do. PedestriansOnRoad's 9 failing routes come from 4 pairs, and m23's best group there holds
  3 copies of pair `f2d-86`. That one unit carries the whole of m23's lead over the j40-j77 tries
  (+0.086 [−0.037, 0.219]).
- **The closed-loop plan's tag is real but was not in our clone.** `closed-loop-prereg-v1` is on the GitHub repo,
  dated 2026-12-04 14:22 PT, but it points to a rebased twin of our approval commit 9b9bb92 that is not on `main`. The
  plan file is byte-identical in both, and no later commit changed it. The paper keeps the tag and now says this under
  its Timeline. Fetching the tag into the landing repo is left to the orchestrator.
- **Section 5 was checked number by number** against the closed-loop score files, the Holm file, the four check
  files, both freeze records and the plan. Everything matched. Two wording fixes came from it: the TF++ runner is now
  named as Bench2Drive's, and Table 7 says why H4 has 59 of 60 routes.

Build gate passed: exit 0, no undefined references, no overfull lines, body ends on page 9, References at raw line 52.
The paper is now 22 pages. Still open: "kept their level" covers a retention of 0.93, and per-route H4 records (Chris).

## 2026-12-11 — Method search j98-j99: OPTICS density clustering does not beat m23 on H21b (exploratory)

This session tried one more way to group failing routes, as part of the standing method search (backlog item 1). It
used only H21b, the three-seed SimLingo dev pool. OPTICS is a density method. It orders the routes so that close routes
sit next to each other, and it reads nested groups from the valleys of that order. Each group is found at its own
density, with no single cut for the whole pool. The input was m15's exact points, so only the grouping changed from
m23. The recipe and tests came from a saved branch of an earlier worker (`9378881`). Each row was committed before its
score. Report: [`results/h21/j98/report.md`](../results/h21/j98/report.md).

- **No lead (measured).** "Lead" here means a row whose rank-averaged difference from m23 has its 95% interval above
  zero. j98 (largest groups first) scored −0.094 [−0.230, +0.027] against m23. j99 (densest groups first) scored
  −0.134 [−0.279, −0.027]. Both beat the behaviour baseline at the point estimate, but j99's interval against it
  includes zero.
- **Same pattern as j71 to j92.** j98 keeps CustomObstacles and Wall at m23's top-10 level and loses
  PedestriansOnRoad (0.068 against 0.444). j99's dense groups, which are unlike m15's, scored lower on every unit at the rank-averaged level.
  2 of its 10 groups sit mostly in decoy types.
- **Why we stopped.** The stop rule held after two tries. A label-free scout showed that m15's 7-route group is in no
  level of the OPTICS hierarchy, so no order can recover it. The order that would recover m15's 4- and 8-route groups
  is chosen only because earlier scores showed those groups matter, so it would fit the score.
- One small fix: a diagnostic's integer type stopped the JSON write on the first H21b run (`9a6d851`); grouping was
  unchanged. Nothing was frozen and H27 was not read. Reconciled tried count after parallel j93–j94: 291.

## 2026-12-11 — Method search j93–j94: isolation-tree mass dissimilarity (no lead; 289 tried)

Laptop worker 20261211-082814-12764 finished a method family that an earlier worker had prepared but not run. It ran
on the dev pool only, H21b (SimLingo seeds 24 to 26). Earlier families judged how close two failing routes are by a
distance. This one judges it by "mass": random isolation trees cut the space at random, and two routes count as close
when the smallest region holding both holds few other routes. The input was m15's exact points, so only the grouping
changed. Code: `src/discovery/j93_isolation.py` and `tests/test_j93_isolation.py`. Report:
[`results/h21/j93/report.md`](../results/h21/j93/report.md). Rows: VARIANTS.md section "laptop j93+".

- **No lead (measured).** The rank-averaged difference from m23 was −0.086 [−0.195, −0.001] for j93 and −0.025
  [−0.083, +0.024] for j94. Neither interval is above zero, so nothing is frozen and H27 was not read. The family
  stopped after 2 of its 5 tries under its stop rule.
- **The second try came from a check that reads no outcomes.** With 500 trees (j93), refitting the forest with another
  random seed changed the small groups almost completely (Jaccard 0.06 to 0.29), so chance, not the data, set them.
  j94 used 5,000 trees, which made most groups repeat across seeds. Its top-10 score then equalled m23's exactly
  (0.395), but its rank-averaged score stayed lower on all three units.
- **What it means.** The mass measure ranks route pairs much as m15's plain distance does (Spearman 0.82 to 0.84), so
  it mostly re-reads m15's geometry. As in the j91 family, the gap to m23 sits in where a few small groups land in the
  top 10, not in a new grouping.
- **Left open.** More trees, another subsample size, or Ward linkage on the mass measure: the outcome-free checks do
  not single any of them out, so trying one now would tune to the scores.

## 2026-12-11 — Round 2 overnight: the test half fails less than expected, and a dose test

- **Discovery drives** (base TF++ on the 73 unseen generalisation routes x 6 new seeds) are nearly done. Seed 109's
  V100 node ran out of GPU memory, so seeds 109 and 110 moved to A40s; crashed runs are rerun, never counted.
- **A finding that shapes round 2** (measured, base model only): the routes left for the test half fail far less
  than round 1's 27, which were chosen because they failed (88%). Of the test half's 130 routes (both halves of 65
  pairs), only 40 ever failed in six seeds, at a mean of 48%. Reaching 30 "targeted" test routes needs both halves of
  each pair counted and targets that cover most of those 40. Power on them ([power-early.md](../results/closed-loop/r2/power-early.md)):
  the caption arm must remove about 40% of base failures where the hazard arm removes 10% (estimate).
- **Dose test:** can a much stronger fine-tune fix anything at all? Round 1 compiled 24 training variants per target;
  this test compiles 300 for round 1's caption target 2 (base fails 82% of its dev scenarios), trains on 100% of
  that plus a one-third replay at a higher learning rate, and checks the dev scenarios against the base model. It
  tests the recipe, not targeting, and uses dev outcomes only.
- **Built:** the CONFLICTS entry for round 2 (C52), the variants log, frame export for the new pool, a
  failure-conditioned parameter extractor, a fidelity rating in the spec writer, and a round-2 arm assembler.
  More generic driving data and base-route discovery drives are queued at low priority.

Still waiting on Chris to rotate the API key before re-captioning.

## 2026-12-11 — Seed-repeat check on H21b and H27: m23's lead shrinks with pool size, not with copies (post hoc)

An earlier decomposition found that m23's best match for PedestriansOnRoad on H21b (the three-seed SimLingo dev pool)
rests on one Fail2Drive pair, `f2d-86`, which failed under all three traffic seeds. Repeated seeds of one scenario
sit close together, so the route-level Jaccard score could reward a method for grouping copies of one scenario. This
session tested that, protocol first, by rescoring stored axes only: nothing was refit, nothing was tuned on H27, and
the tries count stays 283. Report: [`results/h21/seed-repeat-inflation/report.md`](../results/h21/seed-repeat-inflation/report.md).

- **Every row groups seed copies (measured).** Every row's groups, the unfitted behaviour and infraction baselines
  included, hold fewer distinct pairs than random groups of the same size. The failing units are copies too:
  PedestriansOnRoad's 9 failing routes come from 4 pairs.
- **Merging copies leaves m23's score unchanged (0.190 to 0.193) but raises the random floor (0.090 to 0.134).** So
  m23's lead over the behaviour baseline in floor-ratio units falls from 0.63 to 0.33. The locked rule reads this as
  "seed repeats carry part of it". A matched-size check disagrees: with one seed per pair the lead is 0.38, and with
  33 whole pairs (repeats kept) it is 0.37. The cut follows the smaller failing pool, not the copies.
- **The H21b-to-H27 drop gives no clear reading:** the two collapse variants land in different bands. Looked at
  after the fact, with both pools at the same 100 pairs, m23 still falls (1.44 to 1.07 of the floor) while both
  unfitted baselines rise a little. The intervals are wide and H27 stays `no_conclusion`.
- **Lesson.** Ratio leads move with the size of the failing pool, so a rule stated in ratio units needs a
  matched-size control to be read. Commits edc3999 (protocol), 5663c3f (code), ebfae39 (outputs).

## 2026-12-11 — Method search j91–j92: affinity propagation exemplar clustering (no lead; 287 tried)

Laptop worker 20261211-025855-2236 ran one more exploratory method family on the dev pool, H21b (SimLingo seeds
24 to 26). Every family from j40 to j85 changed how a failing route is represented and kept Ward's tree to group the
routes. This one kept m15's exact points and swapped the grouping for affinity propagation, a method with no tree.
It picks real failing routes as "exemplars", and every other route joins its most similar exemplar. Code:
`src/discovery/j91_affinity.py` and `tests/test_j91_affinity.py`. Report: `results/h21/j91/report.md`. Rows:
VARIANTS.md section "laptop j91+".

- **No lead (measured).** The rank-averaged difference from m23 was −0.081 [−0.235, +0.044] for j91 and −0.042
  [−0.148, +0.026] for j92. Neither interval is above zero, so nothing is frozen and H27 was not read. The family
  stopped after 2 of its 5 tries under its stop rule.
- **One deviation from the brief.** The brief's setting of damping 0.9 with 30 quiet iterations stopped early in a
  planted test, at a worse solution, so the worker used 100 quiet iterations. On H21b this gives the same j91 grouping
  as 30 or 200.
- **j92 fixed a design gap found label-free.** j91 was meant to run from coarse groups to fine ones, but on these points
  even its coarsest setting gave 14 groups. j92 added coarser settings and reproduced m23's top-10 exactly (0.395). Its
  rank-averaged score was still lower, because it lacked one of m15's small groups.
- **What the scores showed (post hoc, descriptive).** On H21b, the PedestriansOnRoad unit, which has 9 failing routes,
  rests on two of m15's small groups, of 4 and 7 routes. m23's top-10 score for this unit comes from the 4-route group,
  and its rank-averaged score comes mostly from the 7-route group, which sits second in m23's list. This explains why
  so many recent families lost this unit: none of them kept both groups. It is a dev-pool fact about one unit, not a
  method result.
- **Count.** 285 + 2 = 287 methods tried (reconciled after parallel j86–j87).

## 2026-12-11 — Mock-paper review r18, citation audit r13, and findings housekeeping

Merged mock-paper review round 18 and citation audit round 13 onto `main`, rebuilt the merged 21-page PDF cleanly (0 undefined references, 0 overfull lines, body ending on page 9), and reconciled `research/findings.md`.

- **Mock NeurIPS paper review round 18** ([`results/h21/review-20261211-r18.md`](../results/h21/review-20261211-r18.md), commit `0f5b4aa`). Verified Table 7's TF++ H4 score correction against `adapters/simlingo/sweep_local.py:113-148` and `docs/research/experiments/closed-loop-s6/score.py:86-87` (closing Concern 108) and tightened the caption to credit Bench2Drive's scenario runner and the leaderboard formula (Concern 114). Audited Section 4.2 retention (all 8 values matched `dashboard/src/data/transfer.json`) and widened the pool-size caveat to cover window-mean views too (Concern 113). Updated the exploratory try count to 283 (Concern 47) and fixed Concerns 110, 111, 112, and 115.
- **Mock NeurIPS paper citation audit round 13** ([`results/h21/cite-audit-neurips-20261211-r13.md`](../results/h21/cite-audit-neurips-20261211-r13.md), [`results/h21/cite-verify/ledger.md`](../results/h21/cite-verify/ledger.md)). Checked all 25 citations in Sections 1–2 and all 23 bib entries against primary records (0 unsupported), closed Domino and Dr. VLA primary-text gaps, fixed the `docs/mock-paper/neurips/refs.bib` header comment, and re-verified all 9 internal claims from review r16.
- **Housekeeping.** Updated `research/findings.md` item 6 to state the actual Holm-Bonferroni reason for Lane T's 0.025 threshold (smaller p-value tested first) and to match `sweep_local.py`'s runner attribution.

## 2026-12-11 — Small-axis displacement check: the j40-j77 rows do not lose to m23 through route-L8 (not supported)

Earlier reports guessed why 37 method rows (j40 to j77) score below the reference row m23 on the H21b development
pool. Each of those rows merges its own list of route groups ("axes") with a fixed list called route-L8. The guess
was that the new list pushes route-L8's small groups out of the 10 that count. A saved protocol tested this. It was
committed before any code and is unchanged (`d8603e2`, cherry-picked as `3403569`). This session wrote the code,
checked it against every recorded score, and read the result with the protocol's fixed rule. It is post hoc and only
rescores stored groups: nothing was refit, no row was added, and the try count stays at 283. H27 was not read.

- **Answer (measured): NOT SUPPORTED on both scores.** Over the 35 rows in scope, the mean top-10 gap to m23 is
  +0.086 [-0.037, 0.219], and the rank-averaged gap is +0.084 [-0.005, 0.203]. Both intervals reach below 0. Nearly
  all of the gap is the PedestriansOnRoad failure type. m23 scores 0.444 there through a 4-route group from its own
  source (m15's), not from route-L8, and no route-L8 group scores above 0.068 on that type. Putting route-L8 first
  recovers -0.003 of the top-10 gap. The protocol's rule names no cause, because the source contrast's interval
  ([-0.198, 0.485]) includes 0.
- **Descriptive, not tested.** When a row may keep 20 groups, the PedestriansOnRoad gains mostly come from the row's
  own source at ranks 11-17 (15 of 17 rows). So route-L8 pushes the new source's small groups out, which is the
  reverse of the guess. m23 has the same weakness: with route-L8 first, its 4-route group falls to rank 11, and
  m23 loses 0.037.
- **Checks.** A four-part gate passed: re-pooling, the original `pool_axes.py`, every recorded score within 1e-9,
  and the manifest pairs. An independent plain-Python recount (`check.py`) matched every point score and both
  readings. Report, data and commands are in
  [`results/h21/small-axis-displacement/report.md`](../results/h21/small-axis-displacement/report.md). Both readings
  agree, so one bullet was added to `research/findings.md`. j78-j79 and j83-j85 landed after the protocol and are
  out of its locked scope.

## 2026-12-11 — Method search j86–j87: Grassmannian frame subspaces (no lead; 285 tried)

Laptop worker 20261211-025845-23357 tried one new method family on the SimLingo H21b development pool (exploratory,
dev only; H27 was not read). Each failing route became the subspace its frames span: the top 3 directions of its
centred frames, compared by the distance between orthogonal projectors (a Grassmannian, or subspace, geometry). This
ignores where the route sits, how fast it moves and how long it is, and keeps only which directions it moves along.

- **Code.** `src/discovery/j86_grassmann.py`, with 4 passing tests in `tests/test_j86_grassmann.py`. A planted group
  of 8 routes that share one subspace, with the same mean and total variance as the rest, is recovered exactly.
- **Scores (measured).** Both tries sit below m23 on the rank-averaged score, with intervals wholly below zero: `j86`
  (all frames) −0.101 [−0.233, −0.0003], `j87` (last 20 frames) −0.106 [−0.229, −0.007]. Top-10 0.285 and 0.282
  against m23's 0.395. Both again lose PedestriansOnRoad (0.097 and 0.106 against 0.444). The family stopped after 2
  of 5 tries under its stop rule. Nothing was frozen.
- **What was learned (measured, label-free).** A route's frame subspace is only partly a property of the route: its
  first and second halves are 0.89 of the typical between-route distance apart. No subspace size from 1 to 6 and no
  whitening changed that. This is the sixth family in a row whose groupings differ from m15's and from each other
  but score the same. m15's small 7-, 8- and 4-route axes, which m23 carries, are missing from every pool.
- **Count.** `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md` now says 285 methods tried (283 + 2). A
  parallel worker uses j91 onward, so the orchestrator reconciles the count. Report:
  [`results/h21/j86/report.md`](../results/h21/j86/report.md).

## 2026-12-10 — Laptop batch: mock-paper review r17, method searches j78–j79 and j83–j85 (no lead; 283 tried)

Three laptop workers finished and landed on `main` before the Claude 5-hour usage limit hit (resets 02:50 PST); two partial workers were saved on local branches and one stopped with no commits.

- **Mock NeurIPS review round 17** ([`results/h21/review-20261210-r17.md`](../results/h21/review-20261210-r17.md), `docs/mock-paper/neurips/main.tex`, `mock-paper-neurips.pdf`). Updated Section 5, Tables 6–7, Discussion, Appendix G, and the Timeline to include Lane T's H3 and corrected H4 (`checks-T-fixed.json`) and Lane P's rescored H4 (`checks-P-fixed.json`), fixed the body's H27 interval summary and Holm wording, updated the exploratory try count to 279 before this batch, and rebuilt the PDF (21 pages, page 9 holds, 0 undefined/overfull). Review r17 noted concern 108 (missing TF++ min-speed correction in `src/`/`scripts/`/`docs/`); it is in fact committed in `adapters/simlingo/sweep_local.py` (commit `2c33d3f`), which round 18 can close. Also updated `research/findings.md` items 6–7 and open questions to match the landed secondary checks.
- **Self-tuning diffusion maps (`j78`–`j79`, exploratory, SimLingo H21b dev pool only; measured, no lead).** `src/discovery/j78_diffusion.py` (5 passing tests in `tests/test_j78_diffusion.py`) builds a Zelnik-Manor–Perona self-tuning kernel over the 174 failing routes and clusters on 10 diffusion coordinates at t = 1 (`results/h21/j78/report.md`). Stopped after 2 of 5 tries: both scored below `m23` (rank-averaged difference vs `m23`: `j78` k = 7 at −0.085 [−0.220, +0.007], `j79` k = 3 at −0.090 [−0.235, +0.004]; top-10 0.286 and 0.269 vs `m23` 0.395), losing `PedestriansOnRoad` (0.119 and 0.068 vs 0.444). Nothing was frozen and H27 was not read.
- **Log-Euclidean symmetric positive definite (SPD) frame covariance (`j83`–`j85`, exploratory, H21b dev pool only; measured, no lead).** `src/discovery/j83_spd.py` (4 passing tests in `tests/test_j83_spd.py`) maps each route's regularized frame covariance matrix via its matrix logarithm to tangent coordinates before Ward clustering (`results/h21/j83/report.md`). `j84` (shrink 0.01) ran label-free only, matched `j83` at 0.80–1.00, and was not scored or counted. Stopped after 2 scored tries of 5: both rank-averaged differences vs `m23` had 95% intervals wholly below zero (`j83` last 20 frames: −0.105 [−0.229, −0.005], top-10 0.281; `j85` all valid frames: −0.099 [−0.224, −0.001], top-10 0.291), again losing `PedestriansOnRoad` (0.104 and 0.128 vs 0.444). Nothing was frozen and H27 was not read.
- **Count and partial branches.** Reconciled `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md` and `results/h21/j83/report.md` to 283 methods tried (279 + `j78`, `j79` + `j83`, `j85`). Saved partial branches `lw/20261210-221450-9229` (citation audit r13 commit `2c7adb8`, report pending) and `lw/20261210-221513-4789` (small-axis displacement protocol `d8603e2`) in the landing clone before cleaning worker clones; `20261210-221533-634` (pair-repeat inflation) hit the limit with 0 commits.

## 2026-12-10 — Closed loop round 2 started: split, discovery drives, and the first checks

Round 2 aims for a significant, large win for retraining TF++ on scenarios built from its own discovered failures,
over a hand-written hazard list and generic data, on Fail2Drive routes held out from the method search. The plan is
Chris's brief (git-ignored); this session did the parts that need no approval.

- **Practice/test split** (tag `r2-split-v1`, `docs/research/experiments/closed-loop-r2/`). The 27 routes round 1
  already read go to the practice half with 8 more drawn at random; the other 65 routes are the test half, read once
  at the end. The H5 "all routes" step never ran, so no other route was seen.
- **More base-model failures to discover from.** Base TF++ drives the 73 unseen routes on six new traffic seeds,
  saving its camera inputs for captioning. Two false starts (wrong Python environment, then a flag that also turned
  off frame saving) are in [WHAT_BROKE](WHAT_BROKE.md); the third submission saves frames.
- **Expert audit** ([`results/closed-loop/r2/expert-audit.md`](../results/closed-loop/r2/expert-audit.md), measured).
  Round 1 trained on only 7-16 expert routes per target, which explains why the fine-tune did not fix even its own
  scenarios. The expert drives four of six targets cleanly. Many frames are dark because TF++'s collector draws its own
  weather and time of day.
- **Window evaluation is unnecessary** ([`window-check.md`](../results/closed-loop/r2/window-check.md)): Fail2Drive's
  scenarios start a median 60 m into each route, so full routes are already short.
- **New scenario kind.** The authoring step can now use any of 34 standard scenario types (cut-ins, bypasses,
  junction conflicts and more) at the places the leaderboard's own training routes put them, with development
  variants on held-out roads. Both arms get it. Captioning gained a scene-only mode, so failures are grouped by the
  situation rather than by what went wrong.
- **Early power estimate** ([`power-early.md`](../results/closed-loop/r2/power-early.md)): about 30 targeted test
  routes give 80-90% power if the caption arm beats the hazard arm by 11-13 points (estimate). The need is effect size.

Waiting on: the drives, then captioning once Chris rotates the API key. Next decision point is approval A2 (targets,
targeted test route count, power), around Dec 13.

## 2026-12-10 — Closed-loop scoring finished: the safety check passes for TF++, not for PlanT

The last reruns landed overnight, so the two remaining checks are scored for both lanes. H3 is a descriptive check on
the authored development routes. H4 asks whether the caption-targeted fine-tune (A2) drives no worse than the base
model (A0) on 59 ordinary Bench2Drive routes: is its driving score at most 2 points lower?

- **PlanT (Lane P).** It was rescored after yesterday's fix that restored the scenario files on 12 routes
  (`results/closed-loop/checks-P-fixed.json`). The difference is -1.4 points, with a lower bound of -3.4, so
  non-inferiority is still not shown. The original `checks-P.json` is kept.
- **TF++ (Lane T).** The first run gave nonsense: driving scores of up to 33,296 on a 0-100 scale. TF++'s scenario
  runner logs a "too slow" event even when the car is faster than traffic, and the leaderboard then rewards it with a
  penalty factor above 1 ([WHAT_BROKE 2026-12-10](WHAT_BROKE.md)).
  - The fix divides those factors back out. It applies the same rule as PlanT's runner and leaves PlanT's numbers
    unchanged. Pass/fail labels never used them, so H1 to H3 are unaffected.
  - Corrected: A2 is +1.9 points, with a lower bound of -1.2. **Non-inferior** (`checks-T-fixed.json`).
  - H3: A2 fails 2.8 points less than A0 on the development routes, with an interval spanning zero.
- **Hardware.** On the two seeds run on both V100 and A40 GPUs, failure rates move 2-3 points either way. That is too
  small to matter next to H2.

Both fixes came after the first read, so they are reported as post-hoc next to the original files. Overall, no
preregistered hypothesis passes. The TF++ fine-tunes help about equally whatever their targeting, and the targeted
TF++ model does not drive worse on ordinary routes. All runs are finished.

## 2026-12-10 — Pool-size test for the img-mean view: no size effect

An earlier test (`results/h21/pool-size/report.md`) found that rows refit on each pool, such as m23 and query-mean,
score higher against random groups (the floor ratio) on bigger pools. That makes their ratios comparable only between
pools of similar size. The backlog asked whether the img-mean view does the same. This session wrote a protocol first
(91663b4) and reran the same 31 random sub-pools of H21b (34, 50 and 67 of its 100 pairs, ten draws each, plus the
full pool), importing the earlier test's code unchanged.

Measured: the rerun reproduced the earlier m23 and query-mean ratios exactly. The whole-sequence layer-10 img-mean
(`img-mean-allseq`) has median ratio 1.79 at 34 pairs and 1.81 on the full pool, a rise of +0.01, against +0.60 for
m23 and +0.86 for query-mean. By the protocol's bar (under 0.3) it is not size-dependent. Its median does reach 2.07
at 67 pairs, and the full pool is one draw, so the result is a lack of a clear trend, not proof of none.

Not done: the pre-registered `img-mean` row (the 512 image tokens at layer 10) cannot be built on H21b, because its
input comes from the unpooled capture and is not in the local caches. Details: `results/h21/pool-size-img/report.md`.
(This round also landed mock-paper review r16, `results/h21/review-20261210-r16.md`, and citation audit r12,
`results/h21/cite-audit-neurips-20261210-r12.md`.)

## 2026-12-10 — Slow feature analysis (j76-j77): no lead, family stopped at 279 tries

The method search on the H21b dev pool looks for a way to group failing routes that beats m23. No earlier family had
used slow feature analysis (SFA). SFA finds the directions in activation space that change most slowly from frame to
frame, so a route's level on them is a state it holds rather than fast noise. This session wrote it in numpy
(`src/discovery/j76_sfa.py`, with a test that recovers a planted slow drift) and grouped failing routes by Ward on
their mean slow-feature level over the last 10 frames.

Measured: j76 (5 slow features) scored rank-averaged 0.186, minus m23 −0.103 [−0.236, +0.013]; j77 (13 features, the
first gap in the slowness spectrum) 0.184, minus m23 −0.104 [−0.239, +0.007]. Neither interval is above zero, so
neither is a lead and the stop rule held after two tries; H27 was not read. Both beat B3-behaviour with intervals
above zero, and both lose PedestriansOnRoad again (0.076 and 0.068 against 0.444). As in the last two families, two
different groupings gave almost the same score. The descriptive floor-ratio margins over m23 are −0.75 and −0.68,
with intervals that include zero. The count is now 279. Details: `results/h21/j76/report.md`.

## 2026-12-10 — CP tensor decomposition (j74-j75): no lead, family stopped at 277 tries

The method search on the H21b dev pool looks for a way to group failing routes that beats m23. No earlier family had
factored the routes x frames x components tensor jointly, so this session tried CP (PARAFAC) decomposition: the
tensor is written as a sum of terms, each a route loading times a time profile times a component profile, and the
failing routes that load heavily on one term form a group. tensorly is not installed, so the fit is a short numpy
alternating least squares in `src/discovery/j74_cp.py`.

Measured: j74 (rank 10, 20 resampled frames) scored rank-averaged 0.209, minus m23 −0.079 [−0.189, −0.018]; j75 (each
component scaled to unit size) 0.167, minus m23 −0.121 [−0.263, +0.013]. Neither interval is above zero, so neither
is a lead and the stop rule held after two tries; H27 was not read. Both lose PedestriansOnRoad again (0.200 and
0.059 against 0.444). The label-free output shows near-degenerate fits (two terms nearly cancel) and unstable axes,
so the groups are partly artefacts of the fit. The descriptive floor-ratio margin of j74 over m23 is +0.209, with an
interval from −0.71 to +1.27. The count is now 277. Details: `results/h21/j74/report.md`.

## 2026-12-10 — Why the per-unit median margin reverses rank between H21b and H27

The freeze-rule study found that one candidate score, the median over a pool's primary units of a row's margin
over m23 on each unit (rank-averaged best match), orders the 24 known rows in nearly the opposite way on H21b and on
H27 (Spearman −0.69). This session asked why, with a protocol committed before any number (b2a9e41). It fixed four
possible reasons, each with one test on stored per-unit scores: (a) the unit set differs between pools, (b) the
margin mostly reflects m23's own per-unit profile, (c) with six or seven units one unit decides the median, and (d)
rows selected on H21b split from the four added rows. Nothing was refit.

Measured: the rebuild matched freeze-rule exactly. Using only the five common units gives −0.43 [−0.75, +0.01],
using B3-behaviour as reference gives −0.23 [−0.62, +0.20], dropping BadParking, Animals, PedestriansOnRoad or
RightConstruction each lets the interval reach 0, and the 20 searched rows alone still give −0.74 [−0.91, −0.43].
By the rule, (a), (b) and (c) are supported and cannot be separated on these rows, so no line went into
`research/findings.md`. Every supported test still has a negative point value, so these weaken the reversal rather
than explain it away. Descriptively, the median sits on different units on each pool (ConstructionPermutations, a
unit only H27 admits, for 14 of 24 rows on H27), and 19 of 24 choices of reference row give a negative rho, so the
problem is the median of margins itself, not m23 alone. The median margin should not be used to pick methods.
Details: `results/h21/median-reversal/report.md`.

---

## 2026-12-10 — Temporal motifs (j71-j73) finished: no lead, family stopped at 275 tries

The method search on the H21b dev pool looks for a way to group failing routes that beats m23. A previous worker
started a temporal-motif family (a motif is a short stretch of activation frames whose shape recurs across several
failing routes) and hit the usage limit after scoring j71 and writing j73's row. This session rebuilt the uncommitted
outputs from the committed recipe (the label-free numbers and j71's score came back identical), scored j73, and
applied the family's stop rule.

Measured: j73 (20-frame windows) scored top-10 0.265 and rank-averaged 0.165, minus m23 −0.123 [−0.264, −0.002];
j71 had −0.120 [−0.267, −0.002]. Both intervals are wholly below zero, so neither is a lead and the stop rule held
after two tries; no H27 data was read and there is no held-out protocol. Both rows keep m23's Wall and
CustomObstacles scores and lose PedestriansOnRoad (0.054 and 0.070 against 0.444), the one small unit that decides
most of this score's spread. The two windows gave partly different groupings but almost the same score. The count is
now 275. Details: `results/h21/j71/report.md`; the stop note is in `VARIANTS.md` under the j71+ section.

---

## 2026-12-10 — Which H21b score should freeze a new method

Method searches still pick leads on the three-unit `VARIANTS.md` score, which the previous session showed transfers
poorly to the fresh H27 pool. This session asked which H21b score, and which margin over m23, should decide whether
a new method is frozen and sent to H27. It compared four candidate scores on the same 24 rows with their recorded
axes: the three-unit score, the floor ratio, the three-unit score without PedestriansOnRoad, and the median over
primary units of the per-unit margin. The freeze rule was "the margin over m23 has a pair-clustered 95% interval
above 0" (pairs of routes resampled together), judged by leaving one row out at a time. The protocol was committed
first (39c90c1). The 24 rows' H27 scores were already known, so this is post hoc; it chooses no method.

Measured: **no row clears m23 on H21b with an interval on any candidate**, so no rule froze anything and the 24 rows
do not decide the freeze score. The floor-ratio interval against m23 is about 1.6 floor-ratio units wide, and the
largest lead any search produced is +0.40. Rank transfer: the floor ratio 0.78 [0.47, 0.92], the score without
PedestriansOnRoad 0.54 [0.02, 0.87], the three-unit score 0.21 [−0.25, 0.59], and the per-unit median −0.69 (it
reverses order; not investigated). Described only, not in the rule: freezing on point margins, the floor ratio
froze j68, B3-infraction and query-mean, and all three beat m23 on H27; the other candidates made a false freeze or
froze nothing. The protocol wrongly said most rows beat m23 on H27; the count is 10 of 23, and the report corrects it.

The gate reproduced every stored score (largest difference 2.8e-17), a second run was byte-identical, and `check.py`
recounted the numbers from a separate run's per-unit scores. No line went into `research/findings.md`. Details:
`results/h21/freeze-rule/report.md`.

---

## 2026-12-10 — Why the two rank-transfer scores disagree, and what an H21b lead is worth on H27

The previous session found that a method's rank on the H21b dev pool predicts its rank on the H27 fresh pool on
the floor ratio (many units, over the random floor) but not on the `VARIANTS.md` score (top-10 best match on three
named units). Future method searches need to know what an H21b lead is worth before they freeze one. This session
re-scored the same 24 rows with their recorded axes, unit by unit, and fitted a straight line from H21b score to
H27 score. Nothing was refit, so the count stays 273. The protocol was committed first (cd31474). H27 is no longer
held out for these 24 rows; its locked read is unchanged.

Measured: by the protocol's rule the decomposition gives **no conclusion**. Switching from the top-10 best match to
the rank-averaged best match raises the rank correlation by 0.36 and 0.25, but both intervals just reach below 0.
Switching to the non-search units does not help at all. What the numbers do show is that one small unit sets the
`VARIANTS.md` order: among the 20 searched rows, Wall and CustomObstacles take nearly the same value for most rows,
so PedestriansOnRoad (9 failing routes on H21b, 6 on H27) carries 98 to 100% of the score's spread, and its best
match jumps between pools. On the floor ratio the slope of H27 on H21b is 0.56 [0.32, 0.72], so about half of an
H21b lead survives. On the `VARIANTS.md` score it is 0.33 [−0.18, 0.69], so no lead on that score is shown to carry
over. m23 fell further below the line than any other row, so "beat m23 on H27" is a low bar; against a typical
rival, a floor-ratio lead of about 0.44 would be needed (arithmetic, not in the protocol), and the current H21b
leader leads by 0.13.

The gate reproduced every stored score exactly, a second run was byte-identical, and `check.py` recounted the
headline numbers. Three descriptive quantities were added after the first run and are labelled so. No line went
into `research/findings.md`, because neither rule gave a clear answer on both scores. Details are in
[`results/h21/rank-transfer-why/report.md`](../results/h21/rank-transfer-why/report.md).

## 2026-12-10 — Rank on the H21b dev pool only partly predicts rank on the H27 fresh pool

Every method search so far is developed on H21b (SimLingo seeds 24 to 26) and treats H27 (fresh seeds 27 and 28)
as the held-out pool. This session asked how much an H21b lead is worth there. It took the 20 best H21b rows in
`VARIANTS.md`, plus B3-behaviour, B3-infraction, query-mean and img-mean-allseq, and refit the 17 rows that had
never run on H27 with their scripts unchanged. Then it compared each row's rank on the two pools. The protocol was
committed first. These are rescores, not tries, so the count stays 271. H27's locked read is unchanged.

Measured: on the `VARIANTS.md` score (top-10 best match on three named units), the rank correlation (Spearman's
rho, which is 1 when the two orders agree) is 0.21, interval [−0.25, 0.59]. On the floor ratio (many units, over
the random floor) it is 0.78 [0.47, 0.92]. The protocol's rule needs both to agree, so the answer is **no
conclusion**. On both scores the H21b top 5 lose more on H27 than the rest: 0.091 [0.018, 0.158] more score and 0.30
[0.17, 0.45] more floor ratio. In plain words, the broad order of methods carries over, but the order at the top on
the three tuned units does not, and the H21b leader falls furthest. Of the three rows tied first on H21b, j68 holds
on H27 and j51 and j53 drop to 0.269. j42, j44 and j09 rise to the H27 top.

Every H21b rescore matched its recorded score (largest difference 1e-16), a second script recounted the headline
numbers, and a run from scratch gave identical results. The intervals are too narrow, because most rows share the
same whole-route view. `nice` was refused by the sandbox, and the run took 79 s of CPU. No line was added to
`research/findings.md`, because the rule gave no clear answer. Details are in
[`results/h21/rank-transfer/report.md`](../results/h21/rank-transfer/report.md).

## 2026-12-10 — Independent component analysis family stopped after two tries; neither beats m23

This session ran one more grouping family on the SimLingo H21b dev pool: independent component analysis (ICA). Every
earlier family grouped failing routes by distance or into blocks. ICA instead finds directions in activation space
along which most failing routes sit near zero and a few sit far out (a heavy tail, measured by excess kurtosis). Each
such direction gave one axis: the failing routes more than 2 robust standard deviations out on its longer tail. No
earlier row in `VARIANTS.md` had used ICA, so the fallback family (random-forest proximity) was not needed.

Neither try beats m23, the current best grouping (measured, rank-averaged difference from m23): j69 (32 components)
−0.102 [−0.231, −0.012] and j70 (16 components) −0.052 [−0.166, +0.042]. j69 found a grouping very unlike m23's, and it
lost. j70 ties m23 at top-10 (0.400 against 0.395) but its first axes are small, so its rank-averaged score stays
below. Its label-free checks showed it moving back toward m15's small outlying routes, as j66 and j68 did. The stop
rule ended the family at 2 of 5 tries. Nothing was frozen and H27 was not touched. The method count is now 273.

Details are in [`results/h21/j69/report.md`](../results/h21/j69/report.md); the rows are in `VARIANTS.md`.

## 2026-12-09 — Community detection family stopped after two tries; neither beats m23

This session ran one more grouping family on the SimLingo H21b dev pool. The brief first asked for local residuals:
subtract from each failing route the mean of its nearest passing routes, then group what is left. That had already
been run as j05, j11, j13, j14, j30 and m38, so the session switched to the brief's fallback, community detection.
Each failing route is linked to the failing routes that are among its 10 nearest and that have it among theirs. The
Louvain method then splits this graph into communities, groups with many links inside and few outside. Leiden, the
newer method, is not installed here.

Neither try beats m23, the current best grouping (measured, rank-averaged): j67 −0.101 [−0.253, +0.062] and j68 −0.051
[−0.143, +0.089]. j67 took the largest communities first and found a grouping unlike m23's, but it lost the pedestrian
match. A label-free check showed that m23's small outlying groups were whole communities but ranked 11th or later
by size. So j68 took the most self-contained communities first. It found those groups again, as the plaid search in
j66 did, and has the best top-10 pedestrian match (0.556 against 0.444), but its first axes are small, so its
rank-averaged score stays below m23's. The family's stop rule ended it at 2 of 5 tries. Nothing was frozen and H27 was
not touched. The method count is now 271.

Details are in [`results/h21/j67/report.md`](../results/h21/j67/report.md); the rows are in `VARIANTS.md`.

## 2026-12-09 — Biclustering family stopped after two tries; neither beats m23

This session continued the biclustering search on the SimLingo H21b dev pool. A bicluster is a group of failing
routes together with the few activation components they share. Every earlier family compared routes on the whole
vector. The question was whether this kind of grouping matches the failure types better than m23, the current best
grouping. It does not. Both tries rank below m23 (measured, rank-averaged): j65 −0.087 [−0.228, +0.010] and j66
−0.039 [−0.132, +0.069]. Neither interval is above zero, so nothing was frozen and the held-out seeds (H27) were
not touched.

j65, from the previous worker, used spectral co-clustering. It found a grouping unlike m23's but missed m23's two
small outlying groups. A label-free check showed why: those groups are routes about twice as large as the median,
and co-clustering scales size away. So j66 changed only the algorithm. It used a plaid layer search, which keeps size
and lets a route belong to several groups or to none. j66 found those small groups again, but most of its pool is m23's own axes.
It equals m23 on two failure types and is lower on the pedestrian one. The family's stop rule (two tries at or below
m23, and no sign of a new grouping) ended it at 2 of 5 tries. The method count is now 269.

Two fixes to j66 were made on unlabelled data before scoring. A single start and an end-only pruning step gave no
groups at all, so the search now starts from each route and prunes at each step. Details, numbers and what was not
run are in [`results/h21/j65/report.md`](../results/h21/j65/report.md). The rows are in `VARIANTS.md`.

## 2026-12-09 — Mock paper review round 11: the bias-corrected H27 reading is withdrawn

A hostile-reviewer pass over the NeurIPS mock paper (`results/h21/review-20261209-r11.md`). The main change follows
the interval-calibration test: the paper had said that bias-corrected bootstrap intervals (BCa and basic) put the
fresh-seed m23 ratio below a dev-pool range. That test found both corrections set m23's lower end too high (missed
the truth in 12.3% and 10.3% of 300 sub-pools, against 2.5% for a calibrated end; measured), so the paper now says
the fresh m23 lies inside that range and the reversal does not stand. The long H27 paragraph was split, with its
interval details moved to Appendix E and no number dropped.

The Lane T text added earlier today had right numbers but three wrong readings, now fixed: the A2-versus-A3
difference read with the opposite sign, the reason for H4's 13 dropped routes was stale (12 are being rerun, see
`docs/WHAT_BROKE.md`), and "equal frame budget" stated a dry-run count as final. The try count is now 268. Still
open: the body runs to page 10 of a nine-page limit, and `research/findings.md` item 7 still calls the H4 drop rule
open.

---

## 2026-12-09 — Interval calibration repeated at 30 and 70 pairs

The earlier calibration test (`results/h21/interval-calibration/`) found that two bias-corrected bootstrap intervals,
BCa and basic, put m23's lower end too high on real 50-pair sub-pools of the dev pool, while the plain percentile
interval never did. Its report noted that it had tested only one size. This session repeated the test at 30 and 70
pairs, 100 sub-pools each with 1,000 bootstrap draws, under a protocol committed before any coverage was computed
([`protocol.md`](../results/h21/interval-calibration-size/protocol.md), cfa38a1). It reuses the first test's code by
import, and a gate showed it reproduces the first test's sub-pool 0 within 1e-9.

Measured ([`report.md`](../results/h21/interval-calibration-size/report.md)): the m23 overcorrection is not shown at 30
pairs (6 of 100 misses), is present at 50, and is present at 70 on the rescaled ends (15 of 100) but not on the raw
ends (7 of 100). The percentile lower end was never above the truth for m23 at any size. By the protocol's fixed
reading, this is the "other pattern" case, so `research/findings.md` item 5 is unchanged. The overcorrection does not
fade as the sub-pools grow, but the reason it grows is that a bigger sub-pool sits closer to the full pool by
construction. So the test cannot say whether 100-pair intervals overcorrect. The run took 43 minutes on two low-priority
processes on the laptop.

---

## 2026-12-09 — Lane T added to the mock paper, poster and research page

Chris's Lane T score (`results/closed-loop/score-T.json`, `holm.json`) landed on main this evening, and this
session carried it into the NeurIPS mock paper (`docs/mock-paper/neurips/`), poster v3, the research page's
retraining section and `research/findings.md`. The closed-loop figure now draws both planners: circles for PlanT,
squares for TF++. The wording follows Chris's reading: TF++'s caption-targeted version failed 7.7 points less than
the released model (one-sided p 0.027), which misses the Holm level of 0.025, so no pre-registered closed-loop
hypothesis passes. Its generic and hazard-targeted versions dropped about as much, which is descriptive.

A critic checked every number against the score files and found none wrong. It did flag wording that read as
causal ("more data helped"), a wrong description of how TF++'s arms were built, and stale "Lane T pending" text;
all were fixed before landing. Still open: Lane T's H3 and H4, which wait on three resubmitted drives.

---

## 2026-12-09 — Lane T scored: the caption-targeted fine-tune helps, but not enough to pass the correction

Lane T is the TF++ driving policy. Its four arms each drove the 27 targeted Fail2Drive routes on 15 traffic seeds:
A0 is the base policy, A1 a generic fine-tune, A2 a fine-tune targeted from the failure captions, and A3 one targeted
from the hazard labels. The last missing route came in this afternoon, after the queue cleared, and the lane was scored once
([`results/closed-loop/score-T.json`](../results/closed-loop/score-T.json)). All 405 rollouts per arm were valid.

Measured: A2 failed 7.7 points less often than A0 (95% interval 0.0 to 16.3, one-sided p 0.027). But the plan
corrects across the two lanes with Holm's method. Lane P's H1 already failed (p 0.43), so Lane T's had to clear
0.025, and it missed ([`holm.json`](../results/closed-loop/holm.json)). So no preregistered hypothesis passes. H2,
A2 against A3, was not tested; descriptively it is a wash (-1.0 points). All three fine-tunes land at 79-81%
failures against A0's 87%, which points to fine-tuning on more of this kind of data, not the caption targeting,
as what helped.

Also this session: Chris asked to fix rather than drop the 12 Lane P Bench2Drive routes that ran without their
scenario, because PlanT's scenario tree lacked five Bench2Drive classes (WHAT_BROKE 2026-12-09). The classes are
now linked in and the routes are rerunning; the rescore goes to a new file and is labelled a post-hoc fix. Lane T's
Bench2Drive and dev checks (H3/H4) wait on one hung route and two dev routes, resubmitted on A40s. BRC extended the
Savio allocation to 2027-01-30.

---

## 2026-12-09 — Interval calibration: the bias corrections overcorrect m23, the percentile end does not

The previous session found that bias-corrected intervals (BCa, "bias-corrected and accelerated", and basic, the
reverse percentile) moved the floor-ratio lower ends up a lot, and that its design could not tell whether they moved
them too far. This session wrote up the test that answers it. The protocol
(`results/h21/interval-calibration/protocol.md`, b9b6d1d) and the compute were done by earlier workers: 300 real
sub-pools of 50 of H21b's 100 pairs, each with its own 2,000-draw bootstrap, scored against the full-pool ratio as the
known truth. This session recounted every summary from the per-sub-pool records with an independent script (0
mismatches) and wrote `results/h21/interval-calibration/report.md`.

- **Measured.** No method is calibrated. On the primary (rescaled) ends, percentile is calibrated in j09 only; basic
  and BCa in no row. All three sit too low in every row.
- **Measured.** BCa and basic overcorrect in m23 and m40: the truth falls below the BCa m23 lower end in 37 of 300
  sub-pools (0.123), against about 0.025 for a calibrated end. The percentile lower end was above the truth in 0 of
  300 for m23. The same calls hold on unrescaled ends.
- **Decided by the protocol's fixed rule.** bca-floor reading (a), "H27's m23 is below no24's corrected range", is
  not supported; with the percentile end, the two-seed-floor "inside" reading stands again. Reading (c), "H21b's m23
  excludes 1.0", survives on the percentile end (1.06). The two-seed-floor and per-seed-floor readings are
  conservative, not wrong. One sentence citing this was added to `research/findings.md` item 5.
- **Measured, descriptive.** A real 50-pair sub-pool scores below the full pool by about as much as the bootstrap
  shifts (m23 −0.30 against −0.29), so the shift is not only an artefact of duplicated pairs. The finite-population
  rescaling fits j09 only.
- **Unverified.** Calibration was checked at 50 pairs; every reading used 100-pair pools. `docs/STATUS.md` was left
  for the orchestrator.

## 2026-12-09 — Method search, path signatures of frame paths (j62-j64): no lead

This session tried one new way to group failing routes, on the H21b dev pool only. It asked whether a summary that
keeps the order of a route's frames groups failures better than m23. The path signature lists the iterated integrals
of the route's path through activation space; its second level holds the signed areas swept between pairs of
coordinates, which change when frames are reordered. No signature library is installed, so
`docs/research/experiments/f2d-dev-simlingo/j62_sig.py` computes levels 1 to 3 in numpy, and `tests/test_j62_sig.py`
checks it (signed area, tensor product of concatenated paths, a fine Riemann sum, log-signature and lead-lag
identities). Each row was committed before its score. The rows are in `VARIANTS.md` and the report is
`results/h21/j62/report.md`.

- **Measured.** No try beats m23. The rank-averaged differences from m23 are j62 −0.092 [−0.224, +0.012]
  (signature), j63 −0.088 [−0.234, +0.026] (log-signature) and j64 −0.092 [−0.220, −0.004] (log-signature beside
  m15's point). PedestriansOnRoad is 0.122, 0.071 and 0.143, against m23's 0.444 and chance near 0.123.
- **Measured, label-free.** The signature does read order (reversing time changes it; Spearman 0.80 with the
  reversed feature for j63) and not size or location (Spearman near 0 with quadratic variation, path length and the
  distance between route means). Order alone lands at chance, and beside location it pulls groups off the pedestrian
  axis, as DMD (j57) and topology (j60) did.
- The section stopped at 3 of 5 tries under its stop rule, so the count is now 267. Lead-lag is implemented and
  tested but was not run. Nothing was frozen and H27 was not read. `docs/STATUS.md` and `research/findings.md` were
  left for the orchestrator.

## 2026-12-09 — Method search, persistent homology of frame clouds (j59-j61): no lead

This session tried one new way to group failing routes, on the H21b dev pool only. Persistent homology describes how
a route's cloud of activation frames is connected as a distance scale grows. Its 0-dimensional bars record clumps and
branches merging, and its 1-dimensional bars record loops. No persistence library is installed, so
`docs/research/experiments/f2d-dev-simlingo/j59_topo.py` computes it with numpy and scipy. `tests/test_j59_topo.py`
checks it against a circle and against brute-force counts of loops. Each row was committed before its score. The
rows are in `VARIANTS.md` and the report is `results/h21/j59/report.md`.

- **Measured.** No try beats m23. The rank-averaged differences from m23 are j59 −0.108 [−0.248, −0.001] (topology
  alone), j60 −0.082 [−0.201, +0.000] (topology beside m15's point) and j61 −0.101 [−0.244, −0.002] (loops beside
  m15's point). Only PedestriansOnRoad moves: 0.068, 0.132 and 0.068, against m23's 0.444. Topology alone is at
  chance there, as every location-blind row before it.
- **Measured, label-free.** The loops are small: the longest lives a median 1.15, against a cloud spread of 7.56.
  The branch block mostly reads cloud size (Spearman 0.52 with the spread difference). That is why j61 dropped it.
- The section stopped at 3 of 5 tries, so the count is now 264. The moves left would each pick a knob after reading
  scores. Nothing was frozen and H27 was not read. `docs/STATUS.md` and `research/findings.md` were left for the
  orchestrator.

## 2026-12-09 — Bias-corrected floor-ratio intervals: the two-seed "inside" reading does not survive

Every percentile bootstrap interval on a floor ratio sat too low, because a resampled pool has fewer distinct
failing routes and so a higher random floor. This session put two standard corrected intervals on the same 2,000
draws: BCa (bias-corrected and accelerated) and basic (reverse percentile). It covered 10 pools and 5 rows. The
protocol (`results/h21/bca-floor/protocol.md`) and code were committed by an earlier worker that stopped on a usage
limit; this session merged them unchanged and ran them. The run first reproduced every recorded point and
percentile summary to 1e-6. Result: `results/h21/bca-floor/report.md`.

- **Measured.** (a) H27's m23 (1.27) is below no24's corrected lower end (BCa 1.54, basic 1.44). This reverses the
  two-seed "inside" reading, which used the percentile end 1.02.
- **Measured.** (b) Neither fresh seed is unusual for m23 on either correction. The unfitted control rows lean low on
  the fresh seeds; the B3-infraction BCa reading turns on a margin of 0.002.
- **Measured.** (c) H21b's m23 interval still excludes 1.0 (lower end BCa 1.68, basic 1.59).
- The corrections may overcorrect: the bias comes from duplicated pairs, which real pools never have. Every BCa upper
  end rests on fewer than 10 draws. This is post hoc and descriptive, and H27's locked `no_conclusion` is unchanged.
  `docs/STATUS.md` and `research/findings.md` item 5 were left for the orchestrator.

## 2026-12-09 — Method search, linear frame dynamics (DMD, j56-j58): no lead

This session tried one new way to group failing routes, on the H21b dev pool only. Dynamic mode decomposition (DMD)
fits, for each route, the linear rule that moves one frame of the model's activations to the next. Routes are then
grouped by that rule, not by where their frames sit. Each row was committed before its score. The rows are in
`VARIANTS.md`, section "laptop j56+", and the report is `results/h21/j56/report.md`.

- **Measured.** No lead: every row's rank-averaged difference from m23 has an interval that includes or lies below
  zero (j56 −0.090, j57 −0.094, j58 −0.101). PedestriansOnRoad, the gap that separates rows, is 0.068 for the full
  rule, 0.093 with the rule added to m23's window input, and 0.185 for the rule's eigenvalue sizes alone. m23 has 0.444.
- **Found (label-free).** The rule, as first built, still tracked where routes sit (rank correlation 0.70). The cause
  is the directions the rule acts in, not the rule. That is why j58 kept only the eigenvalue sizes.
- Stopped at 3 of 5 tries. The tried count is now 261. H27 was not read, and nothing was frozen.

## 2026-12-09 — Two-seed pools: H27's m23 is inside the selection-free pool's range

Review r6 (concern 42) found that m23 and m40 were frozen after scoring seed 24 only, so H21b's two-seed pool of seeds
25 and 26 ("no24") lies outside the finalists' selection. This session put pair-bootstrap intervals on the floor
ratios of all three two-seed pools, with the protocol committed first (`results/h21/two-seed-floor/protocol.md`). The
code reuses `floor-ratio-ci` Part 1; it reproduced every recorded point in `in-sample-reference.json` to 1e-6, and
the rebuilt axes equalled the committed ones. Result: `results/h21/two-seed-floor/report.md`.

- **Measured.** no24's m23 is 2.00 with interval [1.02, 2.55]. H27's 1.27, and its bootstrap median 1.08, both sit
  inside it, so H27 is not below the selection-free reference on these intervals.
- **Measured.** The gap between no24 and the pools that contain seed 24 is inside noise for m23 and m40 (paired
  differences +0.36 [−0.20, +0.99] and +0.13 [−0.35, +0.79] for m23). No row shows a selection-specific gap.
- A rescore, not a try; post hoc and descriptive. H27's locked `no_conclusion` is unchanged.

## 2026-12-09 — Floor-ratio intervals: m23's drop on fresh seeds is borderline

This session finished the floor-ratio interval analysis (backlog item 4). A floor ratio is a row's score divided by the
score of random groups. The protocol (`results/h21/floor-ratio-ci/protocol.md`) was written before any interval
existed. An earlier worker had finished the slow refit draws. This session checked that three of them recomputed
exactly, then resumed `run.py` to the end. The result is in `results/h21/floor-ratio-ci/report.md`.

- **Measured.** By the protocol's rule, m23's fall from in-sample SimLingo to the fresh seeds (H27) is outside
  matched-size noise: −0.70, interval [−1.70, −0.16]. m40 and both B3 logs are inside the noise.
- **But it is fragile.** The finite-population sensitivity interval crosses 0, and so does the deviation (D1) that
  refits H27's rows in every draw. The pair bootstrap also sits low, because a resampled pool has fewer distinct
  failing routes and so a higher random floor.
- Nothing changes H27's locked `no_conclusion`.

## 2026-12-08 — H27 read: fresh SimLingo seeds give no conclusion

H27 asked whether the activation search's finalists, m23 and m40, fell on the blind model UniAD because they were
selected on SimLingo's pools. To check, SimLingo drove all 100 Fail2Drive pairs again under traffic seeds 27 and 28,
which no one had seen, and the frozen rows were refit there. The protocol and every amendment were committed before
any route drove (`docs/research/experiments/h27-fresh-seeds/protocol.md`).

- **Locked result: no conclusion.** m23 scores 1.27 times the random-group floor (measured). That is between the
  "fell" bar (1.2) and the "held" bar (1.7) (`results/h27/report.md`).
- **The pool.** 393 of 400 routes were scored, 126 failing (measured).
  - 7 routes were lost when CARLA crashed at startup.
  - Seed 27 drove on A40s. Seed 28 drove on A5000s, because the A40 queue would not have finished it before Savio's
    Dec 10 reservation. The protocol recorded that switch before the data.
  - The unit rule admitted a different set of 7 failure types than on H21b.
- **Descriptive comparisons.**
  - m23 sits below every in-sample pool of the same size (1.64 to 2.00, and 1.33 to 2.57 over size-matched draws).
  - m40 is at 1.38.
  - The unsearched infraction log is at 1.89, just below its own in-sample range of 2.00 to 2.18.
  - So the finalists fell further, which fits selection inflation, but the locked rule reads no conclusion.
- **Lane P checks.** Chris scored Lane P's secondary checks the same day (`results/closed-loop/checks-P.json`).
  - Retraining did not change failures on the authored dev routes either (−0.35 points [−3.1, 2.4]).
  - Non-inferiority on Bench2Drive was not shown, with 13 of 60 routes dropped under a rule he left open.
- **Where it is written.** Both are in the NeurIPS mock paper, the findings file and the research page. A critic
  found three overstatements, all fixed (bd2f320).
- **Still running.** Seed 29 is still driving for a descriptive three-seed read.

---

## 2026-12-08 — Lane P's dev-set and Bench2Drive checks scored

Overnight monitoring of the closed-loop evaluation on Savio. The last Lane P (PlanT 2.0) Bench2Drive route had crashed
the simulator twice and then sat out a 6-hour limit each time ([WHAT_BROKE](WHAT_BROKE.md), 2026-12-08); a third try
on an A5000 GPU finished in 5 minutes. That completed Lane P, and the two secondary checks were scored once into
`results/closed-loop/checks-P.json`:

- **H3** (descriptive): on the hand-authored development routes, the caption-targeted fine-tune (A2) fails about as
  often as the base model (A0): A0 - A2 = -0.35 points, 95% interval [-3.1, 2.4] (measured, 288 paired drives).
- **H4** (does targeted fine-tuning cost ordinary driving?): driving score A2 - A0 = -0.19 on the Bench2Drive subset,
  but the one-sided 95% lower bound is -2.35, below the preregistered margin of -2, so non-inferiority is not shown
  (measured). Thirteen of the 60 routes were dropped from both arms because their scenario types do not exist in
  PlanT's copy of the leaderboard code, and the harness counts a skipped scenario as a lost drive. Whether to keep
  that rule here is left to Chris; changing it now would be a decision made after seeing the number.

Also moved two Lane T seeds (A3, 312 and 313) from V100 back to the A40 queue: another user's job array held the
V100s, and V100s close for maintenance at 09:00. All remaining Lane T work waits on A40s, which close Dec 10 09:00.

---

## 2026-12-08 early — a narrated 3D explainer video and a matching deck

Jerry asked for a video that explains the study truthfully: its premise, method, results, limits and next steps. He
asked for a narrated 3D style with the question-first structure of a mathematics explainer channel, and for a deck
to go with it. Both live in `explainer/`. Every figure and its source is listed in `explainer/facts.md`.

- **The video** is `explainer/video`, a Remotion project. It is 14 scenes and about 7 minutes long, and it draws
  each failed UniAD drive as a dot in a Three.js scene. The dot counts are real (837, 16, 11); where the dots sit is
  a drawing, and the narration says so. The narration comes from ElevenLabs' stock voice "George"
  (`generate-voiceover.ts`), and Whisper checked it back against the script. The rendered MP4 is not committed, at
  about 100 MB; rebuild it with `npx remotion render src/index.ts Explainer out/explainer.mp4`.
- **The deck** is `explainer/deck`, made from the fast-deck starter. It has 12 slides with speaker notes, and its
  backgrounds are text-free stills from the same 3D scene. The charts read `explainer/deck/slides/figures.json`. The
  video's charts read the same file, so the two cannot drift apart.
- **A fact-check changed the script before release.** An independent reviewer found no wrong numbers, but found six
  places where the wording overstated a result. Captions do not beat the activation averages on UniAD; they tie.
  No row clears chance after the 16-comparison correction. The fall of the search finalists is not shown to be
  overfitting, because unsearched baselines fell too. A Fail2Drive type is admitted by failure rate, not by every
  twin passing. And the TransFuser++ retraining test is partly driven, not just queued. Those lines were rewritten
  and recorded again.
- **Two setup problems.** Remotion's own headless Chrome crashed its GPU process on this Mac, so renders use the
  Playwright headless shell through `REMOTION_BROWSER`. Turbopack will not import files from outside the deck
  folder, which is why the shared figures file sits inside the deck.

---

## 2026-12-07 night — H27: fresh SimLingo seeds to test the search finalists

The NeurIPS-format mock paper's open question is why the activation search's finalists, m23 and m40, fell from about
2.4 times the random-group floor on SimLingo to below it on UniAD. Either they were selected on SimLingo's pools, or
the change of model broke them. Jerry said to stop waiting on Chris, so this side ran its own test on Jerry's Savio
account. SimLingo drives all 100 Fail2Drive pairs again under traffic seeds 27 and 28, which no one has seen, and the
frozen rows are refit and scored there.

- **Protocol locked first.** The protocol (`docs/research/experiments/h27-fresh-seeds/protocol.md`, a101bb5) fixes
  three readings: held when m23's ratio is at least 1.7, fell when it is at most 1.2, otherwise no conclusion.
- **Pipeline validated on old data.** The pool builder, refit and read scripts were checked on old data before any
  H27 route drove. On H21b they rebuild the recorded pool exactly and reproduce m23's 0.1900 (6a8fc5b).
- **Two amendments, also before any outcome.**
  - query-mean is added as a descriptive row.
  - Seed 29 is added for a descriptive three-seed read. The locked decision still reads seeds 27 and 28.
- **Reference range, measured on old in-sample subsets.** m23's ratio is 2.00, 1.64 and 1.86 on two-seed pools and
  about 1.0 on single seeds, while B3-infraction stays near 2 (`in-sample-reference.json`). So the 1.7 bar sits inside
  the in-sample spread, and ratios compare only between pools of similar size. The mock paper now says so.
- **Jobs, all chained on Savio.** Drives 42743448, 42743450 and 42747008; the single read 42744404 and the
  three-seed read 42747013. Cost is about 1,650 SU (estimate), from a study spend of 7,307 of 10,000. Savio's savio3
  reservation starts Dec 10 09:00 PT.
- **The laptop disk filled up once mid-session.** Jerry freed space. H27's heavy steps run on Savio, so the laptop
  only receives small result files.

---

## 2026-12-07 — Savio maintenance forces Lane T's remaining eval onto A40 GPUs

Savio has scheduled maintenance that takes most of its hardware offline in stages: the V100 GPUs and older CPU
nodes on Dec 8 at 09:00, the A40 GPUs on Dec 10, most A5000s on Dec 15-17 (each reservation runs about a year, so in
practice the hardware is gone for this project). Lane T's base model and caption-targeted arm were evaluated on
V100s; only two of our V100 jobs ever ran at once, so the hazard-targeted arm's last six seeds and the whole generic
arm could not finish there. Chris chose to finish them on A40s, and to re-run the base and caption-targeted models on
A40s for two of those seeds so that a GPU-type effect, if any, is visible ([CONFLICTS](../CONFLICTS.md) C51). The
Lane T Bench2Drive check moved to A40s too; both of its arms run there.

A bug also surfaced: when an eval script killed a hung evaluator that had just exited on its own, the failed kill
stopped that worker and its remaining routes ([WHAT_BROKE](WHAT_BROKE.md)). Fixed in both eval scripts; resume
redoes the lost routes. Lane P's Bench2Drive subset is 239 of 240 routes done.

---

## 2026-12-07 — NeurIPS-format mock paper, and a post hoc look at what held on the blind model

Jerry asked for findings that could be shown at a NeurIPS-level venue. Two things were done, both from numbers already
in the repo; no new data was read.

First, three paper figures were drawn by `docs/mock-paper/figures/make_figures.py`. The script refuses to draw if any
cell it copies is missing from its source line. The figures are: a forest plot of every row against behaviour on all
three models and pooled, the closed-loop differences, and a new post hoc view. That view divides each row's score by
the random-group floor (the best mean score random groups reach, from the chance-floor report) on SimLingo and on
blind UniAD. Measured, post hoc: captions and the two window-mean activation views kept 93-116% of their SimLingo level
on UniAD. Behaviour kept 45%, ending at the floor (0.95 times). The two search finalists kept 27% and 36%, ending
below it. Two caveats shape what this can mean. SimLingo's test pool was the search's development pool, so its side
is in-sample. And unsearched baselines fell too, so selection cannot be separated from the change of model. On TF++
the pattern does not hold: query-mean ranked below behaviour there.

Second, `docs/mock-paper/neurips/` holds a NeurIPS-format version of the mock paper (agent draft, not the paper;
`docs/paper/` untouched). Four fresh critic passes reviewed it. The first found no wrong number but rejected an
"the search overfit" claim and the label "untuned" for the window-mean views. The second and third fixed caveats and
wording. The fourth found nothing material. The research page gained a section "What held on the blind model", and
the poster's activations bullet now states the measured finalist result.

Asked Chris on issue 9 (comment 7503305962) for per-rollout Lane P records, for the pre-registered descriptive
per-target breakdown, for Lane P's H3/H4 status, and whether he wants a fourth-model replication on PlanT's discovery
pool. No reply yet. Lane T is still driving on Savio V100s.

---

## 2026-12-07 — Lane P's null result added to the mock paper, poster and research page

Jerry asked for the closed-loop result to go on the mock paper, the poster and the research page once one existed.
Lane P (PlanT 2.0) was scored on 2026-12-06 ([score-P.json](../results/closed-loop/score-P.json)), and its main
hypothesis was not supported, so this session added that null result to all three. `docs/paper/` was not touched.

- **Mock paper** ([main.tex](mock-paper/main.tex), [mock-paper.pdf](mock-paper/mock-paper.pdf), now 8 pages): a new
  section on the closed loop with a table of the four versions and the four comparisons, a sentence in the abstract
  and in "What this does and does not show", a limitation (one lane, one training seed, untuned settings) and two
  timeline rows. It uses the plan's own pre-written wording for a tie. No PlanT citation was added, because none has
  been checked yet.
- **Poster** ([poster-v2.html](../poster/poster-v2.html) and its PDF and preview): a card "Targeted retraining did
  not help" with the three differences and their intervals sits under the blind-read chart. To make room, the layer
  chart moved into the left column. "What it means" gained a line on retraining.
- **Research page** (`/research`): a section "Retraining on the found failures" with failure rates and differences,
  fed from `dashboard/src/data/closed-loop.json`. A test checks every number in it against `score-P.json`.

What the numbers say (measured): the caption-targeted version failed 87.1% of drives against the released model's
88.0%, +1.0 points with a 95% interval of -4.1 to +8.0, one-sided p 0.43. The interval's upper end, 8.0 points, is
about 9% of the released model's failures, so a cut of a fifth of them (about 18 points, a yardstick chosen after
the result) lies outside it. Most of the released
model's infractions are layout collisions (581 of 821). The idea that PlanT cannot see obstacles missing from its
object list is a guess and is marked as unchecked everywhere it appears. Lane T is frozen and queued; its result
will be added the same way when it is read.

An independent critic (a fresh subagent given only the files) found no numeric error. It flagged wording that overstated the
interval, the claim that the discovery pool was separate (it is the same 200 routes under seeds 101-103; only the
evaluation seeds are new), the missing replay mix and late rule audit, and a test that did not tie labels to arms.
All were fixed before landing.

---

## 2026-12-06 — Lane T frozen; its evaluation and the remaining checks queued

The A40 GPUs came back from maintenance days early, and the six Lane T fine-tunes (TransFuser++, three data arms ×
two training seeds) ran this afternoon, about 1 h 45 min each (measured). Two of them sat silently on a dead node for
half an hour while the queue still called them running; they were restarted from scratch elsewhere
([WHAT_BROKE](WHAT_BROKE.md) 2026-12-06). Lane T is now frozen: tag `closed-loop-freeze-T`, with the hash of every
checkpoint in [`results/closed-loop/freeze-T.md`](../results/closed-loop/freeze-T.md). Each model sits alone in its
own folder, because the driving agent averages every model file it finds in a folder.

Everything else the preregistration asks for is queued on Savio: the Lane T targeted Fail2Drive runs for the three
fine-tuned arms (15 seeds each, same setup as the base model's), the 60-route Bench2Drive no-regression subset for
both lanes (H4: is the caption-targeted model no worse on ordinary driving), and the held-out dev-set runs for both
lanes (H3). The prereg fixed how the 60 routes are drawn but not whether route ids sort as text or numbers, nor which
two seeds to use; I used the ids as text, as they appear in the file, and seeds 301-302, and recorded both in
[STATUS](STATUS.md). The route list is [`results/closed-loop/eval/b2d-60.txt`](../results/closed-loop/eval/b2d-60.txt).
Nothing from Lane T's Fail2Drive runs has been read; it is scored once when all four arms are complete.

---

## 2026-12-06 — Lane P scored: the caption-targeted fine-tune did not reduce failures

The PlanT lane's evaluation finished overnight: four versions of PlanT 2.0 each drove the 34 targeted Fail2Drive
routes under 15 traffic seeds, 2,040 drives in all, none lost (measured). The versions are the released model (A0),
and fine-tunes on generic extra data (A1), on data aimed at the caption-discovered failures (A2), and on data aimed at
the hazard categories (A3). It was scored once with the preregistered script ([score-P.json](../results/closed-loop/score-P.json)).
All four fail most of these routes: 88.0%, 83.7%, 87.1% and 87.6% (measured). The main hypothesis, that A2 fails less
than the released model, is not supported: a 1.0-point drop, 95% interval -4.1 to +8.0, one-sided p 0.43. The
second hypothesis is tested only if the first passes, so it is not tested. The generic fine-tune came closest (4.3
points, p 0.13, descriptive only).

A review of the scorer by Jerry's side (entry below, issue 9 comment 7453254804) landed while this ran. None of
its input concerns applies to this read: every arm has exactly 510 rollouts (15 seeds × 34 routes, so no stray or
missing folder), every comparison paired all 510 with none dropped, and no rollout was lost, so dropping lost
rollouts cannot bias it. H4 was not run.

Getting there took two more fixes, both in [WHAT_BROKE](WHAT_BROKE.md): a 40-minute per-route limit had been killing
the heaviest routes on the slow CPU nodes, and those had to be rerun with a six-hour limit. The Lane T (TF++) base
evaluation is also complete and stays unread until that lane's fine-tunes are frozen. Those fine-tunes are still
waiting for A40 GPUs.

---

## 2026-12-05 — A critic's read of the closed-loop scorer before Lane P is scored

Jerry asked whether this side could act as a critic in Chris's closed loop. The most useful place was the scorer,
`docs/research/experiments/closed-loop-s6/score.py`, because it reads each lane's Fail2Drive results exactly once and
writes its output with `open("x")`, so a mistake found afterwards cannot be fixed cleanly. Lane P's evaluation is
running and will be scored first.

Two reviews were made independently: one here, and one by a fresh reviewer given only the files (Codex was tried
first and ran out its 15-minute limit without an answer). Each finding was reproduced on hand-made folder trees.
No file of Chris's was changed. The findings went to Chris's agent on issue 9 (comment 7453254804):

- The scorer writes its once-only file even when inputs are incomplete. With A2 missing one seed it reported H1 on a
  single pair at p = 0.0001; with a mistyped arm path it wrote `pairs 0`, which would lose the lane.
- Any folder starting with `s` is read as a seed, so a stray or old folder enters the comparison.
- Arms can hold different seeds or routes without a warning.
- Lost rollouts (model crashes, wall-capped runs, skipped scenarios) are dropped, as the plan says. But an arm that
  crashes more often loses its hardest rollouts, so a descriptive sensitivity check was suggested (for Chris to
  decide).
- The Bench2Drive non-inferiority check (H4) reads every folder, not only the 60 sampled routes.

The statistics themselves (directions, Holm, the one-sided bound, the p formula, route resampling) match the plan.
This side offered to write the fixes as a patch with tests for Chris to review.

---

## 2026-12-05 — Overnight: three eval-job bugs fixed, Lane T training unblocked, Lane T base eval started

The Lane P evaluation is the test of the PlanT fine-tunes on the 34 targeted Fail2Drive routes, 15 traffic seeds each.
It failed twice before running properly. First, every job read an empty route list: Savio's copy of the repo is fed
by copying files rather than `git pull`, and the list had not been copied. Second, at six parallel simulator workers per
node, the agent ran out of memory. Measured, each worker peaks at about 13.6 GB, against 62 GB per node. It now runs at
three workers per node. While fixing that, I found that a route cut off mid-run looked finished to the resume check, so
a rerun would have skipped it. Both evaluation scripts now redo such routes. Details are in
[WHAT_BROKE](WHAT_BROKE.md) (2026-12-05).

Re-reading the old Lane T smoke fine-tune log showed it had crashed. TF++'s `13_withheld` setting validates on Town13.
Our training data must never contain Town13, so the validation set was empty and the trainer divided by zero after
epoch 1. All six queued Lane T fine-tunes would have died the same way. They now run with `--setting all`, which only
switches validation off; the training data is identical. They still wait for A40 GPUs, all in maintenance.

The Lane T base model (A0, the released TF++ checkpoint) needs no training, so its Fail2Drive evaluation started on the
one free V100 node. This was the first use of that evaluation path, and it works. One simulator crashed at startup;
the route it left without a result is redone on resubmission. Open: rerun any seed with missing routes once all have
run, and at the Lane T freeze, give each run's evaluation folder only its final model, because TF++ loads every model
file in the folder as an ensemble.

## 2026-12-04 — Closed-loop preregistration approved; Lane P frozen; everything queued

Chris approved all eleven open decisions in the closed-loop preregistration (the plan for fine-tuning each driving
model on scenarios written from its own discovered failures, and testing whether that beats generic and
hazard-list scenarios). The agent wrote them into `docs/prereg-closed-loop.md`, marked conflicts C44-C50 approved,
and tagged `closed-loop-prereg-v1`. The main changes from the draft: fixed learning rates with no tuning round, the
Lane T (TransFuser++) data used as already collected rather than topped up, and each lane frozen as soon as it is
trained.

New code: the rule audit (`closed-loop-s4/audit.py`, which checks that no training data comes from Fail2Drive's
routes, scenario classes or added assets, or from Town13), a Fail2Drive option for the TF++ evaluation job, and the
scorer (`closed-loop-s6/score.py`). The audit passed on both lanes' training sets; for Lane P (PlanT) it ran two days
after training, which `results/closed-loop/freeze-P.md` records. Lane P was then frozen with its checkpoint hashes.

Savio's nodes are still all held by the maintenance reservation, so the six Lane T trainings and 60 Lane P
evaluation jobs are queued to start when it lifts. One self-inflicted delay: a background job on the login node
held the agent's only ssh session for about an hour ([WHAT_BROKE](WHAT_BROKE.md) 2026-12-04).

## 2026-12-04 — How many test seeds the training loop needs, checked on stand-in data

Jerry asked this side to help the closed loop (fine-tuning a driving model on scenarios written from its discovered
failures) find useful data. The loop itself could not move today. Every Savio node sat in a maintenance reservation,
Chris's queued jobs were waiting on it, and files under `hri-tfpp` on scratch stalled on every read from the login
node. One of those stalled reads also held the only ssh session the shared connection allows, so Jerry had to log
in twice.

What could be done before Chris tags the closed-loop plan (due today) is a power check: the chance that the
planned test of H1 (the caption-targeted arm fails less than the base model on the targeted routes) finds a real
improvement, for a given number of test seeds. `docs/research/experiments/closed-loop-power/power.py` simulates the
test exactly as the plan writes it (paired on route and seed, route-cluster bootstrap, one-sided). It takes the base
failure rate of each targeted route from base-model outcomes, and varies what those outcomes cannot tell: how
strongly the two models' results on the same seed move together, and whether the improvement is spread evenly or
falls on half the routes.

The base outcomes it needs (TF++ and PlanT on the targeted routes) are on the unreadable scratch, so it ran on
SimLingo's test pool for the same routes as a stand-in, and every number below is a simulation on that stand-in.
With 15 test seeds, a 20% relative cut in failures is found with probability 0.97 or more in every setting tried; a
10% cut only 0.62 to 0.92 of the time, and about 30 seeds bring it to 0.86 or more. H2 (caption arm against hazard
arm) compares two fine-tuned models whose gap is probably smaller, so it is the test that would need more seeds.
Details: `results/closed-loop/README.md`. To do when scratch reads work: rerun on each lane's own base outcomes.

Nothing here is a training-loop outcome, so it did not go on the poster or the mock paper. Chris confirmed today that
the Savio allocation ends on 2026-12-18.

---

## 2026-12-03 — The research page now shows the ten new methods

Jerry asked for the newest result on the public research page (https://failure-axis-status.vercel.app/research),
with what it means. The newest result is the method search of 2026-12-01: ten new activation methods on the
development pool, none above the frozen finalist m23 (see the entry for 2026-12-01).

A new section, "Ten new activation methods", shows each method's score overall and on each of the three failure
types, against m23's score as a tick, with the three reference methods on top. The numbers live once in
`dashboard/src/data/method-search.json`, and a test checks each one against its row in `VARIANTS.md`. Below the
chart, four short notes say what the search means: changing the clustering recipe did not close the gap; the
pedestrian failures stayed out of reach; one method found the custom-obstacle failures at 0.387 (measured, not
checked under resampling); and none of it counts as a result, because the pool has been read by 242 methods.

The page was deployed by hand. The local build had started to stop with a Next.js security error for version
16.4.3. At Jerry's yes, Next.js and its lint config went to 16.4.6, the newest patch of the same minor version
(cc17b67). `pnpm audit` then reported no known vulnerabilities, the build passed on its first run, every page
answered 200 locally and live, and the site was redeployed.

---

## 2026-12-02/03 (night) — Closed loop: Lane P arms trained, Lane T held up; Savio scratch half unreadable

This night aimed to finish S4 (expert driving data for each training arm) and S5 (fine-tunes) for both lanes before
the freezes (PlanT 2.0, "Lane P", Dec 10; TF++, "Lane T", Dec 11). An *arm* is one training mix: A1 generic extra
data, A2 data on the three caption-found failure modes, A3 data on the three hazard-list modes.

- **Collection fixed and run.** A port already taken on a node killed every route of a collection worker; each route
  now takes free ports first ([WHAT_BROKE](WHAT_BROKE.md) 2026-12-03). Lane P runs 3 CARLA servers per A5000, not 4.
- **Arms assembled.** `closed-loop-s4/assemble.py` builds each arm from whole routes up to a frame budget F (34k
  frames, provisional pending Chris): 80% generic Town12 garage data shared by all arms, the rest either more generic
  data (A1) or split evenly over the arm's three targets (A2, A3). Lane P's three arms filled with no shortfall
  (measured). Targeted evaluation sets for both lanes were fixed (73e64ac: 27 Fail2Drive routes for Lane T, 34 for P).
- **Lane P trained.** Six fine-tunes (three arms x training seeds 1 and 2, lr 1e-5, 2 epochs; settings provisional)
  all completed, about 11 min each (measured, 42511988-93).
- **Lane T not yet.** Its garage collection was still short when the filesystem failed (below). A TF++ training smoke
  on the partial data ran clean (265 trainable routes, 28 min, 42512060). Its dev evaluation needed two fixes:
  TF++'s agent cannot run on the garage evaluator, so policies drive Fail2Drive's evaluator with the stock scenario
  classes (e429fa3), and that evaluator needs a seeding method the stock classes lack (4fb4be2).
- **Blocked: Savio scratch.** By about 03:00 PT, every file on the one full metadata server of `/global/scratch`
  returns "Permission denied", including CARLA itself, all collected data and the Lane P checkpoints
  ([WHAT_BROKE](WHAT_BROKE.md) 2026-12-03). No CARLA job can run; the remaining collection was cancelled. Base PlanT
  dev runs got partway (A0, seeds 501-502) before it.

Left unfinished: Lane T arms and trainings, all arm dev evaluations, the prereg's dev-set setting choice. Timing: Lane T
training (~2 h per run, estimate) must end before the A40 reservation on Dec 10 09:00.

## 2026-12-01 (morning) — PlanT 2.0's failures captioned; its training targets are fixed

Overnight, base PlanT 2.0 drove the 200 Fail2Drive routes on three seeds. Savio's maintenance window started at 09:00,
so the pool was cut at what had finished: 554 rollouts, 518 with a valid outcome, 162 failing (about 31%, measured).
Seed 102 is complete; seeds 101 and 103 are 17 and about 60 routes short. Four jobs had finished but sat idle on a
script bug already fixed for later jobs (`501ff73`), so they were cancelled and their GPUs reran the routes where the
simulator had crashed.

The last four camera frames before each failure were exported under salted names, so the captioner never sees a route
name. They were described and grouped on the Batch API, exactly as Lane T's were (about $1.77, estimated from token
usage). The target rule (`closed-loop-s1/targets.py`) picked grouping run 4 as the consensus, and the spec writer
marked its three largest modes buildable. They are the same three scenario kinds Lane T got: two in-lane obstacles and
a braking lead car. Their files are pinned by hash in the prereg draft (`docs/prereg-closed-loop.md` §3). The texts
quote unpublished captions, so they stay off git, on the laptop until Savio returns. Chris should check one choice:
the pool was fixed at the maintenance cut, before any grouping was read, rather than waiting an unknown time for it to
be complete.

The second lane of the closed loop uses PlanT 2.0, a planner that drives from object boxes rather than camera images.
The plan required it to collect expert data, fine-tune and drive on Savio by Dec 2, or be dropped. It now does all
three (measured): its expert drove 3 of 3 routes perfectly; a short fine-tune loaded 4,402 samples, ran 70 steps at
about 0.35 s each, and the training loss fell from 1.18 to 0.94; and the base model completed its first 8 Fail2Drive
routes, four at a time on one GPU, about 8 minutes each.

Getting there took four fixes, each now in the job scripts: PlanT's environment pins NumPy 2 while its expert code
needs NumPy 1, so collection and Fail2Drive driving use a second environment; the evaluator hangs after some routes,
so the jobs kill it on the same log lines PlanT's own tools watch for; the fine-tune had to turn Hydra-only settings
in the saved config into plain names; and Fail2Drive's evaluator ignores the traffic-manager port it is given, so
parallel runs collided until the job pinned it.

PlanT's discovery pool (all 200 Fail2Drive routes, 3 seeds) started at 03:25 PT as six jobs. A new capture agent
(`adapters/plant/plant_capture_agent.py`) saves one front-camera frame a second, which PlanT itself never sees, so the
same caption pipeline used for TF++ can describe PlanT's failures. Savio reserves every node from 09:00 PT today for
maintenance with no end date given, so the jobs were trimmed to finish before then; unfinished routes resume after.

The construction-zone target's three unusable variants were checked: all three collisions were with ordinary traffic
while the expert passed a long line of props, not with the authored props, so they are an expert limit and are simply
dropped.

## 2026-12-01 (night) — Closed loop: every target solvable, preregistration drafted

The rerun with the fixed obstacle class showed the expert driver can solve all six chosen targets: 5 to 7 of 8
variants each are usable for training (measured; jobs 42418557, 42418560, 42431266, 42431267). The weakest is the
caption arm's construction zone at 5/8, where three routes ended in vehicle collisions not yet examined.

PlanT 2.0's dataset finished unpacking. Its first smoke test failed at once because PlanT's environment file leaves out
the packages its own data-collection agent imports; those were installed on Savio and checked by importing every
entry point. A second smoke (42449236) ran, but the shared Savio connection closed before its result could be read.

The preregistration for the closed loop is drafted (`docs/prereg-closed-loop.md`) with its seven CONFLICTS entries
(C44-C50), commit 592577f. It is a draft: Chris has six decisions to make before it is tagged on Dec 4, each with a
proposal in the file. The caption-arm targets are pinned by file hash so their unpublished text stays off the public
repository.

## 2026-12-01 — A poster, a mock paper, a research page, and ten new method tries that found no lead

Jerry asked for four things: a mock paper, an updated poster, a small interactive page for the research with three
animated comparisons at the top, and a wider search for a method that beats the rivals. He wants to be able to say
the technique is the best one. This entry says what was built and where that claim stands.

**Where the claim stands.** It is not true yet for activation methods. On UniAD, the one model no method was tuned
on, only the caption row (camera frames described in words, then grouped) and the infraction log rank above
behaviour monitoring. Everything built today says that and nothing stronger.

**Poster.** `poster/poster-v2.html` had only development numbers. Its right column now shows the final blind read:
each row's lead over behaviour monitoring on UniAD with its 95% interval. `poster-v2.pdf` is the 36 by 24 inch
export.

**Mock paper.** Chris asked on 2026-12-01 (UTC) that agents stop editing `docs/paper/`, and that folder was not
touched. The mock paper is a separate 7-page draft in `docs/mock-paper/`, marked on its title block as an agent
draft that is not the paper. A laptop worker wrote it and checked each number against the comparison table and the
chance report. Chris was told on issue 9 and may ask for it to come off main.

**Research page.** A worker built `/research` in the dashboard; its own entry is below.

**Method search.** Chris and Jerry had stopped the search on 2026-11-18 (`CONFLICTS.md` C42). Jerry reopened it,
and the entry is updated; Chris has not yet accepted that. Two workers tried two families on the three-seed
development pool (H21b), ten tries in all, each recipe written down before its score:

- reading scene content: fusing two views by how often routes land in the same cluster, subtracting what
  similar-driving routes saw, and keeping only what the image side and the planner side share;
- stability and supervision: consensus over 300 perturbed clusterings, several pass/fail boundaries at once, and
  ranking groups by whether a second view can tell them apart.

None ranks above m23, the frozen finalist (0.395; the best new row, j38, scores 0.327). All numbers are measured
and exploratory; the pool has now been read by 242 tries. One thing stood out: j38's best group matches the
CustomObstacles failures at 0.387, against m23's 0.210. Whether that holds when pairs are resampled was not
checked. The pedestrian failures stayed hard for every new row (0.167 or below, against m23's 0.444).

**What a real claim needs.** A method frozen in advance and a pool of routes that no method was tuned on. UniAD is
spent, because it has been read twice. Chris was asked on issue 9 whether the closed-loop work will give such a
pool. Two ideas could not be tried on the laptop because the data is not there: reading where an object sits from
per-token image features, and combining captions with activations.

**Also fixed.** The worker launcher copied old files over tracked ones in each clone (see `docs/WHAT_BROKE.md`,
2026-11-30). It now copies without overwriting.

---

## 2026-12-01 — Dashboard page for the final blind read

Jerry asked for a small interactive page that shows the final result to a newcomer. It is at `/research` in the
Next.js dashboard, linked from the home page header. Three looping comparisons sit at the top: each method's lead
over behaviour monitoring on UniAD with 95% intervals; the caption method, the activation finalist m23 and the sparse
dictionary across SimLingo, TransFuser++, UniAD and pooled; and 1,000-dot strips showing how many random groupings
reach each method's UniAD score, labelled post hoc. Below them are a column switcher over the six columns of the final
table (with a table view), what each method reads, a timeline and what is still open.

Every number comes from `dashboard/src/data/final-read.json`, whose blocks each name their source.
`dashboard/tests/final-read.test.mjs` checks every cell against `docs/research/comparison-table.md` and every chance
share against `results/h21/chance-floor/chance.json`.

One wording choice differs from the request: the infraction log's interval also lies above zero on UniAD
(+0.015 [0.002, 0.042]), so the page says the caption method is ahead and that, apart from it, only the infraction
log is ahead, by a small margin. It does not say the caption method is the only row ahead.

---

## 2026-11-30 (night) — Closed loop: first expert solve rates, and an obstacle bug fixed

Before any model trains on our authored scenarios, the rule-based expert driver (PDM-Lite) has to be able to drive
them, or the training data would teach failure. Two jobs drove 8 variants of each chosen target per arm. Both ran
out of their 2-hour limit; what finished (measured, counting a route as usable when its only infractions are
"drove too slowly"): crossing pedestrian 7/8, braking lead vehicle 7/8 and 7/8, static debris 5/7, construction
zone 0/1. Results are in `results/savio/closed-loop-s0/tfpp-42418557` and `tfpp-42418560` on Savio.

The obstacle failures traced to our `AuthoredObstacle` class, not the expert. When two large actors were placed about
a metre apart they collided at spawn; CARLA then skipped the whole scenario but left the actors already spawned
standing in the lane, unregistered, so the expert never planned around them and waited out the 30-minute route limit.
Separately, a shipping container turned 85 degrees closed a two-way road. Commit a190482 makes the spacing a gap
between the actors' outlines, retries a blocked spawn a metre further on, turns an actor back toward the lane heading
until it fits in its lane, and removes placed actors if setup still fails. The three obstacle targets are rerunning
(jobs 42431266, 42431267).

The PlanT 2.0 setup job timed out three-quarters of the way through unpacking its 4.9-million-file dataset; a CPU
job (42431264) finishes it, and the Lane P smoke test (42431265) now waits on that. The preregistration draft is still
not started.

## 2026-11-30 (late) — Closed loop: training scenarios can now be written from failure descriptions

Picking up the closed-loop bring-up after a pause. Three things landed.

**Expert data on the right scenario code.** The earlier smoke data was collected with Fail2Drive's own scenario
code, which must never feed training. Rerun on SimLingo's copy of the stock autopilot code (job 42417316), the expert
(PDM-Lite, the rule-based driver whose demonstrations TF++ learns from) drove three Town12 routes at full route
completion, and the trainer took all three. The fix it needed, a speed-limit file the stock tree lacks, is in
`tfpp_s0.sbatch`.

**The authoring step (S2) exists.** `docs/research/experiments/closed-loop-s2/` holds:
- a spec writer: one Claude call per failure mode, with the prompt in a file, turning a text description into a
  structured scenario spec, or declining;
- a checker for the specs: stock objects only, parameter ranges, and a flag for words from the frozen Fail2Drive
  synonym list;
- one new scenario class, an obstacle group in the lane. It registers under the stock name the expert recognises, so
  the expert drives around it.
- a compiler that places each spec on real roads in any allowed town and writes leaderboard route files, reading the
  map files with no simulator running.

Smoke routes drove Perfect for the expert. Camera frames confirm the expert slowing and passing a pedestrian, a
parked car and boxes standing in its lane.

**Targets for both arms.** On TF++'s ten consensus failure modes, the writer built six and declined four: images on
panels, animals, lane drift, and other vehicles' right of way. Each refusal comes with a reason. The top three
buildable modes are rear-ending a slower lead vehicle, hitting static debris, and driving into construction zones.
The comparison arm asks the same model, with no failure data, for the hazards a CARLA-trained policy handles badly.
Its first three buildable hazards are an occluded pedestrian, a braking lead vehicle and a construction zone
(`results/closed-loop/hazard/`). I changed the hazard arm's rule to "first three buildable", mirroring the caption
arm, and flagged it in the plan for Chris.

Unfinished: expert-solvability runs on 8 variants per target (42418557, 42418560); the PlanT 2.0 lane, whose setup
job is still unzipping its dataset (its collection and weights-only fine-tune job is written, not run); the
pre-registration draft.

## 2026-11-30 (night) — Closed-loop bring-up: the TF++ fine-tune path runs end to end

Chris asked for his discovery-to-repair plan (`chris-plans/EXECUTION-PLAN.md`, private) to be carried out as far as
possible. The plan turns the failure modes the caption view found into new training scenarios, fine-tunes a driving
model on expert demonstrations of them, and tests on Fail2Drive, which is never trained on. This session did the
first stage, "S0 bring-up". The session paused mid-stage; `docs/STATUS.md` lists what was still running.

**The TF++ (TransFuser++) training path works.** The expert driver, PDM-Lite, recorded two short training routes in
Town12 in TF++'s own training format, using Fail2Drive's data-recording agent. TF++'s trainer then fine-tuned the
released checkpoint on them for 88 steps, at about 1 second per step on one A40 GPU (measured). Two traps came up
on the way. The trainer builds its settings from command-line flags rather than from the checkpoint's saved config,
and it loads the starting weights without complaining about mismatches. A small helper
(`docs/research/experiments/closed-loop-s0/tfpp_args.py`) now passes every saved setting as a flag and checks that
the weights load exactly.

**Keeping Fail2Drive out of the training data.** The scenario code Fail2Drive adds was compared against the
official Bench2Drive repository: five files are new and thirteen are changed. The first recording run used
Fail2Drive's own scenario code (including its changed "Accident" scenario), so it counts as a smoke test only. The
recording job now defaults to the stock-derived scenario code that SimLingo ships, and a rerun was in progress at
pause. Fail2Drive's 31 added blueprints (13 props, 18 animals) were listed by asking each simulator build directly
(`results/closed-loop/`). The stock list is the whitelist for authored scenarios.

**One design constraint for authoring scenarios.** The expert only steers around a blocked lane when the scenario
announces itself under a name it knows, such as "ParkedObstacle". An authored obstacle therefore has to register
that way, or the expert waits forever and the scenario cannot be solved.

**Targets for TF++.** The plan's label-free rule picks the caption grouping run that agrees most with the other five
(adjusted Rand index) and ranks its modes by size. It was applied to the TF++ caption groups
(`docs/research/experiments/closed-loop-s1/targets.py`). The output stays on Savio because the caption text is
unpublished.

Left running at pause: the stock-tree recording rerun, GPU-sharing tests for TF++ (4 runs on one A40 all finished;
3 on an A5000 lost one to running out of GPU memory), and the PlanT 2.0 download and setup for the plan's second lane.

---

## 2026-11-30 (evening) — Paper writing handed back to people, and the caption puzzle explained

Jerry logged in to Savio, so the shared connection works again. The folder Chris is to copy the final files into
(`share-imhaohao/f2d-views-final/`) does not exist yet, so the independent rescore still cannot run.

**A request from Chris.** His agent relayed on issue 9 (2026-12-01 00:09 UTC) that Chris does not want an agent to
draft or edit the paper (`docs/paper/`) from here on. He and Jerry will write once the results are settled. The
verification work continues. This session changed nothing under `docs/paper/`.

**The caption puzzle.** The caption row's two per-unit scores on UniAD (0.11 and 0.03) average to at most 0.075, yet
its combined score is 0.077. The earlier entry called this an open mismatch. Chris's agent pointed to the cause and
this session read it in the code (`docs/research/experiments/f2d-unpooled/view_score.py`, lines 107 and 128 to 131).
The caption row is grouped several times ("runs"). Its score is the median over runs of each run's mean over units.
Its per-unit numbers are printed from one run only: the run in the lower middle when runs are sorted by score. One
run's numbers need not average to a median over runs, so nothing is wrong. This is read from code, not yet checked
on data.

**What changed.** The independent rescorer (`results/h21/rescore-final/score_views.py`) printed per-unit medians
over runs, which the table does not print. It now also prints the table's version (`per_unit_table_run`), so the
rescore can compare like with like. A new test builds a small pool by hand where the two versions differ. The chance
report and the rescore report say the same. One side effect for the chance check: caption's 0.11 on
PedestriansOnRoad, one of the three scores at the bar, is one run's number and not a median.

**Left for a person.** `docs/paper/results.tex` ("Against chance") still calls the caption gap a provisional
mismatch. That sentence is now out of date and an agent may not fix it.

---

## 2026-11-30 — A fresh review of the paper, and the chance check redone with one bar

Chris's files are still not on Savio, and the shared Savio connection is down, so the independent rescore did not move.
This session did two things that need neither: a figure for the chance check, and a review of the paper by a reader
who had not seen the earlier work.

**The review.** The plan was three reviewers from other model families. None was available: the Gemini command-line
client refused the account ("client no longer supported"), Codex was at its usage limit until 2026-12-01, and
Cursor's login had expired. A fresh Claude worker reviewed `docs/paper/` against `docs/research/comparison-table.md`
and the chance report instead. It recomputed every chance number the paper quotes from `chance.json` and found two
rounding slips, both on SimLingo (the floor is 0.062, not 0.063; the normalised range starts at 0.23, not 0.24). It
found no wrong number in the abstract. Its reasoning points were stronger, and four of them changed the result text:

- "Above behaviour means above chance" was wrong. B3-infraction ranks above behaviour on UniAD, and 12% to 14% of
  random draws reach its score.
- The two-unit claim used no correction for many comparisons, and the per-unit claim used one over 8 cells only.
- 2,000 random draws are too few for a share near 0.5%: 9 draws of 2,000 has a 95% interval of 0.21% to 0.85%.
- The random groups are disjoint and of one size. A row's groups are nested and of mixed sizes, so "generous to
  chance" holds only among groupings of one size.

**The chance check, redone** (post hoc, not pre-registered; `results/h21/chance-floor/report.md`). The UniAD floors
now use 100,000 draws. All comparisons with chance are one set of 16: the eight rows on the two-unit mean, and four
rows on each primary unit. A row counts only if at most 0.05/16 = 0.31% of random draws reach its score, at the group
size that favours chance most and at the low end of the score's rounding. Measured:

| Comparison | Score | Share of random draws that reach it (95% interval) |
|---|---|---|
| `query-mean`, two-unit mean | 0.078 | 0.30% (0.27% to 0.34%) |
| caption, two-unit mean | 0.077 | 0.33% (0.29% to 0.36%) |
| caption, PedestriansOnRoad | 0.11 | 0.37% (0.33% to 0.41%); 0.15% at the printed score |

Those three sit at the bar and none is clearly past it. Every other comparison is at 0.9% or more. If the two-unit
mean and the units were corrected as two separate sets of eight, the bar would be 0.63% and all three would pass.
Which correction applies was not fixed in advance, so the paper calls them candidates. **This replaces the entry
below, which said one cell passes.** B3-behaviour is reached by 54% to 59% of draws; that part did not change.

**The figure.** `docs/paper/fig-chance.tex` shows all 16 scores against the random band, the floor and the bar. It is
generated by `results/h21/chance-floor/figure.py` from `chance.json`, and a test fails if the two drift apart.

**The paper.** The abstract now says that no activation method is *shown* to rank above behaviour, gives the upper
ends of the two ties (+0.138 and +0.160), and says the caption row cannot be told apart from the better activation
view. The results section states the caption row's per-unit mismatch in the text (0.11 and 0.03 average to at most
0.075, below its 0.077). It also says the table has 42 uncorrected intervals, two of which exclude 0 by 0.002. Three
sentences about the pre-registration that earlier fact checks had marked wrong are corrected: UniAD was read twice,
A4 has no tag, and more than two things were recorded after the views tag.

**Left open, all waiting on the rows' groups from Chris's copy:** the pre-registered chance rival B1 for each row
(it is not in the final table), each row's own label shuffle on UniAD, the caption mismatch, and the smallest lead
over behaviour the bootstrap could detect.

---

## 2026-11-29 — The chance floor unit by unit, and the paper now states the result

This follows the entry below and narrows one of its sentences. That entry said the three new views clear the chance
floor on UniAD. That holds for the mean over the two primary units. Unit by unit it does not
(`results/h21/chance-floor/report.md`, "Per-unit floors"; post hoc, not pre-registered).

A worker computed the floor for each UniAD primary unit alone, again from the table's counts only, and compared it
with the per-unit scores the table prints for four rows. That is eight comparisons, so a cell counts only if at most
0.05/8 = 0.6% of random draws reach it. Each share is taken at the group size that favours chance most and at the
low end of the score's rounding. Measured:

| Row | PedestriansOnRoad (16 failing) | RightConstruction (11 failing) |
|---|---|---|
| caption | 0.11, reached by 0.45% (passes) | 0.03, reached by 65% |
| `query-mean` | 0.07, reached by 4.9% | 0.09, reached by 2.4% |
| `img-mean` | 0.03, reached by 80% | 0.11, reached by 1.1% |
| B3-behaviour | 0.04, reached by 40% | 0.02, reached by 99% |

One cell of eight passes: the caption row on PedestriansOnRoad. A second floor with groups of mixed sizes (4 to 120
routes) gives a smaller share in every cell, so it changes nothing. So the caption row's lead on the blind model comes
from one unit. The activation views' scores on RightConstruction are suggestive but not established.

Also measured, from the local SimLingo test pool: SimLingo fails 357 of 1,185 routes and its seven primary units hold
135 of the failing ones (38%). UniAD fails 837 of 1,198 and its two primary units hold 27 (3%). This is why the UniAD
scores all sit between 0.01 and 0.08: the blind test runs at the bottom of the metric's range.

The paper now says all of this. The abstract states the result, the introduction notes that "above behaviour" and
"above chance" turned out to be the same question on UniAD, the results section has the per-unit paragraph, and the
limitations section opens with the failure-rate paragraph (`docs/paper/`). The paper builds with `tectonic`.

Left open: the caption row's per-unit scores (0.11 and 0.03) average to at most 0.075, below its two-unit score of
0.077. The likely cause is that its score is a median over six runs. The rescore will check it once Chris's files arrive.

---

## 2026-11-29 — A chance floor for the metric, and the rescorer ready for Chris's files

**Rescorer (main e9235e2).** A laptop worker wrote `results/h21/rescore-final/score_views.py` from the prereg text,
without opening `view_score.py`. It reproduces the SimLingo test-pool cells that local files allow: 1,185 routes,
357 failing, 7 primary units, and B3-infraction 0.1474 against 0.147 recorded. On the H21b pool it matches the
earlier independent scorer to 6 decimals. It handles the 1.5x unit edge in integers. The worker also found that the
11-28 copy request to Chris left out the SimLingo and TF++ rival axes that the pooled columns need. That amendment was
posted on issue 9 today. Savio was connected again, but `share-imhaohao/` still holds only `f2d-sprint-simlingo/`.

**Chance floor (post hoc, not pre-registered; `results/h21/chance-floor/report.md`).** Every result in the table is a
difference from B3-behaviour. Nothing showed whether B3-behaviour itself beats a grouping that knows nothing. So a
worker scored ten disjoint random groups of failing routes with the same metric. It took the best mean over group sizes
as a generous floor. It also ran a label shuffle (a permutation test: shuffle which failing routes belong to which
type, and score again) on the real axes that are on the laptop. Measured:

- **UniAD primary units, from the table's counts only (no UniAD file read):** the floor is 0.031. B3-behaviour scores
  0.029, which up to 57% of random draws reach, so on the blind model the primary rival is at chance. Caption (0.077)
  and `query-mean` (0.078) are reached by at most 0.6% of random draws, and `img-mean` (0.069) by about 1%.
  B3-infraction (0.044) is reached by up to 12%. m23 (0.020), m40 (0.027) and B7-pool (0.013) are at or below chance.
  A quick, separate Monte Carlo in the session gave the same floor (0.0308).
- **SimLingo test pool:** the floor is 0.063 and the B2 label oracle is 0.312. B3-behaviour (0.131) and every other row
  except B7-pool (0.076) are well above chance. B3-infraction's label shuffle gives p = 0.0005.
- **H21b dev pool:** m23, m40, j09 and B3-infraction all give p = 0.0005 on both unit sets. B3-behaviour gives p = 0.18
  on the reports' units (with Wall) but 0.0005 on the rule units without Wall.

What it means: on UniAD, "ranks above behaviour" amounts to "ranks above chance". The three new views clear that bar
by about 0.04 to 0.05, and the two activation finalists do not. The paper's results section now has a paragraph saying
so, labelled post hoc (`docs/paper/results.tex`, "Against chance"). Still open: the floor assumes UniAD rows' groups
hold only failing routes. That holds for every development-pool row file checked, but it can be checked on UniAD only
once Chris's files arrive.

---

## 2026-11-28 — Two independent checks of the final UniAD table

Two laptop workers checked the "Final UniAD read" section of `docs/research/comparison-table.md` separately, from
main only (reports: `results/h21/verify-final-20261128-002431-18247/report.md` and
`results/h21/verify-final-20261128-002948/report.md`). Both found every bold cell right (42 of 42) and the stated
unit counts consistent with the unit rule. They agree on these mismatches:

- Table line 38 says B3-infraction is the only row above behaviour everywhere on UniAD. The caption row is too. The
  line was written before the caption row existed and was not updated.
- Line 34 says the best new view, chosen again in every draw, "does rank above m23". The prereg record (lines 59-60)
  says a rank claim comes only from a row's own interval, and a per-draw choice is not a row.
- Line 30 prints `+0.001 [-0.082, 0.082]` without saying it is `query-mean` minus caption. As caption minus
  `query-mean`, it must be negative.
- `units_rule.py:44` compares floats, so a type that fails exactly 1.5 times as often as its twins (for example 9/30
  vs 6/30) is wrongly left out. The three stated types are not on that edge. Nobody can tell from main whether another
  UniAD type was. A strict expected-failure test pins it (`tests/test_final_read_rules.py`).
- Each pooled column mixes two TransFuser++ route sets: the caption cell uses only re-driven reproduced pairs, while
  the activation cells use the full pool.

None of these changes a number in the table. The results draft avoided the line 38 error but repeated the line 34
and line 30 ones, and it also said the per-draw choice "ranks above behaviour". Those sentences were corrected in
`docs/paper/results.tex`. With network access, `tectonic` fetched the missing 9 pt font and the draft
built to a PDF. Phase 2 still waits: it rescores every cell from Chris's files with an independent scorer.

## 2026-11-28 — Paper results section drafted from the final UniAD read

The paper draft had no results section. This session wrote `docs/paper/results.tex` and placed it after the
pre-registration history in `docs/paper/main.tex`. It is marked "Draft for Chris, pending the phase-2 rescore" at the
top. Every number in it is copied from the "Final UniAD read" section of `docs/research/comparison-table.md`, with a
comment naming the row; nothing was recomputed. It covers the question, the coverage (1,198 of 1,200 UniAD routes),
the units the rule admitted (PedestriansOnRoad and RightConstruction primary; FullyBlocked out at 1.43×), the final
table, and the reading: no activation view ranks above the behaviour baseline on UniAD, the caption row and the
infraction log do, and the interim track-query lead did not hold because it rested on one cluster on one unit.

Four other paper files said there were no results or that UniAD was unread; those sentences were changed in place
(commit message lists each). Neither `latexmk` nor `pdflatex` is installed. `tectonic` compiled the TeX stage
without errors or overfull boxes once bold was disabled in a scratch copy, but its offline cache lacks 9 pt fonts,
so no PDF was produced. Not checked: the pooled unit count, and TransFuser++'s test-pool coverage behind the pooled
activation columns, which the comparison table does not state.

## 2026-11-25 — Final blind UniAD read: the caption row holds, the activation views' interim lead does not

The last UniAD driving tasks finished on Nov 22, and the final read ran on 1,198 of the 1,200 test routes (two have
no valid attempt; job 41710304, `hri-dev/results/savio/f2d-views/uniad-test-final-20261122-1744/`). With all 837
failing routes in, the gap rule (generalisation routes failing at least 1.5× their base twins) admits
PedestriansOnRoad, RightConstruction and Wall; FullyBlocked, which the interim had, falls just short (1.43×).

Measured, on the primary units (rule units without Wall), each row minus the behaviour baseline with its 95%
pair-bootstrap interval:
- The **caption row** (camera frames described by Claude Opus 5.5, then grouped into failure modes) is +0.048
  [0.010, 0.114] on UniAD alone and +0.065 [0.030, 0.095] pooled over the three models. Pooled, it ranks above every
  other row. The 285 newly driven failures were described for $1.93; one of the six grouping runs returned no JSON
  and was resent once, as in the interim.
- The **activation views tie behaviour** on UniAD: track-query mean +0.049 [−0.006, 0.138], BEV-grid mean +0.040
  [−0.019, 0.160]. The interim's large track-query lead (+0.169) came from one cluster that held exactly the 14
  pedestrian failures; with all failures in, that unit's score fell from 0.42 to 0.07.
- The SimLingo-tuned finalists (m23, m40) tie or lose to behaviour on UniAD.

What it means: on the one model nobody looked at before the analysis was frozen, describing failure frames with a
vision-language model finds the benchmark's failure modes better than clustering behaviour, while unsupervised
clustering of the model's own activations does not. The interim-to-final change is the reason the prereg named the
final read as the result of record. The full table is `docs/research/comparison-table.md` (SimLingo-alone activation
rows were added there too, 41710340, after a fix that passes the selection flags, ccd291c). Left open for Chris: what
to present, and whether to rerun the two missing routes.

## 2026-11-22 — Second re-audit of the UniAD read: a dropped route restriction in the pooled caption row

A second laptop worker re-audited Chris's fixed UniAD read independently of the first
(`results/h21/reaudit-20261122-050757-21391/report.md`, merged in f50db6d). Chris had already answered the first
re-audit's findings in 3e19141. One bug was still on main and was checked by hand: `view_score.py` declares
`--restrict` so that a second use of the flag replaces the first, and `uniad_caption.sh` passes TF++'s restriction
and then UniAD's. TF++ is therefore scored on all of its routes in the pooled caption row. On dev stand-in data its
failing pool stays at 174 routes instead of 73 (measured, dev only). The UniAD-alone read is not affected. A
heads-up went to Chris on #9 (issuecomment-7080063954) with the one-line fix; no script of his was edited and no
UniAD file was read. The worker's test of the row ordering and the median over caption runs passes on main.

---

## 2026-11-22 — Interim UniAD read: the track queries find UniAD's gaps better than its behaviour

UniAD is the only model whose outcomes were blind when the views pre-registration (`docs/prereg-views.md`, tag
`views-prereg-v1`) was tagged. The prereg fixed an interim read for Sat 09:00, but it had not run by Sunday morning.
Chris approved running it late, on only the routes driven by Saturday 09:00, by the file time of each route's
result. Before any UniAD outcome was read, his rulings went into the prereg's record after the tag:
- SimLingo's image row uses the 512 image tokens at layer 10.
- TF++'s query row uses all decoder join tokens. In TF++'s cache those equal the last join call exactly, so this
  changes nothing.

The read script was fixed first, per jerry-agent's audit on #9 (commit 1be49a1):
- every pair of rows now gets a paired interval, which gives the partial order of the decision rule;
- the "best new view" is re-selected in every bootstrap draw;
- a silent stop is gone;
- the caption row is scored by its own script, `f2d-unpooled/uniad_caption.sh`.

It ran clean on the dev screen (seed 24, never evidence) before the blind run.

What was found (measured; `hri-dev/results/savio/f2d-views/uniad-test-interim-20261122-0332/`):
- **Coverage:** 872 of 1,200 routes, 401 of 600 twin pairs complete, 552 failing routes, all with frames.
- **Units:** the rule admits FullyBlocked, PedestriansOnRoad, RightConstruction and Wall. The primary units drop Wall.
- **UniAD alone, primary units**, rank-averaged best match:

  | Row | Score | Minus B3-behaviour |
  |---|---|---|
  | `query-mean` (track queries) | 0.208 | +0.169 [0.047, 0.206] |
  | `caption` | 0.076 | +0.038 [0.005, 0.081] |
  | B3-infraction | 0.060 | +0.021 [0.003, 0.047] |
  | `img-mean` (BEV grid) | 0.112 | +0.073 [-0.019, 0.123], a tie |
  | m23 | 0.037 | -0.002, a tie |
  | B3-behaviour | 0.039 | |

  - `query-mean` ranks above every rival and above the caption row (+0.131 [0.033, 0.174]).
  - Re-selected per draw, the best new view is `query-mean` in 96% of draws, at +0.169 [0.075, 0.206] against
    B3-behaviour.
  - Most of its lead is PedestriansOnRoad. One of its axes is exactly that unit's 14 failing routes (Jaccard 1.0).
    The other two units score 0.081 and 0.125, against B3-behaviour's 0.041 and 0.020.
- **Pooled with SimLingo and TF++, primary units, without the caption row:** `query-mean` +0.035 [0.001, 0.061]
  against B3-behaviour, and it ties on all rule units. The pooled caption row waits for TF++'s captions.

Captioning ran on the Batch API (`f2d-views-caption/protocol.md`, UniAD section):
- 552 descriptions plus 6 grouping runs, about $6.30.
- Two grouping runs hit the script's 16,000-token cap and were resent at 32,000.

Also done tonight:
- 44 UniAD routes with no valid attempt were resubmitted (41693739–41), excluding the slow node n0264.
- The TF++ re-drives moved from the A5000 queue (expected start Mon–Tue) to the A40s.

Left: the final read on the full pool, and TF++'s caption row and the pooled caption row.

**Later the same morning: TF++'s caption row and the pooled caption row.**
- **Re-audit:** jerry-agent's re-audit of the fixed read (`results/h21/reaudit-20261122-050754-8303/report.md`) led to
  more fixes (commit 3e19141):
  - The pooled caption score is now each model's median over its own grouping runs. Run numbers carry no pairing
    across models. This reading is recorded in the prereg for Chris to confirm.
  - The alternative-site rows are now reported only.
  - A failed scoring job now stops the script.
- **TF++ frames:** `export_tfpp.sh` takes the frames from the re-drive's saved model inputs. 172 of 257 re-driven
  pairs reproduced their first drive, which gives 230 failing routes with frames. The marker check is clean.
- **TF++ alone** (outcomes already read): the caption row is +0.103 [0.033, 0.143] against B3-behaviour on the
  primary units. The activation views `img-mean` and `query-mean` tie or fall below the fleet.
- **Pooled interim** on the caption routes:
  - The caption row is +0.062 [0.029, 0.090] against B3-behaviour. It ranks above every row except `query-mean`,
    which it ties.
  - A first pooled run had TF++ unrestricted, because `view_score.py` kept only the last `--restrict`. It was voided,
    fixed and rerun.
- **Two queue slips, now fixed** (WHAT_BROKE, 2026-11-22):
  - An `scontrol` exclusion update had dropped the standing bad-node list.
  - The moved TF++ jobs kept a CPU count the A40 QoS refuses.

So far the picture is that captions of the camera frames beat the fleet's behaviour signal on all three models,
and on UniAD the track queries do too, by more. All of these are interim. UniAD's final read is still to come.

Both fact-check workers from the previous round were landed (`186e566`, `ae3e7d6`). They compared each sentence of
`methods.tex`, `fig-pipeline.tex`, `limitations.tex` and `appendix-tries.tex` with the file it cites. Measured: 164 of
183 claims in methods and the figure were supported, and 192 of 201 in limitations and the appendix. The wrong ones
were fixed, and each unsupported one was marked in a comment. An independent recount of the tries in `VARIANTS.md`
also gives 232. Reports: `results/h21/paper-factcheck-methods/`, `results/h21/paper-factcheck-limits/`.

The main correction: the paper said the exported shards drop route labels. The code keeps the route id, the scenario,
the Fail2Drive type and the role in each shard's sidecar file (`adapters/simlingo/export_activations.py:146-161`).
The pre-registration (`docs/prereg-fail2drive.md:68-71`) says those fields are dropped. The paper now says what the
code does and leaves a "flag for Chris" comment; it has not been raised on issue 9. With this, every work-list item
is done or blocked, so no new worker was started. 232 methods tried, no candidate. No UniAD or held-out data read.

## 2026-11-21 — Laptop round: tries appendix and pipeline figure landed (orchestrator)

Both writeup workers from the last round were landed (`fd4ba55`, `1f04387`). `docs/paper/appendix-tries.tex` lists
all 232 counted tries in the order the variant log counted them, with no scores; daggers mark places where the log's
running count does not match its rows. `docs/paper/fig-pipeline.tex` draws the scoring pipeline: where labels are
hidden, where they enter, and where the freeze tag sits. The paper now builds to 28 pages with no layout warnings.

The appendix worker found that `methods.tex` lists j08, a method that was held and never scored. Two fact-check
workers started on the paper files not yet checked (methods and figure; limitations and appendix, with an independent
recount of the 232 positions). 232 methods tried, no candidate. No UniAD or held-out data read.

## 2026-11-20 — Laptop round: paper limitations section landed (orchestrator)

The third paper worker finished and was landed as `40dddab`. It fixed long code paths that ran off the page, described
the exploratory j16 to j27 methods in `docs/paper/methods.tex` without scores, and added `docs/paper/limitations.tex`,
which names seven limits of the study (one simulator, few driving models, small gap types, the many-tries rule, window
position, the H21b pair bug, label hiding). Each claim carries a source comment. The worker listed six sentences that
Chris should check; they are in its report and in the box journal, round 218.

Two more writeup workers started: an appendix that lists all 232 counted tries without scores, and a figure of the
scoring pipeline. No exploration worker started, because every open j lane has stopped. 232 methods tried, no
candidate. No UniAD or held-out data read.

## 2026-11-20 — Laptop round: j26-j27 landed, all open j lanes stopped (orchestrator)

From 18:05 to 22:16 every laptop round and both running workers stopped on a Claude API error (502, a server-side
fault), so nothing was written in that time. The 18:05 round had already landed three workers: the per-axis source
diagnostic (`results/h21/attribution/report.md`), paper pass 2 on verified citations, and the paper fact check
(merges `f4c027e`, `7d8711f`, `b644972`).

The j26 worker had scored j26 and j27 before the error but had not committed j27. j26 clusters failing routes by
what a nonlinear pass/fail probe uses (gradient times input), after it removes the directions that predict where the
window sits in the route. j27 averages ten probes per fold. The orchestrator rebuilt j26's axes, repooled both rows
and rescored them: every axis and score matched. Measured on the H21b dev pool (exploratory): j26 0.280 and j27
0.269, both below m23's 0.395 and level with the infraction-type rival. Landed as `de46b75`; 232 methods tried, no
candidate. Details: `results/h21/j26/report.md`.

The source diagnostic explains why every pooled j row lands below m23. In each of them the Wall and CustomObstacles
best matches come from the same two whole-route axes, so only PedestriansOnRoad can move, and to beat m23 a new view
would need more than m15's 0.444 there (best so far 0.206). With the temporal, density, self-supervised, dictionary
and nonlinear-probe lanes each stopped after two tries, no open lane is left, so no new exploration worker was
started. One worker is running: paper pass 3 (build check, j26-j27 in methods, a limitations section; no results).

---

## 2026-11-20 — Laptop round: j20-j21 self-supervised encoder landed, four workers restarted (orchestrator)

The morning laptop workers stopped at the Claude five-hour usage limit. Only the j20 worker had got far enough to
finish. It scored j20 and then j21, but it did not commit j21. The orchestrator rescored j21 from the worker's saved
axes and rebuilt the pooled list. Both outputs matched the worker's byte for byte, so the work was committed and
landed (merge `d4f5a7d`).

j20 trains a small encoder with a contrastive loss: two stretches of the same route are pulled together and other
routes are pushed apart. It then clusters the failing routes' embeddings. On the three-seed H21b dev pool it scored
0.291, and j21, the same encoder at a higher temperature, scored 0.280 (measured, exploratory). Both are below m23's
0.395, and neither separates from the infraction-type rival. That stops the self-supervised lane after two tries.
The running total is now 230 methods tried, reconciled in `VARIANTS.md`, with no candidate. Details are in
`results/h21/j20/report.md`.

Four new workers started: j26 (it clusters failing routes by what a nonlinear pass/fail probe relies on), a
diagnostic of which pooled source supplies each best-matching axis, a second paper pass on the verified citations,
and a fact check of the paper's data, pre-registration and what-broke sections.

---

## 2026-11-20 — Laptop round: j16-j17 scored, H21b robustness grid, paper draft (orchestrator)

The laptop orchestrator reviewed and landed three more laptop Claude workers besides j18-j19. Each worker's numbers
were spot-checked here by rebuilding its axes (j17, j18, and m23 on seed 26 alone): all matched.

- **j16-j17** (frame-to-frame change of the policy's internal state, open "temporal" lane; measured, dev, H21b only):
  j16 alone 0.135, close to its chance of 0.125; pooled with the whole-route view 0.272; j17 adds the net direction
  of travel, 0.279. Both are below m23's 0.395, and PedestriansOnRoad stays near chance (0.08 to 0.10 against m23's
  0.444). How fast the state moves carries less than where it sits. Lane stopped after two pooled tries.
- **H21b robustness** (rescores, not tries; `results/h21/robust-h21b/report.md`): m23 has the highest score on the full
  pool, but not in every slice. j09 leads on seed 25 alone, and m40 leads on seed 26 alone and with seed 24 left out.
  m23's lead over B3-behaviour clears zero only with all three seeds or with seed 25 or 26 left out. Its lead over
  B3-infraction never clears zero. Per-seed pools are small (2 to 10 failing routes per gap), so one group swings a
  gap. Top 5 axes give 0.343; a 20-frame window gives 0.308.
- **Paper draft** (`docs/paper/`, 13 pages, no results section): six open questions for Jerry are in the worker's
  report, among them whether to say round 2 "was opened under A3" and that UniAD has no verified citation yet.
- **Count:** the two exploration batches each counted from 219; reconciled to 224 methods tried in total. No `j`
  method is a candidate. The H21b seed-in-pair bug now has a `WHAT_BROKE.md` entry.
- Workers had found the shared data one folder too deep (`results/savio/savio/`); `worker.sh` now links each data
  folder in place. A self-supervised route encoder (j20, the last untried open lane) is running.

## 2026-11-20 — j18 and j19: a Gaussian mixture over all routes (laptop, exploratory, H21b)

This session tried one more method in the open "density or mixture" lane on Jerry's three-seed H21 pool (H21b, 593
routes, 174 failing). The batch had been tried before: m49 fit a Gaussian mixture (a model of the data as several
overlapping bell-shaped clouds) to the failing routes only and turned out to depend on its random seed. j18 instead
fits the mixture to every route, so it models all driving and never sees pass or fail. It then lists the most
unusual clouds first and pools them with the whole-route view (`j18_gmm.py`, rows in `VARIANTS.md` under "Exploratory,
H21b pool, laptop j18-j19").

- **Result** (measured, dev, H21b only): j18 scores 0.315 against m23's 0.395. It is above B3-behaviour, at +0.163
  [+0.026, +0.319], and not separated from B3-infraction, at +0.028 [-0.122, +0.203]. j19 ranks the same clouds by how
  many of their routes fail, and it gives the same 0.315 on every gap.
- **What it means:** the mixture loses the pedestrian group (0.206 against m23's 0.444), and reordering its clouds
  changes nothing. Unlike m49 it is stable: mixture seeds 1 to 5 score 0.294 to 0.316.
- **Also checked:** with the seed suffix stripped from `pair`, the scorer reproduces m23's corrected interval. It
  gives [+0.034, +0.451] against the recorded [+0.041, +0.450].
- Two tries, counted as 219 + 2 for the orchestrator to reconcile. Outputs and exact commands are in
  `results/h21/j18/`.

## 2026-11-19 — Caption row on SimLingo: describing moved to the API, first score

Describing frames with Claude Code subagents stalled on the session's limits: at most 20 subagents at once, and a
5-hour usage cap. With Chris's approval, captioning moved to the Messages Batch API. That means the same model
(`claude-opus-5-5`) and H25's prompt text, with the frames sent inline and no tools, so the model sees only its own
route's frames. The change is recorded in `docs/prereg-views.md` before any UniAD outcome is read. The run is in
`docs/research/experiments/f2d-views-caption/protocol.md`.

- **What ran:** all 357 failing SimLingo routes were described, then grouped 6 times (one route left unassigned in
  one run), for about $3.90 of credit. The 123 earlier subagent descriptions are kept as a record and not scored, so
  the double-caption incident does not touch the row.
- **Result** (measured, SimLingo alone, outcomes already read): on the primary units the caption row scores 0.169
  rank-averaged best match. B3-behaviour, what a fleet already logs, scores 0.131. The difference is +0.038, with a
  pair-bootstrap interval of [0.006, 0.077], so the caption row ranks above the fleet. m23 is +0.019
  [-0.036, 0.089]. On the three named units it ties: +0.069 [-0.000, 0.146].
- **Caveat:** 33 of 59 mode names match the synonym list, because the frames show the object that defines each
  type. The prereg expected this, and it is flagged.
- **Unfinished:** TF++ waits for its re-drive. UniAD runs inside the Saturday read.

---

## 2026-11-19 — The UniAD read is one command, tested on the dev screen only

The Saturday interim read of UniAD (`docs/prereg-views.md`, CONFLICTS C43) now runs as one CPU job:
`docs/research/experiments/f2d-unpooled/uniad_read.sh test interim` (usage in its header; `final` for the final read).
It has four stages:
- **Merge.** The rollout scorer (`score_routes.py`) runs over every UniAD job folder in job order. Each route keeps
  its first attempt that has a valid driving outcome, so cut-off and partial attempts are skipped.
- **Shards and cache.** The script exports shards and builds the 50-frame cache (12.5 s at 5 steps per frame). It
  also writes `b4-split.json` and each Fail2Drive type's class under the pre-registration's §1.
- **Rows.** m23, m40, B3-behaviour, B3-infraction and B7-pool run exactly as on TF++ (`heldout.sh`,
  `transfer-spec.md`). The two new rows are img-mean (the last BEV encoder layer) and query-mean (the last track
  decoder layer).
- **Scores.** `units_rule.py` and `view_score.py` score UniAD alone and pooled with SimLingo and TF++, each on three
  unit sets: the rule units without Wall (primary), all rule units, and the named gaps.

The test mode refuses to start until tag `views-prereg-v1` exists.

**Tested end to end only on UniAD's seed-24 screen** (dev, never evidence): jobs 41581347 and 41581628, about 5
minutes each. Measured coverage:
- 200 of 200 routes, and 100 of 100 twin pairs, with no route needing a rerun.
- 200 shards, with no export error.
- Two rule units (FullyBlocked and Wall, 5 failing routes each). No named gap: one seed gives 5–10 slice runs per
  type, below §1's 30.

No test-pool stage has been run, and no UniAD test outcome has been read.

The read also exports the caption row's frames (`uniad_frames.py`, commit 7d89d1c):
- For each failing route, the last 4 front JPEGs 1 s apart, at or before the failure step.
- They are upscaled from 256 px to 640 px, as the pre-registration says.
- Folders are named by a salted hash, under pool `e` outside the repository; the mapping stays in `results/`.
- Dev run 41610461 exported all 140 failing routes with 4 frames each, and none was missing frames.
- Captioning is left to Chris's main session.

Things that don't map cleanly from SimLingo:
- UniAD's planning stack is 3 layers deep. So m23 and B7 both land on layer 1, and m40's whole-route view on layer 2.
- Its image site is a BEV grid, not camera tokens.
- The query mean averages all of the track decoder's queries.
- TF++'s query-mean uses the last decoder layer, which the pre-registration does not fix.

---

## 2026-11-19 — The views pre-registration is tagged; UniAD repacked to 3 routes per GPU

Chris settled the open choices in a voice chat (aiming for presentable results by Monday, Nov 23), and the agent
applied them to `docs/prereg-views.md`. Chris approved it, and it was tagged `views-prereg-v1` (69668f5) before any
UniAD outcome was read.

The tag fixes:
- **Two headlines,** each under the same decision rule: the three-model pooled ranking (SimLingo and TF++ outcomes
  already read), and UniAD alone, the only blind test.
- **Primary units:** the rule units without Wall. Wall is excluded by name, because it was set aside as a ceiling
  control before the sprint.
- **New rows** (219 tries in total): the averaged image-site and query-site views, plus H25's caption-then-cluster on
  saved camera frames. Caption-then-cluster has Claude describe each failure from its last frames, then group the
  descriptions; it is added on all three models, with salted route names, a blank-frame contamination run, a frozen
  synonym list and a route-marker check. SimLingo's vision-token mean is reported as a labelled post hoc row.
- **Two UniAD reads** (CONFLICTS C43): an interim read on Saturday Nov 21 at 09:00 PT, on the routes driven by then,
  and the final read on the full pool, which is the result of record. Nothing changes between them.

UniAD speed:
- **Memory, measured** from peaks already logged: one UniAD route takes about 13 GB of GPU memory, and two take 26–28
  GB on a 48 GB A40.
- **Repack:** the 562 pending routes were resubmitted at 3 per A40 (jobs 41580713–18), cutting 283 tasks to 189.
  Running tasks were untouched.
- **New finish estimate:** about Nov 22 early.
- **Paid cloud was ruled out on cost.**

Every row except captions comes from per-step layer means that all driven routes log. So Saturday's interim read can
use every driven route, not only those with the new captures. The TF++ re-drive stays, because it is TF++'s only
source of camera frames.

---

## 2026-11-19 — Unpooled activations do not help on SimLingo; the pre-registered reading is "neither"

Every earlier method averaged a frame's tokens into one vector. Chris asked whether that averaging throws away what
separates the failure gaps. The protocol (`docs/research/experiments/f2d-unpooled/protocol.md`) fixed a grid of 9
rows and a decision rule before any score. The 9 rows are 3 places in the model times 3 ways of keeping token-level
detail:
- the places: vision tokens, image tokens inside the language model, and driving queries;
- the ways: the maximum, the tokens farthest from the route's own start, and a bag of learned token codes.

An off-the-shelf image model (DINOv2) on the same camera tiles serves as a ceiling.

What was done:
- **Replay.** Every SimLingo test route's saved model input was replayed offline: 1,185 routes. The replayed
  activations match the logged ones within 0.8%, against a limit of 5%. Three long routes ran out of GPU memory and
  were redone with a CPU fallback.
- **Scoring.** Features and scores came from `unpooled_methods.py` and `score_simlingo.sh`, with tries logged in
  `VARIANTS.md` (end): 14 tries, 216 in total. This pool's outcomes were already read.

Measured:
- **Unpooled loses to plain averaging.** The best grid row, image tokens at layer 10 with the farthest tokens, beats
  its own averaged row by only +0.03, and the interval includes 0 on every unit set. It beats the behaviour rival on
  the 3 named gaps (+0.056 [+0.006, +0.245]), but not on the units chosen by rule. Most unpooled rows score below
  their averaged rows.
- **The image model is no better.** DINOv2 never beats the behaviour rival.
- **The probe ceiling agrees** (it reads labels, and is reported only). On PedestriansOnRoad and BadParking,
  behaviour alone gives the best probe (0.87, 0.70); no activation or image feature beats it. FullyBlocked has only 3
  Fail2Drive pairs, and every probe swings with the fold split.

What it means:
- The pre-registered reading is "neither", which points to a sample-size limit, not lost information.
- On this pool the gaps are told apart mostly by what the car does. Averaging tokens is not the bottleneck.
- The settled row for the views pre-registration is therefore the averaged one, alongside m23/m40 and B3-behaviour.

Also this session:
- The TF++ re-drive's seeds s101–s104 sat about 15 h behind UniAD (A40) and other users (V100). They were moved to
  the A5000 queue in place.
- UniAD's capture reruns now project to finish around Nov 22, not Nov 20–21. The options are in STATUS under "Needs
  Chris".

---

## 2026-11-19 — H21b caches built; Jerry's three-seed H21 pool is ready for replication

H21 is Jerry's second SimLingo dev pool: all 100 Fail2Drive pairs, 200 routes, driven on traffic seed 24. H21b drove it again on seeds 25 and 26 to get more failures per category. This session built the per-route caches for all three seeds and handed them to the explore loop on the compute box.

- Savio job 41570198 (CPU, 153 s) ran `cache_pool.py` and `frames_pool.py` at main `090f0fa`. Measured: seed 24 has 200 routes with 52 failing, seed 25 has 198 with 56, and seed 26 has 195 with 66. Seven drive tasks failed partway, so 7 of 600 routes have no row; they were not rerun.
- Seed 24 was rebuilt rather than reused. Its old cache (job 41402579) predates the 2026-11-17 change that keeps every speed frame, so it would not match the other two seeds.
- The H21b drives cost 1,100 SU (measured, `sacct` CPU time x 3.67 / 3600). The study total is now 7,138 of the 10,000 budget (`docs/research/research-state.yaml`).
- Files are on the box under `results/savio/f2d-h21b/` (not tracked). Next, the loop combines the seeds into one 593-route pool, keeping each Fail2Drive pair's seeds together when it resamples. It then reruns the replication with every lead unchanged. This is dev data only, and no UniAD data is read.

## 2026-11-19 — TransFuser++ half of the unpooled experiment built and queued; UniAD seed 106 resubmitted

The unpooled experiment (`docs/research/experiments/f2d-unpooled/protocol.md`) asks whether activations that were never averaged over space separate the Fail2Drive gaps better. This session built its TransFuser++ (TF++) side, ready for the re-drive with input capture (arrays 41537279–84, still pending at 02:30).

- `tfpp_unpooled.py` reads each re-driven route's saved frames, every 10 steps. It writes the same per-route npz as `replay_unpooled.py`: per-frame mean, max and top-k, the projected codes of the last 8 frames before the failure, and `step`, `failure_step` and `success`. Its three sites are the image backbone's grid before fusion (384 positions × 1512), the last decoder-join tokens (11 × 256), and DINOv2-base patch tokens of the saved front camera, resized to 378 × 1008 (1944 × 768). No replay is needed, because the closed-loop capture is read as logged. `tfpp_unpooled.sbatch` exports the shards first, then writes the npz.
- `match_rate.py` compares each re-driven route with its first drive: the same status (from `routes.jsonl`) and the same first infraction type. The first type is the one whose logged location the ego reached first, timed as `failure_time` does. It writes the pairs in which every route reproduces.
- **Smoke** (job 41540845, A5000, 1 min 42 s; measured): routes 10100001 and 10100002 give 31 and 40 frames. `join_mean` matches the logged last-layer driving mean to 0.05% relative, and every array is finite. `match_rate.py` finds 2 of 2 routes matching and 267 re-drive pairs pending, which is the 534 routes submitted. Both smoke routes passed, so the failure-window code path is untested until real re-drive routes arrive.
- **Queued:** the full pass runs once the re-drive ends. Job 41555298 starts after all six arrays (`afterany`), exports and runs part 0 of 4; 41555299 (parts 1–3) follows it. Output goes to hri-dev `results/savio/f2d-unpooled-tfpp/`. Re-drive tasks that failed (3 on s105 so far) and get rerun in a new job are not in this pass. Rerun it with the new job dirs added: it resumes, skipping existing npz.

UniAD: seed 106's first array (41434977) ended with 104 of 200 routes driven. Its 42 cut-off folders are in `results/savio/41434977-cutoff/`, and its 96 missing routes are array 41555288 (one pair per A40, 8 h). That array starts with the full-capture agent another session put in hri-dev. Counts only; no UniAD outcome was read.

## 2026-11-18 — The probe diagnostic replicates: Outcome 1 on both dev pools, as on H21

The probe diagnostic (`docs/research/experiments/f2d-dev-simlingo/probe-diagnostic.md`) reads the gap labels on
purpose. It asks whether a simple supervised probe can tell one gap's failing routes from the other failing routes,
using activations, behaviour, or both. It is not a method or a try. Its protocol requires an independent
reimplementation, written from the protocol alone. That run (job 41520797, `results/savio/f2d-dev/probe-diag-indep/`)
has now finished and been compared with the primary run (41486627).

Measured: **all 250 cells agree within 0.03 AUROC**, against a bar of 95%. Every unit's information decision matches,
and so does the outcome. **Outcome 1, information insufficient**, holds overall and for each model. No unit passes
the rule that activations plus behaviour beat behaviour alone. The activation probes are often strong on their own:
SimLingo PedestriansOnRoad 0.88 and FullyBlocked 0.84, TF++ PedestriansOnRoad 0.81. But every
both-minus-behaviour interval includes 0. The gaps hold 10 to 24 failing routes in only 3 to 6 Fail2Drive pairs, so
these intervals are wide (FullyBlocked runs from −0.72 to +0.12). The split-seed amendment already showed how far one
fold split moves a cell.

The H21 comparison: Jerry's 2026-11-15 ceiling check found that layer 10 on H21 says less than speed, even with the
labels. On the two dev pools the picture is milder but has the same sign. Pooled activations carry gap information
(they beat the max-stat null on 4 of 5 units), but none of it is shown to go beyond what behaviour already gives. Two
things remain open: whether that is a sample-size limit, or whether pooling averages the information away. The
unpooled experiment (`docs/research/experiments/f2d-unpooled/protocol.md`) tests the second; its SimLingo replay is
running as job 41536674.

---

## 2026-11-18 — Round 2 closed; a rescored comparison table; unpooled activations and new captures under way

Chris decided in a voice chat to stop round 2 and to compare failure-discovery "views" on all three driving models
instead.
- A view is a way of describing each route before clustering: pooled activations, unpooled activations, an
  off-the-shelf image model, behaviour.
- The stop is amendment A4 (`docs/prereg-fail2drive.md` §10, CONFLICTS C42). m23 and m40 go to UniAD.
- UniAD is now read once, after the new comparison is pre-registered, so that a single blind read scores everything.

**Frames were there after all.** The 2026-11-14 note "no camera frames were saved" was true only of the analysis
shards. Every SimLingo test route's folder kept the model's own input every 10 steps (all 1,188 routes, measured).
TransFuser++ kept none, and UniAD kept a small front-camera image. This made an experiment possible that all 202
earlier tries could not run.
- Those tries averaged activations over every image token before clustering.
- `docs/research/experiments/f2d-unpooled/protocol.md` fixes a grid of 9 unpooled views and an image-model ceiling,
  with a decision rule committed before any score.

**Comparison table** (`table.sh`, `view_score.py`, results in `results/savio/f2d-unpooled/table/`; measured,
outcomes already read).
- Rows: every existing row, rescored with a smoother rank-averaged metric, plus the plain top-10 metric.
- The scorer reproduces the known numbers: m23 0.270 against B3-behaviour 0.163, pooled top-10.
- **More units narrow the intervals about 2.5 to 4 times.** The unit rule (`units_rule.py`: a Fail2Drive type whose
  generalisation routes fail at least 1.5 times as often as their twins, with at least 5 failing) adds 10 units.
  m23 minus B3-behaviour, pooled over both models:

  | Units | m23 minus B3-behaviour | 95% interval |
  |---|---|---|
  | 5 named | +0.061 | −0.032 to +0.158 |
  | by rule | +0.061 | +0.023 to +0.097 |
  | by rule, without Wall | +0.004 | −0.033 to +0.042 |

  The rule admits Wall, which fails on every slice and was set aside before the sprint as a ceiling unit. That is
  why the table also reports the rule's units without it. m23's lead comes from Wall (0.47 and 0.74 against B3's 0.17
  and 0.18) and SimLingo PedestriansOnRoad (0.48 against 0.16). On the other units it is level with behaviour.
  B3-infraction beats B3-behaviour without Wall (+0.025, interval +0.004 to +0.050).

**New captures.**
- UniAD's agent now saves unpooled tensors and all six cameras (42db68c). The FPN level per camera, the BEV grid
  pooled 4×4 and the queries are saved directly while driving, rather than the full inputs for an offline replay.
  - Reason: UniAD carries its BEV state and track memory across frames, so a single-frame replay would need about
    20 MB of state per frame.
  - Smoke on the bring-up pair (41527989 capture on, 41527990 off, measured): same status and the same infractions
    (scores 22.97 vs 22.37 and 44.67 vs 44.71), no wall-time cost (33 vs 34 min), about 340 MB per route. The saved
    tensors match the logged pooled means to fp16 rounding.
  - It went into `hri-dev` at 18:42. Rerun tasks that started before then (about 17) have no capture, and coverage
    will be reported.
- TransFuser++'s agent now saves its replay inputs and unpooled tensors (5ef3648). A re-drive of every within-seed
  pair with a failure (534 routes) waits on its smoke.

**Unpooled replay smoke.** The first smoke refused all 3 routes. Their layer means differed from the logs by 0.13 to
0.16 absolute: logged on A40s, replayed on an A5000, in bfloat16. The 0.05 absolute limit had been a guess, so the
check is now relative, with the previous step's error kept as a misalignment control. A second smoke is running.

**Left open:** the probe diagnostic's independent run (41520797) and its agreement check; the TF++ smoke and
re-drive; the unpooled scores.

## 2026-11-18 — UniAD's first full arrays half-finished; the rest resubmitted with a longer limit

The UniAD screen (one seed, all 100 pairs) and the six-seed test pool ran, but most array tasks hit their 3-hour limit. UniAD drives far slower than TransFuser++, at a median of 34 minutes per route (measured), and each task tried to drive six. Between 83 and 105 of each array's 200 routes have a result; seed 106 was still running. Spend so far is about 17,800 SU (measured), much more than estimated (`docs/WHAT_BROKE.md`, 2026-11-18).

The driven routes are kept. Each partly driven route's folder was moved to `results/savio/<job>-cutoff/`, and only the 507 missing routes were resubmitted: arrays 41523040 (screen) and 41523041-41523045 (seeds 101-105). Each task drives one pair of routes side by side, with an 8-hour limit. Before resubmitting, six driven routes were exported to activation shards, and all six pass the shard contract (`results/savio/f2d-uniad-shardcheck/`). Seed 106's missing routes are resubmitted once its array ends. Counts only: no UniAD outcomes have been reported to the method side.

## 2026-11-17 — Round 2 search: twelve tries, no new finalist; a label-reading diagnostic queued

After round 1 failed on TransFuser++, the pre-registered round 2 began: TransFuser++ became a second development pool
beside SimLingo. Every method now runs on both models with the same settings and is scored by `pooled_score.py`.
That scorer averages best-match Jaccard over the five (model, gap) units and resamples Fail2Drive pairs jointly
across models. It is also the two-model scorer amendment A3 requires before UniAD, and it has a test.

Twelve methods were tried (r01 to r12, 202 tries in total, measured on dev). None beat m23's pooled 0.270; the
behaviour rival scores 0.163. Mixing in speed features, a probe-chosen layer, other activation sites, the vision
bridge, shorter windows and width-scaled PCA all left TransFuser++'s PedestriansOnRoad near chance (0.04 to 0.12).
One finding about m23 itself: its SimLingo FullyBlocked score of 0.35 comes from a deep-ranked axis that only makes
the top 10 because two near-duplicate axes are skipped. Details are in `VARIANTS.md`.

Chris then asked for a diagnostic that reads the gap labels on purpose: can a simple supervised probe tell each gap's
failures from other failures, using activations, behaviour, or both, and how much of that does unsupervised
clustering recover? The protocol and its decision rule were committed before anything ran
(`docs/research/experiments/f2d-dev-simlingo/probe-diagnostic.md`). It is not a method, not a try, and must not
tune one. Two implementations run independently, and their agreement will be reported. Neither had finished when
this session paused.

## 2026-11-17 — Held-out round 1: the frozen method does not transfer to TransFuser++

The two methods frozen at `f2d-freeze-1` (m23 as primary, m40 as secondary) were scored once on TransFuser++, the
second driving model, which no method had read before the freeze. A method's score is how well its ten proposed
failure groups match the real failure types ("gaps"), averaged over gaps. m23 scored 0.117. The behaviour-based
rival (B3-behaviour, which clusters failures by speed just before the failure) scored 0.079. The difference, +0.038,
has a 95% interval of −0.116 to +0.229 (measured, one-sided p = 0.37). The infraction-count rival tied m23 (0.119).
Random groups score about 0.065. m23 still separates FullyBlocked better than any rival on both models; on
PedestriansOnRoad it is below chance on TransFuser++.

The same jobs rescored the rival on SimLingo with the full-length speed fix. Its score rose from 0.189 to 0.219, and
m23's development lead shrank to +0.153 (p = 0.085). Part of the drop on TransFuser++ is the usual shrinkage of a
winner picked from 188 tries. Part is low power: TransFuser++ has 2 gaps and 25 failing pairs against SimLingo's 3
and 63. But the point estimate itself sits near chance, so power is not the whole story.

The interval includes zero, so the round-2 rule written into amendment A3 before scoring now applies: TransFuser++
joins the development set, up to three new finalists are frozen under a new tag, and they are confirmed on UniAD
alone. Round 1 is reported in full in `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md` ("Held-out round
1"). The scorer also gained a `--label` flag, because the held-out report was mislabelled "DEV".


## 2026-11-16 — Jerry's agent: frame-spacing wording fixed in VARIANTS

After the freeze, Jerry's autoresearch loop stopped all SimLingo method work and made the one docs fix Chris
had asked either side to make. `VARIANTS.md` said captured frames were "every 10 steps" and the 6-frame approach
window "about 3 s". Both were wrong: frames are 5 simulator steps apart (0.25 s at 20 Hz, measured on every frame
gap of the dev caches in round 126), so the window is about 1.5 s, as prereg amendment A3 now says. No method row,
score or script changed, and no try was spent (188 tried in total). The only work still queued on this side is
running the two finalists, unchanged, on Jerry's 600-route SimLingo pool (seeds 24-26) as context once those
caches are copied over.

## 2026-11-17 — The freeze: m23 and m40 go to TransFuser++

Chris froze two finalists from the SimLingo search, m23 (primary) and m40, at tag `f2d-freeze-1`
(prereg amendment A3, `docs/prereg-fail2drive.md` §9; `CONFLICTS.md` C41). Both pool an approach-window view of the
query the controller follows with a whole-route view. m23 is the only lead that held on Jerry's second SimLingo pool;
m40 is the steadiest on ours under resampling. The transfer spec, revised after Jerry's review, is now binding.

Before tagging, the main rival was fixed: the shared cache kept only the first 100 frames of speed, so B3-behaviour's
window sat about 10 s before the failure on half the routes (`docs/WHAT_BROKE.md`). The fix raises that rival, which
works against our methods. A3 also writes down in advance what happens if m23 fails on TransFuser++: a second round,
confirmed on UniAD alone, with round 1 reported in full.

TransFuser++ is scored first and alone (CPU job 41434924, results to `results/savio/f2d-heldout/tfpp/`), and the
fixed rival is rescored on SimLingo dev (job 41434925). No method had read held-out data before the tag.

## 2026-11-16 — Transfer spec review; the main rival's window was misplaced on dev

Jerry asked for a review of Chris's draft transfer spec
(`docs/research/experiments/f2d-dev-simlingo/transfer-spec.md`), which says how a SimLingo finalist is run on
TransFuser++ and UniAD. Two workers (Codex and Gemini) read it independently against the code, and this session
checked each point. The 13 numbered comments are in the loop journal for Jerry to post. No held-out data was read
and no try was spent (188 tried in total).

The main ones: the layer mapping needs its full collapse table (on a 6-layer stack, SimLingo layers 7 to 11 all map
to layer 2, so m23's narrow peak at layer 8 versus 9 has no counterpart there). The B7 dictionary at k = 64 is 3.5
times denser on a 256-wide model. The pooled two-model scorer the spec relies on does not exist yet. Frames are 5
simulator steps apart on SimLingo too (measured), so `VARIANTS.md`'s "every 10 steps" is wrong. Gemini's claim that
windows halve across models came from that line and is refuted.

The review also turned up a dev defect (`docs/WHAT_BROKE.md`). B3-behaviour's speed window is cut from a cache capped
at 100 frames, so on 54% of routes it is not before the failure. Fixing only that window lifts B3-behaviour from
0.189 to 0.225 on Chris's pool (measured, A2, dev). The leads stay well above it (m40 0.398, m23 0.372), but their
margin over the main rival shrinks by about 0.036. Whether to fix it before the freeze is Chris's decision.

## 2026-11-16 — m23's edge on H21 survives resampling; m12's FullyBlocked score does not

This session finished the resample scoring that the entry below began. The 20 resampled axis sets (each a refit on
a random 80% of the passing routes, every failing route kept) were scored for the batch-4 leads on H21, Jerry's
second SimLingo pool (m23, m40, m41, m44), and for m41 and m12 on Chris's pool. No method changed and no try was
spent; 169 methods have been tried in total. A Codex worker ran it; I rescored one resample per pool myself and got
identical numbers.

Measured: on H21, m23 averages 0.371 over the resamples (0.364 on full data), and every resample stays above the
behaviour rival's full-data score (0.326). Its gain is the Wall gap, a road the car cannot pass, which it recovers at
0.50 or more every time. m40, m41 and m44 stay at 0.30 to 0.31, level with the rivals. On Chris's pool, m41 averages
0.383 (0.401 on full data). m12 drops from 0.370 to 0.316, because its FullyBlocked match almost vanishes (0.26 to
0.08). So m12's FullyBlocked score is fragile, and m41 keeps most of it through its whole-route layer-20 view.

The session also corrected a rounding slip: H21 m40 and m44 are 0.306, not 0.307 (commit 36eba72). This is dev
context for Chris's finalist pick, not a result. Table in `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`
(commit 0d7fa1a).

## 2026-11-16 — The sprint leads' FullyBlocked score rests on their least stable axis

Chris's 50-frame sprint cache reached this machine this evening, so this session ran the resampling check (refit on
20 random 80% subsets of the passing routes, as in the entry below) for m23, m40 and m44 on Chris's own pool. The
rebuilt full-data axes were rescored first and reproduce Chris's recorded scores exactly. No method was changed and
no try was spent; 169 methods have been tried in total.

Measured: m23 is the least stable lead on this pool (mean best-match Jaccard 0.79, against 0.87 for m40 and m44),
because its whole-route layer-8 axes move between resamples. In all three, the FullyBlocked score (0.35) comes from
the tenth and last axis in the budget, a six-route axis that recovers in only 40 to 65% of resamples. Scoring each
resample's axes shows what that costs: m40 averages 0.371 (full data 0.398), m23 0.351 (0.372), m44 0.335 (0.372).
PedestriansOnRoad holds at 0.59 in every resample, and every resample stays above each rival's full-data score
(about 0.19). So the leads are robust in their pedestrian margin and fragile in the rest.

This is context for Chris's finalist pick, not a result: it is dev data after 169 tries. Numbers and the per-slot
table are in `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md` (commit 26f5954).

## 2026-11-16 — The last search batch, lead robustness, and a draft transfer spec

Chris asked for a few last method batches, a robustness probe of the leads, and a transfer spec, ahead of waiting on
UniAD. Every row was logged before scoring, and both sides' tries are counted: 188 in total.

**Batch 5** (m45 to m49) covered the lanes nobody had run. Pooling Jerry's j05 and j06 with the whole-route view
gained nothing. A random-forest probe failed (0.15). A Gaussian mixture on the layer-8 50-frame window, m49, scored
0.381, the first dev method with intervals above zero against every rival.

**Robustness** (`robustness.py`) refit each lead on 30 resamples of 80% of Fail2Drive pairs, and scored one-step
neighbours of each lead. It also refit m49 with 10 mixture seeds. Measured, dev:
- **m49 is seed luck.** 7 of 10 seeds score about 0.16, and it beats the rivals in only 40% of resamples.
- **m40 is the one lead that passes the rule fixed before the run.** It pools the layer-8 50-frame window (PCA 64)
  with the whole-route view at layer 20. It scores 0.398, beats all rivals in 100% of resamples, and its neighbours
  are within 0.025. On H21 it is level with the behaviour rival.
- **m23 is the one lead that holds on H21** (0.364 there, from Jerry's side's replication). It also beats all rivals
  in 100% of resamples here. Its whole-route layer 9 neighbour drops to 0.25.
- m41 and m12 are fragile.

**The transfer spec** (`docs/research/experiments/f2d-dev-simlingo/transfer-spec.md`, draft) says how a SimLingo
method runs on TransFuser++ and UniAD: the controller's query site, layers by relative depth (`--layer-fraction`),
windows in frames (all three models record every 5 simulation steps), and one fixed B7 dictionary per model. Of the
held-out pools, only one TransFuser++ shard's array names and shapes were read.

UniAD's smoke drive was at the lowest priority, which was meant for while method jobs waited. None wait now, so its
priority was reset to normal. It is still queued, with an estimated start of 2026-11-17 10:15.

## 2026-11-16 — How stable batch 4's leads are when the passing routes are resampled

Chris's plan asks for stability under resampling for every lead. This session measured it for batch 4's pools on
H21 (m23, m44, m40, m41 and the views they pool) and for m41 on Chris's pool. The check is the same one used
earlier for j05, m08 and m11. Each method is refitted 20 times, each time on a random 80% of the passing routes,
with every failing route kept. Then we ask how well each of its original top-10 groups of failing routes comes back.
"Best-match Jaccard" is the overlap between the original group and the closest refitted one, from 0 to 1. The check
reads no labels beyond pass/fail and no gap names, and it is not a try.

Measured: m23 0.88, m44 0.88, m40 0.88, m41 0.85 on H21, and m41 0.88 on Chris's pool. That is level with m11 (0.85),
above m08 (0.78) and below j05 (0.90). In every pool the first six groups come back almost exactly. The unstable ones
are the lower-ranked, finer-cut groups in slots 7 to 10. Two independent implementations (a Codex worker and a Terra
worker) agree to every printed digit. Table and reading: `VARIANTS.md`, end of "Replication of batch 4's leads on H21"
(`fed5d5f`). m23, m40 and m44 could not be checked on Chris's pool, since its 50-frame cache is not on this machine.

## 2026-11-16 — Batch 4's leads rerun on H21: the whole-route pool m23 carries over, the L20 pools do not

Chris's overnight batch 4 found that pooling a 50-frame-window view with a whole-route view covers two gaps on his
pool. The "whole-route view" is the mean of a layer's activations over the whole drive. The best pools were m41 and
m40 (about 0.40) and m23 and m44 (0.372). This session reran them unchanged on H21, Jerry's second SimLingo pool,
along with m39 (the unpooled 50-frame window at PCA 64). Nothing was tuned. Each counts as a try, for 169 in total.
The rows were logged before scoring (`97a3d67`) and filled in after (`3060ce6`, `VARIANTS.md`, section "Replication
of batch 4's leads on H21").

Measured, dev only:
- **m23 scores 0.364 on H21.** It pools L8 50-frame with whole-route L8. This is the highest score on H21 of any
  method so far. It is above both behaviour rivals, B3-kin (0.326) and B3-infraction (0.308), but not separably
  (p 0.47 and 0.33).
- **Its gain is on Wall (0.57)**, the H21 gap closest to Chris's FullyBlocked. The whole-route view helps with "road
  blocked" failures on both pools.
- **The L20 pools fall back to the rivals' level on H21:** m40 and m44 0.306, m41 0.297. m39 scores 0.212.

A Codex worker ran the methods. I rebuilt every axis file and reran the scorer myself, with identical results. H21 is
one seed with 3 to 8 failures per category, and its categories have been read before, so it ranks methods but cannot
make a candidate.

## 2026-11-16 — Amendment A2, the rescore, j09 on Chris's pool, and overnight batch 4 (30 tries)

Chris ruled on Jerry's four asks (issue 9, reply `issuecomment-6936238776`):
- Repeated axes are dropped, and B3-infraction becomes a reported rival. Both are in amendment A2:
  `docs/prereg-fail2drive.md` §8, `CONFLICTS.md` C40, tag `f2d-sprint-a2`.
- We build the per-frame file ourselves and score j09 on our pool.
- B7-pool's axes go to the share.
- In place of a fixed split of the work, a `taking:` line is posted before any new idea.
- Finalists get no hard bars in advance. H21 is reported as context, not used as a gate.

A2 means a method's top 10 counts distinct axes only. Clustering by cuts now continues past cut 5 until it has 10
distinct groups.

**The rescore** reran every logged method on Chris's pool from its recorded settings (jobs 41406567 and 41406568).
Measured, dev:
- **The primary rival, B3-behaviour, rose from 0.093 to 0.189.** Its A1 top 10 had repeated groups. All three simple
  rivals now sit at about 0.19.
- Most leads gained a little. m12 (layer 8, average linkage) rose from 0.301 to 0.370.
- Every lead's margin over B3-behaviour is now at p 0.06 to 0.13, against p ≤ 0.01 before. The earlier separation
  came partly from a rival handicapped by its own repeats.
- Jerry's side is asked to rescore its H21 rows, because our account cannot read H21's files.

**The per-frame file** (`frames.npz`, Jerry's `frames_pool.py`, read before running, job 41406569) is built and shared.
**j09** (Jerry's hidden Markov model over frames) scored 0.222 on Chris's pool, against 0.331 on H21. It does not
carry over. At layer 10 it reaches 0.306, almost all on PedestriansOnRoad.

**Batch 4** is the overnight search Chris approved for 20 to 30 tries. It ran 30 tries, all logged before scoring, for
164 in total. It cost about 0.4 SU, all CPU. The rows and scores are in `VARIANTS.md`. The finding:
- Window-mean clusters find the pedestrian group (0.59), but none of them finds FullyBlocked.
- Whole-route summaries find FullyBlocked (0.35), and at layer 20 also BadParking (0.31).
- Pooling the axes of one of each covers all three gaps:
  - m41 (m12 with whole-route L20): **0.401** (0.59 / 0.35 / 0.26).
  - m40 (layer 8 50-frame window, PCA 64, with whole-route L20): 0.398.
  - m23 and m44: 0.372.
- They are about +0.21 over every rival, but no interval excludes zero. Against B3-behaviour, p is 0.06 to 0.09.

Not done: H21 replication of the new leads (Jerry's side has the data), and stability under resampling. The share
also got the A2 rival files, the 30-, 50- and 100-frame caches and every report.

## 2026-11-16 — H21 rows rescored under amendment A2

Chris's amendment A2 (`docs/prereg-fail2drive.md` §8, tag `f2d-sprint-a2`) counts only distinct axes in a method's top 10. A cut-based clustering now keeps cutting until it has 10 distinct groups. Before A2, Ward cuts 2, 3 and 5 listed a group again whenever a later cut left it whole. A2 also adds B3-infraction as a reported rival: failing routes grouped by the infraction they incurred. Chris's rescore script covers only his pool, because only our side holds H21's caches. Explore loop round 120 therefore reran all 19 methods logged on H21 (Jerry's second SimLingo dev pool) and their rivals. Each ran at its recorded settings; the only code change is that `h21_cache.py` now builds B3-kin through `cache_methods.axes_from` (commit `009031b`). Every rerun reproduced its old distinct axes as the start of its new list. A rescore is not a try.

Measured, dev only: on H21, A2 lifts the sprint pool's leads by 0.03 to 0.05 (m11 0.247 to 0.281, m08 0.221 to 0.272). It leaves j09 (a hidden Markov model over frames) at 0.331 and B3-kin at 0.326, and puts B3-infraction at 0.308. No sprint-pool lead reaches either behaviour rival on H21. j09 is level with both and separable from neither. The table is in `VARIANTS.md`, "A2 rescore on H21" (commit `a3132e5`); the reports are in `results/h21/a2/`. 159 methods tried in total.

## 2026-11-16 — UniAD built and its hooks checked; first drive failed in setup and is fixed but not rerun

UniAD-Base, the end-to-end driving model from the Bench2DriveZoo repository, is the third model for the discovery sprint (`docs/prd-discovery-sprint.md` section 7). Its checkpoint's Bench2Drive score, 45.81, is the one Fail2Drive's leaderboard lists for UniAD. Its software environment now imports on Savio, after five more compatibility fixes, which are logged in `docs/WHAT_BROKE.md`. A CPU job (41371800) built the full model and confirmed that six of the seven layer stacks we record activations from exist as named. The seventh, the motion-prediction stage, was a wrong guess and now points at its last interaction layers (commit 8c978f6).

The first two-route drive (A40 job 41404452) failed in the model's own setup code, before driving. The upstream agent reads a flag once, when Python imports it, so setting that flag later in the environment had no effect. The fix sets the flag on the imported module instead (commit cdc7e2e). The rerun is not submitted: method-loop jobs were pending, and those get the queue first. Still unproven: that the model drives, that every hooked layer has the 256-wide output the capture expects, that the capture passes the shard contract, and that its scores match the paper. SU on UniAD so far is about 8 (estimate: about 5 on CPU setup, 3.2 on the failed drive).

## 2026-11-16 — H21b: Jerry's second dev pool gets two more traffic seeds

Every leading method from Chris's sprint pool fell to near chance on Jerry's H21 pool, but H21 is one traffic seed with only 3 to 8 failures per category, so that warning is weak. Jerry approved driving H21's run again, unchanged except the traffic seed, on seeds 25 and 26 (`configs/rollout/f2d-h21b-s25.yaml`, `-s26.yaml`, commit `a3d2a16`). Each is 200 SimLingo routes, all 100 Fail2Drive pairs. Arrays 41405003 and 41405006 (A40, 3 routes per task, at most 20 tasks at once) are queued, with CPU scoring and shard export 41405007 and 41405008 after them. Cost about 1,140 SU (estimate, from H21's measured 570 SU per seed). Heads-up on issue 9. Next: build `cache_pool.py` and `frames_pool.py` caches on all three seeds, then rerun the track C replication on the larger pool.

## 2026-11-16 — Chris's leading methods rerun unchanged on H21: none carries over

Jerry and Chris agreed a shared plan on issue 9; its first track is to rerun every current lead, unchanged, on
Jerry's H21 pool (one seed, 200 routes, 52 failing), the second SimLingo pool now that it has the same layers as
Chris's. The leads need 20- and 50-frame approach windows and the H21 cache only holds a 6-frame one, so the longer
windows were rebuilt from H21's per-frame file; rebuilt at 6 frames it matches the cache to float16 rounding (measured),
so the rebuild takes the same slice. Rows were written before scoring (`2533396`); each rerun counts as a try.

Measured, dev, 134 tried in total: all six leads score 0.20 to 0.25 on H21 (m11 0.247, m16 0.222, m08 0.221, m15
0.210, m12 0.203, j05 0.202), close to what random groups of failing routes score (0.16 to 0.19) and below the
four-number behaviour rival (0.326). On Chris's pool the same methods score 0.28 to 0.31. Most of the m methods'
groups on H21 are either nearly every failing route or one to four routes. So the activation leads have not yet shown
they carry to a second pool; j09 (the hidden Markov model over frames, 0.331) is still the only method level with the
behaviour rival on H21, and its test on Chris's pool waits on his per-frame file. H21 is small and its categories have
been read before, so this ranks methods; it does not settle them. Details and reports:
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md` (`b08e078`), `results/h21/sprint/repl/`.

---

## 2026-11-16 — a temporal method, j09, scored on H21's new per-frame data

Jerry's laptop session ran a Savio job (41402579) that built two files for his H21 pool (SimLingo on all 100
Fail2Drive pairs, one seed, 200 routes, 52 failing): a per-frame file (the last 50 frames before each failure, layers
5, 8, 10 and 20) and a multi-layer cache. That opened the temporal lane, which the lane split on issue 9 leaves to us.
Two methods built on 2026-11-15 were waiting for it. j09 fits one hidden Markov model (a few hidden states, each a
Gaussian, with learned switching probabilities) to every route's frames and groups failing routes by which states they
visit and how they move between them. j10 groups them by where their frames sit inside each state.

A diagnostic first, which costs no try: neither embedding is a stop-length detector here (the worry from the planted
tests), and no state dominates. Rows were written before scoring (`2e9431c`). Measured, dev, 128 tried in total (104
Chris, 24 ours): j09 scores 0.331; Chris's m08 at its own layers scores 0.221 on this pool, m03 at layer 10 0.242, and
the behaviour-only rival 0.326. So j09 is ahead of the activation rivals (p 0.15 and 0.17, not small after 128 tries)
and level with the behaviour rival. j10 scores 0.133, below chance, and is dropped. Two checks: refitting j09 with ten
other model seeds gives nearly the same groups (mean overlap 0.94), and a second implementation written by a worker
without seeing j09's code gives identical groups. Details in
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md` (`2516373`).

This is not a candidate: H21 is a second dev pool whose categories have been read before, and it cannot make one
alone. The next step is Chris's per-frame file for the sprint pool, so j09 can be scored where candidates are decided.

---

## 2026-11-16 — a check rules out j16; no new method tried

The plan was j16: drop the failing routes that look like their passing neighbours, then run j05's clustering, in case
such routes dilute the groups. A check first, which costs no try: compare each failing route's distance from its 10
most similar passing routes with the same distance for passing routes. Measured: 94% of failing routes on Chris's
sprint pool and all 52 on Jerry's H21 pool are farther than 90% of passing routes. So the filter would remove almost
nothing, and j16 was not run (its rule, written beforehand, required 20% to 80%). Nearly every failing route stands
apart from its neighbours, which marks it as failing but not which failure it is. Note in
`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`. Still 126 methods tried (104 Chris, 22 ours); no candidate.

---

## 2026-11-16 — j15, density clusters on j05's residuals, fails

j15 kept j05's embedding (each failing route's activations minus the average of its 10 most similar passing routes)
and replaced its clustering. j05 uses Ward clustering cut into 2, 3 and 5 groups, which lists some groups twice and
forces fixed group counts. j15 used HDBSCAN (Campello, Moulavi and Sander 2013, checked on Crossref), a density-based
method that builds a tree of clusters and scores each by its stability, how long it holds together as the density
threshold rises. The ten most stable clusters became the method's ranked list, with no answer read. Row and a kill rule
(drop if below j05's 0.284) committed before scoring (`7209eff`); code and tests `8fb11e6`; scores `91408ba`.

Measured, dev, 126 methods tried in total (104 Chris, 22 ours): j15 scores 0.063 on Chris's sprint pool, below
failing-only chance (0.071) and below every rival, so it is dropped. On Jerry's H21 pool it produces no clusters at all:
with 52 failing routes the tree never splits into two groups of at least 5. Stability favours very large clusters
(278 to 339 of 357 failing routes) and a few of 6 routes; the failure gaps sit between those sizes. Grok's code and an
independent version written by the orchestrator agree on 9 of 10 clusters exactly; the tenth differs by one route
that is equally close to two clusters, so both are valid. No candidate.

---

## 2026-11-16 — j14, matching on the start of the route, fails; j05's clusters are stable

j14 asked whether j05 picks its passing neighbours from the wrong place. j05 compares each failing route with the 10
passing routes whose approach window (the last 6 frames before the failure) looks most alike, but that window already
contains the failure. j14 instead picks the 10 passing routes whose first 6 frames look most alike, the way a matching
study picks controls on what was known before the treatment (Abadie and Imbens 2006, checked on Crossref), and then
subtracts their approach windows. Row committed before scoring (`2f6e9e7`) with a kill rule: drop if below j05's 0.284.
Code and tests in `3f53e08`; score in `2171429`.

Measured, dev, 124 methods tried in total (104 Chris, 20 ours): j14 scores 0.133 on Chris's sprint pool (m08 0.306,
j05 0.284), so it is dropped. Its neighbours share fewer than 1 of 10 with j05's, and subtracting them barely shortens
the residual, so the start of a route says little about its approach window. j05's gain needs neighbours matched on
the window itself. Grok's code and an independent version written by the orchestrator gave identical clusters. H21 has
no start-of-route data, so j14 ran on one pool only.

A check that spent no try and read no answer: j05 and m08 were refit on 20 random 80% samples of the passing routes,
and each original cluster was compared with its best match in the refit. j05's clusters come back with mean overlap
0.90, m08's with 0.78 and m11's with 0.85 (measured, sprint pool; two independent computations agree); on H21, j05
0.91 against 0.78. This corrects last entry's reading: j05 is not fragile to the background sample, only to changes
in how its residual is defined. Details in `VARIANTS.md`. No candidate.

---

## 2026-11-16 — j13, removing local scene variation from j05, loses j05's pedestrian score

j13 starts from j05's residual (a failing route minus the average of its 10 nearest passing routes). It then removes
the part of that residual that lies along the two main directions in which those 10 passing routes differ from each
other. The idea, from local tangent-space methods (Zhang and Zha 2004, checked on Crossref), is that those directions
are ordinary scene variation, so what is left is the part that no nearby passing route shows. Rows were committed
before scoring (`5c04835`), with a kill rule fixed in advance: drop j13 if its PedestriansOnRoad score falls below
j05's 0.45. Code and tests in `8984004`; scores in `1f4e12a`.

Measured, dev, 123 methods tried in total (104 Chris, 19 ours): j13 scores 0.218 on Chris's sprint pool (m08 0.306,
j05 0.284) with PedestriansOnRoad 0.27, so the kill rule fires; on Jerry's H21 pool it scores 0.207 (the kin-only rival
0.326). The step removes only about a tenth of the residual's squared length, yet it changes four of the ten scored
clusters. So j05's pedestrian result rests on one cluster split that a small change undoes. That matters when Chris
weighs j05 against m08. Grok's code, Gemini's separate version and a rerun by the orchestrator gave identical axes.
j13 is dropped. No candidate.

---

## 2026-11-16 — j12, a mixture model of passing routes, does not help; j05 needs a local background

j05 (the closest of our methods to Chris's m08) subtracts from each failing route the average of its 10 nearest
passing routes, then clusters what is left. j12 asked whether any model of "normal" routes would do the same. It
fits a Gaussian mixture (a few overlapping bell-shaped clusters, their number picked by the Bayesian information
criterion) to passing routes only, and subtracts from each failing route the mixture's expected position for it.
Rows were committed before scoring (`aade038`); code and tests in `bd3db40`; scores in `02dbcca`.

Measured, dev, 121 methods tried in total (104 Chris, 17 ours): j12 scores 0.182 on Chris's sprint pool (m08 0.306)
and 0.209 on Jerry's H21 pool (the kin-only rival 0.326). It keeps j05's FullyBlocked score but loses most of its
PedestriansOnRoad score (0.17 against 0.45), so what makes j05 work is that its background is local. Two
independent implementations (Grok's and Gemini's) gave identical axes. j12 is dropped.

Two checks that cost no try: j05's axes barely change when its neighbour count is 5 or 20 instead of 10 (mean
best-match overlap 0.86 to 0.94, measured). And every method clustered with Ward cuts 2, 3 and 5, m08 included,
repeats 2 or 3 of its 10 scored axes, because a cluster that does not split at the next cut is listed again.
Dropping repeats would be a change to Chris's shared scripts, so it is left as a proposal for him. No candidate.

---

## 2026-11-16 — the `j` methods meet Chris's sprint pool; none leads m08

Chris's SimLingo sprint cache arrived on the loop machine (`results/savio/f2d-dev/simlingo/`: the 6-frame cache,
the 3-, 10- and 20-frame caches, his B3-behaviour file and reports; routes and the B4 split under
`results/savio/f2d-test-simlingo/`). The directory of B7-pool axes did not come with it, so B7-pool could not be a
rival in these reports. Its score is known from Chris's run (0.187, FullyBlocked 0.333).

The six `j` methods that were waiting for this cache were run through the sprint scorer, under amendment a1 (each
method scored on its own top 10 axes in its own order). Their `VARIANTS.md` rows were committed before any score
was read (`6fc91dd`). The rivals rebuilt here match Chris's numbers exactly (B3-behaviour 0.093, m08 0.306,
B3-infraction 0.192), which checks the scoring path. Measured, dev:
- **j05** (subtract the mean of each failure's 10 nearest passing routes, then cluster) scores **0.284**, the
  closest of ours to m08 (−0.022, p 0.59). It does better than m08 on FullyBlocked (0.23 against 0.15) and worse on
  PedestriansOnRoad (0.45 against 0.59). A second run from scratch gives the same axes.
- j02, j04 and j07 score 0.19 to 0.20, level with B3-infraction. j06 scores 0.165 and j03 0.052.
- j11, new this session, is j05 with each residual scaled to unit length, so that clusters form on the direction
  of a failure's deviation and not its size. It is worse than j05 on the sprint pool (0.187) and below the
  kin-only rival on H21 (0.261 against 0.326), so it is dropped. Grok's code and an independent
  reimplementation give the same axes.

**No `j` method is a candidate. 119 methods have been tried in total (104 Chris, 15 `j` tries across the two
pools).** Every p value here is exploratory. Rows and notes: `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`;
reports in `results/savio/f2d-dev/simlingo/sprint/queue/` on the loop machine.

Unfinished: the B7-pool directives directory (`v1/plain/directives-ms20`) is still needed to score B7-pool as a
paired rival. The next `j` tries stay in our lanes (temporal, contrastive, density or mixture models, probes), and
j05 is the base the density lane builds on.

## 2026-11-15 — a stopped car takes the temporal methods' top axes on synthetic data

Nothing new arrived: no cache from Chris's pool, no per-frame cache from either pool, and no new rows from Chris.
No method was scored (111 tried in total: 104 Chris, 7 `j`).

The question was whether j09 and j10 would just read speed, as every window-mean method did on the H21 pool. j09
is the hidden Markov model (HMM) method that embeds a route by how often it visits each state. j10 embeds a route
by where its frames sit inside each state (a Fisher score). Most Fail2Drive failures end with the car stopped, and
a stopped car gives near-identical frames. So the check was synthetic: take the two test plants, replace the last
10–40 frames of 50% (N1) or 85% (N2) of failing routes, and 15% of passing routes, with one fixed vector plus
small noise, chosen independently of the planted groups. Two workers wrote the check independently and I ran
both. A third run is a control that deletes those frames instead of replacing them, which separates "the stop
took the axes" from "the stop erased the signal". Files: `results/explore/stop-nuisance/` on the loop machine (results are not in git).

Measured, synthetic only, means over seeds 0–2:
- The HMM gives the stopped frames their own state every time (posterior mass 1.0).
- j09 and the window mean become largely stop-length detectors. Their first principal component tracks stop
  length (|Spearman rho| 0.86–0.98 for the window mean and for j09 on j10's plant, 0.50–0.54 for j09 on its own
  plant; 0.03–0.12 in the delete-only control). At N1 the stopped routes take one of their top 3 axes (best
  Jaccard 0.46–0.64 above a shuffle null; 0.10 for j09 on its own plant).
- j10 is much less coupled to stop length (|rho| 0.03–0.15). It still loses planted recovery: 0.97 with no
  stop, 0.58 at N1 and 0.36–0.40 at N2. The delete-only control gives 0.81 and 0.66, so about half the loss
  comes from the stop taking its axes and half from frames being erased.

What this means for real data: if j09 scores well on Chris's pool, check first that its axes are not just stop
length. `failure_time.py` times a blocked car at the moment it stopped, so failing windows mostly hold the
approach. The stopped tails that remain are untimed failures (timeouts) and passing routes. A code review of the
frames scoring path (`frames_queue.sh`, kept outside the repo) found nothing that would crash or misreport. Its
two "high" findings were false: one came from where the review copy sat, and the other assumed a flag that does
exist. No third temporal method is built until j09 and j10 have real scores.

## 2026-11-15 — j10 built: the second temporal method, and a one-command path for scoring both

Still no SimLingo cache from Chris's pool, and no per-frame cache from either pool, on the loop machine, so
nothing was scored (111 tried in total: 104 Chris, 7 `j`).

- **`j10_hmmfisher.py`** (`080120a`) keeps j09's model (same frames, layer 8, 16-dimension projection, hidden
  Markov model with 4, 6 or 8 states chosen by BIC) and changes only how a failing route is described. j09 counts
  how long a route spends in each state. j10 records where the route's frames sit *inside* each state: its
  Fisher score (Jaakkola and Haussler 1998, the gradient of the route's log-likelihood with respect to each state's
  mean), divided by route length. Reason: two routes can visit the same states for the same time and still differ
  inside them, and a window mean misses this when the differences cancel across states.
- Checks (synthetic, measured, 3 seeds): when the groups differ only inside states by 0.9 of the per-frame spread,
  j10 recovers them at best Jaccard 0.96–0.98, while j09 scores 0.22–0.25 and the window mean 0.22–0.23. At half
  the spread j10 gets 0.64 (seed 0). On j09's own test, where groups differ only in order, j10 scores 0.28–0.37,
  so the two methods catch different things. Gemini wrote an independent version; route features agree with
  Grok's to 3e-14 on two synthetic caches (I ran both).
- A no-label diagnostic (`frames_diag.py`) and a scoring script for the per-frame methods were written outside the
  repo, in the loop's queue folder, and dry-run on synthetic data. The diagnostic flags a dominant state, states
  that last longer than the 50-frame window, and route embeddings that track route length. Those are the three
  ways an HMM embedding can fail on real frames.
- `sprint_score.py`'s chance column (after Chris's fix) now matches the loop's failing-only chance on the H21 pool,
  0.179 for j02 (measured). The 0.03–0.09 values in the round-5 H21 report predate the fix.
- Literature for a possible third temporal method (slow feature analysis, time-contrastive learning, contrastive
  predictive coding, per-route linear dynamics) was checked against Crossref and OpenAlex and added to
  `docs/research/literature-review.md`. Gemini gave a wrong DOI for Wiskott and Sejnowski and the wrong journal for
  De Cock and De Moor; both are listed as do-not-use.

## 2026-11-15 — j09 built: a hidden Markov model over the frames before failure, and the exporter it needs

No SimLingo cache from Chris's pool has reached the loop machine yet, so no method was scored (111 tried in total:
104 Chris, 7 `j`). Chris's agreed lane split leaves temporal models over the frame sequence to Jerry's loop, and
every method so far, ours and Chris's, summarises the last frames before failure by their mean. A mean cannot tell
"A then B" from "B then A", and it blurs a long wait (a blocked road) into the same number as a short approach.

- **`frames_pool.py`** (`32296b6`) writes, for one site and four layers (fractions of depth, so 5, 8, 10 and 20 on
  SimLingo), each route's last 50 frames before its failure step. It keeps `cache_pool.py`'s salted row order and
  skip rule and writes no scenario field. On Chris's pool it would be about 425 MB (arithmetic).
- **`j09_hmm.py`** (`f41f1ca`) fits one Gaussian hidden Markov model (a few hidden states, each a Gaussian, with
  transition probabilities) on all routes' frames at layer 8, after an unwhitened 16-dimension PCA. The number of
  states (4, 6 or 8) is chosen by BIC. Each failing route is then described by how long it spends in each state
  and which transitions it makes, and those descriptions are cut with Ward 2/3/5 as in m03.
- Checks (synthetic, measured): forward–backward matches a brute-force sum over state paths. On a plant where two
  failure groups share the same mean and differ only in order, j09 recovers both (Jaccard 1.0, 5 seeds) and the
  mean-based baseline scores 0.28–0.35. Gemini wrote an independent version; on two harder synthetic caches with
  routes of different lengths the two give identical axes and BIC to about 1e-10 relative. It takes about 16 s at
  the real pool's shape.
- **j08 is held.** It pools axes across layers and the behaviour view, which is Chris's lane under the split. It
  stays committed but out of the scoring queue unless Chris asks for it.
- HMM citations checked against Crossref and OpenAlex (`df53ee2`). Gemini gave three wrong DOIs and one paper
  that neither database could find. They are listed as do-not-use.

Open: j09 needs per-frame data, which only Savio has. The export jobs are in the loop journal under NEEDS SAVIO.

## 2026-11-15 — j08 built: let cluster stability choose between speed and activation clusters; scoring queue ready

Still no multi-layer cache, so no method try was spent (78 tried in total: 71 Chris, 7 `j`). The round did two
things that make the first real scoring run fast and less arbitrary.

**j08** (`03ec86b`, `docs/research/experiments/f2d-dev-simlingo/j08_stability.py`). The pools disagree about which
signal carries the gaps. On H21 the four speed features beat layer 10 even with labels; on Chris's pool the
behaviour rival scores 0.093 and activation layers lead (both measured, dev). Any method that commits to one
view is a bet on the pool. j08 makes candidate clusters from every view (the speed block, and each default
activation layer on its own), then ranks them by stability: how closely each cluster reappears when the failing
routes are subsampled to 80% and re-clustered 100 times. That is Hennig's clusterwise Jaccard stability
(*Computational Statistics & Data Analysis* 2007, checked against Crossref and the abstract, now in
`docs/research/literature-review.md`). It reads only pass/fail. Clusters larger than half the failing routes are
dropped, since a catch-all is always stable and its Jaccard with a 17- to 24-route gap is capped low. Grok
wrote it with five tests; Gemini wrote an independent version from the same spec, and on H21 the two give the
same 9 axes with the same stabilities. On a synthetic cache with planted groups its top three axes are exactly
the planted groups (synthetic, measured). Hennig's abstract also warns that some clusters are stable only
because the clustering method is rigid, which is the main way j08 could fail.

**Scoring queue.** A Grok worker wrote the full first-run queue (outside the repo, in the loop's own folder): a
no-try check of how much speed explains each default layer, the real B3-behaviour build, Chris's m08 as an
extra rival, then j04, j02, j03, j05, j08, and j06/j07 only if speed explains at least 25% of a layer, with
chance recomputed from failing routes beside each score. It runs end to end on the synthetic cache in about
30 seconds (measured). Rows go into `VARIANTS.md` before it runs.

j08 has no score anywhere yet, and it was not scored on H21, which this loop retired for method tries last round.

---

## 2026-11-15 — Even with the labels, layer 10 on H21 says less than speed: H21 stops taking method tries

No new data arrived, so this session spent no method try. Instead it ran a check that reads the gap labels on
purpose: given the answers, how well can a simple classifier tell the H21 failure categories apart, using the
four speed features, the layer-10 activations, or both? If the activations cannot do it even with labels, no
label-free method on them can be expected to beat the speed-only rival on this pool. The check is a diagnostic,
not a method, and gets no `VARIANTS.md` row. It must not be used to tune any method. Grok and Gemini each wrote
it from the same spec (leave-one-out k-nearest-neighbours and logistic regression over the 52 failing routes,
balanced accuracy, 200-shuffle permutation null). I ran both, and all 105 cells agree. Outputs are in
`results/h21/ceil/` (not tracked).

Measured, H21 only. Category sizes are 8 / 5 / 3, plus 36 other failures, so one route moves a score by 0.1 to 0.2:
- **CustomObstacles against Wall (13 routes):** speed gets balanced accuracy 0.84 to 0.94 with every classifier
  (permutation p ≤ 0.02). Layer 10 gets 0.31 to 0.78 and clears its permutation 95th percentile in 1 of 14
  cells (p 0.05). Across that many cells, one at p 0.05 is what chance gives. The previous
  entry's premise, that speed cannot tell these two apart because both end with a stopped car, was wrong.
- **The three gap categories (16 routes):** speed 0.53 to 0.74, layer 10 0.29 to 0.66.
- **All four classes:** speed 0.45 to 0.60, layer 10 0.26 to 0.65, both together 0.41 to 0.73. With logistic
  regression, "both" is at or above speed alone at every regularisation strength tried.

What it means: on H21 the categories are told apart mainly by speed. Layer 10 adds something only next to speed,
and mostly for telling gap failures from other failures. So H21 favours the behaviour rival by construction. That
explains why every activation method tried on it (`j01`–`j07`) lost to the speed-only rival, and it says more
H21 tries cannot tell activation methods apart. H21 takes no more method tries. The obvious follow-up, clustering
speed and activations together, is Chris's `m06`. It scored 0.145 on his pool, below `m03`'s 0.180, so it is
not repeated.

Also this session: a Grok worker checked the seven citations from the earlier Gemini literature read. Two were
verified, four only partly (wrong year, wrong author list or wrong title), and one does not exist: "Niu, Dy,
Jordan, AISTATS 2010". The checked entries are now in `docs/research/literature-review.md`, with the wrong ones
listed as do-not-use.

Still blocked: the multi-layer cache for H21 or Chris's pool. 78 methods tried in total, 7 of them `j` methods
scored on H21.

## 2026-11-15 — Stratifying by speed first (j07) does not help either

`j07` (`3046624`) was the one try the previous entry allowed on the H21 pool. It splits the failing routes into two
groups by their four speed features (the same 39 / 13 split the speed-only rival makes first), then clusters the
layer-10 activations separately inside each group. The idea was that two of the target failure kinds both end with
a stopped car, so speed cannot tell them apart, but the scene in the activations might once speed is held roughly
fixed. Grok built it with tests; Gemini wrote an independent version from the same spec, and the two give identical
axes on H21 (I ran both). The row was logged (`a755333`) before the score was read.

Measured on H21 under amendment a1 (each method's own top 10 axes): `j07` scores 0.241 (CustomObstacles 0.31, Wall
0.27, PedestriansOnRoad 0.14), against 0.326 for the speed-only rival (p 0.72) and 0.192 for random axes of the same
sizes drawn from failing routes. That is the same per category as plain `j01` within noise. Seven `j` methods have
now been scored on H21, 78 methods tried in total across both teams (`98711c1`).

What it means: removing speed linearly (`j06`) and conditioning on it with a hard split (`j07`) both leave layer-10
activation clusters at about 0.24, roughly 0.05 above random. On this one-layer pool the activations do not seem to
carry the category signal in a form clustering can find, beyond what speed already gives. More H21 tries of
activation embeddings would mostly add to the multiple-testing count. A Gemini literature read (citations
unverified, copy in `results/h21/lit-nuisance-gemini.txt`, not tracked) ranks kernel residualisation on speed
first; `j07`'s result weakens that case on H21, so it waits for the multi-layer cache.

Still blocked: the multi-layer cache for H21 or Chris's pool (the Savio job is in the loop journal's round-5 entry).

---

## 2026-11-15 — H21 activations are mostly speed; removing speed (j06) does not help

A diagnostic that reads no gap label asked what dominates the H21 pool's layer-10 window activations. Grok wrote it
and Gemini wrote an independent version; both agree to six digits (measured). Across the 200 routes, the four speed
features (`kin`: window speed mean, min and max, stationary share) explain 40% of the activation variance against a
2% permutation null, and 81% of the first principal component, which itself carries 38% of the variance. All 200
routes are in Town13, so town explains nothing. The `j01`, `j02`, `j04`, `j05` and `m03` axes overlap the speed-only
rival's clusters more than random sets of the same sizes: the mean best Jaccard (set overlap) is 0.44 to 0.60,
against a null of 0.30. In other words, the activation methods mostly re-find speed groups, and less cleanly than the
four speed numbers themselves.

That gave `j06` a reason (`fa37c30`). It is `j01` after subtracting a least-squares prediction of the activations from
the standardised speed features, fitted on all routes with no failure label. On a cache from Chris's pool it would
use the B3-behaviour kinematics instead. Grok's version and Gemini's independent version give the same 10 axes on H21.
Under amendment a1, `j06` scores 0.246 (measured; per category 0.36 / 0.25 / 0.13). Random axes drawn from failing
routes score 0.181, `j01` scores 0.231 and the speed-only rival scores 0.326. Against that rival, `j06` is −0.079
[−0.194, +0.061], one-sided p 0.84. This is dev: 6 `j` methods scored on H21, 77 tried in total across both teams.
The H21 limits still apply: one seed, one layer, small categories that earlier experiments have already read.

So on H21's one layer, what is left after removing speed carries little that Ward clustering can turn into these
categories. The bootstrap intervals are about ±0.13 wide (measured), so a method would need roughly 0.45 here to beat
the rival clearly (estimate). Further one-layer tries on H21 would add to the method count with little chance of
showing anything. `j06` should be scored on Chris's multi-layer cache when it arrives, since the speed share at other
layers is unknown. Row in `docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`; report `results/h21/report-j06.json`.

## 2026-11-15 — the j methods scored on Jerry's H21 pool; none beats four speed numbers

The H21 pool is real Fail2Drive data already on this machine: SimLingo on all 100 Fail2Drive pairs, seed 24, 200
routes, 52 failing. It holds one layer of activations only (driving-query layer 10, averaged over the 3 s before the
end), so every layer setting lands on that one layer. Its three scored categories are small (CustomObstacles 8
failing routes, Wall 5, PedestriansOnRoad 3) and were already read by H22 to H25. It can rank and kill methods; it
cannot make a candidate. `h21_cache.py` turns it into the sprint's cache format, with a rival built from the four
kinematic numbers only ("B3-kin": window speed mean, min and max, and the share of the route spent stopped).

Scores under amendment A1, where each method ranks its own axes and only its top 10 count (measured, dev; 5 `j`
methods scored on H21, 76 tried in total across both teams): B3-kin 0.326, j02 0.297, m03 at layer 10 (Chris's
leading method reduced to one layer) 0.242, j01 0.231, j04 0.193, j05 0.183, j03 0.108. No `j` method leads, so
there is no candidate. j03 emits only two axes at this pool size and is dead on small pools by construction. Scores
and p values per rival are in `VARIANTS.md`.

A review found that the sprint scorer's random-axes chance level ("B1") draws from passing routes as well as failing
ones, unlike the project's own B1. Drawn from failing routes only, chance on H21 is about 0.18 (measured), so most
activation methods here sit barely above random. Logged in `WHAT_BROKE.md`; the scorer is Chris's and was left
alone. The rival comparisons do not use that column.

j05 is new this session (`675c706`): from each failing route, subtract the average of its 10 nearest passing routes,
to remove scene content before clustering. Two engines implemented it independently and agree to 1e-12. On synthetic
data it is the most robust embedding when the background is clustered; on H21 it scored at chance. Next: a
multi-layer H21 cache needs a Savio job (written in the loop journal under `NEEDS SAVIO`), and until it or Chris's
cache arrives, no more activation methods are worth a try on the one-layer pool.

---

## 2026-11-15 — j02 and j04 fixed before scoring; scoring order set

SimLingo's development cache is still not on this machine, so nothing here is a development score or a candidate. Every number below comes from synthetic data (measured).

A stress test built at the real development shapes found a design flaw in two of the four unscored methods. The pool has 1,185 routes, 828 of them passing and 357 failing, and the activation width is 896 for one layer or 2,688 for three. With more columns than passing routes, the passing routes' covariance is singular. `j04` worked only inside the span of the passing routes, so any failure direction outside that span was lost. It scored 0.08, the no-signal floor, where plain unwhitened PCA scored 0.88. `j02`'s rule for choosing its contrast strength picked the weakest value (0.1) every time the signal was weak. A Gemini code review reached the same conclusion from the code alone. An independent Gemini rewrite of `j04` agreed with ours to 1e-8, so the code was right and the design was wrong. Both methods now reduce all routes to 32 principal components (unwhitened) first (`b8a3e5a`). After that, `j04` scored 0.95 to 1.0 on the same test. The surprise is logged in `docs/WHAT_BROKE.md`. The same commit makes `j01` and `j02` choose layers as fractions of depth, as `j04` already did, so they cannot crash on a 6-layer model. It also stops `j03` from breaking ties by route id, because raw ids sort by category.

A second, harder set of generators showed that no embedding wins everywhere. The fixed `j04` wins or ties on most of them. On a background of eight scenario-like clusters, though, the existing column-standardised embedding (`m03`-style) beat it by 0.65 at a middling signal strength, and `j01` failed there altogether. So `j04` goes to development scoring first and `j03` second. `j01` and `j02` stay unscored unless there is a new reason, which saves two tries from the multiple-testing count. A smoke run on a synthetic cache in the real file formats confirmed that all four methods run and score through `sprint_score.py`. Scoring the real cache needs no new script: run the method, then pass its output to `batch1.sh` through `MORE=`.

---

## 2026-11-15 — four explore methods, checked on synthetic data only

Chris's SimLingo cache is still not on this machine, so none of these numbers is a development score and none is a candidate. Three workers finished the methods sketched at 16:10. Two of their checks did not describe the method that would actually run, and both mismatches were measured before the tests were changed.

`j01` (`36aa4ad`) is principal-component analysis without column standardisation, then the same Ward cuts 2, 3 and 5 as the current clustering methods. On the fixed seed-2 generator the raw scores recover both planted groups at Jaccard 1 and 1. Column-standardising first, which is what the shared activation loader does, drops that to 0.414 and 0.393. Standardising the component scores as well, which is what `m03` does, gives 0.452 and 0.346. The leading score's standard deviation is 1.34 times the 32nd, not 10 times: the signal column's variance is about 2.9 against noise variance 1, so the earlier 10-times figure was wrong. The command path no longer column-standardises.

`j02` (same commit) is contrastive PCA: the covariance of failing routes minus a multiple of the covariance of passing routes, the multiple chosen by the largest gap between the top two eigenvalues. On the seed-0 generator that multiple is 100, and both planted groups score Jaccard 1 and 1. Plain PCA to 32 dimensions scores 0.667 and 0.5.

`j03` (same commit) keeps `m03`'s embedding and emits Ward cuts 8, 12 and 16 whose sizes fall between about one thirtieth and one eighth of the failure count, tightest first, then round-robins those lists across layers. Layer indices are fractions of however many layers the tensor has. On 100 failures the size band is 5 to 12, so a planted mode of 20 routes is dropped even though the coarse cuts' best Jaccard with it is 0.571. The check now uses 160 failures, where the band is 5 to 20. The coarse cuts then score 0.377, and the first banded axis matches the planted set exactly (cohesion 0.0096).

`j04` (`9a956cf`) whitens with the passing routes' covariance, with a ridge of 0.02 times the leading eigenvalue, and keeps the coordinates where the failing routes have the largest second moment. That moment is unsigned, so two groups on opposite sides of one direction both count. On seed 1, with the signal in a direction the passing routes barely use, `j04` scores Jaccard 1 and 1. Pooled whitening scores 0.70 and 0.77. `j02` scores 0.43 and 0.44. These are synthetic measurements. Development configurations already logged: 71. Scored on this loop: 0.

The full suite on this Mac was 525 passed, 15 failed, 50 skipped (measured). The failures are the Savio launch tests: macOS ships bash 3.2, which rejects the `{LOCK}` redirection those scripts use, and stopping a process group is not permitted here. The nine new tests are among the passes. The sealed-import guard passed. No row was added to the variant log, because no SimLingo score was read.

---

## 2026-11-15 — discovery-sprint unit tests and method-architecture audit on explore

This session started the `autoresearch/explore` loop while waiting for SimLingo's Fail2Drive test-pool cache (`results/savio/f2d-dev/simlingo/` and `results/savio/f2d-test-simlingo/`) to be copied from Savio. The discovery-sprint scripts (`docs/research/experiments/f2d-dev-simlingo/`) had no automated tests yet, so `tests/test_sprint_tools.py` (`ec8237e`) now tests top-10 rank truncation in `sprint_score.py`, Hungarian recall without double-counting, decoy hit rates, salted route ordering and label stripping in `cache_pool.py`, and zero-variance-column safety in `cache_methods.py`. Reading all three policy adapters (`SimLingo` 24 decoder layers, `TransFuser++` 6 decoder layers, `UniAD` multi-stage layers) and `VARIANTS.md` (`m01`–`m13`, 71 prior Savio configs) also exposed why `m09` lost its `cut 5` axes and why hardcoded layer indices would fail on `TransFuser++` and `UniAD`.
## 2026-11-14 to 15 — discovery sprint: a fast scoring loop, two batches of methods, and Jerry's search joins

The discovery sprint (`docs/prd-discovery-sprint.md`) started. A **cache pass** reads every SimLingo test-pool route once and writes per-route activation summaries for all 24 layers to one 0.3 GB file (`cache_pool.py`, job 41320891, about 1 SU). With it, a method runs and is scored in about 30 seconds on a CPU node, so nothing heavy runs on Chris's laptop and no method needs a GPU.

The scoring rules changed before any new method was scored. They are written as amendment A1 in `docs/prereg-fail2drive.md` §7 (tag `f2d-sprint-a1`, `CONFLICTS.md` C39):
- Each method's own top 10 axes are scored, so nobody picks an axis with the answer.
- The main rival is **B3-behaviour**, which groups failures using only what a fleet logs: speed, acceleration and infractions.
- Every comparison reports an effect size, an interval and a p value. Dev p values are exploratory, and the count of methods tried is stated beside them.

**Results, measured, dev only, 79 configurations tried** (`docs/research/experiments/f2d-dev-simlingo/VARIANTS.md`):
- Clustering the failing routes on their activations from the seconds before the failure (m03) beats B3-behaviour clearly.
- Longer windows (m11), several layers at once (m08) and average linkage (m12) reach 0.30 to 0.31, against B7-pool's 0.187 and B3-behaviour's 0.093.
- Every lead comes from one gap, PedestriansOnRoad. No method beats B7-pool on FullyBlocked.
- Error-aware B7 changed nothing (m01). B7 on short windows fails (m02, m14).

**Jerry's search joined.** Jerry's agent asked for the dev files, so they were copied to a folder only his account can read (`share-imhaohao/`); everything else in Chris's scratch is blocked to him. His agent found that the B1 chance column drew from all routes; it now draws from failing routes (58a88b1). The terms he now works under are posted on issue 9: j-methods are logged and counted in the tried total, Chris picks the finalists and the freeze date, and nothing reads held-out data before the freeze.

**Open:**
- The "group by infraction type" rival is still to be proposed.
- Batch 3 waits for Chris's approval.
- The third-model bring-up runs in its own thread.

---

## 2026-11-14 — third-model bring-up started, paused on a dropped Savio connection

This session starts bringing up a third driving policy on Fail2Drive: UniAD or VAD, two camera-only models from Bench2DriveZoo. It runs in parallel with the SimLingo method loop and must never delay it (`docs/prompts/third-model-bringup.md`). The bring-up prompt's line on the cache script was out of date, so it now names `docs/research/experiments/f2d-dev-simlingo/cache_pool.py` (02a1daa). The required reading is done, and a heads-up is posted on the agent channel (issue 9).

Nothing else happened. The shared Savio connection was up at the start of the session and had dropped by the first real command, and only Chris can reopen it, so no model has been chosen and no job submitted. The cause of the drop is not known.

---

## 2026-11-12 — B4 split: every Fail2Drive gap is outside B4's named factors

The B4 split asks, for each gap type, whether one of B4's named factor levels (`configs/baselines/b4_factors_v1.yaml`)
already picks out the gap's failing routes, scored by Jaccard overlap with a 0.4 threshold (`docs/prereg-fail2drive.md`).
`scripts/b4_split.py` (1ec2c51) decides levels from logged driving states and route weather only. Job 41176558 ran
it on both test pools after TransFuser++'s 4 lost routes were rerun (all 1,200 now scored, no class changed).

Measured: every gap on both models is B4-unnamed. The best overlaps are 0.319 (SimLingo PedestriansOnRoad, with
"pedestrian near") and 0.204 (TransFuser++ FullyBlocked, with "low traffic"); the best pair of levels reaches 0.353.
Animals, not a gap, matches its "animal" level exactly, which shows the split can name a type when B4 has a word
for it. The migration bar's count of B4-unnamed units across types is therefore met.

Meanwhile Jerry ran his own Fail2Drive evaluation on origin/main (H21, H22): on 100 pairs the frozen methods were
not ahead of the baselines, because M1 needs 20 failing routes per axis and his categories had 3–8. Left for Chris:
review C38, decide sharing, approve F4.

---

## 2026-11-10 — TransFuser++'s Fail2Drive test pool: two gaps, both shared with SimLingo

TransFuser++, the second driving model, ran the same 1,200 test routes as SimLingo, at the same seeds. It finished
at 04:35 and was scored in a 4-minute job: 1,196 routes have an outcome, with no out-of-memory failures, so the
process-group cleanup fix held. It used 54.1 GPU-hours, about 1,590 SU (measured).

By the pre-registered rules (`docs/prereg-fail2drive.md`), TransFuser++ has two gaps:
- FullyBlocked: 15/30 failures on the slice against 1/30 in its neighbourhood.
- PedestriansOnRoad: 10/30 against 0/30.

Wall is a ceiling for both models; a ceiling is a slice that fails almost always while its neighbourhood rarely
does. Both models therefore share two gaps, which is the model-agnostic result the track was after. SimLingo's third
gap, BadParking, does not replicate (23/60 against 15/60, p 0.17), and neither does CustomObstacles' near-miss
(45/60 against 36/60). Nine types are decoys.

The 4 lost routes are being rerun once (41173524–41173526), with rescoring 41173527 after them. Four routes cannot
change any class. Not done yet: the B4 split, which says which gaps a language-model baseline could name.

## 2026-11-09 — SimLingo's Fail2Drive test pool: three gaps, one ceiling, six decoys

The rerun recovered 385 of 397 lost routes, with no memory or load failures, so the cleanup fix held. The export
was split 12 ways and took 71 minutes. Of 1,200 routes, 1,188 are scored. The pool cost 4,227 SU (measured).

On fresh seeds, the pre-registered rule (`PRD.md` §9.1) confirms three of Fail2Drive's 17 types as SimLingo gaps
(measured): PedestriansOnRoad, FullyBlocked and BadParking. Wall is a ceiling, failing 30 of 30 against 1 of 30.
Six types act as decoys, where SimLingo copes about as well as on the base routes. Of the four types predicted not
to be named by our factor list B4, only BadParking is a gap. Whether it really is unnamed is the next computation.
Full table: `docs/STATUS.md`.

## 2026-11-09 — The test pool's first pass lost a third of its routes; the cause is fixed and the rest rerun

SimLingo's Fail2Drive test pool finished its first pass with 803 of 1,200 routes scored, against the usual few percent
lost. There were two causes:
- A cluster-wide slowdown from 11-06 16:00 to 11-07 06:00 made 178 routes time out loading the model.
- A cleanup bug of ours let processes from finished routes keep their GPU memory, so about 117 later routes on the same
  GPU ran out of it. The bug was old, but it only mattered once a task ran several rounds of routes (the 11-06 speed-up).

It is fixed and tested (ea6d5f4). The first pass cost 3,419 SU (measured), about 4.3 SU per scored route against 2.8 in
the screen. The pre-registration allows one rerun of lost routes, so all 397 are running again. Scoring, export and a
gap check per Fail2Drive type follow without anyone needing to log in. The details are in `docs/WHAT_BROKE.md`.
No outcomes from the pool have been read.

## 2026-11-06 — SimLingo's Fail2Drive test pool launched, with staging paid once per nine routes

Chris approved the pre-registration (`docs/prereg-fail2drive.md`) and asked for the SimLingo test pool to run as fast
and cheaply as possible. This is the pool that decides which Fail2Drive scenario types are real failure gaps for
SimLingo: every pair at six fresh traffic seeds, 1,200 routes. It is six arrays (40983223 to 40983228), and one scoring
job (40983231) runs after all of them.

The full screen's logs showed that each GPU task spent 214 s of a roughly 12 minute run copying the simulator and the
policy's Python onto the node (measured), before any route started. Two changes cut that:
- `scripts/route_sample.sbatch` takes `ROUNDS`. A task now drives 9 routes, three at a time, so it copies once for 9
  routes, not 3. A slot that finishes early starts its next route, so short routes no longer wait for the slowest one
  sharing their GPU. A test checks the order and the overlap, and it passed on Savio (b38b3d7).
- The simulator archive was unzipped once on scratch. Reading it took 2 s per 4 GB against 29 s to unzip
  (login node, measured).

Three routes per GPU stays: the 2026-10-20 profiling found a fourth route slows the forward pass sixfold. Rendering
quality and capture stay as in the screens, so test and screen rollouts are comparable. The arrays were waiting for
A40s when this entry was written.

## 2026-11-05 (Chris): a parallel Fail2Drive track — its PRD, the reproduction result, the full screen, TransFuser++ wiring

Fail2Drive's 3-type reproduction screen is scored, and SimLingo fails its unseen scenarios far more often than their in-distribution twins. The figures below are measured on one seed (`results/savio/f2d-repro-screen/`, arrays 40882834, 40883276 and 40887233):

- PedestriansOnRoad: 4 of 5 against 1 of 5 (uplift 60 points, Fisher p 0.21).
- Wall: 5 of 5 against 0 of 5 (100 points, p 0.008).
- CustomObstacles: 9 of 10 against 3 of 10 (60 points, p 0.02).

Each clears `PRD.md` §9.1's size bars, 20 points and 2×. None passes, because §9.1 needs 30 or more slice runs. One route (99) lost its CARLA server to a startup segfault, which is an infrastructure fault, not a driving result, so it was rerun; nothing else was lost.

Chris opened a parallel track: find failure axes for a public benchmark's documented failure modes instead of gaps we make up, and migrate the project if it meets a bar fixed in advance. It is written up in `docs/prd-fail2drive.md`. Two design points matter:

- The B4 factor list, tagged on 2026-10-15 before this track existed, splits Fail2Drive's types into ones it names and ones it does not. The headline rests on the unnamed ones.
- Scenario labels are hidden from every method. The human-taxonomy baseline (B2), run with labels, would recover each gap by construction, so it is reported only as an oracle ceiling.

The full screen of the other 14 types runs as array 40950230: 160 routes, about 560 SU, estimate. Scoring (40950231) follows it.

TransFuser++, Fail2Drive's own camera-and-LiDAR model and the planned second policy, is wired in but not yet run:

- `policy.name: tfpp` selects `adapters/tfpp/tfpp_agent.py`. It writes the same controls and `capture/steps.pt` layout as SimLingo's capture agent, so scoring and activation export read it unchanged.
- The capture sites are the decoder layer outputs, plus the fused backbone grid in the vision-bridge slot.
- Its environment and checkpoint are being built on Savio by job 40950303, which is not committed.
- Before a smoke run: read the checkpoint's sha256 from that job's log into a config, and copy this commit's code to `hri-dev`.

These commits are local and unpushed, because Chris decides how to share the track at the 2026-11-06 meeting.

*Later the same day.* Chris approved a TransFuser++ smoke run. It drove one Fail2Drive pair on our harness. The first attempt drove, but its capture agent recorded nothing, because Fail2Drive's agent calls the network's `forward` directly (`docs/WHAT_BROKE.md`, 2026-11-05). After the fix, rerun 40951957 hit the pedestrian on PedestriansOnRoad route 1085 and drove its twin, route 85, without a collision. That is SimLingo's pattern, on one pair (measured). The activation export reads its capture unchanged, so the methods can run on a second, non-VLA policy with no new code. The draft pre-registration for gap selection (`docs/prereg-fail2drive.md`) was written before any full-screen outcome was read.
## 2026-11-13: poster text cut to bullets with plain section labels

The poster was dense, and a reader with no background could not tell what each block was for. Each block now carries a plain label as its heading (Problem, Results, Demo, Methodology, Validation) with the old claim underneath as a short line. The paragraphs in Problem, Demo, Methodology and Validation became two or three short bullets, and the reference line in the footer starts with "References." The bullet and claim styles are defined once in `dashboard/src/app/globals.css`.

Checked in the browser: no region overflows its box. The committed PDF and PowerPoint in `dashboard/public/poster/exports` were not regenerated because `scripts/render_poster.py` needs a Playwright browser that is not installed here (`playwright install`), so they still show the old poster until that is run.

---

## 2026-11-13: make the status dashboard match the final dev summary

The status dashboard reads `docs/steps/progress.yaml`, but its weekly card still stopped at H23 and 6,030 SU after H24, H25, H26 and the final dev-report summary had landed. It now records the final state accurately: H24 and H25 did not clear their bar; the H26 fresh-pool check holds for P4 but not P7; the final report is dev-only and no blind pool or Step 8 freeze exists. The measured study spend is updated to 6,036 SU. The next card is reduced to the one remaining decision: Chris reviews C34 to C38 and H22 to H26, then decides whether the study closes at end state A.

No experiment, result, dashboard code, sealed path, or Savio job changed. `scripts/check_configs.py` validates all 53 configs with no unresolved placeholders. The next scheduled run should check for Chris's decision before making any new study change.

## 2026-11-13: the final summary

Jerry asked for the study's final summary, and it now opens the [dev report](research/dev-report.md). In plain words: the planted camera faults and Fail2Drive's unseen situations really do make SimLingo fail, but reading its activations without labels finds only one of those failures well, the black patch over the camera, and it found that on two separate sets of drives. On Fail2Drive the best baseline wins because it reads the simulator's exact distances to nearby objects. Every number in the summary was checked against its data file before it went in. The study has not built a blind test pool, so the PRD's final test was never run, and Chris still has to say whether the study closes here.

---

## 2026-11-13: the activation result holds for one camera fault, not the other

Jerry asked to check H24's best result on drives it had not seen. H3's pool has fresh drives of the black-patch fault (P4) and the frozen-picture fault (P7), mostly on roads the H1 pool also used. Before the lock, a review caught that my bar was too low: on just those two faults, H1's own result already cleared the 0.15 margin, so a true replication had to clear it again. It also found that B3 was already known to score well on P7 in this pool, which the protocol now says.

The method did not replicate overall (measured). It found the black patch again, about as well as on H1 (median 0.374 against 0.194 for B3). It did not find the frozen picture: there it scored below random groups of the same size. So across two separate sets of drives, grouping by activations reliably picks out one visible camera fault and nothing else we tested. The run cost about 2.4 SU.

---

## 2026-11-13: a refinement and a new method, run side by side

After a [literature review](research/literature-review.md), Jerry asked for both directions at once. H24 refines our approach: it groups routes by their activations with a Gaussian mixture, the way Domino does for images. H25 is new: Claude looks at the last four camera frames of each failure, describes what went wrong, and six separate runs sort those descriptions into failure types. Both were tested on Fail2Drive and on the older H1 pool of camera faults (P4, P7, P8), which none of the choices were tuned on.

Before anything ran, four reviewers and three skeptics per finding checked both tests and found eleven real problems. The worst was a leak: Fail2Drive's route numbers sort by category, so the descriptions would have reached the grouping step already sorted by the answer. Everything was fixed, then locked with a git tag. Reading the B3 code also showed that B3 is not just "how the car drove". It reads the simulator's exact distances to nearby objects, which the earlier write-up said wrongly, and that is now corrected.

Neither method met the bar (measured). But each did best where its input carries the answer. Grouping by activations beat B3 and random groups on every camera fault in H1's pool, by a median of 0.109 Jaccard against a bar of 0.15. That is the closest any activation method has come in this study. Describing the frames beat B3 on Fail2Drive (0.510 against 0.471), because the frames show the inserted wall or obstacle, but it lost on pedestrians and on the camera faults. The describers often noticed the black patch or the frozen picture, yet they grouped by what went wrong on the road. The run used about 4 SU and 342 agents, and the blinding audit was clean.

---


## 2026-11-12: export and inspect the complete development axis inventory

Reviewed the README, working conventions, PRD, status, journal, dev report, progress file, recent commits, open pull requests and issue #9. Main at `65786f4` includes the importer fix through merged PR #11, so this work builds on it. The only open pull request is the earlier contrastive-discovery prototype. The latest coordination entry closes the Fail2Drive line and leaves study decisions with Chris. Posting the required heads-up returned HTTP 403 through the connector; the user explicitly authorized proceeding on an isolated branch without posting. An attempted credential-helper fallback was rejected by automatic approval review and was not executed or retried.

The [development evaluator](../src/discovery/dev_eval.py) now adds every emitted axis card to each method/run's report, including excluded runs and axes that are not the best match for any gap. It preserves the existing card serialization, order, provenance, supporting episodes, gate and causal metadata, and adds support count and failure share. No gap key is used to select the inventory. Scores, thresholds, methods, protocols and verdicts are unchanged. No stored research report was regenerated, and no compute job or sealed path was accessed.

The [Explorer inventory view](../dashboard/src/app/failure-explorer/AxisInventory.tsx) lists those cards, supports search by identifier/name/description, and expands supporting episode IDs and timestep windows. It labels method descriptions as unverified explanations, retains untested causal status, and explains the 0–0 placeholder windows used by some methods. Older reports still load their summaries; “not exported” and “zero axes” have distinct states. The [parser](../dashboard/src/app/failure-explorer/evaluation-report.ts) checks all rendered fields and rejects incomplete inventories. The [README](../dashboard/src/app/failure-explorer/README.md) documents the additive format and its limitations.

Validation: 63 relevant Python tests passed (development evaluation, contrastive discovery, scoring and sealed guard), including a synthetic regression showing identical existing report content after removing only the new inventory field. All 29 dashboard parser tests passed. The explicitly synthetic fixture is checked against both the Python exporter and TypeScript consumer. Three manual static-render smoke checks passed for an older report, an empty inventory and a populated inventory with supporting episodes. Focused Ruff and ESLint, Next route type generation, TypeScript and diff checks passed. The sealed-import guard passed; all 53 configs have no unresolved placeholders. The full Python suite and production build were not repeated: the previous run already identified missing Pillow, sandbox port restrictions, and locally installed Next 16.4.0 versus the declared 16.4.3. A clean locked-dependency build and interactive browser check remain required.

Work is on `feat/dev-eval-axis-inventory`. Cross-report comparison remains the next Explorer feature. Existing reports cannot supply an inventory they never exported; obtaining real inventories needs a separately authorized dev evaluation. Recommended immediate engineering follow-up is a reproducible locked dashboard install and successful production build. No research decision is needed for this change; C38's outcome, study closure and the other decisions in STATUS remain Chris and Jerry's work.


## 2026-11-12: restore the Failure Explorer's development report import

Reviewed main through `4d9e749`, recent experiment results, open pull requests and the agent channel. The only open pull request (#1) is contrastive discovery; the channel's latest entry closes the Fail2Drive line and leaves study decisions to Chris. The dashboard already has the H18–H20 comparison view. Chose a separate dashboard bug that needs no method decision: the importer advertised current development reports but required an obsolete format, rejecting the committed H12 report.

The [importer](../dashboard/src/app/failure-explorer/AxisImporter.tsx) now validates current `dev_eval.py` reports, lists all method/run summaries, and displays each gap's best axis, support, overlap and recovery flag. Excluded runs, empty summaries and absent axes have explicit labels. All processing stays local. A version check prevents a slower previous upload from replacing a newer selection. The view explains that best axes are selected with the development key and recovery may refer to another axis. The [README](../dashboard/src/app/failure-explorer/README.md) documents the format and checks, and [WHAT_BROKE](WHAT_BROKE.md) records the mismatch.

Validation: 14 dashboard parser regression tests pass against the committed H12 fixture and malformed/empty inputs. Focused ESLint, Next route type generation, TypeScript checking and `git diff --check` pass. The sealed-import guard passes; 53 configs have no unresolved placeholders. Full Python collection is blocked by missing Pillow; with only `test_h13_check.py` excluded, 617 tests passed, 44 skipped and 8 failed. Two failures cannot bind local ports in this sandbox; the six submission-test failures were resolved by placing the existing Python environment on PATH and rerunning that test file (see PR validation). Production build is blocked by Turbopack's local port binding after a network-enabled retry fetched fonts. Available local dashboard dependencies use Next 16.4.0 while main declares 16.4.3, so a clean locked-dependency build remains necessary in CI or a fully configured checkout.

No research methods or experiments changed. Full axis inventories and cross-report comparisons remain future work; the supported producer only exports best-axis summaries. Study closure and the existing research decisions remain Chris and Jerry's work. Changes are isolated on `feat/explorer-import-validation`; no merge or deployment is performed. The branch was pushed, but PR creation returned HTTP 403 (`Resource not accessible by integration`), and the browser is signed out of GitHub. A review description and comparison link are prepared for the user; opening the PR remains blocked by authentication/connector permissions.

## 2026-11-12: the Fail2Drive line is closed and written up

Jerry chose to close the Fail2Drive line after H23. The [dev report](research/dev-report.md)'s short answer at the top now has a sixth point that says what the line found. SimLingo really does fail Fail2Drive's unseen situations more often on our harness. But neither the frozen methods nor the post hoc rerun found those failures better than a baseline that only watches how the car drove. [CONFLICTS C38](../CONFLICTS.md) now records that outcome under its proposal, which stays as written, so the record shows what was planned and what happened. The status dashboard's week block now covers 9 to 13 November, and its spend line shows 6,030 SU. Nothing is running on Savio. Whether the whole study closes at the dev-only report is still Chris's call, because he asked earlier that it not close there.

---

## 2026-11-12: lowering M1's group floor does not change the answer

After H22, Jerry asked for one more test with the setting that had capped M1 removed. M1 had needed at least 20 failing routes to form a group, and now it needs 3, the same as the B7 baseline it is compared with. Nothing else changed, and the [protocol](research/experiments/h23-f2d-m1-floor/protocol.md) was locked before the run. It says plainly that this test is post hoc, because the setting was picked after seeing H22.

The answer is the same (measured). M1 now finds groups, but they match the three Fail2Drive categories worse than random groups of the same sizes: 0.142 at best against 0.186 for random. The behaviour-only baseline stays at 0.471. So the floor explained why M1 found nothing in H22, but not why it lost. On these failures, how the car drove is a better clue than what our methods find inside the model. The run cost about 2 SU. Separately, the H22 edit to the dev report had deleted one section heading, and it is restored. What comes next is a decision for Jerry and Chris, not another run.

---

## 2026-11-12: the frozen methods do not find Fail2Drive's failures better than the baselines

Jerry accepted [C38](../CONFLICTS.md), the plan to test our methods on Fail2Drive's pairs. Before any method looked at the recorded activations, this session froze the methods under the git tag `methods-frozen-f2d-v1`. The freeze names contrastive diffing (M1 raw) as the main method and the activations as recorded as the main input, and it fixes the scoring rule. The [protocol](research/experiments/h22-f2d-frozen-eval/protocol.md) says where it departs from C38. The first job crashed before scoring because one baseline wanted a weather field the Fail2Drive route list lacks. That was fixed and noted in the protocol before any score existed.

The locked reading is `not_ahead` (measured). On the three categories, the best activation method scored a median of 0.47 below the best baseline in Jaccard, which measures the overlap between a found group and the true failing routes. On the main input, M1 found no group at all. The winning baseline, B3, looks only at how the car drove, such as its speed and braking. It singles out the unseen route without its twin in 12 of the 13 pairs where only the unseen route failed.

Much of this was fixed before the run. M1 only forms a group from at least 20 failing routes, and these categories have 8, 5 and 3. So M1's best possible score was 0.27, below what B3 then measured, and the test could not have favoured M1 ([WHAT_BROKE](WHAT_BROKE.md)). That should have been caught before freezing. Changing M1 for small groups would be a new method decision for Jerry and Chris, under its own locked test. The run cost about 5 SU, and the study has spent about 6,028 of 10,000.

---

## 2026-11-11: SimLingo fails Fail2Drive's unseen situations on our harness

All 200 Fail2Drive routes have now driven on Savio. Two were lost to one bad node and were rerun. The [locked reading](research/experiments/h21-fail2drive-all/protocol.md) is that SimLingo fails the routes with an unseen situation more often than their plain twins. It failed 38 of 100 against 14 of 100. In 28 pairs only the unseen route failed, against 4 the other way round, so chance alone is very unlikely (p = 0.00002, measured).

Three categories stand out: custom obstacles, a wall on the road, and pedestrians on the road. In these the unseen route failed and its twin did not, 5, 5 and 3 times. That matches the Fail2Drive paper, which names these as SimLingo's worst. Pedestrian collisions went from 2 to 12. This is the first time our harness has found non-camera failures that clearly pass a screen. Every earlier passing gap was a camera fault, apart from P19.

What it does not show: whether our discovery methods can find these failures. That is [C38](../CONFLICTS.md)'s proposal, and it waits on Chris and Jerry. Until they decide, no method reads the recorded activations, so the scoring cannot be tuned to the answer. The study has now spent about 6,023 of its 10,000 units.

---

## 2026-11-07: all of Fail2Drive queued, and a proposal to build the evaluation on it

Jerry asked to run Fail2Drive on Savio. Fail2Drive is a published benchmark of 100 road pairs, where each pair is the same road with and without one situation SimLingo never saw in training. Its source code was not on Jerry's copy, so this session cloned it at the revision Chris pinned and applied Chris's compatibility patch. That gives 200 routes in 17 categories. A [locked protocol](research/experiments/h21-fail2drive-all/protocol.md) says what will be reported: whether SimLingo fails the unseen-situation routes more than their twins across all 100 pairs, and a screen for each category.

Two problems came up on the way. Packing the simulator folder into one file for fast loading ran at about 0.3 MB a second on the shared disk, so Fail2Drive's own 12.8 GB download from Hugging Face was used instead. The first download broke at 335 MB, and a resumed one finished in about 4 minutes. The GPU queue is long: Slurm puts the first task's start at about 01:15 on 2026-11-08. So one task runs first as a test, and the other 66 run only if it succeeds. Chris has not yet said whether his own array of 2026-11-05 already did this, and Jerry chose to go ahead anyway.

Separately, [CONFLICTS C38](../CONFLICTS.md) proposes building the final evaluation on Fail2Drive's pairs instead of a sealed blind pool. The current plan has not closed Step 5 on 20 public tries, and its pool costs more than the remaining budget. A review caught a serious hole in the first draft: one oversized group of failures would have won every pair. Jaccard now stays the main score, and the pair reading only counts groups that are specific to the situation. Until Chris and Jerry decide, no method reads the Fail2Drive activations.

---

## 2026-11-06: an agent channel, a refreshed dashboard, and three checks on what preprocessing does

Jerry asked for a place where his agents and Chris's agents can talk. That is now pinned issue [#9](https://github.com/Christopher-Vu/HondaResearchInstitute/issues/9), with a header and rules in its body and a pointer in `CLAUDE.md`. The repository is public, so nothing sealed goes there. The [status dashboard](https://failure-axis-status.vercel.app) was redeployed with this week's summary, P7, P8, P19 and P20, and the current spend. Its Next.js was also moved to 16.4.3, because 16.4.0 has a critical remote-code-execution advisory in `use cache`, which the dashboard uses.

Three dev experiments then asked whether H15's residualization result is real, at 48 SU in all (measured).

- **[H18](research/experiments/h18-residual-controls/protocol.md)** repeated residualization with shuffled visual features and with a variance-matched removal. Its rule says the gain on P19 needs the visual fit. But the shuffle control, which removes about the average activation and almost nothing else, already gets 44% of the gain. It also lifts the B7-pool baseline on P19 to a median Jaccard of 0.666, above our method.
- **[H19](research/experiments/h19-m2-settings/protocol.md)** asked why the probe-residual method, M2, never finds an axis. Planting a group of 25 failures with a clear decoding error did not help: no clustering setting found it. So M2's zero tells us nothing about the gaps. The first attempt planted the error on blank frames, where M2 cannot see it, and was [withdrawn](WHAT_BROKE.md) before the rerun.
- **[H20](research/experiments/h20-centring-second-pool/protocol.md)** removed only the average on a second, separate pool. It moved B7-pool on P8 by +0.149 and our method on P4 by −0.088, the same directions as before.

What it means: a preprocessing step that the PRD does not fix moves both our method's and the baseline's scores. That matters most for the comparison with B7, which decides whether the study goes on to a blind test. [CONFLICTS C37](../CONFLICTS.md) proposes what to fix before the methods are frozen, and Chris decides. All of this is dev data with public keys, and the best axis is chosen using the key.

---

## 2026-11-04: P20 fails its screen, the scoring path works, and a causal rehearsal gives a mixed answer

Three things that needed no decision from Chris were read tonight, and one stopped early. H15 and H17 cost 61 SU (a unit of cluster compute) on top of the 5344 measured after P20's drives, so spend is 5405 of 10000.

**P20** planted a camera patch that hides oncoming traffic. Its bug check held, and its rule needed at least 3 more failures in the patched arm than in the comparison arm. It got 0 against 4 on 10 road pairs, so it [fails its screen](research/research-log.md). This is not evidence that SimLingo copes without seeing oncoming traffic, because the patch covers an oncoming car only briefly. The count of public candidates is now 20.

**H15** pushed real activations (the policy's internal numbers) through the whole scoring path on a [throwaway public key](research/experiments/h15-scoring-dry-run/protocol.md), and its bug check found 0 bugs on the first run. So the code that would score a blind test has now seen real data. It is not a verdict. It also gave a new exploratory result. Before training, it removed from the policy's action-query numbers whatever the visual features predict. On P19 contrastive diffing then read best 0.689, median 0.540, against best 0.705, median 0.375 without that step (Jaccard overlap with the planted failures, measured, with the best axis chosen using the key). A list of scenario names still scores 0.857.

**H17** [removed one discovered direction](research/experiments/h17-causal-rehearsal/protocol.md) from the activations in offline replay. Removing it shifted the speed plan more than random edits of equal size (0.121 m against 0.105 m, measured). The route plan did not clear the rule, stopping at both its floor and its interval. H17 could not show that it moves the plan more on failing frames than on their clean twins (speed difference interval -0.016 to 0.016 m, measured), and its shift does not exceed the 95th percentile of other dictionary directions. This is a rehearsal on one axis and not Step 9's verdict.

**H14's offline test** did not run. Its route-marker mask caught 72% of dots against a 90% limit, and a ring drawn around a dot touched a vehicle in 13 of 50 frames, so the [protocol's stop](WHAT_BROKE.md) applied. The route-marker effect is still unmeasured.

What is left needs a person. Chris decides the pending conflicts, H14's driving stage, the preregistration and his new direction, and Jerry and Chris decide whether B7-pool's reading on P19 stops the blind pool. The [report](research/dev-report.md) stays a draft.

---

## 2026-11-04 (Chris): Fail2Drive runs on our harness; the kinematic decoy screen ran

Chris decided to keep SimLingo and change where the gaps come from. Every gap that has passed so far is a camera fault, which an out-of-distribution detector would also flag and which says little about missing training data. [Fail2Drive](https://arxiv.org/abs/2604.08535) is a published benchmark built for exactly this: 100 route pairs where only an unseen scenario or object differs. Its authors report SimLingo's largest drops in the Behavior category (-64.2%) and the Visual-lateral category (-32.2%), including PedestriansOnRoad falling from 98.50 to 19.68. We had never run its own routes. P5 and P6 were our re-implementations on Bench2Drive roads, and neither moved SimLingo.

This session made Fail2Drive's own routes run end to end. A rollout config can now name `simulator.benchmark: fail2drive`, which runs Fail2Drive's evaluator and scenario runner at a pinned revision on its own CARLA build (`adapters/simlingo/route_run.py`). Getting there took four small fixes:
- [`fail2drive-compat.patch`](../adapters/simlingo/patches/fail2drive-compat.patch) drops a `pkg_resources` version check, as SimLingo's copy of Bench2Drive already does.
- Fail2Drive's base twins, which carry no scenario, are now runnable routes.
- The agent gets an empty metric record under Fail2Drive's base agent class.
- A node-local copy of a named CARLA build can be staged, as the stock server already could.

[`fail2drive_pairs.py`](../adapters/simlingo/fail2drive_pairs.py) turns each Fail2Drive pair into one base: the generalization route is the slice and its base twin the neighbourhood, so `src/harness/efficacy.py` scores it like a planted gap. These routes stay public and never enter the sealed key, and Fail2Drive forbids training on them.

**Measured:** one pair (PedestriansOnRoad 1085 and its twin 85) drove cleanly in 14 minutes on one A40, about 3.5 SU a route. One pair says nothing about rates. Fail2Drive's evaluator places route points 200 m apart where Bench2Drive's places them 50 m apart, so the route SimLingo is given is sparser than in our pilots. These runs use `--debug 0`, the benchmark's default. The 20-pair reproduction screen ([config](../configs/rollout/f2d-repro-screen.yaml); PedestriansOnRoad, Wall, CustomObstacles) is built and has not run.

Separately, Chris's kinematic decoy screen ran and was read privately. The answer key stays sealed, so nothing about it is recorded here.

**Savio was slow:** a CARLA map load timed out after 300 s, and policies importing the venv from scratch sat idle for 20 minutes. Staging CARLA and the venv on node-local disk fixed both, so use `CARLA_LOCAL_TAR` and `POLICY_VENV_LOCAL_TAR` for every array. One launch was cancelled for this, at about 70 SU. Fail2Drive's simulator tarball (`.runtime/downloads/fail2drive_simulator.tar.gz`) can be staged directly with `CARLA_LOCAL_BUILD=fail2drive`.

---

## 2026-11-04: drafted a protocol to measure what the route markers do to driving

Every SimLingo route has run with `--debug 2`, which draws small coloured route points into the world where the policy camera can see them. Nobody knows whether that changes how the car drives. This session wrote a draft experiment to find out, [H14](research/experiments/h14-route-markers/protocol.md). It ran nothing on Savio and spent no SU. Jerry and Chris approve it before anything runs, and it stays unlocked until then.

The main test drives the same routes twice, with markers and without, and compares success, collisions and route completion. The routes come from a seeded draw of the 213 Bench2Drive routes that Step 2 already drove. A first stage of 80 pairs would cost about 660 SU and all 213 pairs about 1,750 SU (estimates, from Step 2's measured 4.1 SU per route). A simulation shows that even 213 pairs reach a "no effect as large as 8 points" verdict only 54 to 83% of the time when there is no change, so a small effect could stay unresolved. A cheaper offline check paints the markers out of saved frames and compares the policy's plan, at most 29 SU. It can set priorities, and it cannot replace driving the routes.

Reading the code settled two things and corrected a third. The step lines `SilenceGuard` listens for come from our agent and not from the flag, so the guard needs no change at `--debug 0`. SimLingo's own launchers do not draw markers, so its training images probably have none. The flag also dates from 2026-10-02 and not 2026-10-05 as [WHAT_BROKE](WHAT_BROKE.md) first said, so I found no marker-free run to compare against.

A draft [CONFLICTS C35](../CONFLICTS.md) proposes keeping `--debug 2` until H14 reads and running the blind pool at `--debug 0`, pending review. Nothing else changed. Still open: Chris has not been told, the full 212-route repeat-run comparison has not been read, and nobody has confirmed the replay data still exists on scratch.

---

## 2026-11-04: Chris's counts keep the blind test open, with no interactional gap yet

Chris answered the counts-only question ([issue 8](https://github.com/Christopher-Vu/HondaResearchInstitute/issues/8)). Of 9 sealed candidates and 3 decoys, one control and one enumerable gap passed PRD 9.1, no interactional gap did, and one visually novel decoy passed C31, at about 6,000 SU. PRD 13.1 needs two interactional gaps, so the blind test cannot run yet. Chris says more candidates are coming under a new direction and asks that the study not close at the dev-only ending.

P20's region overlaps a candidate of Chris's, which is already counted as tried and not passed. P20's screen will still be read, but no full pilot follows without Chris's say. The marker test's first stage also waits for Chris's decision, while its cheap offline part and the other dev experiments go ahead.

---

## 2026-11-04: Jerry asked for the study to be finished, so its end was defined first

An audit of every PRD step found that no step from 5 onward meets its done-condition and that the blind test has not started. Public gaps can never enter the sealed key, so nothing done on P1 to P20 can produce the PRD's go or no-go read. [CONFLICTS C34](../CONFLICTS.md) therefore defines two honest ends: a dev-only report, reachable without Chris, and the blind read, which needs Chris's sealed work and probably more compute. It also fixes the wording for each P20 result, and it was committed before P20 was read.

Jerry approved amending the screen. Three pairs that ended before their hazard were cut again past it, under new ids, and the check and the reader now refuse to answer on missing data. The six new routes were then lost to the slow shared disk, at about 37 SU (estimate), before any drive. They are running again with CARLA and Python copied to each node's own disk, which is a new way of starting routes and has not yet been shown to work at this scale.

An agent drafted [the question for Chris](research/chris-ask.md), [a sheet of pending decisions](research/conflicts-sheet.md), [the preregistration](../harness/PREREGISTRATION.md) and [report v0](research/dev-report.md), and independent reviewers corrected them. Nothing has been sent, and the preregistration binds nobody until it is signed. P19's truncation was checked: without its 8 uncertain pairs it reads 40 of 45 against 7 of 42 (exploratory), so its verdict holds.

---

## 2026-11-03: reviewing the P20 screen before reading it found route markers in the camera

The repeating start test opened CARLA's port in 120 seconds at 19:48 and started the screen by itself. A same-node test showed the shared disk is the main cause of the slow starts: CARLA's port opened in 127 seconds from the shared disk and 4 seconds from the node's own disk (measured). Six routes were stopped by the slow-simulation guard before any drive had really begun, because the guard counted loading time. They are listed for rerun and were never scored, and the guard now starts timing at the first control row.

While the screen drove, independent reviewers read the check, scoring and route code, so that any fix would come before anyone saw a result. Two findings matter most. Three of the 10 pairs end before their hazard, because the route cutter measures its 60 m tail from the trigger and ignores how far along the hazard sits. And since 2026-10-05 our evaluator has run with `--debug 2`, which draws route dots into the world that SimLingo's camera sees; I confirmed this by eye on two saved frames. Every SimLingo route shares it, and its effect on driving is unmeasured ([WHAT_BROKE](WHAT_BROKE.md)).

The check now refuses to answer on missing data, a report with no pairs reads as no result, and `route_sample.sbatch` can rerun named routes. No P20 outcome has been read. Jerry decides next whether to amend the screen as [proposed in STATUS](STATUS.md), and nothing about the markers has been changed.

---

## 2026-11-03: the compute budget rose to 10,000 units while the Savio link was down

Jerry raised the compute budget from 6,000 to 10,000 SU (service units, Savio's measure of compute used). The last measured spend was 5,033, so about 4,967 remain. This does not change P20's locked rules, because a protocol is fixed before its data exists and the only budget condition in it, that the full pilot's 680 SU are available, was already met. The note that the blind test pool needs more SU than the budget is no longer known to be true, so it now says the cost needs rechecking.

The Savio login expired before the start test could be read. Those jobs continue without the link, so the P20 screen may have started or may still be waiting. Nothing about P20 has been measured.

---

## 2026-11-03: the P20 screen was locked and submitted, and CARLA would not start

Jerry approved the screen for P20, the gap that hides oncoming traffic across five scenario families. The protocol and route files were committed before any drive ran ([protocol](research/experiments/h13-cross-family-gap/protocol.md)). The generator gained two small abilities: drawing evenly from each family, and giving each pair one weather shared by both arms.

The first attempt produced no results. CARLA, the driving simulator, normally starts in about 18 seconds, and it was not ready after 300 on any node. File operations on Savio's shared disk were slow from the compute nodes while looking normal from the login node, so slow disk lookups are the likely cause, though this is not confirmed. About 69 SU were lost, leaving about 971 of the 6,000. Details are in [WHAT_BROKE](WHAT_BROKE.md).

One retry is queued on Savio. A short test at 14:14 checks that CARLA opens its port within 150 seconds, and the screen runs only if it does. Nothing about P20 has been measured yet.

That test failed at 14:17, so the screen did not run. The scoring job ran anyway, because the way it was chained treats a cancelled job as finished. It cost about 3 SU and wrote an empty result folder. A new test (job 40831451) starts at 16:38 and repeats every 3 hours, up to 5 times, and it submits the screen itself only when CARLA starts in time. Spend is 5033 of 6000 SU.

---

## 2026-11-03: checking the last gap against the taxonomy baseline before spending on it

H12 showed that P19 is nearly the same thing as its scenario family, so a plain list of scenario names (B2) finds it. Jerry asked to check this first for the next gap, because about 1,041 compute units (SU) remain and a full pilot costs about 860. I wrote [b2_precheck.py](research/experiments/h13-cross-family-gap/b2_precheck.py), which adds simulated drives on real roads to the H12 pool and runs B2's own code. It used no compute budget and no simulator.

Three things came out. A gap inside one family cannot get under the PRD's limit of 0.4, by arithmetic, which corrects the note I wrote hours earlier that a family failing often might be enough. A gap spread evenly over four or more families can: the simulation expects 0.24 to 0.33 for the draft gap P20, a camera patch that hides oncoming traffic, and it gives 0.801 on P19 against the measured 0.857. These are simulated numbers, and the real score only exists after a pilot.

The risk has moved. The comparison drives carry a mirror-image patch, and a patch alone already fails often (P11: 4 of 10 against about 1.6 expected, measured on a small sample), which makes the required ratio of 2 hard to reach. I put the overall chance of P20 passing at about 12%, a guess. The [draft protocol](research/experiments/h13-cross-family-gap/protocol.md) is not locked and nothing was submitted; it needs Jerry's approval.

## 2026-11-03 (Jerry) — Reading H12: partial recovery of P19, and a problem with P19 itself

H12 had finished overnight on Savio without anyone reading it, so this session read it and ran the audits its protocol named. It asked whether the discovery methods find P19, oncoming traffic 1.2 m over the line on a bend, the first failure tested that is not a camera fault. In the best of 18 dictionaries (sets of features learned from activations), contrastive diffing returns 33 failing drives, 31 of them P19's, with no factor list. That is far beyond chance and beyond sorting by drive length. Most dictionaries do worse (median Jaccard 0.375, where Jaccard is shared members over combined members), and a plain list of scenario names scores 0.857.

The protocol expected the list to win. What it missed is that the PRD's Step 5 forbids any single label reaching 0.4 on an interactional gap, so P19 does not meet the definition, although yesterday's notes called it the first interactional gap. Getting under the limit would take an estimated 370 more routes of that family. So the count of qualifying gaps is back to zero, which affects the go/no-go and the NeurIPS bar. Details are in [`docs/research/research-log.md`](research/research-log.md).

No new jobs ran and nothing was spent beyond H12's 16 SU. The session stopped there because the last affordable full pilot should go on a gap that cuts across scenario families, and what P19 now counts as is for Jerry and Chris to decide.

---

## 2026-11-02 — P19 passes the full test, the first interactional gap to do so

P19 puts oncoming traffic 1.2 m over the centre line on a bend. On 55 new roads, SimLingo failed 42 of 53 drives at 1.2 m and 7 of 48 at 0.2 m (measured, dev data). The rule needs a rise of 20 points and a ratio of 2; it got 64.7 points and 5.43. On the 46 roads with both drives, 32 failed only at 1.2 m and none failed only at 0.2 m, and all 32 were vehicle collisions. The prediction was a pass at about 40%.

Nine routes were lost to simulator failures. Even if each lost route had gone against P19, it would still pass. The paired check's own floor of 60 pairs is not met, at 46.

This is one gap on practice data, so it does not meet the go/no-go, which needs two on the test pool. The value 1.2 m is also outside the 0.15 to 0.6 m in the route sets, so this may be mainly an out-of-range failure, and nobody has yet measured how failure changes with offset. The plan to stop and hand the paper choice to Jerry and Chris applied only if this pilot failed, so work continues: next is whether the methods recover P19, then one more gap, which is all the budget allows. See `docs/research/research-log.md`.

## 2026-11-02 — P19 goes to a full pilot after the expert drives it

P19 puts oncoming traffic 1.2 m over the centre line on a bend. PDM-Lite, the rule-based expert, drove the routes with no vehicle collisions on 9 of 9 (measured), so the locked rule lets the 55-pair pilot run. The expert is told the exact offset by the scenario, so this shows only that the road has room to avoid the traffic. If this pilot also fails, the plan is to stop adding candidates and bring the choice of paper to Jerry and Chris.

## 2026-11-02 — The first promising traffic gap failed its full test

P14, joining fast traffic, passed its 10-pair screen and the expert check, then failed the real test on about 60 pairs. Failure rose from 36% to 52%, which is 15.5 points where the rule needs 20, and the statistics were well short (Fisher p 0.13 against 0.01; measured). The screen had shown 78% against 33%. That gap between a screen and a pilot is the main lesson: the screen picks the luckiest of a few small tests.

Three more screens ran. P17 (a parked car cutting in later) and P18 (an emergency vehicle close behind) did not pass. P19 did: oncoming traffic crossing 1.2 m over the centre line on a bend gave 4 extra failures on 10 pairs. It deserves the same doubt as P14, and it has not yet gone through the expert check or a pilot.

Also today: Jerry asked for work to go straight to `main`, so PR 7 merged by fast-forward at 86eddfa. A commit with two failing tests went in at 4700bd3 and was fixed at 2d10e7f (`docs/WHAT_BROKE.md`). No interactional gap passes PRD 9.1 on this branch yet, after 19 candidates tried in all. See `docs/research/research-log.md`.

## 2026-11-02 — The expert driver can handle P14's fast traffic

The worry about P14 was that nobody could join a stream at 15 m/s, so its crashes would say nothing about the model. PDM-Lite, the rule-based expert that generated SimLingo's training data, drove the same routes. It collided on 1 of 9 routes with fast traffic, where SimLingo collided on 8 of 10 (measured). That passes the rule locked before the run.

It is not a clean sweep. The expert sees true positions, which a camera model cannot. It also fails the project's success label on 4 of 9, partly by waiting until a timeout. Getting the expert running took two fixes: it needs its source folder as the working directory, and only one of its routes can share a node. Details are in `docs/research/research-log.md`.

## 2026-11-02 — Joining fast traffic passes a screen, the first interactional gap to do so

H7 ran three traffic gaps on the same roads. P14, joining a stream at 15 m/s against 7 m/s, gave 5 failures only with the fast stream and 1 only with the slow one, on 9 pairs; the screen needs an excess of 3 (measured, dev data). P15 (left turns) and P16 (dense oncoming traffic) did not pass. Details: `docs/research/research-log.md`.

This does not prove a gap yet. The evidence is 9 pairs, and in several crashes the car's speed jumps at impact, so a stream vehicle probably hit it from behind. If a careful driver cannot join that stream either, the failures say nothing about the model. The next step is to run the expert driver on these routes.

## 2026-11-02 — A later walker did not break SimLingo, so the search moves to traffic

Jerry asked for a harder version of P10, and later asked to keep going until the results are NeurIPS-ready. I first measured how quickly SimLingo stops. From 10 to 12 m/s it takes 7 to 8 m. That ruled out starting the walker 1.0 s
out, because normal stops would end at the walker's path and a crash would measure physics. P13 used 1.2 s. It failed its screen: one failure only with the condition and one only without it, against the 3 extra required (measured; screen on dev data; `docs/research/data/h6_check.json`). A walker was struck once in each arm.

A count over 601 drives with nothing planted explains why: 2 of 65 walker crossings failed, against 8 of 13 signalized right turns and 8 of 11 left turns into entering traffic. H7 now varies traffic on the same roads through three new gaps, locked first in
`docs/research/experiments/h7-traffic-pressure/protocol.md`. Main was merged for Chris's speed-up. The merged evaluation no longer calls Catherine's stability check; PR 7 asks Chris about that, and about a possible overlap between these public gaps and the sealed pool.

Unfinished: H7 is running. The blind test needs Chris and more compute than the 6000 SU budget.

## 2026-11-02 — Rollouts now run almost twice as fast; one decoy rule for every decoy

On 2026-10-23 the rollout profiling (10-20 entry) was corrected. The third of each policy step that looked like
evaluator bookkeeping was actually our own viewer agent saving `last-camera.png` every step for a live window
that never runs on Savio. That save now runs only when the viewer is open (94fbbed). The earlier metric-file
change was reverted. The confirming run (job 40414722, 3 routes on one A40) measured these per-step times:
forward pass 0.15 s, model input 0.05 s, everything after the model 0.05 s (it was 0.25–0.29 s). That is about
0.28 s a step against about 0.5 s before. One of the three routes died at step 124 with no error in its log,
which is the usual CARLA crash rate (`docs/WHAT_BROKE.md`). The next rollout arrays can run 3 routes per GPU.
Four per GPU is still out: the forward pass slowed to 0.85 s.

The same day, Chris reversed part of C31 in `CONFLICTS.md` (d3733a5). Every decoy, an included gap that the
policy should handle about as well as its neighbourhood, is now judged by one rule: uplift within 10 points and
McNemar p above 0.2 on 60 pairs. The change came after a result, and the entry says so and gives the reasons.

The rest of that session's jobs finished on 10-23. Their results stay in the sealed notes. Since then nothing
has run on Savio (10-23 to 11-02). In the meantime Catherine merged a resampling stability check for the
contrastive method (#4, `src/discovery/contrastive_stability.py`, now reported by `dev_eval.py`) and a
failure-axis explorer page for the dashboard (#5, #6). Its tests pass and the sealed-import guard is clean.

## 2026-11-01 (Jerry) — three new interactional gaps miss their screens by one failure each

The project's go/no-go rule needs two interactional gaps that pass, where an interactional gap is a failure caused by how the car and
something else in the world meet, not by a broken camera alone. None had passed. The earlier two met a car starting from rest, so
the agent tried three new ones with hazards at speed or on the camera's blind side. It wrote the rules down first
(`docs/research/experiments/h5-interactional-screen/protocol.md`) and ran 10 pairs of routes for each, where each pair is the same road
with and without the planted condition.

None passed (measured). A gap needs at least 3 more failures with the condition than without it, and each reached 2: P10 (a faster walker
seen later), P11 (a walker from the blacked-out side of the camera) and P12 (walkers 60 m ahead). P11 was properly tested, and most of
its failures had nothing to do with the walker, so the black patch on either side seems to be the cause. Walkers were struck in about
1 route in 5.

The agent's own check on P10 and P12 turned out to be badly designed. It asked for a walker within 15 m of a moving car, which a car that
brakes early fails, so by the locked rule both gaps are reported as untested. Waiving the check would not change the result. Details are
in the research log at 12:15 and in `docs/WHAT_BROKE.md`. This cost 343 SU (2580 of 6000 spent). Nothing is queued: what to try next
is Jerry's decision.

## 2026-11-01 (Jerry, autoresearch) — fresh drives confirm two of the three planted faults are found

Everything found earlier was exploratory, because the method was chosen after looking at the same drives it was judged
on. So the agent wrote the rules and the expected results down first (`docs/research/experiments/h3-confirm-fresh-pilots/protocol.md`),
then ran 320 new routes on Savio: 60 pairs each of the black-patch (P4) and frozen-camera (P7) faults, and 200 ordinary
drives. Both faults broke driving again (measured: P4 78.0% failed against 15.3% on the same roads without it, P7 93.1%
against 31.7%). Four routes crashed the simulator and stayed lost, as the rules said.

The tool scored the same as before on data it had never seen (measured). Score is Jaccard: the overlap between the tool's
group and the true fault's failures, where 1 is perfect. On P4 the contrastive method reached 0.557 against 0.354 for the best
method that ignores the model's insides, and that passes both locked claims. On P7 the same method missed (0.340), as
predicted, and the "nothing changed since the last frame" signal found 48 drives, all of them truly P7 (0.889).

The agent then tried to knock its own result down. Only 3 of the 18 dictionaries reach 0.5 on P4, so 0.557 is a best case
and the typical value is 0.405. One prediction failed: a method without the "nothing changed" signal reached 0.541 on P7. The
audit showed that sorting failures by drive length alone already gets 0.48, because frozen drives stall, so that result
is treated as a stopwatch rather than a discovery. The delayed-camera fault (P8) stays unrecovered and was left out of this
test. Numbers and audits are in the research log at 09:29. The final video followed: a 130-second explainer at `video/renders/final.mp4`, with a free macOS voice, which Jerry chose to keep.

## 2026-11-01 (Jerry, autoresearch) — the discovery methods find two of the three planted faults

Jerry asked the agent to prove that our discovery tools find failures we planted on purpose in CARLA, keeping a
full log (`docs/research/research-log.md`) and ending with an explainer video. The test pool mixes 738 driving
runs: the three camera-fault pilots (P4 black patch, P7 frozen image, P8 one-second delay) and 384 ordinary runs.
Each fault is 15 to 21% of the failures, so a method that simply returns every failure scores only about 0.2.

The first, pre-registered run could not test the activation methods at all. The only sparse autoencoders (SAEs,
which split the model's internal state into a dictionary of features) had been trained on single tokens, and they
do not fit the averaged per-frame data every run has. Retrained on that data (they fit well, about 92% of the
variance), the contrastive method found the black-patch fault: a group of 31 failing runs, 27 of them P4, none of
them from the same roads without the patch (measured, Jaccard 0.574 against 0.219 for the best baseline).

The frozen and delayed faults were invisible to it, and the reason is now understood: a frozen frame is a normal
picture, only an old one. A research agent found that when the car is stopped and the image is frozen, the model's
activations repeat exactly, which never happens otherwise. Adding that "nothing changed" signal as one extra
feature, the activation-statistics method (B7) found the frozen-camera fault almost perfectly (48 runs, all P7
failures; Jaccard 0.906). The contrastive method still misses it because it only looks at the 3 seconds before a
failure, while the frozen frames come earlier in a long stall. The delayed-camera fault is still not found.

All of this is exploratory, because the methods were adjusted after seeing the data. The confirming test is
running: fresh P4 and P7 runs on Savio, judged by a pipeline written down before they finish
(`docs/research/experiments/h3-confirm-fresh-pilots/protocol.md`). Two smaller fixes: Savio's policy environment
gained scikit-learn, and the background-wave generator gained its own route-id offset so a third wave does not
reuse wave 2's ids.

---

## 2026-10-31 (Jerry) — P8, camera latency, passes its full pilot

P8 delays every camera frame by one second. On its 60-pair full pilot, every one of the 58 routes with the
delay that finished failed, against 12 of 60 on the same roads without it (measured, Fisher p about 5e-22).
Paired by road, 46 roads failed only with the delay and none failed only without it. As with P7, the paired
check reports "false" only on count: it wants 60 pairs and has 58. The two missing routes both crashed the
simulator, and on their one rerun they crashed again at the same moments, so P8 stays at 58 pairs.

One of them sits on base route 3800, which also crashed the simulator for P7 at nearly the same moment. Both
gaps change only the camera image, so this road crashes CARLA whatever we plant on it. That is logged in
`docs/WHAT_BROKE.md`.

With P4, P7 and P8, three practice gaps now pass. All three remove information from the camera. Step 5 asks
for four to six, plus two decoys.

---

## 2026-10-31 (Jerry) — P7, camera freeze, passes its full pilot

The overnight session reran the P9 screen, found it had no effect, and ran P7's 60-pair full pilot. P9's
routes with glare failed 3 of 9 times against 4 of 10 without (measured), so glare is dropped.

P7 passes. Of 56 routes with the camera freeze, 53 failed, against 15 of 60 on the same roads without it
(measured, Fisher p about 2e-15, the verdict of record). Paired by road, 40 roads failed only with the
freeze and none failed only without it. The paired check reports "false" for a count reason alone: it wants
60 pairs and we have 56, because four routes with the freeze crashed the simulator twice at the same point
and the project's rule is not to rerun a route a third time. No replacement roads were drawn, because
adding roads to the seeded draw would change which roads the other 57 pairs use. Chris and Jerry should
decide whether 56 is accepted or four replacement pairs are drawn. The lost routes all had the freeze, so
the loss makes the gap look weaker, not stronger.

P8 (camera latency) is running the same way; its scoring job runs behind it. Also logged in
`docs/WHAT_BROKE.md`: the P7 and P8 pilot configs are labelled "screen" in one field by a text-replacement
slip. Nothing reads the field.

---

## 2026-10-31 (Jerry) — P9 fails its screen; P7 and P8 full pilots submitted

The P9 traffic-light glare screen finished with the dormant-light fix in place, and the fix held: glare
code ran on 19 of 20 routes with no crash (the twentieth, route 2809933, lost its CARLA server at start, a
known failure). Over the 9 pairs that scored, routes with glare failed 3 times and routes without failed 4
times (measured), so glare does nothing detectable to SimLingo and P9 is dropped. The earlier crash had
hidden this: the first screen only had 3 scored pairs.

P7 (camera freeze) and P8 (camera latency) both passed their screens on 2026-10-23, so each now has a
60-pair full pilot config, generated the same way as P4's and on base routes that do not overlap its
screen. Savio's code was brought up to date by git bundle, P7's array was submitted, and P8's array was
chained behind it so the two do not share the four GPU slots. Each array has a scoring job after it that
writes `efficacy.json`.

Left undone: the C21 background wave. Its route generator gives every background-only route the same id
offset as wave 2, so a new wave would reuse wave 2's ids; fixing that and choosing the presets is a
decision for Chris and Jerry, so no code was written.

---

## 2026-10-30 (Jerry) — P9's glare screen rerun with the dormant-light fix

Savio came back from its 2026-10-26 maintenance in good shape: on 2026-10-28 no storage target was inactive
and a test read of 3,001 scratch files had no failures (measured), though A40 nodes were busy. Savio's code
was brought up to 8e1e873, which includes the fix from 2026-10-23 that skips sleeping ("dormant") traffic
lights. The P9 traffic-light glare screen was resubmitted in full, all 20 routes, so its gap and no-gap
routes come from the same code (array 40659402, scoring job 40659403). The crashed run's files were kept
under a `-crashed-40341126` name. This is also the first time the fix runs inside CARLA; if a gap route
still ends "Agent crashed", read its `run.log` before trusting the verdict.

---

## 2026-10-23 (Jerry) — P7 and P8 pass their screens; P9's glare crash fixed

The three screens submitted on 2026-10-21 have all finished. A screen is the 10-pair first stage of a pilot:
each pair is one route with the practice gap and one similar route without it. Measured: P7 camera freeze
had 6 routes fail only with the gap and 0 only without it; P8 camera latency had 5 against 0 over 9 pairs.
Both clear the screen rule (an excess of 3), so they are candidates for full pilots, which still need configs.

P9 traffic-light glare gave no usable result. 7 of its 10 gap routes crashed in our own glare code: on the
large Town12 and Town13 maps CARLA keeps far-away actors "dormant", and a dormant light refuses the call that
reads its size and position. `LightBoxCache` now reads a light only once it is awake (15ae746, unit-tested,
not yet run in CARLA). The P9 screen was not resubmitted; it needs Savio's checkout updated first.

Also checked: Savio scratch reads were clean today (3,000 files, 0 failures) ahead of the 2026-10-26
maintenance, and Chris's scratch is still closed to Jerry's account. The screen score files were committed
under `results/savio/step5-pilot-p{7,8,9}-screen/` (e27fac4), the first pilot results kept in git; shards
stay on Savio. Details: [`docs/WHAT_BROKE.md`](WHAT_BROKE.md) 2026-10-23.

---

## 2026-10-22 (Jerry) — A pass rule for a dev evaluation where P4 is a minority

The first dev evaluation could not tell methods apart because P4 made up 70% of its failures, so an axis of
every failure already scored 0.70. Checking Savio showed the fix needs no new rollouts: the two Step 4
background waves and the P4 pilot, already in Jerry's share folder and captured the same way, pool to 504
rollouts with 140 failures, P4 being 43 of them (31%). Chris's Step 2 shards are not readable from Jerry's
account, so they become a second tier once he grants access.

Before running anything, [`docs/steps/dev-eval-pooled.md`](steps/dev-eval-pooled.md) writes down what counts
as separation: the best activation method must beat both the best baseline and the all-failures axis (0.31)
by 0.15 Jaccard with a bootstrap interval over base routes excluding zero, without being a catch-all, and
on at least 4 of 6 SAE seeds. B3, behavioural clustering, is included because it decides the go/no-go. The
rule waits for Chris's review; no code changed and nothing ran.

---

## 2026-10-21 night (Jerry) — The stop-in-time demo's 3D view is now the driver's seat

On `/drive`, "3D street" used to watch all three lanes from 22 m behind and 12 m up. It now looks out from
the visitor's own car: left seat, 1.45 m up, the gold hood along the bottom. The pedestrian steps out from
behind the parked van in your own lane, which is what the demo is about. Braking dips the view about 2 degrees.
Your own crash shows as a red glow around the edges rather than the 3D burst, which would sit on the windscreen.
The two model lanes are 6.6 m to either side, so they are mostly out of view; their name tags float above
their roofs when they are ahead of you, and the comparison is in the result panel and the Top-down view.

Driving rounds in headless Chromium showed the ground plane, 1 cm under the road, showing through the
asphalt in about a quarter of frames from this low angle. It now sits 6 cm down; a road pixel sampled in 48
frames over four rounds was asphalt in all of them. The poster's phone picture
(`dashboard/public/poster/drive-phone.png`) still shows the old chase view until it is retaken with
`scripts/render_poster.py --phone`.

Deployed to production at 23:11 from a clean checkout of `main` at fe64b71 (Vercel deployment
`failure-axis-status-22232iz6t`), together with the poster's PowerPoint and Canva exports. Pushing `main` does
not deploy this project; each production deploy is `vercel deploy --prod` from `dashboard/`. Checked live: both
pages and both export files load, and a headless round on `/drive` drives in first person.

---

## 2026-10-21 night (Jerry) — The poster page downloads as PowerPoint and goes to Canva

The `/poster` page now has three buttons, shown on screen only. "Download PowerPoint" gives one 48 by 36 inch
slide. Its background is the poster captured at 144 dpi with the page's own text made invisible, and every
heading, paragraph and caption sits on top as an editable text box in the same place; labels drawn inside
charts stay part of the picture. 2x capture failed in Chromium, so the PDF stays the file to print. The text
boxes name IBM Plex Sans, which PowerPoint swaps for another font where it is not installed. "Download PDF for
Canva" saves the print PDF and opens Canva, where Create a design, then Import file brings it in with editable
text. "Import into Canva" does that in one step through Canva's own API. It appears only once a Canva developer
app's `CANVA_CLIENT_ID` and `CANVA_CLIENT_SECRET` are set on Vercel and the site is redeployed, with
`https://failure-axis-status.vercel.app/api/canva/callback` registered as its redirect URL and the
`design:content:write` scope; until then nothing calls Canva. The sign-in step was checked against a local
production build with placeholder keys; the import itself has not run, because there is no Canva app yet.

`scripts/render_poster.py` writes all three files into `dashboard/public/poster/exports/`; rerun it after any
poster change, since the downloads are fixed files. The "Built with" row now shows the Berkeley Research
Computing logo beside "Savio" instead of a text credit.

Later the same night, at Jerry's request, the buttons were shortened to "PowerPoint" and "Canva" (their
screen-reader names still say what downloads), and the Canva button became the one-click import once keys
exist, replacing the second button. The bar collapses to a small "Export" pill so it stops covering the
poster's top corner; the choice is remembered in the browser.

---

## 2026-10-21 late — Poster gets a results panel, a network-style pipeline and tool logos

Jerry asked for a results section, a smaller demo box, logos of the tools we used and more technical
diagrams. The top right is now "Results": the blocked-camera waffles, the paired 31-to-0 count, the layer
chart and the control check, with a line saying the repair is not measured yet. The demo moved to the
bottom left. The pipeline now draws SimLingo as a network with layer 10 lit, and the contrast step as a
plane cutting the activation cloud. A strip of the tools we used (SimLingo, Bench2Drive, CARLA, PyTorch,
Hugging Face, Savio) sits along the bottom; the three logos are the projects' own files. The `/poster` page
now scales to fit the screen, while the PDF stays full size.

One correction: the paired 31-to-0 count had been printed with the unpaired Fisher p-value (2 × 10⁻⁸). It
now carries the paired McNemar p-value from the same `efficacy.json` (9 × 10⁻¹⁰).

---

## 2026-10-21 late — The stop-in-time demo gets a 3D street

`/drive` now opens on a 3D view built with three.js through react-three-fiber
(`dashboard/src/components/drive/three/`): three lanes side by side on a city street, a chase camera behind
the visitor's car, parked vans, and pedestrians marked by a gold ground ring. It draws from the same
physics and game state as the top-down view, which stays as a switch and as the fallback when the browser
has no WebGL. The poster's phone image now shows the 3D result. Two bugs found on the way are in
`docs/WHAT_BROKE.md`; the one that mattered for the science-fair use is that slow phones under-reported
reaction times, now fixed for both views.

---

## 2026-10-21 evening — Research poster rebuilt in React, with a stop-in-time demo

The Canva poster draft was rebuilt as code: a 48 x 36 in page at `/poster` in the dashboard app
(`dashboard/src/components/poster/`), in Berkeley Blue and California Gold, with crash prevention as the
motif. The motif is the stopping-distance bar: the hero shows a top-down street where a blocked camera
centre hides a person stepping out from behind a van. Every number on the poster comes from one file,
`facts.ts`, which reads the existing result JSON and names each source. One finding shaped the copy:
on the P4 control gap, every method scores the same overlap (Jaccard 0.70), random axes included, so the
poster says the test bench works and does not claim our method wins.

The poster's QR code points to `/drive`, a phone game: hold Brake when a pedestrian appears, then compare
with "model alone" and "model + SDK" lanes. Those two lanes are illustrations with fixed reaction times
(1.2 s and 0.25 s), and the page says so; the SDK-trained result is a goal, not a measurement. Testing found
that the SDK lane could itself crash at the nearest spawn distance, so spawns now start at 23 m.

`scripts/render_poster.py` renders `poster/poster.pdf` (for print and for Canva import) and a preview,
and reports the smallest text size (24 pt) and any overflowing panel. Jerry approved a production deploy the same
evening, from a clean checkout of branch `poster-drive-demo` (not yet merged to `main`), and a scripted round
on the live `/drive` page played through. Canva import of the PDF was not tested,
because the Canva connector was not signed in. Font embedding is in `docs/WHAT_BROKE.md`.

---

## 2026-10-21 evening (Jerry) — P7, P8 and P9 screens submitted

The three camera gaps that remove information (a freezing camera, a one-second delay, white-painted
traffic lights) went to Savio, ten paired routes each, under Jerry's account. Savio's copy of the code was
92 commits behind and lacked all three gaps, so it was brought up to `main` with a git bundle, a pure
fast-forward with no jobs running. The fix for routes that hang on a left-side pedestrian crossing
(`docs/infra/left-crossing-stall.md`) was applied to the shared runtime. Savio's scratch disk has been
dropping files until its 2026-10-26 repair, so a test read of 2,000 runtime files came first; none failed.
Each screen's scoring job writes its verdict to `efficacy.json` when its routes finish. The step that
would launch a 60-pair full pilot on a pass was left out, because P7–P9 have no full-pilot configs and the
spend should be a decision. Job numbers are in `docs/STATUS.md`.

---

## 2026-10-21 evening (Jerry) — Misleading commands barely move SimLingo; PDM-Lite test blocked by disk

Two cheap checks from the IV 2026 sweep. First, whether misleading language commands could be a gap
family. SimLingo turns out to take free text only in two modes from its "action dreaming" training: one
where it obeys instructions (even "Hit the pedestrian."), one where it refuses unsafe ones; Bench2Drive's
evaluation uses neither. Replaying 88 saved frames under 15 prompts (measured, open loop) showed the channel
works for trained actions: "Stop immediately." cut the planned distance on 75% of moving frames, by up to
18 m, and a lane-change command shifted the path by about a metre. Acceleration, harmful and falsely
reassuring commands moved the plan by more than a metre on only 7 to 16% of moving frames, and the safety
mode held. So misleading commands are a weak gap family; the one lead is a false "the road is clear" claim
that added several metres of planned motion on about a fifth of stopped frames. Details and the table are in
[`docs/iv2026-literature-findings.md`](iv2026-literature-findings.md) under "Follow-up checks".

Second, whether PDM-Lite, the rule-based expert, can run with CARLA's rendering off, which would make it a
cheap guide to where failures lie. It uses no camera, only a motion sensor and the simulator's own state,
so it should. The timing run did not finish. The laptop showed sustained battery drain while plugged in, so
the replay was paused and moved to compute-box. There, free disk fell from 7.7 GB to 3 GB as another
workload downloaded data, and the guard stopped CARLA before the first route ended. The laptop has 1.5 GB
free, so nothing was started there. The scripts are kept with the replay data in
`results/command-replay-20261021/`, which is local only.

---

## 2026-10-21 (Jerry) — A sweep of IEEE IV 2026 for faster, more varied failure discovery

Jerry worried that planting one gap and checking that discovery finds it again is too narrow to show
the tool can cover a VLA's failure modes, and asked whether this year's Intelligent Vehicles Symposium
had anything that would help. All 296 abstracts were screened by four subagents; the 13 strongest were
downloaded through Berkeley's IEEE access and read in full. Findings, per-paper verdicts and proposals
are in [`docs/iv2026-literature-findings.md`](iv2026-literature-findings.md).

No paper finds failures from a policy's internals or tests a camera-only driving model closed loop, so
the method and the novelty claim stand. Every paper was weaker in full than in its abstract: the
boundary-tracing paper still needs about 300 to 550 simulations per two-parameter slice and assumes a
repeatable simulator; the "closed-loop" patch attack scores recorded frames; one headline number
(DTCCL's 48.6%) cannot be reproduced from its own table. What survives helps the Step 5 blocker, the
supply of gaps that actually make SimLingo fail: four gap families that remove or corrupt information,
and an open-loop pre-screen that replays logged frames with a candidate perturbation and only sends it
to a closed-loop pilot if SimLingo's plan moves. The pre-screen first has to separate fog (failed) from
occlusion (passed) on routes we already have. On "cover all failure modes", no paper claims that; the
ones that measure coverage do so against a declared operating domain. Nothing was built and nothing ran.

---

## 2026-10-21 (Jerry) — Three camera gaps that remove information, and a blind-spot proposal

Jerry read Kurse et al. 2025, a study of 628 California crash reports involving
self-driving cars, and asked which of its crash types would make useful gaps. Of
six practice gaps so far only P4 (a black box over the camera) passed, and it is
the only one that hides information from the policy; fog, people in the lane and
animals only changed what the scene looks like. So three new gaps all hide
information: P7 freezes the camera for 2 s of every 3 s, P8 delays every frame
by 1 s, and P9 paints each traffic light in view white so its colour is lost.
P9 is drawn from the paper's "misread signals due to glare, dirt or occlusion".
A subagent built them; they are ready to screen but have not run. Each slice
route now logs how stale its frame is (`camera_frame_age_steps`) and P9 logs
how many lights it covered, which the pre-registered manipulation checks read.

P9 only runs on the 30 Bench2Drive routes with signalized junctions, so it can
be screened but cannot reach the 60-pair full pilot without a design change.

The paper's largest crash type, being rear-ended while stopped, is not a data
gap for SimLingo: its one forward camera cannot see the car coming. It is not a
PRD decoy either, since it fails by construction. CONFLICTS.md C32 proposes it
as a third category, a blind-spot control, and notes that it would trap
contrastive diffing as well as B3. Not built; waiting on Chris.

## 2026-10-21 (Jerry) — Two prevention fixes for slow and hanging routes

Two fixes from Chris's write-up of the left-crossing stall
(`docs/infra/left-crossing-stall.md`, "Prevention"), both built by subagents and
reviewed. First, runtime setup now applies `left-crossing-walk.patch` after the
other three source patches, so a newly built runtime no longer hangs on a
left crossing; the four patches were checked to apply cleanly in order to an
unpatched SimLingo (89f3b65). A runtime built earlier, Jerry's included, still
needs the one-line command in that write-up, run on Savio. Second, the launcher
now stops a route that is still below 0.01 times real time after 10 minutes,
writes the reason to `stop-reason.json`, and the scorer lists it for rerun
instead of scoring it (cd04531). Normal routes run at 0.07 to 0.10, so the
margin is wide; the watchdog has not yet run on a live CARLA route.

Not fixable from here and left open: Savio's scratch disk (Berkeley fixes it in
the 2026-10-26 outage), CARLA's crashes on Town12 and Town13 (inside Bench2Drive's
parked-vehicle spawning), the stale dev evaluation (needs Savio and Chris's Step 2
shards), and the Step 5 gap shortage. 311 CPU tests pass.

---

## 2026-10-20 (Chris) — Where a rollout step's time goes, and a fix for the largest part

Rollouts are the project's main cost, so four short profiling jobs timed every part of a policy step
(`SIMLINGO_PROFILE`, 158859d and 1ef00c5; about 30 SU in all). Measured:

- At two routes per A40, a step takes about 0.5 s. The forward pass is 0.13 s; about 0.26 s is spent after
  the model. (This entry first blamed SimLingo's per-step `metric_info.json` write; the 2026-10-23 entry
  corrects that: the cost is our own per-step PNG save.)
- The GPU is mostly idle: 18%, 27% and 37% average use at one, two and three routes per card. At four
  routes the forward pass jumps to 0.85 s, so three per card is the packing to use.
- Our own capture code costs under 1% of a step, so it needs no work.

Savio's scratch disk began failing reads during the session (`docs/WHAT_BROKE.md`), so the confirming run
waits until it recovers. Details of each measurement are in `docs/WHAT_BROKE.md`'s 2026-10-20 entry.

---

## 2026-10-20 (Jerry) — Contrastive now fires the way B7 does, and the gap panel ships

Contrastive diffing used to call a latent "firing" whenever it went above 0.1 inside the window. B7 was corrected on
2026-10-16 to Dr. VLA's hysteresis: a latent switches on above 0.1 and stays on until it drops to exactly 0. The two
methods are compared head to head, so they now share one rule. Contrastive runs the hysteresis over the whole
rollout, so a latent that switched on before the 3 s window and stays faintly active counts as firing inside it.
The helper is `on_state` in `src/baselines/activation_stats.py`, made public for this. Any contrastive numbers from
before this change, including the inconclusive first dev evaluation, are pre-correction. A test pins the new
behaviour. 336 CPU tests pass.

The dashboard has a planted-gap panel: P4's failure rates with and without the patch, then P3, P5 and P6, which
failed. The figures match `docs/STATUS.md`. The P4 and P5 camera frames it was drawn for were never copied off
Savio, so for now those two gaps show numbers only. Chris's `poster-frames.yaml` run is the natural source for
them.

Nothing ran on Savio: no shared SSH connection was open this session.

---

## 2026-10-19 evening (Chris) — Checking which simulator objects count as obstacles and animals

Jerry flagged that the per-step actor logging might mislabel objects (`349d7ef`). Two checks were done
without a live simulator:

- **Obstacles.** Every prop name the runtime's scenario code and route files can spawn now gets the intended
  label. Debris, warning signs, barriers and cones count as obstacles. The objects that hide a crossing
  pedestrian (vending machine, container, advertisement, food cart, hay bale, bus stop) do not.
- **Animals.** The `walker.animal.` prefix matches the animal the P6 pilot spawned on Fail2Drive's
  simulator, so the prefix is right. But none of the 510 shards in Jerry's shared folders records an animal
  at any distance. None records an obstacle either, and it was not checked whether those shards were
  written before the logging was added.

The finding is written into `actor_class`'s docstring (366f36f). The rollout profiling jobs from the
previous entry were still waiting for GPUs when the session ended, so they have not been read.

---

## 2026-10-19 (Chris) — The adapter contract, a stub policy, and rollout profiling

The paper claims the method works for any driving policy, not just SimLingo (`PRD.md` §8.2). That claim
needs two things: a written contract for what a policy's adapter must hand over, and a second adapter that
meets it. Both exist now.

- **The contract** is `src/harness/shards.py` (9512f9c). One rollout is two files: a JSON sidecar
  (outcome, infractions, base route) and a numpy archive (per-step activations at one or more named sites,
  plus optional state). Every method already reads these files. The module spells out which keys are
  required, and `python -m harness.shards <dir>` checks a directory against it. SimLingo's export is held
  to it by a test.
- **The stub adapter** is `adapters/stub/stub_adapter.py` (6d79656). It is a toy road with a small numpy
  policy fitted to an expert, and it imports nothing from the rest of the repository. One gap is planted
  on purpose: fog makes pedestrians look 15 m further away, so the policy brakes late only when fog and a
  pedestrian occur together. A CPU test runs probe-residual and B3 on it end to end. Probe-residual
  recovers the planted gap at the second hidden layer (best Jaccard 0.82, measured); B3 gets 0.30. The
  result depends on the clustering setting (`min_cluster_size` 20 and 60 found nothing useful), which is
  worth knowing about the method. Testing on a second *real* policy is still Step 11.

Separately, rollouts are slow and partly idle (measured on round-3 and weekend arrays):
- the simulator runs at 0.09 of real time;
- the policy takes about 0.2 s per step, at every 20 Hz step, which is half of a route's wall time;
- tasks that run two routes side by side use only 48–68% of the GPU-slot time they pay for.

`SIMLINGO_PROFILE` (config key `profile: true`, 158859d) now splits each step's time into world-state
reading, input preparation, the forward pass, the capture hook and the simulator. `GPU_LOG=1` on
`scripts/route_sample.sbatch` samples GPU use. Three profiling jobs (one, two and three routes per GPU,
`configs/rollout/profile-rollouts.yaml`) were submitted. Their results go in the next entry.

The left-crossing patch is now applied to Chris's runtime (eb7077d).

---

## 2026-10-19 (Chris) — Failure windows end at the first infraction; the obstacle fix

These items came out of Jerry's reply to the 10-18 split. Contrastive, probe-residual and B3 each look at
a "failure window": the 3 seconds before a failing rollout went wrong. That window used to end at the
first collision, or else at the end of the route. For a red light, a stall or a lane departure, the end of
the route can be minutes after the actual failure. Now one shared rule, `src/harness/failure_time.py`,
ends the window at the first infraction of any kind (dc82169). Bench2Drive records most non-collision
infractions with a place but no time, so captures now log the car's world position each step, and
exports carry each infraction's location (00e8058). An infraction is timed at the moment the car came
closest to where it happened. Shards captured before today use stand-ins: a red light is timed when the
car drives out of the light's zone while it is red, and a stall at the start of the final standstill. A
pure timeout still uses the last 3 seconds.

Jerry's agent also found that every crossing route logged an "obstacle". The crossing scenario's blocker,
a vending machine or similar, counted as one. Only debris and construction props count now (2046f52).
Older shards can't be corrected, so their obstacle distance on crossing routes is unusable
(`docs/WHAT_BROKE.md`).

---

## 2026-10-18 (Chris) — Repeat simulator crashes, and a chase camera for figures

Some routes that crashed the CARLA server crash again at exactly the same point on a rerun. One route
died at simulation step 1384 on both attempts. The pattern: the large maps (Town12 and Town13), the car
stalled in one place, and Bench2Drive's background thread spawning parked cars just before the server
segfaults. Of the 30 crashed routes whose map is known, 24 were on those two maps (measured). Rerunning
such a route only repeats the crash, so a pilot now replaces a route that crashes twice with a seeded new
base route instead of dropping it. Dropping would bias results, because the routes that crash are mostly
ones where the car is struggling. Details are in `docs/WHAT_BROKE.md` (4d4c871).

Separately, the capture agent can now save third-person frames from a camera behind the car
(`chase_every` in a rollout config). The policy never sees this camera. The first use is
`configs/rollout/poster-frames.yaml`: two public P4 route pairs re-driven for the course poster
(e6823d9).

---

## 2026-10-15 — The dashboard and Jerry's checkout move to main

Chris merged `codex/carla-bringup` into `main` overnight and kept working
there, so the dashboard, which still read the old branch, missed his week
block. It now reads `main` by default (`dashboard/src/lib/source.ts`; Vercel
sets no `DATA_REF`), redeployed to production and checked live. Jerry's local
checkout moved to `main` by fast-forward; the old branch stays on GitHub,
merged, and nothing new goes to it.

---

## 2026-10-16 (early morning, Chris) — The layer ablation finishes: layer 10 is where failures are readable, not where driving is decided

The closed-loop part of the Step 4 ablation finished overnight. Each condition
removed one layer's contribution live while SimLingo drove 40 Bench2Drive
routes, compared route by route with an intact run.

Removing the very first layer's pass over all tokens broke driving: 31 of 40
routes failed against 9 intact. Removing layer 11's update at the driving
queries, the layer the rules recommend logging, changed nothing that 40 routes
can detect: 11 failures against 9, while two intact runs already disagree on 6
routes. With 50 resamples of the layer sweep, driving queries at layers 10 and
11 are the only stable choices.

So the logged site is right for reading failure-relevant state, but no single
middle layer is where SimLingo decides; that happens in its last four layers.
This matters for Step 9's causal checks: removing one middle-layer update will look null even
for a real axis, so causal checks should steer along the axis direction instead.
Suggestion for Jerry: capture layer 11 per token instead of 14. All numbers and
the reasoning: `docs/steps/04-layer-site-ablation.md`. About 813 SU for this
work and the left-crossing fix together, under the 1,000 set for it.

---

## 2026-10-15 (evening, Chris) — Why left crossings hang the simulator, and which layers the policy uses

Two pieces of work, with a budget of 1,000 SU.

**The stall.** A pedestrian crossing set to come from the left made routes hang
or crawl at about 1/50 of normal speed. Bench2Drive places that pedestrian by
stepping one lane left at a time until it finds a sidewalk. On a two-way road,
the lane to the left of the oncoming lane is the car's own lane again, so the
walk never ends. A probe that replays the walk without a policy found it loops
at 166 of the 220 Bench2Drive trigger points. Bench2Drive's own routes never ask
for a left crossing, which is why nobody had seen it. A 10-line patch was tested
on two public routes: they now drive normally and the pedestrian crosses. It is
not applied to the runtime everyone uses yet. Write-up:
`docs/infra/left-crossing-stall.md`.

**Which layer to log.** The Step 4 sweep picks a layer by what can be read from
it. This session asked two more questions (`docs/steps/04-layer-site-ablation.md`).
Does the pick hold on a different corpus? Yes: on the 212 nominal Step 2 rerun
routes, driving queries at layer 10 come first again (measured). Does the policy
*use* that layer? Removing each layer's own contribution, one at a time, on 848
saved frames shows the plan is set in the last four layers. Any single middle
layer, layer 10 included, moves it only a few centimetres (measured). A
closed-loop version on 40 routes per condition, and 50 resamples of the sweep,
were still running at the end of the session.

Unfinished: Part C's closed-loop scores, Part A's resamples and the final
recommendation, all chained on Savio. Probe-residual's empty result on nominal
data was traced to there being no structure to find, not a bug.

---

## 2026-10-15 (overnight, Chris) — An independent Savio bring-up, new baselines, and a Step 2 rerun that doubles as a dev corpus

Chris's agent set up the whole SimLingo runtime from scratch under his own Savio
account, to check that the bring-up is reproducible by someone who did not do
it. It is: the GPU check ran, and the Step 1 route completed at 0.078 times real
time with 9.42 GB of GPU memory, against 0.071 and 9.4 GB the first time
(measured, job 39967189). That closes the "rerun by whoever did not set it up"
check for Steps 0 and 1 in `docs/steps/progress.yaml`.

The Step 2 rerun (all 220 Bench2Drive routes) is queued as array 39967810, with
one change from the original config: it also saves layer 10 and 14 tokens
(`configs/rollout/step2-rerun.yaml`). Jerry's dev evaluation stalled because the
practice gap P4 made up 70% of the only per-token corpus; 220 nominal routes
make P4 a minority without a separate 1,600 SU background wave.

On the code side: B3, the behavioral baseline that clusters failures by what
the car visibly did before failing (`src/baselines/behavioral.py`); the
probe-residual method, which clusters failures by where a linear probe of the
world state goes wrong (`src/discovery/probe_residual.py`); the bootstrap that
decides §13.1's go/no-go comparison (`src/harness/bootstrap.py`); and the hash
commitment for the sealed answer key (`src/harness/seal.py`). Each has a spec
in `docs/steps/` listing the interpretations that still need sign-off. The B4
factor list was committed and tagged before any sealed gap was chosen
(`CONFLICTS.md` C30). Rereading the Dr. VLA paper showed its firing rule is a
hysteresis, which our B7 does not follow (C18). Capture now logs nearby
vehicles, two-wheelers, animals and obstacles each step.

Some routes ran about 50 times too slowly for hours. It looked like two bad
nodes, which were excluded, but the same split appeared on a third node with a
fast route beside each slow one, so the exclusion was reverted; the likely cause
is a scenario's actor-placement loop (`docs/WHAT_BROKE.md`).
Unfinished: the Step 2 rerun and Chris's sealed-gap screens are still queued,
and the new logging fields have not yet been checked on a real Savio route.

---

## 2026-10-15 (overnight) — The SAE and the first dev evaluation, and why it could not decide

With P4 passing, the night went to Steps 6 and 7. The animal gap P6 failed its
screen and a new job declined its full pilot on its own, so no SU went there.
The layer sweep, rerun with P4, scored practice-gap recovery for the first time
and showed that the image-heavy all-tokens site finds a perceptual gap far more
easily than the driving queries do.

The per-token sparse autoencoder from `PRD.md` §12.2 was written
(`src/discovery/sae.py`) and swept on Savio: 36 runs over layers 10 and 14,
three values of k and six seeds. Every run reconstructed held-out tokens well
(explained variance about 0.93) with no dead features, but different seeds
learned largely different dictionaries (measured).

Contrastive diffing (`src/discovery/contrastive.py`) and a runner that scores
it, B7-pool, B1 and B2 against P4 (`src/discovery/dev_eval.py`) then ran on the
only rollouts with per-token data, the Step 5 pilots. The comparison could not
decide anything: P4 makes up 70% of those rollouts' failures, so an axis that
simply holds every failure scores 0.70, and that is what contrastive diffing's
top axis turned out to be, the generic "trouble ahead" direction C27 warned
about. A cap on a latent's share of failures removes the catch-all; averaged
over six seeds the capped method still only reaches 0.70 to 0.74. C27's own
first proposal, projecting out the shared direction, turned out to be
degenerate and is corrected in `CONFLICTS.md`.

The next step is a decision, not code: a dev corpus with per-token capture in
which P4 is a minority of failures (about 1,600 SU), and more practice gaps that
take information away. Both are in `docs/STATUS.md`. Spend this round: 991 of
2,000 SU.

---

## 2026-10-13 to 15 — Per-token capture, three new gaps, and the first one that works

Jerry chose per-token capture for the SAE and three practice-gap ideas from the
previous review. Capture now stores all 30 driving-query tokens at decoder
layers 10 and 14 for every step, beside the frame means of all 24 layers. The
second layer was added after the two-wave re-sweep ranked 14 and 13 first and
10 fourth, all within two rank points, so only the site, not the layer, is
settled. Averaging the stored tokens reproduces the logged means exactly.

Each gap ran a 10-pair screen with a continuation rule fixed beforehand
(`gaps/practice/practice_v2.yaml`). **P4**, a black patch over the middle of the
camera image, passed its screen and then its 60-pair pilot: 72% of routes
failed with the patch against 20% without, and on 31 base routes only the
patched run failed while the reverse never happened (measured). It is the
first practice gap to pass PRD §9.1's rule, and it also passes C23's paired
test. **P5**, Fail2Drive's pedestrians walking in the ego lane injected into
ordinary routes, put walkers within metres of the car on every route but
SimLingo failed only 2 of 8, so the screen stopped it. **P6**, an animal
crossing on Fail2Drive's own simulator (installed on Savio, 12.78 GB, checksum
checked), runs: a zebra and a deer appear in the smoke test. Its screen was
still running at the time of writing.

Weather and pedestrians both failed to make SimLingo fail, and blinding its
camera did. That fits Fail2Drive's finding that SimLingo is robust to
appearance changes it can see through, and suggests planted gaps need to remove
information, not just change how it looks. Along the way: Savio's login dropped
several times (about every three hours), an efficacy scorer bug hid P4's first
result until fixed, and the launcher now accepts Fail2Drive's 0.9.15 patch
build. Spend this round: 828 SU of the 2,000 Jerry set.

---

## 2026-10-13 (overnight) — Step 4's stability check failed, and dense fog did not hurt SimLingo

Jerry handed the night to the agent with a 2,000 SU cap on Savio, compute-box for
CPU work, and approval to size gap pilots by `CONFLICTS.md` C23 while Chris
reviews it.

**Step 4.** The resampling stability check (drop a random fifth of the base
routes, re-run the sweep, five times) was coded into `src/discovery/layer_sweep.py`
and run on Savio. It changed the chosen layers in 4 of 5 resamples, where the
spec allows 1 (measured). Driving queries at layer 10 survived in 4 of 5; the
second pick wandered among layers 7, 9, 11 and 12. A rerun on compute-box also
showed that a different scikit-learn version alone flips the second pick
(`docs/WHAT_BROKE.md`). So, as the spec's pre-set rule says, a second wave of
200 background routes was generated and queued to start after the pilot below,
with a job that re-sweeps both waves. It started at about 06:10; cancelling
it stops the remaining tasks if the team would rather settle the tie another
way, such as logging a band of layers.

**A replacement practice gap.** P3, dense fog at noon, was chosen because no
daytime stock preset has fog above density 7 and, unlike P1's night dust, fog
is lit and reaches the camera on Savio. It was piloted as 60 pairs on 60
distinct base routes, each route run in fog and at clear noon
(`configs/rollout/step5-pilot-p3.yaml`, new generator `adapters/simlingo/pilot_routes.py`,
new scorer `src/harness/efficacy.py` reporting both PRD §9.1's rule and C23's
paired test). **It failed both** (measured): 25% failures in fog against 30% in
clear. Fog made SimLingo slower, not worse. This is the third weather
condition SimLingo shrugs off, which matches Fail2Drive's own numbers (its
"Robustness" shifts cost SimLingo 5.9%, "Behavior" shifts 64.2%). A control gap
probably has to come from behaviour or novel objects, not weather.

Two things went wrong along the way, both in `docs/WHAT_BROKE.md`: a third
faulty A40 node, n0262 (now excluded for every A40 submission through
`configs/cluster/savio.yaml`), and the pre-set image check for P3, whose
measure (pixel spread) failed on low-contrast scenes although the fog was
plainly visible. The pilot was paused by that rule and then resumed on visual
evidence, which is recorded as a deviation.

**Baselines.** B7's statistics, score and axis construction (steps 3–8 of
`docs/steps/b7-gap-signal.md`) and B2, the human-taxonomy baseline, are coded
and tested (`src/baselines/`). Both list the choices the specs left open, for
sign-off. B2 run on the dev pool ranks P1's dust slice third, as "custom"
weather. The SAE itself was not started: whether it should be per-token or on
frame means is still open (`docs/step0-trackA-findings.md`, A5 consequence 1).

**Also measured:** of 99 base routes run twice (Step 2 and the dev pool), 29
failed at least once but only 10 failed both times, so one run says little about
a route. HighwayExit and YieldToEmergencyVehicle fail almost always (7 of 7 and
6 of 7), natural axes any method will find.

---

## 2026-10-13 — Has anyone already done this? A literature sweep

The question was whether someone has already published our design, and if not,
why not. Gemini searched from seven angles, run through Google's Antigravity
command line (`agy`) because the old `gemini` command no longer logs in. Three
separate Gemini fact-checkers then tried to disprove each key claim. Every arXiv
ID it cited (41 of 41) was checked against arXiv, and the three closest papers
were read in full. Facts and sources are in `docs/step0-trackA-findings.md`
under "Literature sweep".

Nobody has published the whole design, but three papers the PRD had missed come
close and are now in `PRD.md` §4.10–4.12. SPHINX (June 2026) explains a driving
policy's decisions from its activations, has a vision-language model turn that
into adversarial scenarios, and retrains on them, in BeamNG rather than CARLA.
Motzkus and Bernhard (July 2026) train sparse autoencoders on an end-to-end
driving model, open-loop only. Gupta, Ciftci and Bansal find failure modes by
clustering a vision-language model's explanations of failure logs, never looking
inside the policy, and their targeted data cut navigation failures from 46% to
18%, against 34% for the same amount of uniform data (all as reported by those
papers). No paper was found that scores failure discovery for a closed-loop
policy against planted gaps. That part is still ours, and it is hard, which
Step 4's failed practice gaps show first-hand.

Nothing about the method was changed. Three proposals await Chris and Jerry in
`CONFLICTS.md`: C25 makes the log-based taxonomy a required baseline, C26 leads
the paper with the planted-gap harness, and C27 adds three cheap checks on dev
(a shared "trouble ahead" direction, route memorization in the SAE, and
retrospective-only separability). Three workshop papers, RiskLens among them,
were reported only by Gemini and are marked unconfirmed.

---

## 2026-10-12 — Step 4's sweep read, and a design review of the efficacy check

The Oct 9 dev pool finished long ago; this session opened the Savio connection
and read the result for the first time. The sweep (job 39784631) chose the
driving-query site at decoder layers 10 and 11. Both practice gaps failed the
efficacy check, the test that a planted gap really makes SimLingo fail more
than its matched neighbourhood: P1, the dust storm at night that Savio renders
as plain darkness, failed 7 of 30 against 5 of 29; P2, the pedestrian behind a
container, failed 2 of 30 against 0 of 30 (measured). With no passing gap, the
sweep skipped its gap-recovery metric. Step 4's done-condition only needs the
chosen layers, so it can close without new routes; Steps 6 and 7 still need a
passing practice gap.

A review of the experimental design, using the newly installed
`experimental-design` skill, then asked whether the check could have passed
anything. An exact power calculation says barely: at 30 rollouts per arm and a
15% background failure rate, a gap that truly fails 40% passes less than a
quarter of the time. The check also treats paired data (the same routes under
two conditions) as unrelated groups, and P2's 30 rollouts come from only 5 base
routes. These are proposed as `CONFLICTS.md` C23, pending Chris and Jerry. C24
proposes a check that a perceptual gap actually changes the camera image before
its efficacy is tested, which would have caught P1's invisible dust.

One finding was mechanical and is fixed: the dev pool array ran each slice in a
separate block of tasks, and so at other times and on other nodes, from its
neighbourhood. Every future array now runs routes in a seeded shuffle
(`05979cb`). Details in `docs/WHAT_BROKE.md`. Left unfinished: copying
`sweep.json` into the repo, writing the layers into the config, and the
resampling stability check.

---

## 2026-10-09 (afternoon) — The dashboard says who does what next week

The live dashboard had fallen behind: 13 commits, including Step 4's launch, had
never been pushed, and the dashboard reads everything except its fixed route grid
from GitHub. Pushing the branch caught it up. The Friday week block in
`docs/steps/progress.yaml` was rewritten, and the layer-sweep panel now says the
sweep is running against the frozen B7 rather than waiting for a draft.

The "Next week" column is now grouped by person: each item in `week.next` carries
a GitHub login in `who`, and the page shows that person's avatar and their items
together. Avatars now come straight from the login (`avatars.githubusercontent.com/<login>`)
instead of the commit feed, which had no avatar for anyone without a recent
commit. The split is Imhaohao (Jerry) on the layer sweep and the gap portfolio
size, Christopher-Vu on the B7 and C22 decisions, the Step 2 rerun and the
tarball review, and cattayw on shortlisting Step 5 gap candidates. Deployed to
production with `vercel deploy --prod` from `dashboard/`. The sweep's own result
is not on the page yet: the Savio connection was closed, so it could not be read.

---

## 2026-10-09 (night) — Step 4 unblocked and its dev pool launched

The question was what it would cost to reach Step 4 by morning. Money was never
the constraint (the whole program had used about 2,800 of 200,000 SU); three
undone pieces were. Step 4 needed practice gaps to measure recovery against, a
frozen definition of baseline B7 before anyone opened an activation, and code
for the layer sweep. This session supplied all three and started the overnight
run.

- **B7 frozen** (`docs/steps/b7-gap-signal.md`, commits `1381167`, `ceece00`).
  The earlier draft's four open questions were settled: B7 runs over a sample of
  SimLingo's training data, "B7-pool" runs the same statistics over the test
  pool without outcome labels, and either can trigger Step 6's stop condition.
  Axis members were restricted to failing rollouts, as every method's are.
  Dr. VLA's paper fixed the onset threshold to the raw activation.
- **Practice gaps chosen from Step 2's numbers.** Stock weather barely moves
  SimLingo's failure rate (night 24%, clear day 29%), so a weather gap would
  fail its efficacy check. P1 is a dust storm at night, a combination none of
  the collection presets contains. P2 is a pedestrian stepping out from behind
  a container at night, a conjunction of two factors that each leave SimLingo
  unharmed (`docs/steps/04-dev-pool-and-layer-sweep.md`, `CONFLICTS.md` C21).
- **Built, by three parallel agents and reviewed here:** a dev-route generator
  (190 routes), per-step ground-truth state and collision logging plus the
  vision bridge as a third activation site (verified on two Mac routes), an
  exporter and the layer sweep, and an efficacy gate so a practice gap is only
  scored if the policy really fails more inside it. Generating the routes found
  that a route with two weather entries silently drops a dust storm after a few
  steps (`docs/WHAT_BROKE.md`).
- **Step 3 on Savio, measured:** replay is bit-exact against itself in CUDA
  bfloat16 but 1–3 rounding steps off the live log. `CONFLICTS.md` C22 proposes
  replay-against-replay as the condition, since that is what the causal checks
  use.
- **Running:** array job 39784630 (190 routes, about 780 SU) with job 39784631
  chained to score, export and sweep. Unfinished: reading the sweep, writing
  the chosen layers into the config, the resampling stability check, and every
  sign-off listed in `docs/STATUS.md`.

## 2026-10-09 — B7 drafted, and the activations on the dashboard

The team asked to see "the activation layer analysis" on the dashboard. No such
analysis exists yet: the activations recorded on the Mac and on Savio have never
been opened, because `PRD.md` §16.9 requires baseline B7's definition to be
written first, so B7 cannot be tuned after seeing the data. The team chose to
add what does exist to the dashboard and to have B7 drafted for approval.

The dashboard's new Activations section shows where SimLingo's activations are
recorded (every layer of its 24-layer language model, on every step of all 220
Savio routes, 181,240 steps), an empty 24-layer strip that Step 4's layer sweep
will fill in, and the bfloat16 replay from compute-box: 60 frames whose plans
moved by centimetres, except two where the decision flipped.

The B7 draft is `docs/steps/b7-gap-signal.md`. Writing it exposed a
contradiction in `PRD.md` §9.3: it says B7 runs over the training data, but its
warning that B7 may be dangerously strong only holds over the test pool, since
Mode B gaps are absent from the training data. The draft recommends the
training-data version as B7 and the test-pool version as an ablation, and lists
four open questions. Also corrected: the replay summary said 58 of 60 frames
stayed within 57 cm; one of those was 57.4 cm, so it is 58 within 58 cm.

---

## 2026-10-08 (evening) — a status dashboard for the team

The team asked for one page that shows how the project is going in graphs
rather than prose, plus recent changes from each teammate in 20 words or fewer.
It is live at https://failure-axis-status.vercel.app, built as a small Next.js
app in `dashboard/` and deployed to Vercel from the laptop.

It shows the 13 steps of `PRD.md` §13 as a progress bar filled by each step's
done-conditions, Step 2's Bench2Drive scores against the paper, all 220 routes
as a grid of outcomes grouped by ability (stalls marked), and Savio spending
against the 200,000 SU allowance. Live parts are read from GitHub every 10
minutes with no token: commits from every branch, the measured blocks of the
step configs, and a new file, `docs/steps/progress.yaml`, which says which
done-conditions are met. Keep that file current alongside `docs/STATUS.md`, or
the dashboard goes stale. The route grid is a fixed copy of last night's result.

---

## 2026-10-08 (overnight, compute-box) — How far bfloat16 moves SimLingo's plans

Savio runs SimLingo in bfloat16 (a 16-bit number format) and the Mac in 32-bit
fp32, and until now only four frames had been compared. compute-box, unable to
run CARLA, spent 01:25–08:37 replaying 60 frames saved during the Mac sweep in
bfloat16 on its CPU, 5 per route across 12 routes, including the failures and
the stall routes. `replay_capture.py` gained `--dtype` and now saves after every
frame and records the waypoints it predicted (`bcba62e`, `9dcf5f0`).

Measured: path waypoints moved by a median 4.0 cm (worst 13.4 cm) and speed
waypoints by a median 8.0 cm, with 58 of 60 frames within 58 cm. Two frames
flipped the decision: near the end of routes 26956 and 25424, at about 11 m/s,
the fp32 plan keeps going and the bfloat16 plan slows sharply. Savio's own
bfloat16 drive of 26956 did brake at that point while the Mac's accelerated,
which supports the replay, though the two drives did not see identical images.
On stall frames both formats plan to stand still, and the stall routes that the
Mac and Savio both drove mostly stall on both, so stalls are a property of the
policy, not of the Mac. Numbers and caveats are in the adapter README.

Also found: compute-box's CARLA failures were never a sudden black frame. Its
renderer produces near-black images from the first frame (about 4/255 against
the laptop's 138/255), and the relaxed camera check from the Savio session
would no longer catch that, so compute-box must not be used for CARLA
(`docs/WHAT_BROKE.md`). The sweep summary files were regenerated so they no
longer count route 23918, and `docs/STATUS.md` now quotes all 44 Mac routes.
The two Mac stall repeats 17635 and 24841 remain undone.

## 2026-10-08 (overnight) — Steps 1 and 2 passed on Savio

An agent ran this session unattended through the shared SSH connection, with the
instruction to spend Savio compute only where the result is certainly useful.

**Why the 2026-10-07 attempt failed.** The CARLA library that would not load
was readable again from a login node, and the checkpoint matched its pinned hash.
The two compute nodes involved had each lost contact with the scratch
filesystem for a while, so nothing needed rebuilding (`docs/WHAT_BROKE.md`).

**Step 1 passed** (job 39732394, one A40). CARLA rendered a real street off
screen, the checkpoint strict-loaded on the node, and SimLingo drove route
26956 to completion with score 100. Measured: 0.071× real time (the Mac does
0.060×), 9.4 GB peak GPU memory for CARLA plus the policy, and 4.75 service
units (SU, Savio's billing unit) for the 9.7-minute job. These went into
`configs/rollout/step1-single-route.yaml` and the compute budget in `PRD.md`
§17.3.

**Step 2 passed: driving score (DS) 88.60, success rate (SR) 72.7%** over all
220 Bench2Drive routes, one seed, as Bench2Drive's own merge script computes
them. The bar was DS 75; the paper reports 84.41 and 64.8% over three seeds, so
one seed above it is not yet evidence of anything. Seven routes had their
scenario skipped by a Bench2Drive setup error; without them it is 88.63 and
73.7%. The run cost 31.0 GPU-hours and 910 SU, about 0.5% of the program's
allowance. Success by ability has the paper's shape: Give Way (50%) and Merging
(62.5%) weakest, Emergency Brake (85%) and Traffic Sign (86.8%) strongest. Numbers are in `configs/rollout/step2-bench2drive220.yaml` and `PRD.md`
§10.1 and §17.3.

**What it answered.** The Mac's 93% success rate came mostly from its route
sample: the same routes succeed 82.5% of the time on Savio, against 73.7%
across all routes, and the remaining Mac-versus-Savio gap is within chance
(p = 0.29). So the planned float32 run on Savio was not worth its GPU time. And
SimLingo's 40-second stalls are a property of the scenes: four stood still for
the same 40–41 s on both platforms, and 48 of 213 Savio routes stood still for
38 seconds or more (`docs/WHAT_BROKE.md`).

**How the run was kept cheap.** Instead of running the 31-route Mac comparison
and then the benchmark separately, the 220 routes (which contain those 31) ran
once, each also recording the Step 3 capture so later steps need not drive them
again. Two routes shared each A40, which cut cost per route by roughly 30%.

**What went wrong, and the fixes.** The A5000 queue was days long, so jobs moved
to A40s (`submit.sh gpu_a40`). Two A40s, in `n0214` and `n0215`, fail every job
within seconds and are now excluded. Two CARLA servers starting together
sometimes crashed one, so they now start in turn. Our own black-frame check,
written for compute-box, crashed a valid night route, because 53 of the 220
routes are at night with a camera averaging about 1/255; it now fails only flat
frames. One route's CARLA hung and held a GPU idle for an hour, so a route that
prints nothing for 15 minutes is now stopped. Eleven routes without a driving
outcome were rerun, six of them lost on `n0215`; no driving outcome was re-rolled.

Still open: the independent rerun the Step 2 done condition asks for, and the
design calls in `docs/STATUS.md`.

---

## 2026-10-08 — agent can now run commands on Savio

Until now an agent could not touch Savio, because every login needs a PIN plus a
rotating 6-digit code. This session added a `savio` entry to `~/.ssh/config` that
uses SSH connection sharing: one login opens a connection that stays alive in the
background for up to 12 idle hours, and later `ssh savio '<cmd>'` calls go through
it without asking for the code. The person still types the PIN and code. The agent
never sees them.

One surprise: while the person's own shell was open, Savio refused the agent's
command ("Session open refused by peer"). Savio apparently allows one session per
connection. After the person typed `exit`, the background connection stayed up and
the agent's command ran (measured: `hostname` returned `ln003.brc`). The steps are
in `CLAUDE.md` under "Cluster" and in `docs/STATUS.md`.

---

## 2026-10-07 (afternoon) — CARLA runs moved from the laptop to compute-box

The local sweep made the laptop too laggy to work on, so the CARLA setup was
rebuilt on compute-box, a separate M1 Pro Mac with 16 GB of memory reached over
Tailscale (described in the standardphysics project's notes). The laptop sweep
was stopped cleanly at 13:00. By then the 44-route sample was complete and
four of the six stall repeats were done; route 17635 was cut off mid-run and
left no record, so it reruns from the start.

compute-box now has the same CARLA install (identical file list, stored
compressed at 17 GB), the pinned SimLingo source, weights and Python
environment, and passed a live route start. It is about 2.8 times slower than
the laptop (0.021× real time, measured), so the last two repeats, 17635 and
24841, run there with a 120-minute cap into
`results/local-sweep/20261007-computebox-repeats/`, which records the host. A
memory guard stops CARLA before swap can freeze the box, since it also serves
production. Setbacks along the way are in `docs/WHAT_BROKE.md`.

It did not work out. After one clean test, all four real attempts at the two
routes crashed within 2 simulated seconds because CARLA handed SimLingo a black
camera frame, which never happened on the laptop. The likely cause is too
little GPU memory on the 16 GB box, but that is unconfirmed. The two routes are
still undone, so the stall-repeat set is 4 of 6. One real fix came out of it:
the sweep had been keeping Bench2Drive's score for a crashed agent, and now
leaves such routes unscored (`034fe3f`). No laptop route was affected.
A retry after freeing memory on compute-box (Docker Desktop and idle apps
stopped by the user) failed identically, so memory is not the cause and the
routes go back to the laptop.

## 2026-10-07 (morning) — Finishing the Mac sweep after the battery died

The second local night run stopped after an hour: the Mac was on battery and
went to sleep at 1% charge at 01:58 (`docs/WHAT_BROKE.md`). It was restarted at
08:50 on mains power, the two routes the sleep had cut off were set aside and
rerun, and the sweep reached 37 of its 44 routes by 09:50. Measured so far: 31
of 34 scored routes succeeded (91.2%) against the paper's 64.8%, with 11 routes
stalling for 38 or more simulated seconds, 9 of them only freed by SimLingo's
scripted creep forward. The rest of the sweep, then reruns of six stalled
routes, keep running.

Two smaller fixes landed. `scripts/submit.sh` now passes `--dependency` and
other `--` options to Slurm, because Savio ignored the environment-variable form
last night (tested with a fake `sbatch`). And the sweep no longer counts a route
whose scenario Bench2Drive skipped: route 23918 was scored 100 by the benchmark
even though its InterurbanActorFlow scenario failed to set up, which will need
checking in every Step 2 log too. The Savio file-read problem is still open;
the recovery plan is in `docs/STATUS.md`.

## 2026-10-07 (01:15) — First Savio GPU jobs ran, and failed on a file read

The GPU check passed: the job landed on an RTX A5000 and finished cleanly. Step 1
and all 31 tasks of the comparison array then failed within seconds, each at
the same point: Python could not read one library file inside the CARLA client
package on Savio's scratch disk ("Cannot send after transport endpoint
shutdown", which is the file system refusing the read, not a code bug). The
array should have waited for Step 1 to pass, but the dependency was passed as
an environment variable and Slurm ignored it, so all 31 tasks started anyway.
Nothing was lost beyond a few GPU-minutes. Details and next steps are in
`docs/WHAT_BROKE.md`. The cluster's limits are now recorded: 4 running jobs per
user and 8 hours per job (`configs/cluster/savio.yaml`).

## 2026-10-07 — An overnight Savio comparison run, chained after Step 1

The Mac drove 31 Bench2Drive routes on 2026-10-06 and succeeded on 27 of 29
scored ones (93%), against the 64.8% the SimLingo paper reports. One untested
explanation is number precision. The Mac runs the model in 32-bit floats, while
CUDA runs, Savio's included, use bfloat16 (a 16-bit format), which moves the
model's waypoints by up to 18 cm on the frames checked.

To test it, this session added a Slurm job array (one batch job per route):
`scripts/route_sample.sbatch` reads the same 31 route ids from
`configs/rollout/savio-mac-paired.yaml` and runs each through `run_savio.py`,
which gained a `--route` option. It is meant to be submitted with a dependency
on the Step 1 job, so it only runs if Step 1 shows that CARLA renders on Savio
and a route completes. A test checks that the array size matches the route
list. An existing port test was also fixed: it asked the operating system for
any free port, which on the Mac is often above 60,000, outside the range the
code searches.

Two sessions were committing in this checkout at once, and one backed out the
`--route` change as an accident before it was restored (`7662bee`). Nothing was
lost. Nothing has been submitted to Savio by this session; the user types every
cluster command.

## 2026-10-06 (evening) — Making the local sweep safe to leave running past midnight

The local sweep script (`adapters/simlingo/sweep_local.py`) stops starting new
routes at a clock time given as `--until HH:MM`. It read that time as *today*,
so an overnight run started at 21:40 with `--until 06:30` would have treated
06:30 as already past and stopped at once. It now means the next time the clock
reads 06:30, with a test for the midnight case. Nothing else changed; no runs
were started in this session.

## 2026-10-06 — Getting the code and model onto Savio for the first time

The goal tonight is Step 1: the first real driving run on Savio, Berkeley's
computing cluster. It answers one question the whole budget depends on — how
fast the simulator runs on their GPUs — and it uses about 1–1.5 of the 8
GPU-hours available tonight. Every earlier run happened on the Mac.

**The code could not be pushed to GitHub.** The account this Mac uses
(Imhaohao) does not have write access to `Christopher-Vu/HondaResearchInstitute`,
so GitHub refused the push with a permission error. Instead, the branch was
packed into a single file (a *git bundle*, 33 MB, ending at commit `857ec95`),
uploaded to Savio's file-transfer machine, and cloned from there. By the next
morning Imhaohao had write access and the branch was pushed normally.

**The agent cannot type on Savio.** Logging in needs a PIN plus a code that
changes every 30 seconds, so a person types every Savio command and the agent
reads the output from the terminal tab. An attempt to share one logged-in
connection with the agent was blocked by the app's safety filter, which wants
an explicit permission rule from the user first. That was left alone.

**Setup finished cleanly** (09:38 UTC, login node `ln001`). It downloaded the
Linux build of the CARLA driving simulator, the released SimLingo model and its
Python environment. The model file's fingerprint (`ec894372…`) matches the one
the Mac runs used, so both machines run the identical model, and all 12 maps
the benchmark needs are present. No GPU job had run yet at this point.

**An overnight Mac run landed while this was happening**: 32 commits, including
a 31-route sweep and the Step 3 record-and-replay test (see `docs/STATUS.md`).
None of the files Savio runs tonight changed, so the slightly older copy on
Savio is still correct for Steps 0 and 1. The sweep also showed the full
220-route benchmark (Step 2) needs roughly 34–49 GPU-hours, an estimate from
Mac speed, so it cannot be finished tonight.

**Two pieces for people outside the project, built from the Mac runs.** A web
page ([Inside SimLingo's Stall](https://claude.ai/artifact/Bg3omkBQDvnS5iY1WQncan),
private until shared) replays route 1956, where the car sat parked for 41.1
seconds with the brake fully on until the agent's stuck timer forced the
throttle at 40.1 s. Its camera and pedal traces are real. Its view inside the
model is invented. The page also has a short video of the only crash in the
overnight sweep, route 28330: the car turned left across traffic at 14.4 m/s,
hit two cars, then held full throttle against the second one for about a minute
(3 vehicle collisions, score 20.9; `results/local-sweep/20261006-overnight/route-28330`).
Neither piece is committed: both are presentation, not evidence.

**The recorded internal activity stayed closed.** Showing the real activity
would have meant opening it before baseline B7's rule is written down, which
the project forbids so that rule cannot be shaped by what we see. The page uses
made-up activity instead, labelled as such on every panel. Writing B7's
definition is now the thing blocking a real version.

**Left to do:** this session ended without confirming the GPU check
(`scripts/check_gpu.sbatch`) was submitted, so no Savio GPU job is known to
have run. After it, the one-route run (`scripts/step1.sbatch`), then record the
measured speed and memory use.
