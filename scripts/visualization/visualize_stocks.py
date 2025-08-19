"""
Clean and Simple Stock Analysis Visualizations
Creates clear, focused plots for better stock analysis.

Author: Financial Data Team
Date: August 2025
"""

import logging
import warnings
from datetime import datetime
from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

# Set up clean plotting style
plt.style.use("default")
sns.set_palette("Set2")


class CleanStockVisualizer:
    """
    Creates clean, focused visualizations for stock analysis.
    """

    def __init__(self, csv_file_path: str):
        """Initialize with the path to the tier analysis CSV file."""
        self.csv_file_path = csv_file_path
        self.df: Optional[pd.DataFrame] = None
        self.load_data()

    def load_data(self):
        """Load and preprocess the tier analysis data."""
        try:
            self.df = pd.read_csv(self.csv_file_path)
            logger.info(f"Loaded tier analysis data for {len(self.df)} stocks")

            # Ensure we have the required columns
            required_cols = ["Symbol", "Tier", "Total_Score", "Company_Name"]
            missing_cols = [col for col in required_cols if col not in self.df.columns]
            if missing_cols:
                raise ValueError(f"Missing required columns: {missing_cols}")

        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise

    def create_tier_overview(self):
        """Create a simple tier overview chart."""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

        # Tier distribution pie chart
        tier_counts = self.df["Tier"].value_counts().sort_index()
        colors = ["#2E8B57", "#FFD700", "#DC143C"]  # Green, Yellow, Red
        labels = ["Tier 1\n(BUY)", "Tier 2\n(WATCH)", "Tier 3\n(AVOID)"]

        wedges, texts, autotexts = ax1.pie(
            tier_counts.values,
            labels=labels,
            colors=colors,
            autopct="%1.1f%%",
            startangle=90,
            textprops={"fontsize": 12, "fontweight": "bold"},
        )
        ax1.set_title("Stock Distribution by Investment Tier", fontsize=14, fontweight="bold", pad=20)

        # Tier counts bar chart
        bars = ax2.bar(range(len(tier_counts)), tier_counts.values, color=colors, alpha=0.8)
        ax2.set_xticks(range(len(tier_counts)))
        ax2.set_xticklabels([f"Tier {i}" for i in tier_counts.index], fontsize=12)
        ax2.set_ylabel("Number of Stocks", fontsize=12)
        ax2.set_title("Stock Count by Tier", fontsize=14, fontweight="bold")
        ax2.grid(axis="y", alpha=0.3)

        # Add value labels on bars
        for bar, value in zip(bars, tier_counts.values):
            ax2.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.1,
                str(value),
                ha="center",
                va="bottom",
                fontsize=12,
                fontweight="bold",
            )

        plt.tight_layout()
        return fig

    def create_top_performers(self):
        """Create a chart showing top performers by tier."""
        fig, axes = plt.subplots(1, 3, figsize=(20, 8))

        tier_colors = {1: "#2E8B57", 2: "#FFD700", 3: "#DC143C"}
        tier_names = {1: "Tier 1 - BUY", 2: "Tier 2 - WATCH", 3: "Tier 3 - AVOID"}

        for i, tier in enumerate([1, 2, 3]):
            tier_data = self.df[self.df["Tier"] == tier].nlargest(10, "Total_Score")

            if not tier_data.empty:
                y_pos = np.arange(len(tier_data))
                bars = axes[i].barh(y_pos, tier_data["Total_Score"], color=tier_colors[tier], alpha=0.8)

                axes[i].set_yticks(y_pos)
                axes[i].set_yticklabels(tier_data["Symbol"], fontsize=10)
                axes[i].set_xlabel("Investment Score", fontsize=12)
                axes[i].set_title(f"{tier_names[tier]}\nTop Performers", fontsize=12, fontweight="bold")
                axes[i].grid(axis="x", alpha=0.3)

                # Add score labels
                for j, (bar, score) in enumerate(zip(bars, tier_data["Total_Score"])):
                    axes[i].text(
                        bar.get_width() + 0.01,
                        bar.get_y() + bar.get_height() / 2,
                        f"{score:.2f}",
                        va="center",
                        fontsize=9,
                    )

                # Invert y-axis to show highest scores at top
                axes[i].invert_yaxis()
            else:
                axes[i].text(
                    0.5,
                    0.5,
                    "No stocks in this tier",
                    ha="center",
                    va="center",
                    transform=axes[i].transAxes,
                    fontsize=12,
                )
                axes[i].set_title(f"{tier_names[tier]}\nNo Stocks", fontsize=12, fontweight="bold")

        plt.tight_layout()
        return fig

    def create_score_distribution(self):
        """Create score distribution visualization."""
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))

        # Score distribution histogram by tier
        tier_colors = {1: "#2E8B57", 2: "#FFD700", 3: "#DC143C"}

        for tier in sorted(self.df["Tier"].unique()):
            tier_data = self.df[self.df["Tier"] == tier]["Total_Score"]
            ax1.hist(
                tier_data,
                alpha=0.7,
                label=f"Tier {tier}",
                color=tier_colors[tier],
                bins=15,
                edgecolor="black",
                linewidth=0.5,
            )

        ax1.set_xlabel("Investment Score", fontsize=12)
        ax1.set_ylabel("Number of Stocks", fontsize=12)
        ax1.set_title("Investment Score Distribution by Tier", fontsize=14, fontweight="bold")
        ax1.legend(fontsize=11)
        ax1.grid(alpha=0.3)

        # Box plot of scores by tier
        tier_data_list = []
        tier_labels = []
        for tier in sorted(self.df["Tier"].unique()):
            tier_data_list.append(self.df[self.df["Tier"] == tier]["Total_Score"])
            tier_labels.append(f"Tier {tier}")

        box_plot = ax2.boxplot(tier_data_list, labels=tier_labels, patch_artist=True)

        # Color the boxes
        for patch, tier in zip(box_plot["boxes"], sorted(self.df["Tier"].unique())):
            patch.set_facecolor(tier_colors[tier])
            patch.set_alpha(0.7)

        ax2.set_ylabel("Investment Score", fontsize=12)
        ax2.set_title("Investment Score Distribution (Box Plot)", fontsize=14, fontweight="bold")
        ax2.grid(alpha=0.3)

        plt.tight_layout()
        return fig

    def create_sector_analysis(self):
        """Create clean sector analysis."""
        if "Sector" not in self.df.columns or self.df["Sector"].isna().all():
            logger.warning("No sector data available")
            return None

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

        # Sector distribution
        sector_counts = self.df["Sector"].value_counts()
        colors = plt.cm.Set3(np.linspace(0, 1, len(sector_counts)))

        wedges, texts, autotexts = ax1.pie(
            sector_counts.values, labels=sector_counts.index, colors=colors, autopct="%1.1f%%", startangle=90
        )
        ax1.set_title("Stock Distribution by Sector", fontsize=14, fontweight="bold")

        # Sector performance (average score)
        sector_avg_score = self.df.groupby("Sector")["Total_Score"].mean().sort_values(ascending=True)

        bars = ax2.barh(
            range(len(sector_avg_score)), sector_avg_score.values, color=colors[: len(sector_avg_score)], alpha=0.8
        )
        ax2.set_yticks(range(len(sector_avg_score)))
        ax2.set_yticklabels(sector_avg_score.index, fontsize=10)
        ax2.set_xlabel("Average Investment Score", fontsize=12)
        ax2.set_title("Average Investment Score by Sector", fontsize=14, fontweight="bold")
        ax2.grid(axis="x", alpha=0.3)

        # Add score labels
        for bar, score in zip(bars, sector_avg_score.values):
            ax2.text(
                bar.get_width() + 0.01, bar.get_y() + bar.get_height() / 2, f"{score:.2f}", va="center", fontsize=9
            )

        plt.tight_layout()
        return fig

    def create_key_metrics_comparison(self):
        """Create comparison of key financial metrics."""
        # Check which metrics are available
        metric_columns = ["Revenue_Growth", "ROE", "PE_Ratio", "Market_Cap"]
        available_metrics = [col for col in metric_columns if col in self.df.columns and not self.df[col].isna().all()]

        if len(available_metrics) < 2:
            logger.warning("Insufficient metric data for comparison")
            return None

        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        axes = axes.flatten()

        tier_colors = {1: "#2E8B57", 2: "#FFD700", 3: "#DC143C"}

        for i, metric in enumerate(available_metrics[:4]):
            if i >= 4:
                break

            ax = axes[i]

            # Create box plot for each tier
            tier_data_list = []
            tier_labels = []
            for tier in sorted(self.df["Tier"].unique()):
                tier_data = self.df[self.df["Tier"] == tier][metric].dropna()
                if not tier_data.empty:
                    tier_data_list.append(tier_data)
                    tier_labels.append(f"Tier {tier}")

            if tier_data_list:
                box_plot = ax.boxplot(tier_data_list, labels=tier_labels, patch_artist=True)

                # Color the boxes
                for patch, tier in zip(box_plot["boxes"], sorted(self.df["Tier"].unique())):
                    if tier in tier_colors:
                        patch.set_facecolor(tier_colors[tier])
                        patch.set_alpha(0.7)

                # Format y-axis for market cap
                if metric == "Market_Cap":
                    ax.set_ylabel("Market Cap (Billions USD)", fontsize=12)
                    # Convert to billions
                    y_ticks = ax.get_yticks()
                    ax.set_yticklabels([f"${tick / 1e9:.0f}B" for tick in y_ticks])
                else:
                    ax.set_ylabel(metric.replace("_", " "), fontsize=12)

                ax.set_title(f"{metric.replace('_', ' ')} by Tier", fontsize=12, fontweight="bold")
                ax.grid(alpha=0.3)

        # Hide unused subplots
        for i in range(len(available_metrics), 4):
            axes[i].set_visible(False)

        plt.tight_layout()
        return fig

    def create_individual_stock_summary(self):
        """Create a summary table of all stocks."""
        fig, ax = plt.subplots(figsize=(16, 10))
        ax.axis("tight")
        ax.axis("off")

        # Select key columns for display
        display_columns = ["Symbol", "Company_Name", "Tier", "Total_Score"]
        if "Sector" in self.df.columns:
            display_columns.append("Sector")
        if "Market_Cap" in self.df.columns:
            display_columns.append("Market_Cap")

        # Sort by tier and score
        display_df = self.df[display_columns].copy()
        display_df = display_df.sort_values(["Tier", "Total_Score"], ascending=[True, False])

        # Format market cap if available
        if "Market_Cap" in display_df.columns:
            display_df["Market_Cap"] = display_df["Market_Cap"].apply(
                lambda x: f"${x / 1e9:.1f}B" if pd.notna(x) else "N/A"
            )

        # Truncate company names for better display
        if "Company_Name" in display_df.columns:
            display_df["Company_Name"] = display_df["Company_Name"].apply(
                lambda x: x[:30] + "..." if isinstance(x, str) and len(x) > 30 else x
            )

        # Create table
        table = ax.table(
            cellText=display_df.values,
            colLabels=display_df.columns,
            cellLoc="left",
            loc="center",
            colWidths=[0.1, 0.4, 0.1, 0.15, 0.15, 0.1],
        )

        # Style the table
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 1.5)

        # Color rows by tier
        tier_colors = {1: "#E8F5E8", 2: "#FFF8DC", 3: "#FFE4E1"}

        for i in range(len(display_df)):
            tier = display_df.iloc[i]["Tier"]
            color = tier_colors.get(tier, "white")
            for j in range(len(display_df.columns)):
                table[(i + 1, j)].set_facecolor(color)

        # Style header
        for j in range(len(display_df.columns)):
            table[(0, j)].set_facecolor("#4CAF50")
            table[(0, j)].set_text_props(weight="bold", color="white")

        ax.set_title("Complete Stock Analysis Summary", fontsize=16, fontweight="bold", pad=20)

        return fig

    def generate_all_clean_plots(self, output_dir: str = None):
        """Generate all clean visualization plots in organized directory structure."""
        # Use organized structure if no specific output_dir is provided
        if output_dir is None:
            from project_organizer import ProjectOrganizer

            organizer = ProjectOrganizer()
            organizer.create_directory_structure()
            output_dir = str(organizer.plots_dir)

        # Create output directory
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        plots = [
            ("tier_overview", self.create_tier_overview),
            ("top_performers", self.create_top_performers),
            ("score_distribution", self.create_score_distribution),
            ("sector_analysis", self.create_sector_analysis),
            ("metrics_comparison", self.create_key_metrics_comparison),
            ("stock_summary", self.create_individual_stock_summary),
        ]

        saved_plots = []
        for plot_name, plot_function in plots:
            try:
                logger.info(f"Generating {plot_name}...")
                fig = plot_function()
                if fig is not None:
                    filename = f"{output_dir}/clean_{plot_name}_{timestamp}.png"
                    fig.savefig(filename, dpi=300, bbox_inches="tight", facecolor="white")
                    saved_plots.append(filename)
                    logger.info(f"Saved {plot_name} to {filename}")
                    plt.close(fig)
                else:
                    logger.warning(f"Could not generate {plot_name} - insufficient data")
            except Exception as e:
                logger.error(f"Error generating {plot_name}: {str(e)}")

        logger.info(f"Generated {len(saved_plots)} clean visualization plots in {output_dir}")
        return saved_plots


def main():
    """Main execution function."""
    # Find the latest tier analysis CSV file
    csv_files = list(Path("/Users/dkdaanpa/Development/Stocks").glob("stock_tier_analysis_*.csv"))
    if not csv_files:
        logger.error("No tier analysis CSV files found. Please run stock_tier_analyzer.py first.")
        return

    latest_csv = max(csv_files, key=lambda f: f.stat().st_mtime)
    logger.info(f"Using latest tier analysis file: {latest_csv}")

    # Create visualizer and generate plots
    visualizer = CleanStockVisualizer(str(latest_csv))
    plots = visualizer.generate_all_clean_plots()

    logger.info(f"Clean stock visualization complete. Generated {len(plots)} plots.")
    print(f"\nGenerated {len(plots)} clean, focused visualization plots:")
    for plot in plots:
        print(f"  - {Path(plot).name}")


if __name__ == "__main__":
    main()
