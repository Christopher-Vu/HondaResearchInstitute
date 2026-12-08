// Narration, one entry per scene. Every figure is in explainer/facts.md with its source.
export type SceneId =
  | "pile"
  | "question"
  | "candidates"
  | "answerKey"
  | "overlap"
  | "sealed"
  | "result"
  | "vanished"
  | "chance"
  | "repair"
  | "meaning"
  | "limits"
  | "next"
  | "close";

export type Scene = { id: SceneId; say: string };

export const SCENES: Scene[] = [
  {
    id: "pile",
    say: "Here are eight hundred and thirty-seven dots. Each one is a drive where a self-driving model crashed, stalled, or broke a traffic rule inside a driving simulator. Some of these failures share a cause. A few of them, for example, happened because the car did not handle a person standing in the road. But nothing tells you which ones. To you, they all look the same.",
  },
  {
    id: "question",
    say: "So here is the question this project asks. When a team gets back a pile of failures like this, is there an automatic way to sort them into groups, where each group shares one cause, without anyone labelling them first? Nobody can watch eight hundred videos. But a person can look at five groups, and fix one cause at a time.",
  },
  {
    id: "candidates",
    say: "There are three natural ways to try. The first groups failures by what the car did: its speed, its braking, how close it came to things. Call that behaviour. A fleet already records it, so a new method has to beat it to be worth anything. The second looks inside the model. A driving model is a neural network, and at every moment it holds thousands of internal numbers, called activations. Failures with the same cause might leave similar patterns there, so you place each failure as a point by those numbers and look for clumps. The third ignores the model. You show a language model the last camera frames before each failure, have it describe the scene in a sentence, and group the descriptions.",
  },
  {
    id: "answerKey",
    say: "But to know which method sorts correctly, you need the right answer, and in real life nobody has it. So we borrowed a benchmark that does. Fail2Drive is a set of paired routes. Each pair is one road driven twice: once as it is, and once with one thing changed, like people standing in the lane, a fully blocked lane, or a wall. When one kind of change makes the car fail far more often than on the twin roads, we treat those failures as having that cause. These known causes stand in for the unknown ones a real team would face.",
  },
  {
    id: "overlap",
    say: "To score a method, take each known cause and find which of the method's groups lines up with it best. The overlap is the number of failures the two share, divided by the number in either one. A score of one is a perfect match, and zero is no match at all. The full score repeats this while allowing the method from one to ten groups, and averages the results.",
  },
  {
    id: "sealed",
    say: "We also had to keep ourselves honest. We tried about two hundred versions of the activation method, mostly on one model, called SimLingo. Searching that hard can find something that works on that one model by luck. So we kept a third model, UniAD, sealed. We wrote down the methods and the scoring rules, tagged them in the code history, and only then opened its results. It is like locking the answer key away before you grade the exam.",
  },
  {
    id: "result",
    say: "So what happened on the sealed model? Grouping the captions ranked above behaviour, by zero point zero four eight on that scale from zero to one. That is small, but its uncertainty range, from zero point zero one to zero point one one, stays above zero, and it was the only method to do that on all three models. None of the activation methods cleared behaviour on the sealed model. The two simple activation averages tied with it, and they also tied with the captions, so the captions did not beat them either. One of the searched finalists came out slightly below behaviour.",
  },
  {
    id: "vanished",
    say: "Partway through, it looked different. With about eight hundred and seventy of UniAD's routes driven, one simple activation view seemed to win clearly. Almost all of its lead came from one group that held exactly the fourteen failures with people in the road. Once every route was in, there were sixteen of those failures, and its score on that cause fell from zero point four two to zero point zero seven. One small group had carried the whole lead.",
  },
  {
    id: "chance",
    say: "After the sealed read, we added one more check. It was not planned in advance, so treat it as a description, not a test. Random groups also score above zero, so we divided each score by what random groups get. On SimLingo, where the search happened, the two searched finalists scored about two and a half times chance. On the sealed model, both fell below chance. Captions and the simple activation averages kept their ratio, but even they do not clear chance once you correct for making sixteen comparisons, and behaviour itself fell to chance. It is tempting to call this overfitting to SimLingo. But baselines nobody searched fell too, the pattern does not show on TransFuser plus plus, and a check inside SimLingo found no consistent selection effect. So the cause is still open.",
  },
  {
    id: "repair",
    say: "Last, does the sorting help you fix anything? We wrote new training scenarios from the caption groups and retrained a planner called PlanT. On thirty-four targeted routes, each driven under fifteen traffic seeds, the retrained planner failed eighty-seven point one percent of the time. The original failed eighty-eight percent. That difference is within the noise. Retraining on ordinary data did a little better, at eighty-three point seven percent, but that is within the noise too. Most of the original planner's mistakes on these routes were collisions with the fixed road layout, which may be missing from the list of objects it plans from. We have not checked that.",
  },
  {
    id: "meaning",
    say: "So the honest result is narrow. On a model nobody had looked at, describing the camera frames in words sorted failures better than how the car drove. No activation method was shown to do that, although the simple averages could not be told apart from the captions either. The wider lesson is about testing. A method chosen on one model needs a model nobody has looked at. And a baseline needs a chance line beside it, because beating behaviour means little when behaviour itself is at chance.",
  },
  {
    id: "limits",
    say: "There are real limits. The sealed test rests on two causes, with only twenty-seven failing routes among eight hundred and thirty-seven. The final table holds forty-two uncertainty ranges, and none is corrected for the others. The caption method depends on one commercial language model. And every drive happened in simulation.",
  },
  {
    id: "next",
    say: "Next, fresh traffic seeds on SimLingo will test whether the searched finalists hold up on drives they have never seen, and those runs are starting now. The retraining test on TransFuser plus plus is partly driven. Both retraining tests still need a check that they do not break normal driving.",
  },
  {
    id: "close",
    say: "Back to the dots. With captions, a few of them sort themselves partly into place: some of the people in the road, and barely any of the construction. Most stay grey. That is where this project stands. It has one method that sorts a little better than how the car drove, a test that can tell the difference, and a great deal still to explain.",
  },
];
