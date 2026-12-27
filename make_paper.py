from pathlib import Path
import json,textwrap,math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib import rcParams
from matplotlib.font_manager import FontProperties
P=Path(__file__).resolve().parent
C=json.loads((P/'replication_1024/comparison_summary.json').read_text())
F=json.loads((P/'factorial_2x2/summary.json').read_text())
M=json.loads((P/'local_model_metadata.json').read_text())
title="Output Budgets and Wording Sensitivity in Small Language Models"
subtitle="A paired and crossed evaluation of rule transfer"
author="Roman Gradinar"
date="27 December 2026 · Version 1.0 · Preprint (not peer reviewed)"
abstract="A correct answer under one wording does not establish robustness to equivalent presentations or changes in a task rule. We report two complementary diagnostics of six fixed, quantized local language models. In a paired comparison over 20 synthetic task groups, increasing the generation cap from 128 to 1,024 tokens raised explicit correct-answer accuracy from 162/360 (45.0%) to 195/360 (54.2%); length-limit stops fell from 45 to 4, whereas normalized exact-match accuracy remained 64/360. All 45 changed texts extended previously truncated outputs. A separate 2 × 2 experiment crossed wording and rule for 20 new task groups, giving 480 outputs. Accuracy was 54.8%; rewording reduced the mean accuracy by 4.6 percentage points (95% family-stratified task-group bootstrap interval −7.9 to −1.2). The rule effect (+0.4 points) and interaction (+2.5 points) were imprecise. These exploratory results establish neither that models understand rules nor that they merely imitate reasoning. They show why output budgets, grading criteria and crossed perturbations matter for evaluation. The archive contains the 1,200 local outputs, frozen prompts, model digests, scoring code and analyses."
sections=[
("1. Introduction and related work",[
"Language models may solve problems by applying a transferable procedure, using learned patterns, or combining both. Observational accuracy alone cannot distinguish these mechanisms. We treat semantic invariance and rule sensitivity as behavioral properties: a system should preserve a correct answer when meaning is preserved and produce the appropriate answer when an explicitly stated decision rule changes.",
"Counterfactual task design is established in prior work [1]. GSM-Symbolic shows sensitivity to controlled variants [2]; a later statistical re-evaluation identifies task difficulty and numeric distributions as confounders [3]. Recent ReasonBench documents familiar-rule substitution and failures on contextual constraints [4]. That benchmark was deliberately constructed from 70 failure-oriented seeds and expanded to 2,100 variants. Our results are not directly comparable to its scores. The contribution here is a small, reproducible measurement diagnostic that distinguishes output truncation from answer errors and crosses wording and rules rather than treating their effects as interchangeable.",
"We pose two empirical questions: (A) how much does the output cap affect measured correctness when weights and tasks are fixed? (B) when wording and rule are independently manipulated, how do the two factors and their interaction affect exact numeric-answer accuracy? We do not claim to measure consciousness or infer the model's internal reasoning."
]),
("2. Methods",[
"Environment. All local trials used Ollama 0.40.25 on a Mac, with the same six model digests (Table 1), temperature 0, seed 42, context limit 2,048 tokens, and independent single-turn requests without tools. Prompts were in English; ground truths were not sent. The archive preserves the engine version, generation settings, hashes and raw responses. The snapshots are small and quantized; they are not a representative sample of current language models.",
"Study A (paired cap comparison). Twenty source groups from five task families (radix arithmetic, arithmetic operators, letter counts, conditional logic and sequences), each with three versions: baseline B, equivalent rewording P, and rule change C. Ground truths were frozen; all 60 prompts were used with each of six models at caps 128 and 1,024, in the same seeded order. This gives 360 pairs, 720 outputs. The first run instructed models to return only the final answer. An identified radix ambiguity and letter delimiters were corrected before the local runs. No previously collected hosted-model data enter either reported study.",
"Two metrics were defined for A: normalized exact string match (whitespace and case normalization), and an explicit, unambiguous final answer equal to the key. Single-auditor adjudication accepted explicit final values even when reasoning was flawed; ambiguous or absent answers count as incorrect. The 315 unchanged texts retain the original label, while the 45 changed outputs were adjudicated with their hashes recorded. This is not independent double-blind grading.",
"Study B (crossed design). Twenty newly generated groups across five families (radix, operator, letter count, sequence and return-policy eligibility), four groups per family. For each group hold facts fixed and cross wording w ∈ {0,1} with rule r ∈ {0,1}. Rule order alternates within each family; 17 groups change the gold answer across rules, while three controls do not. Request a single JSON object with integer field answer, use an integer schema and cap 1,024. Each of the six models receives all 80 prompts, yielding 480 outputs. Exact parsed integer equality is the sole scoring criterion. Different tasks and output constraints prevent absolute-score comparison between A and B.",
"Example of B: a machine receives 17 and adds 3 (20) or subtracts 3 (14). The reworded versions describe increasing or decreasing the input by 3. Another task asks if an item bought 7 days ago is returnable within 14 or 30 days: both answers are 1. The latter controls against changing the answer merely because the rule changes."
]),
("3. Statistical analysis",[
"Let aᵢ(w,r) be the mean correctness across the six fixed models for source group i. For B, the average wording effect is meanᵢ[(aᵢ(1,0)+aᵢ(1,1)−aᵢ(0,0)−aᵢ(0,1))/2]. The rule effect exchanges the factors; interaction is meanᵢ[aᵢ(1,1)−aᵢ(1,0)−aᵢ(0,1)+aᵢ(0,0)]. All effects are in percentage points (pp).",
"Intervals for B are percentile bootstrap intervals across whole task groups (20,000 draws, seed 271226), stratified within the five fixed families. All model responses and cells within each resampled group remain paired. For A, use a task-cluster sign permutation test and percentile bootstrap over complete groups (20,000 draws, seed 20261226). Exact McNemar tests are supplied in the archive for transparency, but naive response-level independence is not justified. Inferences are exploratory, conditional on these selected groups and fixed models. There is no preregistration or adjustment for multiple comparisons.",
"The independent unit for task resampling is the source group, not an output. The 1,200 outputs do not mean 1,200 independent questions. Confidence intervals capture variation under the stated resampling schemes, not uncertainty over all tasks or all models."
]),
("4. Results: cap sensitivity",[
"Explicit-answer correctness rose from 162/360 (45.0%) to 195/360 (54.2%), a gain of 33 and no losses. All 45 changed responses are literal continuations of prior length-limited outputs; the other 315 are identical. Length-limit stops fell from 45 to 4, so the result reflects measurement under a different generation budget rather than a change in model weights. Normalized exact match stayed 64/360 (17.8%). The gain is +9.2 pp (95% task-group bootstrap interval +3.9 to +15.0; exploratory cluster sign-flip p=0.00195). Sequence tasks contributed 22 of the 33 gains (9/72 to 31/72). Removing three newly accepted values with materially flawed rationales yields 192/360 (53.3%).",
"With the longer budget, B=64/120, P=60/120 and C=71/120. C−P=+9.2 pp (95% cluster interval −7.5 to +25.0, p=0.326). Among the 64 correct base responses, 21 reworded versions and 13 changed-rule versions fail; the corresponding conditional sample in the shorter run was 48 base-correct, 8 and 15 failures. The conditional denominators differ. This does not establish that rule changes are easier or harder than rewording.",
"Table 2 gives per-model cap results; Figure 1 displays the overall counts. Differences between model scores are descriptive rather than a model leaderboard."
]),
("5. Results: crossed wording × rule",[
"All 480 responses parse as valid JSON integers and none stopped at the length cap. In the four cells 00, 10, 01, 11 (wording first), 69, 62, 68 and 64 of 120 are correct, respectively; total 263/480 (54.8%). Across the 120 model–task groups, 37 are correct in all four cells and 27 fail in all four. Sequence performance is low in each cell (5/24, 1/24, 4/24, 1/24 in display order 00, 10, 01, 11).",
"The average wording effect is −4.6 pp (95% interval −7.9 to −1.2), average rule effect +0.4 pp (−16.3 to +16.3), interaction +2.5 pp (−4.2 to +10.0). The wording interval excludes zero in this conditional analysis; the other intervals are broad and include zero. The rule estimate close to zero is not evidence of equivalence, nor do these outcomes exclude large changes in particular groups or models. Figure 2 shows the cell accuracy and group-bootstrap intervals.",
"Table 3 reports the individual model cell counts. The five families and only four groups per family restrict the generality of the contrasts. The total score cannot be combined with or directly compared to Study A."
]),
("6. Limitations and practical implications",[
"The design is diagnostic and exploratory, with small convenience samples of synthetic tasks and six fixed quantized models. The two rule alternatives are not necessarily equal in complexity, and wording differences may vary by template. Deterministic settings do not prove deterministic replay across runtimes. We have not attempted independent blind re-adjudication of Study A; Study B reduces scoring discretion but constrains generation in a different way. These results do not reveal the underlying representation or reasoning strategy, and do not support claims about intelligence in general.",
"A practical use is regression testing for an agent that implements changing business policies. Keep inputs fixed, cross equivalent expressions of a policy with distinct policy rules, and check the answer against a deterministic oracle. Report invalid output, wrong answer, and cases that match the alternative policy separately; an answer matching the obsolete policy is behavioral evidence, not proof of a memorized internal mechanism. Add cases in which changing the policy should not alter the answer, and cases in which the correct answer changes in both directions. No business savings have been measured here.",
"Future work should increase the number of independent template families, match rule complexity, preregister primary contrasts, repeat across model sizes and settings, and use blinded review when open-text adjudication is needed. The currently reported evidence establishes that generation limits can materially change measured answer accuracy, and that wording is a detectable source of error under the specified crossed design. It does not resolve the broader question of understanding versus imitation."
]),
("7. Reproducibility and declarations",[
"The public companion repository contains frozen synthetic prompts, raw response JSONL, scored CSVs, sanitized model metadata including exact digests, and Python analysis scripts for both studies. Recomputing the archived scores requires Python standard library only: run python3 reproduce.py from the repository. This checks the frozen dataset hash, keys, model digests, stored adjudications and reported counts without model calls. A separate plotting script requires matplotlib. To replay model inference, obtain the matching model digests and Ollama version; use copies in separate directories to preserve the archived data and verify the original digests before comparing.",
"External paid API cost was zero; hardware, energy and researcher time are not accounted for. No human participant or private customer data is included. The incomplete hosted pilot is not released here and contributes no observations. The author directed the research question and study design; ChatGPT assisted in scripting, running and analyzing the experiments and drafting the manuscript. This manuscript is a preprint, has not been independently peer reviewed, and no institutional affiliation or external endorsement is claimed."
])]
refs=[
"[1] Wu, Z. et al. (2023/2024). Reasoning or Reciting? Exploring the Capabilities and Limitations of Language Models Through Counterfactual Tasks. NAACL 2024. https://arxiv.org/abs/2307.02477",
"[2] Mirzadeh, I. et al. (2024/2025). GSM-Symbolic: Understanding the Limitations of Mathematical Reasoning in Large Language Models. https://arxiv.org/abs/2410.05229",
"[3] Długosz, D. A., Oliveira, A., & Díaz-Rodríguez, N. (2026). The Importance of Being Statistically Earnest: A Critical Re-evaluation of GSM-Symbolic. https://arxiv.org/abs/2605.28700",
"[4] Armandpour, M. et al. (2026). From Olympiads to Word Problems: Exposing Reasoning Gaps in Large Language Models. Preprint. https://arxiv.org/abs/2612.37882"]
names=list(M)
short=['Qwen 2.5','Llama 3.2','Gemma 3','SmolLM2','Granite 3.3','Phi 3.5']
t1=[[m,M[m]['details']['parameter_size'],M[m]['details']['quantization_level'],M[m]['digest'][:12]] for m in names]
t2=[[short[i],str(C['by_model'][m]['old_correct']),str(C['by_model'][m]['new_correct']),f"{C['by_model'][m]['old_length']} → {C['by_model'][m]['new_length']}",str(C['by_model'][m]['old_strict'])] for i,m in enumerate(names)]
t3=[[short[i]]+[str(F['by_model'][m][k]) for k in ('00','10','01','11')] for i,m in enumerate(names)]
headers1=['Ollama model tag','Parameters','Quant.','Digest prefix']
headers2=['Model','128 /60','1024 /60','Length stops','Exact /60']
headers3=['Model','00 /20','10 /20','01 /20','11 /20']
def mdtable(h,r): return '\n'.join(['| '+' | '.join(h)+' |','| '+' | '.join(['---']*len(h))+' |']+['| '+' | '.join(z)+' |' for z in r])
md=[f'# {title}',f'## {subtitle}',f'**{author}**  ',date,'','## Abstract',abstract,'']
for h,paras in sections:
 md+=['## '+h,'','\n\n'.join(paras),'']
 if h.startswith('2.'):
  md+=['**Table 1. Model snapshots. Full digests in archived metadata.**','',mdtable(headers1,t1),'']
 if h.startswith('4.'):
  md+=['![Study A: cap comparison](figures/cap_comparison.png)','','**Figure 1.** Explicit value, exact match, and length-limit stops for both caps (360 outputs each).','','**Table 2.** Study A, per-model counts.','',mdtable(headers2,t2),'']
 if h.startswith('5.'):
  md+=['![Study B: factorial results](figures/factorial_results.png)','','**Figure 2.** Four cell accuracies, and effects with conditional 95% clustered intervals.','','**Table 3.** Study B, per-model counts.','',mdtable(headers3,t3),'']
md+=['## References','']+refs
(P/'PAPER.md').write_text('\n'.join(md)+'\n')
rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.facecolor':'white','axes.labelcolor':'#26384a','text.color':'#182b3a','xtick.color':'#26384a','ytick.color':'#26384a','pdf.fonttype':42})
blue='#225f83'; teal='#2a9d8f'; gray='#b0bbc5'
fig,ax=plt.subplots(figsize=(7.5,3.4))
x=list(range(3)); vals=[[162,64,45],[195,64,4]]
for j,arr in enumerate(vals):
 bars=ax.bar([a+(j-.5)*.32 for a in x],arr,.32,color=[gray,blue][j],label=['128 tokens','1,024 tokens'][j])
 ax.bar_label(bars,padding=3,fontsize=9)
ax.set_xticks(x,['Explicit correct','Exact match','Length stops']);ax.set_ylabel('Outputs (of 360)');ax.set_ylim(0,240);ax.legend(frameon=False,loc='upper right');ax.grid(axis='y',alpha=.15);fig.tight_layout();fig.savefig(P/'figures/cap_comparison.png',dpi=200);plt.close(fig)
fig,(ax,bx)=plt.subplots(1,2,figsize=(8,3.6),gridspec_kw={'width_ratios':[1.15,1]})
k=['00','10','01','11']; v=[100*F['cells'][i]['correct']/120 for i in k]; bars=ax.bar(range(4),v,color=[blue,teal,blue,teal]);ax.bar_label(bars,labels=[f'{n:.1f}%' for n in v],padding=4,fontsize=9);ax.set_xticks(range(4),['00','10','01','11']);ax.set_ylim(0,75);ax.set_ylabel('Exact accuracy (%)');ax.set_xlabel('Wording / rule');ax.grid(axis='y',alpha=.15)
e=[F['effects'][z] for z in ['wording_main','rule_main','interaction']]; y=[2,1,0];m=[z['estimate_pp'] for z in e];lo=[z['estimate_pp']-z['bootstrap_95_pp'][0] for z in e];hi=[z['bootstrap_95_pp'][1]-z['estimate_pp'] for z in e];bx.errorbar(m,y,xerr=[lo,hi],fmt='o',color=blue,capsize=4);bx.axvline(0,color=gray,linestyle='--');bx.set_yticks(y,['Wording','Rule','Interaction']);bx.set_xlim(-20,20);bx.set_xlabel('Effect (percentage points)');bx.set_ylim(-.5,2.5);bx.grid(axis='x',alpha=.15);fig.tight_layout();fig.savefig(P/'figures/factorial_results.png',dpi=200);plt.close(fig)
# Scholarly PDF: fixed page groups, spacious single-column typography; ensure no overflows.
page_groups=[
[('title',title),('subtitle',subtitle),('author',author),('date',date),('heading','Abstract'),('para',abstract),('heading',sections[0][0]),*[('para',p) for p in sections[0][1]]],
[('heading',sections[1][0]),*[('para',p) for p in sections[1][1]],('caption','Table 1. Model snapshots. Full digests in metadata.'),('table',(headers1,t1))],
[('heading',sections[2][0]),*[('para',p) for p in sections[2][1]],('heading',sections[3][0]),*[('para',p) for p in sections[3][1]]],
[('heading','Study A | Detailed results'),('image','cap_comparison.png'),('caption','Figure 1. Counts by generation cap (360 outputs per condition).'),('caption','Table 2. Paired cap comparison, per-model counts.'),('table',(headers2,t2)),('heading',sections[4][0]),*[('para',p) for p in sections[4][1]]],
[('heading','Study B | Detailed results'),('image','factorial_results.png'),('caption','Figure 2. Cell accuracies and conditional group-bootstrap intervals.'),('caption','Table 3. Exact integer accuracy, per-model counts.'),('table',(headers3,t3)),('heading',sections[5][0]),*[('para',p) for p in sections[5][1][:1]]],
[('heading','6. Limitations and practical implications (continued)'),*[('para',p) for p in sections[5][1][1:]],('heading',sections[6][0]),*[('para',p) for p in sections[6][1]],('heading','References'),*[('reference',p) for p in refs]]
]
def draw_page(blocks,num,pdf):
 fig=plt.figure(figsize=(8.27,11.69));fig.text(.10,.962,'RESEARCH PREPRINT  /  DECEMBER 2026',fontsize=9,color=blue,weight='bold');fig.add_artist(plt.Line2D([.10,.90],[.948,.948],transform=fig.transFigure,color=blue,lw=1));fig.text(.10,.032,'Roman Gradinar  ·  Output budgets and wording sensitivity',fontsize=8,color='#566878');fig.text(.90,.032,str(num),fontsize=8,ha='right',color='#566878')
 y=.925
 fig.canvas.draw()
 renderer=fig.canvas.get_renderer()
 def wrap(text,size,weight='normal'):
  font=FontProperties(family='DejaVu Sans',size=size,weight=weight)
  maxwidth=fig.bbox.width*.80-5
  lines=[]; line=''
  for word in text.split():
   cand=(line+' '+word).strip()
   if line and renderer.get_text_width_height_descent(cand,font,ismath=False)[0]>maxwidth:
    lines.append(line);line=word
   else:line=cand
  if line:lines.append(line)
  return lines
 for kind,b in blocks:
  if kind=='title':
   for line in wrap(b,19,'bold'):fig.text(.10,y,line,fontsize=19,weight='bold',va='top');y-=.029
   y-=.006
  elif kind in ['subtitle','author','date','heading','caption']:
   size={'subtitle':13,'author':12,'date':9,'heading':13,'caption':9}[kind]
   fig.text(.10,y,b,fontsize=size,weight='bold' if kind in ['heading','author','caption'] else 'normal',color=blue if kind in ['heading','caption'] else '#182b3a',va='top')
   y-={'subtitle':.030,'author':.025,'date':.026,'heading':.026,'caption':.023}[kind]
  elif kind in ('para','reference'):
   size=10 if kind=='para' else 9
   lines=wrap(b,size)
   step=.0148 if kind=='para' else .0137
   for line in lines:fig.text(.10,y,line,fontsize=size,va='top');y-=step
   y-=.011
  elif kind=='image':
   arr=plt.imread(P/'figures'/b);h=.245 if b=='cap_comparison.png' else .26;ax=fig.add_axes([.10,y-h,.80,h]);ax.imshow(arr);ax.axis('off');y-=h+.007
  elif kind=='table':
   h,r=b; hh=.025*(len(r)+1);ax=fig.add_axes([.10,y-hh,.80,hh]);ax.axis('off')
   widths=[.49,.16,.15,.20] if len(h)==4 else [.29]+[.1775]*4
   tab=ax.table(cellText=r,colLabels=h,loc='center',cellLoc='center',colWidths=widths,bbox=[0,0,1,1]);tab.auto_set_font_size(False);tab.set_fontsize(8)
   for (row,col), cell in tab.get_celld().items():
    cell.set_edgecolor('white');cell.set_facecolor(blue if row==0 else ('#eef4f6' if row%2 else '#f7f9fa'));cell.set_text_props(color='white' if row==0 else '#182b3a',weight='bold' if row==0 else 'normal')
   y-=hh+.016
 if y<.06:raise RuntimeError(f'Page {num} overflow: {y}')
 pdf.savefig(fig);fig.savefig(P/'figures'/f'preview_{num}.png',dpi=110);plt.close(fig)
with PdfPages(P/'paper.pdf',metadata={'Title':title,'Author':author,'Subject':subtitle,'Keywords':'language models; rule transfer; robustness; evaluation; output budget'}) as pdf:
 for i,p in enumerate(page_groups,1):draw_page(p,i,pdf)
print('Paper generated: 6 pages')
