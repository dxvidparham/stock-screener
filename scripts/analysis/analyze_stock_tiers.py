"""
Stock Analysis and Tier Classification System
Analyzes stocks from OpenBB data and categorizes them into investment tiers.

Tier 1: High Performers - Strong Buy
Tier 2: Promising Companies - Watch List
Tier 3: Underperformers - Avoid/Sell

Author: Financial Analytics Team
Date: August 2025
"""

import warnings
from datetime import datetime

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


class StockAnalyzer:
    """Comprehensive stock analysis and tier classification system."""

    def __init__(self, csv_file):
        """Initialize analyzer with stock data."""
        self.data = pd.read_csv(csv_file)
        self.clean_data()
        self.scores = None
        self.tiers = None

    def clean_data(self):
        """Clean and prepare the data for analysis."""
        print("=" * 80)
        print("STOCK DATA ANALYSIS - CLEANING AND PREPARATION")
        print("=" * 80)

        # Remove rows with missing symbols or essential data
        initial_count = len(self.data)
        self.data = self.data.dropna(subset=["Symbol", "Market_Cap"])

        # Remove stocks with no market cap or negative values
        self.data = self.data[self.data["Market_Cap"] > 0]

        # Convert numeric columns and handle missing values
        numeric_cols = [
            "Market_Cap",
            "PE_Ratio",
            "PB_Ratio",
            "PS_Ratio",
            "ROE",
            "ROA",
            "Revenue_Growth",
            "Earnings_Growth",
            "Profit_Margin",
            "Operating_Margin",
            "Current_Ratio",
            "Debt_to_Equity",
            "price",
            "EPS_TTM",
        ]

        for col in numeric_cols:
            if col in self.data.columns:
                self.data[col] = pd.to_numeric(self.data[col], errors="coerce")

        # Fill missing values with appropriate defaults
        self.data["PE_Ratio"] = self.data["PE_Ratio"].fillna(0)  # 0 for negative earnings
        self.data["PB_Ratio"] = self.data["PB_Ratio"].fillna(self.data["PB_Ratio"].median())
        self.data["PS_Ratio"] = self.data["PS_Ratio"].fillna(self.data["PS_Ratio"].median())
        self.data["ROE"] = self.data["ROE"].fillna(0)
        self.data["ROA"] = self.data["ROA"].fillna(0)
        self.data["Revenue_Growth"] = self.data["Revenue_Growth"].fillna(0)
        self.data["Earnings_Growth"] = self.data["Earnings_Growth"].fillna(0)
        self.data["Current_Ratio"] = self.data["Current_Ratio"].fillna(1.0)
        self.data["Debt_to_Equity"] = self.data["Debt_to_Equity"].fillna(self.data["Debt_to_Equity"].median())

        final_count = len(self.data)
        print(f"Data cleaned: {initial_count} → {final_count} stocks")
        print(f"Removed {initial_count - final_count} stocks with insufficient data")
        print()

    def calculate_scores(self):
        """Calculate comprehensive investment scores for each stock."""
        print("CALCULATING INVESTMENT SCORES")
        print("=" * 50)

        scores = pd.DataFrame(index=self.data.index)
        scores["Symbol"] = self.data["Symbol"]
        scores["Company_Name"] = self.data["Company_Name"]
        scores["Sector"] = self.data["Sector"]
        scores["Market_Cap"] = self.data["Market_Cap"]

        # 1. Growth Score (30% weight)
        print("1. Calculating Growth Scores...")
        growth_metrics = []

        # Revenue Growth (15%)
        rev_growth = np.clip(self.data["Revenue_Growth"] / 20, -2, 3)  # Normalize to -2 to 3 scale
        growth_metrics.append(rev_growth * 0.15)

        # Earnings Growth (15%)
        earn_growth = np.clip(self.data["Earnings_Growth"] / 30, -2, 3)  # Normalize to -2 to 3 scale
        growth_metrics.append(earn_growth * 0.15)

        scores["Growth_Score"] = sum(growth_metrics)

        # 2. Profitability Score (25% weight)
        print("2. Calculating Profitability Scores...")
        profit_metrics = []

        # ROE (10%)
        roe_score = np.clip(self.data["ROE"] / 30, -1, 2)  # Normalize ROE
        profit_metrics.append(roe_score * 0.1)

        # ROA (5%)
        roa_score = np.clip(self.data["ROA"] / 20, -1, 2)  # Normalize ROA
        profit_metrics.append(roa_score * 0.05)

        # Profit Margin (10%)
        profit_margin = self.data["Profit_Margin"].fillna(0)
        margin_score = np.clip(profit_margin / 30, -1, 2)  # Normalize margin
        profit_metrics.append(margin_score * 0.1)

        scores["Profitability_Score"] = sum(profit_metrics)

        # 3. Valuation Score (20% weight)
        print("3. Calculating Valuation Scores...")
        valuation_metrics = []

        # P/E Ratio (lower is better, but not negative)
        pe_ratio = self.data["PE_Ratio"].replace(0, np.nan)  # Replace 0 with NaN for calculation
        pe_score = np.where(
            pe_ratio.isna(),
            -0.5,  # Penalty for negative earnings
            np.clip(2 - pe_ratio / 15, -1, 2),  # Lower P/E is better
        )
        valuation_metrics.append(pe_score * 0.1)

        # P/B Ratio (lower is generally better)
        pb_score = np.clip(2 - self.data["PB_Ratio"] / 3, -1, 2)
        valuation_metrics.append(pb_score * 0.05)

        # P/S Ratio (lower is generally better)
        ps_score = np.clip(2 - self.data["PS_Ratio"] / 5, -1, 2)
        valuation_metrics.append(ps_score * 0.05)

        scores["Valuation_Score"] = sum(valuation_metrics)

        # 4. Financial Health Score (15% weight)
        print("4. Calculating Financial Health Scores...")
        health_metrics = []

        # Current Ratio (liquidity)
        current_ratio = self.data["Current_Ratio"].fillna(1.0)
        liquidity_score = np.where(current_ratio >= 1.5, 1, np.where(current_ratio >= 1.0, 0.5, -0.5)) * 0.075
        health_metrics.append(liquidity_score)

        # Debt to Equity (lower is generally better)
        debt_equity = self.data["Debt_to_Equity"].fillna(50)  # Default medium debt
        debt_score = np.clip(1 - debt_equity / 100, -1, 1) * 0.075
        health_metrics.append(debt_score)

        scores["Financial_Health_Score"] = sum(health_metrics)

        # 5. Market Performance Score (10% weight)
        print("5. Calculating Market Performance Scores...")

        # Market Cap Score (larger companies get slight bonus for stability)
        market_cap_billions = self.data["Market_Cap"] / 1e9
        size_score = (
            np.where(
                market_cap_billions >= 100,
                0.5,  # Large cap bonus
                np.where(market_cap_billions >= 10, 0.25, 0),  # Mid cap bonus
            )
            * 0.1
        )

        scores["Market_Performance_Score"] = size_score

        # Calculate Total Score
        scores["Total_Score"] = (
            scores["Growth_Score"]
            + scores["Profitability_Score"]
            + scores["Valuation_Score"]
            + scores["Financial_Health_Score"]
            + scores["Market_Performance_Score"]
        )

        # Add key metrics for reference
        scores["PE_Ratio"] = self.data["PE_Ratio"]
        scores["Revenue_Growth"] = self.data["Revenue_Growth"]
        scores["Earnings_Growth"] = self.data["Earnings_Growth"]
        scores["ROE"] = self.data["ROE"]
        scores["Current_Price"] = self.data["price"]

        self.scores = scores
        print("Investment scores calculated successfully!")
        print()

    def classify_tiers(self):
        """Classify stocks into investment tiers based on scores."""
        print("CLASSIFYING STOCKS INTO INVESTMENT TIERS")
        print("=" * 50)

        if self.scores is None:
            self.calculate_scores()

        # Define tier thresholds
        tier1_threshold = self.scores["Total_Score"].quantile(0.75)  # Top 25%
        tier3_threshold = self.scores["Total_Score"].quantile(0.35)  # Bottom 35%

        def classify_stock(row):
            score = row["Total_Score"]

            # Tier 1: High Performers (Strong Buy)
            if score >= tier1_threshold:
                # Additional checks for Tier 1
                if (
                    row["Revenue_Growth"] > 10
                    or row["Earnings_Growth"] > 15
                    or (row["ROE"] > 15 and row["PE_Ratio"] < 30)
                ):
                    return 1, "Strong Buy - High growth with good fundamentals"
                else:
                    return 2, "Watch List - Good score but verify growth trends"

            # Tier 3: Underperformers (Avoid/Sell)
            elif score <= tier3_threshold:
                if row["Revenue_Growth"] < -5 or row["Earnings_Growth"] < -20 or row["ROE"] < 0:
                    return 3, "Avoid/Sell - Poor fundamentals and negative trends"
                else:
                    return 2, "Watch List - Low score but might recover"

            # Tier 2: Promising Companies (Watch List)
            else:
                return 2, "Watch List - Moderate performance, monitor closely"

        # Apply classification
        tier_info = self.scores.apply(classify_stock, axis=1)
        self.scores["Tier"] = [info[0] for info in tier_info]
        self.scores["Recommendation"] = [info[1] for info in tier_info]

        # Count tiers
        tier_counts = self.scores["Tier"].value_counts().sort_index()

        print(f"Tier 1 (Strong Buy): {tier_counts.get(1, 0)} stocks")
        print(f"Tier 2 (Watch List): {tier_counts.get(2, 0)} stocks")
        print(f"Tier 3 (Avoid/Sell): {tier_counts.get(3, 0)} stocks")
        print()

        self.tiers = self.scores

    def create_visualizations(self):
        """Skip comprehensive visualizations - using clean visualizations instead."""
        if self.tiers is None:
            self.classify_tiers()

        print("SKIPPING COMPREHENSIVE VISUALIZATIONS")
        print("=" * 50)
        print("Using clean visualizations from CleanStockVisualizer instead")
        print("No comprehensive charts will be generated")
        print()

    def generate_reports(self):
        """Generate detailed reports for each tier."""
        if self.tiers is None:
            self.classify_tiers()

        print("GENERATING TIER REPORTS")
        print("=" * 50)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Create comprehensive report
        with open(f"stock_tier_analysis_{timestamp}.txt", "w") as f:
            f.write("COMPREHENSIVE STOCK TIER ANALYSIS REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Total Stocks Analyzed: {len(self.tiers)}\n\n")

            # Overall Statistics
            f.write("OVERALL STATISTICS\n")
            f.write("-" * 20 + "\n")
            tier_counts = self.tiers["Tier"].value_counts().sort_index()
            for tier, count in tier_counts.items():
                percentage = (count / len(self.tiers)) * 100
                f.write(f"Tier {tier}: {count} stocks ({percentage:.1f}%)\n")
            f.write("\n")

            # Tier Analysis
            for tier in sorted(self.tiers["Tier"].unique()):
                tier_data = self.tiers[self.tiers["Tier"] == tier].sort_values("Total_Score", ascending=False)

                tier_names = {
                    1: "TIER 1 - STRONG BUY (High Performers)",
                    2: "TIER 2 - WATCH LIST (Promising Companies)",
                    3: "TIER 3 - AVOID/SELL (Underperformers)",
                }

                f.write(f"{tier_names[tier]}\n")
                f.write("=" * len(tier_names[tier]) + "\n\n")

                # Tier statistics
                f.write("Tier Statistics:\n")
                f.write(f"  Average Total Score: {tier_data['Total_Score'].mean():.2f}\n")
                f.write(f"  Average Revenue Growth: {tier_data['Revenue_Growth'].mean():.1f}%\n")
                f.write(f"  Average ROE: {tier_data['ROE'].mean():.1f}%\n")
                f.write(f"  Average P/E Ratio: {tier_data['PE_Ratio'].mean():.1f}\n")
                f.write(f"  Total Market Cap: ${tier_data['Market_Cap'].sum() / 1e9:.1f}B\n\n")

                # Individual stocks
                f.write("Individual Stocks:\n")
                f.write("-" * 17 + "\n")

                for _, stock in tier_data.iterrows():
                    f.write(f"Symbol: {stock['Symbol']}\n")
                    f.write(f"Company: {stock['Company_Name']}\n")
                    f.write(f"Sector: {stock['Sector']}\n")
                    f.write(f"Total Score: {stock['Total_Score']:.2f}\n")
                    f.write(f"Market Cap: ${stock['Market_Cap'] / 1e9:.1f}B\n")
                    f.write(f"Revenue Growth: {stock['Revenue_Growth']:.1f}%\n")
                    f.write(f"ROE: {stock['ROE']:.1f}%\n")
                    f.write(f"P/E Ratio: {stock['PE_Ratio']:.1f}\n")
                    f.write(f"Recommendation: {stock['Recommendation']}\n")
                    f.write("-" * 40 + "\n")

                f.write("\n\n")

        # Save detailed CSV
        detailed_results = self.tiers[
            [
                "Symbol",
                "Company_Name",
                "Sector",
                "Tier",
                "Recommendation",
                "Total_Score",
                "Growth_Score",
                "Profitability_Score",
                "Valuation_Score",
                "Financial_Health_Score",
                "Market_Performance_Score",
                "Market_Cap",
                "Current_Price",
                "PE_Ratio",
                "Revenue_Growth",
                "Earnings_Growth",
                "ROE",
            ]
        ].sort_values(["Tier", "Total_Score"], ascending=[True, False])

        detailed_results.to_csv(f"stock_tier_analysis_{timestamp}.csv", index=False)

        print("Reports generated:")
        print(f"  - Text report: stock_tier_analysis_{timestamp}.txt")
        print(f"  - CSV report: stock_tier_analysis_{timestamp}.csv")
        print()

    def print_summary(self):
        """Print a concise summary of the analysis."""
        if self.tiers is None:
            self.classify_tiers()

        print("INVESTMENT TIER SUMMARY")
        print("=" * 50)

        for tier in sorted(self.tiers["Tier"].unique()):
            tier_data = self.tiers[self.tiers["Tier"] == tier].sort_values("Total_Score", ascending=False)

            tier_names = {1: "🟢 TIER 1 - STRONG BUY", 2: "🟡 TIER 2 - WATCH LIST", 3: "🔴 TIER 3 - AVOID/SELL"}

            print(f"\n{tier_names[tier]} ({len(tier_data)} stocks)")
            print("-" * 40)

            for _, stock in tier_data.head(5).iterrows():  # Show top 5 per tier
                score_bar = "█" * int(stock["Total_Score"] * 2) if stock["Total_Score"] > 0 else ""
                print(f"{stock['Symbol']:8} | {stock['Total_Score']:5.2f} {score_bar}")
                print(f"         | {stock['Company_Name'][:35]}")
                print(
                    f"         | Growth: {stock['Revenue_Growth']:5.1f}% | ROE: {stock['ROE']:5.1f}% | P/E: {stock['PE_Ratio']:5.1f}"
                )
                print()

            if len(tier_data) > 5:
                print(f"         ... and {len(tier_data) - 5} more stocks")
                print()


def main():
    """Main execution function."""
    print("STOCK INVESTMENT TIER ANALYSIS")
    print("=" * 80)
    print("Analyzing stocks from OpenBB data...")
    print()

    try:
        # Find the latest OpenBB CSV file
        import glob
        import os

        csv_files = glob.glob("/Users/dkdaanpa/Development/Stocks/stock_metrics_openbb_*.csv")
        if not csv_files:
            print("Error: No OpenBB CSV files found. Please run stock_metrics_openbb.py first.")
            return

        latest_csv = max(csv_files, key=lambda f: os.path.getmtime(f))
        print(f"Using latest CSV file: {latest_csv}")
        print()

        # Initialize analyzer
        analyzer = StockAnalyzer(latest_csv)

        # Perform analysis
        analyzer.calculate_scores()
        analyzer.classify_tiers()

        # Generate outputs
        analyzer.create_visualizations()
        analyzer.generate_reports()
        analyzer.print_summary()

        print("\n" + "=" * 80)
        print("ANALYSIS COMPLETE!")
        print("=" * 80)
        print("Files generated:")
        print("  📊 Comprehensive visualization chart")
        print("  📝 Detailed text report")
        print("  📈 CSV analysis data")
        print("\nInvestment recommendations:")
        print("  🟢 Tier 1: Strong buy candidates with solid fundamentals")
        print("  🟡 Tier 2: Watch list - monitor for entry opportunities")
        print("  🔴 Tier 3: Avoid or consider selling if held")

    except Exception as e:
        print(f"Error during analysis: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
