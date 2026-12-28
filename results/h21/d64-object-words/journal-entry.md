## 2026-12-28 — D64: the descriptions match the failure types even without the words for the object, but what is left may be the road

Our best way to group a driving model's failures is to let a language model describe the camera pictures before each crash, and then sort the descriptions by cause. The groups match the test's failure types. But each type is defined by an
object that the test puts on the road, for example an animal or a row of cones. So there is a simple doubt: maybe the describer only names that object. No check had tested it. This one does, on the stored
descriptions of 315 failed SimLingo drives (H28, seeds 27 to 31). It was planned after all scores were known, it tests no new method, and no locked word changes
([report](../results/h21/d64-object-words/report.md), [plan](research/experiments/d64-object-words/protocol.md)).

**How it works.** A fixed list of words for things, animals, people and vehicles was cut out of every description, together with up to two words before each, such as "large brown". A simple program then sorted what was left into ten groups by the words that they share.
To see what luck gives, the failing routes were handed out to the failure types again at random, 10,000 times. A group list "follows the types" if it scores better on the real types than on nearly all random ones.

- **The object is not the only link (measured).** The groups made without those words score 0.137 on the real types and 0.102 on random ones. None of the 10,000 random tries reaches 0.137. A second set of descriptions of the same drives gives the same answer.
- **Those words still matter most.** Without them, the distance to random types falls from 0.050 to 0.035. Taking out as much other text costs that much in only 3 of 1,000 tries. And the cut words alone, 14 of the 87 words in a description, do as well as the whole text.
- **What is left may be the road.** Every route also has a twin without the object. The describer never saw an object there, and yet descriptions of twins that belong to one type are alike too. That read rests on 21 pairs of routes. A list built only from speeds and crash
  logs, with no words at all, follows the types as well. So this does not show that the descriptions explain the failure.
- **It is not just left-over hints of the object, as far as words can show.** A second reader also cut every word that is more frequent when the object is there, more than half of the left-over vocabulary. The groups still follow the types. This was added after the result was known.
- **Smaller pools are less clear.** On seeds 27 to 29 alone the first set of descriptions does not show the link, and the second does.
- **Why captions beat the older method stays open.** These simple word groups do not show that lead, even with every word in place.

**A critic changed the plan before the run.** The first draft would have called the result a clear yes without saying that a list without words follows the types too, and its cut also took words that it promised to keep. The final plan, the program and its tests were committed before any score.

**A second reader recounted it** with a program of their own ([program](../results/h21/d64-object-words/second_read.py), [output](../results/h21/d64-object-words/second-read.txt)). All numbers come back but those of one text, and the answer is the same. That text is the
shortest one, where whole parts of a sentence are cut. Its groups change when the numbers change in the 15th digit, so its result with the first descriptions cannot be read. The report had read it, and now says so. No answer used it.

**Left to do.** The main session can run one command, once, on the private TransFuser++ drives of H29. It prints totals only and was tested on H28's files and on made-up drives. The report proposes text for the paper and the findings, and none of it is applied.
