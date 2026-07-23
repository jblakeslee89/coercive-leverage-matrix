"""
CLM Parameters -- Manual and Qualitative Inputs
Coercive Leverage Matrix, Phase 4 Net Assessment
John Blakeslee, April 2026

All values that cannot be computed directly from CEIC time series
or the existing net assessment spreadsheet live here. This file is
designed to be readable and editable: if a calibration assumption
changes, update the relevant value and re-run cli_compute.py.
"""

CLM_PARAMS = {

    # ==========================================================
    # TOOL DEFINITIONS
    # ==========================================================
    'tools': [
        {'name': 'U.S. OISP',              'category': 'Denial',        'wielder': 'U.S.'},
        {'name': 'U.S. Chip Controls',      'category': 'Denial',        'wielder': 'U.S.'},
        {'name': 'CN RE Controls',          'category': 'Denial',        'wielder': 'China'},
        {'name': 'CN Ga/Ge Controls',       'category': 'Denial',        'wielder': 'China'},
        {'name': 'U.S. Tariffs',            'category': 'Market Access', 'wielder': 'U.S.'},
        {'name': 'BRI',                     'category': 'Inducement',    'wielder': 'China'},
        {'name': 'DFC',                     'category': 'Inducement',    'wielder': 'U.S.'},
        {'name': 'U.S. EXIM',              'category': 'Inducement',    'wielder': 'U.S.'},
    ],

    # ==========================================================
    # LEVERAGE MAGNITUDE: Manual inputs
    # ==========================================================

    # --- U.S. OISP ---
    'oisp': {
        'us_global_vc_share': 0.64,      # 64% of global VC (Crunchbase 2025)
        'deployment_year': 2023,          # EO 14105 signed August 2023
        'anticipation_year': 2022,       # Congressional discussion began; VCs restructured pre-rule
        # Capital substitution analysis (computed from CEIC):
        # FDI into China by source, normalized to 2019 = 100:
        #   Japan:     100 -> 57 by 2024 (-43%)  <-- Allied, own screening regime
        #   S. Korea:  100 -> 43 by 2024 (-57%)  <-- Allied, own screening regime
        #   Singapore: 100 -> 141 by 2024 (+41%) <-- No OISP-equivalent
        #   Germany:   100 -> 116 by 2024 (+16%) <-- No OISP-equivalent
        # FINDING: OISP works through the allied network (Japan/Korea follow U.S. lead),
        # but non-allied capital (Singapore, Germany) substitutes partially.
        # Net effect still negative for Chinese tech FDI (total collapsing), but the
        # mechanism is "U.S. plus allied coordination" not "U.S. VC dominance alone."
        # This reinforces the cross-tool finding: tariff-driven ally hedging
        # could eventually erode OISP effectiveness.
        'fdi_by_source_2024_index': {  # 2019 = 100
            'Japan': 57.1,
            'Singapore': 140.8,
            'S. Korea': 42.7,
            'Germany': 116.3,
        },
        # China high-tech FDI collapse timeline:
        # Info/Computer/Software FDI (USD mn): 2022=$23.9B -> 2023=$16.4B -> 2024=$7.4B
        # High-tech total (RMB bn): 2023=423 -> 2024=286 -> 2025=242
        # Decline began before OISP finalized = anticipation effect (Sequoia Jun 2023,
        # GGV Sept 2023, both pre-EO)
        'cn_info_tech_fdi_B': {2022: 23.9, 2023: 16.4, 2024: 7.4},
        # U.S. FDI vs U.S. VC divergence (CEIC 7141601):
        #   Total U.S. FDI into China: $2.2B (2022) -> $3.4B (2023, +52%) -> $2.7B (2024)
        #   U.S. VC in China: $8.3B (2022) -> $3.9B (2023) -> $1.3B (2024)
        #   FINDING: Total FDI held steady or spiked; VC collapsed.
        #   OISP is narrowly effective (tech-sector VC) not broadly effective (all FDI).
        #   The 33.1%/yr depreciation overstates impact; leverage is sector-specific.
        #
        #   IDENTIFICATION CAVEAT: The VC decline reflects a compound effect of three
        #   simultaneous forces: (1) OISP restrictions on the investment itself,
        #   (2) chip controls reducing competitive viability of Chinese AI investees
        #   (why fund a company that can't access H100s?), and (3) broader geopolitical
        #   risk repricing (Xi's tech crackdowns, post-2021 VC correction).
        #   These channels are mutually reinforcing (alpha = +1 between chip controls
        #   and OISP in the cross-tool matrix). Disentangling individual contributions
        #   would require deal-level VC data disaggregated by sector and investment
        #   stage (PitchBook/Crunchbase, not CEIC). A timing test is inconclusive:
        #   chip controls (Oct 2022) preceded OISP (Aug 2023) by 10 months, and the
        #   VC decline was already in progress during early 2023 (consistent with
        #   either chip-discouragement or OISP anticipation).
        #   The 33.1%/yr rate should be understood as compound depreciation from the
        #   denial-tool PACKAGE, not the marginal effect of OISP alone.
        'us_fdi_total_into_china': {
            2019: 2686, 2020: 2305, 2021: 2467, 2022: 2215,
            2023: 3360, 2024: 2737,  # Note: 2023 spike, 2024 still above 2022
        },
        # Cross-border RMB settlement surging (financial infrastructure alternative):
        #   2019: RMB 4,250B -> 2023: RMB 10,690B -> 2025: RMB 13,720B (3.2x in 6 years)
        #   This measures financial infrastructure diversification (CNAS channel)
        'rmb_settlement_goods_bn': {
            2019: 4250, 2020: 3024, 2021: 5770, 2022: 6396,
            2023: 10690, 2024: 10350, 2025: 13720,
        },
        'source': 'CEIC 531887517, 80995701, 7139201, 7139701, 7139801, 7140401, '
                  '7141601, 321744101, 403707757; Crunchbase; S&P Global',
    },

    # --- U.S. Chip Controls ---
    # Now partially computed from UN Comtrade HS 8542/8486 data
    'chip_controls': {
        'L_euv': 1.00,                   # ASML monopoly on EUV lithography
        'L_leading_logic': 0.90,         # TSMC + Samsung: ~90% leading-edge
        'L_hbm': 0.85,                   # High-bandwidth memory
        'L_composite': 0.92,             # Weighted average for CLM table
        'L_euv_2026': 1.00,              # No depreciation pathway
        'L_logic_2026': 0.85,            # Slight erosion (Huawei/SMIC progress)
        'deployment_year': 2022,          # October 7, 2022
        # Comtrade data (HS 8542): China IC self-sufficiency ratio
        # Export/Import ratio as proxy for domestic substitution
        'cn_ic_self_sufficiency': {
            2018: 0.272, 2019: 0.333, 2020: 0.334,
            2021: 0.356, 2022: 0.371, 2023: 0.389, 2024: 0.414,
        },
        # China semiconductor equipment imports (HS 8486, $B)
        'cn_equip_imports_B': {
            2018: 30.8, 2019: 26.4, 2020: 31.6, 2021: 41.0,
            2022: 34.7, 2023: 39.6, 2024: 47.1,
        },
        'source': 'UN Comtrade HS 8542/8486; SEMI; SIA',
    },

    # --- CN Anti-Sanctions Law ---

    # --- U.S. EXIM Bank ---
    'exim': {
        'portfolio_B': 8.4,               # FY2024 total transactions
        'statutory_cap_B': 135.0,         # Statutory lending limit
        'utilization_rate': 0.25,         # ~25% of cap utilized
        'ctep_B': 5.9,                    # CTEP cumulative through FY2025
        'ctep_sunset': '2026-12-31',      # Sunsets Dec 2026 absent reauthorization
        'china_eca_avg_B': 25.0,          # China ECA annual average ($25B)
        'us_exim_avg_B': 3.0,             # U.S. EXIM annual average (~$3B)
        'fy24_jobs': 38000,               # Jobs supported
        'fy24_small_biz_pct': 0.85,       # 85% supporting small businesses
        'global_rank': 7,                 # 7th largest ECA globally (2024)
        'source': 'EXIM Annual Reports; EXIM Competitiveness Reports 2024-2025; CRS',
    },

    # --- CN RE Processing (mining share from CEIC; processing is not) ---
    'cn_re_processing': {
        'L_0': 0.98,                     # ~98% processing share in 2010
        'L_t': 0.875,                    # 85-90% in 2024, midpoint
        'year_0': 2010,
        'year_t': 2024,
        'source': 'IEA; USGS; methodology paper Table 3.2',
    },

    # --- World production totals (USGS MCS 2024/2025 estimates) ---
    # These are the denominators for computing China's production share
    'world_production': {
        're_mining_mt': 390000,          # World REO production 2024
        'gallium_mt': 740,               # World gallium production 2024
        'germanium_mt': 220,             # World germanium production 2024
        'antimony_mt': 83000,            # World antimony production 2024
        'graphite_mt': 1600000,          # World graphite production 2024
        'source': 'USGS Mineral Commodity Summaries 2025',
    },

    # --- BRI ---
    'bri': {
        'cumulative_T': 1.399,           # $1.399T through 2025
        'spending_2025_B': 213.5,        # Record $213.5B in 2025
        'performing_share_2014': 0.87,   # 87% performing in 2014
        'performing_share_2021': 0.42,   # 42% performing by 2021
        'rescue_lending_2014': 0.13,     # 13% rescue in 2014
        'rescue_lending_2024': 0.58,     # 58% rescue by 2024
        'waste_fraction': 0.33,          # >1/3 waste/mismanagement (AidData)
        # AEI CGIT cross-check (2005-2019, "troubled transaction" flag):
        #   2014: 88.2% performing; 2019: 89.6% performing (flat, not declining)
        #   CGIT uses a narrower definition (blocked/failed deals) vs. AidData's
        #   broader loan-performance measure (cost overruns, low utilization, debt distress).
        #   The 9.9%/yr depreciation reflects AidData's broader methodology.
        #   CGIT suggests quality depreciation may be overstated by AidData, OR that
        #   the real deterioration occurred post-2019 (COVID, debt crises) which CGIT
        #   does not cover. The truth likely lies between the two estimates.
        'cgit_performing_2014': 0.882,
        'cgit_performing_2019': 0.896,
        'source': 'AidData GCDF v3.0; Green FDC; Horn et al. 2023; '
                  'AEI CGIT (2005-2019) for cross-check',
    },

    # --- DFC ---
    'dfc': {
        'portfolio_B': 51.5,             # $51.5B committed (FY2025)
        'cap_B': 205.0,                  # Portfolio cap doubled to $205B
        'top_tier_fraction': 0.57,       # 57% "exceptionally" or "highly" impactful
        'fy2024_commitments_B': 12.0,    # Record $12B in FY2024
        'utilization_rate': 0.25,        # ~25% of cap utilized
        'source': 'DFC Annual Reports; CGD; CRS',
    },

    # ==========================================================
    # TRADE DIVERSION DATA (computed from CEIC)
    # ==========================================================
    'trade_diversion': {
        # Hirschman ratio depreciation acceleration
        'pre_escalation_d': 0.031,        # 3.1%/yr (2017-2022)
        'post_escalation_d': 0.120,       # 12.0%/yr (2022-2025)
        'acceleration_factor': 3.9,       # Post/pre ratio
        # ASEAN export growth (2025 YoY)
        'asean_growth_2025': 0.134,       # +13.4%
        'asean_total_2025_B': 665,        # $665B
        # EU export growth (2025 YoY)
        'eu_growth_2025': 0.084,          # +8.4%
        'eu_total_2025_B': 560,           # $560B
        # Allied hedging agreements post-Liberation Day
        'hedging_agreements_post_april2025': 5,
        'hedging_agreements_2017_2023': 2,
        'agreement_acceleration': 5.0,    # ~5x rate
        'source': 'Computed from CEIC 389727017, 352660201, 521894727, 521894747',
    },

    # ==========================================================
    # CHIP CONTROLS: COMTRADE DATA (HS 8542, 8486)
    # ==========================================================
    'comtrade': {
        'source_file': 'external_data/comtrade_semiconductors.csv',
        # China IC self-sufficiency rising: 27.2% (2018) to 41.4% (2024)
        # This is the chip controls depreciation signal
        'cn_ic_selfsuff_2018': 0.272,
        'cn_ic_selfsuff_2024': 0.414,
        'cn_ic_selfsuff_d': None,         # Computed in cli_compute.py
        # Equipment imports surging despite controls (stockpiling)
        'cn_equip_2022_B': 34.7,
        'cn_equip_2024_B': 47.1,
        'cn_equip_change': 0.356,         # +35.6%
        'source': 'UN Comtrade API; HS 8542, 8486',
    },

    # ==========================================================
    # HISTORICAL CALIBRATION (Table 3.2)
    # ==========================================================
    'calibration': [
        {
            'case': 'China RE mining (post-2010)',
            'L_0': 0.97, 'L_t': 0.69, 't': 14,
            'd_computed': None,  # Will be computed
            'mechanism': 'Australia, U.S., Myanmar, India expanded extraction',
        },
        {
            'case': 'China RE processing (post-2010)',
            'L_0': 0.98, 'L_t': 0.87, 't': 14,
            'd_computed': None,
            'mechanism': 'Lynas (Australia/Malaysia); capital intensity slows replication',
        },
        {
            'case': 'OPEC oil (post-1973)',
            'L_0': 0.55, 'L_t': 0.30, 't': 50,
            'd_computed': None,
            'mechanism': 'North Sea, Alaska, shale revolution, renewables',
        },
        {
            'case': 'Japan DRAM (post-1986)',
            'L_0': 0.80, 'L_t': 0.001, 't': 25,
            'd_computed': None,
            'mechanism': 'South Korea, Taiwan fabrication; total displacement',
        },
    ],

    # ==========================================================
    # CROSS-TOOL ALPHA MATRIX (Table 3.5)
    # Values: -2 strongly undermines, -1 weakens, 0 neutral,
    #         +1 reinforces, +2 strongly reinforces
    # ==========================================================
    'alpha_matrix': {
        # U.S. Tariffs undermine U.S. denial tools (ally hedging)
        ('U.S. Tariffs', 'U.S. OISP'):         -2,
        ('U.S. Tariffs', 'U.S. Chip Controls'): -1,
        ('U.S. Tariffs', 'DFC'):                -1,

        # U.S. Tariffs push China toward retaliation
        ('U.S. Tariffs', 'CN RE Controls'):     +1,
        ('U.S. Tariffs', 'CN Ga/Ge Controls'):  +1,
        ('U.S. Tariffs', 'BRI'):                +1,

        # U.S. denial tools mutually reinforce
        ('U.S. OISP', 'U.S. Chip Controls'):    +1,
        ('U.S. Chip Controls', 'U.S. OISP'):    +1,

        # Chip controls trigger mineral retaliation
        ('U.S. Chip Controls', 'CN Ga/Ge Controls'): +1,
        ('U.S. Chip Controls', 'CN RE Controls'):     +1,

        # Chinese mineral controls validate allied diversification
        ('CN RE Controls', 'U.S. OISP'):          +1,
        ('CN RE Controls', 'U.S. Chip Controls'):  +1,
        ('CN Ga/Ge Controls', 'U.S. OISP'):        +1,
        ('CN Ga/Ge Controls', 'U.S. Chip Controls'): +1,

        # BRI depreciation opens space for DFC (in theory)
        ('BRI', 'DFC'):                          +1,

        # EXIM interactions
        ('U.S. Tariffs', 'U.S. EXIM'):           -1,   # Trade disruption undermines export credit credibility
        ('U.S. EXIM', 'DFC'):                    +1,   # Complementary development tools
        ('BRI', 'U.S. EXIM'):                    +1,   # BRI backlash creates EXIM opportunities

        # Anti-Sanctions Law interactions
    },

    # Basis classification for each alpha score:
    # EMPIRICAL = grounded in computed statistics from time-series data
    # OBSERVATIONAL = grounded in documented events/policy responses
    # ANALOGICAL = inferred from parallel dynamics or compound effects
    # JUDGMENT = analytical assessment without direct evidence
    'alpha_basis': {
        ('U.S. Tariffs', 'U.S. OISP'):          'EMPIRICAL',   # Allied FDI divergence: 79pp; hedging agreements 5x
        ('U.S. Tariffs', 'U.S. Chip Controls'):  'OBSERVATIONAL', # Same mechanism but harder chokepoint
        ('U.S. Tariffs', 'DFC'):                 'OBSERVATIONAL', # Credibility erosion from partner hedging
        ('U.S. Tariffs', 'CN RE Controls'):      'OBSERVATIONAL', # Escalation sequence documented
        ('U.S. Tariffs', 'CN Ga/Ge Controls'):   'OBSERVATIONAL', # Escalation sequence documented
        ('U.S. Tariffs', 'BRI'):                 'OBSERVATIONAL', # Demand for alternatives from disruption
        ('U.S. Tariffs', 'U.S. EXIM'):           'OBSERVATIONAL', # Credibility erosion
        ('U.S. Chip Controls', 'CN Ga/Ge Controls'): 'EMPIRICAL', # Response lag: 9mo to 1 day (270x compression)
        ('U.S. Chip Controls', 'CN RE Controls'):     'EMPIRICAL', # Same escalation dynamic
        ('U.S. Chip Controls', 'U.S. OISP'):    'ANALOGICAL',  # Compound VC decline (cannot disentangle)
        ('U.S. OISP', 'U.S. Chip Controls'):    'ANALOGICAL',  # Same compound effect
        ('CN RE Controls', 'U.S. OISP'):         'OBSERVATIONAL', # MSP expansion, allied diversification
        ('CN RE Controls', 'U.S. Chip Controls'): 'OBSERVATIONAL', # Alliance galvanization
        ('CN Ga/Ge Controls', 'U.S. OISP'):      'OBSERVATIONAL', # Same mechanism
        ('CN Ga/Ge Controls', 'U.S. Chip Controls'): 'OBSERVATIONAL',
        ('BRI', 'DFC'):                          'OBSERVATIONAL', # DFC cap tripled post-BRI backlash
        ('BRI', 'U.S. EXIM'):                    'OBSERVATIONAL',
        ('U.S. EXIM', 'DFC'):                    'JUDGMENT',     # Complementary tools (assumed)
    },

    'alpha_narratives': {
        ('U.S. Tariffs', 'U.S. OISP'):
            'Tariff uncertainty pushes allies to hedge via EU-India FTA, EU-Mercosur, CAFTA 3.0. '
            'Hedging directly undermines the allied coordination OISP requires.',
        ('U.S. Tariffs', 'U.S. Chip Controls'):
            'Same ally-hedging mechanism. Partners cannot commit to long-term tech bloc '
            'alignment when trade rules keep shifting.',
        ('U.S. Chip Controls', 'CN Ga/Ge Controls'):
            'Dec 2, 2024 expanded chip controls triggered Dec 3 Ga/Ge U.S.-specific ban. '
            'Response lag compressed to 1 day.',
        ('CN RE Controls', 'U.S. Chip Controls'):
            'Each Chinese mineral restriction validates the U.S. argument for supply chain '
            'diversification and strengthens allied industrial policy coordination.',
        ('BRI', 'DFC'):
            'BRI debt distress increases demand for alternative development finance. '
            'But USAID shutdown and DFC deployment speed limit realized effect to near-zero.',
        ('U.S. Tariffs', 'DFC'):
            'U.S. trade disruption reduces credibility as reliable economic partner, '
            'undermining DFC\'s soft-power value proposition.',
    },

    # ==========================================================
    # CEIC SERIES ID MAPPING
    # ==========================================================
    'ceic_ids': {
        # Trade flows (Hirschman ratio)
        'cn_exports_total':     352660201,
        'cn_trade_balance':     352660401,
        'cn_exports_to_us':     389727017,
        'cn_exports_asean_ytd': 521894727,
        'cn_exports_eu_ytd':    521894747,
        'us_imports_china':     41899501,
        'us_exports_china':     41366701,
        # Mineral exports
        'cn_re_export_vol':     321855101,
        'cn_re_export_val':     321854101,
        'cn_ga_export_kg':      509606997,
        'cn_ge_export_val':     52964301,
        'cn_ge_oxide_vol':      145756701,
        # Mineral production
        'cn_re_production':     43792601,
        'cn_ga_production':     410487397,
        'cn_ge_production':     301489004,
        'cn_sb_production':     43787201,
        'cn_graphite_prod':     43791801,
        'world_re_reserves':    680068407,
        # Investment
        'cn_fdi_utilized':      8013301,
        'cn_odi_annual':        143300101,
        'cn_odi_ytd':           307496001,
        'cn_odi_to_us':         124251301,
        'cn_vc_paid_in':        403707767,
        # Blowback
        'us_import_price_cn':   52661601,
        'us_tariff_rate':       274748502,
        # Macro
        'cn_gdp':               369703417,
        'cn_gerd':              477710547,
        'cn_berd':              477700397,
        # OISP capital substitution
        'cn_fdi_hitech':        531887517,
        'cn_fdi_hitech_mfg':    531887497,
        'cn_fdi_hitech_svc':    531887527,
        'cn_fdi_info_tech':     80995701,
        'cn_fdi_from_japan':    7139201,
        'cn_fdi_from_singapore': 7139701,
        'cn_fdi_from_korea':    7139801,
        'cn_fdi_from_germany':  7140401,
        'sg_inward_fdi':        319795202,
        # New series (April 8 pull)
        'cn_fdi_from_us':       7141601,
        'cn_hitech_exports':    275811602,
        'cn_export_brazil':     51841601,
        'cn_rmb_settlement':    321744101,
        'cn_pe_paid_in':        403707757,
        'cn_rd_fte':            522797497,
        # Tier 1+2 series (April 8 exploration)
        'cn_ic_production':     3744501,
        'cn_semi_equip_import': 449244827,
        'cn_cips_turnover':     539884867,
        'cn_antimony_export':   52944401,
        'cn_ic_design_revenue': 315922901,
        'cn_dysprosium_export': 145867001,
        'cn_tungsten_export':   52959701,
        'cn_rmb_global_share':  559752437,
        'cn_ic_import_japan':   580973607,
        'cn_ic_import_korea':   581364487,
    },

    # Unit multipliers for CEIC series where raw unit differs from display
    'unit_multipliers': {
        509606997: 1000,  # kg th -> kg
    },

    # ==========================================================
    # VISUALIZATION
    # ==========================================================
    'viz': {
        'us_color': '#2166ac',
        'cn_color': '#b2182b',
        'neutral_color': '#636363',
        'positive_color': '#1a9850',
        'negative_color': '#d73027',
        'event_lines': {
            '2018-03': 'Section 301\nTariffs',
            '2022-10': 'Oct 7 Chip\nControls',
            '2023-07': 'Ga/Ge\nControls',
            '2023-08': 'OISP\nEO 14105',
            '2025-04': 'Liberation\nDay',
        },
        'dpi': 300,
        'figsize_wide': (14, 6),
        'figsize_square': (10, 8),
        'source_note': 'Source: Author calculations from CEIC, USGS, AidData, DFC.\nPreliminary Estimates \u2014 CLM Working Paper, Blakeslee 2026.',
    },
}
