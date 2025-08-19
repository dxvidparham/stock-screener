"""
Project Organizer - Structures outputs into timestamped folders
Organizes CSV files and PNG plots into clean directory structure.

Author: Financial Data Team
Date: August 2025
"""

import logging
import shutil
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ProjectOrganizer:
    """Organizes project outputs into structured directories."""

    def __init__(self, base_dir: str = "."):
        """Initialize the organizer."""
        self.base_dir = Path(base_dir)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Define output structure
        self.outputs_dir = self.base_dir / "outputs"
        self.run_dir = self.outputs_dir / f"run_{self.timestamp}"

        # Subdirectories for this run
        self.data_dir = self.run_dir / "data"
        self.plots_dir = self.run_dir / "plots"
        self.reports_dir = self.run_dir / "reports"
        self.analysis_dir = self.run_dir / "analysis"

    def create_directory_structure(self):
        """Create the organized directory structure."""
        logger.info(f"📁 Creating directory structure for run: {self.timestamp}")

        # Create all directories
        self.outputs_dir.mkdir(exist_ok=True)
        self.run_dir.mkdir(exist_ok=True)
        self.data_dir.mkdir(exist_ok=True)
        self.plots_dir.mkdir(exist_ok=True)
        self.reports_dir.mkdir(exist_ok=True)
        self.analysis_dir.mkdir(exist_ok=True)

        logger.info("✅ Created directory structure:")
        logger.info(f"   📊 Data: {self.data_dir}")
        logger.info(f"   📈 Plots: {self.plots_dir}")
        logger.info(f"   📝 Reports: {self.reports_dir}")
        logger.info(f"   🔍 Analysis: {self.analysis_dir}")

    def organize_existing_files(self):
        """Move existing output files to organized structure."""
        logger.info("📦 Organizing existing files...")

        # Move CSV files
        csv_patterns = [
            "regulated_market_*.csv",
            "otc_market_*.csv",
            "*_tier_analysis_*.csv",
            "stock_metrics_*.csv",
            "custom_stocks_*.csv",
        ]

        moved_files = 0
        for pattern in csv_patterns:
            for csv_file in self.base_dir.glob(pattern):
                if csv_file.is_file():
                    dest = self.data_dir / csv_file.name
                    shutil.move(str(csv_file), str(dest))
                    logger.info(f"   📄 Moved: {csv_file.name} → data/")
                    moved_files += 1

        # Move PNG files from plots directory
        plots_src = self.base_dir / "plots"
        if plots_src.exists():
            for png_file in plots_src.glob("*.png"):
                if png_file.is_file():
                    dest = self.plots_dir / png_file.name
                    shutil.move(str(png_file), str(dest))
                    logger.info(f"   🖼️  Moved: {png_file.name} → plots/")
                    moved_files += 1

        # Move any standalone PNG files
        for png_file in self.base_dir.glob("*.png"):
            if png_file.is_file():
                dest = self.plots_dir / png_file.name
                shutil.move(str(png_file), str(dest))
                logger.info(f"   🖼️  Moved: {png_file.name} → plots/")
                moved_files += 1

        # Move text reports
        for txt_file in self.base_dir.glob("stock_tier_analysis_*.txt"):
            if txt_file.is_file():
                dest = self.reports_dir / txt_file.name
                shutil.move(str(txt_file), str(dest))
                logger.info(f"   📝 Moved: {txt_file.name} → reports/")
                moved_files += 1

        logger.info(f"✅ Organized {moved_files} files")

    def get_paths(self) -> dict:
        """Get the organized directory paths."""
        return {
            "timestamp": self.timestamp,
            "run_dir": str(self.run_dir),
            "data_dir": str(self.data_dir),
            "plots_dir": str(self.plots_dir),
            "reports_dir": str(self.reports_dir),
            "analysis_dir": str(self.analysis_dir),
        }

    def create_run_summary(self):
        """Create a summary file for this run."""
        summary_file = self.run_dir / "run_summary.md"

        # Count files in each directory
        data_count = len(list(self.data_dir.glob("*.csv")))
        plots_count = len(list(self.plots_dir.glob("*.png")))
        reports_count = len(list(self.reports_dir.glob("*.txt")))

        summary_content = f"""# Analysis Run Summary
**Timestamp:** {self.timestamp}
**Date:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## Output Summary
- **Data Files:** {data_count} CSV files
- **Visualizations:** {plots_count} PNG plots  
- **Reports:** {reports_count} text reports

## Directory Structure
```
outputs/run_{self.timestamp}/
├── data/           # Raw and processed CSV data
├── plots/          # Visualization charts (PNG)
├── reports/        # Text analysis reports
└── analysis/       # Tier analysis and scores
```

## Data Files
"""

        # List data files
        for csv_file in sorted(self.data_dir.glob("*.csv")):
            summary_content += f"- `{csv_file.name}`\n"

        summary_content += "\n## Visualizations\n"

        # List plot files
        for png_file in sorted(self.plots_dir.glob("*.png")):
            summary_content += f"- `{png_file.name}`\n"

        summary_content += "\n## Reports\n"

        # List report files
        for txt_file in sorted(self.reports_dir.glob("*.txt")):
            summary_content += f"- `{txt_file.name}`\n"

        summary_content += """
## Usage
This run contains a complete stock analysis including:
1. Stock metrics collection from both regulated and OTC markets
2. Investment tier analysis (Buy/Watch/Avoid classifications) 
3. Clean visualizations for easy interpretation
4. Comprehensive text reports with investment recommendations

Generated by Stock Metrics Collector v2.0
"""

        with open(summary_file, "w") as f:
            f.write(summary_content)

        logger.info(f"📋 Created run summary: {summary_file}")


def organize_project(base_dir: str = ".") -> dict:
    """Main function to organize the project."""
    organizer = ProjectOrganizer(base_dir)

    # Create structure and organize files
    organizer.create_directory_structure()
    organizer.organize_existing_files()
    organizer.create_run_summary()

    return organizer.get_paths()


if __name__ == "__main__":
    print("🗂️  PROJECT ORGANIZER")
    print("=" * 50)

    paths = organize_project()

    print("\n✅ Project organized successfully!")
    print(f"📁 Run directory: {paths['run_dir']}")
    print(f"🔖 Timestamp: {paths['timestamp']}")
    print("\n📋 Directory structure created:")
    print(f"   📊 Data: {paths['data_dir']}")
    print(f"   📈 Plots: {paths['plots_dir']}")
    print(f"   📝 Reports: {paths['reports_dir']}")
    print(f"   🔍 Analysis: {paths['analysis_dir']}")
