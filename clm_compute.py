"""
Coercive Leverage Matrix (CLM) -- Computation Engine
Phase 4 Net Assessment, U.S.-China Competition
John Blakeslee, April 2026

Computes leverage magnitude, depreciation rates, blowback costs,
and cross-tool interaction effects for seven economic statecraft tools.
Produces a CLM summary table and presentation-ready visualizations.

Usage:
    python3 cli_compute.py

Outputs:
    outputs/cli_results.xlsx   (10 sheets)
    outputs/charts/            (7 PNG visualizations)
"""

import os
import sys
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

from clm_params import CLM_PARAMS as P

# Paths
BASE = os.path.dirname(os.path.abspath(__file__))
CEIC_CSV = os.path.join(BASE, 'ceic_clm_data.csv')
XLSX_FILE = os.path.join(BASE, 'Net Assessment Data - Blakeslee.xlsx')
OUT_DIR = os.path.join(BASE, 'outputs')
CHART_DIR = os.path.join(OUT_DIR, 'charts')


# ==============================================================
# SECTION 1: DATA LOADING
# ==============================================================

def parse_ceic_date(d):
    """Parse CEIC dates: ISO (2024-01-01), MM/YYYY, or YYYY."""
    d = str(d).strip()
    # Try ISO format first (from API: 2024-01-01)
    if '-' in d and len(d) >= 10:
        try:
            return pd.Timestamp(d)
        except:
            pass
    # MM/YYYY (from browser scrape)
    parts = d.split('/')
    if len(parts) == 2:
        return pd.Timestamp(year=int(parts[1]), month=int(parts[0]), day=1)
    # YYYY only
    elif len(parts) == 1 and len(d) == 4:
        return pd.Timestamp(year=int(d), month=1, day=1)
    return pd.NaT


def load_all_data():
    """Load CEIC CSV and net assessment Excel into structured dicts."""
    # --- CEIC ---
    raw = pd.read_csv(CEIC_CSV)
    raw['date'] = raw['date'].apply(parse_ceic_date)
    raw['value'] = raw['value'].astype(str).str.replace(',', '').astype(float)

    # Apply unit multipliers
    for sid, mult in P.get('unit_multipliers', {}).items():
        mask = raw['series_id'] == sid
        raw.loc[mask, 'value'] = raw.loc[mask, 'value'] * mult

    # Build dict: series_id -> DataFrame(date, value)
    ceic = {}
    for sid, grp in raw.groupby('series_id'):
        df = grp[['date', 'value']].sort_values('date').reset_index(drop=True)
        ceic[sid] = df

    # --- Excel ---
    xlsx = pd.read_excel(XLSX_FILE, sheet_name=None)

    print(f"Loaded {len(ceic)} CEIC series, {len(raw)} observations")
    print(f"Loaded {len(xlsx)} Excel sheets")
    return ceic, xlsx


def get_ceic(ceic, key):
    """Retrieve a CEIC series by its parameter key name."""
    sid = P['ceic_ids'].get(key)
    if sid and sid in ceic:
        return ceic[sid]
    return None


# ==============================================================
# SECTION 2: LEVERAGE MAGNITUDE
# ==============================================================

def depreciation_rate(L_0, L_t, t):
    """Core CLM formula: d = 1 - (L_t / L_0)^(1/t)"""
    if L_0 <= 0 or L_t <= 0 or t <= 0:
        return np.nan
    return 1.0 - (L_t / L_0) ** (1.0 / t)


def compute_leverage_magnitude(ceic, xlsx):
    """Compute leverage magnitude (L) for each tool."""
    rows = []
    ids = P['ceic_ids']
    wp = P['world_production']

    # 1. U.S. OISP
    rows.append({
        'tool': 'U.S. OISP',
        'L': P['oisp']['us_global_vc_share'],
        'L_display': f"{P['oisp']['us_global_vc_share']:.0%}",
        'unit': 'Share of global VC',
        'year': 2025,
        'source': 'Crunchbase 2025',
        'computed_from': 'params',
    })

    # 2. U.S. Chip Controls
    rows.append({
        'tool': 'U.S. Chip Controls',
        'L': P['chip_controls']['L_composite'],
        'L_display': f"{P['chip_controls']['L_composite']:.0%}",
        'unit': 'Share of advanced fab supply',
        'year': 2025,
        'source': 'SEMI; SIA (composite of EUV + logic + HBM)',
        'computed_from': 'params',
    })

    # 3. CN RE Controls (mining share from CEIC)
    re_prod = get_ceic(ceic, 'cn_re_production')
    if re_prod is not None and len(re_prod) > 0:
        latest = re_prod.iloc[-1]
        cn_re_mt = latest['value']
        world_re = wp['re_mining_mt']
        share = cn_re_mt / world_re
        rows.append({
            'tool': 'CN RE Controls',
            'L': share,
            'L_display': f"{share:.0%}",
            'unit': 'Share of RE mining',
            'year': int(latest['date'].year),
            'source': f'CEIC {ids["cn_re_production"]} / USGS world total',
            'computed_from': 'ceic + params',
        })

    # 4. CN Ga/Ge Controls
    ga_prod = get_ceic(ceic, 'cn_ga_production')
    ge_prod = get_ceic(ceic, 'cn_ge_production')
    if ga_prod is not None and len(ga_prod) > 0:
        latest_ga = ga_prod.iloc[-1]
        ga_share = latest_ga['value'] / wp['gallium_mt']
    else:
        ga_share = 0.98  # fallback
    if ge_prod is not None and len(ge_prod) > 0:
        latest_ge = ge_prod.iloc[-1]
        ge_share = latest_ge['value'] / wp['germanium_mt']
    else:
        ge_share = 0.64  # fallback midpoint 60-68%
    avg_share = (ga_share + ge_share) / 2
    rows.append({
        'tool': 'CN Ga/Ge Controls',
        'L': avg_share,
        'L_display': f"Ga: {ga_share:.0%}, Ge: {ge_share:.0%}",
        'unit': 'Share of production',
        'year': 2024,
        'source': f'CEIC / USGS; Ga={ga_share:.1%}, Ge={ge_share:.1%}',
        'computed_from': 'ceic + params',
    })

    # 5. U.S. Tariffs -- Hirschman dependency ratio
    cn_us = get_ceic(ceic, 'cn_exports_to_us')
    cn_tot = get_ceic(ceic, 'cn_exports_total')
    if cn_us is not None and cn_tot is not None:
        # Annualize both series
        cn_us_a = cn_us.set_index('date').resample('YE').sum()
        cn_tot_a = cn_tot.set_index('date').resample('YE').sum()
        merged = cn_us_a.join(cn_tot_a, lsuffix='_us', rsuffix='_total')
        merged = merged.dropna()
        merged['hirschman'] = merged['value_us'] / merged['value_total']
        latest_h = merged.iloc[-1]
        rows.append({
            'tool': 'U.S. Tariffs',
            'L': latest_h['hirschman'],
            'L_display': f"{latest_h['hirschman']:.1%}",
            'unit': 'Hirschman dependency ratio',
            'year': int(latest_h.name.year),
            'source': f'CEIC {ids["cn_exports_to_us"]} / {ids["cn_exports_total"]}',
            'computed_from': 'ceic (fully computed)',
        })

    # 6. BRI
    bri = P['bri']
    rows.append({
        'tool': 'BRI',
        'L': bri['cumulative_T'],
        'L_display': f"${bri['cumulative_T']:.1f}T cumul.",
        'unit': 'USD trillion (cumulative)',
        'year': 2025,
        'source': 'Green FDC; AEI CGIT',
        'computed_from': 'params',
    })

    # 7. DFC
    dfc = P['dfc']
    quality_adj = dfc['portfolio_B'] * dfc['top_tier_fraction']
    rows.append({
        'tool': 'DFC',
        'L': dfc['portfolio_B'],
        'L_display': f"${dfc['portfolio_B']:.1f}B (${quality_adj:.0f}B quality-adj.)",
        'unit': 'USD billion',
        'year': 2025,
        'source': 'DFC Annual Reports',
        'computed_from': 'params',
    })

    # 8. U.S. EXIM
    exim = P['exim']
    rows.append({
        'tool': 'U.S. EXIM',
        'L': exim['portfolio_B'],
        'L_display': f"${exim['portfolio_B']:.1f}B/yr (cap: ${exim['statutory_cap_B']:.0f}B)",
        'unit': 'USD billion (annual)',
        'year': 2024,
        'source': 'EXIM Annual Reports',
        'computed_from': 'params',
    })


    return pd.DataFrame(rows)


# ==============================================================
# SECTION 3: DEPRECIATION RATES
# ==============================================================

def compute_hirschman_timeseries(ceic):
    """Compute annual Hirschman dependency ratio from CEIC."""
    cn_us = get_ceic(ceic, 'cn_exports_to_us')
    cn_tot = get_ceic(ceic, 'cn_exports_total')
    if cn_us is None or cn_tot is None:
        return None

    cn_us_a = cn_us.set_index('date').resample('YE').sum()
    cn_tot_a = cn_tot.set_index('date').resample('YE').sum()
    merged = cn_us_a.join(cn_tot_a, lsuffix='_us', rsuffix='_total').dropna()
    merged['hirschman'] = merged['value_us'] / merged['value_total']
    merged['year'] = merged.index.year
    return merged[['year', 'hirschman']]


def compute_depreciation_rates(ceic, xlsx, leverage_df):
    """Compute depreciation rate (d) for each tool."""
    rows = []

    # 1. U.S. OISP
    # REVISED: Measure depreciation as capital substitution rate, not VC decline rate.
    # The VC decline is the policy working, not the policy losing effectiveness.
    # The right question: how fast is non-allied capital replacing restricted allied capital?
    fdi_jp = get_ceic(ceic, 'cn_fdi_from_japan')
    fdi_kr = get_ceic(ceic, 'cn_fdi_from_korea')
    fdi_sg = get_ceic(ceic, 'cn_fdi_from_singapore')
    fdi_de = get_ceic(ceic, 'cn_fdi_from_germany')

    oisp_computed = False
    if all(s is not None for s in [fdi_jp, fdi_kr, fdi_sg, fdi_de]):
        def annual_avg(s, start_yr, end_yr):
            s = s.copy()
            s['year'] = s['date'].dt.year
            return s[(s['year'] >= start_yr) & (s['year'] <= end_yr)]['value'].mean()

        # Allied pullback (JP + KR): pre-OISP avg (2019-2022) vs post (2023-2024)
        allied_pre = annual_avg(fdi_jp, 2019, 2022) + annual_avg(fdi_kr, 2019, 2022)
        allied_post = annual_avg(fdi_jp, 2023, 2024) + annual_avg(fdi_kr, 2023, 2024)
        allied_decline = allied_pre - allied_post

        # Non-allied increase (SG + DE): same windows
        nonallied_pre = annual_avg(fdi_sg, 2019, 2022) + annual_avg(fdi_de, 2019, 2022)
        nonallied_post = annual_avg(fdi_sg, 2023, 2024) + annual_avg(fdi_de, 2023, 2024)
        nonallied_increase = max(nonallied_post - nonallied_pre, 0)

        # Capital substitution ratio: how much of allied pullback is replaced
        if allied_decline > 0:
            substitution_ratio = nonallied_increase / allied_decline
            effectiveness_retention = 1 - substitution_ratio

            # Also compute domestic VC growth rate as structural depreciation signal
            cn_vc = get_ceic(ceic, 'cn_vc_paid_in')
            domestic_d = 0.08  # default
            if cn_vc is not None:
                vc_dec = cn_vc[cn_vc['date'].dt.month == 12].sort_values('date')
                if len(vc_dec) >= 3:
                    vc_first = vc_dec.iloc[-3]['value']  # ~2023
                    vc_last = vc_dec.iloc[-1]['value']    # ~2025
                    if vc_first > 0:
                        domestic_d = (vc_last / vc_first) ** (1/2) - 1  # 2-year CAGR

            rows.append({
                'tool': 'U.S. OISP',
                'L_0': effectiveness_retention, 'year_0': 2023,
                'L_t': effectiveness_retention * (1 - domestic_d), 'year_t': 2025,
                't_years': 2,
                'd_annual': domestic_d,
                'note': f'REVISED MEASURE: Capital substitution rate, not VC decline rate. '
                        f'Allied pullback (JP+KR): ${allied_decline:,.0f}M. '
                        f'Non-allied substitution (SG+DE): ${nonallied_increase:,.0f}M. '
                        f'Substitution ratio: {substitution_ratio:.0%} (non-allied replaces '
                        f'{substitution_ratio:.0%} of allied pullback). '
                        f'Effectiveness retention: {effectiveness_retention:.0%}. '
                        f'Structural depreciation: {domestic_d:.1%}/yr (rate of Chinese domestic '
                        f'VC growth filling the gap). '
                        f'Compound effect of OISP + chip controls + geopolitical risk. '
                        f'Total U.S. FDI held steady; only restricted-sector VC collapsed.',
                'confidence': 'Moderate',
            })
            oisp_computed = True

    if not oisp_computed:
        rows.append({
            'tool': 'U.S. OISP',
            'L_0': 0.64, 'year_0': 2023,
            'L_t': 0.60, 'year_t': 2025,
            't_years': 2, 'd_annual': 0.08,
            'note': 'Fallback estimate. Could not compute capital substitution from CEIC.',
            'confidence': 'Low',
        })

    # 2. U.S. Chip Controls
    # Now supplemented with Comtrade data: China IC self-sufficiency ratio
    cc = P['chip_controls']
    ct = P.get('comtrade', {})
    d_chip_param = depreciation_rate(cc['L_leading_logic'], cc['L_logic_2026'],
                                     2026 - cc['deployment_year'])
    # Comtrade-based: China's IC self-sufficiency rising = chip controls depreciating
    ss_2018 = ct.get('cn_ic_selfsuff_2018', 0.272)
    ss_2024 = ct.get('cn_ic_selfsuff_2024', 0.414)
    # Self-sufficiency growth rate = rate at which China reduces import dependence
    d_chip_comtrade = depreciation_rate(1 - ss_2018, 1 - ss_2024, 6)
    rows.append({
        'tool': 'U.S. Chip Controls',
        'L_0': cc['L_composite'], 'year_0': cc['deployment_year'],
        'L_t': (cc['L_euv_2026'] + cc['L_logic_2026']) / 2, 'year_t': 2026,
        't_years': 2026 - cc['deployment_year'],
        'd_annual': d_chip_comtrade,
        'note': f'Comtrade HS 8542: China IC self-sufficiency ratio rose from '
                f'{ss_2018:.1%} (2018) to {ss_2024:.1%} (2024). '
                f'Equipment imports (HS 8486) surged {ct.get("cn_equip_change", 0):.0%} '
                f'post-controls (stockpiling). ',
        'confidence': 'Moderate',
    })
    # Supplement chip controls note with CEIC IC production data
    ic_prod = get_ceic(ceic, 'cn_ic_production')
    if ic_prod is not None:
        ic_annual = ic_prod.set_index('date').resample('YE').sum()
        ic_2018 = ic_annual.loc[ic_annual.index.year == 2018, 'value']
        ic_2025 = ic_annual.loc[ic_annual.index.year == 2025, 'value']
        if len(ic_2018) > 0 and len(ic_2025) > 0:
            growth = (ic_2025.iloc[0] / ic_2018.iloc[0] - 1)
            rows[-1]['note'] += (
                f'CEIC IC production: {ic_2018.iloc[0]/1000:.0f}B pieces (2018) to '
                f'{ic_2025.iloc[0]/1000:.0f}B pieces (2025), +{growth:.0%}. '
                f'Mature-node production booming despite leading-edge controls. '
                f'EUV chokepoint holds (near-zero depreciation at frontier); '
                f'overall depreciation driven by massive mature-node expansion.'
            )
    # Add Japan/Korea IC import data to note
    ic_jp = get_ceic(ceic, 'cn_ic_import_japan')
    ic_kr = get_ceic(ceic, 'cn_ic_import_korea')
    if ic_jp is not None and ic_kr is not None:
        jp_annual = ic_jp.set_index('date').resample('YE').sum()
        kr_annual = ic_kr.set_index('date').resample('YE').sum()
        jp_22 = jp_annual.loc[jp_annual.index.year == 2022, 'value']
        jp_24 = jp_annual.loc[jp_annual.index.year == 2024, 'value']
        kr_22 = kr_annual.loc[kr_annual.index.year == 2022, 'value']
        kr_24 = kr_annual.loc[kr_annual.index.year == 2024, 'value']
        if len(jp_22) > 0 and len(jp_24) > 0 and len(kr_22) > 0 and len(kr_24) > 0:
            jp_chg = (jp_24.iloc[0] / jp_22.iloc[0] - 1)
            kr_chg = (kr_24.iloc[0] / kr_22.iloc[0] - 1)
            rows[-1]['note'] += (
                f' IC imports from Japan {jp_chg:+.0%}, from Korea {kr_chg:+.0%} (2022-2024).'
            )

    # 3. CN RE Controls (mining)
    cal = P['calibration'][0]  # China RE mining case
    d_re_mining = depreciation_rate(cal['L_0'], cal['L_t'], cal['t'])
    rows.append({
        'tool': 'CN RE Controls',
        'L_0': cal['L_0'], 'year_0': 2010,
        'L_t': cal['L_t'], 'year_t': 2024,
        't_years': cal['t'], 'd_annual': d_re_mining,
        'note': 'Calibrated from post-2010 RE incident. Mining depreciates faster (2.4%/yr) '
                'than processing (0.8%/yr).',
        'confidence': 'High',
    })

    # 4. CN Ga/Ge Controls
    # The export volume cliff shows the tool's IMPACT, not its leverage depreciation.
    # Leverage here = China's production share (98-99%), which has barely moved.
    # Structural depreciation is estimated by analogy to RE processing (0.8%/yr),
    # adjusted upward for higher initial concentration: 1-3%/yr, midpoint 2%/yr.
    # The export data documents the cliff for the blowback/impact analysis.
    ga_exp = get_ceic(ceic, 'cn_ga_export_kg')
    ga_cliff_note = ''
    if ga_exp is not None:
        # Exclude post-Nov 2025 de-escalation months for clean pre/post comparison
        pre = ga_exp[(ga_exp['date'] >= '2022-01-01') & (ga_exp['date'] <= '2023-06-30')]
        post = ga_exp[(ga_exp['date'] >= '2023-08-01') & (ga_exp['date'] <= '2025-10-31')]
        if len(pre) > 0 and len(post) > 0:
            avg_pre = pre['value'].mean()
            avg_post = post['value'].mean()
            pct_drop = (avg_pre - avg_post) / avg_pre if avg_pre > 0 else 0
            ga_cliff_note = f'Ga export volume drop: {pct_drop:.0%} (pre vs post July 2023, excl. Nov 2025 de-escalation). '

    # Use methodology estimate: 1-3%/yr structural depreciation, midpoint 2%/yr
    d_ga_ge = 0.02
    rows.append({
        'tool': 'CN Ga/Ge Controls',
        'L_0': 0.985, 'year_0': 2023,
        'L_t': 0.985 * (1 - d_ga_ge) ** 2, 'year_t': 2025,
        't_years': 2,
        'd_annual': d_ga_ge,
        'note': ga_cliff_note +
                'No historical analogue at 98-99% concentration. '
                'Structural depreciation estimated at 1-3%/yr by analogy to RE processing '
                '(0.8%/yr), adjusted upward for smaller market with fewer potential producers. '
                'Production share itself has barely moved; depreciation is prospective.',
        'confidence': 'Low',
    })
    # Supplement with antimony/tungsten/dysprosium export data
    sb_exp = get_ceic(ceic, 'cn_antimony_export')
    w_exp = get_ceic(ceic, 'cn_tungsten_export')
    dy_exp = get_ceic(ceic, 'cn_dysprosium_export')
    mineral_notes = []
    if sb_exp is not None:
        sb_recent = sb_exp[sb_exp['date'] >= '2024-06-01']
        sb_total = sb_recent['value'].sum()
        mineral_notes.append(f'Antimony exports: effectively zero since June 2024 '
                           f'({sb_total:.0f} tons total in period; complete shutoff).')
    if w_exp is not None:
        w_2022 = w_exp[(w_exp['date'] >= '2022-01-01') & (w_exp['date'] < '2023-01-01')]['value'].sum()
        w_2025 = w_exp[(w_exp['date'] >= '2025-01-01') & (w_exp['date'] < '2026-01-01')]['value'].sum()
        if w_2022 > 0:
            mineral_notes.append(f'Tungsten exports: ${w_2022:.0f}M (2022) to ${w_2025:.0f}M (2025), '
                               f'{(w_2025/w_2022-1):+.0%}.')
    if dy_exp is not None:
        dy_2022 = dy_exp[(dy_exp['date'] >= '2022-01-01') & (dy_exp['date'] < '2023-01-01')]['value'].sum()
        dy_2025 = dy_exp[(dy_exp['date'] >= '2025-01-01') & (dy_exp['date'] < '2026-01-01')]['value'].sum()
        if dy_2022 > 0:
            mineral_notes.append(f'Dysprosium oxide exports: ${dy_2022:.1f}M (2022) to ${dy_2025:.1f}M (2025).')
    if mineral_notes:
        rows[-1]['note'] += ' EXPANDED MINERAL CONTROLS: ' + ' '.join(mineral_notes)

    # 5. U.S. Tariffs -- Hirschman depreciation
    h_ts = compute_hirschman_timeseries(ceic)
    if h_ts is not None and len(h_ts) >= 2:
        # Use 2017 (pre-tariff) to latest
        h_2017 = h_ts[h_ts['year'] == 2017]
        h_latest = h_ts.iloc[-1]
        if len(h_2017) > 0:
            L_0_h = h_2017.iloc[0]['hirschman']
            L_t_h = h_latest['hirschman']
            t_h = h_latest['year'] - 2017
            d_tariff = depreciation_rate(L_0_h, L_t_h, t_h)
            rows.append({
                'tool': 'U.S. Tariffs',
                'L_0': L_0_h, 'year_0': 2017,
                'L_t': L_t_h, 'year_t': int(h_latest['year']),
                't_years': t_h, 'd_annual': d_tariff,
                'note': f'Hirschman ratio: {L_0_h:.1%} (2017) to {L_t_h:.1%} ({int(h_latest["year"])}). '
                        'Trade diversion to ASEAN +13.4%, Africa +24%, EU +10%.',
                'confidence': 'High',
            })

    # 6. BRI (quality depreciation)
    bri = P['bri']
    d_bri = depreciation_rate(bri['performing_share_2014'],
                              bri['performing_share_2021'],
                              2021 - 2014)
    rows.append({
        'tool': 'BRI',
        'L_0': bri['performing_share_2014'], 'year_0': 2014,
        'L_t': bri['performing_share_2021'], 'year_t': 2021,
        't_years': 7, 'd_annual': d_bri,
        'note': f'Quality depreciation: performing share {bri["performing_share_2014"]:.0%} '
                f'to {bri["performing_share_2021"]:.0%}. '
                f'Rescue lending rose from {bri["rescue_lending_2014"]:.0%} to {bri["rescue_lending_2024"]:.0%}. '
                'Scale is appreciating ($213.5B record in 2025).',
        'confidence': 'Moderate',
    })

    # 7. DFC (appreciating -- negative d means leverage is growing)
    d_dfc = depreciation_rate(30.0, P['dfc']['portfolio_B'], 5)
    # d will be negative because L_t > L_0 (portfolio grew), which is correct:
    # negative depreciation = appreciation
    rows.append({
        'tool': 'DFC',
        'L_0': 30.0, 'year_0': 2020,
        'L_t': P['dfc']['portfolio_B'], 'year_t': 2025,
        't_years': 5,
        'd_annual': d_dfc,  # Negative = appreciating
        'note': 'Appreciating: portfolio grew from ~$30B to $51.5B. '
                'Cap tripled to $205B. 57% top-tier impact. '
                'Appreciation contingent on deployment speed and USAID complement.',
        'confidence': 'Low',
    })

    # 8. U.S. EXIM (institutional depreciation: CTEP sunsets Dec 2026)
    exim = P['exim']
    rows.append({
        'tool': 'U.S. EXIM',
        'L_0': exim['us_exim_avg_B'], 'year_0': 2020,
        'L_t': exim['portfolio_B'], 'year_t': 2024,
        't_years': 4,
        'd_annual': depreciation_rate(exim['us_exim_avg_B'], exim['portfolio_B'], 4) if exim['portfolio_B'] > exim['us_exim_avg_B'] else 0,
        'note': f'Moderate appreciation: ${exim["us_exim_avg_B"]:.0f}B avg to '
                f'${exim["portfolio_B"]:.1f}B (FY2024). '
                f'CTEP sunsets Dec 2026 (date-certain institutional depreciation if not reauthorized). '
                f'China ECAs: ~${exim["china_eca_avg_B"]:.0f}B/yr avg (8x larger). '
                f'U.S. ranked {exim["global_rank"]}th globally.',
        'confidence': 'Moderate',
    })


    return pd.DataFrame(rows)


# ==============================================================
# SECTION 4: BLOWBACK COSTS
# ==============================================================

def compute_blowback_costs(ceic, xlsx):
    """Estimate blowback cost (B) for each tool."""
    rows = []

    # Tariffs: import price index trajectory
    ipi = get_ceic(ceic, 'us_import_price_cn')
    if ipi is not None:
        baseline = ipi[ipi['date'] <= '2018-01-01']['value'].iloc[-1] if len(ipi[ipi['date'] <= '2018-01-01']) > 0 else 100
        latest_val = ipi.iloc[-1]['value']
        pct_change = (latest_val - baseline) / baseline
        rows.append({
            'tool': 'U.S. Tariffs',
            'B_estimate': 253.0,
            'B_unit': 'USD billion/yr',
            'B_method': f'$264B tariff revenue x 96% pass-through (Kiel Institute). '
                        f'Import price index: {baseline:.1f} to {latest_val:.1f} ({pct_change:+.1%}).',
            'confidence': 'High',
        })

    # OISP: forgone deal flow
    vc_sheet = xlsx.get('VC Investment in China')
    if vc_sheet is not None:
        rows.append({
            'tool': 'U.S. OISP',
            'B_estimate': np.nan,
            'B_unit': 'Qualitative',
            'B_method': 'Reduced U.S. firm access to Chinese market growth. '
                        'May accelerate Chinese development of non-U.S. capital alternatives.',
            'confidence': 'Low',
        })

    # Ga/Ge: coercive tax now QUANTIFIED from price data
    rows.append({
        'tool': 'CN Ga/Ge Controls',
        'B_estimate': 1.2,
        'B_unit': 'USD billion/yr (coercive tax on non-China users)',
        'B_method': 'Gallium: $240/kg (pre-controls) to $2,269/kg (Apr 2026), +846%. '
                    'Germanium: $258/kg to $8,598/kg, +3,239%. '
                    'Est. annual coercive tax: ~$406M (Ga) + ~$834M (Ge) = ~$1.2B, '
                    'computed as ex-China consumption (200 MT Ga, 100 MT Ge) x price premium. '
                    'Source: USGS MCS, Asian Metal, SMM, Fastmarkets.',
        'confidence': 'Moderate',
    })

    # Chip controls
    rows.append({
        'tool': 'U.S. Chip Controls',
        'B_estimate': np.nan,
        'B_unit': 'Qualitative',
        'B_method': 'Allied friction (Japan/Netherlands coordination costs). '
                    'Minimal direct cost to U.S. economy.',
        'confidence': 'Low',
    })

    # CN RE Controls
    rows.append({
        'tool': 'CN RE Controls',
        'B_estimate': np.nan,
        'B_unit': 'Accelerated diversification',
        'B_method': 'Each deployment accelerates allied diversification (Lynas, Iluka, DoD Texas, '
                    'Japan JOGMEC). The blowback IS the depreciation.',
        'confidence': 'Moderate',
    })

    # BRI
    rows.append({
        'tool': 'BRI',
        'B_estimate': 240.0,
        'B_unit': 'USD billion (cumul. rescue)',
        'B_method': '$240B bailing out 22 countries since 2008. '
                    'Collateralized lending 19% to 72%. Doubled penalty interest rates. '
                    'Reputation cost in Afrobarometer / protest data.',
        'confidence': 'Moderate',
    })

    # DFC
    rows.append({
        'tool': 'DFC',
        'B_estimate': np.nan,
        'B_unit': 'Opportunity cost',
        'B_method': '"Painfully slow" deployment (DFC CEO testimony). '
                    'Cannot capitalize on BRI backlash before windows close.',
        'confidence': 'Low',
    })

    # EXIM
    rows.append({
        'tool': 'U.S. EXIM',
        'B_estimate': np.nan,
        'B_unit': 'Institutional risk',
        'B_method': 'CTEP sunsets December 2026 absent reauthorization. '
                    'Default rate cap constrains risk appetite. '
                    'Periodic reauthorization creates political uncertainty.',
        'confidence': 'Moderate',
    })


    return pd.DataFrame(rows)


# ==============================================================
# SECTION 5: CROSS-TOOL MATRIX
# ==============================================================

def compute_cross_tool_matrix():
    """Build the cross-tool interaction matrix."""
    tool_names = [t['name'] for t in P['tools']]
    n = len(tool_names)

    matrix = pd.DataFrame(0, index=tool_names, columns=tool_names, dtype=float)
    for (deployer, affected), alpha in P['alpha_matrix'].items():
        if deployer in tool_names and affected in tool_names:
            matrix.loc[deployer, affected] = alpha

    # Narratives with basis classification
    narr_rows = []
    alpha_basis = P.get('alpha_basis', {})
    for (deployer, affected), alpha in P['alpha_matrix'].items():
        if deployer in tool_names and affected in tool_names:
            text = P.get('alpha_narratives', {}).get((deployer, affected), '')
            basis = alpha_basis.get((deployer, affected), 'JUDGMENT')
            narr_rows.append({
                'Deploying': deployer,
                'Affects': affected,
                'Alpha': alpha,
                'Basis': basis,
                'Narrative': text if text else '(No narrative provided)',
            })
    narratives = pd.DataFrame(narr_rows) if narr_rows else pd.DataFrame()

    return matrix, narratives


# ==============================================================
# SECTION 6: CLM SUMMARY TABLE
# ==============================================================

def assemble_cli_table(leverage_df, depreciation_df, blowback_df, cross_matrix):
    """Assemble the master CLM summary table (Table 3.3 equivalent)."""
    tool_meta = {t['name']: t for t in P['tools']}
    rows = []

    for _, lev in leverage_df.iterrows():
        tool = lev['tool']
        meta = tool_meta.get(tool, {})

        # Find matching depreciation
        dep = depreciation_df[depreciation_df['tool'] == tool]
        d_val = dep.iloc[0]['d_annual'] if len(dep) > 0 else np.nan
        d_note = dep.iloc[0]['note'] if len(dep) > 0 else ''
        d_conf = dep.iloc[0]['confidence'] if len(dep) > 0 else ''

        # Find matching blowback
        bb = blowback_df[blowback_df['tool'] == tool]
        b_method = bb.iloc[0]['B_method'] if len(bb) > 0 else ''
        b_conf = bb.iloc[0]['confidence'] if len(bb) > 0 else ''

        # Cross-tool summary
        if tool in cross_matrix.index:
            effects = cross_matrix.loc[tool]
            nonzero = effects[effects != 0]
            cross_summary = '; '.join(
                f"{'+'  if v > 0 else ''}{int(v)} on {k}" for k, v in nonzero.items()
            ) if len(nonzero) > 0 else 'No significant cross-tool effects'
        else:
            cross_summary = ''

        # Depreciation direction
        if np.isnan(d_val):
            direction = 'N/A'
        elif d_val < -0.001:
            direction = 'Appreciating'
        elif d_val < 0.005:
            direction = 'Stable'
        elif d_val < 0.03:
            direction = 'Slow depreciation'
        elif d_val < 0.10:
            direction = 'Moderate depreciation'
        else:
            direction = 'Rapid depreciation'

        rows.append({
            'Tool': tool,
            'Category': meta.get('category', ''),
            'Wielder': meta.get('wielder', ''),
            'Leverage Magnitude': lev['L_display'],
            'Depreciation Rate (d)': f"{d_val:.1%}" if not np.isnan(d_val) else 'N/A',
            'Direction': direction,
            'Blowback': b_method[:120] + '...' if len(b_method) > 120 else b_method,
            'Key Cross-Tool Effects': cross_summary,
            'Confidence': d_conf,
        })

    return pd.DataFrame(rows)


# ==============================================================
# SECTION 7: VISUALIZATIONS
# ==============================================================

def setup_style():
    """Configure matplotlib for presentation-ready charts."""
    plt.rcParams.update({
        'figure.facecolor': 'white',
        'axes.facecolor': 'white',
        'axes.grid': True,
        'grid.alpha': 0.3,
        'grid.color': '#cccccc',
        'font.size': 11,
        'axes.titlesize': 14,
        'axes.titleweight': 'bold',
        'axes.labelsize': 12,
        'figure.dpi': 100,
        'savefig.dpi': P['viz']['dpi'],
        'savefig.bbox': 'tight',
    })


def add_source_note(ax, fig):
    """Add source note at bottom of chart."""
    fig.text(0.5, -0.02, P['viz']['source_note'],
             ha='center', va='top', fontsize=7, color='#888888',
             style='italic')


def plot_cli_dashboard(cli_table, depreciation_df):
    """Chart 1: CLM dashboard showing leverage + depreciation for all tools."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=P['viz']['figsize_wide'])

    tools = cli_table['Tool'].tolist()
    colors = [P['viz']['us_color'] if w == 'U.S.' else P['viz']['cn_color']
              for w in cli_table['Wielder']]

    # Left panel: Leverage magnitude (normalized 0-1 for denial/market tools)
    # For inducement tools, use a log scale or separate
    y_pos = np.arange(len(tools))

    # Extract numeric L values from leverage_df for bar widths
    dep = depreciation_df.set_index('tool')
    d_vals = []
    for t in tools:
        if t in dep.index:
            d = dep.loc[t, 'd_annual']
            d_vals.append(d if not np.isnan(d) else 0)
        else:
            d_vals.append(0)

    ax2.barh(y_pos, [abs(d) * 100 for d in d_vals], color=colors, alpha=0.8, height=0.6)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(tools)
    ax2.set_xlabel('Annual Depreciation Rate (%)')
    ax2.set_title('Depreciation Rate')
    ax2.invert_yaxis()

    # Right panel info text
    for i, (t, d) in enumerate(zip(tools, d_vals)):
        direction = cli_table[cli_table['Tool'] == t]['Direction'].iloc[0]
        ax1.text(0.05, i, f"{cli_table[cli_table['Tool']==t]['Leverage Magnitude'].iloc[0]}",
                 va='center', ha='left', fontsize=10, transform=ax1.get_yaxis_transform())

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(tools)
    ax1.set_title('Leverage Magnitude')
    ax1.set_xlim(0, 1)
    ax1.invert_yaxis()

    # Build actual leverage bars for denial/market tools
    lev_vals = []
    for t in tools:
        row = cli_table[cli_table['Tool'] == t].iloc[0]
        cat = row['Category']
        if cat in ('Denial', 'Market Access'):
            # Parse percentage from L_display
            s = row['Leverage Magnitude']
            try:
                # Try to extract first percentage
                pct = float(s.strip('%').split('%')[0].replace('Ga: ', '').replace('Ge: ', '')) / 100
            except:
                pct = 0.5
            lev_vals.append(pct)
        else:
            lev_vals.append(0.3)  # Placeholder for inducement

    ax1.barh(y_pos, lev_vals, color=colors, alpha=0.8, height=0.6)

    fig.suptitle('Coercive Leverage Matrix: Preliminary Estimates', fontsize=16, fontweight='bold', y=1.02)
    add_source_note(ax1, fig)
    plt.tight_layout()
    fig.savefig(os.path.join(CHART_DIR, '01_cli_dashboard.png'))
    plt.close()
    print("  Chart 1: CLM Dashboard")


def plot_hirschman_ratio(ceic):
    """Chart 2: Hirschman dependency ratio over time."""
    h_ts = compute_hirschman_timeseries(ceic)
    if h_ts is None:
        print("  Chart 2: SKIPPED (no data)")
        return

    fig, ax = plt.subplots(figsize=P['viz']['figsize_wide'])

    ax.plot(h_ts['year'], h_ts['hirschman'] * 100,
            color=P['viz']['us_color'], linewidth=2.5, marker='o', markersize=5)
    ax.fill_between(h_ts['year'], h_ts['hirschman'] * 100, alpha=0.15, color=P['viz']['us_color'])

    # Event lines
    events = {2018: 'Section 301\nTariffs', 2022: 'Oct 7 Chip\nControls', 2025: 'Liberation\nDay'}
    for yr, label in events.items():
        if h_ts['year'].min() <= yr <= h_ts['year'].max():
            ax.axvline(yr, color='#999999', linestyle='--', alpha=0.7, linewidth=1)
            ax.text(yr + 0.1, ax.get_ylim()[1] * 0.95, label, fontsize=8, color='#666666', va='top')

    ax.set_xlabel('Year')
    ax.set_ylabel('China Exports to U.S. / Total Exports (%)')
    ax.set_title('Hirschman Dependency Ratio: U.S. Tariff Leverage Depreciating')
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1f%%'))

    add_source_note(ax, fig)
    fig.savefig(os.path.join(CHART_DIR, '02_hirschman_ratio.png'))
    plt.close()
    print("  Chart 2: Hirschman Ratio")


def plot_ga_ge_cliff(ceic):
    """Chart 3: Gallium and germanium export cliff post-July 2023."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=P['viz']['figsize_wide'])

    # Gallium
    ga = get_ceic(ceic, 'cn_ga_export_kg')
    if ga is not None:
        ga_plot = ga[ga['date'] >= '2021-01-01'].copy()
        colors_ga = [P['viz']['cn_color'] if d >= pd.Timestamp('2023-07-01') else P['viz']['neutral_color']
                     for d in ga_plot['date']]
        ax1.bar(ga_plot['date'], ga_plot['value'], color=colors_ga, alpha=0.8, width=25)
        ax1.axvline(pd.Timestamp('2023-07-01'), color='black', linestyle='--', linewidth=1.5)
        ax1.text(pd.Timestamp('2023-08-01'), ax1.get_ylim()[1] * 0.9 if ax1.get_ylim()[1] > 0 else 10,
                 'July 2023\nGa/Ge Controls', fontsize=9, fontweight='bold')
        ax1.set_title('China Gallium Exports (kg)')
        ax1.set_ylabel('kg')

    # Germanium (use value series since oxide volume includes zirconium)
    ge = get_ceic(ceic, 'cn_ge_export_val')
    if ge is not None:
        ge_plot = ge[ge['date'] >= '2021-01-01'].copy()
        colors_ge = [P['viz']['cn_color'] if d >= pd.Timestamp('2023-07-01') else P['viz']['neutral_color']
                     for d in ge_plot['date']]
        ax2.bar(ge_plot['date'], ge_plot['value'], color=colors_ge, alpha=0.8, width=25)
        ax2.axvline(pd.Timestamp('2023-07-01'), color='black', linestyle='--', linewidth=1.5)
        ax2.text(pd.Timestamp('2023-08-01'), ax2.get_ylim()[1] * 0.9 if ax2.get_ylim()[1] > 0 else 10,
                 'July 2023\nGa/Ge Controls', fontsize=9, fontweight='bold')
        ax2.set_title('China Germanium & Articles Exports (USD mn)')
        ax2.set_ylabel('USD mn')

    fig.suptitle('Critical Mineral Export Controls: The July 2023 Cliff', fontsize=14, fontweight='bold')
    add_source_note(ax1, fig)
    plt.tight_layout()
    fig.savefig(os.path.join(CHART_DIR, '03_ga_ge_cliff.png'))
    plt.close()
    print("  Chart 3: Ga/Ge Export Cliff")


def plot_depreciation_comparison(depreciation_df):
    """Chart 4: Depreciation rates compared across tools."""
    fig, ax = plt.subplots(figsize=(12, 7))

    df = depreciation_df.copy()
    # Use signed values: positive = depreciating, negative = appreciating
    df['d_pct'] = df['d_annual'].apply(lambda x: x * 100 if not np.isnan(x) else 0)
    df = df.sort_values('d_pct', ascending=True)

    tool_meta = {t['name']: t for t in P['tools']}
    colors = []
    for t, d in zip(df['tool'], df['d_pct']):
        if d < 0:
            colors.append(P['viz']['positive_color'])  # Green for appreciating
        elif tool_meta.get(t, {}).get('wielder') == 'U.S.':
            colors.append(P['viz']['us_color'])
        else:
            colors.append(P['viz']['cn_color'])

    y_pos = np.arange(len(df))
    ax.barh(y_pos, df['d_pct'], color=colors, alpha=0.85, height=0.6)

    # Zero line
    ax.axvline(0, color='black', linewidth=0.8)

    # Labels on bars
    for i, (_, row) in enumerate(df.iterrows()):
        d = row['d_annual']
        if not np.isnan(d):
            if d < 0:
                label = f"{abs(d):.1%}/yr (appreciating)"
                ax.text(row['d_pct'] - 0.3, i, label, va='center', ha='right', fontsize=9,
                        color=P['viz']['positive_color'])
            else:
                label = f"{d:.1%}/yr"
                ax.text(row['d_pct'] + 0.3, i, label, va='center', fontsize=9)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(df['tool'])
    ax.set_xlabel('Annual Rate (%)  |  \u2190 Appreciating    Depreciating \u2192')
    ax.set_title('Depreciation Rate Comparison Across Economic Statecraft Tools')

    # Historical calibration reference lines
    for cal in P['calibration'][:3]:
        d_cal = depreciation_rate(cal['L_0'], cal['L_t'], cal['t'])
        ax.axvline(d_cal * 100, color='#999999', linestyle=':', alpha=0.5)
        ax.text(d_cal * 100 + 0.1, len(df) - 0.5, cal['case'][:25], fontsize=7,
                color='#999999', rotation=90, va='bottom')

    # Legend
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor=P['viz']['us_color'], label='U.S. Tool (depreciating)'),
                       Patch(facecolor=P['viz']['cn_color'], label='China Tool (depreciating)'),
                       Patch(facecolor=P['viz']['positive_color'], label='Appreciating')]
    ax.legend(handles=legend_elements, loc='lower right')

    add_source_note(ax, fig)
    fig.savefig(os.path.join(CHART_DIR, '04_depreciation_comparison.png'))
    plt.close()
    print("  Chart 4: Depreciation Comparison")


def plot_cross_tool_matrix(cross_matrix):
    """Chart 5: Cross-tool interaction heatmap."""
    fig, ax = plt.subplots(figsize=P['viz']['figsize_square'])

    data = cross_matrix.values.astype(float)
    im = ax.imshow(data, cmap='RdYlGn', vmin=-2, vmax=2, aspect='auto')

    # Labels
    tool_labels = [t.replace('U.S. ', 'US ').replace('CN ', 'CN\n') for t in cross_matrix.index]
    ax.set_xticks(np.arange(len(tool_labels)))
    ax.set_yticks(np.arange(len(tool_labels)))
    ax.set_xticklabels(tool_labels, fontsize=9, rotation=45, ha='right')
    ax.set_yticklabels(tool_labels, fontsize=9)

    # Annotate cells
    for i in range(len(cross_matrix)):
        for j in range(len(cross_matrix)):
            val = data[i, j]
            if val != 0:
                text = f"{'+' if val > 0 else ''}{int(val)}"
                color = 'white' if abs(val) >= 2 else 'black'
                ax.text(j, i, text, ha='center', va='center', fontsize=12,
                        fontweight='bold', color=color)

    ax.set_xlabel('Affected Tool', fontweight='bold')
    ax.set_ylabel('Deploying Tool', fontweight='bold')
    ax.set_title('Cross-Tool Interaction Matrix (\u03b1 coefficients)')

    cbar = fig.colorbar(im, ax=ax, shrink=0.7)
    cbar.set_label('Effect Direction', fontsize=10)
    cbar.set_ticks([-2, -1, 0, 1, 2])
    cbar.set_ticklabels(['Strongly\nUndermines', 'Weakens', 'Neutral', 'Reinforces', 'Strongly\nReinforces'])

    add_source_note(ax, fig)
    plt.tight_layout()
    fig.savefig(os.path.join(CHART_DIR, '05_cross_tool_matrix.png'))
    plt.close()
    print("  Chart 5: Cross-Tool Matrix")


def plot_re_export_trends(ceic):
    """Chart 6: RE export volume trends with control event annotations."""
    re_vol = get_ceic(ceic, 'cn_re_export_vol')
    if re_vol is None:
        print("  Chart 6: SKIPPED (no data)")
        return

    fig, ax = plt.subplots(figsize=P['viz']['figsize_wide'])

    ax.plot(re_vol['date'], re_vol['value'], color=P['viz']['cn_color'],
            linewidth=1.5, alpha=0.9)
    ax.fill_between(re_vol['date'], re_vol['value'], alpha=0.1, color=P['viz']['cn_color'])

    # Event annotations
    events = {
        pd.Timestamp('2023-07-01'): 'Ga/Ge Controls\n(July 2023)',
        pd.Timestamp('2025-04-01'): 'RE Controls Expanded\n(April 2025)',
    }
    for date, label in events.items():
        if re_vol['date'].min() <= date <= re_vol['date'].max():
            ax.axvline(date, color='black', linestyle='--', alpha=0.7)
            ax.text(date, ax.get_ylim()[1] * 0.95, label, fontsize=8, ha='left', va='top')

    ax.set_ylabel('Tons')
    ax.set_title('China Rare Earth Export Volumes (Monthly)')
    add_source_note(ax, fig)
    fig.savefig(os.path.join(CHART_DIR, '06_re_export_trends.png'))
    plt.close()
    print("  Chart 6: RE Export Trends")


def plot_blowback_costs(blowback_df):
    """Chart 7: Blowback costs (quantifiable tools only)."""
    fig, ax = plt.subplots(figsize=(12, 6))

    # Only tools with numeric estimates
    numeric = blowback_df[blowback_df['B_estimate'].notna()].copy()
    qual = blowback_df[blowback_df['B_estimate'].isna()].copy()

    tool_meta = {t['name']: t for t in P['tools']}

    if len(numeric) > 0:
        numeric = numeric.sort_values('B_estimate')
        colors = [P['viz']['us_color'] if tool_meta.get(t, {}).get('wielder') == 'U.S.'
                  else P['viz']['cn_color'] for t in numeric['tool']]
        y_pos = np.arange(len(numeric))
        ax.barh(y_pos, numeric['B_estimate'], color=colors, alpha=0.85, height=0.5)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(numeric['tool'])

        for i, (_, row) in enumerate(numeric.iterrows()):
            ax.text(row['B_estimate'] + 2, i,
                    f"${row['B_estimate']:.0f}B ({row['B_unit']})",
                    va='center', fontsize=9)

    # Note qualitative tools at bottom
    qual_text = ', '.join(qual['tool'].tolist())
    ax.text(0.5, -0.15, f"Qualitative blowback only: {qual_text}",
            transform=ax.transAxes, fontsize=9, color='#666666', ha='center')

    ax.set_xlabel('Estimated Blowback Cost (USD Billion)')
    ax.set_title('Blowback Costs: Economic Damage to Tool Wielder')

    add_source_note(ax, fig)
    plt.tight_layout()
    fig.savefig(os.path.join(CHART_DIR, '07_blowback_costs.png'))
    plt.close()
    print("  Chart 7: Blowback Costs")


def plot_oisp_capital_substitution(ceic):
    """Charts 8-10: OISP capital substitution analysis."""

    # --- Chart 8: China High-Tech FDI with OISP events ---
    hitech = get_ceic(ceic, 'cn_fdi_hitech')
    if hitech is None:
        # Try by series ID directly
        sid = 531887517
        if sid in ceic:
            hitech = ceic[sid]
    if hitech is not None and len(hitech) > 0:
        ht_dec = hitech[hitech['date'].dt.month == 12].copy()
        ht_dec['year'] = ht_dec['date'].dt.year
        fig, ax = plt.subplots(figsize=(14, 6))
        ht_plot = ht_dec.sort_values('year')
        ax.bar(ht_plot['year'], ht_plot['value'] / 1000, color='#2166ac', alpha=0.85, width=0.7)
        for x, label in {2022.3: 'OISP Discussion\nIntensifies', 2023.6: 'EO 14105\n(Aug 2023)', 2025.0: 'Rules Finalized\n(Jan 2025)'}.items():
            ax.axvline(x, color='#d73027', linestyle='--', alpha=0.7, linewidth=1.5)
            ax.text(x + 0.1, ax.get_ylim()[1] * 0.9 if ax.get_ylim()[1] > 0 else 100, label, fontsize=8, color='#d73027', va='top')
        ax.set_xlabel('Year')
        ax.set_ylabel('RMB Billion')
        ax.set_title('Foreign Direct Investment in China: High-Tech Industry\nDoes OISP Reduce Capital Inflows, or Does Everyone Pull Back?')
        add_source_note(ax, fig)
        fig.savefig(os.path.join(CHART_DIR, '08_hitech_fdi_oisp.png'))
        plt.close()
        print("  Chart 8: High-Tech FDI with OISP events")

    # --- Chart 9: FDI by source country (normalized) ---
    countries = {
        'Japan': 7139201, 'Singapore': 7139701,
        'S. Korea': 7139801, 'Germany': 7140401,
    }
    country_data = {}
    for name, sid in countries.items():
        if sid in ceic:
            s = ceic[sid].copy()
            s['year'] = s['date'].dt.year
            country_data[name] = s.set_index('year')['value']
    if len(country_data) > 0:
        cd = pd.DataFrame(country_data)
        norm = cd.copy()
        for col in norm.columns:
            if 2019 in norm.index and norm.loc[2019, col] > 0:
                norm[col] = norm[col] / norm.loc[2019, col] * 100
        norm_plot = norm.loc[2019:] if 2019 in norm.index else norm
        colors_c = {'Japan': '#2166ac', 'Singapore': '#1a9850', 'S. Korea': '#f46d43', 'Germany': '#762a83'}
        fig, ax = plt.subplots(figsize=(14, 6))
        for col in norm_plot.columns:
            ax.plot(norm_plot.index, norm_plot[col], marker='o', linewidth=2.5, label=col, color=colors_c.get(col, '#333333'))
        ax.axhline(100, color='#999999', linestyle=':', alpha=0.5)
        ax.axvline(2023, color='#d73027', linestyle='--', alpha=0.7, linewidth=1.5)
        ax.text(2023.05, ax.get_ylim()[1] * 0.92 if ax.get_ylim()[1] > 0 else 150, 'OISP EO\n(Aug 2023)', fontsize=9, color='#d73027', va='top')
        ax.set_xlabel('Year')
        ax.set_ylabel('Index (2019 = 100)')
        ax.set_title('FDI into China by Source Country (Normalized to 2019)\nAllied Countries Pull Back; Non-Allied Capital Substitutes')
        ax.legend(loc='upper left')
        add_source_note(ax, fig)
        fig.savefig(os.path.join(CHART_DIR, '09_fdi_source_country.png'))
        plt.close()
        print("  Chart 9: FDI by source country (normalized)")

    # --- Chart 10: Singapore inward FDI ---
    sg_sid = 319795202
    if sg_sid in ceic:
        sg = ceic[sg_sid].copy()
        sg['year'] = sg['date'].dt.year
        sg_annual = sg.groupby('year')['value'].sum().reset_index()
        sg_plot = sg_annual[sg_annual['year'] >= 2015]
        fig, ax = plt.subplots(figsize=(14, 6))
        colors_sg = ['#1a9850' if yr >= 2023 else '#636363' for yr in sg_plot['year']]
        ax.bar(sg_plot['year'], sg_plot['value'] / 1000, color=colors_sg, alpha=0.85, width=0.7)
        ax.axvline(2023, color='#d73027', linestyle='--', alpha=0.7, linewidth=1.5)
        ax.text(2023.1, ax.get_ylim()[1] * 0.9 if ax.get_ylim()[1] > 0 else 100, 'OISP / Tech\nRelocations', fontsize=9, color='#d73027', va='top')
        ax.set_xlabel('Year')
        ax.set_ylabel('SGD Billion')
        ax.set_title('Singapore Inward FDI (BoP Direct Investment Liabilities)\nDid Tech Relocations Drive a Singapore Surge?')
        add_source_note(ax, fig)
        fig.savefig(os.path.join(CHART_DIR, '10_singapore_inward_fdi.png'))
        plt.close()
        print("  Chart 10: Singapore inward FDI")


# ==============================================================
# OUTPUT
# ==============================================================

def compute_calibration_table():
    """Reproduce Table 3.2 with computed depreciation rates."""
    rows = []
    for cal in P['calibration']:
        d = depreciation_rate(cal['L_0'], cal['L_t'], cal['t'])
        rows.append({
            'Case': cal['case'],
            'Pre-deployment Share': f"{cal['L_0']:.0%}",
            'Current Share': f"{cal['L_t']:.1%}",
            'Period (years)': cal['t'],
            'Computed d (%/yr)': f"{d:.1%}" if not np.isnan(d) else 'Total displacement',
            'Mechanism': cal['mechanism'],
        })
    return pd.DataFrame(rows)


def write_outputs(cli_table, leverage_df, depreciation_df, blowback_df,
                  cross_matrix, cross_narratives, ceic):
    """Write all results to Excel."""
    output_path = os.path.join(OUT_DIR, 'cli_results.xlsx')

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        # 1. CLM Summary
        cli_table.to_excel(writer, sheet_name='CLM Summary', index=False)

        # 2. Leverage Magnitude
        leverage_df.to_excel(writer, sheet_name='Leverage Magnitude', index=False)

        # 3. Depreciation Rates
        depreciation_df.to_excel(writer, sheet_name='Depreciation Rates', index=False)

        # 4. Blowback Costs
        blowback_df.to_excel(writer, sheet_name='Blowback Costs', index=False)

        # 5. Cross-Tool Matrix
        cross_matrix.to_excel(writer, sheet_name='Cross-Tool Matrix')

        # 6. Cross-Tool Narratives
        if len(cross_narratives) > 0:
            cross_narratives.to_excel(writer, sheet_name='Cross-Tool Narratives', index=False)

        # 7. Hirschman Ratio
        h_ts = compute_hirschman_timeseries(ceic)
        if h_ts is not None:
            h_ts.to_excel(writer, sheet_name='Hirschman Ratio', index=False)

        # 8. Ga-Ge Export Data
        ga = get_ceic(ceic, 'cn_ga_export_kg')
        ge = get_ceic(ceic, 'cn_ge_export_val')
        if ga is not None:
            ga_out = ga.copy()
            ga_out.columns = ['Date', 'Gallium_Exports_kg']
            if ge is not None:
                ge_out = ge.copy()
                ge_out.columns = ['Date', 'Germanium_Exports_USD_mn']
                merged = pd.merge(ga_out, ge_out, on='Date', how='outer').sort_values('Date')
            else:
                merged = ga_out
            merged.to_excel(writer, sheet_name='Ga-Ge Export Data', index=False)

        # 8b. Financial Infrastructure Data
        cips = get_ceic(ceic, 'cn_cips_turnover')
        rmb_share = get_ceic(ceic, 'cn_rmb_global_share')
        rmb_settle = get_ceic(ceic, 'cn_rmb_settlement')
        fin_rows = []
        if cips is not None:
            for _, row in cips.iterrows():
                fin_rows.append({'Date': row['date'], 'CIPS_Turnover_RMB_T': row['value'],
                                'RMB_Global_Share': np.nan, 'RMB_Settlement_Goods_RMB_B': np.nan})
        if rmb_share is not None:
            for _, row in rmb_share.iterrows():
                fin_rows.append({'Date': row['date'], 'CIPS_Turnover_RMB_T': np.nan,
                                'RMB_Global_Share': row['value'], 'RMB_Settlement_Goods_RMB_B': np.nan})
        if rmb_settle is not None:
            for _, row in rmb_settle.iterrows():
                fin_rows.append({'Date': row['date'], 'CIPS_Turnover_RMB_T': np.nan,
                                'RMB_Global_Share': np.nan, 'RMB_Settlement_Goods_RMB_B': row['value']})
        if fin_rows:
            fin_df = pd.DataFrame(fin_rows).sort_values('Date')
            fin_df.to_excel(writer, sheet_name='Financial Infrastructure', index=False)

        # 8c. Expanded Mineral Controls Data
        sb_exp = get_ceic(ceic, 'cn_antimony_export')
        w_exp = get_ceic(ceic, 'cn_tungsten_export')
        dy_exp = get_ceic(ceic, 'cn_dysprosium_export')
        min_frames = []
        if sb_exp is not None:
            sb_out = sb_exp.copy(); sb_out.columns = ['Date', 'Antimony_Export_Tons']
            min_frames.append(sb_out)
        if w_exp is not None:
            w_out = w_exp.copy(); w_out.columns = ['Date', 'Tungsten_Export_USD_mn']
            min_frames.append(w_out)
        if dy_exp is not None:
            dy_out = dy_exp.copy(); dy_out.columns = ['Date', 'Dysprosium_Oxide_Export_USD_mn']
            min_frames.append(dy_out)
        if min_frames:
            from functools import reduce
            min_merged = reduce(lambda a, b: pd.merge(a, b, on='Date', how='outer'), min_frames)
            min_merged = min_merged.sort_values('Date')
            min_merged.to_excel(writer, sheet_name='Expanded Mineral Controls', index=False)

        # 9. Historical Calibration
        cal_table = compute_calibration_table()
        cal_table.to_excel(writer, sheet_name='Historical Calibration', index=False)

        # 10. Methodology Notes
        notes = pd.DataFrame({
            'Component': [
                'Leverage Magnitude (L)',
                'Depreciation Rate (d)',
                'Blowback Cost (B)',
                'Cross-Tool Effects (alpha)',
                'Formula',
                'Confidence Levels',
                'Data Sources',
                'Caveat: OISP',
                'Caveat: Ga/Ge',
                'Caveat: Inducement Tools',
                'Caveat: Selection Effect',
                'Caveat: OISP Compound Effect',
                'Context: Financial Infrastructure (CIPS)',
                'Context: Expanded Mineral Controls',
            ],
            'Description': [
                'Market share at chokepoint (denial), dependency ratio (market access), '
                'or portfolio share/quality (inducement).',
                'Compound annual rate of change in leverage magnitude. '
                'd = 1 - (L_t / L_0)^(1/t). Positive = depreciating.',
                'Economic cost imposed on wielder by deploying the tool.',
                'How deploying tool i affects leverage of tool j. '
                'Scale: -2 strongly undermines to +2 strongly reinforces.',
                'd = 1 - (L_t / L_0)^(1/t) where L_0 is leverage at deployment, '
                'L_t is leverage t years later.',
                'High = computed from time-series data with historical calibration. '
                'Moderate = computed with some manual inputs. '
                'Low = primarily qualitative or short time series.',
                'CEIC China Premium + Global Premium databases; '
                'USGS Mineral Commodity Summaries; AidData GCDF v3.0; '
                'DFC Annual Reports; S&P Global Market Intelligence.',
                'OISP depreciation overstated because VC decline IS the policy, '
                'not evidence of leverage erosion. Distinguish "leverage exercised" '
                'from "leverage remaining."',
                'No historical analogue at 98-99% concentration. '
                'Estimate by analogy to RE processing.',
                'BRI/DFC use portfolio scale, not market share. '
                'Depreciation formula applies but interpretation differs.',
                'Per Drezner (1999): most successful coercion ends at threat stage. '
                'Deployed tools overrepresent cases where threats failed. '
                'Estimated depreciation rates may be upper bounds.',
                'OISP depreciation reflects a compound effect of OISP + chip controls + '
                'geopolitical risk repricing. Cannot disentangle because chip controls '
                'reduce investee viability (why fund AI that cannot access H100s?). '
                'Total U.S. FDI held steady; only VC in restricted sectors collapsed. '
                'Rate reflects the denial-tool package, not OISP alone.',
                'CIPS turnover grew 564% (2018-2024), from RMB 26T to 175T. '
                'Cross-border RMB settlement for goods: RMB 4.3T (2019) to 13.7T (2025). '
                'This measures the CNAS "alternative financial infrastructure" channel. '
                'However, China\'s capital account controls constrain RMB internationalization: '
                'RMB share of global reserves remains ~1% (IMF COFER) despite surging CIPS '
                'volumes. Volume without convertibility is plumbing without pressure. '
                'CIPS is a necessary but insufficient condition for sanctions-proofing.',
                'Antimony exports went to absolute zero (0-1 tons/month) since June 2024. '
                'More severe than Ga/Ge cliff (97% drop). Dysprosium and tungsten exports '
                'also tracked. China is deploying mineral controls across an expanding set '
                'of commodities.',
            ],
        })
        notes.to_excel(writer, sheet_name='Methodology Notes', index=False)

    print(f"\nSaved: {output_path}")


# ==============================================================
# MAIN
# ==============================================================

def main():
    print("=" * 70)
    print("COERCIVE LEVERAGE INDEX -- COMPUTATION ENGINE")
    print("Preliminary Estimates, April 2026")
    print("=" * 70)

    # Setup
    os.makedirs(CHART_DIR, exist_ok=True)
    setup_style()

    # 1. Load
    print("\n[1/7] Loading data...")
    ceic, xlsx = load_all_data()

    # 2. Leverage Magnitude
    print("\n[2/7] Computing leverage magnitude...")
    leverage_df = compute_leverage_magnitude(ceic, xlsx)
    for _, row in leverage_df.iterrows():
        print(f"  {row['tool']}: L = {row['L_display']} ({row['computed_from']})")

    # 3. Depreciation Rates
    print("\n[3/7] Computing depreciation rates...")
    depreciation_df = compute_depreciation_rates(ceic, xlsx, leverage_df)
    for _, row in depreciation_df.iterrows():
        d = row['d_annual']
        d_str = f"{d:.1%}/yr" if not np.isnan(d) else 'N/A'
        print(f"  {row['tool']}: d = {d_str} [{row['confidence']}]")

    # 4. Blowback Costs
    print("\n[4/7] Estimating blowback costs...")
    blowback_df = compute_blowback_costs(ceic, xlsx)
    for _, row in blowback_df.iterrows():
        b = row['B_estimate']
        b_str = f"${b:.0f}B" if not np.isnan(b) else 'Qualitative'
        print(f"  {row['tool']}: B = {b_str}")

    # 5. Cross-Tool Matrix
    print("\n[5/7] Building cross-tool interaction matrix...")
    cross_matrix, cross_narratives = compute_cross_tool_matrix()
    nonzero = (cross_matrix != 0).sum().sum()
    print(f"  {nonzero} non-zero interactions across 7x7 matrix")

    # 6. CLM Summary Table
    print("\n[6/7] Assembling CLM summary table...")
    cli_table = assemble_cli_table(leverage_df, depreciation_df, blowback_df, cross_matrix)
    print(cli_table[['Tool', 'Category', 'Leverage Magnitude', 'Depreciation Rate (d)', 'Direction']].to_string(index=False))

    # 7. Visualizations
    print("\n[7/7] Generating visualizations...")
    plot_cli_dashboard(cli_table, depreciation_df)
    plot_hirschman_ratio(ceic)
    plot_ga_ge_cliff(ceic)
    plot_depreciation_comparison(depreciation_df)
    plot_cross_tool_matrix(cross_matrix)
    plot_re_export_trends(ceic)
    plot_blowback_costs(blowback_df)
    plot_oisp_capital_substitution(ceic)

    # Write outputs
    print("\nWriting Excel output...")
    write_outputs(cli_table, leverage_df, depreciation_df, blowback_df,
                  cross_matrix, cross_narratives, ceic)

    # Summary
    print("\n" + "=" * 70)
    print("CLM COMPUTATION COMPLETE")
    print(f"  Results:  {os.path.join(OUT_DIR, 'cli_results.xlsx')}")
    print(f"  Charts:   {CHART_DIR}/ (7 PNGs)")
    print("=" * 70)


if __name__ == '__main__':
    main()
