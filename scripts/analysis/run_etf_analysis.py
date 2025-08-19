"""
Organized ETF Market Analyzer
Creates organized output structure for ETF analysis with timestamped directories.

This follows the same organizational pattern as the stock market analyzer,
creating structured output directories for data, plots, reports, and analysis.

Author: Financial Analytics Team
Date: August 2025
"""

import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd


class OrganizedETFAnalyzer:
    """Organized ETF analysis with structured output management."""

    def __init__(self):
        """Initialize the organized ETF analyzer."""
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run_dir = Path("outputs") / f"etf_run_{self.timestamp}"

        # Create organized directory structure
        self.create_directory_structure()

        # European ETF tickers
        self.etf_tickers = [
            "NUCG.L",  # VanEck Uranium and Nuclear Technologies UCITS ETF
            "LOGS.DE",  # Amundi STOXX Europe 600 Energy Screened UCITS ETF Dist
            "IBC4.DE",  # iShares MSCI South Africa UCITS ETF USD (Acc)
            "APX.PA",  # Amundi MSCI AC Asia Ex Japan UCITS ETF Acc
            "RARE.MI",  # WisdomTree Strategic Metals and Rare Earths Miners UCITS ETF - USD Acc
            "MWOE.DE",  # Amundi MSCI World ETF DR USD Acc
            "FLXE.DE",  # Franklin Emerging Markets ETF
            "D5BK.DE",  # Xtrackers FTSE Developed Europe Real Estate UCITS ETF 1C
            "BCFR.DE",  # UBS Solactive US Listed Gold & Silver Miners UCITS ETF USD acc
            "AMEL.DE",  # Amundi MSCI EM Latin America UCITS ETF - EUR (C)
            "EUNL.DE",  # iShares Core MSCI World UCITS ETF USD (Acc)
            "SEC0.DE",  # iShares MSCI Global Semiconductors UCITS ETF USD (Acc)
            "SMH",  # VanEck Semiconductor ETF
            "CEMR.DE",  # Invesco QQQ Trust
            "IS3R.DE",  # Invesco S&P 500® Momentum ETF
            "XDEM.DE",  # Roundhill Generative AI & Technology ETF
            "QDVA.DE",  # Roundhill Generative AI & Technology ETF
            "CBUH.DE",  # Roundhill Generative AI & Technology ETF
            "XWEM.DE",  # Roundhill Generative AI & Technology ETF
            "FTGM.DE",  # Roundhill Generative AI & Technology ETF
        ]

    def create_directory_structure(self):
        """Create organized directory structure for ETF analysis."""
        self.dirs = {
            "data": self.run_dir / "data",
            "plots": self.run_dir / "plots",
            "reports": self.run_dir / "reports",
            "analysis": self.run_dir / "analysis",
        }

        # Create all directories
        for dir_path in self.dirs.values():
            dir_path.mkdir(parents=True, exist_ok=True)

        print("📁 Created organized ETF analysis structure:")
        print(f"   📊 Run Directory: {self.run_dir}")
        for name, path in self.dirs.items():
            print(f"   📂 {name.title()}: {path}")
        print()

    def run_enhanced_etf_analysis(self):
        """Run the enhanced ETF analyzer and organize outputs."""
        print("🔍 Running Enhanced ETF Analysis...")
        print("=" * 60)

        try:
            # Run enhanced ETF analyzer
            script_path = Path(__file__).parent.parent / "data_collection" / "collect_etf_data.py"
            result = subprocess.run([sys.executable, str(script_path)], capture_output=True, text=True, cwd=".")

            if result.returncode == 0:
                print("✅ Enhanced ETF analysis completed successfully!")

                # Find and move the generated CSV file
                csv_files = list(Path(".").glob("enhanced_etf_analysis_*.csv"))
                if csv_files:
                    latest_csv = max(csv_files, key=lambda x: x.stat().st_mtime)
                    target_csv = self.dirs["data"] / f"etf_analysis_{self.timestamp}.csv"
                    shutil.move(str(latest_csv), str(target_csv))
                    print(f"📊 Moved ETF analysis data: {target_csv}")
                    return str(target_csv)
                else:
                    print("⚠️ No ETF analysis CSV file found")
                    return None
            else:
                print("❌ Enhanced ETF analysis failed:")
                print(result.stderr)
                return None

        except Exception as e:
            print(f"❌ Error running enhanced ETF analysis: {e}")
            return None

    def run_etf_visualizations(self, csv_file_path):
        """Run ETF visualizations and organize outputs."""
        print("📊 Creating ETF Visualizations...")
        print("=" * 60)

        # Create custom ETF visualizer for this run
        visualizer_script = self.create_custom_visualizer(csv_file_path)
        viz_output_dir = Path("etf_visualization_output")

        try:
            # Run the custom visualizer
            result = subprocess.run([sys.executable, visualizer_script], capture_output=True, text=True, cwd=".")

            if result.returncode == 0:
                print("✅ ETF visualizations completed successfully!")

                # Move generated plots to organized structure
                if viz_output_dir.exists():
                    # Move all recent PNG files to our plots directory
                    png_files = list(viz_output_dir.glob("*.png"))
                    moved_count = 0

                    # Sort by modification time and take the most recent files
                    png_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

                    # Move the 5 most recent files (should be from this run)
                    for png_file in png_files[:5]:
                        target_file = self.dirs["plots"] / png_file.name
                        shutil.move(str(png_file), str(target_file))
                        moved_count += 1

                    print(f"📈 Moved {moved_count} visualization files to: {self.dirs['plots']}")

            else:
                print("❌ ETF visualization failed:")
                print(result.stderr)

        except Exception as e:
            print(f"❌ Error running ETF visualizations: {e}")

        finally:
            # Clean up temporary files and directories
            try:
                # Remove temporary visualizer script
                Path(visualizer_script).unlink(missing_ok=True)

                # Remove empty visualization output directory if it exists
                if viz_output_dir.exists():
                    # Remove any remaining files
                    for file in viz_output_dir.rglob("*"):
                        if file.is_file():
                            file.unlink()
                    # Remove the directory itself
                    viz_output_dir.rmdir()

            except Exception as cleanup_error:
                print(f"⚠️ Warning: Could not clean up temporary files: {cleanup_error}")

    def create_custom_visualizer(self, csv_file_path):
        """Create a custom visualizer script that uses our specific CSV file."""
        script_content = f'''
"""Temporary ETF visualizer for organized output"""
import sys
import os
from pathlib import Path

# Get the absolute path to the workspace root
current_file = Path(__file__).resolve()
workspace_root = current_file.parent

# Add the scripts directory to path
scripts_dir = workspace_root / "scripts"
sys.path.insert(0, str(scripts_dir))

# Try to import the ETF visualizer
try:
    from visualization.visualize_etfs import ETFVisualizer
except ImportError:
    # Fallback: try direct import from the visualization directory
    sys.path.insert(0, str(scripts_dir / "visualization"))
    from visualize_etfs import ETFVisualizer

def main():
    try:
        # Use a temporary directory that will be cleaned up
        temp_output_dir = "etf_visualization_output"
        visualizer = ETFVisualizer("{csv_file_path}", temp_output_dir)
        visualizer.create_all_plots()
        print("✅ ETF visualization completed successfully!")
    except Exception as e:
        print(f"❌ Error in ETF visualization: {{e}}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
'''

        script_path = f"temp_etf_visualizer_{self.timestamp}.py"
        with open(script_path, "w") as f:
            f.write(script_content)

        return script_path

    def generate_etf_summary_report(self, csv_file_path):
        """Generate a comprehensive ETF analysis summary report."""
        print("📝 Generating ETF Summary Report...")
        print("=" * 60)

        try:
            # Load the ETF analysis data
            etf_data = pd.read_csv(csv_file_path)

            # Generate summary report
            report_lines = [
                "ETF PORTFOLIO ANALYSIS SUMMARY",
                "=" * 50,
                f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                f"Total ETFs Analyzed: {len(etf_data)}",
                f"Analysis Timestamp: {self.timestamp}",
                "",
                "PORTFOLIO OVERVIEW",
                "-" * 30,
                f"Average CAGR: {etf_data['CAGR'].mean():.2f}%",
                f"Average Expense Ratio: {etf_data['Expense_Ratio'].mean():.2f}%",
                f"Average Sharpe Ratio: {etf_data['Sharpe_Ratio'].mean():.2f}",
                f"Average Volatility: {etf_data['Volatility'].mean():.2f}%",
                f"Total AUM: ${etf_data['AUM'].sum() / 1e9:.2f}B",
                "",
            ]

            # Investment tiers analysis
            tier_counts = etf_data["Tier"].value_counts().sort_index()
            tier_names = {1: "Strong Buy", 2: "Consider", 3: "Avoid"}

            report_lines.extend(
                [
                    "INVESTMENT TIER DISTRIBUTION",
                    "-" * 30,
                ]
            )

            for tier, count in tier_counts.items():
                tier_name = tier_names.get(tier, f"Tier {tier}")
                percentage = (count / len(etf_data)) * 100
                report_lines.append(f"{tier_name}: {count} ETFs ({percentage:.1f}%)")

            report_lines.extend(["", "TOP PERFORMERS", "-" * 30])

            # Top performers by different metrics
            top_cagr = etf_data.nlargest(3, "CAGR")
            top_sharpe = etf_data.nlargest(3, "Sharpe_Ratio")
            lowest_cost = etf_data.nsmallest(3, "Expense_Ratio")

            report_lines.extend(
                [
                    "Best CAGR Performance:",
                    *[f"  • {row['Ticker']}: {row['CAGR']:.1f}%" for _, row in top_cagr.iterrows()],
                    "",
                    "Best Risk-Adjusted Returns (Sharpe Ratio):",
                    *[f"  • {row['Ticker']}: {row['Sharpe_Ratio']:.2f}" for _, row in top_sharpe.iterrows()],
                    "",
                    "Most Cost Efficient:",
                    *[f"  • {row['Ticker']}: {row['Expense_Ratio']:.2f}%" for _, row in lowest_cost.iterrows()],
                    "",
                ]
            )

            # Exchange distribution
            exchanges = {}
            for ticker in etf_data["Ticker"]:
                if "." in ticker:
                    exchange = ticker.split(".")[-1]
                    exchanges[exchange] = exchanges.get(exchange, 0) + 1
                else:
                    exchanges["US"] = exchanges.get("US", 0) + 1

            report_lines.extend(
                [
                    "EXCHANGE DISTRIBUTION",
                    "-" * 30,
                ]
            )

            exchange_names = {
                "L": "London Stock Exchange",
                "DE": "Deutsche Börse (Frankfurt)",
                "PA": "Euronext Paris",
                "MI": "Borsa Italiana (Milan)",
                "US": "US Exchanges",
            }

            for exchange, count in exchanges.items():
                name = exchange_names.get(exchange, f"{exchange} Exchange")
                report_lines.append(f"{name}: {count} ETFs")

            # Risk analysis
            report_lines.extend(
                [
                    "",
                    "RISK ANALYSIS",
                    "-" * 30,
                    f"Highest Volatility: {etf_data['Volatility'].max():.1f}%",
                    f"Lowest Volatility: {etf_data['Volatility'].min():.1f}%",
                    f"Worst Drawdown: {etf_data['Max_Drawdown'].min():.1f}%",
                    "",
                    "RECOMMENDATIONS",
                    "-" * 30,
                ]
            )

            # Add specific recommendations for each tier
            for tier in [1, 2, 3]:
                tier_etfs = etf_data[etf_data["Tier"] == tier]
                if len(tier_etfs) > 0:
                    tier_name = tier_names.get(tier, f"Tier {tier}")
                    report_lines.append(f"{tier_name} ETFs:")
                    for _, etf in tier_etfs.iterrows():
                        report_lines.append(f"  • {etf['Ticker']}: {etf['Recommendation']}")
                    report_lines.append("")

            # Write summary report
            summary_file = self.dirs["reports"] / f"etf_analysis_summary_{self.timestamp}.txt"
            with open(summary_file, "w") as f:
                f.write("\n".join(report_lines))

            print(f"📝 Summary report saved: {summary_file}")

            # Also create a markdown version
            md_file = self.run_dir / f"etf_analysis_summary_{self.timestamp}.md"
            md_content = "\n".join(report_lines).replace("=", "#").replace("-", "##")
            with open(md_file, "w") as f:
                f.write(f"# {md_content}")

            print(f"📝 Markdown summary saved: {md_file}")

        except Exception as e:
            print(f"❌ Error generating summary report: {e}")

    def create_run_summary(self):
        """Create a run summary with file inventory."""
        print("📋 Creating Run Summary...")

        summary_lines = [
            "ETF ANALYSIS RUN SUMMARY",
            "========================",
            f"Timestamp: {self.timestamp}",
            f"Run Directory: {self.run_dir}",
            f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "GENERATED FILES:",
            "---------------",
        ]

        # Count files in each directory
        for dir_name, dir_path in self.dirs.items():
            files = list(dir_path.glob("*"))
            if files:
                summary_lines.append(f"{dir_name.title()} ({len(files)} files):")
                for file in files:
                    file_size = file.stat().st_size / 1024  # KB
                    summary_lines.append(f"  • {file.name} ({file_size:.1f} KB)")
                summary_lines.append("")

        # Write run summary
        run_summary_file = self.run_dir / "run_summary.md"
        with open(run_summary_file, "w") as f:
            f.write("\n".join(summary_lines))

        print(f"📋 Run summary saved: {run_summary_file}")

    def run_complete_analysis(self):
        """Run the complete organized ETF analysis."""
        print("🚀 ORGANIZED ETF MARKET ANALYSIS")
        print("=" * 80)
        print("Starting comprehensive ETF analysis with organized outputs...")
        print(f"Timestamp: {self.timestamp}")
        print()

        # Step 1: Run enhanced ETF analysis
        csv_file = self.run_enhanced_etf_analysis()
        print()

        if csv_file:
            # Step 2: Create visualizations
            self.run_etf_visualizations(csv_file)
            print()

            # Step 3: Generate summary report
            self.generate_etf_summary_report(csv_file)
            print()

        # Step 4: Create run summary
        self.create_run_summary()
        print()

        # Step 5: Final summary
        print("✅ ORGANIZED ETF ANALYSIS COMPLETED!")
        print("=" * 80)
        print(f"📁 All outputs organized in: {self.run_dir}")
        print(f"📊 Data files: {self.dirs['data']}")
        print(f"📈 Visualizations: {self.dirs['plots']}")
        print(f"📝 Reports: {self.dirs['reports']}")
        print(f"🔍 Analysis: {self.dirs['analysis']}")
        print()
        print("🎯 Next Steps:")
        print(f"   1. Review summary: {self.run_dir}/etf_analysis_summary_{self.timestamp}.md")
        print(f"   2. View charts: {self.dirs['plots']}")
        print(f"   3. Check data: {self.dirs['data']}")
        print()


def main():
    """Main function to run organized ETF analysis."""
    analyzer = OrganizedETFAnalyzer()
    analyzer.run_complete_analysis()


if __name__ == "__main__":
    main()
