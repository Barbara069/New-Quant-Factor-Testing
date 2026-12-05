# Archived reference snippet; not a standalone algorithm.
def compute():
    # Quantconnect factor entry 151, Dechow et al. (2001), OpenAP ShortInterest.
    # Same short-shares/share-class-shares ratio; FINRA/Morningstar and historical
    # SPY constituents replace the original Compustat/CRSP providers and sample.
    constituents = qb.universe_history(
        qb.add_universe(qb.universe.etf(research.spy)),
        research.start, research.end, flatten=True
    )
    if constituents.empty:
        raise RuntimeError("No historical SPY constituents")
    membership = constituents["weight"].unstack("symbol").notna()
    membership.index = membership.index - timedelta(days=1)
    membership = membership.sort_index()
    symbols = list(membership.columns)
    for symbol in symbols:
        qb.add_equity(symbol, Resolution.DAILY)
    dataset_symbols = [qb.add_data(FINRAShortInterest, symbol).symbol for symbol in symbols]
    history = qb.history(
        dataset_symbols, research.start, research.end, Resolution.DAILY,
        fill_forward=False
    )
    if history.empty or "shortinterest" not in history:
        raise RuntimeError("FINRA short-interest shares unavailable")
    observations = history["shortinterest"]
    duplicate_keys = observations[observations.index.duplicated(keep=False)].index.unique()
    # Bulk DataFrame history can return conflicting mapped-ticker rows. Resolve
    # each conflict from the typed single-security history at that same EndTime.
    # Never pick the larger/smaller value or discard a target based on performance.
    resolved = observations.copy()
    for dataset, stamp in duplicate_keys:
        points = qb.history[FINRAShortInterest](
            dataset, stamp.to_pydatetime() - timedelta(days=1),
            stamp.to_pydatetime() + timedelta(days=1), Resolution.DAILY
        )
        at_time = [point for point in points if pd.Timestamp(point.end_time) == stamp]
        if len(at_time) != 1:
            raise RuntimeError("Ambiguous typed FINRA history at duplicate timestamp")
        resolved.loc[(dataset, stamp)] = float(at_time[0].short_interest)
    observations = resolved[~resolved.index.duplicated(keep="last")]
    print("Conflicting FINRA timestamp groups resolved using typed history:", len(duplicate_keys))
    short = observations.unstack("symbol").sort_index()
    short.columns = [symbol.underlying for symbol in short.columns]
    short = short.reindex(columns=symbols)
    short = short.where(np.isfinite(short) & (short >= 0))
    releases = pd.DataFrame({
        symbol: pd.Series(short.index, index=short.index).where(short[symbol].notna())
        for symbol in symbols
    })
    short = short.ffill()
    releases = releases.ffill()
    formations = membership.groupby(membership.index.to_period("M"), sort=True).head(1).index
    numerator = short.reindex(formations, method="ffill")
    release_dates = releases.reindex(formations, method="ffill")
    # Month-end formation uses the prior month's mid-month report. Its actual
    # LEAN EndTime is the availability frontier, not the report's earlier Time.
    previous_month = formations.to_period("M") - 1
    fresh = pd.DataFrame({
        symbol: (release_dates[symbol].dt.to_period("M") == previous_month)
        & (release_dates[symbol].dt.day >= 16)
        for symbol in symbols
    }, index=formations)
    numerator = numerator.where(fresh)
    wanted = set(symbols)
    universe = qb.add_universe(lambda fs: [f.symbol for f in fs if f.symbol in wanted])
    ratios = pd.DataFrame(np.nan, index=formations, columns=symbols)
    for time in formations:
        available = numerator.loc[time]
        if not available.notna().any():
            continue
        snapshot = qb.universe_history(
            universe, time.to_pydatetime() - timedelta(days=5),
            time.to_pydatetime()
        )
        shares = {}
        for (_, stamp), fundamentals in snapshot.items():
            if pd.Timestamp(stamp) > time:
                continue
            for f in fundamentals:
                if f.symbol in wanted and pd.Timestamp(f.end_time) <= time:
                    value = float(f.company_profile.share_class_level_shares_outstanding)
                    if np.isfinite(value) and value > 0:
                        shares[f.symbol] = value
        denominator = pd.Series(shares, dtype=float).reindex(symbols)
        ratios.loc[time] = available / denominator
        if (ratios.loc[time].notna().any()
                and ratios.notna().any(axis=1).sum() % 24 == 0):
            print("Prepared monthly formations:", int(ratios.notna().any(axis=1).sum()), "latest:", time)
    ratios = ratios.replace([np.inf, -np.inf], np.nan)
    ratios = ratios.where(membership.reindex(formations))
    # Cross-target comparison is encoded here; rule only sees each target's value.
    monthly_values = 0.5 - ratios.rank(axis=1, pct=True, method="average")
    values = monthly_values.reindex(membership.index, method="ffill").where(membership)
    valid = values.notna().any(axis=1)
    if not valid.any():
        raise RuntimeError("No matched point-in-time short-interest/share-count observations")
    print("ShortInterest definition: reported shares short / share-class shares outstanding")
    print("Monthly rule fixed before testing: long lowest quintile, short highest quintile")
    print("Historical SPY target symbols:", len(symbols))
    print("Targets with at least one valid value:", int(values.notna().any().sum()))
    print("Raw FINRA observations:", len(history))
    print("Raw FINRA first/last availability:", history.index.get_level_values("time").min(), history.index.get_level_values("time").max())
    print("Valid monthly formations:", int(ratios.notna().any(axis=1).sum()))
    print("Valid stock-month ratios:", int(ratios.notna().sum().sum()))
    print("First/last signal timestamps:", values.index[valid][0], values.index[valid][-1])
    print("First/last monthly formation:", ratios.index[ratios.notna().any(axis=1)][0], ratios.index[ratios.notna().any(axis=1)][-1])
    print("Ratio quantiles (data diagnostics, not used to construct signals):")
    print(ratios.stack().quantile([0, 0.01, 0.5, 0.99, 1]).to_string())
    return values
