# Errors in Investopedia's yield-to-maturity worked example

Investopedia's article [*Yield to Maturity (YTM): What It Is, Why It Matters, Formula*](https://www.investopedia.com/terms/y/yieldtomaturity.asp)
works a numerical example that mixes a **semiannual** cash flow with a maturity measured in
**years**. The published answer, 4.22%, is about **258 basis points too low**, and it is low
enough to be structurally impossible for the bond described.

Reading further, the error is not isolated. The trial-and-error procedure that follows
iterates on the wrong variable and converges against the wrong target, and the article then
switches, without acknowledgment, to a different and correct method that it never explains.

Every figure below is reproducible with `python ytm_check.py` (standard library only).

---

## Finding 1 — the substitution mixes time bases

### As published

> Imagine an investor holds a bond whose par value is \$100. The bond:
>
> - It is priced at a discount of \$95.92
> - Matures in 30 months (2.5 years)
> - Pays a semi-annual coupon of 5%
>
> [...] Every six months (semi-annually), the bondholder receives a coupon payment of
> ( 5% x \$100 ) ÷ 2 = \$2.50. Next, we incorporate this data into the formula
> (30 months = 2.5 years):
>
> YTM = [ C + (FV - PV) ÷ t ] ÷ [ (FV + PV) ÷ 2 ]
>
> YTM = [ \$2.50 + (\$100 - \$95.92) ÷ 2.5 ] ÷ [ (\$100 + \$95.92) ÷ 2 ]
> YTM = [ \$2.50 + \$4.08 ÷ 2.5 ] ÷ [ \$195.92 ÷ 2 ]
> YTM = [ \$2.50 + \$1.632 ] ÷ [ \$97.96 ]
> YTM = [ \$4.132 ] ÷ [ \$97.96 ]
> YTM = .0422, or 4.22%

*Retrieved 2026-08-26. Arithmetic as published.*

### The error

The approximation

$$\text{YTM} \approx \frac{C + \dfrac{FV - PV}{t}}{\dfrac{FV + PV}{2}}$$

requires that **`C` and `t` be expressed on the same time base.** The numerator adds a coupon
payment to an amortized capital gain, so both terms must be "per unit of time" in the *same*
unit. Either

- `C` is the **annual** coupon and `t` is the number of **years**, or
- `C` is the **per-period** coupon and `t` is the number of **periods**.

The article substitutes `C = $2.50` — the coupon received *every six months* — while setting
`t = 2.5` **years**. The numerator adds half a year's coupon income to a full year's
amortization. The coupon term is understated by a factor of two.

The article's own variable list settles which fix was intended. Directly beneath the formula
it defines:

> - C = Coupon Payment
> - FV = Face Value
> - PV = Present Value/Current Price
> - **t = Years to Maturity**

With `t` declared in years, `C` must be the annual coupon payment of \$5.00. Correcting either
input gives the same answer:

| Reading | Substitution | Result |
| --- | --- | --- |
| As published | `C = $2.50`, `t = 2.5` | **4.2180%** — mixed bases |
| Annual basis | `C = $5.00`, `t = 2.5` years | **6.7701%** |
| Semiannual basis | `C = $2.50`, `t = 5` periods | 3.3851% per period → **6.7701%** BEY |

### Why the answer is impossible on its face

You do not need to redo the arithmetic to know 4.22% is wrong. For a bond trading **below
par**, the yield ordering is fixed:

$$\text{coupon rate} < \text{current yield} < \text{YTM}$$

The buyer collects the coupon *and* a capital gain as the price pulls to par, so YTM must
exceed current yield. The article computes the current yield itself two paragraphs earlier:

- coupon rate = **5.00%**
- current yield = \$5.00 ÷ \$95.92 = **5.2127%** (the article's "5.21%")
- published YTM = **4.2180%**

The published figure sits below both, which only happens on a bond bought at a **premium**.
Running it backward through a discounted-cash-flow pricing makes that concrete: a 4.2180%
bond-equivalent yield on these cash flows implies a price of **\$101.84**, not the \$95.92 the
example stipulates.

The article states this constraint itself, in a highlighted "Fast Fact" box:

> A bond priced below par, called a discount bond, has a coupon rate **lower** than the
> realized interest rate.

And elsewhere:

> To calculate YTM on a bond priced below par, investors plug in various annual interest rates
> **higher than the coupon rate** [...]

Both rules are correct. The worked example violates both.

### What the answer should be

The approximation is only ever an approximation; the true YTM is the internal rate of return
on the actual cash flows — five semiannual payments of \$2.50 plus \$100 of principal:

$$95.92 = \sum_{k=1}^{5}\frac{2.50}{(1+y)^k} + \frac{100}{(1+y)^5}$$

| Measure | Value |
| --- | --- |
| Per-period (semiannual) IRR | 3.4011% |
| **Bond-equivalent yield (2 × semiannual)** | **6.8022%** |
| Effective annual yield | 6.9179% |
| Approximation, done consistently | 6.7701% |
| Published figure | 4.2180% |

The approximation lands within **3.2 bp** of the exact answer. The published figure misses by
**258 bp**.

---

## Finding 2 — the trial-and-error procedure iterates on the wrong variable

Having produced an impossible result, the article notices the contradiction and misreads it:

> This bond's YTM is less than its coupon rate, so the next step is to estimate rates to learn
> what its YTM is. Here, we'll use 6%, so the coupon payment would be ( 6% x \$100 ) ÷ 2 = \$3.00.

A YTM below the coupon rate on a discount bond is not a prompt to iterate — by the article's
own Fast Fact, it is proof of an arithmetic error. The article treats it as a routine starting
condition.

Worse is what "trying 6%" means here. The article substitutes the **guessed rate** in place of
the bond's **contractual coupon payment**:

> - YTM = [ \$3.00 + (\$100 - \$95.92) ÷ 2.5 ] ÷ [ (\$100 + \$95.92) ÷ 2 ] [...] **4.73%**
> - YTM = [ \$3.50 + (\$100 - \$95.92) ÷ 2.5 ] ÷ [ (\$100 + \$95.92) ÷ 2 ] [...] **5.24%**

But `C` is fixed at \$2.50 by the bond's terms. It is not a free variable. Replacing it with
\$3.00 computes the approximate YTM of a **different bond** — one carrying a 6% coupon, priced
at \$95.92. Each "trial" evaluates a security that does not exist in the example.

In legitimate trial-and-error, the guessed rate enters as the **discount rate** applied to the
bond's actual, unchanged cash flows. The article never does this.

### The convergence criterion targets the wrong quantity

> Because 7% has a YTM of more than the current yield and 6% results in less than the current
> yield of 5.21%, we know the rate is between 6% and 7%.

Trial-and-error for YTM converges on the **market price**. The article converges on the
**current yield** — a quantity that carries no information about where the true YTM sits.

The bracket it announces happens to be correct, but not for the stated reason. Solving the
article's own stopping rule — *find the rate at which the formula output equals the current
yield* — gives:

| | |
| --- | --- |
| Where the article's criterion actually converges | **6.9487%** |
| True yield to maturity | **6.8022%** |
| Gap | **+15 bp** |

Followed to the finer increments the article goes on to recommend, its method would settle
near 6.9%–7.0%, not 6.8%. The `[6%, 7%]` bracket is a coincidence of two errors — an
understated coupon term and a mistargeted criterion — landing on either side of the answer.

### The article then switches methods without saying so

> Taking the interest rate up by one and two percentage points to 6% and 7% yields bond prices
> of \$98 and \$95, respectively. [...] The present value of this bond is equal to \$95.92 when
> the YTM is at 6.8%.

This is the correct method: discount the actual cash flows at trial rates and compare to the
market price. The figures check out —

| Trial BEY | Model price | Article |
| --- | --- | --- |
| 6.0% | \$97.7101 | "\$98" ✓ |
| 6.8% | \$95.9249 | "\$95.92" ✓ |
| 7.0% | \$95.4849 | "\$95" ✓ |

— and **6.8% is the right answer**, matching the 6.8022% IRR to the precision quoted.

But nothing in the preceding four paragraphs produced these prices. The approximation formula
cannot generate them; it returns a yield, not a price. The article arrives at a correct result
via a method it never describes, immediately after walking the reader through one that does
not work. A reader following the printed steps cannot reproduce the printed answer.

Both promised exhibits are also absent from the page: "the chart indicates that the interest
rate is between 6% and 7%" and "calculated bond prices are as follows" are each followed by no
chart and no table. The page contains zero table elements and one decorative illustration.

---

## Secondary issues

**The reinvestment assumption is stated three times, once incorrectly.** The article's own
definition and conclusion are right:

> YTM assumes the bond is held until maturity and that all interest payments are reinvested at
> the same yield. *(intro)*
>
> YTM assumes that all coupon payments are reinvested at a yield equal to the YTM. *(Bottom Line)*

The body contradicts both:

> Calculations of YTM assume that all coupon payments are reinvested at the same rate as the
> bond's **current yield**.

YTM's implicit reinvestment rate is the YTM, not the current yield.

**YTM versus current yield is not a valuation signal.** From the FAQ:

> If the YTM is higher than the current yield, it might be undervalued, indicating a possible
> buy opportunity. If the YTM is lower than the current yield, it might indicate the bond is
> overvalued and could be sold.

The sign of `YTM − current yield` is determined entirely by whether the bond trades below or
above par. Every discount bond has YTM > current yield; every premium bond has YTM < current
yield. The comparison is an arithmetic identity of the price relative to par, and says nothing
about whether the bond is cheap or rich — which requires comparison to *other* bonds of
similar risk and duration.

**Minor.** A dollar coupon payment is labeled a yield: "Next, we'll try 7%, with a YTM of
( 7% x \$100 ) / 2 = \$3.50." A result reads ".0473. or 4.73%". And "the coupon rate is the
total amount the bond pays in income to the bondholder" describes a rate as an amount, one
sentence before defining it correctly.

**Ambiguous setup.** "Pays a semi-annual coupon of 5%" could mean 5% annually in two
installments or 5% every six months. The article's own numbers settle it — the payment is
`(5% × $100) ÷ 2 = $2.50` and the current yield is `$5.00 ÷ $95.92` — so 5% is the annual
rate, and that reading is used throughout here. It is worth naming only because the loose
phrasing is what makes the subsequent unit slip easy to miss.

---

## Reproducing

```
python ytm_check.py
```

No dependencies. The script prints both findings and then runs a self-test asserting every
figure quoted in this README — including that the published answer violates the discount-bond
yield ordering, that the article's 4.73% and 5.24% trials reproduce exactly, and that its
stopping rule converges 15 bp away from the true yield.

## Scope and method

The article was retrieved on 2026-08-26 and analyzed from its published text. Passages are
quoted only as needed to identify each error; the full article is not reproduced or
redistributed here.

This documents errors in one article's worked example and the reasoning around it. It is not a
claim about Investopedia's material generally. The article's *definition* of YTM is correct,
the approximation formula is stated correctly, the variable list is correct, the Fast Fact on
discount and premium bonds is correct, and the final 6.8% answer is correct. The failures are
in the substitution step, the iteration procedure that follows, and the gap between the method
described and the method that produced the answer.
