"""
Reproduces and corrects the yield-to-maturity worked example published by
Investopedia in "Yield to Maturity (YTM): What It Is, Why It Matters, Formula"
(https://www.investopedia.com/terms/y/yieldtomaturity.asp), retrieved 2026-08-26.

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


# --------------------------------------------------------------------------
# Core calculations
# --------------------------------------------------------------------------

def current_yield(annual_coupon=ANNUAL_COUPON, price=PV):
    """Annual cash flow / market price."""
    return annual_coupon / price


def approximate_ytm(coupon, fv, pv, t):
    """The "bond-yield" approximation the article uses:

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


# --------------------------------------------------------------------------
# Finding 1 -- the unit mismatch
# --------------------------------------------------------------------------

def report_unit_mismatch():
    cy = current_yield()

    # As published: C = $2.50 (a semiannual cash flow), t = 2.5 (years).
    published = approximate_ytm(PERIOD_COUPON, FV, PV, YEARS)

    # Fix 1 -- keep t in years, so C must be the ANNUAL coupon.
    annual_basis = approximate_ytm(ANNUAL_COUPON, FV, PV, YEARS)

    # Fix 2 -- keep C semiannual, so t must be the number of PERIODS.
    # The result is a semiannual rate; double it for the bond-equivalent yield.
    semi_basis = approximate_ytm(PERIOD_COUPON, FV, PV, PERIODS) * FREQ

    y = exact_ytm()
    bey = y * FREQ                      # bond-equivalent (nominal annual) yield
    eay = (1 + y) ** FREQ - 1           # effective annual yield

    print("=" * 70)
    print("FINDING 1  Unit mismatch in the worked example")
    print("=" * 70)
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

    implied = price_bond(published / FREQ)
    print(f"  A {pct(published)} BEY implies a price of ${implied:.2f}, not ${PV:.2f}")
    print("  -- the published yield is only consistent with a PREMIUM bond.\n")


# --------------------------------------------------------------------------
# Finding 2 -- the trial-and-error procedure
# --------------------------------------------------------------------------

def article_trial(guess_rate):
    """What the article actually does when it "tries" a rate.

    It replaces the bond's contractual coupon payment with one derived from the
    GUESSED rate -- (guess x FV) / FREQ -- and leaves everything else alone.
    That computes the approximate YTM of a DIFFERENT bond: one carrying a
    `guess_rate` coupon, priced at $95.92. The actual bond's coupon is fixed at
    $2.50 by contract and is not a free variable.
    """
    return approximate_ytm(guess_rate * FV / FREQ, FV, PV, YEARS)


def article_criterion_crossing():
    """Solve for the rate at which the article's own stopping rule fires.

    The article brackets by comparing its formula output to the CURRENT YIELD.
    Setting article_trial(c) == current_yield and solving for c gives the rate
    that rule actually converges on.
    """
    cy = current_yield()
    return (cy * ((FV + PV) / 2) - (FV - PV) / YEARS) / (FV / FREQ)


def report_trial_procedure():
    cy = current_yield()
    bey = exact_ytm() * FREQ

    print("=" * 70)
    print("FINDING 2  The trial-and-error procedure varies the wrong input")
    print("=" * 70)
    print("The article iterates by changing C, the coupon payment. But C is fixed")
    print("by the bond's terms. Each trial prices a different bond.\n")
    print(f"    guess    C used   formula out   vs current yield {pct(cy)}")
    for guess in (0.05, 0.06, 0.07, 0.069, 0.0695):
        out = article_trial(guess)
        flag = "ABOVE" if out > cy else "below"
        print(f"   {100 * guess:6.2f}%  ${guess * FV / FREQ:7.2f}   {pct(out):>11}   {flag}")

    print("\n  The 5%, 6% and 7% rows reproduce the article's 4.22%, 4.73% and")
    print("  5.24% exactly -- the arithmetic is fine, the method is not.\n")

    crossing = article_criterion_crossing()
    print("  The article's stopping rule is: formula output == current yield.")
    print(f"  Followed to convergence, that rule lands on   {pct(crossing)}")
    print(f"  The true yield to maturity is                 {pct(bey)}")
    print(f"  Gap                                           "
          f"{10000 * (crossing - bey):+.0f} bp\n")
    print("  So the 6%-7% bracket the article announces contains the right answer")
    print("  by coincidence. Its own criterion converges to about 6.95%.\n")

    print("-" * 70)
    print("The correct procedure: discount the ACTUAL cash flows, compare to price")
    print("-" * 70)
    print(f"    trial BEY    model price   vs market ${PV:.2f}")
    for trial in (0.06, 0.065, 0.068, 0.069, 0.07):
        p = price_bond(trial / FREQ)
        flag = "too high" if p > PV else "too low"
        print(f"    {100 * trial:8.1f}%   ${p:10.4f}   {flag}")

    print("\n  The article's own $98 and $95 figures for 6% and 7% match this")
    print(f"  method (${price_bond(0.03):.2f}, ${price_bond(0.035):.2f}), as does its final")
    print(f"  6.8% answer (${price_bond(0.034):.4f}). It reaches the right number by a")
    print("  method it never actually describes.\n")


# --------------------------------------------------------------------------
# Self-test: pins every figure quoted in the README
# --------------------------------------------------------------------------

def self_test():
    cy = current_yield()
    published = approximate_ytm(PERIOD_COUPON, FV, PV, YEARS)
    annual_basis = approximate_ytm(ANNUAL_COUPON, FV, PV, YEARS)
    semi_basis = approximate_ytm(PERIOD_COUPON, FV, PV, PERIODS) * FREQ
    y = exact_ytm()
    bey = y * FREQ

    # -- The article's own intermediate figures check out.
    assert abs(PERIOD_COUPON - 2.50) < 1e-12
    assert abs(cy - 0.052127) < 1e-6, cy
    assert abs(published - 0.042180) < 1e-6, published

    # -- Both consistent readings of the formula agree exactly.
    assert abs(annual_basis - semi_basis) < 1e-12

    # -- The IRR solution reprices the bond to the quoted price.
    assert abs(price_bond(y) - PV) < 1e-9

    # -- The approximation is close; the published figure is not.
    assert abs(bey - annual_basis) < 0.0005            # within 5 bp
    assert bey - published > 0.02                      # off by > 200 bp

    # -- Structural check, price < par: coupon rate < current yield < YTM.
    assert PV < FV
    assert COUPON_RATE < cy < bey, (COUPON_RATE, cy, bey)

    # -- The published answer breaks that ordering -- which is how you spot it.
    assert not (COUPON_RATE < cy < published)

    # -- ...and is only consistent with a price above par.
    assert price_bond(published / FREQ) > FV

    # -- Finding 2: the article's 6% and 7% trials reproduce exactly.
    assert abs(article_trial(0.06) - 0.047285) < 1e-6, article_trial(0.06)
    assert abs(article_trial(0.07) - 0.052389) < 1e-6, article_trial(0.07)
    assert abs(article_trial(0.05) - published) < 1e-12

    # -- Its stopping rule converges well away from the true yield.
    crossing = article_criterion_crossing()
    assert abs(crossing - 0.069487) < 1e-6, crossing
    assert crossing > bey
    assert 0.0010 < crossing - bey < 0.0020

    # -- The bracket is right, but only by coincidence.
    assert 0.06 < bey < 0.07

    # -- The DCF figures the article switches to are correct.
    assert abs(price_bond(0.03) - 97.71) < 0.01       # its "$98" at 6%
    assert abs(price_bond(0.035) - 95.48) < 0.01      # its "$95"  at 7%
    assert abs(price_bond(0.034) - PV) < 0.01         # its "6.8%" answer

    print("self-test: all assertions passed")


if __name__ == "__main__":
    report_unit_mismatch()
    report_trial_procedure()
    self_test()
