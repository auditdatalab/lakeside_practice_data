# Analytics with AI: audit analytics labs on practice SAP data

**By [Audit Data Lab](https://auditdatalab.com).** Every test is built with AI and checked by an auditor against an answer key. You get the checked result in one click. You don't need to code. You need to know the right questions, and how to check the answers.

Every two weeks Audit Data Lab publishes one lab: one audit test, done in your browser in Google Colab, with nothing to install.

**What you'll learn**
* Work with ready SAP style tables, as if you had just downloaded them
* Let AI write a working audit test from a precise prompt
* Run it and reproduce real exceptions
* Use AI as the engine of your analytics, steer it around its traps, and walk away with solutions that work
* Check the result as you would in real life
* Keep the prompt, script and result as an audit trail you can rerun

The data is invented: one fictional manufacturer, Lakeside Components Group, with SAP style tables for fiscal year 2025 and planted findings hidden among harmless look alikes.

## The labs

| Lab | The audit question | Run it in your browser |
|---|---|---|
| [Lab 1: Duplicate vendor invoices SAP did not catch](labs/01_duplicate_invoices/) | Which supplier invoices were paid twice, and why did SAP's own check not stop them? | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/auditdatalab/lakeside_practice_data/blob/main/labs/01_duplicate_invoices/notebook.ipynb) |

Click the button, sign in with any Google account, and follow the notebook from top to bottom. The observation write up for each lab comes with the newsletter: free at **[auditdatalab.com](https://auditdatalab.com)**.

> Practice data only. Never paste your company's data into a public AI tool; follow your organisation's AI policy.

## Teachers, students and people who code

The dataset is free to use in classes and training. You can also open the tables in Excel or an audit tool, run the reference solutions in Python on your own computer, or rebuild the data from its fixed seed: see **[USING_THE_DATA.md](USING_THE_DATA.md)**. Table and field descriptions are in **[DATA_DICTIONARY.md](DATA_DICTIONARY.md)**, expected results in **[ANSWER_KEY](ANSWER_KEY/)**.

## Licence

Data and documentation: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code: MIT (see LICENSE). Please credit "Lakeside practice data by Audit Data Lab" when you use it in training material.

*Educational material, not professional advice for any specific organisation.*
