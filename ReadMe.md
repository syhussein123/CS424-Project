## CS 424 - Fall 2026 Group Project: Analysis on UIC Student's Commute

**Group Members:** Masa Milojkovic, Sara Alaidroos, Shuroq Hussein

### Repository Layout

Each assignment has its own folder. Shared data lives in `data/`, and the figures used in the write-ups live in `figures/`.

```
.
├── Assignment-1/      Observation plan, domain questions, and sketches
├── Assignment-2/      Data cleaning, exploration notebooks, and the Vega-Lite dashboard
├── Assignment-3/      Static and interactive scatterplots and the user study
├── Assignment-4/      Final dashboard, K-means extra credit, and README for Assignment 4
├── data/              Raw and processed commute data (Assignments 1 to 3)
└── figures/           Images used in the write-ups
```

### Setup

All commands below assume you are in the repository root. Create the virtual environment once:

```bash
# Create the virtual environment
python3 -m venv .venv

# Activate the virtual environment
# On Mac/Linux:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# Install dependencies
pip install pandas numpy plotly altair scikit-learn vega_datasets
```

Note: install `scikit-learn`, not `sklearn`. Several of the dashboards load JavaScript libraries and map data from the internet, so an internet connection is required to view them.

### Assignment 1

Our observation plan, domain questions, and sketches are in [Assignment_1.md](Assignment-1/Assignment_1.md) and the sketch images in the same folder.

### Assignment 2

The write-up and results are in [assignment_2.md](Assignment-2/assignment_2.md).

**1. Clean the data**

```bash
python Assignment-2/datacleaning.py
```

This reads the raw form data, renames and standardizes the columns, and writes the cleaned dataset to `data/processed/commutes_clean.csv`. When you build charts, use the `location_clean` column.

**2. Generate the Vega-Lite dashboard**

```bash
python Assignment-2/task5.py
```

The script reads `data/processed/commutes_clean.csv` and saves `task5_dashboard.html` in the folder you run it from. A copy is already in `Assignment-2/task5_dashboard.html`. Open it in your browser.

**Notebooks:** `task3.ipynb` (exploratory analysis), `task4.ipynb` (alternative visualizations), and `task5Plotly.ipynb` (the Plotly chart).

### Assignment 3

The write-up is in [assignment3.md](Assignment-3/assignment3.md).

**Interactive scatterplot:** open [`Assignment-3/interactive.html`](Assignment-3/interactive.html) in your browser. It needs an internet connection for its JavaScript libraries.

**Static scatterplot:** to regenerate it, run

```bash
python Assignment-3/task1ScatterStaticVsInteractive.py
```

The script reads `data/processed/commutes_clean.csv` and saves `static.html` in the folder you run it from. A copy is in `Assignment-3/static.html`.

**Other files:** `task2Answers.py` and `task4.ipynb` contain the evaluation analysis from the user study.

### Assignment 4

The full write-up, findings, and extra credit are in [Assignment-4/README.md](Assignment-4/README.md). The final interface has two linked pages, `dashboard.html` and `kmeans_dashboard.html`, which switch between each other with the tabs at the top.

**1. Clean the data**

```bash
python Assignment-4/source-code/datacleaning.py
```

**2. Build the commute-mode dashboard**

```bash
python Assignment-4/source-code/dashboard.py
```

This writes `Assignment-4/dashboard.html`. Open it in your browser.

**3. Build the K-means dashboard (extra credit)**

```bash
python Assignment-4/source-code/kmeansdash.py
```

This writes `Assignment-4/kmeans_dashboard.html`. Open either page and use the tabs to move between them.

**Other files:** `highways.py` builds the road layer from the Census TIGER/Line data in `Assignment-4/data/lookups/`. You only need to run it if you change the road data.
