# Archived reference snippet; not a standalone algorithm.
def compute():
    # Datar, Naik and Radcliffe (1998), Table 2A; OpenSourceAP ShareVol thresholds.
    # Fixed universe adaptation: historical SPY constituents listed on NYSE at formation.
    import gc
    end = pd.Timestamp(research.end)
    constituents = qb.universe_history(
        qb.add_universe(qb.universe.etf(research.spy)),
        research.start, research.end, flatten=True,
    )
    membership = constituents.assign(listed=True)["listed"].unstack("symbol", fill_value=False).sort_index()
    # Membership is inclusion in the supplied listing; a missing weight is not an exit.
    _membership_missing_weight = constituents["weight"].isna()
    _membership_weight_any = constituents["weight"].notna().groupby(level="time").any()
    print({"membership_coverage": "listed members; original known-at stamps retained",
           "listed_rows": len(constituents),
           "missing_weight_listed_rows": int(_membership_missing_weight.sum()),
           "missing_weight_stamps": [str(t) for t in constituents.index.get_level_values("time")[_membership_missing_weight].unique()],
           "previous_all_empty_weight_stamps": [str(t) for t in _membership_weight_any.index[~_membership_weight_any]],
           "listing_all_empty_stamps": [str(t) for t in membership.index[~membership.any(axis=1)]]})
    del _membership_missing_weight, _membership_weight_any
    # V3: preserve original next-midnight membership availability stamps.
    membership.index = pd.DatetimeIndex(membership.index)
    if membership.index.tz is not None:
        membership.index = membership.index.tz_convert("America/New_York").tz_localize(None)
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    del constituents
    if membership.empty:
        raise ValueError("No historical SPY membership")
    symbols = list(membership.columns)
    wanted = set(symbols)
    # Current plus 3 prior monthly shares are needed for the three no-change checks.
    first_month = membership.index[0].to_period("M") - 3
    history_start = first_month.start_time.to_pydatetime()
    spy_bars = qb.history(research.spy, history_start, research.end, Resolution.DAILY, fill_forward=False)
    spy_times = pd.DatetimeIndex(spy_bars.droplevel("symbol").index)
    if spy_times.tz is not None:
        spy_times = spy_times.tz_convert("America/New_York").tz_localize(None)
    sessions = pd.DatetimeIndex((spy_times - pd.Timedelta(nanoseconds=1)).normalize()).unique().sort_values()
    session_months = sessions.to_period("M")
    last_sessions = pd.Series(sessions, index=session_months).groupby(level=0).last()
    expected_counts = pd.Series(1, index=session_months).groupby(level=0).sum()
    del spy_bars

    monthly_volume_frames = []
    for first in range(0, len(symbols), 250):
        bars = qb.history(
            symbols[first:first + 250], history_start, research.end, Resolution.DAILY,
            data_normalization_mode=DataNormalizationMode.RAW, fill_forward=False,
        )
        volume = bars["volume"].unstack("symbol").astype(float)
        times = pd.DatetimeIndex(volume.index)
        if times.tz is not None:
            times = times.tz_convert("America/New_York").tz_localize(None)
        volume.index = (times - pd.Timedelta(nanoseconds=1)).normalize()
        volume = volume[~volume.index.duplicated(keep="last")].sort_index().reindex(sessions)
        volume = volume.where(np.isfinite(volume) & (volume >= 0))
        grouped = volume.groupby(volume.index.to_period("M"))
        # An absent daily observation is unknown, not a zero-volume day.
        totals = grouped.sum(min_count=1).where(grouped.count().eq(expected_counts, axis=0))
        monthly_volume_frames.append(totals.copy())
        del bars, volume, grouped, totals
        gc.collect()
    monthly_volume = pd.concat(monthly_volume_frames, axis=1).reindex(columns=symbols)
    del monthly_volume_frames
    months = pd.period_range(first_month, end.to_period("M"), freq="M")
    monthly_volume = monthly_volume.reindex(months)

    fundamental_universe = qb.add_universe(
        lambda fs: [f.symbol for f in fs if f.symbol in wanted]
    )
    shares_rows = {}
    nyse_rows = {}
    formed_months = []
    for month in months:
        available = (month + 1).start_time
        if available > end or month not in last_sessions:
            continue
        formation = pd.Timestamp(last_sessions.loc[month])
        shares = pd.Series(np.nan, index=symbols, dtype=float)
        nyse = pd.Series(False, index=symbols, dtype=bool)
        snapshot = qb.universe_history(
            fundamental_universe, formation.to_pydatetime(),
            min(formation + pd.Timedelta(days=2), end).to_pydatetime(),
        )
        for (_, history_time), fundamentals in snapshot.items():
            for f in fundamentals:
                if f.symbol not in wanted or not f.has_fundamental_data:
                    continue
                if pd.Timestamp(f.time).normalize() != formation or pd.Timestamp(f.end_time) > available:
                    continue
                reported = f.company_profile.share_class_level_shares_outstanding
                split = f.split_factor
                if reported is None or split is None:
                    continue
                reported, split = float(reported), float(split)
                if not np.isfinite(reported) or not np.isfinite(split) or reported <= 0 or split <= 0:
                    continue
                # Current-feed split probe confirmed reported shares are split-restated.
                # Restore actual same-date share units to match RAW historical volume.
                raw_shares = reported * split
                if not np.isfinite(raw_shares) or raw_shares <= 0:
                    continue
                shares.loc[f.symbol] = raw_shares
                # Official Morningstar mapping NYS; current LEAN also recognizes NYSE.
                nyse.loc[f.symbol] = str(f.security_reference.exchange_id).upper() in {"NYS", "NYSE"}
        del snapshot
        shares_rows[month] = shares.to_numpy(dtype=float)
        nyse_rows[month] = nyse.to_numpy(dtype=bool)
        formed_months.append(month)
        gc.collect()

    if not formed_months:
        raise ValueError("No completed monthly Fundamental snapshots")
    shares = pd.DataFrame.from_dict(shares_rows, orient="index", columns=symbols).reindex(months)
    nyse = pd.DataFrame.from_dict(nyse_rows, orient="index", columns=symbols).reindex(months).fillna(False)
    # These are calendar-month lags on an explicitly complete monthly index.
    prior1, prior2, prior3 = shares.shift(1), shares.shift(2), shares.shift(3)
    stable_shares = shares.notna() & prior1.notna() & prior2.notna() & prior3.notna()
    stable_shares &= shares.eq(prior1) & prior1.eq(prior2) & prior2.eq(prior3)
    total_volume = monthly_volume + monthly_volume.shift(1) + monthly_volume.shift(2)
    turnover = total_volume / (3 * shares)
    valid = stable_shares & nyse & np.isfinite(turnover)
    # Source binary threshold strategy with bullish orientation: low long, high short.
    # Strict boundaries; middle/equalities/missing inputs remain missing.
    positions = pd.DataFrame(np.nan, index=months, columns=symbols)
    positions = positions.mask(valid & (turnover < 0.05), 1.0)
    positions = positions.mask(valid & (turnover > 0.10), -1.0)
    positions = positions.loc[formed_months]
    positions.index = pd.DatetimeIndex([(month + 1).start_time for month in formed_months])
    # Whole-row monthly holds; current PIT membership removes departed constituents.
    values = positions.reindex(membership.index, method="ffill").where(membership)
    print("ShareVol: source binary thresholds, three completed calendar months, RAW share volume;")
    print("same-date shares reconstructed from split-restated class shares; stable shares across four month-ends;")
    print("NYSE historical SPY subset; missing daily volume/metadata/equality/middle states stay missing.")
    print("Monthly formations=", len(formed_months), "; valid target-date values=", int(values.notna().sum().sum()),
          "; targets with measured positions=", int(values.notna().any().sum()))
    return values
