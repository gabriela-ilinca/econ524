#!/usr/bin/env python3
"""
Download Bankruptcy Filing Data from US Courts

This script downloads Table F-5A (Business and Nonbusiness Bankruptcy Cases)
from the Administrative Office of the U.S. Courts for 2016-2024.

Data Source: https://www.uscourts.gov/statistics-reports/caseload-statistics-data-tables
Table: F-5A - Business and Nonbusiness Cases Filed, by Chapter, District, and County

The data provides quarterly bankruptcy filings at the state and county level,
including breakdowns by Chapter 7 vs Chapter 13 and business vs non-business filings.
"""

import requests
import pandas as pd
from pathlib import Path
import time
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BankruptcyDataDownloader:
    """Downloads bankruptcy filing data from US Courts."""

    def __init__(self, output_dir='data/raw/bankruptcy'):
        """
        Initialize the downloader.

        Args:
            output_dir: Directory to save downloaded files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Quarters: Q1=0331, Q2=0630, Q3=0930, Q4=1231
        self.quarters = {
            'Q1': '0331',
            'Q2': '0630',
            'Q3': '0930',
            'Q4': '1231'
        }

        # Base URL pattern for bankruptcy data
        # Format: https://www.uscourts.gov/sites/default/files/data_tables/bf_f5a_MMDD.YYYY.xlsx
        self.base_url = "https://www.uscourts.gov/sites/default/files/data_tables/bf_f5a_{quarter}.{year}.xlsx"

    def download_quarter(self, year, quarter_code, quarter_name):
        """
        Download data for a specific quarter.

        Args:
            year: Year (e.g., 2020)
            quarter_code: Quarter code (e.g., '0630')
            quarter_name: Quarter name (e.g., 'Q2')

        Returns:
            bool: True if successful, False otherwise
        """
        url = self.base_url.format(quarter=quarter_code, year=year)
        filename = self.output_dir / f"bf_f5a_{quarter_code}.{year}.xlsx"

        # Skip if already downloaded
        if filename.exists():
            logger.info(f"  ✓ Already exists: {filename.name}")
            return True

        logger.info(f"  Downloading {year} {quarter_name} from {url}")

        try:
            response = requests.get(url, timeout=30)

            if response.status_code == 200:
                # Verify it's actually an Excel file
                if response.headers.get('content-type', '').startswith('application/'):
                    with open(filename, 'wb') as f:
                        f.write(response.content)
                    file_size = len(response.content) / 1024  # KB
                    logger.info(f"  ✓ Success: {filename.name} ({file_size:.1f} KB)")
                    return True
                else:
                    logger.warning(f"  ✗ Unexpected content type: {response.headers.get('content-type')}")
                    return False
            elif response.status_code == 404:
                logger.warning(f"  ✗ Not found (404): {year} {quarter_name}")
                return False
            else:
                logger.warning(f"  ✗ HTTP {response.status_code}: {year} {quarter_name}")
                return False

        except requests.exceptions.Timeout:
            logger.error(f"  ✗ Timeout: {year} {quarter_name}")
            return False
        except requests.exceptions.RequestException as e:
            logger.error(f"  ✗ Request error: {e}")
            return False
        except Exception as e:
            logger.error(f"  ✗ Unexpected error: {e}")
            return False

    def download_year(self, year):
        """
        Download all quarters for a given year.

        Args:
            year: Year to download

        Returns:
            dict: Results for each quarter
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"Downloading bankruptcy data for {year}")
        logger.info(f"{'='*60}")

        results = {}
        for quarter_name, quarter_code in self.quarters.items():
            success = self.download_quarter(year, quarter_code, quarter_name)
            results[quarter_name] = success
            time.sleep(0.5)  # Be polite to the server

        return results

    def download_all(self, start_year=2016, end_year=2024):
        """
        Download bankruptcy data for all years and quarters.

        Args:
            start_year: First year to download (inclusive)
            end_year: Last year to download (inclusive)
        """
        logger.info(f"\n{'#'*60}")
        logger.info(f"BANKRUPTCY DATA DOWNLOAD")
        logger.info(f"Years: {start_year}-{end_year}")
        logger.info(f"Output: {self.output_dir}")
        logger.info(f"{'#'*60}\n")

        all_results = {}
        successful_downloads = 0
        total_downloads = 0

        for year in range(start_year, end_year + 1):
            year_results = self.download_year(year)
            all_results[year] = year_results

            for success in year_results.values():
                total_downloads += 1
                if success:
                    successful_downloads += 1

        # Summary
        logger.info(f"\n{'='*60}")
        logger.info(f"DOWNLOAD SUMMARY")
        logger.info(f"{'='*60}")
        logger.info(f"Total files attempted: {total_downloads}")
        logger.info(f"Successful downloads: {successful_downloads}")
        logger.info(f"Failed downloads: {total_downloads - successful_downloads}")
        logger.info(f"Success rate: {100*successful_downloads/total_downloads:.1f}%")

        # List downloaded files
        downloaded_files = sorted(self.output_dir.glob("*.xlsx"))
        logger.info(f"\nDownloaded files ({len(downloaded_files)}):")
        for f in downloaded_files:
            size_kb = f.stat().st_size / 1024
            logger.info(f"  - {f.name} ({size_kb:.1f} KB)")

        return all_results

    def verify_downloads(self):
        """Verify that downloaded files are valid Excel files."""
        logger.info(f"\n{'='*60}")
        logger.info(f"VERIFYING DOWNLOADED FILES")
        logger.info(f"{'='*60}\n")

        files = sorted(self.output_dir.glob("*.xlsx"))
        valid_count = 0
        invalid_files = []

        for filepath in files:
            try:
                # Try to read the Excel file
                df = pd.read_excel(filepath, nrows=5)
                valid_count += 1
                logger.info(f"  ✓ Valid: {filepath.name}")
            except Exception as e:
                invalid_files.append(filepath.name)
                logger.error(f"  ✗ Invalid: {filepath.name} - {str(e)[:50]}")

        logger.info(f"\nVerification Summary:")
        logger.info(f"  Valid files: {valid_count}/{len(files)}")
        if invalid_files:
            logger.warning(f"  Invalid files: {', '.join(invalid_files)}")

        return valid_count, invalid_files


def main():
    """Main function to download bankruptcy data."""

    # Create downloader instance
    downloader = BankruptcyDataDownloader(
        output_dir='data/raw/bankruptcy'
    )

    # Download all data from 2016-2024
    logger.info("Starting bankruptcy data download...")
    logger.info("This will download ~36 Excel files (9 years × 4 quarters)")
    logger.info("Each file is approximately 10-30 MB\n")

    results = downloader.download_all(start_year=2016, end_year=2024)

    # Verify downloads
    logger.info("\nVerifying downloaded files...")
    valid_count, invalid_files = downloader.verify_downloads()

    logger.info("\n" + "="*60)
    logger.info("BANKRUPTCY DATA DOWNLOAD COMPLETE!")
    logger.info("="*60)
    logger.info(f"\nNext steps:")
    logger.info(f"1. Check data/raw/bankruptcy/ for downloaded files")
    logger.info(f"2. Run process_bankruptcy_data.py to clean and merge the data")
    logger.info(f"3. The processed data will be saved to data/processed/")


if __name__ == "__main__":
    main()
