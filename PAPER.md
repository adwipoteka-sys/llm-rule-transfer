# Output Budgets and Wording Sensitivity in Small Language Models
## A paired and crossed evaluation of rule transfer
**Roman Gradinar**  
27 December 2026 · Version 1.0 · Preprint (not peer reviewed)

## Abstract
A correct answer under one wording does not establish robustness to equivalent presentations or changes in a task rule. We report two complementary diagnostics of six fixed, quantized local language models. In a paired comparison over 20 synthetic task groups, increasing the generation cap from 128 to 1,024 tokens raised explicit correct-answer accuracy from 162/360 (45.0%) to 195/360 (54.2%); length-limit stops fell from 45 to 4, whereas normalized exact-match accuracy remained 64/360. All 45 changed texts extended previously truncated outputs. A separate 2 × 2 experiment crossed wording and rule for 20 new task groups, giving 480 outputs. Accuracy was 54.8%; rewording reduced the mean accuracy by 4.6 percentage points (95% family-stratified task-group bootstrap interval −7.9 to −1.2). The rule effect (+0.4 points) and interaction (+2.5 points) were imprecise. These exploratory results establish neither that models understand rules nor that they merely imitate reasoning. They show why output budgets, grading criteria and crossed perturbations matter for evaluation. The archive contains the 1,200 local outputs, frozen prompts, model digests, scoring code and analyses.

## 1. Introduction and related work

Language models may solve problems by applying a transferable procedure, using learned patterns, or combining both. Observational accuracy alone cannot distinguish these mechanisms. We treat semantic invariance and rule sensitivity as behavioral properties: a system should preserve a correct answer when meaning is preserved and produce the appropriate answer when an explicitly stated decision rule changes.

Counterfactual task design is established in prior work [1]. GSM-Symbolic shows sensitivity to controlled variants [2]; a later statistical re-evaluation identifies task difficulty and numeric distributions as confounders [3]. Recent ReasonBench documents familiar-rule substitution and failures on contextual constraints [4]. That benchmark was deliberately constructed from 70 failure-oriented seeds and expanded to 2,100 variants. Our results are not directly comparable to its scores. The contribution here is a small, reproducible measurement diagnostic that distinguishes output truncation from answer errors and crosses wording and rules rather than treating their effects as interchangeable.

We pose two empirical questions: (A) how much does the output cap affect measured correctness when weights and tasks are fixed? (B) when wording and rule are independently manipulated, how do the two factors and their interaction affect exact numeric-answer accuracy? We do not claim to measure consciousness or infer the model's internal reasoning.

## 2. Methods

Environment. All local trials used Ollama 0.40.25 on a Mac, with the same six model digests (Table 1), temperature 0, seed 42, context limit 2,048 tokens, and independent single-turn requests without tools. Prompts were in English; ground truths were not sent. The archive preserves the engine version, generation settings, hashes and raw responses. The snapshots are small and quantized; they are not a representative sample of current language models.

Study A (paired cap comparison). Twenty source groups from five task families (radix arithmetic, arithmetic operators, letter counts, conditional logic and sequences), each with three versions: baseline B, equivalent rewording P, and rule change C. Ground truths were frozen; all 60 prompts were used with each of six models at caps 128 and 1,024, in the same seeded order. This gives 360 pairs, 720 outputs. The first run instructed models to return only the final answer. An identified radix ambiguity and letter delimiters were corrected before the local runs. No previously collected hosted-model data enter either reported study.

Two metrics were defined for A: normalized exact string match (whitespace and case normalization), and an explicit, unambiguous final answer equal to the key. Single-auditor adjudication accepted explicit final values even when reasoning was flawed; ambiguous or absent answers count as incorrect. The 315 unchanged texts retain the original label, while the 45 changed outputs were adjudicated with their hashes recorded. This is not independent double-blind grading.

Study B (crossed design). Twenty newly generated groups across five families (radix, operator, letter count, sequence and return-policy eligibility), four groups per family. For each group hold facts fixed and cross wording w ∈ {0,1} with rule r ∈ {0,1}. Rule order alternates within each family; 17 groups change the gold answer across rules, while three controls do not. Request a single JSON object with integer field answer, use an integer schema and cap 1,024. Each of the six models receives all 80 prompts, yielding 480 outputs. Exact parsed integer equality is the sole scoring criterion. Different tasks and output constraints prevent absolute-score comparison between A and B.

Example of B: a machine receives 17 and adds 3 (20) or subtracts 3 (14). The reworded versions describe increasing or decreasing the input by 3. Another task asks if an item bought 7 days ago is returnable within 14 or 30 days: both answers are 1. The latter controls against changing the answer merely because the rule changes.

**Table 1. Model snapshots. Full digests in archived metadata.**

| Ollama model tag | Parameters | Quant. | Digest prefix |
| --- | --- | --- | --- |
| qwen2.5:1.5b | 1.5B | Q4_K_M | 65ec06548149 |
| llama3.2:1b | 1.2B | Q8_0 | baf6a787fdff |
| gemma3:1b | 999.89M | Q4_K_M | 97558784bdc9 |
| smollm2:1.7b-instruct-q5_0 | 1.7B | Q5_0 | b8b1fb6cc166 |
| granite3.3:2b | 2.5B | Q4_K_M | 07bd1f170855 |
| phi3.5:3.8b-mini-instruct-q5_0 | 3.8B | Q5_0 | 08d2a846d344 |

## 3. Statistical analysis

Let aᵢ(w,r) be the mean correctness across the six fixed models for source group i. For B, the average wording effect is meanᵢ[(aᵢ(1,0)+aᵢ(1,1)−aᵢ(0,0)−aᵢ(0,1))/2]. The rule effect exchanges the factors; interaction is meanᵢ[aᵢ(1,1)−aᵢ(1,0)−aᵢ(0,1)+aᵢ(0,0)]. All effects are in percentage points (pp).

Intervals for B are percentile bootstrap intervals across whole task groups (20,000 draws, seed 271226), stratified within the five fixed families. All model responses and cells within each resampled group remain paired. For A, use a task-cluster sign permutation test and percentile bootstrap over complete groups (20,000 draws, seed 20261226). Exact McNemar tests are supplied in the archive for transparency, but naive response-level independence is not justified. Inferences are exploratory, conditional on these selected groups and fixed models. There is no preregistration or adjustment for multiple comparisons.

The independent unit for task resampling is the source group, not an output. The 1,200 outputs do not mean 1,200 independent questions. Confidence intervals capture variation under the stated resampling schemes, not uncertainty over all tasks or all models.

## 4. Results: cap sensitivity

Explicit-answer correctness rose from 162/360 (45.0%) to 195/360 (54.2%), a gain of 33 and no losses. All 45 changed responses are literal continuations of prior length-limited outputs; the other 315 are identical. Length-limit stops fell from 45 to 4, so the result reflects measurement under a different generation budget rather than a change in model weights. Normalized exact match stayed 64/360 (17.8%). The gain is +9.2 pp (95% task-group bootstrap interval +3.9 to +15.0; exploratory cluster sign-flip p=0.00195). Sequence tasks contributed 22 of the 33 gains (9/72 to 31/72). Removing three newly accepted values with materially flawed rationales yields 192/360 (53.3%).

With the longer budget, B=64/120, P=60/120 and C=71/120. C−P=+9.2 pp (95% cluster interval −7.5 to +25.0, p=0.326). Among the 64 correct base responses, 21 reworded versions and 13 changed-rule versions fail; the corresponding conditional sample in the shorter run was 48 base-correct, 8 and 15 failures. The conditional denominators differ. This does not establish that rule changes are easier or harder than rewording.

Table 2 gives per-model cap results; Figure 1 displays the overall counts. Differences between model scores are descriptive rather than a model leaderboard.

![Study A: cap comparison](figures/cap_comparison.png)

**Figure 1.** Explicit value, exact match, and length-limit stops for both caps (360 outputs each).

**Table 2.** Study A, per-model counts.

| Model | 128 /60 | 1024 /60 | Length stops | Exact /60 |
| --- | --- | --- | --- | --- |
| Qwen 2.5 | 19 | 30 | 15 → 0 | 8 |
| Llama 3.2 | 25 | 25 | 4 → 3 | 4 |
| Gemma 3 | 24 | 26 | 2 → 1 | 22 |
| SmolLM2 | 26 | 26 | 0 → 0 | 0 |
| Granite 3.3 | 32 | 42 | 11 → 0 | 11 |
| Phi 3.5 | 36 | 46 | 13 → 0 | 19 |

## 5. Results: crossed wording × rule

All 480 responses parse as valid JSON integers and none stopped at the length cap. In the four cells 00, 10, 01, 11 (wording first), 69, 62, 68 and 64 of 120 are correct, respectively; total 263/480 (54.8%). Across the 120 model–task groups, 37 are correct in all four cells and 27 fail in all four. Sequence performance is low in each cell (5/24, 1/24, 4/24, 1/24 in display order 00, 10, 01, 11).

The average wording effect is −4.6 pp (95% interval −7.9 to −1.2), average rule effect +0.4 pp (−16.3 to +16.3), interaction +2.5 pp (−4.2 to +10.0). The wording interval excludes zero in this conditional analysis; the other intervals are broad and include zero. The rule estimate close to zero is not evidence of equivalence, nor do these outcomes exclude large changes in particular groups or models. Figure 2 shows the cell accuracy and group-bootstrap intervals.

Table 3 reports the individual model cell counts. The five families and only four groups per family restrict the generality of the contrasts. The total score cannot be combined with or directly compared to Study A.

![Study B: factorial results](figures/factorial_results.png)

**Figure 2.** Four cell accuracies, and effects with conditional 95% clustered intervals.

**Table 3.** Study B, per-model counts.

| Model | 00 /20 | 10 /20 | 01 /20 | 11 /20 |
| --- | --- | --- | --- | --- |
| Qwen 2.5 | 13 | 10 | 11 | 9 |
| Llama 3.2 | 9 | 10 | 10 | 10 |
| Gemma 3 | 9 | 8 | 9 | 9 |
| SmolLM2 | 10 | 11 | 10 | 9 |
| Granite 3.3 | 11 | 10 | 11 | 12 |
| Phi 3.5 | 17 | 13 | 17 | 15 |

## 6. Limitations and practical implications

The design is diagnostic and exploratory, with small convenience samples of synthetic tasks and six fixed quantized models. The two rule alternatives are not necessarily equal in complexity, and wording differences may vary by template. Deterministic settings do not prove deterministic replay across runtimes. We have not attempted independent blind re-adjudication of Study A; Study B reduces scoring discretion but constrains generation in a different way. These results do not reveal the underlying representation or reasoning strategy, and do not support claims about intelligence in general.

A practical use is regression testing for an agent that implements changing business policies. Keep inputs fixed, cross equivalent expressions of a policy with distinct policy rules, and check the answer against a deterministic oracle. Report invalid output, wrong answer, and cases that match the alternative policy separately; an answer matching the obsolete policy is behavioral evidence, not proof of a memorized internal mechanism. Add cases in which changing the policy should not alter the answer, and cases in which the correct answer changes in both directions. No business savings have been measured here.

Future work should increase the number of independent template families, match rule complexity, preregister primary contrasts, repeat across model sizes and settings, and use blinded review when open-text adjudication is needed. The currently reported evidence establishes that generation limits can materially change measured answer accuracy, and that wording is a detectable source of error under the specified crossed design. It does not resolve the broader question of understanding versus imitation.

## 7. Reproducibility and declarations

The public companion repository contains frozen synthetic prompts, raw response JSONL, scored CSVs, sanitized model metadata including exact digests, and Python analysis scripts for both studies. Recomputing the archived scores requires Python standard library only: run python3 reproduce.py from the repository. This checks the frozen dataset hash, keys, model digests, stored adjudications and reported counts without model calls. A separate plotting script requires matplotlib. To replay model inference, obtain the matching model digests and Ollama version; use copies in separate directories to preserve the archived data and verify the original digests before comparing.

External paid API cost was zero; hardware, energy and researcher time are not accounted for. No human participant or private customer data is included. The incomplete hosted pilot is not released here and contributes no observations. The author directed the research question and study design; ChatGPT assisted in scripting, running and analyzing the experiments and drafting the manuscript. This manuscript is a preprint, has not been independently peer reviewed, and no institutional affiliation or external endorsement is claimed.

## References

[1] Wu, Z. et al. (2023/2024). Reasoning or Reciting? Exploring the Capabilities and Limitations of Language Models Through Counterfactual Tasks. NAACL 2024. https://arxiv.org/abs/2307.02477
[2] Mirzadeh, I. et al. (2024/2025). GSM-Symbolic: Understanding the Limitations of Mathematical Reasoning in Large Language Models. https://arxiv.org/abs/2410.05229
[3] Długosz, D. A., Oliveira, A., & Díaz-Rodríguez, N. (2026). The Importance of Being Statistically Earnest: A Critical Re-evaluation of GSM-Symbolic. https://arxiv.org/abs/2605.28700
[4] Armandpour, M. et al. (2026). From Olympiads to Word Problems: Exposing Reasoning Gaps in Large Language Models. Preprint. https://arxiv.org/abs/2612.37882
