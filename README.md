# WildChat ChatGPT User Behavior Analysis

This project analyzes **100,000 sampled conversations** from the **WildChat** dataset to study real-world **ChatGPT/GPT-4 usage behavior** from a **product management perspective**.

The main goal was to understand how users actually interact with a ChatGPT-like product, especially in terms of:

- early-stage usage drop-off
- first prompt structure
- iterative output adjustment behavior

A key finding of the project is **counterintuitive**:

> user follow-up signals that look like negative feedback at first glance — such as correction, rewrite, or adjustment behavior — are **not necessarily associated with lower return**.  
> In this dataset, they are associated with **higher next-day return**, suggesting a pattern of **high-intent iterative usage** rather than simple dissatisfaction.

---

## Project Overview

Large language model products such as ChatGPT are often discussed in terms of answer quality, but real-world usage is more interactive than a one-shot Q&A process.

In this project, I used a **100,000-row sample** from the public WildChat dataset and converted raw chat records into a product-style analysis workflow:

1. sample and inspect the dataset
2. approximate user behavior paths with anonymous identifiers and timestamps
3. build an early-stage behavior funnel
4. analyze first prompt length patterns
5. identify output adjustment behavior after AI responses
6. translate findings into Tableau dashboards and a lightweight feature concept in Figma

The project is not intended to reproduce official OpenAI internal analytics.  
Instead, it demonstrates how public real-world chat data can be transformed into a practical **PM-style behavioral analysis project**.

---

## Dataset

- **Dataset**: WildChat-1M
- **Source**: Allen Institute for AI (AI2) on Hugging Face
- **Link**: https://huggingface.co/datasets/allenai/WildChat-1M
- **Description**: real-world user interactions with ChatGPT and GPT-4, collected with user consent in exchange for free access

This project uses a **100,000-row sample** from the public dataset.

---

## Core Questions

This project focuses on three product questions:

1. Where is the biggest drop-off in the early usage path?
2. How does first prompt length relate to activation, deeper usage, and next-day return?
3. Do “negative-looking” output adjustment signals actually indicate poor experience, or do they reflect something else?

---

## Key Findings

### 1. The biggest early-stage drop-off happens before activation
I constructed an approximate behavior funnel:

- **first conversation**
- **activated**: at least 2 rounds of interaction
- **core usage**: at least 3 rounds of interaction
- **next-day return**

Result:

- the largest drop-off happens between **first conversation** and **activation**
- drop-off rate: **52.5%**

This suggests that the earliest stage of using a ChatGPT-like product may contain the highest onboarding friction.

---

### 2. Medium-length first prompts perform better than very short or very long ones
I grouped users by the length of their first prompt:

- **Short**
- **Medium**
- **Long**

Findings:

- **Medium-length prompts** had the highest next-day return rate: **5.97%**
- this was **1.85 percentage points higher** than short prompts
- **Long prompts** had the lowest activation rate: **24.46%**
- short prompts had a much higher activation rate: **56.10%**

This suggests that overly long first prompts may increase the initial usage barrier, while medium-length prompts may provide a better balance between clarity and ease of use.

---

### 3. Output adjustment behavior is associated with higher next-day return
This is the main insight of the project.

My initial hypothesis was:

> if users say things like “wrong,” “rewrite,” “not what I mean,” or otherwise adjust the output, that likely indicates dissatisfaction and should correlate with lower next-day return.

However, the result was the opposite.

Findings:

- users with **output adjustment behavior** had a next-day return rate of **7.34%**
- users without this signal had a next-day return rate of **4.78%**

Instead of treating these signals as simple failure or negative feedback, I reinterpreted them as:

> **high-intent iterative usage behavior**

In other words, users who actively refine, correct, or reshape AI outputs may not be disengaged.  
They may actually be using the system in a more committed and collaborative way.

This shifts the product interpretation from:

- “rewrite behavior means the answer failed”

to:

- “rewrite behavior may indicate a high-value refinement workflow”

---

## Product Interpretation

The most important product implication from this project is:

> In generative AI products, apparent negative feedback does not always mean poor experience or churn risk.  
> It may also represent high-intent iterative usage.

This suggests that AI product design should not only optimize for:

- one-shot answer success

but also for:

- low-friction refinement
- fast follow-up editing
- iterative collaboration with the model

---

## Feature Concept

Based on the finding above, I created a lightweight **feature concept** in Figma:

### Response Refinement Quick Actions

Instead of forcing users to rewrite the whole request each time, the interface provides quick refinement actions such as:

- Make it shorter
- Make it more specific
- Change the tone
- Rewrite
- Turn into bullets

The idea is to support users who are already engaged in iterative output shaping, rather than treating such behavior as a failure case.

---

## Example Dashboards

### Funnel Dashboard
![Funnel Dashboard](assets/tableau_funnel_dashboard.png)

### Prompt and Output Adjustment Dashboard
![Prompt Dashboard](assets/tableau_prompt_dashboard.png)

---

## Feature Concept Mockup

### Response Refinement Quick Actions
![Figma Output Refinement](assets/figma_output_refinement.png)

---

## Method Summary

### Sampling
I first downloaded the WildChat dataset from Hugging Face and sampled **100,000 rows** for local analysis.

### User path approximation
Because the dataset is public conversation data rather than official internal product analytics logs, I used:

- anonymous user identifiers
- timestamps
- conversation structure

to approximate user behavior paths.

### Funnel definition
- **first conversation**: first observed conversation for an anonymous user
- **activated**: user reached at least 2 rounds of interaction on the first day
- **core usage**: user reached at least 3 rounds of interaction on the first day
- **next-day return**: the user appeared again the next day

### Prompt length grouping
The first prompt was extracted and grouped into:
- short
- medium
- long

### Output adjustment signal
I identified user follow-up behavior indicating correction, rewriting, or refinement after an AI response, and compared next-day return between users with and without these signals.

---

## Project Structure

```text
wildchat-chatgpt-user-analysis/
├─ README.md
├─ requirements.txt
├─ .gitignore
├─ src/
│  ├─ 01_download_and_sample.py
│  ├─ 02_funnel_analysis.py
│  ├─ 03_prompt_length_analysis.py
│  └─ 04_output_adjustment_analysis.py
├─ assets/
│  ├─ tableau_funnel_dashboard.png
│  ├─ tableau_prompt_dashboard.png
│  └─ figma_output_refinement.png

How to Run
1. Install dependencies
pip install -r requirements.txt
2. Download and sample the dataset
python src/01_download_and_sample.py
3. Run funnel analysis
python src/02_funnel_analysis.py
4. Run prompt length analysis
python src/03_prompt_length_analysis.py
5. Run output adjustment analysis
python src/04_output_adjustment_analysis.py
Tech Stack
Python
Hugging Face Datasets
JSON / Parquet
SQL-style analysis logic
Tableau
Figma
Limitations

This project has several limitations:

WildChat is public real-world chat data, not official OpenAI internal product analytics logs
anonymous identifiers are used to approximate user paths
the findings show behavioral patterns and product hypotheses, not causal conclusions
prompt length is only one proxy for complexity; richer semantic classification could improve the analysis
output adjustment behavior is inferred from rule-based signals rather than ground-truth user satisfaction labels
Why This Project Matters

This project is valuable not only because it analyzes public LLM chat data, but because it demonstrates a more important analytical habit:

letting data challenge the original hypothesis.

The most interesting result of the project was not a standard funnel number, but a reinterpretation:

what initially looked like dissatisfaction
turned out to be a potential signal of deeper engagement

That kind of reframing is especially important in generative AI product analysis, where user behavior is often more iterative and less linear than in traditional software products.

Author

Personal project for product management / product analytics portfolio building.

This project is intended to demonstrate:

problem framing
public data transformation
behavioral metric design
interpretation of counterintuitive findings
translation from analysis to product implication
communication through dashboards and feature mockups