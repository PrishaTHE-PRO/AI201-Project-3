# TakeMeter Planning

I am building TakeMeter for **r/nba**, the main Reddit community for NBA discussion. It is a good fit because people constantly argue about players, teams, trades, coaching, awards, and playoff games, but the comments are not all the same kind of discourse. Some are real basketball analysis, some are unsupported hot takes, and some are just emotional reactions in the moment.

The classifier will not judge whether a take is correct. It will classify what kind of take it is.

## Labels

I will use three labels.

**`analysis`**: The post makes a basketball argument using specific evidence, comparison, statistics, tactical observation, or causal reasoning.

- "The Thunder are using Chet as the weak-side helper more often, which lets Dort stay attached at the point of attack."
- "Brunson's efficiency against switches is why this matchup is hard for Cleveland; when a big is on him, he gets into the paint before the help is set."

**`hot_take`**: The post makes a bold or provocative basketball claim without enough specific evidence to support it.

- "The Suns are cooked. This core is never winning anything."
- "Anthony Edwards is already better than Tatum and it is not close."

**`reaction`**: The post mainly expresses emotion, humor, celebration, frustration, or disbelief about a specific moment.

- "I cannot believe he hit that shot. That was insane."
- "This team is going to give me a heart attack every fourth quarter."

My basic rule: if there is real reasoning, label it `analysis`; if there is a broad unsupported claim, label it `hot_take`; if it is mostly a feeling or joke, label it `reaction`.

## Hard Edge Cases

The hardest boundary is between `analysis` and `hot_take`. A comment can include a stat but still use it like decoration instead of evidence.

Example: "LeBron is overrated. His playoff win rate against top seeds is below .500."

Decision: I would label this `hot_take` unless the comment explains why that stat matters and connects it to a fuller argument.

Another hard case is an emotional complaint with a basketball detail.

Example: "Fire the coach. These rotations are embarrassing."

Decision: I would label this `reaction` if it stops there, `hot_take` if it becomes a broad unsupported claim about the coach, and `analysis` only if it explains which rotations failed and why.

Sarcasm can also be difficult.

Example: "Yeah, give their best shooter another wide-open corner three. Genius defense."

Decision: I would label this `reaction` if it is just a live-game joke or complaint. If it goes on to explain the defensive mistake, I would label it `analysis`.

As I annotate, I will keep notes on at least three real examples that made me pause, including which labels they could fit and what I decided.

After scraping the first dataset, these were three difficult cases:

- "OKC was 19 games better than the Wolves this season. (Thunder in 5)." I labeled this `hot_take` because it uses one stat to support a prediction, but does not explain the matchup.
- "Jokic is 1-6 in the playoffs against 50+ win teams..." I labeled this `analysis` because it is arguing with a specific stat, even though the wording is very hot-take-heavy.
- "Teams aren't developing enough depth..." I labeled this `hot_take` because it makes a broad claim about team development with limited concrete evidence.

## Data Collection

I collected **200 public r/nba comments** and saved them in one CSV file in the repo: `rnba_takemeter_dataset.csv`. The CSV has:

- `text`
- `label`
- `notes`

I used public Reddit archive data after Reddit's direct unauthenticated JSON endpoint returned a 403 in this environment. The final label count is:

| Label | Count |
| --- | ---: |
| `analysis` | 70 |
| `hot_take` | 65 |
| `reaction` | 65 |

No label is over 70% of the dataset. The notebook will split this single CSV into train, validation, and test sets automatically using a 70% / 15% / 15% split.

## Evaluation

I will compare my fine-tuned model against a zero-shot Groq `llama-3.3-70b-versatile` baseline on the same test set.

I will report accuracy, per-class precision, per-class recall, per-class F1, and a confusion matrix. Accuracy is not enough because a model could look decent by overpredicting the most common label. Per-class metrics matter because I need to know whether the model is especially bad at one discourse type, especially `analysis`.

## Definition of Success

For the classifier to be genuinely useful, I want at least **75% accuracy**, at least **0.70 F1 for each label**, and at least **0.75 precision for `analysis`**. The `analysis` precision matters because calling weak comments "analysis" would make the tool less trustworthy.

For a low-stakes community sorting tool, I would accept **70% accuracy** and **0.65 F1 per label**, as long as the failure modes are clearly documented. I would not use it for moderation decisions.

## AI Tool Plan

For label stress-testing, I will ask an AI tool to generate 5-10 borderline r/nba-style comments using my label definitions. If I cannot classify those cleanly, I will tighten the definitions before labeling the real dataset.

For annotation assistance, I may use an LLM to pre-label a small batch, but I will manually review every label. If I do this, I will track it with a column like `prelabeled_by_ai` and disclose it later.

For failure analysis, I will give an AI tool the wrong predictions and ask it to look for patterns. I will verify any patterns myself by rereading the examples and checking the confusion matrix.

If I add stretch features later, I will update this plan first.
