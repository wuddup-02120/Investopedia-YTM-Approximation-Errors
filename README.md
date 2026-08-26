# A unit mismatch in Investopedia's yield-to-maturity example

Investopedia's article [*Yield to Maturity (YTM): What It Is, Why It Matters, Formula*](https://www.investopedia.com/terms/y/yieldtomaturity.asp)
works a numerical example that mixes a **semiannual** cash flow with a maturity measured in
**years**. The published answer, 4.22%, is roughly **258 basis points too low**, and it is
low enough to be structurally impossible for the bond described.

Everything below is reproducible with `python ytm_check.py` (standard library only).

---

## The passage as published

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

*Retrieved 2026-08-26. Emphasis and formatting mine; arithmetic as published.*

## The error

The approximation formula

$$\text{YTM} \approx \frac{C + \dfrac{FV - PV}{t}}{\dfrac{FV + PV}{2}}$$

has one requirement that the article never states: **`C` and `t` must be expressed on the
same time base.** The numerator adds a coupon payment to an amortized capital gain, so both
terms have to be "per unit of time" in the *same* unit. Either

- `C` is the **annual** coupon and `t` is the number of **years**, or
- `C` is the **per-period** coupon and `t` is the number of **periods**.

The article substitutes `C = $2.50` — the coupon received *every six months* — while setting
`t = 2.5` **years**. So the numerator adds a half-year's coupon income to a full year's
amortization. The coupon term is understated by a factor of two, which is where the missing
yield went.

Fixing either input restores consistency, and both fixes agree:

| Reading | Substitution | Result |
| --- | --- | --- |
| As published | `C = $2.50`, `t = 2.5` | **4.2180%** — mixed bases |
| Annual basis | `C = $5.00`, `t = 2.5` years | **6.7701%** |
| Semiannual basis | `C = $2.50`, `t = 5` periods | 3.3851% per period → **6.7701%** BEY |

## Why the answer is impossible on its face

You do not need to redo the arithmetic to know 4.22% is wrong. For a bond trading **below
par**, the yield ordering is fixed:

$$\text{coupon rate} < \text{current yield} < \text{YTM}$$

The buyer collects the coupon *and* a capital gain as the price pulls to par at maturity, so
YTM has to exceed current yield. The article computes the current yield itself two paragraphs
earlier:

- coupon rate = **5.00%**
- current yield = \$5.00 ÷ \$95.92 = **5.2127%** (the article's "5.21%")
- published YTM = **4.2180%**

`5.2127% < 5.00%` is false and `4.2180% > 5.2127%` is false — the published figure sits below
both, which only ever happens on a bond bought at a **premium**. Running the published yield
backward through a discounted-cash-flow pricing makes that concrete: a 4.2180% bond-equivalent
yield on these cash flows implies a price of **\$101.84**, not the \$95.92 the example
stipulates.

The article also frames the current yield as "the value to which investors compare the next
calculations" — so the comparison it sets up is exactly the one its own answer fails.

## What the answer should be

The approximation is only ever an approximation; the true YTM is the internal rate of return
on the actual cash flows. Discounting five semiannual payments of \$2.50 plus \$100 of
principal:

$$95.92 = \sum_{k=1}^{5}\frac{2.50}{(1+y)^k} + \frac{100}{(1+y)^5}$$

| Measure | Value |
| --- | --- |
| Per-period (semiannual) IRR | 3.4011% |
| **Bond-equivalent yield (2 × semiannual)** | **6.8022%** |
| Effective annual yield | 6.9179% |
| Approximation, done consistently | 6.7701% |
| Published figure | 4.2180% |

The approximation formula lands within **3.2 bp** of the exact answer here — it does its job
fine. The published figure misses by **258 bp**.

## A note on the setup

"Pays a semi-annual coupon of 5%" is ambiguous in isolation: it could mean 5% annually paid in
two installments, or 5% every six months. The article's own numbers settle it — it computes
the payment as `(5% × $100) ÷ 2 = $2.50` and the current yield as `$5.00 ÷ $95.92` — so 5% is
the annual rate. That reading is used throughout here. It is worth naming only because the
loose phrasing is what makes the subsequent unit slip easy to miss.

## Reproducing

```
python ytm_check.py
```

No dependencies. The script prints the comparison table above and then runs a self-test that
asserts every figure quoted in this README, including the price-below-par yield ordering and
the fact that the published answer violates it.

## Scope

This repository documents **one** error in **one** worked example. It is not an audit of the
article, which I could not retrieve programmatically, nor a claim about Investopedia's material
generally. The definition of YTM given in the article and the approximation formula itself are
both stated correctly; the mistake is confined to the substitution step.
