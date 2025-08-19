"""
Enhanced Stock Metrics Collector using OpenBB integration and yfinance fallback.
Collects comprehensive financial metrics for stock analysis and comparison.

Author: Financial Data Team
Date: August 2025
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import yfinance as yf
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("stock_metrics_openbb.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)


class StockMetricsCollector:
    """
    Comprehensive stock metrics collector with OpenBB integration and yfinance fallback.
    """

    def __init__(self, symbols_list: Optional[List[str]] = None):
        """
        Initialize the metrics collector.

        Args:
            symbols_list: Optional list of stock symbols to analyze.
                         If None, uses regulated_market by default.
        """
        # Regulated market stocks (your original list)
        self.regulated_market = [
            "TSM",  # Taiwan Semiconductor Manufacturing ADR
            "NTES",  # NetEase ADR
            "TCOM",  # Trip.com ADR
            "6690.HK",  # Haier Smart Home Co ltd
            "MELI",  # MercadoLibre
            "BIDU",  # Baidu ADR
            "NVDA",  # NVIDIA
            "PDD",  # PDD ADR
            "XPEV",  # XPeng ADR
            "NIO",  # NIO ADR A
            "NU",  # Nu Holdings
            "CHA",  # Chagee Holdings
            "STNE",  # StoneCo A Common Share
            "GFI",  # Gold Fields ADR
            "AAF.L",  # Airtel Africa Plc (London)
            "ERJ",  # Embraer ADR
            "AU",  # AngloGold Ashanti
            "BN.PA",  # Danone SA (Paris)
            "PLTR",  # Palantir Technologies
            "TMC",  # TMC the metals company
            "AFX.DE",  # Carl Zeiss Meditec AG (Frankfurt)
            "SSL",  # Sasol ADR
            "ENR.DE",  # Siemens Energy AG (Frankfurt)
            "URW.PA",  # Unibail-Rodamco-Westfield (Paris)
            "HIK.L",  # Hikma Pharmaceuticals Plc (London)
            "VALE",  # Vale ADR
            "PBR",  # Petroleo Brasileiro S.A. - Petrobras ADR
            "SGML",  # Sigma Lithium
            "ADYEN.AS",  # Adyen (Amsterdam)
            "ASML",  # ASML Holding
            "NVO",  # Novo Nordisk ADR
            "UMI.BR",  # Umicore SA (Brussels)
            "CRWV",  # Umicore SA (Brussels)
        ]

        # Over-the-counter market stocks
        self.over_the_counter_market = [
            "2331.HK",  # Li Ning Co., Ltd
            "LKNCY",  # Luckin Coffee Inc. - American Depositary Shares
            "SFTBY",  # SoftBank Group Corp. (ADR)
            "0700.HK",  # Tencent Holdings Ltd
            "1810.HK",  # Xiaomi Corporation
            "MPNGY",  # Meituan Dianping American Depositary Receipts
            "0175.HK",  # Geely Automobile Holdings Ltd
            "300750.SZ",  # Contemporary Amperex Technology Co Ltd (CATL)
            "0300.HK",  # Midea Group Co., Ltd American Depositary Receipt
            "2097.HK",  # Mixue Bingcheng Co Ltd American Depositary (estimated)
            "1211.HK",  # BYD Co
            "IMP.JO",  # Impala Platinum Holdings Ltd
            "GRBMF",  # Grupo Bimbo SAB de CV American Depositary Receipts
            "ENLAY",  # Enel SpA (ADR)
        ]

        # Use provided symbols or default to regulated market
        if symbols_list is not None:
            self.symbols = symbols_list
        else:
            self.symbols = self.regulated_market

        logger.info(f"Initialized collector with {len(self.symbols)} symbols")

    def get_yfinance_metrics(self, symbol: str) -> Dict[str, Any]:
        """
        Get comprehensive stock metrics using yfinance.

        Args:
            symbol: Stock symbol to analyze

        Returns:
            Dictionary containing all available metrics
        """
        try:
            logger.info(f"Fetching data for {symbol} using yfinance...")
            ticker = yf.Ticker(symbol)

            # Get current price and basic info
            info = ticker.info
            hist = ticker.history(period="1d")

            if hist.empty:
                logger.warning(f"No price data available for {symbol}")
                return {}

            current_price = hist["Close"].iloc[-1]

            # Get historical data for moving averages
            hist_50d = ticker.history(period="60d")
            hist_200d = ticker.history(period="220d")

            # Calculate moving averages
            ma_50 = hist_50d["Close"].mean() if len(hist_50d) >= 50 else None
            ma_200 = hist_200d["Close"].mean() if len(hist_200d) >= 200 else None

            # Extract comprehensive metrics
            metrics = {
                "Symbol": symbol,
                "symbol": symbol,
                "price": current_price,
                "market_cap": info.get("marketCap"),
                "pe_ratio": info.get("trailingPE"),
                "volume": hist["Volume"].iloc[-1],
                "change_percent": ((current_price - hist["Close"].iloc[-2]) / hist["Close"].iloc[-2] * 100)
                if len(hist) > 1
                else 0,
                "source": "yfinance_fallback",
                # Company Information
                "Company_Name": info.get("longName", ""),
                "Sector": info.get("sector", ""),
                "Industry": info.get("industry", ""),
                "Country": info.get("country", ""),
                "Currency": info.get("currency", ""),
                "Exchange": info.get("exchange", ""),
                # Valuation Metrics
                "Market_Cap": info.get("marketCap"),
                "Enterprise_Value": info.get("enterpriseValue"),
                "PE_Ratio": info.get("trailingPE"),
                "Forward_PE": info.get("forwardPE"),
                "PB_Ratio": info.get("priceToBook"),
                "PS_Ratio": info.get("priceToSalesTrailing12Months"),
                "PEG_Ratio": info.get("pegRatio"),
                # Earnings Metrics
                "EPS_TTM": info.get("trailingEps"),
                "EPS_Forward": info.get("forwardEps"),
                "Revenue_TTM": info.get("totalRevenue"),
                "Revenue_Per_Share": info.get("revenuePerShare"),
                "Gross_Profit": info.get("grossProfits"),
                "EBITDA": info.get("ebitda"),
                # Profitability Ratios
                "Operating_Margin": info.get("operatingMargins", 0) * 100 if info.get("operatingMargins") else None,
                "Profit_Margin": info.get("profitMargins", 0) * 100 if info.get("profitMargins") else None,
                "ROE": info.get("returnOnEquity", 0) * 100 if info.get("returnOnEquity") else None,
                "ROA": info.get("returnOnAssets", 0) * 100 if info.get("returnOnAssets") else None,
                # Financial Health
                "Debt_to_Equity": info.get("debtToEquity"),
                "Current_Ratio": info.get("currentRatio"),
                "Quick_Ratio": info.get("quickRatio"),
                # Dividend Information
                "Dividend_Yield": info.get("dividendYield", 0) * 100 if info.get("dividendYield") else None,
                "Dividend_Rate": info.get("dividendRate"),
                "Payout_Ratio": info.get("payoutRatio", 0) * 100 if info.get("payoutRatio") else None,
                "Ex_Dividend_Date": info.get("exDividendDate"),
                # Book Value and Price Ratios
                "Book_Value": info.get("bookValue"),
                "Price_to_Book": info.get("priceToBook"),
                "Enterprise_to_Revenue": info.get("enterpriseToRevenue"),
                "Enterprise_to_EBITDA": info.get("enterpriseToEbitda"),
                # Growth Metrics
                "Revenue_Growth": info.get("revenueGrowth", 0) * 100 if info.get("revenueGrowth") else None,
                "Earnings_Growth": info.get("earningsGrowth", 0) * 100 if info.get("earningsGrowth") else None,
                # Price Ranges and Moving Averages
                "52_Week_High": info.get("fiftyTwoWeekHigh"),
                "52_Week_Low": info.get("fiftyTwoWeekLow"),
                "50_Day_Average": ma_50,
                "200_Day_Average": ma_200,
                # Share Information
                "Shares_Outstanding": info.get("sharesOutstanding"),
                "Float": info.get("floatShares"),
                "Shares_Short": info.get("sharesShort"),
                "Short_Ratio": info.get("shortRatio"),
            }

            # Clean up None values and format numbers
            for key, value in metrics.items():
                if value is None or (isinstance(value, str) and value == ""):
                    metrics[key] = ""
                elif isinstance(value, (int, float)) and pd.isna(value):
                    metrics[key] = ""

            logger.info(f"Successfully collected metrics for {symbol}")
            return metrics

        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {str(e)}")
            return {"Symbol": symbol, "symbol": symbol, "source": "error", "error": str(e)}

    def collect_all_metrics(self) -> pd.DataFrame:
        """
        Collect metrics for all symbols and return as DataFrame.

        Returns:
            DataFrame containing metrics for all symbols
        """
        logger.info(f"Starting collection for {len(self.symbols)} symbols...")

        all_metrics = []
        for symbol in self.symbols:
            try:
                metrics = self.get_yfinance_metrics(symbol)
                if metrics and "error" not in metrics:
                    all_metrics.append(metrics)
                else:
                    logger.warning(f"Skipping {symbol} due to data collection error")

            except Exception as e:
                logger.error(f"Unexpected error processing {symbol}: {str(e)}")
                continue

        if not all_metrics:
            logger.error("No successful data collection for any symbol")
            return pd.DataFrame()

        df = pd.DataFrame(all_metrics)
        logger.info(f"Successfully collected data for {len(df)} symbols")

        return df

    def save_to_csv(self, data: pd.DataFrame, filename: Optional[str] = None, output_dir: Optional[str] = None) -> str:
        """
        Save DataFrame to CSV file in organized directory structure.

        Args:
            data: DataFrame to save
            filename: Optional custom filename
            output_dir: Optional output directory (defaults to organized structure)

        Returns:
            str: Full path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"stock_metrics_{timestamp}.csv"

        # Use organized structure if no specific output_dir is provided
        if output_dir is None:
            from project_organizer import ProjectOrganizer

            organizer = ProjectOrganizer()
            organizer.create_directory_structure()
            output_path = organizer.data_dir
        else:
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)

        filepath = output_path / filename
        data.to_csv(filepath, index=False)

        return str(filepath)

    def get_regulated_market_symbols(self) -> List[str]:
        """Get the list of regulated market symbols."""
        return self.regulated_market.copy()

    def get_over_the_counter_symbols(self) -> List[str]:
        """Get the list of over-the-counter market symbols."""
        return self.over_the_counter_market.copy()

    def get_all_symbols(self) -> List[str]:
        """Get combined list of all available symbols."""
        return self.regulated_market + self.over_the_counter_market

    def set_symbols(self, symbols_list: List[str]) -> None:
        """
        Set the symbols to analyze.

        Args:
            symbols_list: List of stock symbols to analyze
        """
        self.symbols = symbols_list
        logger.info(f"Updated symbols list with {len(self.symbols)} symbols")

    def analyze_market(self, market_type: str = "regulated") -> pd.DataFrame:
        """
        Analyze a specific market.

        Args:
            market_type: "regulated", "otc", or "all"

        Returns:
            DataFrame with analysis results
        """
        if market_type.lower() == "regulated":
            self.symbols = self.regulated_market
        elif market_type.lower() in ["otc", "over_the_counter"]:
            self.symbols = self.over_the_counter_market
        elif market_type.lower() == "all":
            self.symbols = self.get_all_symbols()
        else:
            raise ValueError("market_type must be 'regulated', 'otc', or 'all'")

        logger.info(f"Analyzing {market_type} market with {len(self.symbols)} symbols")
        return self.collect_all_metrics()


def main():
    """Main execution function."""
    logger.info("Starting OpenBB Stock Metrics Collection...")

    # Initialize collector (defaults to regulated market)
    collector = StockMetricsCollector()

    # Example 1: Analyze regulated market (default)
    logger.info(f"Analyzing regulated market with {len(collector.regulated_market)} stocks...")
    df_regulated = collector.collect_all_metrics()

    if not df_regulated.empty:
        filepath_regulated = collector.save_to_csv(
            df_regulated, f"regulated_market_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        logger.info(f"Regulated market data saved to: {filepath_regulated}")

    # Example 2: Analyze over-the-counter market
    logger.info(f"\nAnalyzing over-the-counter market with {len(collector.over_the_counter_market)} stocks...")
    df_otc = collector.analyze_market("otc")

    if not df_otc.empty:
        filepath_otc = collector.save_to_csv(df_otc, f"otc_market_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        logger.info(f"OTC market data saved to: {filepath_otc}")

    # Example 3: Show usage patterns without collecting data
    logger.info("\nCustom stock analysis example:")
    logger.info("To analyze custom stocks, use: StockMetricsCollector(['YOUR', 'STOCKS', 'HERE'])")

    # Display summary of all available markets
    logger.info("\n" + "=" * 60)
    logger.info("AVAILABLE STOCK MARKETS:")
    logger.info("=" * 60)
    logger.info(f"Regulated Market: {len(collector.regulated_market)} stocks")
    logger.info(f"Over-the-Counter Market: {len(collector.over_the_counter_market)} stocks")
    logger.info(f"Total Available: {len(collector.get_all_symbols())} stocks")

    # Show sample of the most recent data
    if not df_regulated.empty:
        print("\nSample of regulated market data:")
        print(df_regulated[["Symbol", "Company_Name", "price", "Market_Cap", "PE_Ratio", "source"]].head())

    logger.info("\n" + "=" * 60)
    logger.info("USAGE EXAMPLES:")
    logger.info("=" * 60)
    logger.info("# Analyze specific market:")
    logger.info("collector = StockMetricsCollector()")
    logger.info("df = collector.analyze_market('regulated')  # or 'otc' or 'all'")
    logger.info("")
    logger.info("# Analyze custom stocks:")
    logger.info("custom_symbols = ['YOUR', 'STOCKS', 'HERE']")
    logger.info("collector = StockMetricsCollector(custom_symbols)")
    logger.info("df = collector.collect_all_metrics()")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
