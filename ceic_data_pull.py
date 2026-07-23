"""
CEIC Data Pull for Phase 4 Net Assessment & CLM Framework
Author: John Blakeslee
Date: 2026-04-07
Purpose: Pull time-series data from CEIC relevant to the Coercive Leverage Matrix
         and U.S.-China competition net assessment.

Replication: Run this script with a valid CEIC API token. All series IDs, search
             keywords, and pull parameters are logged to ceic_pull_log.md.

Requirements:
    pip install --extra-index-url https://downloads.ceicdata.com/python ceic_api_client
    pip install pandas openpyxl
"""

import warnings
warnings.filterwarnings('ignore')

import os
import sys
import json
import pandas as pd
from datetime import datetime
from ceic_api_client.api_client import ApiClient
from ceic_api_client.apis.series_api import SeriesApi

# ============================================================
# CONFIGURATION
# ============================================================

TOKEN = os.environ.get('CEIC_TOKEN', 'YOUR_TOKEN_HERE')  # Set via: export CEIC_TOKEN=your_token

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_XLSX = os.path.join(OUTPUT_DIR, 'CEIC_Data_Pull.xlsx')
LOG_FILE = os.path.join(OUTPUT_DIR, 'ceic_pull_log.md')

# ============================================================
# SERIES MANIFEST
# Each entry: (human_label, ceic_series_id, sheet_name, notes)
# Organized by CLM category
# ============================================================

SERIES_MANIFEST = [
    # -------------------------------------------------------
    # 1. CRITICAL MINERALS: Leverage Magnitude (Denial Tools)
    #    China's production = numerator for market share calcs
    # -------------------------------------------------------
    ("China Rare Earth Production (USGS, MT)", 43792601,
     "Minerals_Production",
     "USGS annual; REO equivalent. For CLM leverage magnitude."),

    ("China Rare Earth Reserves (USGS, MT th)", 680068287,
     "Minerals_Production",
     "USGS annual; reserves baseline."),

    ("China Gallium Production (USGS, MT)", 410487397,
     "Minerals_Production",
     "USGS annual. CLM: ~98% global share."),

    ("China Germanium Production (USGS, MT)", 301489004,
     "Minerals_Production",
     "USGS annual. CLM: 60-68% global share."),

    ("China Antimony Production (USGS, MT)", 43787201,
     "Minerals_Production",
     "USGS annual; mine output, Sb content."),

    ("China Antimony Production (NFM, ton th)", 234405501,
     "Minerals_Production",
     "China NFM annual series; cross-check."),

    ("China Graphite Production (USGS, MT)", 43791801,
     "Minerals_Production",
     "USGS annual. CLM: ~78% global share."),

    # Global totals for share calculations
    ("World Rare Earth Reserves (USGS, MT th)", 680068407,
     "Minerals_Production",
     "USGS world total reserves; denominator for share calc."),

    # -------------------------------------------------------
    # 2. MINERAL EXPORTS: Depreciation tracking
    #    Monthly data captures July 2023 Ga/Ge controls impact
    # -------------------------------------------------------
    ("China RE Export: Ore/Metal/Compound (tons, monthly)", 321855101,
     "Mineral_Exports",
     "Monthly volume. Key for tracking export control impact."),

    ("China RE Export: Ore/Metal/Compound (USD mn, monthly)", 321854101,
     "Mineral_Exports",
     "Monthly value. Revenue impact of controls."),

    ("China RE Total Export (tons, monthly)", 160747101,
     "Mineral_Exports",
     "Broader RE export aggregate."),

    ("China Gallium Export: Wrought (kg th, monthly)", 509606997,
     "Mineral_Exports",
     "HS8 monthly. Shows July 2023 cliff."),

    ("China Gallium Export: Wrought (USD mn, monthly)", 509440197,
     "Mineral_Exports",
     "HS8 monthly value."),

    ("China Gallium Export: Unwrought (USD mn, yearly)", 312418701,
     "Mineral_Exports",
     "Annual unwrought gallium."),

    ("China Germanium & Articles Export (USD mn, monthly)", 52964301,
     "Mineral_Exports",
     "Monthly germanium. Shows controls impact."),

    ("China Germanium Oxide Export (tons, monthly)", 145756701,
     "Mineral_Exports",
     "Monthly volume; germanium oxide + zirconium dioxide."),

    ("China Germanium Oxide Export (USD mn, monthly)", 145856501,
     "Mineral_Exports",
     "Monthly value."),

    # -------------------------------------------------------
    # 3. TRADE FLOWS: CLM Depreciation (Market Access Tools)
    #    China export reorientation away from U.S.
    # -------------------------------------------------------
    ("China Total Exports FOB (RMB mn, monthly)", 352660201,
     "Trade_Flows",
     "China customs; revised series. Denominator for share calcs."),

    ("China Trade Balance (RMB mn, monthly)", 352660401,
     "Trade_Flows",
     "Monthly trade balance; revised series."),

    ("China Export to U.S. (RMB mn, monthly)", 389727017,
     "Trade_Flows",
     "Monthly. Key for CLM: U.S. share of China exports declining."),

    ("China Export to U.S. YTD (USD mn, monthly)", 521894347,
     "Trade_Flows",
     "YTD cumulative in USD."),

    ("China Export to ASEAN YTD (USD mn, monthly)", 521894727,
     "Trade_Flows",
     "YTD. Trade diversion target #1."),

    ("China Export to ASEAN YoY (%, monthly)", 521900087,
     "Trade_Flows",
     "YoY growth rate; shows +13.4% in 2025."),

    ("China Export to EU YTD (USD mn, monthly)", 521894747,
     "Trade_Flows",
     "YTD. Trade diversion target #2."),

    ("China Export to S. Africa (USD mn, monthly)", 51836001,
     "Trade_Flows",
     "Proxy for Africa trade. Largest African partner."),

    # China imports from U.S. (reciprocal view)
    ("China Import from U.S. (RMB mn, monthly)", 389729497,
     "Trade_Flows",
     "Monthly. Chinese customs data."),

    # U.S. side: imports from China
    ("U.S. Imports from China (USD mn, monthly)", 41899501,
     "Trade_Flows",
     "U.S. Census CIF data. Shows tariff impact on trade volume."),

    ("U.S. Exports to China (USD mn, monthly)", 41366701,
     "Trade_Flows",
     "U.S. Census FAS data."),

    # -------------------------------------------------------
    # 4. TARIFF / PRICE DATA: CLM Blowback Costs
    # -------------------------------------------------------
    ("U.S. Import Price Index: China (Dec2003=100, monthly)", 52661601,
     "Tariff_Blowback",
     "BLS. Measures tariff pass-through to U.S. import prices."),

    ("U.S. Tariff Rate: Applied Weighted Mean (%, yearly)", 274748502,
     "Tariff_Blowback",
     "World Bank. Overall U.S. tariff rate."),

    ("U.S. Tariff Rate: Applied Simple Mean (%, yearly)", 274691902,
     "Tariff_Blowback",
     "World Bank. Simple mean tariff."),

    # -------------------------------------------------------
    # 5. INVESTMENT: CLM Denial Tools (OISP context)
    # -------------------------------------------------------
    ("China FDI Utilized: Total YTD (USD mn, monthly)", 8013301,
     "Investment",
     "Monthly. Shows FDI decline post-OISP."),

    ("China FDI Utilized: Total (USD mn, yearly)", 8011201,
     "Investment",
     "Annual FDI total."),

    ("China Outward Direct Investment (USD mn, yearly)", 143300101,
     "Investment",
     "Annual ODI. Context for outbound flows."),

    ("China ODI YTD (USD mn, monthly)", 307496001,
     "Investment",
     "Monthly cumulative ODI."),

    ("China ODI to U.S. (USD mn, yearly)", 124251301,
     "Investment",
     "Annual. Shows bilateral investment decline."),

    ("China Private Fund: VC Product Count (monthly)", 403707747,
     "Investment",
     "Number of VC fund products; proxy for domestic VC activity."),

    ("China Private Fund: VC Paid-in Scale (RMB bn, monthly)", 403707767,
     "Investment",
     "VC fund size. Shows govt guidance fund growth."),

    ("China Private Fund: PE+VC Product Count (monthly)", 388488127,
     "Investment",
     "Broader PE/VC universe."),

    # -------------------------------------------------------
    # 6. MACRO CONTEXT
    # -------------------------------------------------------
    ("China GDP (RMB bn, quarterly)", 369703417,
     "Macro",
     "Quarterly GDP. Context for all CLM calculations."),

    ("China GDP per Capita (RMB, yearly)", 2126701,
     "Macro",
     "Annual."),

    ("China GERD R&D Expenditure (RMB mn, yearly)", 477710547,
     "Macro",
     "Gross domestic R&D spending. S&T competition context."),

    ("China Business R&D (BERD) (RMB mn, yearly)", 477700397,
     "Macro",
     "Private-sector R&D."),

    ("China R&D: Expenditure: R&D Institutions (RMB mn, yearly)", 133846901,
     "Macro",
     "Government R&D institutions."),
]


# ============================================================
# PULL ENGINE
# ============================================================

def pull_series(series_api, series_id, token):
    """Pull a single series and return (metadata_dict, dataframe)."""
    result = series_api.get_series(id=str(series_id), token=token)
    if not result.data:
        return None, None

    series = result.data[0]
    meta = series.metadata

    # Extract metadata
    meta_dict = {
        'id': meta.id,
        'name': meta.name,
        'country': meta.country.get('name', '') if isinstance(meta.country, dict) else str(meta.country),
        'frequency': meta.frequency.get('name', '') if isinstance(meta.frequency, dict) else str(meta.frequency),
        'unit': meta.unit.get('name', '') if isinstance(meta.unit, dict) else str(meta.unit),
    }

    # Extract time points
    rows = []
    if series.time_points:
        for tp in series.time_points:
            rows.append({
                'date': tp.date,
                'value': tp.value,
                'status': getattr(tp, 'status', None),
            })

    df = pd.DataFrame(rows)
    if not df.empty:
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date').reset_index(drop=True)

    return meta_dict, df


def main():
    print("=" * 70)
    print("CEIC DATA PULL FOR PHASE 4 NET ASSESSMENT & CLM")
    print(f"Run time: {datetime.now().isoformat()}")
    print("=" * 70)

    api_client = ApiClient()
    series_api = SeriesApi(api_client=api_client)

    # Collect results by sheet
    sheets = {}  # sheet_name -> list of (label, df_with_meta)
    log_entries = []
    errors = []

    for label, series_id, sheet_name, notes in SERIES_MANIFEST:
        print(f"\nPulling: {label} (ID: {series_id})...")
        try:
            meta, df = pull_series(series_api, series_id, TOKEN)
            if df is not None and not df.empty:
                # Add label column for clarity in the spreadsheet
                df.insert(0, 'series', label)
                df.insert(1, 'ceic_id', series_id)

                if sheet_name not in sheets:
                    sheets[sheet_name] = []
                sheets[sheet_name].append(df)

                date_range = f"{df['date'].min().strftime('%Y-%m')} to {df['date'].max().strftime('%Y-%m')}"
                n_obs = len(df)
                print(f"  OK: {n_obs} observations, {date_range}")
                print(f"  Unit: {meta['unit']} | Freq: {meta['frequency']}")

                log_entries.append({
                    'label': label,
                    'ceic_id': series_id,
                    'ceic_name': meta['name'],
                    'unit': meta['unit'],
                    'frequency': meta['frequency'],
                    'observations': n_obs,
                    'date_range': date_range,
                    'sheet': sheet_name,
                    'notes': notes,
                    'status': 'OK',
                })
            else:
                print(f"  WARNING: No data returned.")
                log_entries.append({
                    'label': label,
                    'ceic_id': series_id,
                    'ceic_name': '',
                    'unit': '',
                    'frequency': '',
                    'observations': 0,
                    'date_range': '',
                    'sheet': sheet_name,
                    'notes': notes,
                    'status': 'NO DATA',
                })
        except Exception as e:
            err_msg = str(e)[:200]
            print(f"  ERROR: {err_msg}")
            errors.append((label, series_id, err_msg))
            log_entries.append({
                'label': label,
                'ceic_id': series_id,
                'ceic_name': '',
                'unit': '',
                'frequency': '',
                'observations': 0,
                'date_range': '',
                'sheet': sheet_name,
                'notes': notes,
                'status': f'ERROR: {err_msg}',
            })

    # -------------------------------------------------------
    # Write Excel
    # -------------------------------------------------------
    print(f"\n{'='*70}")
    print("Writing Excel output...")

    with pd.ExcelWriter(OUTPUT_XLSX, engine='openpyxl') as writer:
        # Manifest/index sheet first
        manifest_df = pd.DataFrame(log_entries)
        manifest_df.to_excel(writer, sheet_name='_Manifest', index=False)

        # Data sheets
        for sheet_name, dfs in sorted(sheets.items()):
            combined = pd.concat(dfs, ignore_index=True)
            # Truncate sheet name to 31 chars (Excel limit)
            safe_name = sheet_name[:31]
            combined.to_excel(writer, sheet_name=safe_name, index=False)
            print(f"  Sheet '{safe_name}': {len(combined)} rows across {len(dfs)} series")

    print(f"\nSaved: {OUTPUT_XLSX}")

    # -------------------------------------------------------
    # Write Replication Log
    # -------------------------------------------------------
    with open(LOG_FILE, 'w') as f:
        f.write("# CEIC Data Pull Replication Log\n\n")
        f.write(f"**Pull date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Script:** `ceic_data_pull.py`\n")
        f.write(f"**Output:** `{os.path.basename(OUTPUT_XLSX)}`\n")
        f.write(f"**CEIC SDK version:** ceic-api-client (pip)\n\n")

        f.write("## Series Pulled\n\n")
        f.write("| # | Label | CEIC ID | CEIC Name | Freq | Unit | Obs | Date Range | Sheet | Status |\n")
        f.write("|---|-------|---------|-----------|------|------|-----|------------|-------|--------|\n")
        for i, entry in enumerate(log_entries, 1):
            f.write(f"| {i} | {entry['label']} | {entry['ceic_id']} | "
                    f"{entry['ceic_name'][:50]} | {entry['frequency']} | "
                    f"{entry['unit']} | {entry['observations']} | "
                    f"{entry['date_range']} | {entry['sheet']} | {entry['status']} |\n")

        f.write("\n## CLM Framework Mapping\n\n")
        f.write("### Denial Tools (Leverage Magnitude)\n")
        f.write("- **China mineral production series** (Minerals_Production sheet): "
                "Numerator for market share calculations. Divide by world totals "
                "to get CLM leverage magnitude for each mineral.\n")
        f.write("- **Mineral export series** (Mineral_Exports sheet): "
                "Monthly data captures the impact of July 2023 Ga/Ge controls "
                "and April 2025 RE controls. Use for depreciation rate estimation.\n\n")

        f.write("### Market Access Tools (Trade Diversion / Depreciation)\n")
        f.write("- **China export by destination** (Trade_Flows sheet): "
                "China exports to U.S. as share of total = Hirschman dependency ratio. "
                "Declining share = CLM depreciation of U.S. tariff leverage.\n")
        f.write("- **Export reorientation to ASEAN/EU/Africa**: "
                "Quantifies trade diversion channels.\n\n")

        f.write("### Blowback Costs\n")
        f.write("- **U.S. Import Price Index from China** (Tariff_Blowback sheet): "
                "Rising index = tariff pass-through to U.S. consumers.\n")
        f.write("- **U.S. tariff rates**: Baseline for effective rate calculations.\n\n")

        f.write("### Investment / OISP Context\n")
        f.write("- **China FDI Utilized** (Investment sheet): "
                "Declining FDI = signal of OISP + geopolitical decoupling effect.\n")
        f.write("- **China VC fund data**: "
                "Tracks domestic capital substitution (govt guidance funds replacing foreign VC).\n")
        f.write("- **China ODI to U.S.**: "
                "Bilateral investment collapse.\n\n")

        f.write("### Macro Context\n")
        f.write("- **GDP, R&D spending** (Macro sheet): "
                "Structural foundations for CLM. OISP works because U.S. VC is dominant; "
                "R&D spending shows China's capacity to develop substitutes.\n\n")

        if errors:
            f.write("## Errors\n\n")
            for label, sid, err in errors:
                f.write(f"- **{label}** (ID: {sid}): {err}\n")
            f.write("\n")

        f.write("## Replication Instructions\n\n")
        f.write("1. Install CEIC Python SDK: "
                "`pip install --extra-index-url https://downloads.ceicdata.com/python ceic_api_client`\n")
        f.write("2. Install pandas: `pip install pandas openpyxl`\n")
        f.write("3. Generate a CEIC API token from your CDMNext profile\n")
        f.write("4. Update the `TOKEN` variable in `ceic_data_pull.py`\n")
        f.write("5. Run: `python3 ceic_data_pull.py`\n")
        f.write("6. Output: `CEIC_Data_Pull.xlsx` with one sheet per data category\n")

    print(f"Saved: {LOG_FILE}")

    # Summary
    total_ok = sum(1 for e in log_entries if e['status'] == 'OK')
    total_err = sum(1 for e in log_entries if e['status'].startswith('ERROR'))
    total_nodata = sum(1 for e in log_entries if e['status'] == 'NO DATA')
    total_obs = sum(e['observations'] for e in log_entries)
    print(f"\n{'='*70}")
    print(f"SUMMARY: {total_ok} series pulled, {total_obs} total observations")
    if total_err:
        print(f"         {total_err} errors")
    if total_nodata:
        print(f"         {total_nodata} series with no data")
    print(f"{'='*70}")


if __name__ == '__main__':
    main()
