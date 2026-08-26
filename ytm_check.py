"""
Reproduces and corrects the yield-to-maturity example published by Investopedia
in "Yield to Maturity (YTM): What It Is, Why It Matters, Formula"
(https://www.investopedia.com/terms/y/yieldtomaturity.asp).

Bond in the example:
    par (FV)        $100
    price (PV)      $95.92
    coupon          5% annual, paid semiannually
    maturity        30 months (2.5 years)

Standard library only. Run: python ytm_check.py
"""

FV = 100.00      # par value
PV = 95.92       # market price
COUPON_RATE = 0.05
YEARS = 2.5
FREQ = 2         # coupon payments per year

ANNUAL_COUPON = FV * COUPON_RATE        # $5.00 per year
PERIOD_COUPON = ANNUAL_COUPON / FREQ    # $2.50 every six months
PERIODS = round(YEARS * FREQ)           # 5 semiannual periods


def current_yield(annual_coupon=ANNUAL_COUPON, price=PV):
    """Annual cash flow / market price."""
    return annual_coupon / price


def approximate_ytm(coupon, fv, pv, t):
    """The 'bond-yield' approximation Investopedia uses:

        YTM = [ C + (FV - PV) / t ] / [ (FV + PV) / 2 ]

    C and t MUST share a time base: either C is the annual coupon and t is
    years, or C is the per-period coupon and t is the number of periods.
    Mixing the two is the published error.
    """
    return (coupon + (fv - pv) / t) / ((fv + pv) / 2)


def price_bond(rate_per_period, coupon=PERIOD_COUPON, fv=FV, n=PERIODS):
    """Present value of the coupon stream plus principal at a per-period rate."""
    pv = sum(coupon / (1 + rate_per_period) ** k for k in range(1, n + 1))
    return pv + fv / (1 + rate_per_period) ** n


def exact_ytm(price=PV, coupon=PERIOD_COUPON, fv=FV, n=PERIODS, tol=1e-12):
    """Solve price = PV(cash flows) for the per-period IRR by bisection.

    Price is strictly decreasing in the discount rate, so bisection is safe.
    """
    lo, hi = -0.99, 10.0
    for _ in range(500):
        mid = (lo + hi) / 2
        if price_bond(mid, coupon, fv, n) > price:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return (lo + hi) / 2


def pct(x):
    return f"{100 * x:.4f}%"


def report():
    cy = current_yield()

    # As published: C = $2.50 (a semiannual cash flow), t = 2.5 (years).
    published = approximate_ytm(PERIOD_COUPON, FV, PV, YEARS)

    # Fix 1 -- keep t in years, so C must be the ANNUAL coupon.
    annual_basis = approximate_ytm(ANNUAL_COUPON, FV, PV, YEARS)

    # Fix 2 -- keep C semiannual, so t must be the number of PERIODS.
    # The result is a semiannual rate; double it for the bond-equivalent yield.
    per_period = approximate_ytm(PERIOD_COUPON, FV, PV, PERIODS)
    semi_basis = per_period * FREQ

    # Exact answer: the internal rate of return on the actual cash flows.
    y = exact_ytm()
    bey = y * FREQ                      # bond-equivalent (nominal annual) yield
    eay = (1 + y) ** FREQ - 1           # effective annual yield

    print("Bond: $100 par, $95.92 price, 5% coupon paid semiannually, 2.5 years\n")
    print(f"  Semiannual coupon payment      ${PERIOD_COUPON:.2f}")
    print(f"  Annual coupon payment          ${ANNUAL_COUPON:.2f}")
    print(f"  Periods to maturity            {PERIODS}\n")

    print(f"  Current yield                  {pct(cy)}")
    print(f"  YTM as published               {pct(published)}   <-- C semiannual, t in years")
    print(f"  YTM, approximation (annual)    {pct(annual_basis)}")
    print(f"  YTM, approximation (semi->BEY) {pct(semi_basis)}")
    print(f"  YTM, exact IRR (BEY)           {pct(bey)}")
    print(f"  YTM, exact IRR (effective)     {pct(eay)}\n")

    print(f"  Published error                {100 * (bey - published):.2f} pp "
          f"({10000 * (bey - published):.0f} bp too low)")
    print(f"  Approximation error            {10000 * (bey - annual_basis):+.1f} bp\n")

    # What price would actually yield 4.22%? Shows how far off the answer is.
    implied = price_bond(published / FREQ)
    print(f"  A {pct(published)} BEY implies a price of ${implied:.2f}, not ${PV:.2f}")


def self_test():
    """Assertions that pin every number quoted in the README."""
    cy = current_yield()
    published = approximate_ytm(PERIOD_COUPON, FV, PV, YEARS)
    annual_basis = approximate_ytm(ANNUAL_COUPON, FV, PV, YEARS)
    semi_basis = approximate_ytm(PERIOD_COUPON, FV, PV, PERIODS) * FREQ
    y = exact_ytm()
    bey = y * FREQ

    # The article's own intermediate figures check out.
    assert abs(PERIOD_COUPON - 2.50) < 1e-12
    assert abs(cy - 0.052127) < 1e-6, cy
    assert abs(published - 0.042180) < 1e-6, published

    # Both consistent readings of the formula agree exactly.
    assert abs(annual_basis - semi_basis) < 1e-12

    # The IRR solution reprices the bond to the quoted price.
    assert abs(price_bond(y) - PV) < 1e-9

    # The approximation is close; the published figure is not.
    assert abs(bey - annual_basis) < 0.0005            # within 5 bp
    assert bey - published > 0.02                      # off by > 200 bp

    # Structural check, price < par: coupon rate < current yield < YTM.
    assert PV < FV
    assert COUPON_RATE < cy < bey, (COUPON_RATE, cy, bey)

    # The published answer breaks that ordering -- which is how you spot it.
    assert not (COUPON_RATE < cy < published)

    print("\nself-test: all assertions passed")


if __name__ == "__main__":
    report()
    self_test()
