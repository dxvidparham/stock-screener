"""
ETF Visualization Tool
Creates comprehensive plots and charts for ETF analysis results.

Author: Financial Analytics Team
Date: August 2025
"""

import warnings
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")


class ETFVisualizer:
    """Comprehensive ETF visualization and plotting system."""

    def __init__(self, csv_file_path: str, output_dir: str = "etf_plots"):
        """Initialize the visualizer with ETF analysis data."""
        self.csv_file = csv_file_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        # Load data
        self.data = pd.read_csv(csv_file_path)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Set style
        plt.style.use("seaborn-v0_8")
        sns.set_palette("husl")

    def create_performance_overview(self):
        """Create comprehensive performance overview chart."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle("ETF Performance Overview", fontsize=16, fontweight="bold")

        # 1. Returns vs Volatility Scatter
        scatter = ax1.scatter(
            self.data["Volatility"], self.data["CAGR"], c=self.data["Sharpe_Ratio"], s=100, cmap="RdYlGn", alpha=0.7
        )
        ax1.set_xlabel("Volatility (%)")
        ax1.set_ylabel("CAGR (%)")
        ax1.set_title("Risk vs Return (Color = Sharpe Ratio)")
        ax1.grid(True, alpha=0.3)

        # Add colorbar
        cbar = plt.colorbar(scatter, ax=ax1)
        cbar.set_label("Sharpe Ratio")

        # Add labels for each point
        for i, txt in enumerate(self.data["Ticker"]):
            ax1.annotate(
                txt,
                (self.data["Volatility"].iloc[i], self.data["CAGR"].iloc[i]),
                xytext=(5, 5),
                textcoords="offset points",
                fontsize=8,
            )

        # 2. Expense Ratio Distribution
        ax2.bar(
            range(len(self.data)),
            self.data["Expense_Ratio"],
            color=["green" if x < 0.5 else "orange" if x < 1.0 else "red" for x in self.data["Expense_Ratio"]],
        )
        ax2.set_xlabel("ETFs")
        ax2.set_ylabel("Expense Ratio (%)")
        ax2.set_title("Cost Efficiency Analysis")
        ax2.set_xticks(range(len(self.data)))
        ax2.set_xticklabels(self.data["Ticker"], rotation=45)

        # Add horizontal line for average
        avg_expense = self.data["Expense_Ratio"].mean()
        ax2.axhline(y=avg_expense, color="black", linestyle="--", alpha=0.7, label=f"Average: {avg_expense:.2f}%")
        ax2.legend()

        # 3. Risk-Adjusted Returns (Sharpe Ratio)
        colors = ["green" if x > 1.0 else "orange" if x > 0.5 else "red" for x in self.data["Sharpe_Ratio"]]
        ax3.barh(range(len(self.data)), self.data["Sharpe_Ratio"], color=colors)
        ax3.set_ylabel("ETFs")
        ax3.set_xlabel("Sharpe Ratio")
        ax3.set_title("Risk-Adjusted Performance")
        ax3.set_yticks(range(len(self.data)))
        ax3.set_yticklabels(self.data["Ticker"])

        # Add vertical line at 1.0 (good Sharpe ratio threshold)
        ax3.axvline(x=1.0, color="black", linestyle="--", alpha=0.7, label="Good Performance (1.0)")
        ax3.legend()

        # 4. Tier Distribution Pie Chart
        tier_counts = self.data["Tier"].value_counts()
        tier_labels = {1: "Strong Buy", 2: "Consider", 3: "Avoid"}
        labels = [tier_labels.get(tier, f"Tier {tier}") for tier in tier_counts.index]
        colors_pie = ["green", "orange", "red"][: len(tier_counts)]

        ax4.pie(tier_counts.values, labels=labels, colors=colors_pie, autopct="%1.1f%%", startangle=90)
        ax4.set_title("Investment Tier Distribution")

        plt.tight_layout()

        # Save plot
        filename = self.output_dir / f"etf_performance_overview_{self.timestamp}.png"
        plt.savefig(filename, dpi=300, bbox_inches="tight")
        plt.close()

        print(f"  ✅ Performance overview saved: {filename}")

    def create_risk_analysis(self):
        """Create comprehensive risk analysis charts."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle("ETF Risk Analysis", fontsize=16, fontweight="bold")

        # 1. Maximum Drawdown Analysis
        colors = ["green" if x > -20 else "orange" if x > -30 else "red" for x in self.data["Max_Drawdown"]]
        ax1.bar(range(len(self.data)), self.data["Max_Drawdown"], color=colors)
        ax1.set_xlabel("ETFs")
        ax1.set_ylabel("Maximum Drawdown (%)")
        ax1.set_title("Maximum Drawdown Analysis")
        ax1.set_xticks(range(len(self.data)))
        ax1.set_xticklabels(self.data["Ticker"], rotation=45)
        ax1.axhline(y=-20, color="orange", linestyle="--", alpha=0.7, label="Moderate Risk (-20%)")
        ax1.axhline(y=-30, color="red", linestyle="--", alpha=0.7, label="High Risk (-30%)")
        ax1.legend()

        # 2. Beta Analysis
        ax2.scatter(self.data["Beta"], self.data["CAGR"], s=100, alpha=0.7, c=self.data["Volatility"], cmap="viridis")
        ax2.set_xlabel("Beta (Market Sensitivity)")
        ax2.set_ylabel("CAGR (%)")
        ax2.set_title("Beta vs Performance (Color = Volatility)")
        ax2.axvline(x=1.0, color="black", linestyle="--", alpha=0.7, label="Market Beta (1.0)")
        ax2.grid(True, alpha=0.3)
        ax2.legend()

        # Add labels
        for i, txt in enumerate(self.data["Ticker"]):
            ax2.annotate(
                txt,
                (self.data["Beta"].iloc[i], self.data["CAGR"].iloc[i]),
                xytext=(5, 5),
                textcoords="offset points",
                fontsize=8,
            )

        # 3. Volatility Distribution
        ax3.hist(self.data["Volatility"], bins=8, color="skyblue", alpha=0.7, edgecolor="black")
        ax3.set_xlabel("Volatility (%)")
        ax3.set_ylabel("Number of ETFs")
        ax3.set_title("Volatility Distribution")
        ax3.axvline(
            x=self.data["Volatility"].mean(),
            color="red",
            linestyle="--",
            label=f"Average: {self.data['Volatility'].mean():.1f}%",
        )
        ax3.legend()

        # 4. Risk-Return Efficiency Frontier
        # Sort by Sharpe ratio for better visualization
        sorted_data = self.data.sort_values("Sharpe_Ratio", ascending=False)

        ax4.plot(sorted_data["Volatility"], sorted_data["CAGR"], "o-", markersize=8, linewidth=2)
        ax4.set_xlabel("Volatility (%)")
        ax4.set_ylabel("CAGR (%)")
        ax4.set_title("Risk-Return Efficiency")
        ax4.grid(True, alpha=0.3)

        # Highlight efficient frontier
        for i, row in sorted_data.iterrows():
            color = "green" if row["Sharpe_Ratio"] > 1.0 else "orange" if row["Sharpe_Ratio"] > 0.5 else "red"
            ax4.scatter(row["Volatility"], row["CAGR"], c=color, s=100, zorder=5)
            ax4.annotate(
                row["Ticker"], (row["Volatility"], row["CAGR"]), xytext=(5, 5), textcoords="offset points", fontsize=8
            )

        plt.tight_layout()

        # Save plot
        filename = self.output_dir / f"etf_risk_analysis_{self.timestamp}.png"
        plt.savefig(filename, dpi=300, bbox_inches="tight")
        plt.close()

        print(f"  ✅ Risk analysis saved: {filename}")

    def create_cost_tracking_analysis(self):
        """Create cost efficiency and tracking analysis."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle("ETF Cost & Tracking Analysis", fontsize=16, fontweight="bold")

        # 1. Cost vs Performance
        scatter = ax1.scatter(
            self.data["Expense_Ratio"],
            self.data["CAGR"],
            s=self.data["AUM"] / 1e6,
            alpha=0.7,
            c=self.data["Sharpe_Ratio"],
            cmap="RdYlGn",
        )
        ax1.set_xlabel("Expense Ratio (%)")
        ax1.set_ylabel("CAGR (%)")
        ax1.set_title("Cost vs Performance (Size = AUM, Color = Sharpe)")
        ax1.grid(True, alpha=0.3)

        # Add colorbar
        cbar = plt.colorbar(scatter, ax=ax1)
        cbar.set_label("Sharpe Ratio")

        # Add labels
        for i, txt in enumerate(self.data["Ticker"]):
            ax1.annotate(
                txt,
                (self.data["Expense_Ratio"].iloc[i], self.data["CAGR"].iloc[i]),
                xytext=(5, 5),
                textcoords="offset points",
                fontsize=8,
            )

        # 2. Tracking Error Analysis (if available)
        if "Tracking_Error" in self.data.columns and self.data["Tracking_Error"].max() > 0:
            ax2.bar(
                range(len(self.data)),
                self.data["Tracking_Error"],
                color=["green" if x < 2 else "orange" if x < 5 else "red" for x in self.data["Tracking_Error"]],
            )
            ax2.set_xlabel("ETFs")
            ax2.set_ylabel("Tracking Error (%)")
            ax2.set_title("Index Tracking Efficiency")
            ax2.set_xticks(range(len(self.data)))
            ax2.set_xticklabels(self.data["Ticker"], rotation=45)
        else:
            # Show R-Squared instead as a proxy for tracking efficiency
            if "R_Squared" in self.data.columns:
                r_squared_vals = self.data["R_Squared"] * 100  # Convert to percentage
                colors = ["green" if x > 80 else "orange" if x > 60 else "red" for x in r_squared_vals]
                ax2.bar(range(len(self.data)), r_squared_vals, color=colors)
                ax2.set_xlabel("ETFs")
                ax2.set_ylabel("R-Squared (%)")
                ax2.set_title("Market Correlation (Tracking Proxy)")
                ax2.set_xticks(range(len(self.data)))
                ax2.set_xticklabels(self.data["Ticker"], rotation=45)
                ax2.axhline(y=80, color="green", linestyle="--", alpha=0.7, label="Good Correlation (80%)")
                ax2.legend()
            else:
                ax2.text(
                    0.5,
                    0.5,
                    "Tracking Data\\nNot Available",
                    transform=ax2.transAxes,
                    ha="center",
                    va="center",
                    fontsize=14,
                )
                ax2.set_title("Index Tracking Efficiency")

        # 3. AUM vs Liquidity
        if "Avg_Volume_3M" in self.data.columns and self.data["Avg_Volume_3M"].max() > 0:
            ax3.scatter(
                self.data["AUM"] / 1e9,
                self.data["Avg_Volume_3M"],
                s=100,
                alpha=0.7,
                c=self.data["Expense_Ratio"],
                cmap="RdYlBu_r",
            )
            ax3.set_xlabel("AUM (Billions USD)")
            ax3.set_ylabel("Average Daily Volume")
            ax3.set_title("Fund Size vs Liquidity (Color = Expense Ratio)")
            ax3.set_yscale("log")

            # Add labels
            for i, txt in enumerate(self.data["Ticker"]):
                ax3.annotate(
                    txt,
                    (self.data["AUM"].iloc[i] / 1e9, self.data["Avg_Volume_3M"].iloc[i]),
                    xytext=(5, 5),
                    textcoords="offset points",
                    fontsize=8,
                )
        else:
            # Show AUM distribution instead
            aum_billions = self.data["AUM"] / 1e9
            colors = ["green" if x > 1 else "orange" if x > 0.1 else "red" for x in aum_billions]
            ax3.bar(range(len(self.data)), aum_billions, color=colors)
            ax3.set_xlabel("ETFs")
            ax3.set_ylabel("AUM (Billions USD)")
            ax3.set_title("Fund Size Distribution")
            ax3.set_xticks(range(len(self.data)))
            ax3.set_xticklabels(self.data["Ticker"], rotation=45)
            ax3.axhline(y=1, color="green", linestyle="--", alpha=0.7, label="Large Fund (>$1B)")
            ax3.axhline(y=0.1, color="orange", linestyle="--", alpha=0.7, label="Medium Fund (>$100M)")
            ax3.legend()

        # 4. Cost Efficiency Score
        # Calculate cost efficiency (inverse of expense ratio, normalized)
        max_expense = self.data["Expense_Ratio"].max()
        cost_efficiency = (max_expense - self.data["Expense_Ratio"]) / max_expense * 100

        colors = ["green" if x > 80 else "orange" if x > 60 else "red" for x in cost_efficiency]
        ax4.barh(range(len(self.data)), cost_efficiency, color=colors)
        ax4.set_ylabel("ETFs")
        ax4.set_xlabel("Cost Efficiency Score")
        ax4.set_title("Relative Cost Efficiency")
        ax4.set_yticks(range(len(self.data)))
        ax4.set_yticklabels(self.data["Ticker"])

        plt.tight_layout()

        # Save plot
        filename = self.output_dir / f"etf_cost_tracking_{self.timestamp}.png"
        plt.savefig(filename, dpi=300, bbox_inches="tight")
        plt.close()

        print(f"  ✅ Cost & tracking analysis saved: {filename}")

    def create_income_distribution_analysis(self):
        """Create income and distribution analysis."""
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle("ETF Income & Distribution Analysis", fontsize=16, fontweight="bold")

        # 1. Dividend Yield Analysis
        if "Dividend_Yield" in self.data.columns:
            colors = ["green" if x > 3 else "orange" if x > 1 else "gray" for x in self.data["Dividend_Yield"]]
            ax1.bar(range(len(self.data)), self.data["Dividend_Yield"], color=colors)
            ax1.set_xlabel("ETFs")
            ax1.set_ylabel("Dividend Yield (%)")
            ax1.set_title("Income Generation Potential")
            ax1.set_xticks(range(len(self.data)))
            ax1.set_xticklabels(self.data["Ticker"], rotation=45)

            # Add horizontal lines for yield categories
            ax1.axhline(y=1, color="orange", linestyle="--", alpha=0.7, label="Low Yield (1%)")
            ax1.axhline(y=3, color="green", linestyle="--", alpha=0.7, label="Good Yield (3%)")
            ax1.legend()
        else:
            ax1.text(
                0.5,
                0.5,
                "Dividend Yield Data\\nNot Available",
                transform=ax1.transAxes,
                ha="center",
                va="center",
                fontsize=14,
            )
            ax1.set_title("Income Generation Potential")

        # 2. Total Return Composition
        if "Dividend_Yield" in self.data.columns and self.data["Dividend_Yield"].max() > 0:
            capital_gains = self.data["CAGR"] - self.data["Dividend_Yield"]

            x = range(len(self.data))
            ax2.bar(x, capital_gains, label="Capital Appreciation", alpha=0.8)
            ax2.bar(x, self.data["Dividend_Yield"], bottom=capital_gains, label="Dividend Income", alpha=0.8)

            ax2.set_xlabel("ETFs")
            ax2.set_ylabel("Return (%)")
            ax2.set_title("Total Return Composition")
            ax2.set_xticks(x)
            ax2.set_xticklabels(self.data["Ticker"], rotation=45)
            ax2.legend()
        else:
            # Show total returns since income data is limited
            colors = ["green" if x > 10 else "orange" if x > 5 else "red" for x in self.data["CAGR"]]
            ax2.bar(range(len(self.data)), self.data["CAGR"], color=colors)
            ax2.set_xlabel("ETFs")
            ax2.set_ylabel("CAGR (%)")
            ax2.set_title("Total Return Performance")
            ax2.set_xticks(range(len(self.data)))
            ax2.set_xticklabels(self.data["Ticker"], rotation=45)
            ax2.axhline(y=10, color="green", linestyle="--", alpha=0.7, label="Strong Performance (10%)")
            ax2.axhline(y=5, color="orange", linestyle="--", alpha=0.7, label="Moderate Performance (5%)")
            ax2.legend()

        # 3. Yield vs Growth Trade-off
        if self.data["Dividend_Yield"].max() > 0:
            ax3.scatter(
                self.data["Dividend_Yield"],
                self.data["CAGR"],
                s=100,
                alpha=0.7,
                c=self.data["Volatility"],
                cmap="viridis",
            )
            ax3.set_xlabel("Dividend Yield (%)")
            ax3.set_ylabel("CAGR (%)")
            ax3.set_title("Income vs Growth Trade-off (Color = Volatility)")
            ax3.grid(True, alpha=0.3)

            # Add labels
            for i, txt in enumerate(self.data["Ticker"]):
                ax3.annotate(
                    txt,
                    (self.data["Dividend_Yield"].iloc[i], self.data["CAGR"].iloc[i]),
                    xytext=(5, 5),
                    textcoords="offset points",
                    fontsize=8,
                )
        else:
            # Show performance vs volatility instead
            ax3.scatter(
                self.data["Volatility"], self.data["CAGR"], s=100, alpha=0.7, c=self.data["Sharpe_Ratio"], cmap="RdYlGn"
            )
            ax3.set_xlabel("Volatility (%)")
            ax3.set_ylabel("CAGR (%)")
            ax3.set_title("Risk vs Return (Color = Sharpe Ratio)")
            ax3.grid(True, alpha=0.3)

            # Add labels
            for i, txt in enumerate(self.data["Ticker"]):
                ax3.annotate(
                    txt,
                    (self.data["Volatility"].iloc[i], self.data["CAGR"].iloc[i]),
                    xytext=(5, 5),
                    textcoords="offset points",
                    fontsize=8,
                )

        # 4. Risk-Adjusted Performance (Sharpe Ratio)
        if self.data["Dividend_Yield"].max() > 0 and self.data["Volatility"].min() > 0:
            risk_adj_income = self.data["Dividend_Yield"] / self.data["Volatility"] * 100
            colors = ["green" if x > 15 else "orange" if x > 10 else "red" for x in risk_adj_income]

            ax4.barh(range(len(self.data)), risk_adj_income, color=colors)
            ax4.set_ylabel("ETFs")
            ax4.set_xlabel("Risk-Adjusted Income Score")
            ax4.set_title("Income Efficiency (Yield/Volatility)")
            ax4.set_yticks(range(len(self.data)))
            ax4.set_yticklabels(self.data["Ticker"])
        else:
            # Show Sharpe ratio instead as risk-adjusted performance
            colors = ["green" if x > 1.0 else "orange" if x > 0.5 else "red" for x in self.data["Sharpe_Ratio"]]
            ax4.barh(range(len(self.data)), self.data["Sharpe_Ratio"], color=colors)
            ax4.set_ylabel("ETFs")
            ax4.set_xlabel("Sharpe Ratio")
            ax4.set_title("Risk-Adjusted Performance")
            ax4.set_yticks(range(len(self.data)))
            ax4.set_yticklabels(self.data["Ticker"])
            ax4.axvline(x=1.0, color="green", linestyle="--", alpha=0.7, label="Good Performance (1.0)")
            ax4.axvline(x=0.5, color="orange", linestyle="--", alpha=0.7, label="Moderate Performance (0.5)")
            ax4.legend()

        plt.tight_layout()

        # Save plot
        filename = self.output_dir / f"etf_income_distribution_{self.timestamp}.png"
        plt.savefig(filename, dpi=300, bbox_inches="tight")
        plt.close()

        print(f"  ✅ Income & distribution analysis saved: {filename}")

    def create_comprehensive_dashboard(self):
        """Create a comprehensive dashboard summary."""
        fig = plt.figure(figsize=(20, 16))
        gs = fig.add_gridspec(4, 4, hspace=0.3, wspace=0.3)

        fig.suptitle("ETF Portfolio Comprehensive Dashboard", fontsize=20, fontweight="bold")

        # 1. Risk vs Return (Large plot)
        ax1 = fig.add_subplot(gs[0:2, 0:2])
        ax1.scatter(
            self.data["Volatility"],
            self.data["CAGR"],
            s=self.data["AUM"] / 1e6,
            alpha=0.7,
            c=self.data["Sharpe_Ratio"],
            cmap="RdYlGn",
        )
        ax1.set_xlabel("Volatility (%)", fontsize=12)
        ax1.set_ylabel("CAGR (%)", fontsize=12)
        ax1.set_title("Risk vs Return Matrix", fontsize=14, fontweight="bold")
        ax1.grid(True, alpha=0.3)

        # Add labels
        for i, txt in enumerate(self.data["Ticker"]):
            ax1.annotate(
                txt,
                (self.data["Volatility"].iloc[i], self.data["CAGR"].iloc[i]),
                xytext=(5, 5),
                textcoords="offset points",
                fontsize=10,
                fontweight="bold",
            )

        # 2. Performance Rankings
        ax2 = fig.add_subplot(gs[0, 2])
        top_performers = self.data.nlargest(5, "CAGR")
        ax2.barh(range(len(top_performers)), top_performers["CAGR"], color="green", alpha=0.7)
        ax2.set_yticks(range(len(top_performers)))
        ax2.set_yticklabels(top_performers["Ticker"], fontsize=10)
        ax2.set_title("Top 5 Performers\\n(CAGR)", fontsize=11, fontweight="bold")

        # 3. Risk Rankings
        ax3 = fig.add_subplot(gs[1, 2])
        low_risk = self.data.nsmallest(5, "Volatility")
        ax3.barh(range(len(low_risk)), low_risk["Volatility"], color="blue", alpha=0.7)
        ax3.set_yticks(range(len(low_risk)))
        ax3.set_yticklabels(low_risk["Ticker"], fontsize=10)
        ax3.set_title("Lowest Risk\\n(Volatility)", fontsize=11, fontweight="bold")

        # 4. Cost Efficiency
        ax4 = fig.add_subplot(gs[0, 3])
        low_cost = self.data.nsmallest(5, "Expense_Ratio")
        ax4.barh(range(len(low_cost)), low_cost["Expense_Ratio"], color="orange", alpha=0.7)
        ax4.set_yticks(range(len(low_cost)))
        ax4.set_yticklabels(low_cost["Ticker"], fontsize=10)
        ax4.set_title("Most Cost\\nEfficient", fontsize=11, fontweight="bold")

        # 5. Sharpe Ratio Rankings
        ax5 = fig.add_subplot(gs[1, 3])
        best_sharpe = self.data.nlargest(5, "Sharpe_Ratio")
        ax5.barh(range(len(best_sharpe)), best_sharpe["Sharpe_Ratio"], color="purple", alpha=0.7)
        ax5.set_yticks(range(len(best_sharpe)))
        ax5.set_yticklabels(best_sharpe["Ticker"], fontsize=10)
        ax5.set_title("Best Risk-Adjusted\\nReturns", fontsize=11, fontweight="bold")

        # 6. Portfolio Metrics Summary
        ax6 = fig.add_subplot(gs[2, 0:2])
        metrics = [
            f"Total ETFs: {len(self.data)}",
            f"Avg CAGR: {self.data['CAGR'].mean():.1f}%",
            f"Avg Volatility: {self.data['Volatility'].mean():.1f}%",
            f"Avg Expense Ratio: {self.data['Expense_Ratio'].mean():.2f}%",
            f"Avg Sharpe Ratio: {self.data['Sharpe_Ratio'].mean():.2f}",
            f"Total AUM: ${self.data['AUM'].sum() / 1e9:.1f}B",
        ]

        ax6.text(
            0.05,
            0.95,
            "\\n".join(metrics),
            transform=ax6.transAxes,
            fontsize=12,
            verticalalignment="top",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.7),
        )
        ax6.set_xlim(0, 1)
        ax6.set_ylim(0, 1)
        ax6.axis("off")
        ax6.set_title("Portfolio Summary", fontsize=14, fontweight="bold")

        # 7. Tier Distribution
        ax7 = fig.add_subplot(gs[2, 2])
        tier_counts = self.data["Tier"].value_counts().sort_index()
        tier_labels = {1: "Strong Buy", 2: "Consider", 3: "Avoid"}
        labels = [tier_labels.get(tier, f"Tier {tier}") for tier in tier_counts.index]
        colors_pie = ["green", "orange", "red"][: len(tier_counts)]

        ax7.pie(list(tier_counts.values), labels=labels, colors=colors_pie, autopct="%1.0f", startangle=90)
        ax7.set_title("Investment Tiers", fontsize=11, fontweight="bold")

        # 8. Exchange Distribution
        ax8 = fig.add_subplot(gs[2, 3])
        exchanges = {}
        for ticker in self.data["Ticker"]:
            if "." in ticker:
                exchange = ticker.split(".")[-1]
                exchanges[exchange] = exchanges.get(exchange, 0) + 1
            else:
                exchanges["US"] = exchanges.get("US", 0) + 1

        if exchanges:
            ax8.bar(list(exchanges.keys()), list(exchanges.values()), color="lightcoral", alpha=0.7)
            ax8.set_title("Exchange\\nDistribution", fontsize=11, fontweight="bold")
            ax8.tick_params(axis="x", rotation=45)

        # 9. Performance vs Cost Quadrant
        ax9 = fig.add_subplot(gs[3, 0:2])

        # Create quadrants
        median_cagr = self.data["CAGR"].median()
        median_expense = self.data["Expense_Ratio"].median()

        ax9.axhline(y=median_cagr, color="gray", linestyle="--", alpha=0.5)
        ax9.axvline(x=median_expense, color="gray", linestyle="--", alpha=0.5)

        # Color code points by quadrant
        colors = []
        for _, row in self.data.iterrows():
            if row["CAGR"] > median_cagr and row["Expense_Ratio"] < median_expense:
                colors.append("green")  # High return, low cost - best
            elif row["CAGR"] > median_cagr and row["Expense_Ratio"] > median_expense:
                colors.append("orange")  # High return, high cost
            elif row["CAGR"] < median_cagr and row["Expense_Ratio"] < median_expense:
                colors.append("blue")  # Low return, low cost
            else:
                colors.append("red")  # Low return, high cost - worst

        ax9.scatter(self.data["Expense_Ratio"], self.data["CAGR"], c=colors, s=100, alpha=0.7)
        ax9.set_xlabel("Expense Ratio (%)")
        ax9.set_ylabel("CAGR (%)")
        ax9.set_title("Performance vs Cost Quadrants", fontsize=12, fontweight="bold")
        ax9.grid(True, alpha=0.3)

        # Add labels
        for i, txt in enumerate(self.data["Ticker"]):
            ax9.annotate(
                txt,
                (self.data["Expense_Ratio"].iloc[i], self.data["CAGR"].iloc[i]),
                xytext=(3, 3),
                textcoords="offset points",
                fontsize=9,
            )

        # 10. Key Insights Box
        ax10 = fig.add_subplot(gs[3, 2:4])

        best_overall = self.data.loc[self.data["Total_Score"].idxmax()]
        worst_overall = self.data.loc[self.data["Total_Score"].idxmin()]

        insights = [
            "KEY INSIGHTS:",
            f"🏆 Best Overall: {best_overall['Ticker']}",
            f"📉 Needs Attention: {worst_overall['Ticker']}",
            f"💰 Lowest Cost: {self.data.loc[self.data['Expense_Ratio'].idxmin()]['Ticker']}",
            f"🎯 Best Sharpe: {self.data.loc[self.data['Sharpe_Ratio'].idxmax()]['Ticker']}",
            f"📊 {len(self.data[self.data['Tier'] == 1])} Strong Buy recommendations",
            f"⚠️ {len(self.data[self.data['Tier'] == 3])} ETFs to avoid",
        ]

        ax10.text(
            0.05,
            0.95,
            "\\n".join(insights),
            transform=ax10.transAxes,
            fontsize=11,
            verticalalignment="top",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow", alpha=0.8),
        )
        ax10.set_xlim(0, 1)
        ax10.set_ylim(0, 1)
        ax10.axis("off")

        # Save dashboard
        filename = self.output_dir / f"etf_comprehensive_dashboard_{self.timestamp}.png"
        plt.savefig(filename, dpi=300, bbox_inches="tight")
        plt.close()

        print(f"  ✅ Comprehensive dashboard saved: {filename}")

    def create_all_plots(self):
        """Create all ETF visualization plots."""
        print("📊 Creating comprehensive ETF visualizations...")
        print(f"📁 Output directory: {self.output_dir}")
        print()

        self.create_performance_overview()
        self.create_risk_analysis()
        self.create_cost_tracking_analysis()
        self.create_income_distribution_analysis()
        self.create_comprehensive_dashboard()

        print()
        print("🎉 All ETF visualizations completed!")
        print(f"📁 Files saved to: {self.output_dir}")


def main():
    """Test the ETF visualizer with sample data."""
    # Use the enhanced ETF analysis results
    csv_file = "enhanced_etf_analysis_20250817_174140.csv"

    if Path(csv_file).exists():
        visualizer = ETFVisualizer(csv_file, "etf_visualization_output")
        visualizer.create_all_plots()
    else:
        print(f"❌ CSV file {csv_file} not found. Run collect_etf_data.py first.")


if __name__ == "__main__":
    main()
