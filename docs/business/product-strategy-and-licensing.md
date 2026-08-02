# FinSight Product Strategy and Licensing-Safe Growth Plan

**Audience:** FinSight product, research, engineering, and compliance teams  
**Date:** 29 July 2026

## The recommendation in plain English

FinSight should become a simple research assistant for Philippine investors:

1. Find an important company announcement or financial-statement change.
2. Explain what it means in everyday language.
3. Show what the company may be worth using an industry-appropriate method.
4. Let the user try different assumptions.
5. Remind the user when something important changes.

The app should not feel like four separate tools. News brings people in, valuation gives them a reason to trust the app, AI explains the work, and watchlists/portfolios bring them back.

## How this fits the current FinSight system

`SYSTEM_ARCHITECTURE.md` shows that the repository already has the main building blocks:

- A browser-based research app that can run using saved data.
- An optional server service for user accounts and saved results.
- A PDF parser that keeps the financial-statement page and source label for each extracted number.
- Industry-specific valuation methods, including a bank model based on profit and book value.
- A working BDO process that turns financial statements into a reviewable valuation result.

This report therefore focuses on the user experience, product priorities, and business model. It does not repeat the file-by-file engineering map in `SYSTEM_ARCHITECTURE.md`.

## 1. Make valuation easy to understand

### What the user should see first

Show one clear card:

> **Estimated value:** PHP 150-200 per share  
> **Data used:** latest available filing  
> **Price comparison:** shown only when the price source is allowed  
> **Data quality:** medium  
> **Biggest value driver:** profit growth

Then explain the result in three steps:

```text
Numbers reported by the company -> assumptions -> estimated value
```

Every important number should have a small link to its financial-statement page. This makes the result easier to trust and easier to correct.

### Use simple words, but do not hide the method

Use these labels for beginners:

| Finance term | Simple explanation |
|---|---|
| Discounted cash flow | What future cash may be worth today. |
| Residual income | Profit left after charging the company for the shareholder money it uses. |
| Price-to-book | Share price compared with the accounting value of the company. |
| Discount rate | The return investors usually require for the risk taken. |
| Perpetual growth | The long-term growth assumption after the forecast period. |
| Sensitivity | How much the answer changes when an assumption changes. |

The formula and full details can remain available under “Show how this was calculated.” The first screen should use “estimated value,” not “buy” or “sell.”

### First-minute experience

1. Ask the user to select a familiar company.
2. Show the estimated-value card and the reason the chosen method fits that industry.
3. Show three facts from the filing: profit trend, balance-sheet risk, and the assumption with the biggest effect on value.
4. Let the user change one assumption and see the range move.
5. Offer “Save to watchlist” and “Alert me when the filing or estimate changes.”

## 2. Replace the weak market headline

“Overall movements in the market today” only reports a subtraction. A better summary answers four questions:

- Did more shares rise or fall?
- Which industries led or lagged?
- Were there important company announcements?
- Is there a verified reason for the move?

Example headlines:

- “More shares rose than fell today; services led the market.”
- “Financial companies gained while property companies lagged.”
- “The index was almost flat, but two watchlist companies released results.”
- “No verified company announcement explains the move yet.”

Use these displays when the data is licensed or otherwise permitted:

- rising / unchanged / falling share count;
- industry performance;
- index change;
- turnover or volume;
- a timeline of announcements, dividends, meetings, and trading halts.

The AI should separate **facts** from **possible explanations**. It must say “possible contributor” when it is making a connection and “no verified reason found” when there is no direct evidence.

PSE EDGE already publishes company announcements, financial reports, dividends, rights offerings, halts, and a market calendar. It is a practical starting point for a filing-focused product: [PSE EDGE](https://edge.pse.com.ph/) and [EDGE FAQ](https://edge.pse.com.ph/page/faqs.do).

## 3. Give people a reason to return

Financial statements arrive quarterly, but the app can still change between filings.

### Daily and weekly features

| Frequency | Useful update |
|---|---|
| Daily | New company announcements, dividend events, trading halts, and a short watchlist summary. |
| Weekly | “What changed in my watchlist?”, industry summary, upcoming events, and portfolio return breakdown. |
| Quarterly | New filing, updated model, old versus new estimate, and the assumptions that changed. |

The most valuable alerts are:

- a new filing or company announcement;
- a reported number changing the valuation;
- the estimated-value range moving by more than a chosen amount;
- a dividend, rights offering, meeting, or halt;
- a price level, only when the price source is permitted or supplied by the user.

### Social features

Start with private sharing, not a public stream of predictions.

Good features:

- share a company page with the filing pages and assumptions;
- share a watchlist with a friend or study group;
- leave a note beside a number;
- share a “what if” scenario without sharing a whole portfolio;
- create a private research group.

Avoid public leaderboards, unsupported buy/sell calls, and copy-trading prompts. They create moderation and market-conduct risks without necessarily improving research quality. Add a public community only after the evidence-sharing workflow is working.

## 4. Manual valuation calculator

Give users a simple “try different assumptions” tool. They should be able to change:

- sales or profit growth;
- profit margin;
- discount rate;
- long-term growth;
- dividend payout;
- return on shareholder money;
- comparison-company multiple.

Show a small table of results and label it clearly:

> “This is your scenario, not FinSight’s main estimate.”

Show the public inputs, the source page, the basic formula, and the result. Keep the internal tuning rules, exact comparison-company weights, data-cleanup rules, and special-case logic private. This protects the work while still letting users understand it.

## 5. Licensing-safe product design

PSE market data has different rights depending on whether it is real-time, delayed, or end-of-day. The PSE’s published policy says external redistribution of real-time market data requires a separate agreement: [PSE market-data policy](https://documents.pse.com.ph/wp-content/uploads/sites/15/2021/02/PSE_Non-Display_Usage_Policy_Guidelines_v1.0_June_1_2017.pdf).

| Feature | Safe early version |
|---|---|
| Live price screen | Use a licensed feed only after written permission; otherwise show delayed/end-of-day data or a user-entered price. |
| Historical prices | Use permitted data, derived returns, or a user-uploaded history. |
| Financial statements | Link to public filings, extract facts, and keep page-level source records. Respect website terms and storage limits. |
| News | Use official releases and links; avoid copying full articles. |
| Portfolio | Start with manual entries or broker-file upload. |
| AI explanations | Summarize sourced facts; label guesses; never invent a reason for a price move. |

“Derived value” does not automatically remove every licensing or copyright question. Confirm PSE, vendor, website, privacy, and consumer-protection terms before launch.

## 6. What should be built first

| Priority | Feature | Impact | Effort | Reason |
|---|---|---:|---:|---|
| 1 | Simple valuation card with source links | High | Medium | Makes the main feature understandable immediately. |
| 2 | Filing and announcement summary for each watchlist | High | Medium | Creates a regular reason to return. |
| 3 | Estimate-change alert and old-versus-new view | High | Medium | Makes quarterly updates feel important. |
| 4 | Market summary with industry context | High | Medium | Replaces a low-value price subtraction. |
| 5 | Saved investment idea and notes | High | Medium | Turns reading into a repeatable habit. |
| 6 | Try-different-assumptions tool | High | Medium | Gives users control without hiding the main estimate. |
| 7 | Portfolio return breakdown | Medium-High | Medium | Adds value between company filings. |
| 8 | Private research sharing | Medium | Medium | Adds collaboration without a risky public feed. |

Defer a large social network, live trading features, and expensive real-time infrastructure until the first features show strong repeat use.

## 7. What success should mean

Track simple measures:

- Did the user open a company?
- Did the user open a source page?
- Did the user save a company or investment idea?
- Did the user return after a filing alert?
- Did the user pay after the free trial?
- Did the user renew after three months?

For the 150-person beta, useful targets are:

- 90 users use the app meaningfully during the free month;
- 40 users complete more than one research task;
- 20 users pay after the trial;
- at least 70% of paid users remain after three months.

If users say the product is interesting but do not return or pay, the problem is probably not price alone. It may be unclear explanations, stale data, weak alerts, or no daily research habit.

## Final recommendation

FinSight should be the easiest place to answer:

> “What changed in this Philippine company, what might it be worth, and what evidence supports that answer?”

Keep the first screen simple, keep the source evidence visible, and build return visits around filings, alerts, saved investment ideas, and portfolio review. This matches the current parser and valuation architecture without repeating its technical details.

*This is a product recommendation, not legal, investment, or regulatory advice.*
