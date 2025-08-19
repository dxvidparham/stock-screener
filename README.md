# Stock Analysis and Investment Tier System

A comprehensive stock analysis system that collects financial data, creates comparison visualizations, and categorizes stocks into investment tiers.

## 🚀 Quick Start

1. **Collect Stock Data**:
   ```bash
   uv run python stock_metrics_openbb.py
   ```

2. **Generate Comparison Charts**:
   ```bash
   uv run python stock_comparison_plots.py
   ```

3. **Analyze and Categorize Stocks**:
   ```bash
   uv run python stock_tier_analyzer.py
   ```

## 📊 Features

### Stock Data Collection (`stock_metrics_openbb.py`)
- Comprehensive financial metrics collection using yfinance
- 50+ metrics per stock including valuation, profitability, growth, and financial health
- Automatic data cleaning and validation
- Supports 20+ major stocks (tech, finance, mining, etc.)

### Comparison Visualizations (`stock_comparison_plots.py`)
- Market capitalization comparison
- Valuation metrics (P/E, P/B, P/S ratios)
- Growth metrics (revenue, earnings growth)
- Profitability analysis (ROE, ROA, margins)
- Risk-return scatter plots
- Sector analysis

### Investment Tier Analysis (`stock_tier_analyzer.py`)
- **Tier 1 (🟢 Strong Buy)**: High performers with solid fundamentals
- **Tier 2 (🟡 Watch List)**: Promising companies to monitor
- **Tier 3 (🔴 Avoid/Sell)**: Underperformers or high-risk stocks

#### Scoring Methodology
- **Valuation (25%)**: P/E, P/B, P/S ratios
- **Profitability (30%)**: ROE, ROA, profit margins
- **Growth (25%)**: Revenue and earnings growth
- **Financial Health (20%)**: Debt ratios, liquidity ratios

## 📁 Output Files

### Data Files
- `stock_metrics_openbb_YYYYMMDD_HHMMSS.csv` - Raw financial data
- `stock_tier_analysis_YYYYMMDD_HHMMSS.csv` - Tier analysis results

### Visualizations
- `plots/stock_market_cap_comparison_*.png` - Market cap comparison
- `plots/stock_valuation_metrics_*.png` - Valuation analysis
- `plots/stock_growth_metrics_*.png` - Growth comparison
- `plots/stock_sector_analysis_*.png` - Sector breakdown
- `plots/stock_risk_return_analysis_*.png` - Risk-return scatter
- `stock_analysis_comprehensive_*.png` - Complete tier analysis chart

### Reports
- `stock_tier_analysis_YYYYMMDD_HHMMSS.txt` - Detailed investment report

## 🏆 Investment Recommendations

### Tier 1 Examples (Strong Buy)
- High ROE (>20%) with reasonable P/E ratios
- Strong revenue growth (>15%)
- Healthy balance sheets (low debt ratios)
- Examples: NVDA, TSM, AU, GFI

### Tier 2 Examples (Watch List) 
- Moderate growth with decent profitability
- Fair valuations but some concerns
- Examples: NTES, TCOM, AAPL, GOOGL

### Tier 3 Examples (Avoid/Sell)
- Negative ROE or very high debt
- Declining revenues or earnings
- Overvalued with poor fundamentals
- Examples: NIO, STNE, SSL

## 🛠 Technical Requirements

- Python 3.12+
- Dependencies managed via `uv` and `pyproject.toml`
- Key libraries: pandas, yfinance, matplotlib, seaborn

## 📈 Metrics Analyzed

- **Valuation**: P/E, P/B, P/S, PEG ratios
- **Profitability**: ROE, ROA, profit margins, operating margins
- **Growth**: Revenue growth, earnings growth
- **Financial Health**: Debt-to-equity, current ratio, quick ratio
- **Market Performance**: 52-week highs/lows, moving averages
- **Dividend Information**: Yield, payout ratio

## 🎯 Investment Philosophy

This system follows fundamental analysis principles:
1. **Value**: Avoid overvalued stocks
2. **Quality**: Focus on profitable, well-managed companies
3. **Growth**: Prioritize companies with sustainable growth
4. **Safety**: Consider financial stability and debt levels

---
*Note: This is for educational purposes only. Always consult with a financial advisor before making investment decisions.*
