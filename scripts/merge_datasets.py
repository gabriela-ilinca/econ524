#!/usr/bin/env python3
"""
Merge All Datasets for Sports Betting Analysis

This script merges:
1. Bankruptcy filings (state-quarter level)
2. Sports betting legalization dates (state level)
3. Census demographics (state-year level)

Creates a final analysis-ready dataset with treatment indicators.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DatasetMerger:
    """Merges all data sources for sports betting analysis."""

    def __init__(self, data_dir='data'):
        """Initialize the merger."""
        self.data_dir = Path(data_dir)
        self.raw_dir = self.data_dir / 'raw'
        self.processed_dir = self.data_dir / 'processed'

    def load_bankruptcy_data(self) -> pd.DataFrame:
        """Load processed bankruptcy data."""
        logger.info("\n" + "="*60)
        logger.info("LOADING BANKRUPTCY DATA")
        logger.info("="*60 + "\n")

        filepath = self.processed_dir / 'bankruptcy_analysis.csv'

        if not filepath.exists():
            logger.error(f"✗ File not found: {filepath}")
            logger.error("  Run process_bankruptcy_data.py first!")
            return pd.DataFrame()

        df = pd.read_csv(filepath)
        df['date'] = pd.to_datetime(df['date'])

        logger.info(f"✓ Loaded bankruptcy data")
        logger.info(f"  Observations: {len(df)}")
        logger.info(f"  States: {df['state_abbr'].nunique()}")
        logger.info(f"  Time period: {df['year'].min()}-{df['year'].max()}")

        return df

    def load_sports_betting_data(self) -> pd.DataFrame:
        """Load sports betting legalization dates."""
        logger.info("\n" + "="*60)
        logger.info("LOADING SPORTS BETTING DATA")
        logger.info("="*60 + "\n")

        filepath = self.raw_dir / 'sports_betting' / 'sports_betting_legalization.csv'

        if not filepath.exists():
            logger.error(f"✗ File not found: {filepath}")
            return pd.DataFrame()

        df = pd.read_csv(filepath)

        # Parse mobile launch dates
        df['mobile_launch_date'] = pd.to_datetime(df['mobile_launch_date'], errors='coerce')

        # Extract year and quarter of launch
        df['launch_year'] = df['mobile_launch_date'].dt.year
        df['launch_quarter'] = df['mobile_launch_date'].dt.quarter

        logger.info(f"✓ Loaded sports betting data")
        logger.info(f"  Total states: {len(df)}")
        logger.info(f"  States with mobile betting: {df['mobile_legal'].sum()}")

        # Show some example dates
        mobile_states = df[df['mobile_legal'] == 1].sort_values('mobile_launch_date')
        logger.info("\n  Sample launch dates:")
        for _, row in mobile_states.head(5).iterrows():
            logger.info(f"    {row['state_abbr']}: {row['mobile_launch_date'].strftime('%Y-%m-%d')}")

        return df

    def load_census_data(self) -> pd.DataFrame:
        """Load Census demographic data."""
        logger.info("\n" + "="*60)
        logger.info("LOADING CENSUS DATA")
        logger.info("="*60 + "\n")

        filepath = self.raw_dir / 'demographics' / 'census_state_panel.csv'

        if not filepath.exists():
            logger.warning(f"⚠ File not found: {filepath}")
            logger.warning("  Census data will not be included in merge")
            logger.warning("  Run download_census_data.py to get this data")
            return pd.DataFrame()

        df = pd.read_csv(filepath)

        logger.info(f"✓ Loaded Census data")
        logger.info(f"  Observations: {len(df)}")
        logger.info(f"  States: {df['state_abbr'].nunique()}")
        logger.info(f"  Years: {df['year'].min()}-{df['year'].max()}")

        return df

    def create_treatment_indicators(self, df: pd.DataFrame,
                                   betting_df: pd.DataFrame) -> pd.DataFrame:
        """
        Create treatment indicators for sports betting legalization.

        Args:
            df: Main dataset (bankruptcy data)
            betting_df: Sports betting legalization dates

        Returns:
            DataFrame with treatment indicators
        """
        logger.info("\n" + "="*60)
        logger.info("CREATING TREATMENT INDICATORS")
        logger.info("="*60 + "\n")

        # Merge betting data
        merged = df.merge(
            betting_df[['state_abbr', 'mobile_legal', 'mobile_launch_date',
                       'launch_year', 'launch_quarter']],
            on='state_abbr',
            how='left'
        )

        # Create treatment indicator (1 if mobile betting legal at that time)
        merged['treated'] = 0

        # For states with mobile betting, mark quarters after launch as treated
        mobile_states = merged['mobile_legal'] == 1

        # Calculate quarters since launch
        merged['quarters_since_launch'] = np.nan

        for state in merged[mobile_states]['state_abbr'].unique():
            state_mask = merged['state_abbr'] == state
            launch_year = merged.loc[state_mask, 'launch_year'].iloc[0]
            launch_quarter = merged.loc[state_mask, 'launch_quarter'].iloc[0]

            # Mark treated periods
            after_launch = (
                (merged['year'] > launch_year) |
                ((merged['year'] == launch_year) & (merged['quarter'] >= launch_quarter))
            )

            merged.loc[state_mask & after_launch, 'treated'] = 1

            # Calculate quarters since launch
            merged.loc[state_mask & after_launch, 'quarters_since_launch'] = (
                (merged.loc[state_mask & after_launch, 'year'] - launch_year) * 4 +
                (merged.loc[state_mask & after_launch, 'quarter'] - launch_quarter)
            )

        # Summary
        treated_obs = merged['treated'].sum()
        total_obs = len(merged)
        treated_states = merged[merged['treated'] == 1]['state_abbr'].nunique()

        logger.info(f"Treatment Summary:")
        logger.info(f"  Treated observations: {treated_obs:,} ({100*treated_obs/total_obs:.1f}%)")
        logger.info(f"  Control observations: {total_obs - treated_obs:,}")
        logger.info(f"  States with mobile betting: {treated_states}")

        return merged

    def add_census_controls(self, df: pd.DataFrame,
                           census_df: pd.DataFrame) -> pd.DataFrame:
        """
        Add Census demographic controls.

        Args:
            df: Main dataset
            census_df: Census data

        Returns:
            DataFrame with Census controls added
        """
        if census_df.empty:
            logger.warning("\n⚠ No Census data available - skipping")
            return df

        logger.info("\n" + "="*60)
        logger.info("ADDING CENSUS CONTROLS")
        logger.info("="*60 + "\n")

        # Merge on state and year
        merged = df.merge(
            census_df[['state_abbr', 'year', 'total_population',
                      'median_household_income', 'unemployment_rate']],
            on=['state_abbr', 'year'],
            how='left'
        )

        # Calculate per capita bankruptcy rate
        merged['bankruptcies_per_100k'] = (
            merged['total_filings'] / merged['total_population'] * 100000
        )

        logger.info("✓ Census controls added")
        logger.info(f"  Observations with population data: {merged['total_population'].notna().sum()}")

        return merged

    def create_analysis_dataset(self) -> pd.DataFrame:
        """
        Create final analysis dataset by merging all sources.

        Returns:
            Complete analysis-ready dataset
        """
        logger.info("\n" + "#"*60)
        logger.info("# CREATING ANALYSIS DATASET")
        logger.info("#"*60)

        # Load all data sources
        bankruptcy_df = self.load_bankruptcy_data()
        betting_df = self.load_sports_betting_data()
        census_df = self.load_census_data()

        if bankruptcy_df.empty or betting_df.empty:
            logger.error("\n✗ Cannot create dataset - missing required data")
            return pd.DataFrame()

        # Create treatment indicators
        analysis_df = self.create_treatment_indicators(bankruptcy_df, betting_df)

        # Add Census controls
        analysis_df = self.add_census_controls(analysis_df, census_df)

        # Sort by state and time
        analysis_df = analysis_df.sort_values(
            ['state_abbr', 'year', 'quarter']
        ).reset_index(drop=True)

        return analysis_df

    def save_dataset(self, df: pd.DataFrame, filename: str):
        """Save final dataset."""
        filepath = self.processed_dir / filename
        df.to_csv(filepath, index=False)

        logger.info(f"\n✓ Saved: {filepath}")
        logger.info(f"  File size: {filepath.stat().st_size / 1024:.1f} KB")
        logger.info(f"  Observations: {len(df)}")
        logger.info(f"  Variables: {len(df.columns)}")

    def generate_summary_report(self, df: pd.DataFrame):
        """Generate summary statistics for the analysis dataset."""
        logger.info("\n" + "="*60)
        logger.info("ANALYSIS DATASET SUMMARY")
        logger.info("="*60 + "\n")

        # Overall summary
        logger.info(f"Dataset Dimensions:")
        logger.info(f"  Observations: {len(df)}")
        logger.info(f"  Variables: {len(df.columns)}")
        logger.info(f"  States: {df['state_abbr'].nunique()}")
        logger.info(f"  Time period: {df['year'].min()}-{df['year'].max()}")

        # Treatment summary
        logger.info(f"\nTreatment Groups:")
        treatment_summary = df.groupby('treated').agg({
            'state_abbr': 'nunique',
            'total_filings': ['count', 'mean', 'sum']
        })
        logger.info(treatment_summary)

        # States with mobile betting
        treated_states = df[df['treated'] == 1]['state_abbr'].unique()
        logger.info(f"\nStates with Mobile Betting ({len(treated_states)}):")
        logger.info(f"  {', '.join(sorted(treated_states))}")

        # Average bankruptcy filings
        logger.info("\nAverage Quarterly Bankruptcy Filings:")
        logger.info(f"  Before mobile betting: {df[df['treated']==0]['total_filings'].mean():.0f}")
        logger.info(f"  After mobile betting:  {df[df['treated']==1]['total_filings'].mean():.0f}")

        # Data completeness
        logger.info("\nData Completeness:")
        for col in ['total_filings', 'total_population', 'median_household_income',
                   'unemployment_rate']:
            if col in df.columns:
                pct_complete = 100 * df[col].notna().sum() / len(df)
                logger.info(f"  {col}: {pct_complete:.1f}%")


def main():
    """Main function to merge all datasets."""

    logger.info("="*60)
    logger.info("DATASET MERGER")
    logger.info("="*60 + "\n")

    # Create merger
    merger = DatasetMerger(data_dir='data')

    # Create analysis dataset
    analysis_df = merger.create_analysis_dataset()

    if analysis_df.empty:
        logger.error("\n✗ Failed to create analysis dataset")
        return 1

    # Save dataset
    merger.save_dataset(analysis_df, 'sports_betting_analysis.csv')

    # Generate summary report
    merger.generate_summary_report(analysis_df)

    logger.info("\n" + "="*60)
    logger.info("MERGE COMPLETE!")
    logger.info("="*60)
    logger.info("\nYour analysis dataset is ready:")
    logger.info("  data/processed/sports_betting_analysis.csv")
    logger.info("\nNext steps:")
    logger.info("  1. Load the dataset in your analysis script")
    logger.info("  2. Run descriptive statistics")
    logger.info("  3. Estimate treatment effects using difference-in-differences")
    logger.info("  4. Create tables and figures for your paper")

    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
