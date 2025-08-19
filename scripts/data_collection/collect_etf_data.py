"""
Enhanced ETF Analyzer with Comprehensive ETF-Specific Metrics
Implements all standard ETF evaluation metrics including tracking error,
cost efficiency, liquidity measures, and proper risk-adjusted returns.

Author: Financial Analytics Team
Date: August 2025
"""

import warnings
from datetime import datetime
from typing import List

import numpy as np
import pandas as pd
import yfinance as yf

warnings.filterwarnings("ignore")


class EnhancedETFAnalyzer:
    """Comprehensive ETF analysis with industry-standard metrics."""

    def __init__(self, etf_tickers: List[str]):
        """Initialize analyzer with ETF tickers."""
        self.tickers = etf_tickers
        self.data = None
        self.scores = None
        self.tiers = None

    def collect_etf_data(self):
        """Collect comprehensive ETF data using yfinance."""
        print("=" * 80)
        print("ENHANCED ETF DATA COLLECTION AND ANALYSIS")
        print("=" * 80)

        etf_data = []

        for ticker in self.tickers:
            print(f"Collecting comprehensive data for {ticker}...")

            try:
                # Get ETF info
                etf = yf.Ticker(ticker)
                info = etf.info

                # Get historical data for multiple periods
                hist_3y = etf.history(period="3y")
                hist_1y = etf.history(period="1y")
                hist_3m = etf.history(period="3mo")
                hist_1m = etf.history(period="1mo")

                if hist_1y.empty:
                    print(f"  ⚠️  No historical data available for {ticker}")
                    continue

                current_price = hist_1y["Close"].iloc[-1]

                # 1. RETURN METRICS
                # Total returns (price + dividends)
                returns_1y = ((current_price / hist_1y["Close"].iloc[0]) - 1) * 100 if len(hist_1y) > 0 else 0
                returns_3m = ((current_price / hist_3m["Close"].iloc[0]) - 1) * 100 if len(hist_3m) > 0 else 0
                returns_1m = ((current_price / hist_1m["Close"].iloc[0]) - 1) * 100 if len(hist_1m) > 0 else 0

                # Annualized return (CAGR)
                if len(hist_3y) > 252:  # At least 1 year of data
                    years = len(hist_3y) / 252
                    cagr = ((current_price / hist_3y["Close"].iloc[0]) ** (1 / years) - 1) * 100
                else:
                    cagr = returns_1y  # Use 1-year return as proxy

                # 2. RISK & VOLATILITY METRICS
                daily_returns = hist_1y["Close"].pct_change().dropna()

                # Standard deviation (annualized volatility)
                volatility = daily_returns.std() * np.sqrt(252) * 100 if len(daily_returns) > 0 else 0

                # Beta (vs S&P 500 as proxy benchmark)
                try:
                    spy = yf.Ticker("SPY")
                    spy_hist = spy.history(period="1y")
                    spy_returns = spy_hist["Close"].pct_change().dropna()

                    if len(spy_returns) > 0 and len(daily_returns) > 0:
                        # Align dates
                        common_dates = daily_returns.index.intersection(spy_returns.index)
                        if len(common_dates) > 20:
                            aligned_etf = daily_returns.loc[common_dates]
                            aligned_spy = spy_returns.loc[common_dates]
                            beta = np.cov(aligned_etf, aligned_spy)[0, 1] / np.var(aligned_spy)
                        else:
                            beta = 1.0
                    else:
                        beta = 1.0
                except:
                    beta = 1.0

                # Maximum drawdown
                rolling_max = hist_1y["Close"].expanding().max()
                drawdown = (hist_1y["Close"] - rolling_max) / rolling_max
                max_drawdown = drawdown.min() * 100

                # Sharpe ratio (using 2% risk-free rate)
                risk_free_rate = 2.0
                sharpe_ratio = (returns_1y - risk_free_rate) / volatility if volatility > 0 else 0

                # Sortino ratio (downside deviation)
                negative_returns = daily_returns[daily_returns < 0]
                downside_vol = negative_returns.std() * np.sqrt(252) * 100 if len(negative_returns) > 0 else volatility
                sortino_ratio = (returns_1y - risk_free_rate) / downside_vol if downside_vol > 0 else 0

                # 3. TRACKING & BENCHMARKING METRICS
                # Tracking error (standard deviation of excess returns vs benchmark)
                if len(spy_returns) > 0 and len(daily_returns) > 0:
                    try:
                        common_dates = daily_returns.index.intersection(spy_returns.index)
                        if len(common_dates) > 20:
                            aligned_etf = daily_returns.loc[common_dates]
                            aligned_spy = spy_returns.loc[common_dates]
                            excess_returns = aligned_etf - aligned_spy
                            tracking_error = excess_returns.std() * np.sqrt(252) * 100
                            tracking_difference = excess_returns.mean() * 252 * 100

                            # R-squared
                            correlation = np.corrcoef(aligned_etf, aligned_spy)[0, 1]
                            r_squared = correlation**2 if not np.isnan(correlation) else 0
                        else:
                            tracking_error = 0
                            tracking_difference = 0
                            r_squared = 0
                    except:
                        tracking_error = 0
                        tracking_difference = 0
                        r_squared = 0
                else:
                    tracking_error = 0
                    tracking_difference = 0
                    r_squared = 0

                # 4. LIQUIDITY & EFFICIENCY METRICS
                avg_volume = hist_3m["Volume"].mean() if len(hist_3m) > 0 else 0

                # Bid-ask spread approximation (using day's high-low as proxy)
                if len(hist_1m) > 0:
                    daily_spreads = (hist_1m["High"] - hist_1m["Low"]) / hist_1m["Close"]
                    avg_spread = daily_spreads.mean() * 100  # As percentage
                else:
                    avg_spread = 0

                # 5. COST METRICS
                expense_ratio = info.get("totalExpenseRatio", None)
                if expense_ratio is None:
                    expense_ratio = info.get("expenseRatio", None)
                if expense_ratio is None:
                    expense_ratio = info.get("managementFee", None)

                if expense_ratio:
                    expense_ratio = expense_ratio * 100  # Convert to percentage
                else:
                    expense_ratio = None

                # Turnover ratio (if available)
                turnover_ratio = info.get("turnoverRate", None)
                if turnover_ratio:
                    turnover_ratio = turnover_ratio * 100

                # 6. FUND CHARACTERISTICS
                aum = info.get("totalAssets", 0)

                # Enhanced dividend yield collection
                dividend_yield = 0
                try:
                    # Try multiple methods to get dividend yield
                    yield_sources = [
                        info.get("yield", 0),
                        info.get("dividendYield", 0),
                        info.get("trailingAnnualDividendYield", 0),
                        info.get("forwardAnnualDividendYield", 0),
                    ]

                    for yield_val in yield_sources:
                        if yield_val and yield_val > 0:
                            dividend_yield = yield_val * 100
                            break

                    # If still no yield, calculate from dividend history
                    if dividend_yield == 0:
                        dividends = etf.dividends
                        if len(dividends) > 0:
                            # Get last 12 months of dividends
                            last_year_divs = dividends.tail(12).sum()
                            if last_year_divs > 0 and current_price > 0:
                                dividend_yield = (last_year_divs / current_price) * 100
                except:
                    dividend_yield = 0

                # Distribution frequency (approximate from dividend data)
                try:
                    dividends = etf.dividends
                    if len(dividends) > 0:
                        yearly_divs = dividends.groupby(dividends.index.year).count()
                        avg_dist_freq = yearly_divs.mean() if len(yearly_divs) > 0 else 0
                    else:
                        avg_dist_freq = 0
                except:
                    avg_dist_freq = 0

                # 7. CONCENTRATION METRICS
                # Top 10 holdings concentration (if available)
                concentration_top10 = info.get("top10Holdings", {}).get("totalWeight", None)
                if concentration_top10:
                    concentration_top10 = concentration_top10 * 100

                etf_record = {
                    # Basic Info
                    "Ticker": ticker,
                    "Name": info.get("longName", ticker),
                    "Fund_Family": info.get("fundFamily", "Unknown"),
                    "Category": info.get("category", "Unknown"),
                    "Current_Price": round(current_price, 2),
                    # Return Metrics
                    "Returns_1Y": round(returns_1y, 2),
                    "Returns_3M": round(returns_3m, 2),
                    "Returns_1M": round(returns_1m, 2),
                    "CAGR": round(cagr, 2),
                    "Dividend_Yield": dividend_yield,
                    # Risk & Volatility
                    "Volatility": round(volatility, 2),
                    "Beta": round(beta, 3),
                    "Max_Drawdown": round(max_drawdown, 2),
                    "Sharpe_Ratio": round(sharpe_ratio, 3),
                    "Sortino_Ratio": round(sortino_ratio, 3),
                    # Tracking & Benchmarking
                    "Tracking_Error": round(tracking_error, 2),
                    "Tracking_Difference": round(tracking_difference, 2),
                    "R_Squared": round(r_squared, 3),
                    # Liquidity & Efficiency
                    "Avg_Volume_3M": int(avg_volume),
                    "Avg_Spread": round(avg_spread, 3),
                    "AUM": aum,
                    # Cost Metrics
                    "Expense_Ratio": expense_ratio,
                    "Turnover_Ratio": turnover_ratio,
                    # Fund Characteristics
                    "Distribution_Frequency": avg_dist_freq,
                    "Concentration_Top10": concentration_top10,
                    # Additional
                    "Previous_Close": info.get("previousClose", current_price),
                    "Day_Change": round(((current_price / info.get("previousClose", current_price)) - 1) * 100, 2)
                    if info.get("previousClose")
                    else 0,
                }

                etf_data.append(etf_record)
                print(f"  ✅ Comprehensive data collected for {ticker}")

            except Exception as e:
                print(f"  ❌ Error collecting data for {ticker}: {str(e)}")
                continue

        if etf_data:
            self.data = pd.DataFrame(etf_data)
            print(f"\\n✅ Successfully collected comprehensive data for {len(self.data)} ETFs")
            self._clean_etf_data()
        else:
            print("❌ No ETF data collected")
            self.data = pd.DataFrame()

    def _clean_etf_data(self):
        """Clean and prepare ETF data for analysis."""
        print("\\nCleaning comprehensive ETF data...")

        if self.data is None or self.data.empty:
            return

        # Fill missing values with appropriate defaults
        numeric_columns = [
            "Expense_Ratio",
            "Turnover_Ratio",
            "Concentration_Top10",
            "Tracking_Error",
            "Tracking_Difference",
            "R_Squared",
        ]

        for col in numeric_columns:
            if col in self.data.columns:
                if col == "Expense_Ratio":
                    # Use median for expense ratio, or 0.5% as default
                    median_val = self.data[col].median()
                    self.data[col] = self.data[col].fillna(median_val if not pd.isna(median_val) else 0.5)
                elif col in ["Tracking_Error", "Tracking_Difference"]:
                    # Default tracking metrics to 0 for non-index ETFs
                    self.data[col] = self.data[col].fillna(0)
                else:
                    # Use median for other metrics
                    median_val = self.data[col].median()
                    self.data[col] = self.data[col].fillna(median_val if not pd.isna(median_val) else 0)

        # Fill other missing values
        self.data["Dividend_Yield"] = self.data["Dividend_Yield"].fillna(0)
        self.data["Beta"] = self.data["Beta"].fillna(1.0)
        self.data["R_Squared"] = self.data["R_Squared"].fillna(0.5)

        print("Comprehensive ETF data cleaned successfully!")

    def calculate_enhanced_etf_scores(self):
        """Calculate comprehensive ETF investment scores using industry-standard metrics."""
        print("\\n" + "=" * 70)
        print("CALCULATING ENHANCED ETF INVESTMENT SCORES")
        print("=" * 70)

        if self.data is None or self.data.empty:
            print("No data available for scoring")
            return

        scores = pd.DataFrame(index=self.data.index)
        scores["Ticker"] = self.data["Ticker"]
        scores["Name"] = self.data["Name"]
        scores["Category"] = self.data["Category"]
        scores["AUM"] = self.data["AUM"]

        # 1. Return Performance Score (30% weight)
        print("1. Calculating Return Performance Scores...")

        # CAGR (15%)
        cagr_norm = np.clip(self.data["CAGR"] / 15, -2, 3)

        # Risk-adjusted return - Sharpe ratio (10%)
        sharpe_norm = np.clip(self.data["Sharpe_Ratio"], -2, 3)

        # Sortino ratio (5%)
        sortino_norm = np.clip(self.data["Sortino_Ratio"], -2, 3)

        scores["Return_Performance_Score"] = cagr_norm * 0.15 + sharpe_norm * 0.10 + sortino_norm * 0.05

        # 2. Cost Efficiency Score (25% weight)
        print("2. Calculating Cost Efficiency Scores...")

        # Expense ratio (20%)
        exp_ratio_score = np.clip(2 - self.data["Expense_Ratio"] / 1.0, -1, 2)

        # Tracking efficiency for index ETFs (5%)
        tracking_score = np.clip(2 - self.data["Tracking_Error"] / 5, -1, 2)

        scores["Cost_Efficiency_Score"] = exp_ratio_score * 0.20 + tracking_score * 0.05

        # 3. Risk Management Score (20% weight)
        print("3. Calculating Risk Management Scores...")

        # Volatility (7%)
        volatility_score = np.clip(2 - self.data["Volatility"] / 25, -2, 2)

        # Maximum drawdown (8%)
        drawdown_score = np.clip(2 + self.data["Max_Drawdown"] / 20, -2, 2)

        # Beta stability (5%)
        beta_score = np.clip(2 - abs(self.data["Beta"] - 1) * 2, -1, 2)

        scores["Risk_Management_Score"] = volatility_score * 0.07 + drawdown_score * 0.08 + beta_score * 0.05

        # 4. Liquidity & Efficiency Score (15% weight)
        print("4. Calculating Liquidity & Efficiency Scores...")

        # AUM size (8%)
        aum_score = np.clip(np.log10(self.data["AUM"] + 1) - 6, -1, 2)

        # Volume liquidity (5%)
        volume_score = np.clip(np.log10(self.data["Avg_Volume_3M"] + 1) - 3, -1, 2)

        # Spread efficiency (2%)
        spread_score = np.clip(2 - self.data["Avg_Spread"] * 10, -1, 2)

        scores["Liquidity_Efficiency_Score"] = aum_score * 0.08 + volume_score * 0.05 + spread_score * 0.02

        # 5. Income & Distribution Score (10% weight)
        print("5. Calculating Income & Distribution Scores...")

        # Dividend yield (7%)
        yield_score = np.clip(self.data["Dividend_Yield"] / 4, 0, 2)

        # Distribution consistency (3%)
        dist_score = np.clip(self.data["Distribution_Frequency"] / 4, 0, 1)

        scores["Income_Distribution_Score"] = yield_score * 0.07 + dist_score * 0.03

        # Calculate Total Score
        scores["Total_Score"] = (
            scores["Return_Performance_Score"]
            + scores["Cost_Efficiency_Score"]
            + scores["Risk_Management_Score"]
            + scores["Liquidity_Efficiency_Score"]
            + scores["Income_Distribution_Score"]
        )

        # Add key metrics for reference
        key_metrics = [
            "Expense_Ratio",
            "CAGR",
            "Returns_1Y",
            "Volatility",
            "Sharpe_Ratio",
            "Sortino_Ratio",
            "Beta",
            "Max_Drawdown",
            "Tracking_Error",
            "Dividend_Yield",
            "Current_Price",
            "R_Squared",
        ]

        for metric in key_metrics:
            if metric in self.data.columns:
                scores[metric] = self.data[metric]

        self.scores = scores
        print("Enhanced ETF investment scores calculated successfully!")

    def classify_etf_tiers(self):
        """Classify ETFs into investment tiers based on comprehensive scores."""
        print("\\n" + "=" * 70)
        print("CLASSIFYING ETFs INTO INVESTMENT TIERS")
        print("=" * 70)

        if self.scores is None:
            self.calculate_enhanced_etf_scores()

        if self.scores is None or self.scores.empty:
            print("No scores available for classification")
            return

        # Define tier thresholds based on total score distribution
        tier1_threshold = self.scores["Total_Score"].quantile(0.75)  # Top 25%
        tier3_threshold = self.scores["Total_Score"].quantile(0.40)  # Bottom 40%

        def classify_etf(row):
            score = row["Total_Score"]

            # Tier 1: Top Performers (Strong Buy)
            if score >= tier1_threshold:
                # Additional quality checks for Tier 1
                if row.get("CAGR", 0) > 10 and row.get("Expense_Ratio", 2) < 1.0 and row.get("Sharpe_Ratio", 0) > 0.7:
                    return 1, "Strong Buy - Excellent risk-adjusted returns with low costs"
                elif row.get("CAGR", 0) > 5 and row.get("Expense_Ratio", 2) < 1.5:
                    return 1, "Strong Buy - Good fundamentals with reasonable costs"
                else:
                    return 2, "Consider - High score but verify cost structure"

            # Tier 3: Underperformers (Avoid)
            elif score <= tier3_threshold:
                if (
                    row.get("CAGR", 0) < 0
                    or row.get("Expense_Ratio", 0) > 2.0
                    or row.get("Sharpe_Ratio", 0) < -0.5
                    or row.get("Max_Drawdown", 0) < -40
                ):
                    return 3, "Avoid - Poor performance, high costs, or excessive risk"
                else:
                    return 2, "Consider - Monitor for improvement"

            # Tier 2: Solid Funds (Consider)
            else:
                return 2, "Consider - Balanced performance, suitable for diversified portfolio"

        # Apply classification
        tier_info = self.scores.apply(classify_etf, axis=1)
        self.scores["Tier"] = [info[0] for info in tier_info]
        self.scores["Recommendation"] = [info[1] for info in tier_info]

        # Set tiers reference
        self.tiers = self.scores.copy()

        # Count tiers
        tier_counts = self.scores["Tier"].value_counts().sort_index()

        print(f"Tier 1 (Strong Buy): {tier_counts.get(1, 0)} ETFs")
        print(f"Tier 2 (Consider): {tier_counts.get(2, 0)} ETFs")
        print(f"Tier 3 (Avoid): {tier_counts.get(3, 0)} ETFs")
        print()

    def generate_comprehensive_etf_report(self):
        """Generate comprehensive ETF analysis report with all metrics."""
        if self.tiers is None or self.tiers.empty:
            return "No ETF data available for comprehensive analysis."

        report = []
        report.append("COMPREHENSIVE ETF INVESTMENT ANALYSIS REPORT")
        report.append("=" * 70)
        report.append(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total ETFs Analyzed: {len(self.tiers)}")
        report.append("Enhanced Metrics: Return, Risk, Cost, Tracking, Liquidity")
        report.append("")

        # Executive Summary
        report.append("EXECUTIVE SUMMARY")
        report.append("-" * 20)

        avg_cagr = self.tiers["CAGR"].mean()
        avg_expense = self.tiers["Expense_Ratio"].mean()
        avg_sharpe = self.tiers["Sharpe_Ratio"].mean()
        avg_tracking = self.tiers["Tracking_Error"].mean()

        report.append(f"Portfolio Average CAGR: {avg_cagr:.1f}%")
        report.append(f"Portfolio Average Expense Ratio: {avg_expense:.2f}%")
        report.append(f"Portfolio Average Sharpe Ratio: {avg_sharpe:.2f}")
        report.append(f"Portfolio Average Tracking Error: {avg_tracking:.2f}%")
        report.append("")

        # Tier Analysis
        for tier in [1, 2, 3]:
            tier_data = self.tiers[self.tiers["Tier"] == tier]
            if len(tier_data) > 0:
                tier_names = {1: "TIER 1 - STRONG BUY", 2: "TIER 2 - CONSIDER", 3: "TIER 3 - AVOID"}
                report.append(f"{tier_names[tier]} ({len(tier_data)} ETFs)")
                report.append("-" * 50)

                for _, etf in tier_data.iterrows():
                    report.append(f"• {etf['Ticker']} - {etf['Name'][:60]}")
                    report.append(
                        f"  CAGR: {etf.get('CAGR', 0):.1f}% | Expense: {etf.get('Expense_Ratio', 0):.2f}% | Sharpe: {etf.get('Sharpe_Ratio', 0):.2f}"
                    )
                    report.append(
                        f"  Volatility: {etf.get('Volatility', 0):.1f}% | Tracking Error: {etf.get('Tracking_Error', 0):.2f}%"
                    )
                    report.append(f"  {etf['Recommendation']}")
                    report.append("")

                report.append("")

        # Enhanced Metrics Analysis
        report.append("ENHANCED METRICS ANALYSIS")
        report.append("-" * 30)

        # Cost efficiency leaders
        if not self.tiers["Expense_Ratio"].isna().all():
            lowest_cost = self.tiers.loc[self.tiers["Expense_Ratio"].idxmin()]
            report.append(
                f"Lowest Cost ETF: {lowest_cost['Ticker']} ({lowest_cost['Expense_Ratio']:.2f}% expense ratio)"
            )

        # Best risk-adjusted returns
        best_sharpe = self.tiers.loc[self.tiers["Sharpe_Ratio"].idxmax()]
        report.append(
            f"Best Risk-Adjusted Returns: {best_sharpe['Ticker']} (Sharpe: {best_sharpe['Sharpe_Ratio']:.2f})"
        )

        # Best tracking efficiency
        if not self.tiers["Tracking_Error"].isna().all() and self.tiers["Tracking_Error"].min() >= 0:
            best_tracking = self.tiers.loc[self.tiers["Tracking_Error"].idxmin()]
            report.append(
                f"Best Tracking Efficiency: {best_tracking['Ticker']} ({best_tracking['Tracking_Error']:.2f}% tracking error)"
            )

        # Income leaders
        if not self.tiers["Dividend_Yield"].isna().all() and self.tiers["Dividend_Yield"].max() > 0:
            highest_yield = self.tiers.loc[self.tiers["Dividend_Yield"].idxmax()]
            report.append(f"Highest Income: {highest_yield['Ticker']} ({highest_yield['Dividend_Yield']:.1f}% yield)")

        return "\\n".join(report)

    def get_summary_stats(self):
        """Get enhanced summary statistics."""
        if self.tiers is None:
            return None

        summary = {
            "total_etfs": len(self.tiers),
            "tier_distribution": self.tiers["Tier"].value_counts().to_dict(),
            "avg_expense_ratio": self.tiers["Expense_Ratio"].mean(),
            "avg_cagr": self.tiers["CAGR"].mean(),
            "avg_sharpe": self.tiers["Sharpe_Ratio"].mean(),
            "avg_tracking_error": self.tiers["Tracking_Error"].mean(),
            "best_performer": self.tiers.loc[self.tiers["Total_Score"].idxmax()]["Ticker"],
            "top_tier_etfs": self.tiers[self.tiers["Tier"] == 1]["Ticker"].tolist(),
        }

        return summary


def analyze_etfs_enhanced(etf_tickers: List[str]) -> EnhancedETFAnalyzer:
    """
    Main function to analyze ETFs with comprehensive metrics.

    Args:
        etf_tickers: List of ETF ticker symbols

    Returns:
        EnhancedETFAnalyzer instance with complete analysis
    """
    analyzer = EnhancedETFAnalyzer(etf_tickers)
    analyzer.collect_etf_data()

    if analyzer.data is not None and not analyzer.data.empty:
        analyzer.calculate_enhanced_etf_scores()
        analyzer.classify_etf_tiers()

    return analyzer


if __name__ == "__main__":
    # Test with European ETF tickers
    test_etfs = [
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

    print("🔍 Starting Enhanced ETF Analysis...")
    analyzer = analyze_etfs_enhanced(test_etfs)

    if analyzer.tiers is not None:
        print("\\n" + analyzer.generate_comprehensive_etf_report())

        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"enhanced_etf_analysis_{timestamp}.csv"
        analyzer.tiers.to_csv(output_file, index=False)
        print(f"\\n📊 Enhanced results saved to: {output_file}")
    else:
        print("❌ No analysis results to display")
