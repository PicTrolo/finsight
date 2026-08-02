# Philippine Stock Exchange (PSE) Subsector Company List

## Purpose

This document lists the PSE subsectors used by the valuation engine and representative publicly listed companies commonly associated with each subsector.

The list is intended as an implementation reference, not as a permanent or exhaustive directory. Companies may be listed, delisted, suspended, transferred, or reclassified. The application should treat the official PSE/EDGE company directory as the authoritative source and refresh classifications periodically.

Official references:

- [PSE EDGE Company Directory](https://edge.pse.com.ph/companyDirectory/search.ax)
- [PSE Sector Classification Guide](https://documents.pse.com.ph/wp-content/uploads/sites/15/2022/01/PSE-Sector-Classification-Guide.pdf)

## Subsector List

| PSE subsector | Representative listed companies / tickers | Typical modeling note |
|---|---|---|
| Banks | BDO Unibank (BDO), Bank of the Philippine Islands (BPI), Metropolitan Bank & Trust (MBT), Security Bank (SECB), EastWest (EW), UnionBank (UBP), Philippine National Bank (PNB), China Banking (CHIB), Asia United Bank (AUB), Bank of Commerce (BCOM), Philippine Business Bank (PBB), PSBank (PSB) | Use P/B, residual income, DDM, and P/E. Focus on ROE, capital, asset quality, and book value. |
| Other Financial Institutions | Philippine Stock Exchange (PSE), COL Financial (COL), National Reinsurance (NRCP), First Abacus Financial Holdings (FAF), and other listed insurers, finance companies, and investment firms | Use P/B, P/E, DDM, residual income, or EV-based models depending on the business type. |
| Electricity, Energy, Power & Water | Aboitiz Power (AP), ACEN (ACEN), Manila Electric (MER), First Gen (FGEN), Energy Development (EDC), Semirara Mining and Power (SCC), SPC Power (SPC) | Use DCF, EV/EBITDA, EV/MW, and asset-based checks. Separate regulated, generation, and renewable businesses where possible. |
| Food, Beverage & Tobacco | Jollibee Foods (JFC), Universal Robina (URC), Century Pacific Food (CNPF), Monde Nissin (MONDE), RFM (RFM), San Miguel Food and Beverage (FB) | Use P/E, EV/EBITDA, DCF, and price-to-sales. Focus on volume, margins, brands, and input costs. |
| Construction, Infrastructure & Allied Services | DMCI Holdings (DMCI), Megawide (MWIDE), EEI (EEI), D.M. Wenceslao (DMW), IRC Properties and related infrastructure issuers | Use DCF, EV/EBITDA, order-book analysis, and asset-based methods. |
| Chemicals | D&L Industries (DNL), SBS Philippines (SBS), Chemrez Technologies (COAT) | Use P/E, EV/EBITDA, EV/Sales, and DCF. Focus on volume, spreads, and raw-material costs. |
| Other Industrials | International Container Terminal Services (ICT), Lepanto Consolidated-related industrial holdings, First Philippine Holdings (FPH), and other manufacturing or industrial issuers | Use EV/EBITDA, DCF, P/E, and asset-based checks according to the company’s operating profile. |
| Holding Firms | SM Investments (SM), Ayala Corporation (AC), Alliance Global (AGI), GT Capital (GTCAP), JG Summit (JGS), LT Group (LTG), Cosco Capital (COSCO) | Use SOTP as the primary framework. Apply a holding-company discount and value major subsidiaries separately. |
| Property | Ayala Land (ALI), SM Prime (SMPH), Robinsons Land (RLC), Megaworld (MEG), Filinvest Land (FLI), DMCI Homes/DMCI property entities, Cebu Landmasters (CLI), Vista Land (VLL) | Use NAV/P-NAV, DCF, EV/EBITDA, P/E, and rental or occupancy metrics. |
| Media | ABS-CBN (ABS), GMA Network (GMA7) | Use DCF, EV/EBITDA, P/E, and revenue-per-audience or advertising metrics where available. |
| Telecommunications | PLDT (TEL), Globe Telecom (GLO), Converge ICT (CNVRG), DITO CME (DITO) | Use DCF, EV/EBITDA, EV/subscriber, and EV/Sales. Focus on subscribers, ARPU, churn, CapEx, and leverage. |
| Information Technology | Xurpas (X), Cirtek Holdings (TECH), Ionics (ION), and other technology-focused issuers | Use DCF, EV/Sales, EV/EBITDA, and P/E when earnings are reliable. Use revenue or asset methods for early-stage firms. |
| Transportation Services | Cebu Air (CEB), PAL Holdings (PAL), 2GO Group (2GO), Asian Terminals (ATI), Chelsea Logistics (C) | Use DCF, EV/EBITDA, EV/seat, EV/fleet, or EV/volume depending on the business. |
| Hotel & Leisure | Bloomberry Resorts (BLOOM), PH Resorts (PHR), Philippine Leisure and Recreation (PLC), and other hotel or leisure issuers | Use DCF, EV/EBITDA, EV/room, occupancy, ADR, and gaming-specific metrics where applicable. |
| Education | STI Education Systems (STI), Centro Escolar University (CEU), and other listed education companies where applicable | Use DCF, P/E, EV/EBITDA, EV/student, enrollment, tuition, and capacity metrics. |
| Other Services | A diverse group of service businesses, including logistics, utilities, healthcare, and business-service issuers | Do not rely on one automatic model. First identify the operating business, then select the closest model family. |
| Mining | Nickel Asia (NIKL), Philex Mining (PX), Global Ferronickel (FNI), Lepanto Consolidated (LC), Marcventures (MARC), Abra Mining (AR), Semirara Mining (SCC) | Use reserve/resource NAV, DCF, EV/EBITDA, EV/reserve, and commodity-price scenarios. |
| Oil | Petron (PCOR), Pilipinas Shell (SHLPH), Phoenix Petroleum (PNX), Philippine Energy Development (PERC), Oriental Petroleum (OPM) | Use DCF, EV/EBITDA, EV/Sales, and asset or reserve methods. Distinguish refining, fuel distribution, and exploration. |
| Small, Medium & Emerging Board | Various SME-board issuers, including companies such as D.M. Wenceslao (DMW) and other qualifying smaller issuers | This is a listing board rather than a homogeneous industry. Select models based on the company’s actual business. |
| Electrical Components & Equipment | Integrated Micro-Electronics (IMI), Cirtek Holdings (TECH), Ionics (ION), and other electronics or equipment manufacturers | Use EV/EBITDA, P/E, EV/Sales, DCF, and cycle-adjusted scenarios. Focus on utilization, orders, margins, and CapEx. |
| Casinos & Gaming | Bloomberry Resorts (BLOOM), DFNN (DFNN), Philippine Leisure and Recreation (PLC), PH Resorts (PHR) | Use DCF, EV/EBITDA, EV/room, EV/gaming position, GGR, EBITDA margin, and regulatory assumptions. |
| Retail | Puregold Price Club (PGOLD), Robinsons Retail (RRHI), SSI Group (SSI), Metro Retail Stores (MRSGI), Wilcon Depot (WLCON), AllDay Marts (ALLDY) | Use P/E, EV/EBITDA, EV/Sales, DCF, same-store sales, gross margin, and inventory metrics. |
| ETF – Equity | First Metro Philippine Equity Exchange Traded Fund (FMETF) | Use market-price/NAV comparison, underlying portfolio NAV, tracking error, fees, and liquidity. |

## How the Valuation Engine Should Use This List

The subsector should determine the company’s default valuation framework, not dictate the final result automatically.

1. Identify the company’s current PSE subsector.
2. Assign the default primary and supporting models for that subsector.
3. Populate the models with company-specific financial statements, share count, market price, debt, cash, growth, margins, and operating metrics.
4. Run validation checks for missing data, negative earnings, unusual leverage, conglomerate structures, and business-model exceptions.
5. Use an override or lower-confidence result when the company does not fit the normal subsector pattern.

## Important Limitations

- Representative companies are examples, not a complete current listing roster.
- A company’s PSE subsector reflects its principal business, but some companies operate across several industries.
- Holding firms, conglomerates, mining companies, SMEs, and companies with unusual capital structures frequently require company-level overrides.
- The application should store the classification date and source for every company so historical valuations remain auditable.
