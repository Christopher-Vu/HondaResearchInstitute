# H28, second round of descriptions (post hoc)

Locked by the commit that adds this file, after H28's result (`not_shown`, +0.021 [-0.027, 0.062]) was read and before any
second description is made. It cannot change that result.

**Question.** H28's interval holds one set of descriptions fixed. Does a new set, made in the same way, read the same?

**What runs.** `caption.py describe` and `group` again on the same 315 frame sets, same ids, prompts and model, in a new
folder, for the same three pools. Then `read.py`, unchanged.

**What is reported.** Caption minus B3-behaviour for each pool and round, with its interval; the rule's word for each; and the
primary difference over both rounds, taken as the median over the 12 grouping runs. If the two rounds give different words on the
primary pool, H28's report says the reading depends on the descriptions. No third round is run.
