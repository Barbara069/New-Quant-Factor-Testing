# Authoritative user-supplied inventory, read 2026-11-30.
INVENTORY = [
  {
    "acronym": "TrendFactor",
    "family": "technical",
    "data_source": "Price",
    "description": "Trend Factor",
    "definition": "See paper section 2.1 and 2.2"
  },
  {
    "acronym": "STreversal",
    "family": "technical",
    "data_source": "Price",
    "description": "Short term reversal",
    "definition": "Stock return (ret) over the previous month."
  },
  {
    "acronym": "ChTax",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in Taxes",
    "definition": "4-quarter change in quarterly total taxes (txtq), scaled by lagged total assets (at)."
  },
  {
    "acronym": "IndRetBig",
    "family": "technical",
    "data_source": "Price",
    "description": "Industry return of big firms",
    "definition": "Average monthly return (ret) of the 30% largest companies by market value of equity in the same Fama-French 48 industry. Exclude the largest 30% of companies for IndRetBig (not to compute the anomaly!)"
  },
  {
    "acronym": "EarningsStreak",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Earnings surprise streak",
    "definition": "Use fpi == 6 and only the last statpers for each anndats_act.  Define surp = (actual - meanest)/price.  Define a firm-anndats as a streak if surp has the same sign as the most recent surp observation.  Keep only streaks.  Then define signal = surp."
  },
  {
    "acronym": "AnnouncementReturn",
    "family": "technical",
    "data_source": "Price",
    "description": "Earnings announcement return",
    "definition": "Get announcement date for quarterly earnings from IBES (fpi = 6). AnnouncementReturn is the sum of (ret - mktrf + rf) from one day before an earnings announcement to 2 days after the announcement."
  },
  {
    "acronym": "MS",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Mohanram G-score",
    "definition": "See code for details.  MS is only evaluated for low BM firms and comes from combining three signals related to profitability and cash flow, two signals related to income volatility, and three signals related to investment."
  },
  {
    "acronym": "EarnSupBig",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Earnings surprise of big firms",
    "definition": "Average monthly value of EarningsSurprise (defined above) of the 30% largest companies by market value of equity in the same Fama-French 48 industry. Exclude the largest 30% of companies for EarnSupBig (not to compute the anomaly)"
  },
  {
    "acronym": "ShareVol",
    "family": "technical",
    "data_source": "Trading",
    "description": "Share Volume",
    "definition": "Let tempvol = sum of monthly share trading volume (vol) over the previous three months, scaled by 3 times common shares outstanding (shrout).  Let ShareVol = 1 if tempvol > 10%, and ShareVol = 0 if tempvol < 5%."
  },
  {
    "acronym": "dNoa",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "change in net operating assets",
    "definition": "12-month growth in Net Operating Assets scaled by lagged total assets (at). Net Operating assets are operating assets minus operating liabilities. Operating assets are total assets (at) minus cash- and short-term investments (che), operating liabilities are total assets minus long-term debt (dltt), minority interest (mib), deferred charges (dlc), book equity (ceq) and preferred stock (pstk), all items (except at and ceq) replaced with 0 if missing."
  },
  {
    "acronym": "DelCOA",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in current operating assets",
    "definition": "Difference in current operating assets (total current assets (act) minus cash and short-term investments (che)) between years t-1 and t, scaled by average total assets (at) in years t-1 and t."
  },
  {
    "acronym": "CompositeDebtIssuance",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Composite debt issuance",
    "definition": "Log of long-term debt (dltt) plus debt in current liabilties (dlc) minus log of the same variable 5 years ago."
  },
  {
    "acronym": "AssetGrowth",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Asset growth",
    "definition": "Annual growth rate of total assets (at)"
  },
  {
    "acronym": "NOA",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Net Operating Assets",
    "definition": "Difference between operating assets and operating liabilities, scaled by lagged total assets. Operating assets are total assets (at) minus cash- and short-term investments (che), operating liabilities are total assets minus long-term debt (dltt), minority interest (mib), deferred charges (dc) and book equity (ceq)."
  },
  {
    "acronym": "AbnormalAccruals",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Abnormal Accruals",
    "definition": "Define Accruals as net income (ib) minus operating cash flow (oancf), divided by average total assets (at) for years t-1 and t. If oancf is missing, replace operating cash flow with funds from operations (fopt) minus the annual change in total current assets (act) plus the annual change in cash and short-term investments (che) plus the annual change in current liabilities (lct) minus the annual change in debt in current liabilities (dlc). For each year t and 2-digit sic code, regress Accruals on: the inverse of average total assets for year t-1, the change in revenue (sale) from year t-1 to t "
  },
  {
    "acronym": "ResidualMomentum",
    "family": "technical",
    "data_source": "Price",
    "description": "Momentum based on FF3 residuals",
    "definition": "Run a rolling regression over 36 months of excess return (retrf) on excess market return (mktrf), size and value factors (smb, hml) and compute idiosyncratic returns as the one-month lagged residual. ResidualMomentum is the rolling mean of the residual divided by the rolling standard deviation of the residual, both computed over the past 11 months."
  },
  {
    "acronym": "DelFINL",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in financial liabilities",
    "definition": "Difference in financial liabilities (sum of long-term debt (dltt), current liabilitites (dlc) and preferred stock (pstk)) between years t-1 and t, scaled by average total assets (at) in years t-1 and t."
  },
  {
    "acronym": "PriceDelaySlope",
    "family": "technical",
    "data_source": "Price",
    "description": "Price delay coeff",
    "definition": "Each July regress daily stock return (ret) on market return (mktrf) in $t, t-1, \\ldots, t-4$ with observations over the previous year. Define PriceDelaySlope as the ratio of ]1*beta on mktrf$_t-1$ + 2*beta on mktrf$_t-2$ + 3*beta on mktrf$_t-3$ + 4*beta on mktrf$_t-4$], and [beta on mktrf$_t$ + beta on mktrf$_t-1$ + beta on mktrf$_t-2$ + beta on mktrf$_t-3$ + beta on mktrf$_t-4$]."
  },
  {
    "acronym": "PriceDelayTstat",
    "family": "technical",
    "data_source": "Price",
    "description": "Price delay SE adjusted",
    "definition": "Each July regress daily stock return (ret) on market return (mktrf) in $t, t-1, \\ldots, t-4$ using observations from July 1 of the previous year to June 30 of the current year.  Trim the highest and lowest 1% of estimated coefficients, standard errors, and t-stats. Define PriceDelayTstat as the ratio of [1*tstat on mktrf$_t-1$ + 2*tstat on mktrf$_t-2$ + 3*tstat on mktrf$_t-3$ + 4*tstat on mktrf$_t-4$], and [tstat on mktrf$_t$ + tstat on mktrf$_t-1$ + tstat on mktrf$_t-2$ + tstat on mktrf$_t-3$ + tstat on mktrf$_t-4$].   Finally winsor the extreme 10 and 90 percentiles each month."
  },
  {
    "acronym": "FirmAgeMom",
    "family": "technical",
    "data_source": "Price",
    "description": "Firm Age - Momentum",
    "definition": "6 month return, restricted to the bottom quintile of the cross-sectional firm age distribution. Exclude if price less than 5 or firm younger than 12 months."
  },
  {
    "acronym": "InvestPPEInv",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "change in ppe and inv/assets",
    "definition": "One-year change in property, plants and equipment (ppegt) plus one year change in inventory (invt), scaled by one-year lagged assets (at)."
  },
  {
    "acronym": "BetaFP",
    "family": "technical",
    "data_source": "Price",
    "description": "Frazzini-Pedersen Beta",
    "definition": "Using daily data, call tempRi the sum of today's return and the past 2 days, call tempRm the sum of today's mkt return and the past 2 days mkt return.  Regress return on tempRi and tempRm using past 5 years of data, with a minimum of 3 years.  BetaFP is the square root of the r square from this regression times the ratio of the idiosyncratic stock vol and the market vol."
  },
  {
    "acronym": "ShareIss1Y",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Share issuance (1 year)",
    "definition": "Growth in number of shares between t-18 and t-6. Number of shares is calculated as shrout/cfacshr to adjust for splits."
  },
  {
    "acronym": "NetDebtFinance",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Net debt financing",
    "definition": "Long-term debt issuance (dltis) minus long-term debt reduction (dltr) minus current debt changes (dlcch), scaled by average total assets (at) in years t-1 and t. Replace missing values of dlcch with 0. Exclude if ratio is greater than 1."
  },
  {
    "acronym": "InvGrowth",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Inventory Growth",
    "definition": "Defate invt growth using gnp deflator.  Signal is deflated invt growth rate from fiscal year t to fiscal year t-1.  Drop if 1 digit sic code is 4 or 6, or if at or ppent <= 0"
  },
  {
    "acronym": "EntMult",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Enterprise Multiple",
    "definition": "Market value of equity + long-term debt (dltt) + debt in current liabilities (dlc) + deferred charges (dc) - cash and short-term investments (che) , divided by operating income (oibdp). Exclude if missing book equity or negative operating income."
  },
  {
    "acronym": "roaq",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Return on assets (qtrly)",
    "definition": "Quarterly net income (ibq) divided by lagged total assets (atq)."
  },
  {
    "acronym": "MomSeason11YrPlus",
    "family": "technical",
    "data_source": "Price",
    "description": "Return seasonality years 11 to 15",
    "definition": "Average return in the same month over the preceding 11-15 years."
  },
  {
    "acronym": "TotalAccruals",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Total accruals",
    "definition": "Before 1988: Change in net working capital ((act - che) - (lct - dlc)) plus change in net noncurrent assets ( (at - act - ivao) - (lt - dlc - dltt)) plus change in net financial assets ( (ivst + ivao - (dltt + dlc + pstk)). Starting in 1988: net income (ni) minus total, operating and investment cashflows (oancf, ivncf, fincf) plus stock sales minus repurchases and dividends (sstk, prstkc, dv)). Scaled by lagged total assets (at). Replace missings in ivao, ivst, dltt, dlc, pstk sstk, prstkc, dv with 0."
  },
  {
    "acronym": "DivYieldST",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Predicted div yield next month",
    "definition": "Using CRSP distributions, keep only distcd beginning in 12 and if the third digit of distcd is 3, 4, or 5.  Also keep only if stock paid a dividend in the last 12 months.  Define Ediv1 = div 2 months ago if distcd's 3rd digit is 0, 1, or 3.  Define Ediv1 = div 5 months ago if the distcd 3rd digit is 4.  Define Ediv = div 11 months ago if the distcd 3rd digit is 5.  Define Edy1 as Ediv1/abs(prc).  Finally, discretize Edy1 to smooth around the huge mass at 0 as follows: DivYieldST = 0 if Edy1 = 0, 1 if Edy is between 0 and 0.005, 2 if Edy1 is between 0.005 and 0.010, and 3 if Edy > 0.010."
  },
  {
    "acronym": "DelEqu",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in equity to assets",
    "definition": "Difference in book equity (ceq) between years t-1 and t, scaled by average total assets (at) in years t-1 and t."
  },
  {
    "acronym": "MomSeason06YrPlus",
    "family": "technical",
    "data_source": "Price",
    "description": "Return seasonality years 6 to 10",
    "definition": "Average return in the same month over the preceding 6-10 years."
  },
  {
    "acronym": "DelNetFin",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in net financial assets",
    "definition": "Compute the sum of short-term investments (ivst) and investments and advances (ivao) minus the sum of long-term debt (dltt), debt in current liabilities (dlc) and preferred stock capital. Divide the difference between the current and one-year lagged sum by total assets (at) averaged over the current and previous fiscal years."
  },
  {
    "acronym": "RDS",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Real dirty surplus",
    "definition": "Define Dirty Surplus as annual change in marketable securities adjustment msa plus annual change in retained earnings adjustment (recta) + .65 times the annual change in min(Unrecognized prior service cost (pcupsu) - Pension additional minimum liability (paddml),0). Real dirty surplus is the annual change in book equity (ceq) minus dirty surplus minus (net income (ni) minus dividends preferred (dvp)) + dividends (divamt) - end-of-fiscal-year-stock-price (prcc\\_f)*annual change in common shares outstanding (csho)."
  },
  {
    "acronym": "MomVol",
    "family": "technical",
    "data_source": "Price",
    "description": "Momentum in high volume stocks",
    "definition": "Define momentum as Mom6m, and volume as the rolling average of the past 6 months of monthly turnover (minimum 5 months).  Independent sort stocks into 10 momentum ports and 3 volume ports. Keep if volume is in the top port, and assign signal = momentum port.  Drop if less than 2 years on CRSP."
  },
  {
    "acronym": "BMdec",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Book to market using December ME",
    "definition": "BM using most recent December value of market equity."
  },
  {
    "acronym": "XFIN",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Net external financing",
    "definition": "Sale of common stock (sstk) minus dividends (dv) minus purchase of common stock (prstkc) plus long-term debt issuance (dltis) minus long-term debt reductions (dltr). Scaled by total assets (at)."
  },
  {
    "acronym": "AM",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Total assets to market",
    "definition": "Total assets (at) divided by market value of equity."
  },
  {
    "acronym": "MomOffSeason",
    "family": "technical",
    "data_source": "Price",
    "description": "Off season long-term reversal",
    "definition": "Average return in other months over the preceding 2-5 years."
  },
  {
    "acronym": "PS",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Piotroski F-score",
    "definition": "Sum of nine indicator variables which are: 1 if net income (ib) greater 0; 1 if net cash flow (oancf) greater 0; 1 if return on assets (ib/at) increased relative to previous year; 1 if net cash flow greater net income; 1 if long-term debt to assets (dltt/at) declined over the previous year;  if current assets to current liabilities (act/lct) increased over the previous year; 1 if ebit/sale (ebit = ib + txt + xint) increased over the previous year; 1 if revenue to assets increased over the previous year; 1 if shrout $\\leq$ shrout last year. Include highest quintile of book-to-market only.  Excl"
  },
  {
    "acronym": "retConglomerate",
    "family": "technical",
    "data_source": "Price",
    "description": "Conglomerate return",
    "definition": "Identify conglomerate firms as those with multiple OPSEG or BUSSEG entries in the Compustat segment data (and require that at least 80% of firm's total assets are covered by segment data). Compute monthly stock return at the 2-digit SIC level for stand-alone (non-conglomerate) firms only, and match those returns to conglomerates' segments. Compute weighted conglomerate return as the industry return of stand-alone companies, weighted with a conglomerate's total sales in each industry."
  },
  {
    "acronym": "AccrualsBM",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Book-to-market and accruals",
    "definition": "Binary variable equal to 1 if stock is in the highest Accrual quintile and the lowest BM quintile, and equal to 0 if stock is in the lowest Accrual quintile and the highest BM quintile. Exclude if book equity (ceq) is negative."
  },
  {
    "acronym": "ChEQ",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Growth in book equity",
    "definition": "Ratio of book equity (ceq) to book equity in the previous year. Include only if book equity is positive this year and last year."
  },
  {
    "acronym": "MomSeason",
    "family": "technical",
    "data_source": "Price",
    "description": "Return seasonality years 2 to 5",
    "definition": "Average return in the same month over the preceding 2-5 years."
  },
  {
    "acronym": "BookLeverage",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Book leverage (annual)",
    "definition": "Total assets (at) divided by book value of equity plus deferred taxes (txditc) and preferred stock. Equity is shareholder equity (seq) if available, or book equity (ceq) plus preferred stock (pstk, if missing pstkrv, if missing pstkl), or total assets minus total liabilities (lt)."
  },
  {
    "acronym": "ChNNCOA",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in Net Noncurrent Op Assets",
    "definition": "Twelve-month change in noncurrent operating assets. Noncurrent operating assets is ( (at - act - ivao) - (lt - dlc - dltt) )/at."
  },
  {
    "acronym": "ChAssetTurnover",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in Asset Turnover",
    "definition": "Annual change in AssetTurnover (defined above). Exclude if price less than 5."
  },
  {
    "acronym": "grcapx",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in capex (two years)",
    "definition": "Growth rate of capital expenditures (capx) relative to two years ago.   If capx is missing, replace with annual change in property, plant and equipment (ppent)."
  },
  {
    "acronym": "IntanCFP",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Intangible return using CFtoP",
    "definition": "In each month, run a cross-sectional regression of a firm's five-year stock return on the 5 year lagged  CFP = (net income (ni) plus depreciation (dp))/market value of equity and a constructed regressor that is the change in CFP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanCFP."
  },
  {
    "acronym": "Frontier",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Efficient frontier index",
    "definition": "Frontier is the residual of a regression of log(BM) on log(book equity (ceq)), long-term debt (dltt) to assets (at), capital expenditures (capx) to revenue (sale), R&D expense (xrd) to revenue, advertising expense (xad) to revenue, property plant and equipment (ppent) to assets, EBIT (ebitda) to assets, and dummies for Fama-French's 48 industry definitions. Regression is updated each month with a rolling window of 60 months."
  },
  {
    "acronym": "Accruals",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Accruals",
    "definition": "Annual change in current total assets (act) minus annual change in cash and short-term investements (che) minus annual change in current liabilities (lct) minus annual change in debt in current liabilities (dlc) minus change in income taxes (txp). All divided by average total assets (at) over this year and last year. Exclude if abs(prc) < 5."
  },
  {
    "acronym": "grcapx3y",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in capex (three years)",
    "definition": "Capital expenditures (capx) divided by the sum of capital expenditures from year - 1, year -2, and year -3.   If capx is missing, replace with annual change in property, plant and equipment (ppent)."
  },
  {
    "acronym": "IndMom",
    "family": "technical",
    "data_source": "Price",
    "description": "Industry Momentum",
    "definition": "Weighted average of firm-level 6 month buy-and-hold return. Average is taken over two digit industries each month and weights are based on market value of equity."
  },
  {
    "acronym": "IntanEP",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Intangible return using EP",
    "definition": "In each month, run a cross-sectional regression of a firm's five-year stock return on the 5 year lagged  EP = net income (ni)/market value of equity and a constructed regressor that is the change in EP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanEP."
  },
  {
    "acronym": "MomOffSeason06YrPlus",
    "family": "technical",
    "data_source": "Price",
    "description": "Off season reversal years 6 to 10",
    "definition": "Average return in other months over the preceding 6-10 years."
  },
  {
    "acronym": "ChNWC",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in Net Working Capital",
    "definition": "Twelve-month change in net working capital. Net working capital is ( (act - che) - (lct - dlc) )/at"
  },
  {
    "acronym": "MomSeason16YrPlus",
    "family": "technical",
    "data_source": "Price",
    "description": "Return seasonality years 16 to 20",
    "definition": "Average return in the same month over the preceding 16-20 years."
  },
  {
    "acronym": "ConvDebt",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Convertible debt indicator",
    "definition": "Binary variable equal to 1 if deferred charges (dc) greater than 0 or common shares reserved for convertible debt (cshrc) greater than 0."
  },
  {
    "acronym": "RoE",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "net income / book equity",
    "definition": "Net income (ni) over book value of equity (ceq). Exclude if price less than 5."
  },
  {
    "acronym": "DelCOL",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in current operating liabilities",
    "definition": "Difference in current operating liabilities (total current liabilities (lct) minus debt in current liabilities (dlc)) between years t-1 and t, scaled by average total assets (at) in years t-1 and t."
  },
  {
    "acronym": "zerotrade12M",
    "family": "technical",
    "data_source": "Trading",
    "description": "Days with zero trades",
    "definition": "In each month, count the number of days with no trades. Define zerotrade as the number of days without trades plus (the sum of monthly turnover (vol/shrout) divided by 48*10$^5$), multiplied by 21/number of trading days per month. Take 12-month average."
  },
  {
    "acronym": "CompEquIss",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Composite equity issuance",
    "definition": "5 year growth rate of market value of equity minus 5 year stock return."
  },
  {
    "acronym": "ShareIss5Y",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Share issuance (5 year)",
    "definition": "5-year growth in number of shares. Number of shares is calculated as shrout/cfacshr to adjust for splits."
  },
  {
    "acronym": "EquityDuration",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Equity Duration",
    "definition": "see code"
  },
  {
    "acronym": "ReturnSkew3F",
    "family": "technical",
    "data_source": "Price",
    "description": "Idiosyncratic skewness (3F model)",
    "definition": "Skewness of idiosyncratic returns computed as residuals from regression of daily excess returns (ret - rf) on Fama-French factors (mktrf, smb, hml) over the previous month. We require at least 15 non-missing observations."
  },
  {
    "acronym": "Mom6mJunk",
    "family": "technical",
    "data_source": "Price",
    "description": "Junk Stock Momentum",
    "definition": "Mom6m. Include only stocks with a credit rating (splticrm) of BBB or lower. Drop if missing credit rating or non-standard credit rating."
  },
  {
    "acronym": "MomRev",
    "family": "technical",
    "data_source": "Price",
    "description": "Momentum and LT Reversal",
    "definition": "Binary variable equal to 1 if firm is in the highest Mom6m quintile and the lowest Mom36m quintile, and equal to 0 if firm is in the lowest Mom6m quintile and the highest Mom36m quintile. Exclude if price less than 5."
  },
  {
    "acronym": "IntanSP",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Intangible return using Sale2P",
    "definition": "In each month, run a cross-sectional regression of a firm's five-year stock return on 5 year lagged SP (defined above) and a constructed regressor that is the change in SP from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanSP."
  },
  {
    "acronym": "BPEBM",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Leverage component of BM",
    "definition": "BP - EBM, where BP = (ceq + tstkp - dvpa)/(shrout*abs(prc)), and EBM is defined above. Exclude if price less than 5."
  },
  {
    "acronym": "zerotrade6M",
    "family": "technical",
    "data_source": "Trading",
    "description": "Days with zero trades",
    "definition": "In each month, count the number of days with no trades. Define zerotrade as the number of days without trades plus (the sum of monthly turnover (vol/shrout) divided by 48*10$^5$), multiplied by 21/number of trading days per month. Zerotrade is the 6-month average of that variable."
  },
  {
    "acronym": "ReturnSkew",
    "family": "technical",
    "data_source": "Price",
    "description": "Return skewness",
    "definition": "Skewness of daily returns (ret) over previous month."
  },
  {
    "acronym": "VolMkt",
    "family": "technical",
    "data_source": "Trading",
    "description": "Volume to market equity",
    "definition": "Average monthly dollar trading volume (vol*abs(prc)) over the previous 12 months, scaled by market value of equity. Exclude if price less than 5."
  },
  {
    "acronym": "IntanBM",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Intangible return using BM",
    "definition": "In each month, run a cross-sectional regression of a firm's five-year stock return on 5 year lagged BM (defined above) and a constructed regressor that is the change in BM from 5 years ago to today plus the five-year stock return. The residual from that regression is IntanBM."
  },
  {
    "acronym": "Leverage",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Market leverage",
    "definition": "Total liabilities (lt) divided by market value of equity."
  },
  {
    "acronym": "PayoutYield",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Payout Yield",
    "definition": "Sum of dividends (dvc), purchase of common and preferred stock (prstkc) and max(preferred stock redemption value (pstkrv), 0) over market value of equity lagged 6 months.  Exclude if PayoutYield $\\leq$ 0, financial firm based on SIC code, ceq <= 0, or less than 2 years in CRSP"
  },
  {
    "acronym": "betaVIX",
    "family": "technical",
    "data_source": "Price",
    "description": "Systematic volatility",
    "definition": "Coefficient on daily change in the VIX of a 1-month rolling window regression of daily stock excess returns on market return and the daily change in the CBOE S&P 100 volatility index (downloaded from FRED). Require at least 15 non-missing observations."
  },
  {
    "acronym": "Tax",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Taxable income to income",
    "definition": "Ratio of Taxes paid and tax share of net income. Numerator is defined as the sum of foreign (txfo) and federal (txfed) income taxes. If either one is missing, numerator is defined as total taxes (txt) minus deferred taxes (txdi). Denominator is the product of the prevailing tax rate and net income (ib). Tax rate is .48 before 1979, .46 from 1979 to 1986, .4 in 1987, .34 between 1988 and 1992 and .35 from 1993 onwards. If net income is negative, and the numerator is positive, tax is defined as 1. Exclude if price less than 5."
  },
  {
    "acronym": "NetEquityFinance",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Net equity financing",
    "definition": "Sale of common stock (sstk) minus  purchase of common stock (prstkc), scaled by average total assets (at) from years t and t-1. Exclude if absolute value of ratio is greater than 1."
  },
  {
    "acronym": "std_turn",
    "family": "technical",
    "data_source": "Trading",
    "description": "Share turnover volatility",
    "definition": "Standard deviation of turnover (vol/shrout) over the past 36 months."
  },
  {
    "acronym": "CashProd",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Cash Productivity",
    "definition": "Calculate market value of equity (mve_c) as absolute price (prc) times number of shares outstanding (shrout). Cash productivity is equal to the difference between mve_c and total assets (at) divided by cash and short-term investments (che)."
  },
  {
    "acronym": "DelDRC",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Deferred Revenue",
    "definition": "Annual change in deferred revenue (drc) scaled by average total assets (at) in t-1 and t. Exclude if negative book equity (ceq), deferred revenue equal to 0 in both years, revenue less than 5m, or SIC code between 6000 and 6999."
  },
  {
    "acronym": "VolSD",
    "family": "technical",
    "data_source": "Trading",
    "description": "Volume Variance",
    "definition": "Rolling standard deviation of monthly trading volume (vol) over the past 36 months (require at least 24 observations). Include only NYSE stocks."
  },
  {
    "acronym": "SurpriseRD",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Unexpected R&D increase",
    "definition": "Binary variable equal to 1 if: R&D (xrd) scaled by revenue (revt) is positive, R&D scaled by total assets (at) is positive, annual R&D growth is greater than 5%, annual growth in R&D over total assets is greater than 5%. SurpriseRD is 0 otherwise."
  },
  {
    "acronym": "GrAdExp",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Growth in advertising expenses",
    "definition": "Log of advertising expense (xad) minus log of advertising expense last year. Exclude if price less than 5, xad less than .1 or stock in the lowest decile of market value of equity."
  },
  {
    "acronym": "zerotrade1M",
    "family": "technical",
    "data_source": "Trading",
    "description": "Days with zero trades",
    "definition": "In each month, count the number of days with no trades. Define zerotrade as the number of days without trades plus (the sum of monthly turnover (vol/shrout) divided by 48*10$^5$), multiplied by 21/number of trading days per month. Take 1-month average."
  },
  {
    "acronym": "PriceDelayRsq",
    "family": "technical",
    "data_source": "Price",
    "description": "Price delay r square",
    "definition": "Each July regress stock return on day $t$ on market return in $t, t-1, \\ldots, t-4$ using observations from July 1 of the previous year to June 30 of the current year.  Then regress again with no market return lags.  PriceDelay Rsq = 1 - [Rsq from second regression]/[Rsq from first regression]"
  },
  {
    "acronym": "DelLTI",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in long-term investment",
    "definition": "Difference in investment and advances (ivao) between years t-1 and t, scaled by average total assets (at) in years t-1 and t."
  },
  {
    "acronym": "OPLeverage",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Operating leverage",
    "definition": "Sum of administrative expenses (xsga) and cost of goods sold (cogs), scaled by total assets (at).  Use xsga = 0 if xsga is missing."
  },
  {
    "acronym": "CF",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Cash flow to market",
    "definition": "Net income (ib) plus depreciation (dp) divided by market equity. Exclude NASDAQ stocks."
  },
  {
    "acronym": "tang",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Tangibility",
    "definition": "Cash and short-term investments (che) plus .715*receivables (rect) + .547*inventory (invt) + .535* property, plant and equipment (ppent), scaled by total assets (at). Only defined for manufacturing firms (SIC $\\geq$ 2000 and SIC <4000). Exclude the lowest tercile of manufacturing firms by total assets."
  },
  {
    "acronym": "OScore",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "O Score",
    "definition": "OScore = -1.32 - .407*log(at/GNP deflator) + 6.03*(lt/at) - 1.43*( (act - lct)/at) + .076*(lct/act) - 1.72*I(lt > at) - 2.37*(ib/at) - 1.83*(fopt/lt) + .285*(ib + ib$_{t-12}$ + ib$_{t-24}$ < 0) -  .521*( (ib - ib$_{t-12}$)/(abs(ib) + .abs(ib$_{t-12}$)) ). fopt = oancf if fopt is missing.  Exclude Exclude if SIC code between 3999 and 4999, or greater than 5999. Exclude if price less than 5.  Then exclude if OScore is in bottom quintile of OScore (original paper shows non-monotonic returns, as does our replication)"
  },
  {
    "acronym": "MomOffSeason16YrPlus",
    "family": "technical",
    "data_source": "Price",
    "description": "Off season reversal years 16 to 20",
    "definition": "Average return in other months over the preceding 16-20 years."
  },
  {
    "acronym": "LRreversal",
    "family": "technical",
    "data_source": "Price",
    "description": "Long-run reversal",
    "definition": "Stock return between months t-36 and t-13."
  },
  {
    "acronym": "PctAcc",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Percent Operating Accruals",
    "definition": "Income before extraordinary items (ib) minus net cash flow (oancf) divided by absolute value of ib. If oancf is missing, PctAcc is defined as ( (act - act$_{t-12}$) - (che - che$_{t-12}$) - (  (lct - lct$_{t-12}$) - (dlc - dlc$_{t-12}$) - (txp - txp$_{t-12}$) - dp ) )/abs(ib). In either case, if ib is equal to 0, divide by .01 instead. Exclude if price less than 5."
  },
  {
    "acronym": "PctTotAcc",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Percent Total Accruals",
    "definition": "Net income (ni) minus (purchase of common and preferred stock (prstkcc) minus sale of common and preferred stock (sstk) plus dividends (dvt), cash flow from operations (oancf), from financing (fincf) and investment (ivncf)). Scaled by absolute value of net income."
  },
  {
    "acronym": "CBOperProf",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Cash-based operating profitability",
    "definition": "Revenue (revt) minus cost (cogs) - (administrative expenses (xsga) - R&D expenses (xrd))  minus annual change in receivables (rect), annual change in investment (invt) and annual change in prepaid expenses, plus annual change in current deferred revenue (drc), long-term deferred revenue (drlt), accounts payable (ap) and accrued expenses (xacc), all divided by total assets (at) in year t. Replace all variables in the numerator with 0 if they are missing. Exclude if share code is greater 11, market value of equity, BM or total assets are missing, or if SIC code between 6000 and 6999."
  },
  {
    "acronym": "IdioVol3F",
    "family": "technical",
    "data_source": "Price",
    "description": "Idiosyncratic risk (3 factor)",
    "definition": "Standard deviation of residuals from Fama-French three factor regressions using the past month of daily data.  Value weighted"
  },
  {
    "acronym": "Size",
    "family": "technical",
    "data_source": "Price",
    "description": "Size",
    "definition": "Log of monthly market value of equity (abs(prc)*shrout))."
  },
  {
    "acronym": "EBM",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Enterprise component of BM",
    "definition": "(ceq + che - dltt - dlc - dc - dvpa+ tstkp ) / (mve\\_c + che - dltt - dlc - dc - dvpa+ tstkp). Exclude if price less than 5."
  },
  {
    "acronym": "ChInvIA",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in capital inv (ind adj)",
    "definition": "Growth in capital expenditure (capx) minus average growth in capital expenditure in the same industry (two-digit SIC). If capx is missing, capital expenditure is defined as the annual change in property, plant and equipment (ppent). Capital expenditure growth is defined as the percentage growth of capx today relative to the average capx over the previous two years (.5*(capx$_{t-1}$ + capx$_{t-2}$), or as percentage growth relative to the previous year only if t-2 is missing."
  },
  {
    "acronym": "Price",
    "family": "technical",
    "data_source": "Price",
    "description": "Price",
    "definition": "Log of absolute value of price (prc)."
  },
  {
    "acronym": "DolVol",
    "family": "technical",
    "data_source": "Trading",
    "description": "Past trading volume",
    "definition": "Log of two-month lagged trading volume (vol) times two-month lagged price (prc)."
  },
  {
    "acronym": "Investment",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Investment to revenue",
    "definition": "Ratio of capital investment (capx) to revenue (revt) divided by the firm-specific 36-month rolling mean of that ratio. Exclude if revenue less than \\$10m."
  },
  {
    "acronym": "RealizedVol",
    "family": "technical",
    "data_source": "Price",
    "description": "Realized (Total) Volatility",
    "definition": "Standard deviation of residuals from CAPM regressions using the past month of daily data.  Value weighted"
  },
  {
    "acronym": "OrgCap",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Organizational capital",
    "definition": "Defined recursively. Set xsga to 0 if missing.  Initialize with OrgCap = 4*general expenses (xsga) in the first year, and calculate as .85*OrgCap previous year + xsga/gnpdeflator current year thereafter. Scale by total assets (at).  Keep only december year ends, and non-financials, and non-missing sic code.  Then winsoriz at the 1% level and standardized by subtracting the same month within-industry mean (Fama French 17 industries) and dividing by the same month within industry standard deviation of OrgCap."
  },
  {
    "acronym": "MaxRet",
    "family": "technical",
    "data_source": "Price",
    "description": "Maximum return over month",
    "definition": "Maximum of daily returns (ret) over the previous month"
  },
  {
    "acronym": "NetPayoutYield",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Net Payout Yield",
    "definition": "Dividends (dvc) plus purchase of common and preferred stock (prstkc) minus sale of common and preferred stock (sstk), divided by market value of equity lagged 6 months.  Exclude if NetPayoutYield is 0, financial firm based on SIC code, ceq <= 0, or less than 2 years in CRSP"
  },
  {
    "acronym": "cfp",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Operating Cash flows to price",
    "definition": "Operating cash-flow (oancf) divided by market value of equity. If operating cash-flow is missing, replace by difference betwee net income (ib) and level of accruals, where the latter is the annual change in current assets (act) minus the annual change in cash and short-term investments (che), minus the annual change in current liabilities (lct) plus the annual change in debt in current liabilities (dlc) plus the annual change in payable income taxes (txp) plus depreciation (dp)."
  },
  {
    "acronym": "CoskewACX",
    "family": "technical",
    "data_source": "Price",
    "description": "Coskewness using daily returns",
    "definition": "Signal is the sample counterpart of $E[\\tilde{r}_{it} \\tilde{r}_{mt}^2]/( SD[\\tilde{r}_{it} ] SD[\\tilde{r}_{mt}]^2$ where $\\tilde{r}_{it}$ is the de-meaned stock return and $\\tilde{r}_{mt}$ is the de-meaned market excess return.  Signal is computed using the past year of daily data, and using the NYSE CRSP VW index for the market (dsia), with returns continuously compounded.  See code for details."
  },
  {
    "acronym": "IdioVolAHT",
    "family": "technical",
    "data_source": "Price",
    "description": "Idiosyncratic risk (AHT)",
    "definition": "Standard deviation of residuals from CAPM regressions using the past year of daily data. Require at least 100 non-missing observations."
  },
  {
    "acronym": "EarningsConsistency",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Earnings consistency",
    "definition": "Average earnings growth over previous 48 months. Earnings growth is defined as EPS (epspx) minus EPS 12 months ago divided by average EPS 12 and 24 months ago. Exclude if price less than 5, absolute value of 12 month earnings growth greater 600%, or earnings growth and earnings growth 12 months ago have different signs."
  },
  {
    "acronym": "RDcap",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "R&D capital-to-assets",
    "definition": "R&D capital to assets is the weighted sum of lagged R&D expenditures scaled by the assets (at). We replace xrd with 0 if xrd is missing and compute the numerator as $xrd_t + .8 xrd_{t-1}+ .6xrd_{t-2} + .4 xrd_{t-3} + .2 xrd_{t-4}$. Replace RDcap with missing before  1980 or if firm is in upper two thirds of market cap (shrout*abs(prc)) distribution in a month."
  },
  {
    "acronym": "RDAbility",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "R&D ability",
    "definition": "Regress log of sales growth (sale over sale in previous year) on log of (1+ xrd/sale) in 5 bivariate regressions with (1+xrd/sale) lagged by $1, \\ldots, 5$ years. Run regressions over previous 8 years and require at least 6 non-missing observations. Also require at least half of past research and development observations to be non-zero. RDAbility is the mean of the coefficients on the five lags of log(1+xrd/sale). Set to missing if firm is not in the highest tercile of xrd/sale in a year or if reseach and development expenses are non-positive."
  },
  {
    "acronym": "Beta",
    "family": "technical",
    "data_source": "Price",
    "description": "CAPM beta",
    "definition": "Coefficient of a 60-month rolling window regression of monthly stock returns minus the riskfree rate on market return minus the risk free rate (ewretd - rf). Exclude if estimate based on less than 20 months of returns."
  },
  {
    "acronym": "OperProf",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "operating profits / book equity",
    "definition": "Revenue (revt) minus cost (cogs) - administrative expenses (xsga) - interest expenses (xint), scaled by book value of equity (ceq). Exclude smallest size tercile."
  },
  {
    "acronym": "BetaLiquidityPS",
    "family": "technical",
    "data_source": "Price",
    "description": "Pastor-Stambaugh liquidity beta",
    "definition": "Monthly excess return (ret -rf) regressed on innovations in liquidity from Pastor's website (\\url{https://faculty.chicagobooth.edu/lubos.pastor/research/liq_data_1962_2018.txt}). Use 60 month rolling window regression, and require at least 36 non-missing observations."
  },
  {
    "acronym": "SP",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Sales-to-price",
    "definition": "Ratio of annual sales (sale) to market value of equity."
  },
  {
    "acronym": "VarCF",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Cash-flow  to price variance",
    "definition": "Rolling variance of (ib+dp)/mve\\_c over the past 60 months (minimum 24 months data required)."
  },
  {
    "acronym": "ProbInformedTrading",
    "family": "technical",
    "data_source": "Trading",
    "description": "Probability of Informed Trading",
    "definition": "Download parameter estimates from the archived version of Hvidkjaers website (https://web.archive.org/web/20110219024112/http://sites.google.com/site/hvidkjaer/data/data-files/pin1983-2001.zip?attredirects=0), and the page for Duarte, Hu, Young, JFE 2020 https://edwinhu.github.io/pin/ and apply Easley et al's Equation 5. Use Hvidkjaers data when available, otherwise use Duarte et al. Use Year t PIN estimates to forecast returns throughout Year t+1"
  },
  {
    "acronym": "GP",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "gross profits / total assets",
    "definition": "Revenue (sale) - cost of goods solds (cogs), divided by  total assets (at).  Drop if financial."
  },
  {
    "acronym": "BetaTailRisk",
    "family": "technical",
    "data_source": "Price",
    "description": "Tail risk beta",
    "definition": "Each month, compute the 5th percentile over daily returns over all firms. For all daily return observations with return below that 5th percentile, compute the average of (log(ret/5th percentile of cross-sectional return distribution). Call that average tailEX. BetaTailRisk is the coefficient of a 120-month rolling regression of a firm's stock return on tailEX. Exclude if price less than 5 or share code greater than 11."
  },
  {
    "acronym": "Mom6m",
    "family": "technical",
    "data_source": "Price",
    "description": "Momentum (6 month)",
    "definition": "Stock return between months t-6 and t-1"
  },
  {
    "acronym": "OrderBacklog",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Order backlog",
    "definition": "Order backlog (ob) divided by average total assets (at) in years t-1 and t. Exclude if order backlog is 0."
  },
  {
    "acronym": "GrSaleToGrInv",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Sales growth over inventory growth",
    "definition": "Percentage growth in sales (sale) relative to average sales of t-1 and t-2, minus percentage growth in inventory (invt) relative to average inventory of t-1 and t-2. Both growth terms are calculated relative to t-1 only if t-2 is missing."
  },
  {
    "acronym": "NetDebtPrice",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Net debt to price",
    "definition": "Long-term debt (dltt) plus debt in current liabilities (dlc) plus preferred stock (pstk) plus preferred dividends in arrears (dvpa) minus treasury stock (tstkp) minus cash and short-term investments (che), scaled by market value of equity. Exclude if SIC between 6000 and 6999, or if missing value for total assets (at), net income (ib), common shares outstanding (csho), book value of equity (ceq) or price close fiscal year (prcc\\_f).  Keep only 3rd B/M Quintile, following Table 4 (and in contrast to Table 1)."
  },
  {
    "acronym": "DebtIssuance",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Debt Issuance",
    "definition": "Equal to 1 if debt issuance (dltis) greater 0 and 0 otherwise. Exclude if share code > 11 or missing book-to-market."
  },
  {
    "acronym": "Cash",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Cash to assets",
    "definition": "Ratio of quarterly cash and short-term investments (cheq) and total assets (atq)."
  },
  {
    "acronym": "GrSaleToGrOverhead",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Sales growth over overhead growth",
    "definition": "GrSaleToGrOverHead = Percentage growth in sales (sale) relative to average sales of t-1 and t-2, minus percentage growth in administrative expenses (xsga) relative to average administrative expenses of t-1 and t-2. Both growth terms are calculated relative to t-1 only if t-2 is missing."
  },
  {
    "acronym": "BrandInvest",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Brand capital investment",
    "definition": "Advertising expenses (xad) divided by BrandCapital. Brand capital is computed by the perpetual inventory method. In the first year, brand capital is advertising expense divided by (.5 + .1). In subsequent years, we let brand capital depreciate with a rate of .5 and add current advertising expenses. Brand capital is scaled by total assets (at). Set to missing if advertising expense is missing.  Drop if 1st digit of sic = 4 or 6, and keep only Dec fiscal year ends."
  },
  {
    "acronym": "High52",
    "family": "technical",
    "data_source": "Price",
    "description": "52 week high",
    "definition": "Price (prc/cfacshr) divided by the maximum price over the previous 12 months."
  },
  {
    "acronym": "Coskewness",
    "family": "technical",
    "data_source": "Price",
    "description": "Coskewness",
    "definition": "Signal is the sample counterpart of $E[\\tilde{r}_{it} \\tilde{r}_{mt}^2]/( SD[\\tilde{r}_{it} ] SD[\\tilde{r}_{mt}]^2$ where $\\tilde{r}_{it}$ is the de-meaned stock excess return and $\\tilde{r}_{mt}$ is the de-meaned market excess return.  Signal is computed using the past 60 months of monthly data, and using the NYSE/AMEX CRSP VW index for the market (msic).  See code for details."
  },
  {
    "acronym": "ShareRepurchase",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Share repurchases",
    "definition": "Binary variable equal to 1 if stock repurchase indicated in cash flow statement (prstkc > 0), and 0 if prstkc = 0."
  },
  {
    "acronym": "OperProfRD",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Operating profitability R&D adjusted",
    "definition": "Revenue (revt) minus cost (cogs) - (administrative expenses (xsga) - R&D expenses (xrd)), all divided by total assets (at) in year t. Replace all variables in the numerator with 0 if they are missing. Exclude if share code is greater 11, market value of equity, BM or total assets are missing, or if SIC code between 6000 and 6999."
  },
  {
    "acronym": "realestate",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Real estate holdings",
    "definition": "Industry-adjusted value of real estate holdings. Real estate holdings are (fatb+fatl)/ppegt if available, and (ppenb+ppenl)/ppent otherwise.  Drop firms in 2 digit sics with < 5 firm or missing at or missing both ppent and ppegt. Subtract monthly industry-mean at the 2 digit SIC level."
  },
  {
    "acronym": "MomOffSeason11YrPlus",
    "family": "technical",
    "data_source": "Price",
    "description": "Off season reversal years 11 to 15",
    "definition": "Average return in other months over the preceding 11-15 years."
  },
  {
    "acronym": "BM",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Book to market, original (Stattman 1980)",
    "definition": "Log of tangible book equity (ceqt) over market equity matched at FYE"
  },
  {
    "acronym": "ChInv",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Inventory Growth",
    "definition": "12 month change in inventory (invt) divided by average total assets."
  },
  {
    "acronym": "EarningsSurprise",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Earnings Surprise",
    "definition": "EPS (epspxq) minus EPS twelve months ago - Drift, scaled by standard deviation of that expression. Drift is the average earnings growth (EPS - EPS twelve months ago) over the past two years. Exclude if price less than 5"
  },
  {
    "acronym": "EP",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Earnings-to-Price Ratio",
    "definition": "ib / lag(market value of equity, 6 months).  NYSE stocks only.  Exclude if EP < 0.  Lag simulates the Dec 31 market equity used in original paper"
  },
  {
    "acronym": "MeanRankRevGrowth",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Revenue Growth Rank",
    "definition": "Rank firms by their annual revenue growth each year over the past 5 years. MeanRankRevGrowth is the weighted average of ranks over the past 5 years, that is, MeanRankRevGrowth = (5*Rank$_{t-1}$ + 4*Rank$_{t-2}$ + 3*Rank$_{t-3}$ + 2*Rank$_{t-4}$ + 1*Rank$_{t-5}$)/15. Exclude NASDAQ stocks."
  },
  {
    "acronym": "OrderBacklogChg",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Change in order backlog",
    "definition": "Define normalized order backlog  as order backlog (ob) divided by average total assets (at) in years t-1 and t. Exclude if order backlog is 0.  Signal is normalized order backlog minus normalized order backlog one year ago."
  },
  {
    "acronym": "RD",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "R&D over market cap",
    "definition": "R&D expense (xrd) over market value of equity."
  },
  {
    "acronym": "RevenueSurprise",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Revenue Surprise",
    "definition": "Define revenue per share as quarterly revenue (revtq) divided by quarterly common shares outstanding (cshprq). RevenueSurprise is the 4-quarter change in revenue per share minus the average 4-quarter change in revenue per share over the previous 2 years. RevenueSurprise is scaled by its standard deviation over the previous 2 years. Exclude if price less than 5."
  },
  {
    "acronym": "AdExp",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Advertising Expense",
    "definition": "Advertising expense (xad) over market value of equity (shrout*abs(prc))"
  },
  {
    "acronym": "BidAskSpread",
    "family": "technical",
    "data_source": "Trading",
    "description": "Bid-ask spread",
    "definition": "Effective bid ask spread based on Corwin-Schulz scaled by stock price."
  },
  {
    "acronym": "FR",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Pension Funding Status",
    "definition": "FR = (FVPA - PBO), scaled by market value of equity. FVPA is pbnaa from 1980 to 1986, pplao + pplao from 1987 to 1997, and pplao after 1997. PBO is pbnvv from 1980 to 1986, pbpro + pbpru from 1987 to 1997, and pbpro after 1997. Exclude if price less than 5 or  shrcd > 11."
  },
  {
    "acronym": "GrLTNOA",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Growth in long term operating assets",
    "definition": "Annual growth in net operating assets, minus accruals. Net operating assets are (rect + invt + ppent + aco + intan + ao- ap- lco- lo) / at. Accruals are ( rect-l12.rect + invt - l12.invt + aco - l12.aco - (ap - l12.ap + lco - l12.lco) - dp ) / ((at + l12.at)/2)"
  },
  {
    "acronym": "MRreversal",
    "family": "technical",
    "data_source": "Price",
    "description": "Medium-run reversal",
    "definition": "Stock return between months t-18 and t-13."
  },
  {
    "acronym": "NumEarnIncrease",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Earnings streak length",
    "definition": "Number if consecutive 4-quarter increases in ibq, up to 8."
  },
  {
    "acronym": "PredictedFE",
    "family": "fundamental",
    "data_source": "Accounting",
    "description": "Predicted Analyst forecast error",
    "definition": "The fitted value from cross-sectional regressions of analyst earnings' forecast errors on cross-sectional rankings of 5-year sales growth, book-to-market, AOP, and analyst long term growth.  See code for details."
  },
  {
    "acronym": "ShortInterest",
    "family": "technical",
    "data_source": "Trading",
    "description": "Short Interest",
    "definition": "Short-interest from Compustat (shortint) scaled by shares outstanding (shrout). Short-interest data are available bi-weekly with a four day lag. We use the mid-month observation to make sure data would be available in real time."
  }
]
