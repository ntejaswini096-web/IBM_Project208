# Unemployment Analysis in India

A Python-based data analysis project that explores unemployment trends
across Indian regions using the **Unemployment in India** dataset. The
project includes data inspection, cleaning, descriptive and distribution
statistics, correlation analysis, visualizations, and an HTML report.

## Project Overview

The goal of this project is to examine unemployment-related indicators
across Indian states/regions and rural and urban areas. The analysis
works with monthly observations and focuses on:

-   Estimated unemployment rate (%)
-   Estimated employed population
-   Estimated labour force participation rate (%)
-   Region, date, frequency, and area (Rural/Urban)

The repository includes the original dataset, a cleaned dataset, Python
scripts for different analysis stages, and a generated HTML report.

## Repository Structure

``` text
IBM_Project208/
├── Unemployment in India.csv          # Original dataset
├── Unemployment_India_clean.csv       # Cleaned dataset
├── Unemployment_India_Report.html     # Generated HTML report
├── analysis.py                        # End-to-end data analysis and chart generation
├── clean_data.py                      # Data-cleaning workflow
├── profile_data.py                    # Dataset profiling
├── profile_and_clean.py               # Profiling and cleaning workflow
├── explore.py                         # Initial exploratory inspection
├── corr_stats.py                      # Correlation analysis
├── dist_stats.py                      # Distribution statistics
├── stats_full.py                      # Statistical analysis
├── viz_data.py                        # Data visualization
└── generate_report.py                 # HTML report generation
```

## Technologies Used

-   **Python**
-   **Pandas** -- data loading, cleaning, and manipulation
-   **NumPy** -- numerical operations
-   **Matplotlib** -- charts and plots
-   **Seaborn** -- statistical data visualization

## Getting Started

### 1. Clone the repository

``` bash
git clone https://github.com/ntejaswini096-web/IBM_Project208.git
cd IBM_Project208
```

### 2. Create and activate a virtual environment (recommended)

``` bash
python -m venv .venv
```

Windows:

``` bash
.venv\Scripts\activate
```

macOS/Linux:

``` bash
source .venv/bin/activate
```

### 3. Install dependencies

``` bash
pip install pandas numpy matplotlib seaborn
```

### 4. Run the analysis

Run the main analysis script from the project root directory:

``` bash
python analysis.py
```

The analysis script reads `Unemployment in India.csv`, performs cleaning
and statistical analysis, and creates output folders for charts and
summary results. It is designed to save chart images in `charts/` and a
summary file at `results/summary.json`.

Other scripts can be run individually for their respective tasks, from
the project root directory. For example:

``` bash
python explore.py
python clean_data.py
python corr_stats.py
python dist_stats.py
python stats_full.py
python viz_data.py
python generate_report.py
```

Run `generate_report.py` after the analysis steps if you want to
regenerate the HTML report. The report script may depend on output files
created by the analysis workflow.

## Data Preparation and Analysis

The analysis workflow includes:

1.  Loading the source CSV dataset.
2.  Standardizing column names and trimming whitespace.
3.  Parsing dates.
4.  Checking for duplicate and missing records.
5.  Removing duplicate and incomplete rows where applicable.
6.  Exploring distributions and summary statistics.
7.  Examining relationships between unemployment and labour-market
    indicators.
8.  Creating visualizations and report outputs.

## Report

Open `Unemployment_India_Report.html` in a web browser to view the
generated report.

## Notes

-   Run scripts from the repository's root directory so relative dataset
    and output paths resolve correctly.
-   The exact output files depend on which scripts have been run.
-   The repository contains both the original and cleaned CSV files; use
    the original file when reproducing the cleaning workflow.
-   Statistical findings should be interpreted in the context of the
    dataset's coverage, definitions, and limitations.

## Future Improvements

-   Add a `requirements.txt` file to make dependency installation
    reproducible.
-   Add screenshots or selected charts to this README.
-   Add automated tests for data-cleaning and analysis functions.
-   Document key findings and insights from the generated report.

## Author

**Tejaswini Naik**

## Repository

[IBM_Project208 on
GitHub](https://github.com/ntejaswini096-web/IBM_Project208)
