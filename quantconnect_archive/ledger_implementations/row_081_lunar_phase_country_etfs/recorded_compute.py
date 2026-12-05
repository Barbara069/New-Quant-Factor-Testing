# Archived reference snippet; not a standalone algorithm.
def compute():
    # Yuan, Zheng and Zhu (2006), "Are Investors Moonstruck? Lunar Phases and Stock Returns", Journal of Empirical Finance 13(1): the
    # full moon period is the full moon day and the 7 days before and after it (15 days); the new moon period is the rest of the lunar
    # month. The source's trading strategy: long during new moon periods, short during full moon periods, equally weighted across
    # countries (its 15-day windows). Full moon days are the UTC dates of the full moons, as the source's U.S. Naval Observatory table
    # gives them in GMT. The full moon instants come from Meeus, Astronomical Algorithms (2nd ed., 1998), chapter 49: the mean phase
    # JDE = 2451550.09766 + 29.530588861 k + ... (k = 0 is the new moon of 2000 January 6; full moons at k + 0.5) with the periodic and
    # planetary corrections; JDE (TT) is taken as UTC, about a minute off, which checked within 1.5 minutes of published phases.
    # Targets: every iShares MSCI single-country ETF QC prices (the broad one per country; small-cap, value, hedged and A-share funds
    # left out), plus SPY for the US. The value for a session is +1 in a new moon period and -1 in a full moon period; the phase is known
    # in advance, so it is stamped at the midnight that starts the session, for each ETF from the session after its first close.
    tickers = ["EWA", "EWO", "EWK", "EWC", "EDEN", "EFNL", "EWQ", "EWG", "EWH", "EIRL", "EIS", "EWI", "EWJ", "EWN", "ENZL", "ENOR", "EWS",
               "EWP", "EWD", "EWL", "EWU", "EWZ", "ECH", "MCHI", "ICOL", "INDA", "EIDO", "EWM", "EWW", "EPU", "EPHE", "EPOL", "QAT", "ERUS",
               "KSA", "EZA", "EWY", "EWT", "THD", "TUR", "UAE", "KWT"]
    symbols = [qb.add_equity(ticker, Resolution.DAILY).symbol for ticker in tickers] + [research.spy]
    closes = qb.history(symbols, research.start, research.end, Resolution.DAILY, fill_forward=False)["close"].unstack("symbol")
    closes.index = (pd.DatetimeIndex(closes.index) - pd.Timedelta(nanoseconds=1)).normalize()
    closes = closes[~closes.index.duplicated(keep="last")].sort_index().reindex(columns=symbols)
    def phase_times(k):
        T = k / 1236.85
        jde = 2451550.09766 + 29.530588861 * k + 0.00015437 * T**2 - 0.000000150 * T**3 + 0.00000000073 * T**4
        E = 1 - 0.002516 * T - 0.0000074 * T**2
        M = np.deg2rad(2.5534 + 29.10535670 * k - 0.0000014 * T**2 - 0.00000011 * T**3)
        Mp = np.deg2rad(201.5643 + 385.81693528 * k + 0.0107582 * T**2 + 0.00001238 * T**3 - 0.000000058 * T**4)
        F = np.deg2rad(160.7108 + 390.67050284 * k - 0.0016118 * T**2 - 0.00000227 * T**3 + 0.000000011 * T**4)
        Om = np.deg2rad(124.7746 - 1.56375588 * k + 0.0020672 * T**2 + 0.00000215 * T**3)
        # Full moon corrections (Meeus table 49.A, full moon column)
        corr = (-0.40614 * np.sin(Mp) + 0.17302 * E * np.sin(M) + 0.01614 * np.sin(2 * Mp) + 0.01043 * np.sin(2 * F)
                + 0.00734 * E * np.sin(Mp - M) - 0.00515 * E * np.sin(Mp + M) + 0.00209 * E**2 * np.sin(2 * M) - 0.00111 * np.sin(Mp - 2 * F)
                - 0.00057 * np.sin(Mp + 2 * F) + 0.00056 * E * np.sin(2 * Mp + M) - 0.00042 * np.sin(3 * Mp) + 0.00042 * E * np.sin(M + 2 * F)
                + 0.00038 * E * np.sin(M - 2 * F) - 0.00024 * E * np.sin(2 * Mp - M) - 0.00017 * np.sin(Om) - 0.00007 * np.sin(Mp + 2 * M)
                + 0.00004 * np.sin(2 * Mp - 2 * F) + 0.00004 * np.sin(3 * M) + 0.00003 * np.sin(Mp + M - 2 * F) + 0.00003 * np.sin(2 * Mp + 2 * F)
                - 0.00003 * np.sin(Mp + M + 2 * F) + 0.00003 * np.sin(Mp - M + 2 * F) - 0.00002 * np.sin(Mp - M - 2 * F)
                - 0.00002 * np.sin(3 * Mp + M) + 0.00002 * np.sin(4 * Mp))
        planetary = [(0.000325, 299.77 + 0.107408 * k - 0.009173 * T**2), (0.000165, 251.88 + 0.016321 * k), (0.000164, 251.83 + 26.651886 * k),
                     (0.000126, 349.42 + 36.412478 * k), (0.000110, 84.66 + 18.206239 * k), (0.000062, 141.74 + 53.303771 * k),
                     (0.000060, 207.14 + 2.453732 * k), (0.000056, 154.84 + 7.306860 * k), (0.000047, 34.52 + 27.261239 * k),
                     (0.000042, 207.19 + 0.121824 * k), (0.000040, 291.34 + 1.844379 * k), (0.000037, 161.72 + 24.198154 * k),
                     (0.000035, 239.56 + 25.513099 * k), (0.000023, 331.55 + 3.592518 * k)]
        jde = jde + corr + sum(weight * np.sin(np.deg2rad(angle)) for weight, angle in planetary)
        return pd.to_datetime((jde - 2440587.5) * 86400, unit="s")
    first, last = pd.Timestamp(research.start), pd.Timestamp(research.end)
    k = np.arange(np.floor((first - pd.Timestamp(2000, 1, 6)).days / 29.530588861) - 2, np.ceil((last - pd.Timestamp(2000, 1, 6)).days / 29.530588861) + 3) + 0.5
    full_moon_days = pd.DatetimeIndex(phase_times(k)).normalize()
    sessions = closes.index
    nearest = np.abs(sessions.values[:, None] - full_moon_days.values[None, :]).min(axis=1)
    phase = pd.Series(np.where(nearest <= np.timedelta64(7, "D"), -1.0, 1.0), index=sessions)
    # An ETF gets values from the session after its first close (known at that midnight)
    listed = closes.notna().cummax().shift(1, fill_value=False)
    values = pd.DataFrame(np.repeat(phase.to_numpy()[:, None], len(symbols), axis=1), index=sessions, columns=symbols).where(listed)
    print(f"{len(sessions)} sessions, {len(full_moon_days)} full moons; full moon period on {(phase < 0).mean():.1%} of sessions; ETFs per session {values.notna().sum(axis=1).min()}-{values.notna().sum(axis=1).max()}")
    return values
