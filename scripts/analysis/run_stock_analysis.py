"""
Organized Market Plot Generator
Generates comprehensive analysis and visualizations for regulated and OTC markets
using organized directory structure with timestamped outputs.

Author: Financial Data Team
Date: August 2025
"""

import logging
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add the scripts directory to path for imports
script_dir = Path(__file__).parent.parent
sys.path.insert(0, str(script_dir))

# Import project utilities with fallback handling
try:
    from analysis.analyze_stock_tiers import StockAnalyzer
    from data_collection.collect_stock_data import StockMetricsCollector
    from utilities.organize_project import ProjectOrganizer
    from visualization.visualize_stocks import CleanStockVisualizer
except ImportError as e:
    logger.error(f"Import error: {e}")
    logger.error("Please ensure you're running from the correct directory structure")
    sys.exit(1)


def run_stock_data_collection():
    """Run stock data collection."""
    script_path = Path(__file__).parent.parent / "data_collection" / "collect_stock_data.py"
    result = subprocess.run([sys.executable, str(script_path)], capture_output=True, text=True)
    return result.returncode == 0, result.stderr


def run_stock_tier_analysis():
    """Run stock tier analysis."""
    script_path = Path(__file__).parent / "analyze_stock_tiers.py"
    result = subprocess.run([sys.executable, str(script_path)], capture_output=True, text=True)
    return result.returncode == 0, result.stderr


def run_stock_visualization():
    """Run stock visualization."""
    script_path = Path(__file__).parent.parent / "visualization" / "visualize_stocks.py"
    result = subprocess.run([sys.executable, str(script_path)], capture_output=True, text=True)
    return result.returncode == 0, result.stderr


class OrganizedMarketAnalyzer:
    """Comprehensive market analyzer with organized output structure."""

    def __init__(self):
        """Initialize the analyzer with organized structure."""
        self.organizer = ProjectOrganizer()
        self.organizer.create_directory_structure()
        self.timestamp = self.organizer.timestamp

    def collect_market_data(self):
        """Collect data for both regulated and OTC markets."""
        logger.info("🚀 STARTING MARKET DATA COLLECTION")
        logger.info("=" * 60)

        # Initialize collector for regulated market
        collector = StockMetricsCollector()

        # Analyze regulated market
        logger.info("📈 Analyzing regulated market...")
        df_regulated = collector.analyze_market("regulated")

        if not df_regulated.empty:
            regulated_file = self.organizer.data_dir / f"regulated_market_{self.timestamp}.csv"
            df_regulated.to_csv(regulated_file, index=False)
            logger.info(f"✅ Regulated market data saved: {regulated_file}")
        else:
            logger.error("❌ No regulated market data collected")
            regulated_file = None

        # Analyze OTC market
        logger.info("📊 Analyzing OTC market...")
        df_otc = collector.analyze_market("otc")

        if not df_otc.empty:
            otc_file = self.organizer.data_dir / f"otc_market_{self.timestamp}.csv"
            df_otc.to_csv(otc_file, index=False)
            logger.info(f"✅ OTC market data saved: {otc_file}")
        else:
            logger.error("❌ No OTC market data collected")
            otc_file = None

        return regulated_file, otc_file

    def analyze_market_tiers(self, data_file: Path, market_name: str):
        """Perform tier analysis on market data."""
        if data_file is None or not data_file.exists():
            logger.error(f"❌ No data file for {market_name} analysis")
            return None

        logger.info(f"🏆 Analyzing {market_name} market tiers...")

        try:
            # Run tier analysis
            analyzer = StockAnalyzer(str(data_file))
            analyzer.calculate_scores()
            analyzer.classify_tiers()

            # Save tier analysis data
            tier_file = self.organizer.analysis_dir / f"{market_name}_tier_analysis_{self.timestamp}.csv"
            if analyzer.tiers is not None:
                analyzer.tiers.to_csv(tier_file, index=False)
                logger.info(f"✅ {market_name} tier analysis saved: {tier_file}")

                # Generate text report
                self._generate_tier_report(analyzer, market_name)

                return tier_file
            else:
                logger.error(f"❌ No tier data generated for {market_name}")
                return None

        except Exception as e:
            logger.error(f"❌ Error analyzing {market_name} tiers: {str(e)}")
            return None

    def _generate_tier_report(self, analyzer, market_name: str):
        """Generate a text report for tier analysis."""
        report_file = self.organizer.reports_dir / f"{market_name}_tier_report_{self.timestamp}.txt"

        with open(report_file, "w") as f:
            f.write(f"{market_name.upper()} MARKET TIER ANALYSIS REPORT\\n")
            f.write("=" * 60 + "\\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n")
            f.write(f"Total Stocks Analyzed: {len(analyzer.tiers)}\\n\\n")

            # Tier summary
            tier_counts = analyzer.tiers["Tier"].value_counts().sort_index()
            f.write("TIER SUMMARY\\n")
            f.write("-" * 20 + "\\n")
            f.write(f"🟢 Tier 1 (Strong Buy): {tier_counts.get(1, 0)} stocks\\n")
            f.write(f"🟡 Tier 2 (Watch List): {tier_counts.get(2, 0)} stocks\\n")
            f.write(f"🔴 Tier 3 (Avoid/Sell): {tier_counts.get(3, 0)} stocks\\n\\n")

            # Top performers
            top_performers = analyzer.tiers.nlargest(5, "Total_Score")
            f.write("TOP 5 PERFORMERS\\n")
            f.write("-" * 20 + "\\n")
            for _, stock in top_performers.iterrows():
                f.write(f"{stock['Symbol']:8} | Score: {stock['Total_Score']:.2f} | {stock['Company_Name'][:40]}\\n")

        logger.info(f"📝 {market_name} report generated: {report_file}")

    def create_clean_visualizations(self, tier_file: Path, market_name: str):
        """Create clean visualizations for market analysis."""
        if tier_file is None or not tier_file.exists():
            logger.error(f"❌ No tier file for {market_name} visualizations")
            return

        logger.info(f"📊 Creating clean visualizations for {market_name}...")

        try:
            # Create market-specific plot directory
            market_plots_dir = self.organizer.plots_dir / market_name
            market_plots_dir.mkdir(exist_ok=True)

            # Generate clean visualizations
            visualizer = CleanStockVisualizer(str(tier_file))
            saved_plots = visualizer.generate_all_clean_plots(str(market_plots_dir))

            logger.info(f"✅ Generated {len(saved_plots)} plots for {market_name}")

        except Exception as e:
            logger.error(f"❌ Error creating {market_name} visualizations: {str(e)}")

    def run_complete_analysis(self):
        """Run the complete market analysis workflow."""
        logger.info("🎯 STARTING COMPLETE MARKET ANALYSIS")
        logger.info("=" * 80)

        # Step 1: Collect market data
        regulated_file, otc_file = self.collect_market_data()

        # Step 2: Analyze market tiers
        logger.info("\\n" + "=" * 60)
        logger.info("🏆 TIER ANALYSIS PHASE")
        logger.info("=" * 60)

        regulated_tier_file = None
        otc_tier_file = None

        if regulated_file:
            regulated_tier_file = self.analyze_market_tiers(regulated_file, "regulated")

        if otc_file:
            otc_tier_file = self.analyze_market_tiers(otc_file, "otc")

        # Step 3: Create clean visualizations
        logger.info("\\n" + "=" * 60)
        logger.info("📊 VISUALIZATION PHASE")
        logger.info("=" * 60)

        if regulated_tier_file:
            self.create_clean_visualizations(regulated_tier_file, "regulated")

        if otc_tier_file:
            self.create_clean_visualizations(otc_tier_file, "otc")

        # Step 4: Generate final summary
        self._generate_final_summary()

        logger.info("\\n" + "=" * 80)
        logger.info("🎉 COMPLETE ANALYSIS FINISHED")
        logger.info("=" * 80)
        logger.info(f"📁 All outputs saved to: {self.organizer.run_dir}")

    def _generate_final_summary(self):
        """Generate final analysis summary."""
        self.organizer.create_run_summary()

        # Enhanced summary with market specifics
        summary_file = self.organizer.run_dir / "market_analysis_summary.md"

        # Count files by type
        regulated_plots = (
            len(list((self.organizer.plots_dir / "regulated").glob("*.png")))
            if (self.organizer.plots_dir / "regulated").exists()
            else 0
        )
        otc_plots = (
            len(list((self.organizer.plots_dir / "otc").glob("*.png")))
            if (self.organizer.plots_dir / "otc").exists()
            else 0
        )

        summary_content = f"""# Market Analysis Summary
**Run ID:** {self.timestamp}
**Date:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## Analysis Overview
This analysis covers comprehensive evaluation of both regulated and over-the-counter (OTC) market stocks.

### Market Coverage
- **Regulated Market:** Traditional exchange-listed stocks
- **OTC Market:** Over-the-counter traded stocks

### Generated Outputs
- **📊 Data Files:** Market data and tier classifications in `data/`
- **📈 Visualizations:** Clean charts for both markets in `plots/`
  - Regulated Market: {regulated_plots} plots
  - OTC Market: {otc_plots} plots
- **📝 Reports:** Detailed analysis reports in `reports/` and `analysis/`

### Investment Tiers
- **🟢 Tier 1:** Strong Buy - High performers with solid fundamentals
- **🟡 Tier 2:** Watch List - Promising companies to monitor
- **🔴 Tier 3:** Avoid/Sell - Underperforming stocks

### Directory Structure
```
outputs/run_{self.timestamp}/
├── data/                    # Raw market data (CSV)
├── plots/                   # Market visualizations (PNG)
│   ├── regulated/          # Regulated market charts
│   └── otc/                # OTC market charts
├── reports/                 # Text analysis reports
└── analysis/               # Tier analysis data
```

Generated by Organized Market Analyzer v2.0
"""

        with open(summary_file, "w") as f:
            f.write(summary_content)

        logger.info(f"📋 Final summary generated: {summary_file}")


def main():
    """Main execution function."""
    analyzer = OrganizedMarketAnalyzer()
    analyzer.run_complete_analysis()


if __name__ == "__main__":
    main()
