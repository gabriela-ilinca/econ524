# Sports Betting Legalization and Household Financial Distress

**Border Discontinuity Analysis of Mobile Sports Betting in the United States**

---

## 📋 Project Overview

This project investigates whether the rapid expansion of legalized mobile sports betting following the 2018 Supreme Court decision in *Murphy v. NCAA* has caused increased household financial distress. Using a border discontinuity design, we compare bankruptcy rates and other financial distress indicators in adjacent areas across state boundaries where mobile betting legalization differs.

### Key Research Question
Does mobile sports betting legalization increase household financial distress, measured by bankruptcy filings, and if so, which populations are most affected?

### Empirical Strategy
- **Design:** Border discontinuity with difference-in-differences
- **Treatment:** Mobile sports betting legalization (state-level policy)
- **Outcomes:** Bankruptcy filings, per capita filing rates
- **Controls:** Demographics, economic conditions, state fixed effects

---

## 📁 Project Structure

```
econ524/
├── data/
│   ├── raw/                          # Downloaded raw data
│   │   ├── bankruptcy/               # US Courts bankruptcy filings (Excel)
│   │   ├── sports_betting/           # Sports betting legalization dates (CSV)
│   │   └── demographics/             # Census demographic data (CSV)
│   │
│   └── processed/                    # Cleaned and merged data
│       ├── bankruptcy_state_quarter.csv
│       ├── bankruptcy_analysis.csv
│       └── sports_betting_analysis.csv
│
├── scripts/                          # Python scripts
│   ├── download_all_data.py         # MASTER SCRIPT - Run this first!
│   ├── download_bankruptcy_data.py  # Download bankruptcy filings
│   ├── download_census_data.py      # Download Census demographics
│   ├── process_bankruptcy_data.py   # Clean bankruptcy data
│   └── merge_datasets.py            # Merge all data sources
│
├── output/                           # Analysis outputs
│   ├── tables/                       # Regression tables
│   └── figures/                      # Plots and maps
│
├── docs/                             # Documentation
│   └── data_sources.md              # Detailed data documentation
│
├── requirements.txt                  # Python dependencies
└── README.md                         # This file
```

---

## 🚀 Quick Start Guide

### Step 1: Install Dependencies

```bash
# Install required Python packages
pip install pandas requests openpyxl numpy matplotlib seaborn scipy statsmodels

# Or use requirements file (will be created automatically)
pip install -r requirements.txt
```

### Step 2: Download All Data

**Run the master download script:**

```bash
cd scripts
python download_all_data.py
```

This will automatically:
1. ✓ Verify sports betting legalization dates
2. ✓ Download bankruptcy data from US Courts (2016-2024)
3. ✓ Download Census demographics (2016-2022)
4. ✓ Process and clean bankruptcy data
5. ✓ Save everything to `data/` directories

**Expected output:**
- ~36 Excel files of bankruptcy data (~500-1000 MB total)
- Census demographic panel data
- Processed CSV files ready for analysis

### Step 3: Merge Datasets

```bash
python merge_datasets.py
```

This creates the final analysis dataset: `data/processed/sports_betting_analysis.csv`

### Step 4: Run Analysis

```python
import pandas as pd

# Load analysis dataset
df = pd.read_csv('../data/processed/sports_betting_analysis.csv')

# Basic difference-in-differences
treated = df[df['treated'] == 1]['total_filings'].mean()
control = df[df['treated'] == 0]['total_filings'].mean()

print(f"Treated: {treated:.0f}")
print(f"Control: {control:.0f}")
print(f"Difference: {treated - control:.0f}")
```

---

## 📊 Data Sources

### 1. Bankruptcy Filings (Primary Outcome)

**Source:** Administrative Office of the U.S. Courts
**URL:** https://www.uscourts.gov/statistics-reports/caseload-statistics-data-tables
**Data:** Table F-5A - Business and Nonbusiness Bankruptcy Cases

- **Coverage:** All federal bankruptcy courts (universal coverage)
- **Time period:** 2016-2024 (quarterly)
- **Geography:** State and county level
- **Variables:** Total filings, Chapter 7 vs Chapter 13, business vs non-business

**Why this data?**
PACER (court records) is too difficult to access. The US Courts publishes aggregate statistics that are:
- Publicly available
- Free to download
- Official government data
- Consistent across time

### 2. Sports Betting Legalization (Treatment)

**Source:** Legal Sports Report, state legislative records
**File:** `data/raw/sports_betting/sports_betting_legalization.csv`

- **States with mobile betting:** 30+ (as of 2024)
- **Key variable:** `mobile_launch_date` - exact date mobile betting became legal
- **Time period:** 2018-2024 (post-PASPA)

**Important distinction:**
We focus on **mobile/online** betting, not retail sportsbooks, because:
- Mobile creates sharp geographic discontinuities (GPS enforcement)
- Most betting volume is mobile
- Retail requires traveling to casino (different treatment)

### 3. Demographics and Controls

**Source:** U.S. Census Bureau American Community Survey (ACS) 5-Year Estimates
**API:** https://api.census.gov/data.html

Variables downloaded:
- Median household income
- Unemployment rate
- Population (for per capita rates)
- Educational attainment

**Note:** Get a free Census API key at https://api.census.gov/data/key_signup.html (optional but recommended)

---

## 🔧 Script Details

### `download_all_data.py` (Master Script)

**What it does:**
- Checks Python dependencies
- Coordinates all download and processing steps
- Provides progress logging
- Creates `requirements.txt`

**Run time:** 5-15 minutes depending on internet speed

**Usage:**
```bash
python download_all_data.py
```

### `download_bankruptcy_data.py`

**What it does:**
- Downloads Table F-5A from US Courts website
- Fetches data for each quarter from 2016-2024
- Saves Excel files to `data/raw/bankruptcy/`
- Verifies files are valid

**Direct usage:**
```bash
python download_bankruptcy_data.py
```

### `download_census_data.py`

**What it does:**
- Downloads state-level demographic data from Census API
- Fetches ACS 5-Year estimates for 2016-2022
- Creates state-year panel dataset
- Calculates derived variables (unemployment rate, college degree rate)

**Optional:** Set Census API key
```bash
export CENSUS_API_KEY='your_key_here'
python download_census_data.py
```

### `process_bankruptcy_data.py`

**What it does:**
- Reads raw bankruptcy Excel files
- Extracts state-level totals
- Creates quarter-level panel
- Calculates growth rates and Chapter 7/13 splits
- Saves to `data/processed/bankruptcy_analysis.csv`

### `merge_datasets.py`

**What it does:**
- Loads bankruptcy, sports betting, and Census data
- Creates treatment indicator (1 if mobile betting legal)
- Calculates quarters since legalization
- Adds demographic controls
- Creates final analysis dataset

**Output:** `data/processed/sports_betting_analysis.csv`

---

## 📈 Analysis Variables

### Outcomes
- `total_filings` - Total bankruptcy filings (quarterly)
- `chapter_7` - Chapter 7 filings (liquidation)
- `chapter_13` - Chapter 13 filings (reorganization)
- `bankruptcies_per_100k` - Per capita rate (if population available)

### Treatment
- `treated` - Binary indicator (1 if mobile betting legal)
- `quarters_since_launch` - Time since legalization
- `mobile_legal` - State ever legalizes mobile betting
- `mobile_launch_date` - Date of legalization

### Controls
- `total_population` - State population
- `median_household_income` - Median income
- `unemployment_rate` - Unemployment rate (%)
- `year`, `quarter` - Time indicators

---

## 📊 Suggested Analysis

### 1. Descriptive Statistics

```python
# Load data
df = pd.read_csv('data/processed/sports_betting_analysis.csv')

# Summary by treatment status
df.groupby('treated')['total_filings'].describe()

# Trend over time
df.groupby(['year', 'quarter'])['total_filings'].sum().plot()
```

### 2. Difference-in-Differences

```python
import statsmodels.formula.api as smf

# Basic DiD
model = smf.ols('total_filings ~ treated + C(state_abbr) + C(year_quarter)',
                data=df).fit(cov_type='cluster', cov_kwds={'groups': df['state_abbr']})
print(model.summary())
```

### 3. Event Study

```python
# Create event time dummies
df['event_time'] = df['quarters_since_launch']
df.loc[df['treated'] == 0, 'event_time'] = -99

# Estimate coefficients by event time
# (Code for event study plot)
```

### 4. Border Discontinuity

For full border discontinuity design, you'll need:
- ZIP code level data
- Geographic shapefiles (state boundaries)
- Distance to border calculations

See `docs/data_sources.md` for instructions on getting geographic data.

---

## 📝 Data Quality Notes

### Bankruptcy Data
- **Complete:** US Courts data has universal coverage
- **Limitation:** Only state/county aggregates (not individual-level)
- **Frequency:** Quarterly (released with ~3 month lag)
- **Missing data:** None - all states report every quarter

### Sports Betting Dates
- **Source:** Manually compiled from Legal Sports Report
- **Accuracy:** Cross-checked against state legislative records
- **Mobile vs Retail:** Carefully distinguished
- **Updates:** Some states legalized in 2024, verify latest

### Census Data
- **5-Year Estimates:** Smoothed over 5 years (less volatile)
- **Lag:** 2022 is most recent available 5-year ACS
- **Coverage:** All states including DC

---

## 🎯 Next Steps for Your Paper

### Tables to Create
1. **Summary Statistics** - Treatment vs control comparison
2. **Main Results** - DiD estimates of treatment effect
3. **Robustness** - Alternative specifications
4. **Heterogeneity** - Effects by state characteristics

### Figures to Create
1. **Policy Map** - States by legalization date
2. **Event Study** - Quarterly coefficients around legalization
3. **Trends** - Bankruptcy rates over time by treatment

### Potential Extensions
- Add payday loan data (if available)
- Analyze heterogeneity by demographics
- Examine Chapter 7 vs Chapter 13 separately
- Look at border counties specifically

---

## ⚠️ Important Notes

### What This Data Can't Do
- **Individual-level analysis:** Data is state-level aggregates only
- **Border discontinuity (strict):** Need ZIP code or county-level coordinates
- **Mechanisms:** Can't observe actual betting behavior

### What This Data CAN Do
- **Causal identification:** Staggered DiD with state-level variation
- **Policy effects:** Overall impact on bankruptcy rates
- **Heterogeneity:** Cross-state differences
- **Proof of concept:** Demonstrate the research design

### For a Full Border Discontinuity
You would additionally need:
- ZIP code level bankruptcy data (not in public data)
- Shapefile of ZIP codes
- Border identification algorithm

For a class project, **state-level DiD is sufficient** and scientifically valid!

---

## 🐛 Troubleshooting

### Download failures
```bash
# Run individual scripts manually
python download_bankruptcy_data.py
python download_census_data.py
```

### Missing dependencies
```bash
pip install pandas requests openpyxl numpy
```

### Census API rate limits
- Get free API key: https://api.census.gov/data/key_signup.html
- Set environment variable: `export CENSUS_API_KEY='key'`

### Excel file errors
- Files are large (10-30 MB each)
- Make sure `openpyxl` is installed
- Check available disk space

---

## 📚 References

### Data Sources
- US Courts: https://www.uscourts.gov/statistics-reports
- Legal Sports Report: https://www.legalsportsreport.com/
- Census Bureau: https://www.census.gov/data/developers.html

### Related Research
- Kearney (2005): "State Lotteries and Consumer Behavior"
- Barron et al. (2002): "Casinos and Bankruptcy Rates"

---

## 📧 Questions?

Check the documentation in `docs/data_sources.md` for detailed information about each data source, including:
- Direct download links
- File formats and structures
- Variable definitions
- Data quality notes

---

## ✅ Checklist

Before running your analysis:

- [ ] Installed Python dependencies (`pip install -r requirements.txt`)
- [ ] Downloaded bankruptcy data (`python download_bankruptcy_data.py`)
- [ ] Downloaded Census data (`python download_census_data.py`)
- [ ] Processed bankruptcy files (`python process_bankruptcy_data.py`)
- [ ] Merged all datasets (`python merge_datasets.py`)
- [ ] Verified analysis dataset exists (`data/processed/sports_betting_analysis.csv`)
- [ ] Reviewed summary statistics
- [ ] Ready to estimate treatment effects!

---

**Good luck with your paper! 🎰📊📝**
