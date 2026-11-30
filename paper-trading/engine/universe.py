"""The stocks and sector ETFs the agents scan: large, liquid US names across all 11 sectors."""
SECTOR_ETFS = {"XLK": "Technology", "XLF": "Financials", "XLV": "Health Care", "XLY": "Cons. Discretionary",
               "XLP": "Cons. Staples", "XLE": "Energy", "XLI": "Industrials", "XLB": "Materials",
               "XLU": "Utilities", "XLRE": "Real Estate", "XLC": "Communication"}
STOCKS = {
    "Technology": "AAPL MSFT NVDA AVGO ORCL CRM AMD ADBE CSCO ACN IBM QCOM TXN INTU AMAT MU LRCX KLAC ANET PANW CRWD NOW PLTR".split(),
    "Financials": "JPM BAC WFC GS MS C SCHW BLK AXP V MA PGR CB SPGI COF".split(),
    "Health Care": "LLY UNH JNJ ABBV MRK TMO ABT ISRG DHR AMGN PFE BSX VRTX GILD SYK".split(),
    "Cons. Discretionary": "AMZN TSLA HD MCD LOW BKNG TJX NKE SBUX CMG ORLY ABNB".split(),
    "Cons. Staples": "WMT COST PG KO PEP PM MO MDLZ CL".split(),
    "Energy": "XOM CVX COP EOG SLB MPC PSX OXY".split(),
    "Industrials": "GE CAT RTX HON UNP BA DE LMT ETN UBER GEV PH".split(),
    "Materials": "LIN SHW APD ECL FCX NEM".split(),
    "Utilities": "NEE SO DUK CEG VST".split(),
    "Real Estate": "PLD AMT EQIX WELL SPG".split(),
    "Communication": "GOOGL META NFLX DIS TMUS T VZ".split(),
}
SECTOR_OF = {s: sec for sec, v in STOCKS.items() for s in v}
