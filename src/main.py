"""
Financial Market Analysis System - Main Entry Point

Comprehensive financial data analysis system with organized structure.
This main entry point provides access to all analysis capabilities:
- Stock Market Analysis (Regulated + OTC Markets)
- ETF Analysis (European ETFs)
- Professional Visualizations
- Organized Output Management

All outputs are automatically organized into timestamped directories
for easy tracking and comparison of analysis runs.

Author: Financial Data Team
Date: August 2025
"""

import subprocess
import sys
from pathlib import Path


def run_stock_analysis():
    """Run the complete organized stock market analysis."""
    print("🚀 STOCK MARKET ANALYSIS RUNNER")
    print("=" * 60)
    print("This will generate fresh analysis for both regulated and OTC markets")
    print("All outputs will be organized in timestamped directories")
    print()

    try:
        # Run the organized market analyzer
        print("⚡ Starting organized stock market analysis...")
        script_path = Path(__file__).parent.parent / "scripts" / "analysis" / "run_stock_analysis.py"
        result = subprocess.run([sys.executable, str(script_path)], capture_output=True, text=True)

        if result.returncode == 0:
            print("✅ Stock analysis completed successfully!")

            # Find the latest output directory
            outputs_dir = Path("outputs")
            if outputs_dir.exists():
                # Get the most recent run directory
                run_dirs = [d for d in outputs_dir.iterdir() if d.is_dir() and d.name.startswith("run_")]
                if run_dirs:
                    latest_run = max(run_dirs, key=lambda x: x.name)

                    print(f"📁 Latest analysis saved to: {latest_run}")
                    print()
                    print("📋 Generated Files:")

                    # Show what was generated
                    data_dir = latest_run / "data"
                    plots_dir = latest_run / "plots"
                    reports_dir = latest_run / "reports"
                    analysis_dir = latest_run / "analysis"

                    if data_dir.exists():
                        data_files = list(data_dir.glob("*.csv"))
                        print(f"   📊 Data Files ({len(data_files)}):")
                        for f in data_files:
                            print(f"      • {f.name}")

                    if plots_dir.exists():
                        regulated_plots = (
                            list((plots_dir / "regulated").glob("*.png")) if (plots_dir / "regulated").exists() else []
                        )
                        otc_plots = list((plots_dir / "otc").glob("*.png")) if (plots_dir / "otc").exists() else []
                        print("   📈 Visualization Plots:")
                        print(f"      • Regulated Market: {len(regulated_plots)} charts")
                        print(f"      • OTC Market: {len(otc_plots)} charts")

                    if reports_dir.exists():
                        reports = list(reports_dir.glob("*.txt"))
                        print(f"   📝 Reports ({len(reports)}):")
                        for f in reports:
                            print(f"      • {f.name}")

                    if analysis_dir.exists():
                        analysis_files = list(analysis_dir.glob("*.csv"))
                        print(f"   🔍 Analysis Data ({len(analysis_files)}):")
                        for f in analysis_files:
                            print(f"      • {f.name}")

                    print()
                    print("🎯 Next Steps:")
                    print(f"   1. View plots in: {plots_dir}")
                    print(f"   2. Read reports in: {reports_dir}")
                    print(f"   3. Analyze data in: {analysis_dir}")
                    print(f"   4. Check summary: {latest_run / 'market_analysis_summary.md'}")

        else:
            print("❌ Stock analysis failed!")
            print(result.stderr)

    except Exception as e:
        print(f"❌ Error running stock analysis: {str(e)}")


def run_etf_analysis():
    """Run comprehensive ETF analysis with organized outputs."""
    print("🚀 ETF ANALYSIS RUNNER")
    print("=" * 60)
    print("This will analyze European ETFs with comprehensive metrics and organized outputs")
    print()

    try:
        # Run the organized ETF analyzer
        print("⚡ Starting organized ETF analysis...")
        script_path = Path(__file__).parent.parent / "scripts" / "analysis" / "run_etf_analysis.py"
        result = subprocess.run([sys.executable, str(script_path)], capture_output=True, text=True)

        if result.returncode == 0:
            print("✅ ETF analysis completed successfully!")
            print()
            print("📁 All outputs are organized in timestamped directories:")
            print("   📊 Data Files: outputs/etf_run_*/data/")
            print("   📈 Visualizations: outputs/etf_run_*/plots/")
            print("   📝 Reports: outputs/etf_run_*/reports/")
            print("   🔍 Analysis: outputs/etf_run_*/analysis/")
            print()
            print("📊 Generated content:")
            print("   • Comprehensive ETF analysis data")
            print("   • Professional visualization suite")
            print("   • Detailed summary reports")
            print("   • Risk and performance analysis")
            print("   • Investment tier classifications")
        else:
            print("❌ ETF analysis failed:")
            print(result.stderr)

    except Exception as e:
        print(f"❌ Error running ETF analysis: {e}")


def show_menu():
    """Show the analysis menu."""
    print("🔧 ANALYSIS OPTIONS")
    print("=" * 60)
    print("1. Stock Market Analysis (Regulated + OTC)")
    print("2. ETF Analysis (European ETFs)")
    print("3. Both Stock and ETF Analysis")
    print("4. Show Project Structure")
    print("5. Exit")
    print()

    choice = input("Select option (1-5): ").strip()
    return choice


def show_project_structure():
    """Show the current project structure and capabilities."""
    print("📂 PROJECT STRUCTURE")
    print("=" * 60)
    print("Main Entry Point:")
    print("  • src/main.py - This main application runner")
    print()
    print("Data Collection Scripts:")
    print("  • scripts/data_collection/collect_stock_data.py - Stock data via OpenBB")
    print("  • scripts/data_collection/collect_etf_data.py - ETF data collection")
    print()
    print("Analysis Scripts:")
    print("  • scripts/analysis/run_stock_analysis.py - Organized stock analysis")
    print("  • scripts/analysis/run_etf_analysis.py - Organized ETF analysis")
    print("  • scripts/analysis/analyze_stock_tiers.py - Multi-tier stock analysis")
    print()
    print("Visualization Scripts:")
    print("  • scripts/visualization/visualize_stocks.py - Professional stock charts")
    print("  • scripts/visualization/visualize_etfs.py - ETF-specific visualizations")
    print()
    print("Utility Scripts:")
    print("  • scripts/utilities/organize_project.py - Output organization")
    print()
    print("Output Directories:")
    print("  • outputs/run_* - Timestamped stock analysis runs")
    print("  • outputs/etf_run_* - Timestamped ETF analysis runs")
    print()


def main():
    """Main function to run the financial analysis system."""
    print("🌟 FINANCIAL MARKET ANALYSIS SYSTEM")
    print("=" * 60)
    print("Welcome to the comprehensive financial data analysis system!")
    print("All scripts have been organized with explicit naming for clarity.")
    print()

    while True:
        choice = show_menu()

        if choice == "1":
            print()
            run_stock_analysis()
            print()
            input("Press Enter to continue...")
            print()

        elif choice == "2":
            print()
            run_etf_analysis()
            print()
            input("Press Enter to continue...")
            print()

        elif choice == "3":
            print()
            print("🚀 RUNNING COMPREHENSIVE ANALYSIS")
            print("=" * 60)
            print("Running both stock market and ETF analysis...")
            print()

            run_stock_analysis()
            print()
            print("-" * 60)
            print()
            run_etf_analysis()
            print()
            print("✅ All analyses completed!")
            print()
            input("Press Enter to continue...")
            print()

        elif choice == "4":
            print()
            show_project_structure()
            print()
            input("Press Enter to continue...")
            print()

        elif choice == "5":
            print()
            print("👋 Thank you for using the Financial Analysis System!")
            print("📊 Happy analyzing!")
            break

        else:
            print("❌ Invalid choice. Please select 1-5.")
            print()


if __name__ == "__main__":
    main()
