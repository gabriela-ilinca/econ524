#!/usr/bin/env python3
"""
Process and Clean Bankruptcy Filing Data

This script processes the raw bankruptcy Excel files downloaded from US Courts
and creates a clean state-quarter panel dataset for analysis.

Input: Raw Excel files from data/raw/bankruptcy/
Output: Cleaned CSV files in data/processed/
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
import re
from typing import List, Optional

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BankruptcyDataProcessor:
    """Processes raw bankruptcy filing data into analysis-ready datasets."""

    def __init__(self, input_dir='data/raw/bankruptcy', output_dir='data/processed'):
        """
        Initialize the processor.

        Args:
            input_dir: Directory containing raw Excel files
            output_dir: Directory to save processed files
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # State abbreviation mapping
        self.state_abbr_map = {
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

    def parse_filename(self, filename: str) -> tuple:
        """
        Extract year and quarter from filename.

        Args:
            filename: Excel filename (e.g., 'bf_f5a_0630.2020.xlsx')

        Returns:
            Tuple of (year, quarter, quarter_name)
        """
        # Pattern: bf_f5a_MMDD.YYYY.xlsx
        match = re.search(r'bf_f5a_(\d{4})\.(\d{4})\.xlsx', filename)
        if not match:
            return None, None, None

        month_day = match.group(1)
        year = int(match.group(2))

        # Map MMDD to quarter
        quarter_map = {
            '0331': ('Q1', 1),
            '0630': ('Q2', 2),
            '0930': ('Q3', 3),
            '1231': ('Q4', 4)
        }

        if month_day in quarter_map:
            quarter_name, quarter_num = quarter_map[month_day]
            return year, quarter_num, quarter_name
        else:
            return year, None, None

    def read_bankruptcy_file(self, filepath: Path) -> Optional[pd.DataFrame]:
        """
        Read and parse a single bankruptcy Excel file.

        Args:
            filepath: Path to Excel file

        Returns:
            DataFrame with state-level bankruptcy counts, or None if failed
        """
        year, quarter_num, quarter_name = self.parse_filename(filepath.name)

        if year is None or quarter_num is None:
            logger.warning(f"  ⚠ Could not parse filename: {filepath.name}")
            return None

        logger.info(f"  Processing {year} {quarter_name}...")

        try:
            # Read Excel file (skip header rows)
            # The exact structure varies, so we'll try multiple approaches
            df = pd.read_excel(filepath, skiprows=3)

            # Look for state-level totals
            # Usually marked by rows with "Total" in the district/county column
            # and the state name in another column

            # Try to identify state column and total column
            state_data = []

            # Scan through rows looking for state totals
            for idx, row in df.iterrows():
                # Convert row to string for searching
                row_str = ' '.join([str(x) for x in row.values if pd.notna(x)])

                # Look for state names
                for state_name, state_abbr in self.state_abbr_map.items():
                    if state_name.lower() in row_str.lower() and 'total' in row_str.lower():
                        # Try to extract numeric values
                        numeric_values = [x for x in row.values if isinstance(x, (int, float)) and pd.notna(x)]

                        if numeric_values:
                            # Usually: Total, Chapter 7, Chapter 11, Chapter 13, etc.
                            total_filings = numeric_values[0] if len(numeric_values) > 0 else 0
                            chapter_7 = numeric_values[1] if len(numeric_values) > 1 else 0
                            chapter_13 = numeric_values[3] if len(numeric_values) > 3 else 0

                            state_data.append({
                                'state_name': state_name,
                                'state_abbr': state_abbr,
                                'year': year,
                                'quarter': quarter_num,
                                'quarter_name': quarter_name,
                                'total_filings': total_filings,
                                'chapter_7': chapter_7,
                                'chapter_13': chapter_13
                            })
                            break

            if state_data:
                result_df = pd.DataFrame(state_data)
                logger.info(f"    ✓ Extracted data for {len(result_df)} states")
                return result_df
            else:
                logger.warning(f"    ⚠ No state-level data found in {filepath.name}")
                return None

        except Exception as e:
            logger.error(f"    ✗ Error reading {filepath.name}: {e}")
            return None

    def process_all_files(self) -> pd.DataFrame:
        """
        Process all bankruptcy Excel files in the input directory.

        Returns:
            Combined DataFrame with all quarters
        """
        logger.info("\n" + "="*60)
        logger.info("PROCESSING BANKRUPTCY DATA")
        logger.info("="*60 + "\n")

        excel_files = sorted(self.input_dir.glob("*.xlsx"))
        logger.info(f"Found {len(excel_files)} Excel files to process\n")

        all_data = []

        for filepath in excel_files:
            df = self.read_bankruptcy_file(filepath)
            if df is not None:
                all_data.append(df)

        if not all_data:
            logger.error("No data was successfully processed!")
            return pd.DataFrame()

        # Combine all quarters
        combined_df = pd.concat(all_data, ignore_index=True)

        # Sort by state and date
        combined_df = combined_df.sort_values(
            ['state_name', 'year', 'quarter']
        ).reset_index(drop=True)

        logger.info("\n" + "="*60)
        logger.info("PROCESSING SUMMARY")
        logger.info("="*60)
        logger.info(f"Total observations: {len(combined_df)}")
        logger.info(f"States: {combined_df['state_name'].nunique()}")
        logger.info(f"Years: {combined_df['year'].min()}-{combined_df['year'].max()}")
        logger.info(f"Quarters: {combined_df.groupby(['year', 'quarter']).ngroups}")

        return combined_df

    def create_analysis_dataset(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create analysis-ready dataset with additional variables.

        Args:
            df: Raw bankruptcy data

        Returns:
            Enhanced DataFrame with calculated variables
        """
        logger.info("\nCreating analysis dataset...")

        # Create a copy
        analysis_df = df.copy()

        # Create year-quarter variable
        analysis_df['year_quarter'] = (
            analysis_df['year'].astype(str) + '-Q' + analysis_df['quarter'].astype(str)
        )

        # Create date variable (first day of quarter)
        month_map = {1: 1, 2: 4, 3: 7, 4: 10}
        analysis_df['date'] = pd.to_datetime(
            analysis_df['year'].astype(str) + '-' +
            analysis_df['quarter'].map(month_map).astype(str) + '-01'
        )

        # Calculate per capita rates (will need population data for this)
        # For now, create placeholder columns
        analysis_df['filings_per_100k'] = np.nan

        # Calculate growth rates
        analysis_df = analysis_df.sort_values(['state_abbr', 'year', 'quarter'])
        analysis_df['total_filings_lag4'] = analysis_df.groupby('state_abbr')['total_filings'].shift(4)
        analysis_df['yoy_growth'] = (
            (analysis_df['total_filings'] - analysis_df['total_filings_lag4']) /
            analysis_df['total_filings_lag4'] * 100
        )

        # Chapter 7 vs 13 ratio
        analysis_df['chapter_7_share'] = (
            analysis_df['chapter_7'] / analysis_df['total_filings'] * 100
        )

        logger.info(f"  ✓ Analysis dataset created with {len(analysis_df)} observations")

        return analysis_df

    def save_data(self, df: pd.DataFrame, filename: str):
        """Save processed data to CSV."""
        filepath = self.output_dir / filename
        df.to_csv(filepath, index=False)
        logger.info(f"\n✓ Saved: {filepath}")
        logger.info(f"  File size: {filepath.stat().st_size / 1024:.1f} KB")

    def generate_summary_stats(self, df: pd.DataFrame):
        """Generate and display summary statistics."""
        logger.info("\n" + "="*60)
        logger.info("SUMMARY STATISTICS")
        logger.info("="*60 + "\n")

        logger.info("Total Filings by Year:")
        yearly = df.groupby('year')['total_filings'].sum()
        for year, total in yearly.items():
            logger.info(f"  {year}: {total:,}")

        logger.info("\nAverage Quarterly Filings by State (2016-2024):")
        state_avg = df.groupby('state_name')['total_filings'].mean().sort_values(ascending=False)
        logger.info(state_avg.head(10))

        logger.info("\nChapter 7 vs Chapter 13 Split:")
        ch7_avg = df['chapter_7'].sum() / df['total_filings'].sum() * 100
        logger.info(f"  Chapter 7: {ch7_avg:.1f}%")
        logger.info(f"  Chapter 13: {100-ch7_avg:.1f}%")


def main():
    """Main function to process bankruptcy data."""

    logger.info("="*60)
    logger.info("BANKRUPTCY DATA PROCESSOR")
    logger.info("="*60 + "\n")

    # Create processor
    processor = BankruptcyDataProcessor(
        input_dir='data/raw/bankruptcy',
        output_dir='data/processed'
    )

    # Process all files
    df = processor.process_all_files()

    if df.empty:
        logger.error("\n✗ No data to process. Run download_bankruptcy_data.py first!")
        return

    # Create analysis dataset
    analysis_df = processor.create_analysis_dataset(df)

    # Save datasets
    processor.save_data(df, 'bankruptcy_state_quarter.csv')
    processor.save_data(analysis_df, 'bankruptcy_analysis.csv')

    # Generate summary stats
    processor.generate_summary_stats(analysis_df)

    logger.info("\n" + "="*60)
    logger.info("PROCESSING COMPLETE!")
    logger.info("="*60)
    logger.info("\nNext steps:")
    logger.info("  1. Review processed data in data/processed/")
    logger.info("  2. Merge with sports betting legalization dates")
    logger.info("  3. Run empirical analysis")


if __name__ == "__main__":
    main()
