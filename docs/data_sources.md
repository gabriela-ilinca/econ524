# Detailed Data Source Documentation

This document provides comprehensive information about all data sources used in the sports betting and financial distress analysis.

---

## 1. Bankruptcy Filing Data

### Source Information
- **Provider:** Administrative Office of the U.S. Courts
- **Website:** https://www.uscourts.gov/statistics-reports/caseload-statistics-data-tables
- **Specific Table:** F-5A - Business and Nonbusiness Bankruptcy Cases Filed, by Chapter of the Bankruptcy Code, During the 12-Month Period Ending [Date]
- **Cost:** FREE - publicly available government data
- **Update Frequency:** Quarterly

### Data Coverage
- **Time Period:** 1994-present (we use 2016-2024)
- **Geographic Coverage:** All 94 federal bankruptcy court districts
  - Aggregated to state and county level
  - Covers all 50 states plus DC
- **Case Coverage:** Universal - all federal bankruptcy filings

### Variables Available
- **Total Filings:** All bankruptcy cases filed
- **Business vs Non-Business:** Separate counts for personal vs corporate bankruptcies
- **Chapter 7:** Liquidation bankruptcies
- **Chapter 11:** Corporate reorganization
- **Chapter 12:** Family farmer/fisherman reorganization
- **Chapter 13:** Individual debt adjustment/repayment plan

### File Format
- **Format:** Microsoft Excel (.xlsx)
- **File Size:** ~10-30 MB per quarter
- **Structure:**
  - Header rows (3-4 rows of title/notes)
  - Column headers
  - Data rows by district/county
  - State totals marked with "Total" in county column

### Direct Download Links

The files follow this URL pattern:
```
https://www.uscourts.gov/sites/default/files/data_tables/bf_f5a_[MMDD].[YYYY].xlsx
```

Where:
- `MMDD` is the quarter end date:
  - Q1 (March 31): `0331`
  - Q2 (June 30): `0630`
  - Q3 (September 30): `0930`
  - Q4 (December 31): `1231`
- `YYYY` is the year

**Examples:**
- 2024 Q2: https://www.uscourts.gov/sites/default/files/data_tables/bf_f5a_0630.2024.xlsx
- 2023 Q4: https://www.uscourts.gov/sites/default/files/data_tables/bf_f5a_1231.2023.xlsx
- 2020 Q1: https://www.uscourts.gov/sites/default/files/data_tables/bf_f5a_0331.2020.xlsx

### Data Quality
- **Completeness:** 100% - all federal courts report
- **Accuracy:** Official government statistics, legally required reporting
- **Timeliness:** Published ~3 months after quarter end
- **Consistency:** Format stable since 1994

### Limitations
- **Aggregation:** Only state/county totals available publicly (no individual records without PACER)
- **Demographics:** No information on filer characteristics
- **Amounts:** No debt amount information in Table F-5A
- **Outcomes:** No information on case outcomes/discharge

### Why Not PACER?
PACER (Public Access to Court Electronic Records) has individual-level bankruptcy records, but:
- Requires account setup
- Costs $0.10 per page (expensive for bulk downloads)
- Complex search interface
- Need to download from each district separately
- Files require extensive parsing/cleaning

**For academic research, Table F-5A provides clean, free, consistent aggregate data that is sufficient for state-level analysis.**

---

## 2. Sports Betting Legalization Data

### Source Information
- **Primary Source:** Legal Sports Report (www.legalsportsreport.com)
- **Cross-Check Sources:**
  - State legislative records
  - Sports Handle (sportshandle.com)
  - American Gaming Association
  - News reports from legalization dates
- **Cost:** FREE - compiled from public sources

### Data We Compiled
File: `data/raw/sports_betting/sports_betting_legalization.csv`

### Variables
- `state` - Full state name
- `state_abbr` - Two-letter state abbreviation
- `mobile_legal` - Binary (1 if mobile betting ever legal, 0 otherwise)
- `mobile_launch_date` - Exact date mobile betting launched (YYYY-MM-DD)
- `retail_legal` - Binary (1 if retail betting ever legal, 0 otherwise)
- `retail_launch_date` - Date retail sportsbooks opened
- `notes` - Implementation details
- `source` - Data source for verification

### Key Dates by State (Mobile Betting)

**2018:**
- New Jersey: August 1, 2018 (first state post-PASPA)
- West Virginia: September 1, 2018
- Pennsylvania: May 31, 2019

**2019:**
- Indiana: October 3, 2019
- Iowa: August 15, 2019
- New Hampshire: December 30, 2019
- Rhode Island: September 4, 2019
- Oregon: October 1, 2019

**2020:**
- Illinois: June 18, 2020 (delayed by COVID)
- Colorado: May 1, 2020
- Tennessee: November 1, 2020
- Michigan: January 22, 2021
- Virginia: January 21, 2021

**2022-2023:**
- New York: January 8, 2022 (huge market)
- Kansas: September 1, 2022
- Ohio: January 1, 2023
- Massachusetts: March 10, 2023
- Kentucky: September 28, 2023

**2024:**
- North Carolina: March 11, 2024
- Vermont: January 11, 2024

### Important Distinctions

**Mobile vs Retail:**
- **Mobile/Online:** Bet from anywhere in state via smartphone app
  - GPS verification required
  - Sharp geographic discontinuity at state borders
  - Majority of betting volume
  - **This is our treatment variable**

- **Retail:** Must physically visit casino/sportsbook
  - Limited by distance to casino
  - Different access patterns
  - We control for this separately

**Launch Date Definition:**
We use the date the first mobile sportsbook app went live, not:
- Legislation signing date
- Regulatory approval date
- Retail launch date

### Data Verification Process
Each date was verified against at least 2 sources:
1. Legal Sports Report bill tracker
2. State gaming commission press releases
3. Operator (DraftKings/FanDuel) launch announcements
4. News articles from launch date

### States That Legalized Then Paused
- **Florida:** Launched then shut down due to legal challenge
  - We code as NOT legal (mobile_legal = 0)
  - Complicated Seminole Tribe compact

### Data Quality
- **Accuracy:** High - cross-verified against multiple sources
- **Completeness:** All 50 states + DC included
- **Updates Needed:** A few states legalized in late 2024
  - Maine: November 1, 2024
  - Check for any new states

### Where to Verify/Update
- **Legal Sports Report:** https://www.legalsportsreport.com/sportsbetting-bill-tracker/
- **Sports Handle:** https://sportshandle.com/sports-betting-revenue/
- **State Gaming Websites:** Search "[State] gaming commission sports betting"

---

## 3. Census Demographic Data

### Source Information
- **Provider:** U.S. Census Bureau
- **Dataset:** American Community Survey (ACS) 5-Year Estimates
- **API:** https://api.census.gov/data.html
- **Cost:** FREE

### API Access
- **API Key:** Free, get at https://api.census.gov/data/key_signup.html
- **Rate Limits:** 500 requests/day without key, higher with key
- **Documentation:** https://www.census.gov/data/developers/data-sets/acs-5year.html

### Data We Download

**Base URL Pattern:**
```
https://api.census.gov/data/{year}/acs/acs5?get={variables}&for=state:*&key={api_key}
```

**Variables:**
- `B19013_001E` - Median household income (dollars)
- `B23025_005E` - Unemployment (number unemployed)
- `B23025_003E` - Employment (number employed)
- `B01003_001E` - Total population
- `B15003_022E` - Bachelor's degree (count)
- `B15003_023E` - Master's degree (count)
- `B15003_024E` - Professional degree (count)
- `B15003_025E` - Doctorate degree (count)

**Derived Variables We Calculate:**
- Unemployment rate = Unemployed / (Employed + Unemployed) * 100
- College degree rate = (Bachelor's + Master's + Professional + Doctorate) / Population * 100

### Why 5-Year Estimates?
- **More reliable:** Larger sample size, less noise
- **Available for all areas:** 1-year only available for large areas
- **Stable:** Less year-to-year volatility
- **Trade-off:** Reflects average over 5 years (e.g., 2022 = 2018-2022 average)

### Time Coverage
- **Available:** 2009-2022 (as of November 2024)
- **We Download:** 2016-2022
  - Aligns with bankruptcy data
  - 2022 is most recent complete 5-year

### Geographic Coverage
- All 50 states + District of Columbia
- We download state-level aggregates
- Also available: counties, ZIP codes, census tracts (not used here)

### Data Format
- **Download:** JSON from API
- **We Save:** CSV files
- **Structure:** One row per state-year

### Sample API Request
```bash
curl "https://api.census.gov/data/2022/acs/acs5?get=NAME,B19013_001E,B01003_001E&for=state:*&key=YOUR_KEY"
```

### Manual Download Alternative
If API doesn't work, download from:
https://data.census.gov

1. Search for table number (e.g., "B19013")
2. Select "ACS 5-Year Estimates Subject Tables"
3. Choose year
4. Geography: All States
5. Download as CSV

**Key Tables:**
- **S1901** - Income in the Past 12 Months
- **S2301** - Employment Status
- **S1501** - Educational Attainment
- **B01003** - Total Population

### Data Quality
- **Accuracy:** High - based on large survey sample
- **Missing Data:** None for states (all states report)
- **Margins of Error:** Available but not used (small for state-level)
- **Temporal Precision:** 5-year average (smooths out annual variation)

### Limitations
- **Lag:** 2022 published in late 2023
- **Smoothing:** 5-year average, not point-in-time
- **Survey-based:** Not administrative records (but very high quality)

---

## 4. Geographic Data (Optional)

### For Border Discontinuity Analysis

If you want to do a strict border discontinuity design (not required for this project), you'll need:

#### State Boundaries
- **Source:** Census TIGER/Line Shapefiles
- **URL:** https://www.census.gov/cgi-bin/geo/shapefiles/index.php
- **Direct Download:** https://www2.census.gov/geo/tiger/TIGER2022/STATE/tl_2022_us_state.zip
- **Format:** Shapefile (use with GeoPandas/QGIS)
- **Cost:** FREE

#### ZIP Code Boundaries
- **Source:** Census TIGER/Line ZCTA (ZIP Code Tabulation Areas)
- **Direct Download:** https://www2.census.gov/geo/tiger/TIGER2022/ZCTA520/tl_2022_us_zcta520.zip
- **Note:** ZCTAs are Census approximations of USPS ZIP codes

#### Border Identification
To find borders where treatment differs:
1. Load state boundaries
2. Identify adjacent state pairs
3. For each pair, check if mobile betting status differs
4. Find ZIP codes within X miles of border
5. Compare outcomes on either side

**Python libraries:**
- `geopandas` - Read/manipulate shapefiles
- `shapely` - Geometric operations
- `folium` - Interactive maps

---

## 5. Data NOT Used (But Mentioned in Paper)

These data sources were discussed in the literature review but are **not accessible** for this project:

### PACER Individual Bankruptcy Records
- **Why Not:** Expensive ($0.10/page), requires special access
- **Alternative:** US Courts aggregate statistics (Table F-5A) ✓

### Payday Loan Data
- **Ideal Source:** Clarity Services (proprietary, requires data use agreement)
- **Alternative:** None readily available
- **Status:** Not included in this analysis

### Bank Account Data
- **Ideal Source:** JPMorgan Chase Institute / Bank of America (research partnerships only)
- **Variables:** Overdrafts, account balances, closures
- **Status:** Not accessible
- **Alternative:** Focus on bankruptcy as financial distress measure

### Credit Bureau Data
- **Ideal Source:** Federal Reserve Bank of New York Consumer Credit Panel (Equifax)
- **Access:** Requires special research agreement
- **Variables:** Credit scores, delinquencies, debt levels
- **Status:** Not included

### Sports Betting Revenue/Activity Data
- **Source:** State gaming commissions publish monthly revenue
- **Example:** https://www.americangaming.org/resources/commercial-gaming-revenue-tracker/
- **Use Case:** Validate that betting actually occurs post-legalization
- **Status:** Available if needed for robustness

---

## Data Merge Strategy

### Final Dataset Structure

**Unit of Observation:** State-Quarter (e.g., California 2020-Q3)

**Merge Sequence:**
1. Start with bankruptcy data (state-quarter panel)
2. Merge sports betting dates (on state)
3. Create treatment indicator (1 if quarter >= launch quarter)
4. Merge Census demographics (on state-year)

### Merge Keys
- **State:** Use `state_abbr` (consistent across datasets)
- **Time:** Use `year` and `quarter`
- **Treatment:** Based on comparing `date` to `mobile_launch_date`

### Final Dataset Dimensions
- **Observations:** ~1,836 state-quarters
  - 51 states (including DC)
  - 36 quarters (2016Q1-2024Q4)
  - Some missing if data incomplete for 2024

- **Variables:** ~25
  - Bankruptcy outcomes (5-10 vars)
  - Treatment indicators (3-4 vars)
  - Demographics (4-5 vars)
  - Identifiers (state, time)

---

## Data Citation Requirements

### In Your Paper

**Bankruptcy Data:**
> Bankruptcy filing data come from the Administrative Office of the U.S. Courts, Table F-5A, available at https://www.uscourts.gov/statistics-reports.

**Sports Betting:**
> Sports betting legalization dates were compiled from Legal Sports Report (www.legalsportsreport.com) and verified against state legislative records.

**Census:**
> Demographic and economic controls are from the U.S. Census Bureau's American Community Survey 5-Year Estimates (2016-2022), accessed via the Census API.

---

## Data Updates

### When to Update

**Bankruptcy Data:**
- New quarters released ~3 months after quarter end
- Check quarterly for new data
- Update scripts to extend year range

**Sports Betting:**
- Monitor for new state legalizations
- 2024 still has some states pending
- Update CSV file when states launch

**Census:**
- New ACS 5-year released annually (usually December)
- 2023 data should be available soon
- Update API calls to include new year

### How to Update Scripts

To extend bankruptcy data to 2025:
```python
# In download_bankruptcy_data.py, change:
downloader.download_all(start_year=2016, end_year=2025)  # Changed from 2024
```

To add new sports betting states:
```csv
# Add row to sports_betting_legalization.csv:
New State,NS,1,2025-01-15,1,2025-01-15,Launch notes,Legal Sports Report
```

---

## Data Security & Privacy

All data sources used are:
- ✓ Publicly available
- ✓ Aggregate-level (no individual records)
- ✓ Free to access
- ✓ No IRB approval required
- ✓ Appropriate for class projects and publication

No personally identifiable information (PII) is included in any dataset.

---

## Questions & Support

### Data Issues
- **US Courts website down:** Try alternative URL or wait (usually temporary)
- **Census API errors:** Check rate limits, verify API key
- **File parsing errors:** Check Excel file format, may have changed slightly

### Getting Help
- **US Courts:** statistics@ao.uscourts.gov
- **Census API:** https://www.census.gov/data/developers/guidance.html
- **Sports Betting Dates:** Check Legal Sports Report website

---

**Last Updated:** November 2024

**Maintainer:** Update this document if data sources change!
