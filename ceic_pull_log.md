# CEIC Data Pull Replication Log

**Pull date:** 2026-04-07
**Method:** CDMNext browser extraction (DOM scraping via Chrome extension)
**Output:** `CEIC_Data_Pull.xlsx` (organized by CLM category) + `ceic_clm_data.csv` (raw)
**Note:** Python API token returned `UNSUBSCRIBED_SERIES` for all series despite China Premium + Global Premium subscription. CEIC contact notified. Data extracted from CDMNext web interface as workaround.

## Series Extracted (14 series, 3,146 observations)

### Trade Flows (CLM: Market Access Tool Depreciation)
| CEIC ID | Series Name | Unit | Freq | Obs | Date Range |
|---------|------------|------|------|-----|------------|
| 352660201 | CN: Export FOB: Revised | RMB mn | Monthly | 170 | 2012-01 to 2026-02 |
| 352660401 | CN: Trade Balance: Revised | RMB mn | Monthly | 170 | 2012-01 to 2026-02 |
| 389727017 | CN: Export: North America: United States | RMB mn | Monthly | 146 | 2013-11 to 2026-02 |
| 521894727 | CN: Export: ytd: ASEAN | USD mn | Monthly | 242 | 2005-12 to 2026-02 |
| 521894747 | CN: Export: ytd: EU | USD mn | Monthly | 242 | 2005-12 to 2026-02 |
| 41899501 | US: Imports CIF: China | USD mn | Monthly | 362 | 1996-01 to 2026-02 |
| 41366701 | US: Exports FAS: China | USD mn | Monthly | 494 | 1985-01 to 2026-02 |

**CLM usage:** China exports to U.S. / total exports = Hirschman dependency ratio. Declining share = U.S. tariff leverage depreciating. ASEAN/EU growth quantifies trade diversion.

### Mineral Exports (CLM: Denial Tool Depreciation)
| CEIC ID | Series Name | Unit | Freq | Obs | Date Range |
|---------|------------|------|------|-----|------------|
| 321855101 | CN: Export: RE Ore/Metal/Compound (Volume) | Ton | Monthly | 170 | 2012-01 to 2026-02 |
| 509606997 | CN: Export HS8: Wrought Gallium (kg) | kg th | Monthly | 131 | 2015-01 to 2026-02 |
| 52964301 | CN: NFM Export: Germanium & Articles | USD mn | Monthly | 265 | 2004-01 to 2026-02 |

**CLM usage:** Monthly data captures the July 2023 Ga/Ge controls cliff (97% gallium export drop) and ongoing RE export control impacts. Key for depreciation rate estimation.

### Minerals Production (CLM: Leverage Magnitude)
| CEIC ID | Series Name | Unit | Freq | Obs | Date Range |
|---------|------------|------|------|-----|------------|
| 43792601 | USGS: Production: CN: Rare Earths REO | MT | Yearly | 33 | 1993 to 2025 |

**CLM usage:** Numerator for market share calculations. Divide by world totals for leverage magnitude.

### Investment (CLM: OISP Context)
| CEIC ID | Series Name | Unit | Freq | Obs | Date Range |
|---------|------------|------|------|-----|------------|
| 8013301 | CN: FDI Utilized: ytd: Total | USD mn | Monthly | 319 | 2000-01 to 2026-02 |

**CLM usage:** Declining FDI tracks decoupling effect of OISP + geopolitical tensions.

### Tariff Blowback
| CEIC ID | Series Name | Unit | Freq | Obs | Date Range |
|---------|------------|------|------|-----|------------|
| 52661601 | US: Import Price Index: China | Dec2003=100 | Monthly | 266 | 2003-12 to 2026-02 |

**CLM usage:** Rising index = tariff pass-through to U.S. consumers. Key blowback cost measure.

### Macro Context
| CEIC ID | Series Name | Unit | Freq | Obs | Date Range |
|---------|------------|------|------|-----|------------|
| 369703417 | CN: GDP | RMB bn | Quarterly | 136 | 1992-03 to 2025-12 |

## Series Not Yet Extracted (pending API fix or future browser pulls)

| CEIC ID | Series Name | Priority |
|---------|------------|----------|
| 410487397 | CN: Gallium Production (USGS) | High |
| 301489004 | CN: Germanium Production (USGS) | High |
| 43787201 | CN: Antimony Production (USGS) | High |
| 43791801 | CN: Graphite Production (USGS) | High |
| 321854101 | CN: RE Export Value (USD mn) | Medium |
| 160747101 | CN: RE Total Export (tons) | Medium |
| 145756701 | CN: Germanium Oxide Export (tons) | Medium |
| 143300101 | CN: Outward Direct Investment | Medium |
| 307496001 | CN: ODI YTD | Medium |
| 124251301 | CN: ODI to U.S. | Medium |
| 403707767 | CN: VC Paid-in Scale | Medium |
| 274748502 | US Tariff Rate Weighted Mean | Medium |
| 477710547 | CN: GERD R&D Expenditure | Low |
| 477700397 | CN: BERD | Low |
| 680068407 | World RE Reserves (USGS) | Low |

## API Token Issue (for CEIC contact)

**Error:** `{"code": "UNSUBSCRIBED_SERIES", "message": "Your current subscriptions do not include the '352660201' series.", "status": 403}`

All series show `subscribed: False` in search metadata. `get_subscriptions` endpoint returns 504 Gateway Timeout. Token authenticates successfully for search/browse but carries no subscription entitlements for data download. Need API token linked to institutional China Premium + Global Premium subscription.

## Replication Instructions

### Method 1: Python API (once token is fixed)
1. `pip install --extra-index-url https://downloads.ceicdata.com/python ceic_api_client`
2. `pip install pandas openpyxl`
3. Update TOKEN in `ceic_data_pull.py`
4. Run: `python3 ceic_data_pull.py`

### Method 2: CDMNext browser (current workaround)
1. Log into https://insights.ceicdata.com
2. Search each series ID in the search bar
3. Click series name in left panel to open popup
4. Click "Data" tab to view time series
5. Data is available for export via Download button or DOM extraction

---

## Update: April 7, 2026 (Evening)

### New Data Integrated

**UN Comtrade (HS 8542, 8541, 8486):** `Raw Data/comtrade_semiconductors.csv`
- U.S. IC imports from China: declining from $3.2B (2018) to $1.5B (2024)
- China semiconductor equipment imports: surging to record $47.1B (2024) despite controls
- China IC self-sufficiency ratio: 27.2% (2018) to 41.4% (2024)
- Used to compute chip controls depreciation (3.6%/yr, upgraded from manual 1.4%)

**Gallium/Germanium Prices:** `Raw Data/gallium_germanium_prices.csv`
- 59 price observations from 8 sources (USGS, Asian Metal, SMM, Fastmarkets)
- Gallium: $240/kg pre-controls to $2,269/kg (Apr 2026), +846%
- Germanium: $258/kg to $8,598/kg, +3,239%
- Coercive tax quantified: ~$1.2B/yr on non-China users

**AEI China Global Investment Tracker:** `Raw Data/aei_cgit.xlsx`
- 3,335 deals, 2005-2019 (Fall 2019 release)
- BRI performing rate ~89-90% by CGIT's "troubled" measure through 2019
- Contradicts AidData's steeper decline (87% to 42%); different methodology

**OISP Capital Substitution (9 new CEIC series):**
- 531887517: CN FDI High-Tech Industry (monthly YTD, RMB)
- 531887497: CN FDI High-Tech Manufacturing
- 531887527: CN FDI High-Tech Services
- 80995701: CN FDI Info Transmission/Computer/Software (yearly, USD)
- 7139201: CN FDI from Japan (yearly, USD)
- 7139701: CN FDI from Singapore (yearly, USD)
- 7139801: CN FDI from S. Korea (yearly, USD)
- 7140401: CN FDI from Germany (yearly, USD)
- 319795202: Singapore inward FDI (quarterly, SGD)

### Key Findings

1. **OISP works through allied coordination:** Japan (-43%) and Korea (-57%) follow U.S. pullback; Singapore (+41%) and Germany (+16%) partially substitute
2. **Chip controls depreciating faster than parameter estimate:** China IC self-sufficiency 27% to 41% (Comtrade), though EUV chokepoint holds
3. **Ga/Ge coercive tax quantified:** ~$1.2B/yr, transforming blowback from qualitative to quantitative
4. **Tariff depreciation accelerated 3.9x** post-2022 (3.1%/yr to 12.0%/yr)
5. **BRI quality depreciation contested:** AEI CGIT suggests much lower rate than AidData

### CLM Expanded to 9 Tools
Added U.S. EXIM Bank and CN Anti-Sanctions Law as new tools.
Total: 37 CEIC series, 4,419 observations, 10 charts.
