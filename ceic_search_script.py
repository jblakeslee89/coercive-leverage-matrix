import warnings; warnings.filterwarnings('ignore')
import sys
import csv
import time
from ceic_api_client.pyceic import Ceic

Ceic.login(os.environ.get("CEIC_USER", ""), os.environ.get("CEIC_PASS", ""))  # Set via environment variables
print("Login OK", flush=True)

EXISTING = {352660201, 352660401, 389727017, 521894727, 521894747, 41899501, 41366701,
321855101, 321854101, 509606997, 52964301, 145756701,
43792601, 410487397, 301489004, 43787201, 43791801, 680068407,
8013301, 143300101, 307496001, 124251301, 403707767,
531887517, 531887497, 531887527, 80995701,
7139201, 7139701, 7139801, 7140401, 319795202,
52661601, 274748502, 369703417, 477710547, 477700397}

results = []
seen_ids = set(EXISTING)

def search_and_collect(keyword, category, note):
    try:
        result = Ceic.search(keyword=keyword, limit=5)
        items = result.data.items
        found = 0
        for item in items:
            m = item.metadata
            if m.id not in seen_ids:
                seen_ids.add(m.id)
                country_val = ''
                try:
                    country_val = m.country.name if hasattr(m.country, 'name') else str(m.country)
                except: pass
                freq_val = ''
                try:
                    freq_val = m.frequency.name if hasattr(m.frequency, 'name') else str(m.frequency)
                except: pass
                unit_val = ''
                try:
                    unit_val = m.unit.name if hasattr(m.unit, 'name') else str(m.unit)
                except: pass
                start_date = ''
                end_date = ''
                try:
                    start_date = str(m.start_date) if hasattr(m, 'start_date') else ''
                    end_date = str(m.end_date) if hasattr(m, 'end_date') else ''
                except: pass
                results.append({
                    'id': m.id, 'name': m.name, 'category': category,
                    'keyword': keyword, 'note': note,
                    'country': country_val, 'frequency': freq_val, 'unit': unit_val,
                    'start_date': start_date, 'end_date': end_date,
                    'n_obs': '', 'date_range': '',
                })
                print(f"  NEW [{m.id}] {m.name}", flush=True)
                found += 1
        if found == 0:
            print(f"  (no new results for '{keyword}')", flush=True)
    except Exception as e:
        print(f"  ERROR '{keyword}': {e}", flush=True)

# ============================================================
# 1. SEMICONDUCTOR / CHIP CONTROLS
# ============================================================
print("\n=== 1. SEMICONDUCTOR ===", flush=True)
search_and_collect("China integrated circuit production", "semiconductor", "IC production volume")
search_and_collect("China semiconductor output value", "semiconductor", "Semiconductor gross output")
search_and_collect("China wafer production", "semiconductor", "Wafer production")
search_and_collect("China semiconductor import", "semiconductor", "IC imports total")
search_and_collect("semiconductor equipment import China", "semiconductor", "Chip equipment imports")
search_and_collect("China chip export", "semiconductor", "CN chip exports")
search_and_collect("China IC design revenue", "semiconductor", "Fabless IC design revenue")
search_and_collect("China integrated circuit import Japan", "semiconductor", "IC from Japan")
search_and_collect("China semiconductor import Netherlands", "semiconductor", "IC from Netherlands/ASML")
search_and_collect("China integrated circuit import Korea", "semiconductor", "IC from Korea")
search_and_collect("China semiconductor import value", "semiconductor", "IC import value")
search_and_collect("China electronic component production", "semiconductor", "Electronic components")

# ============================================================
# 2. MINERAL PRICES
# ============================================================
print("\n=== 2. MINERAL PRICES ===", flush=True)
search_and_collect("neodymium", "minerals", "Neodymium RE price/trade")
search_and_collect("rare earth price", "minerals", "RE price indices")
search_and_collect("CSI rare earth", "minerals", "CSI RE stock index")
search_and_collect("gallium", "minerals", "Gallium coercive export")
search_and_collect("germanium", "minerals", "Germanium coercive export")
search_and_collect("antimony", "minerals", "Antimony export controls")
search_and_collect("tungsten price", "minerals", "Tungsten export controls")
search_and_collect("cobalt price", "minerals", "Cobalt critical mineral")
search_and_collect("China rare earth export", "minerals", "RE export volumes")
search_and_collect("rare earth China export", "minerals", "RE exports China")
search_and_collect("China gallium export", "minerals", "Gallium export China")
search_and_collect("China germanium export", "minerals", "Germanium export China")
search_and_collect("China antimony export", "minerals", "Antimony export China")
search_and_collect("China tungsten export", "minerals", "Tungsten export China")
search_and_collect("China rare earth production", "minerals", "RE production volume")
search_and_collect("dysprosium", "minerals", "Dysprosium heavy RE")
search_and_collect("terbium", "minerals", "Terbium heavy RE")
search_and_collect("praseodymium", "minerals", "Praseodymium price")

# ============================================================
# 3. FDI GRANULARITY
# ============================================================
print("\n=== 3. FDI GRANULARITY ===", flush=True)
search_and_collect("China FDI by sector technology", "fdi", "FDI by sector tech")
search_and_collect("China FDI manufacturing", "fdi", "FDI manufacturing")
search_and_collect("Hong Kong FDI China", "fdi", "HK pass-through FDI")
search_and_collect("China FDI UK France", "fdi", "FDI from Europe")
search_and_collect("China FDI Netherlands", "fdi", "FDI Netherlands")
search_and_collect("China foreign direct investment industry", "fdi", "FDI by industry breakdown")
search_and_collect("China FDI inflow sector", "fdi", "FDI inflow by sector")
search_and_collect("China FDI outflow", "fdi", "CN outward FDI")

# ============================================================
# 4. CHINA TECH CAPACITY
# ============================================================
print("\n=== 4. TECH CAPACITY ===", flush=True)
search_and_collect("China AI patent", "tech_capacity", "AI patents China")
search_and_collect("China semiconductor patent", "tech_capacity", "Chip patents China")
search_and_collect("China high-tech industry revenue", "tech_capacity", "High-tech revenue")
search_and_collect("China software industry revenue", "tech_capacity", "Software revenue")
search_and_collect("China 5G base station", "tech_capacity", "5G infrastructure")
search_and_collect("China R&D expenditure", "tech_capacity", "R&D spending")
search_and_collect("China technology output value", "tech_capacity", "Tech output value")
search_and_collect("China high technology enterprise", "tech_capacity", "High-tech enterprises")
search_and_collect("China internet economy", "tech_capacity", "Internet economy")
search_and_collect("China patent application", "tech_capacity", "Patent applications total")
search_and_collect("China new energy vehicle production", "tech_capacity", "NEV production - tech proxy")

# ============================================================
# 5. FINANCIAL INFRASTRUCTURE (CIPS/RMB)
# ============================================================
print("\n=== 5. FINANCIAL INFRASTRUCTURE ===", flush=True)
search_and_collect("CIPS transaction volume", "financial_infra", "CIPS payment system volume")
search_and_collect("CIPS", "financial_infra", "CIPS cross-border interbank")
search_and_collect("RMB global payments share", "financial_infra", "RMB SWIFT share")
search_and_collect("RMB trade settlement", "financial_infra", "RMB trade settlement")
search_and_collect("China cross-border RMB", "financial_infra", "Cross-border RMB")
search_and_collect("renminbi internationalization", "financial_infra", "RMB internationalization")
search_and_collect("China foreign exchange reserves composition", "financial_infra", "FX reserves USD share")
search_and_collect("RMB offshore", "financial_infra", "Offshore RMB markets")
search_and_collect("China bond foreign holding", "financial_infra", "Foreign holdings CN bonds")
search_and_collect("China SWIFT message", "financial_infra", "SWIFT RMB messages")

# ============================================================
# 6. BRI / DEVELOPMENT FINANCE
# ============================================================
print("\n=== 6. BRI / DEVELOPMENT FINANCE ===", flush=True)
search_and_collect("China overseas contract engineering", "bri", "Overseas contracts BRI proxy")
search_and_collect("China overseas labor dispatch", "bri", "Overseas labor deployment")
search_and_collect("China overseas investment", "bri", "CN outward overseas investment")
search_and_collect("China development bank", "bri", "Policy bank CDB lending")
search_and_collect("China policy bank assets", "bri", "CDB EXIM bank assets")
search_and_collect("China overseas project", "bri", "BRI overseas projects")
search_and_collect("China BRI", "bri", "BRI investment flows")
search_and_collect("China export credit", "bri", "CN export credit/EXIM")
search_and_collect("China construction overseas", "bri", "Overseas construction contracts")

# ============================================================
# 7. TRADE DIVERSION
# ============================================================
print("\n=== 7. TRADE DIVERSION ===", flush=True)
search_and_collect("China export Russia", "trade_diversion", "CN exports to Russia")
search_and_collect("China export India", "trade_diversion", "CN exports to India")
search_and_collect("China export Mexico", "trade_diversion", "CN exports Mexico transshipment")
search_and_collect("China export Vietnam", "trade_diversion", "CN exports Vietnam transshipment")
search_and_collect("China import Russia", "trade_diversion", "CN imports from Russia")
search_and_collect("Russia import China", "trade_diversion", "Russia imports from China")
search_and_collect("China export Middle East", "trade_diversion", "CN exports to Middle East")
search_and_collect("China export ASEAN", "trade_diversion", "CN exports to ASEAN bloc")
search_and_collect("Vietnam export electronics", "trade_diversion", "Vietnam re-export proxy")
search_and_collect("Mexico electronics export US", "trade_diversion", "Mexico re-export proxy")

print(f"\n=== TOTAL NEW SERIES FOUND: {len(results)} ===", flush=True)

# Save to CSV
import csv
output_path = "/Users/johnpb89/Desktop/US China Competition/Phase 4/Raw Data/ceic_exhaustive_exploration.csv"
fieldnames = ['id','name','category','keyword','note','country','frequency','unit','start_date','end_date','n_obs','date_range']
with open(output_path, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)
print(f"Saved {len(results)} rows to {output_path}", flush=True)
