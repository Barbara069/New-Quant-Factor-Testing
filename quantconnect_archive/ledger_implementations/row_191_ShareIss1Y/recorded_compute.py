# Archived reference snippet; not a standalone algorithm.
def compute():
    # Pontiff and Woodgate (2008), OpenSourceAP ShareIss1Y.py; source Sign=-1.
    # Source adjusted shares=shrout*cfacshr. Verified Morningstar class shares
    # are already split-restated: use them directly, with no second split factor.
    import gc
    start, end = pd.Timestamp(research.start), pd.Timestamp(research.end)
    if start.tzinfo is not None:
        start = start.tz_convert("America/New_York").tz_localize(None)
    if end.tzinfo is not None:
        end = end.tz_convert("America/New_York").tz_localize(None)
    constituents = qb.universe_history(
        qb.add_universe(qb.universe.etf(research.spy)),
        start.to_pydatetime(), end.to_pydatetime(), flatten=True,
    )
    if constituents.empty:
        raise ValueError("No historical SPY constituent history")
    membership = constituents.assign(listed=True)["listed"].unstack("symbol", fill_value=False)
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
    membership.index = pd.DatetimeIndex(membership.index)
    if membership.index.tz is not None:
        membership.index = membership.index.tz_convert("America/New_York").tz_localize(None)
    # Each row describes the preceding session but is known only at its supplied stamp.
    # V3: keep original next-midnight membership availability stamps.
    membership = membership[~membership.index.duplicated(keep="last")].sort_index()
    symbols = list(membership.columns)
    wanted = set(symbols)
    column = {symbol: i for i, symbol in enumerate(symbols)}

    # Source calendar endpoints are t-6 and t-18, with no extra annual embargo.
    # Seed the already-completed formation month at the first eligible membership date.
    first_formation_month = membership.index[0].to_period("M") - 1
    first_input_month = max(pd.Period("1998-01", freq="M"), first_formation_month - 18)
    history_start = first_input_month.start_time
    spy_bars = qb.history(
        research.spy, history_start.to_pydatetime(), end.to_pydatetime(), Resolution.DAILY
    , fill_forward=False)
    if spy_bars.empty:
        raise ValueError("No SPY session calendar")
    times = pd.DatetimeIndex(spy_bars.index.get_level_values("time"))
    if times.tz is not None:
        times = times.tz_convert("America/New_York").tz_localize(None)
    sessions = pd.DatetimeIndex((times - pd.Timedelta(nanoseconds=1)).normalize()).unique().sort_values()
    last_sessions = pd.Series(sessions, index=sessions.to_period("M")).groupby(level=0).last()
    del spy_bars
    completed_months = pd.PeriodIndex([
        month for month in pd.period_range(first_input_month, end.to_period("M"), freq="M")
        if (month + 1).start_time <= end
    ], freq="M")
    if completed_months.empty:
        raise ValueError("No completed calendar months")
    # Keep the complete calendar index; missing endpoint months must remain NaN.
    adjusted_shares = pd.DataFrame(np.nan, index=completed_months, columns=symbols)
    known_at = {}
    universe = qb.add_universe(lambda fs: [f.symbol for f in fs if f.symbol in wanted])
    observations = 0
    last_needed_input_month = completed_months[-1] - 6
    for month in completed_months:
        if month > last_needed_input_month or month not in last_sessions:
            continue
        last_session = pd.Timestamp(last_sessions.loc[month])
        cutoff = (month + 1).start_time
        row = np.full(len(symbols), np.nan)
        last_known = None
        snapshots = qb.universe_history(
            universe, last_session.to_pydatetime(),
            min(last_session + pd.Timedelta(days=2), end).to_pydatetime(),
        )
        for (_, stamp), fundamentals in snapshots.items():
            stamp = pd.Timestamp(stamp)
            if stamp.tzinfo is not None:
                stamp = stamp.tz_convert("America/New_York").tz_localize(None)
            if stamp > cutoff:
                continue
            for f in fundamentals:
                if f.symbol not in wanted or not f.has_fundamental_data:
                    continue
                fundamental_time, available = pd.Timestamp(f.time), pd.Timestamp(f.end_time)
                if fundamental_time.tzinfo is not None:
                    fundamental_time = fundamental_time.tz_convert("America/New_York").tz_localize(None)
                if available.tzinfo is not None:
                    available = available.tz_convert("America/New_York").tz_localize(None)
                if fundamental_time.normalize() != last_session or available > cutoff:
                    continue
                shares = f.company_profile.share_class_level_shares_outstanding
                if shares is None:
                    continue
                shares = float(shares)
                if not np.isfinite(shares) or shares <= 0:
                    continue
                row[column[f.symbol]] = shares
                last_known = available if last_known is None else max(last_known, available)
                observations += 1
        del snapshots
        adjusted_shares.loc[month] = row
        if last_known is not None:
            known_at[month] = last_known
        gc.collect()

    recent = adjusted_shares.shift(6)
    earlier = adjusted_shares.shift(18)
    valid = np.isfinite(recent) & (recent > 0) & np.isfinite(earlier) & (earlier > 0)
    # Negative issuance growth is bullish; fixed before the first test.
    scores = (-(recent - earlier) / earlier).where(valid)
    output_months = [month for month in completed_months if month >= first_formation_month]
    if not output_months:
        raise ValueError("No complete factor formation months")
    scores = scores.loc[output_months]
    summary_checks = []
    for month in output_months:
        if len(summary_checks) >= 3:
            break
        if scores.loc[month].notna().any():
            recent_known, earlier_known = known_at.get(month - 6), known_at.get(month - 18)
            formation = (month + 1).start_time
            summary_checks.append({
                "formation_month": str(month), "factor_available": str(formation),
                "recent_endpoint_month": str(month - 6), "earlier_endpoint_month": str(month - 18),
                "recent_endpoint_available": str(recent_known), "earlier_endpoint_available": str(earlier_known),
                "both_endpoints_known_before_factor": bool(
                    recent_known is not None and earlier_known is not None
                    and max(recent_known, earlier_known) <= formation
                ),
            })
    scores.index = pd.DatetimeIndex([(month + 1).start_time for month in output_months])
    # Hold whole monthly rows; V3 drops entirely empty timestamps and retains its prior held row.
    values = scores.reindex(membership.index, method="ffill")
    values = values.where(membership.reindex(index=values.index, columns=symbols).fillna(False))
    if not values.notna().any().any():
        raise ValueError("No valid ShareIss1Y scores after exact lag6/lag18 and PIT membership checks")
    valid_dates = values.index[values.notna().any(axis=1)]
    print({
        "definition": "negative split-adjusted share growth from calendar t-18 to t-6",
        "split_basis": "reported share-class counts already split-restated; no second adjustment",
        "monthly_input_rows": len(known_at), "observed_share_snapshots": observations,
        "targets": len(symbols), "first_valid": str(valid_dates[0]), "last_valid": str(valid_dates[-1]),
        "valid_factor_cells": int(values.notna().sum().sum()), "alignment_checks": summary_checks,
        "limitation": "historical SPY subset; Morningstar reported-share cadence differs from CRSP monthly estimates",
    })
    return values
