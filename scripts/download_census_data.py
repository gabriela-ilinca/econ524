#!/usr/bin/env python3
"""
Download Census Demographic Data for Sports Betting Analysis

This script downloads state-level demographic and economic data from the
U.S. Census Bureau's American Community Survey (ACS) 5-Year Estimates.

Data Source: U.S. Census Bureau API
API Documentation: https://www.census.gov/data/developers/data-sets.html

Variables downloaded:
- B19013_001E: Median household income
- B23025_005E: Unemployment (number in civilian labor force unemployed)
- B23025_003E: Employment (number in civilian labor force employed)
- B01003_001E: Total population
- B15003_022E: Bachelor's degree
- B15003_023E: Master's degree
- B15003_024E: Professional degree
- B15003_025E: Doctorate degree

Note: You can get a free Census API key at https://api.census.gov/data/key_signup.html
If no API key is provided, the script will try to download without authentication.
"""

import requests
import pandas as pd
from pathlib import Path
import logging
import time
from typing import Optional, Dict, List

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CensusDataDownloader:
    """Downloads Census demographic data using the Census API."""

    def __init__(self, api_key: Optional[str] = None, output_dir='data/raw/demographics'):
        """
        Initialize the Census data downloader.

        Args:
            api_key: Census API key (optional but recommended)
            output_dir: Directory to save downloaded files
        """
        self.api_key = api_key
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Base URL for ACS 5-Year estimates
        self.base_url = "https://api.census.gov/data/{year}/acs/acs5"

        # Variable definitions
        self.variables = {
            'B19013_001E': 'median_household_income',
            'B23025_005E': 'unemployed',
            'B23025_003E': 'employed',
            'B01003_001E': 'total_population',
            'B15003_022E': 'bachelors_degree',
            'B15003_023E': 'masters_degree',
            'B15003_024E': 'professional_degree',
            'B15003_025E': 'doctorate_degree',
        }

        # State FIPS codes
        self.state_fips = {
            '01': 'Alabama', '02': 'Alaska', '04': 'Arizona', '05': 'Arkansas',
            '06': 'California', '08': 'Colorado', '09': 'Connecticut', '10': 'Delaware',
            '11': 'District of Columbia', '12': 'Florida', '13': 'Georgia', '15': 'Hawaii',
            '16': 'Idaho', '17': 'Illinois', '18': 'Indiana', '19': 'Iowa',
            '20': 'Kansas', '21': 'Kentucky', '22': 'Louisiana', '23': 'Maine',
            '24': 'Maryland', '25': 'Massachusetts', '26': 'Michigan', '27': 'Minnesota',
            '28': 'Mississippi', '29': 'Missouri', '30': 'Montana', '31': 'Nebraska',
            '32': 'Nevada', '33': 'New Hampshire', '34': 'New Jersey', '35': 'New Mexico',
            '36': 'New York', '37': 'North Carolina', '38': 'North Dakota', '39': 'Ohio',
            '40': 'Oklahoma', '41': 'Oregon', '42': 'Pennsylvania', '44': 'Rhode Island',
            '45': 'South Carolina', '46': 'South Dakota', '47': 'Tennessee', '48': 'Texas',
            '49': 'Utah', '50': 'Vermont', '51': 'Virginia', '53': 'Washington',
            '54': 'West Virginia', '55': 'Wisconsin', '56': 'Wyoming'
        }

    def download_year(self, year: int) -> Optional[pd.DataFrame]:
        """
        Download Census data for a specific year.

        Args:
            year: Year to download (e.g., 2022)

        Returns:
            DataFrame with state-level demographic data, or None if failed
        """
        logger.info(f"\nDownloading Census ACS 5-Year data for {year}...")

        # Build API request
        url = self.base_url.format(year=year)
        variables_str = ','.join(self.variables.keys())

        params = {
            'get': f'NAME,{variables_str}',
            'for': 'state:*'
        }

        if self.api_key:
            params['key'] = self.api_key

        try:
            response = requests.get(url, params=params, timeout=30)

            if response.status_code == 200:
                data = response.json()

                # Convert to DataFrame
                df = pd.DataFrame(data[1:], columns=data[0])

                # Rename columns
                df = df.rename(columns={
                    'NAME': 'state_name',
                    'state': 'state_fips',
                    **self.variables
                })

                # Convert numeric columns
                for col in self.variables.values():
                    df[col] = pd.to_numeric(df[col], errors='coerce')

                # Add year column
                df['year'] = year

                # Calculate derived variables
                df['unemployment_rate'] = (
                    df['unemployed'] / (df['employed'] + df['unemployed']) * 100
                )

                df['college_degree_or_higher'] = (
                    df['bachelors_degree'] +
                    df['masters_degree'] +
                    df['professional_degree'] +
                    df['doctorate_degree']
                )

                logger.info(f"  ✓ Successfully downloaded data for {len(df)} states")
                return df

            elif response.status_code == 404:
                logger.warning(f"  ✗ Data not available for {year} (404)")
                return None
            else:
                logger.error(f"  ✗ HTTP {response.status_code}: {response.text[:100]}")
                return None

        except requests.exceptions.Timeout:
            logger.error(f"  ✗ Request timeout for {year}")
            return None
        except Exception as e:
            logger.error(f"  ✗ Error downloading {year}: {e}")
            return None

    def download_all_years(self, start_year: int = 2016, end_year: int = 2022) -> pd.DataFrame:
        """
        Download Census data for multiple years.

        Args:
            start_year: First year to download
            end_year: Last year to download

        Returns:
            DataFrame with all years combined
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"CENSUS DEMOGRAPHIC DATA DOWNLOAD")
        logger.info(f"Years: {start_year}-{end_year}")
        logger.info(f"Output: {self.output_dir}")
        logger.info(f"{'='*60}")

        all_data = []

        for year in range(start_year, end_year + 1):
            df = self.download_year(year)
            if df is not None:
                all_data.append(df)
            time.sleep(0.5)  # Be polite to the API

        if not all_data:
            logger.error("No data downloaded successfully!")
            return pd.DataFrame()

        # Combine all years
        combined_df = pd.concat(all_data, ignore_index=True)

        logger.info(f"\n{'='*60}")
        logger.info(f"DOWNLOAD SUMMARY")
        logger.info(f"{'='*60}")
        logger.info(f"Total years downloaded: {len(all_data)}")
        logger.info(f"Total records: {len(combined_df)}")
        logger.info(f"States per year: {len(combined_df) // len(all_data)}")

        return combined_df

    def save_data(self, df: pd.DataFrame, filename: str = 'census_demographics.csv'):
        """
        Save downloaded data to CSV.

        Args:
            df: DataFrame to save
            filename: Output filename
        """
        filepath = self.output_dir / filename
        df.to_csv(filepath, index=False)
        logger.info(f"\n✓ Data saved to: {filepath}")
        logger.info(f"  File size: {filepath.stat().st_size / 1024:.1f} KB")

    def create_state_panel(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create a state-year panel dataset with key variables.

        Args:
            df: Raw Census data

        Returns:
            Cleaned panel dataset
        """
        logger.info("\nCreating state-year panel dataset...")

        # Select key columns
        panel = df[[
            'year',
            'state_name',
            'state_fips',
            'total_population',
            'median_household_income',
            'unemployment_rate',
            'college_degree_or_higher'
        ]].copy()

        # Sort by state and year
        panel = panel.sort_values(['state_name', 'year']).reset_index(drop=True)

        # Add state abbreviations (for merging with other datasets)
        state_abbr_map = {
            'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR',
            'California': 'CA', 'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE',
            'District of Columbia': 'DC', 'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI',
            'Idaho': 'ID', 'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA',
            'Kansas': 'KS', 'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME',
            'Maryland': 'MD', 'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN',
            'Mississippi': 'MS', 'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE',
            'Nevada': 'NV', 'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM',
            'New York': 'NY', 'North Carolina': 'NC', 'North Dakota': 'ND', 'Ohio': 'OH',
            'Oklahoma': 'OK', 'Oregon': 'OR', 'Pennsylvania': 'PA', 'Rhode Island': 'RI',
            'South Carolina': 'SC', 'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX',
            'Utah': 'UT', 'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA',
            'West Virginia': 'WV', 'Wisconsin': 'WI', 'Wyoming': 'WY'
        }

        panel['state_abbr'] = panel['state_name'].map(state_abbr_map)

        logger.info(f"  ✓ Panel created: {len(panel)} state-year observations")
        logger.info(f"  Years: {panel['year'].min()}-{panel['year'].max()}")
        logger.info(f"  States: {panel['state_name'].nunique()}")

        return panel


def main():
    """Main function to download Census demographic data."""

    # Check for API key
    logger.info("="*60)
    logger.info("CENSUS DEMOGRAPHIC DATA DOWNLOADER")
    logger.info("="*60)
    logger.info("\nNote: Census API key is optional but recommended.")
    logger.info("Get a free key at: https://api.census.gov/data/key_signup.html")
    logger.info("Set environment variable: export CENSUS_API_KEY='your_key_here'\n")

    # Try to get API key from environment
    import os
    api_key = os.environ.get('CENSUS_API_KEY')

    if api_key:
        logger.info("✓ Using Census API key from environment")
    else:
        logger.info("⚠ No API key found. Downloading without authentication.")
        logger.info("  (May have rate limits or fewer available datasets)")

    # Create downloader
    downloader = CensusDataDownloader(
        api_key=api_key,
        output_dir='data/raw/demographics'
    )

    # Download data for 2016-2022 (2022 is most recent 5-year ACS)
    df = downloader.download_all_years(start_year=2016, end_year=2022)

    if df.empty:
        logger.error("\n✗ No data was downloaded. Exiting.")
        return

    # Save raw data
    downloader.save_data(df, filename='census_demographics_raw.csv')

    # Create cleaned panel dataset
    panel = downloader.create_state_panel(df)
    downloader.save_data(panel, filename='census_state_panel.csv')

    # Display summary statistics
    logger.info("\n" + "="*60)
    logger.info("SUMMARY STATISTICS")
    logger.info("="*60)
    logger.info("\nMedian Household Income:")
    logger.info(panel.groupby('year')['median_household_income'].agg(['mean', 'min', 'max']))

    logger.info("\nUnemployment Rate (%):")
    logger.info(panel.groupby('year')['unemployment_rate'].agg(['mean', 'min', 'max']))

    logger.info("\n" + "="*60)
    logger.info("DOWNLOAD COMPLETE!")
    logger.info("="*60)
    logger.info("\nFiles saved:")
    logger.info("  - census_demographics_raw.csv (full dataset)")
    logger.info("  - census_state_panel.csv (cleaned panel)")
    logger.info("\nNext steps:")
    logger.info("  1. Review the downloaded data in data/raw/demographics/")
    logger.info("  2. Merge with sports betting legalization dates")
    logger.info("  3. Run analysis scripts")


if __name__ == "__main__":
    main()
