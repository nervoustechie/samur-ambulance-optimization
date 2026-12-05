# Appendix A: Declaration on the Use of Generative Artificial Intelligence

In accordance with institutional guidelines on academic integrity and transparency, this appendix documents the scope and purpose of Generative Artificial Intelligence (GenAI) tools utilized during the development of this Bachelor's Thesis (*Trabajo de Fin de Grado*).

## 1. Tools Used

During the execution of this project, Large Language Models (specifically Google Gemini and Claude Code) were used as assistive tools for programming, debugging, language polishing, and brainstorming.

## 2. Scope of Assistance

GenAI assistance was confined to the following supporting tasks:

* **Plotting Code:** Writing the code for the result plots. The author decided which plots to produce and requested them.
* **Travel-Time Matrix Script:** Building the script that generates the OSRM travel-time matrix (`time_travel_matrix.py`). 
* **ETL Debugging:** Fixing two bugs in the ETL notebook (`etl.ipynb`), one of them in a regular expression.
* **Formulation Error Help:** Resolving one error in the author's CMCLP and MEXCLP formulation each.
* **Software Engineering & Boilerplate Debugging:** Assisting with syntax troubleshooting in Python (`Pyomo`, `pandas`, `GeoPandas`), optimizing `Streamlit` layout components, and refining $\LaTeX$ formatting macros (tables, figure placement, and cross-references).
* **Language Polishing & Proofreading:** Reviewing grammar, academic tone, and clarity of English prose drafted by the author, as well as rehearsing phrasing for oral defense Q&A preparation.
* **Methodological Brainstorming:** Serving as a sounding board to structure literature comparisons and identify potential edge cases in solver benchmarking workflows.

## 3. Human Authorship and Verification

Apart from the assistance described in Section 2, the scientific, analytical, and engineering contributions are the work of the author:

* **Problem Formulation & Mathematical Modeling:** The MCLP, MEXCLP and CMCLP models were formulated by the author and implemented by the author in Pyomo, with GenAI assistance limited to the MEXCLP and CMCLP corrections listed in Section 2. The selection, mathematical formulation, and implementation of the MEXCLP model were independently derived and verified by the author.
* **Data Cleaning & PDF Parsing:** The data cleaning in the ETL and the parsing of the SUMMA 112 annual report (PDF) were done by the author, except for the two bug fixes listed in Section 2.
* **Data Sourcing & Empirical Calibration:** Geospatial processing (INE census tracts, CAM territorial delimitation) and empirical parameter estimations from SAMUR-Protección Civil open data were executed and validated directly by the author.
* **Computational Experiments & Interpretation:** All solver benchmarking runs (Gurobi, HiGHS, SCIP), sensitivity analyses, results interpretation, and final conclusions were produced, cross-checked, and written by the author, who assumes full responsibility for the accuracy and integrity of this document.