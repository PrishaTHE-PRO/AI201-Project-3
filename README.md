# TakeMeter

TakeMeter is a text classifier for r/nba comments. It classifies each comment by the kind of discourse it uses: actual basketball analysis, unsupported hot take, or immediate reaction. The goal is not to decide whether a comment is correct. The goal is to identify the style and quality of the take.

## Community and Labels

I chose r/nba because the community has a lot of active, text-heavy discussion about players, teams, playoff games, trades, coaching, and awards. The comments vary enough to make classification interesting: some users explain matchups or statistics, some make confident claims without evidence, and some are just reacting emotionally to a game or news item.

The three labels are:

| Label | Definition |
| --- | --- |
| `analysis` | A comment that makes a basketball argument using specific evidence, comparison, statistics, tactical observation, or causal reasoning. |
| `hot_take` | A bold or provocative basketball claim without enough specific evidence to support it. |
| `reaction` | A comment mainly expressing emotion, humor, celebration, frustration, or disbelief about a specific moment. |

The hardest boundary is between `analysis` and `hot_take`. A comment can mention one stat but still use it as decoration for an unsupported claim. My rule was that the stat had to be explained and connected to the argument for the comment to count as `analysis`.

## Dataset

I collected 200 public r/nba comments and saved them in [rnba_takemeter_dataset.csv](rnba_takemeter_dataset.csv). The CSV has three columns: `text`, `label`, and `notes`. Reddit's direct unauthenticated JSON endpoint returned 403 in this environment, so I used a public Reddit archive API through [scrape_rnba_dataset.py](scrape_rnba_dataset.py).

Label distribution:

| Label | Count |
| --- | ---: |
| `analysis` | 70 |
| `hot_take` | 65 |
| `reaction` | 65 |

No label is over 70% of the dataset. The notebook handled the train/validation/test split automatically using 70% / 15% / 15%.

Three difficult annotation examples:

| Comment | Final Label | Why It Was Hard |
| --- | --- | --- |
| "OKC was 19 games better than the Wolves this season. (Thunder in 5)." | `hot_take` | It uses a real stat, but the matchup prediction is not explained. |
| "Jokic is 1-6 in the playoffs against 50+ win teams..." | `analysis` | The wording is very hot-take-like, but the comment is arguing from a specific statistic. |
| "Teams aren't developing enough depth..." | `hot_take` | It sounds analytical, but the claim is broad and has limited concrete support. |

## Model and Training

The fine-tuned model started from `distilbert-base-uncased`. I used it as a three-class sequence classifier with the labels `analysis`, `hot_take`, and `reaction`.

Key setup:

| Setting | Value |
| --- | --- |
| Base model | `distilbert-base-uncased` |
| Number of labels | 3 |
| Dataset size | 200 examples |
| Split | 70% train / 15% validation / 15% test |

I chose DistilBERT because it is small enough to fine-tune quickly in Colab but still strong enough for a short text classification task.

## Baseline

Before fine-tuning, I ran a zero-shot baseline using Groq's `llama-3.3-70b-versatile`. The prompt included the r/nba task, the three label definitions, one example per label, and instructions to output only one of the valid label names.

Baseline overall accuracy on the 30-example test set:

| Model | Accuracy |
| --- | ---: |
| Groq zero-shot baseline | 0.6333 |
| Fine-tuned DistilBERT | 0.3333 |

Baseline per-class metrics from the Colab output should be pasted here:

| Label | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| `analysis` | TODO | TODO | TODO |
| `hot_take` | TODO | TODO | TODO |
| `reaction` | TODO | TODO | TODO |

## Fine-Tuned Evaluation

The fine-tuned model performed worse than the zero-shot baseline. Its overall accuracy was 0.3333 on the 30-example test set.

Fine-tuned per-class metrics recovered from the saved confusion matrix:

| Label | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| `analysis` | 0.368 | 0.636 | 0.467 |
| `hot_take` | 0.273 | 0.300 | 0.286 |
| `reaction` | 0.000 | 0.000 | 0.000 |

Fine-tuned confusion matrix:

| True Label | Predicted `analysis` | Predicted `hot_take` | Predicted `reaction` |
| --- | ---: | ---: | ---: |
| `analysis` | 7 | 4 | 0 |
| `hot_take` | 7 | 3 | 0 |
| `reaction` | 5 | 4 | 0 |

The biggest issue is that the fine-tuned model never predicted `reaction`. That means it did not learn the intended boundary between immediate emotional responses and broader claims. Instead, it collapsed the task into mostly `analysis` vs. `hot_take`.

## Failure Analysis

The confusion matrix shows a strong directional pattern: every true `reaction` example was classified as either `analysis` or `hot_take`. The model also confused `hot_take` with `analysis` often, with 7 out of 10 true `hot_take` examples predicted as `analysis`.

This suggests the model learned surface cues more than the intended discourse categories. Longer comments or comments with basketball vocabulary may have been pulled toward `analysis`, even when the argument was weak. Short comments with any evaluative claim may have been pulled toward `hot_take`, even when they were really just reacting to a moment.

Specific wrong predictions from the Colab test output should be pasted here:

| Text | True Label | Predicted Label | Analysis |
| --- | --- | --- | --- |
| TODO | TODO | TODO | Explain why the model likely failed. |
| TODO | TODO | TODO | Explain whether the error was label ambiguity, sarcasm, post length, or weak evidence. |
| TODO | TODO | TODO | Explain what training data or label rule would help. |

Based on the confusion matrix, I expect the most common failure examples to involve reactions that contain basketball words and hot takes that mention a stat or matchup without really explaining it.

## Sample Classifications

Paste 3-5 fine-tuned model demo outputs here, including confidence scores from the notebook:

| Comment | Predicted Label | Confidence | Notes |
| --- | --- | ---: | --- |
| TODO | TODO | TODO | Include at least one correct prediction and why it makes sense. |
| TODO | TODO | TODO | Include at least one incorrect prediction and what went wrong. |
| TODO | TODO | TODO |  |

## What the Model Captured vs. What I Intended

I intended the model to learn the difference between evidence-based reasoning, unsupported claims, and immediate emotional reactions. The fine-tuned model did not fully learn that structure. It appears to have learned rough surface patterns instead: comments that look more detailed or basketball-specific lean toward `analysis`, while many other comments lean toward `hot_take`. The complete failure to predict `reaction` shows that the model missed one of the core discourse categories.

This is probably a mix of small dataset size, noisy labels, and hard boundaries. The labels make sense conceptually, but 200 examples may not be enough for the model to learn subtle differences like "emotional tactical complaint" vs. "unsupported coaching claim." To improve the model, I would add more reaction examples, especially reactions that include basketball vocabulary, and more borderline examples where a stat is present but not actually used well.

## Spec Reflection

One way the spec helped was by forcing the zero-shot baseline before fine-tuning. That made the final result more meaningful: the fine-tuned model did not just need to get a number, it needed to beat a general model with no task-specific training. In this case, it did not, which is important to report honestly.

One way my implementation diverged from the original plan was data collection. I planned to scrape Reddit directly, but unauthenticated Reddit JSON returned 403 in this environment. I used a public Reddit archive API instead so the data still came from public r/nba comments and stayed reproducible.

## AI Usage

I used AI assistance in two main ways.

First, I used AI to help draft and tighten the label taxonomy in `planning.md`. I gave the project requirements and asked for labels that would be mutually exclusive and grounded in r/nba discourse. I kept the three-label structure but edited the definitions to focus on discourse style instead of whether a take was correct.

Second, I used AI assistance to create the dataset scraping script. The script pulled public r/nba comments, wrote a single CSV, and added notes for some borderline cases. I reviewed the generated label rules and changed them when the first validation pass over-labeled short evaluative claims as `reaction`.

For failure analysis, I used AI to identify patterns from the confusion matrix. The main pattern it surfaced was that the fine-tuned model never predicted `reaction` and often confused `hot_take` with `analysis`. I verified that myself from the saved confusion matrix before writing the analysis.

## Demo Video Plan

The demo should be 3-5 minutes and show:

1. The fine-tuned model classifying 3-5 comments with label and confidence visible.
2. One correct prediction and why it is reasonable.
3. One incorrect prediction and what went wrong.
4. A short walkthrough of this README's evaluation section, especially the baseline comparison and confusion matrix.

The video file itself is not included in this repo yet.
