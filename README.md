# Output Budgets and Wording Sensitivity in Small Language Models

**A paired and crossed evaluation of rule transfer** · Roman Gradinar · v1.0 · 27 December 2026

[Read the preprint (PDF)](paper.pdf) · [Markdown version](PAPER.md)

This is an exploratory, not peer-reviewed research report. We study behavioral robustness, not consciousness or internal understanding.

## Main findings

- Paired cap study: 360 prompt–model pairs, 720 model outputs. Raising the output cap from 128 to 1,024 increased explicit correct final answers from 162/360 (45.0%) to 195/360 (54.2%); 45 → 4 length stops. Exact normalized string-match correctness stayed 64/360.
- Crossed experiment: 20 novel source groups × 4 wording/rule conditions × 6 fixed local model snapshots = 480 outputs. 263/480 valid correct integers, no parse failures or length stops. Wording −4.6 pp (95% group bootstrap interval −7.9 to −1.2); rule +0.4 pp (−16.3 to +16.3); interaction +2.5 pp (−4.2 to +10.0).
- Findings are conditional on selected tasks and models. The 1,200 outputs are not independent questions; the two studies are not pooled. The rule effect is inconclusive. There was no independent blind rescoring of the first study.

![Factorial accuracy and effects](figures/factorial_results.png)

## Reproduce the archive

Python 3.10+; standard library only. No API keys or model downloads are required.

```bash
python3 reproduce.py
```

The script recalculates the scored outputs and summaries from the frozen prompts, raw JSONL and archived human/AI-assisted answer labels. It verifies response keys, dataset hashes, snapshot digests and headline counts. It does not independently validate the historical judgment labels or regenerate model responses.

Optional: `python3 make_paper.py` regenerates the figures and PDF (requires matplotlib; use a separate environment). The figure and PDF previews are local artifacts not tracked in the repository.

## Layout

- Root files: original local 128-token study, prompt table, raw responses, model metadata and scoring logic.
- `replication_1024/`: matched 1,024-token responses, paired scoring/adjudications and comparison analysis.
- `factorial_2x2/`: 80 frozen prompts, 480 responses, JSON grading, factorial analysis.
- `ai_rule_transfer_pilot/`: synthetic task generator and its task table; no hosted model responses.
- `paper.pdf`, `PAPER.md`, `figures/`: publication and figures.

The historical inference scripts accompany the archive. For an optional new replay use a copy, preserve the frozen raw files, verify all model digests and Ollama 0.40.25, and keep settings fixed. Running the archived scorer needs no service. The full original model-show output has been minimized to keep relevant snapshot information without local filesystem paths or redistributing model templates/licenses. Model weights are not included.

## Citation and disclosures

Gradinar, R. (2026). *Output Budgets and Wording Sensitivity in Small Language Models: A Paired and Crossed Evaluation of Rule Transfer*. Version 1.0, research preprint.

External paid API cost: zero; hardware/electricity/time not included. ChatGPT assisted coding, execution, analysis and drafting. No human participant or customer data. No claim of endorsement by model providers. No independent peer review. See paper for limitations and related work. No explicit reuse license has yet been assigned; necessary third-party model licenses apply separately to their weights, which are not distributed here.
