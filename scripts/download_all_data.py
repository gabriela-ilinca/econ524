#!/usr/bin/env python3
"""
Master Data Download Script for Sports Betting Analysis

This script coordinates downloading all required data sources:
1. Bankruptcy filings from US Courts (2016-2024)
2. Census demographic data (2016-2022)
3. Verifies sports betting legalization dates

Run this script first to download all necessary data for the analysis.
"""

import sys
import logging
from pathlib import Path
import subprocess

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def check_dependencies():
    """Check that required Python packages are installed."""
    logger.info("\n" + "="*60)
    logger.info("CHECKING DEPENDENCIES")
    logger.info("="*60 + "\n")

    required_packages = [
        'pandas',
        'requests',
        'openpyxl',  # For reading Excel files
        'numpy'
    ]

    missing_packages = []

    for package in required_packages:
        try:
            __import__(package)
            logger.info(f"  ✓ {package}")
        except ImportError:
            logger.error(f"  ✗ {package} - NOT INSTALLED")
            missing_packages.append(package)

    if missing_packages:
        logger.error("\n" + "="*60)
        logger.error("MISSING DEPENDENCIES")
        logger.error("="*60)
        logger.error("\nPlease install missing packages:")
        logger.error(f"  pip install {' '.join(missing_packages)}")
        logger.error("\nOr install all requirements:")
        logger.error("  pip install pandas requests openpyxl numpy")
        return False

    logger.info("\n✓ All dependencies installed\n")
    return True


def run_script(script_name, description):
    """
    Run a Python script and handle errors.

    Args:
        script_name: Name of script to run
        description: Description of what the script does

    Returns:
        bool: True if successful, False otherwise
    """
    logger.info("\n" + "="*60)
    logger.info(description.upper())
    logger.info("="*60 + "\n")

    script_path = Path(__file__).parent / script_name

    if not script_path.exists():
        logger.error(f"✗ Script not found: {script_path}")
        return False

    try:
        # Import and run the script
        logger.info(f"Running: {script_name}\n")

        if script_name == 'download_bankruptcy_data.py':
            from download_bankruptcy_data import main as bankruptcy_main
            bankruptcy_main()

        elif script_name == 'download_census_data.py':
            from download_census_data import main as census_main
            census_main()

        elif script_name == 'process_bankruptcy_data.py':
            from process_bankruptcy_data import main as process_main
            process_main()

        logger.info(f"\n✓ {description} - COMPLETE\n")
        return True

    except Exception as e:
        logger.error(f"\n✗ Error running {script_name}: {e}")
        logger.error(f"You can try running it manually: python scripts/{script_name}")
        return False


def verify_sports_betting_data():
    """Verify that sports betting legalization data exists."""
    logger.info("\n" + "="*60)
    logger.info("VERIFYING SPORTS BETTING DATA")
    logger.info("="*60 + "\n")

    data_file = Path('data/raw/sports_betting/sports_betting_legalization.csv')

    if data_file.exists():
        import pandas as pd
        df = pd.read_csv(data_file)
        mobile_states = df[df['mobile_legal'] == 1]
        logger.info(f"  ✓ Sports betting data found")
        logger.info(f"  States with mobile betting: {len(mobile_states)}")
        logger.info(f"  Total states in dataset: {len(df)}")

        # Show some examples
        logger.info("\n  Example legalization dates:")
        examples = mobile_states.head(5)[['state', 'mobile_launch_date']]
        for _, row in examples.iterrows():
            logger.info(f"    {row['state']}: {row['mobile_launch_date']}")

        return True
    else:
        logger.error(f"  ✗ Sports betting data not found at: {data_file}")
        logger.error("  This file should have been created during setup")
        return False


def create_requirements_file():
    """Create a requirements.txt file for easy installation."""
    requirements_file = Path('requirements.txt')

    requirements_content = """# Python Requirements for Sports Betting Analysis
# Install with: pip install -r requirements.txt

pandas>=1.5.0
requests>=2.28.0
openpyxl>=3.0.0
numpy>=1.23.0
matplotlib>=3.5.0
seaborn>=0.12.0
scipy>=1.9.0
statsmodels>=0.13.0
"""

    with open(requirements_file, 'w') as f:
        f.write(requirements_content)

    logger.info(f"\n✓ Created {requirements_file}")


def main():
    """Main function to download all data."""

    logger.info("\n" + "#"*60)
    logger.info("# SPORTS BETTING DATA DOWNLOAD - MASTER SCRIPT")
    logger.info("#"*60)
    logger.info("\nThis script will download all data needed for the analysis:")
    logger.info("  1. Bankruptcy filings (US Courts, 2016-2024)")
    logger.info("  2. Census demographics (ACS 5-Year, 2016-2022)")
    logger.info("  3. Verify sports betting legalization dates")
    logger.info("\nEstimated download size: ~500-1000 MB")
    logger.info("Estimated time: 5-15 minutes (depending on connection)")
    logger.info("\n" + "#"*60 + "\n")

    # Check dependencies
    if not check_dependencies():
        logger.error("\n✗ Please install missing dependencies and try again")
        return 1

    # Create requirements file for future use
    create_requirements_file()

    # Track success
    all_success = True

    # Step 1: Verify sports betting data
    if not verify_sports_betting_data():
        logger.warning("\n⚠ Sports betting data verification failed")
        all_success = False

    # Step 2: Download bankruptcy data
    if not run_script('download_bankruptcy_data.py', 'Downloading Bankruptcy Data'):
        logger.warning("\n⚠ Bankruptcy data download had issues")
        all_success = False

    # Step 3: Download Census data
    if not run_script('download_census_data.py', 'Downloading Census Demographics'):
        logger.warning("\n⚠ Census data download had issues")
        all_success = False

    # Step 4: Process bankruptcy data
    if not run_script('process_bankruptcy_data.py', 'Processing Bankruptcy Data'):
        logger.warning("\n⚠ Bankruptcy data processing had issues")
        all_success = False

    # Final summary
    logger.info("\n" + "="*60)
    logger.info("DATA DOWNLOAD COMPLETE!")
    logger.info("="*60 + "\n")

    if all_success:
        logger.info("✓ All data successfully downloaded and processed\n")
        logger.info("Your data is ready in:")
        logger.info("  - data/raw/bankruptcy/")
        logger.info("  - data/raw/demographics/")
        logger.info("  - data/raw/sports_betting/")
        logger.info("  - data/processed/")
        logger.info("\nNext steps:")
        logger.info("  1. Review the data in data/processed/")
        logger.info("  2. Run merge_datasets.py to combine all data sources")
        logger.info("  3. Begin your empirical analysis!")
    else:
        logger.warning("\n⚠ Some downloads had issues. Check the logs above.")
        logger.info("\nYou can run individual scripts manually:")
        logger.info("  python scripts/download_bankruptcy_data.py")
        logger.info("  python scripts/download_census_data.py")
        logger.info("  python scripts/process_bankruptcy_data.py")

    logger.info("\n" + "="*60 + "\n")

    return 0 if all_success else 1


if __name__ == "__main__":
    sys.exit(main())
