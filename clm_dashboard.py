"""
Coercive Leverage Matrix - Interactive Dashboard
Streamlit application for exploring the CLM framework and data.
Run: streamlit run cli_dashboard.py
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import os

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Coercive Leverage Matrix",
    page_icon="\u2261",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .stMetric { background-color: #f8f9fa; padding: 15px; border-radius: 4px; border: 1px solid #dee2e6; }
    h1 { color: #1a1a2e !important; font-weight: 300 !important; letter-spacing: 0.5px; }
    h2 { color: #2c3e50 !important; font-weight: 400 !important; }
    h3 { color: #495057 !important; }
    .stRadio > label { font-size: 13px !important; }
    div[data-testid="stExpander"] { border: 1px solid #dee2e6; border-radius: 4px; }
    .stSidebar { background-color: #1a1a2e !important; }
    .stSidebar h3, .stSidebar p, .stSidebar span, .stSidebar label { color: #c9d1d9 !important; }
</style>
""", unsafe_allow_html=True)

# ============================================================
# DATA LOADING
# ============================================================
BASE = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_ceic_data():
    df = pd.read_csv(os.path.join(BASE, 'ceic_clm_data.csv'))
    df['date'] = pd.to_datetime(df['date'])
    return df

@st.cache_data
def load_price_data():
    try:
        return pd.read_csv(os.path.join(BASE, 'external_data', 'gallium_germanium_prices.csv'))
    except:
        return pd.DataFrame()

@st.cache_data
def load_comtrade():
    try:
        return pd.read_csv(os.path.join(BASE, 'external_data', 'comtrade_semiconductors.csv'))
    except:
        return pd.DataFrame()

df = load_ceic_data()
prices = load_price_data()
comtrade = load_comtrade()

# ============================================================
# TOOL DEFINITIONS AND DATA
# ============================================================
TOOLS = [
    {'name': 'U.S. OISP', 'short': 'OISP', 'wielder': 'U.S.', 'category': 'Denial',
     'L': '64%', 'd': 5.6, 'dir': 'Moderate depreciation', 'conf': 'Moderate',
     'desc': 'In January 2025, the Department of Treasury finalized rules restricting outbound investments by U.S. '
             'persons in Chinese semiconductors, artificial intelligence, and quantum technologies. The regime '
             'functions as a "force multiplier" deriving effectiveness from underlying U.S. VC dominance (64% of '
             'global startup funding), limiting access to capital and associated intangible benefits including '
             'managerial assistance and technical expertise.'},
    {'name': 'U.S. Chip Controls', 'short': 'Chip Controls', 'wielder': 'U.S.', 'category': 'Denial',
     'L': '92%', 'd': 3.6, 'dir': 'Slow depreciation', 'conf': 'Moderate',
     'desc': 'The October 7, 2022 semiconductor export controls restrict China\'s access to advanced chipmaking '
             'equipment and fabrication technology. Leverage derives from ASML\'s EUV lithography monopoly (100%) '
             'and TSMC/Samsung dominance in leading-edge logic (~90%).'},
    {'name': 'CN RE Controls', 'short': 'RE Controls', 'wielder': 'China', 'category': 'Denial',
     'L': '69% mining; 85-90% processing', 'd': 2.4, 'dir': 'Slow depreciation', 'conf': 'High',
     'desc': 'China\'s Export Control Law (December 2020) restricts transfer of controlled items and technology. '
             'China has used export controls for industrial policy, coercion, and retaliation, including rare '
             'earth restrictions on Japan (2010) and graphite to Sweden (2020). Leverage derives from 85-90% '
             'of global RE processing capacity, built through decades of industrial policy.'},
    {'name': 'CN Ga/Ge Controls', 'short': 'Ga/Ge Controls', 'wielder': 'China', 'category': 'Denial',
     'L': 'Ga: 84%, Ge: 70%', 'd': 2.0, 'dir': 'Slow depreciation', 'conf': 'Low',
     'desc': 'Export licensing requirements on gallium and germanium imposed July 3, 2023, escalated to a '
             'U.S.-specific ban on December 3, 2024. China controls ~98% of refined gallium and 60-68% of '
             'germanium production globally.'},
    {'name': 'CN Anti-Sanctions Law', 'short': 'Anti-Sanctions', 'wielder': 'China', 'category': 'Denial',
     'L': '30% (est.)', 'd': -18.9, 'dir': 'Appreciating', 'conf': 'Low',
     'desc': 'Enacted June 2021 and dramatically expanded March 2025, the Anti-Sanctions Law provides mechanisms '
             'for countering Western sanctions through entry bans, asset freezes, and activity prohibitions. '
             'Zero full enforcement actions to date; leverage is primarily deterrent.'},
    {'name': 'U.S. Tariffs', 'short': 'Tariffs', 'wielder': 'U.S.', 'category': 'Market Access',
     'L': '10.2% (Hirschman)', 'd': 6.7, 'dir': 'Moderate depreciation', 'conf': 'High',
     'desc': 'The U.S. approach to trade has shifted markedly, with greater emphasis on tariffs as a coercive '
             'negotiating tool. Tariffs are used not only as trade leverage but to create manufacturing jobs, '
             'decrease the trade deficit, raise revenue, and bolster critical sectors. Leverage measured as the '
             'Hirschman dependency ratio: China\'s exports to the U.S. as share of total exports (19.1% in 2017, now 10.2%).'},
    {'name': 'BRI', 'short': 'BRI', 'wielder': 'China', 'category': 'Inducement',
     'L': '$1.4T cumulative', 'd': 9.9, 'dir': 'Moderate depreciation', 'conf': 'Moderate',
     'desc': 'The Belt and Road Initiative is the PRC\'s signature international development initiative designed '
             'to enhance regional security while building economic strength through investments and loans in key '
             'countries. Over $1.4 trillion deployed across 140+ countries since 2013. Scale appreciating '
             '($213.5B record in 2025) but quality depreciating (performing share 87% to 42%, rescue lending 58%).'},
    {'name': 'DFC', 'short': 'DFC', 'wielder': 'U.S.', 'category': 'Inducement',
     'L': '$51.5B', 'd': -11.4, 'dir': 'Appreciating', 'conf': 'Low',
     'desc': 'The U.S. International Development Finance Corporation works with the private sector to mobilize '
             'capital for strategic investments, combining grants, loans, insurance, and equity. Established '
             'through the 2018 BUILD Act to compete with BRI. Portfolio $51.5B committed, cap tripled to $205B. '
             '57% of evaluated projects in top-two impact tiers.'},
    {'name': 'U.S. EXIM', 'short': 'EXIM', 'wielder': 'U.S.', 'category': 'Inducement',
     'L': '$8.4B/yr', 'd': -29.4, 'dir': 'Appreciating', 'conf': 'Moderate',
     'desc': 'The U.S. Export-Import Bank is the official export credit agency, offering guarantees, loans, and '
             'insurance when exporters face foreign competition or customers cannot access private financing. '
             '$8.4B in FY2024 transactions, ranked 7th globally. CTEP reserves 20% for China competition. '
             'Sunsets December 2026. China ECAs average ~$25B/yr (8x larger).'},
]

# Alpha matrix
ALPHA = np.array([
    [0,+1,0,0,0,0,0,0,0],
    [+1,0,+1,+1,+1,0,0,0,0],
    [+1,+1,0,0,0,0,0,0,0],
    [+1,+1,0,0,0,0,0,0,0],
    [-1,-1,0,0,0,0,0,0,0],
    [-2,-1,+1,+1,+1,0,+1,-1,-1],
    [0,0,0,0,0,0,0,+1,+1],
    [0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,+1,0],
])

TOOL_NAMES = [t['short'] for t in TOOLS]
TOOL_FULL = [t['name'] for t in TOOLS]

# Basis data
BASIS = {}
basis_raw = {
    (5,0):'EMPIRICAL', (5,1):'OBSERVATIONAL', (5,2):'OBSERVATIONAL', (5,3):'OBSERVATIONAL',
    (5,4):'OBSERVATIONAL', (5,6):'OBSERVATIONAL', (5,7):'OBSERVATIONAL', (5,8):'OBSERVATIONAL',
    (1,3):'EMPIRICAL', (1,2):'EMPIRICAL', (1,4):'OBSERVATIONAL',
    (0,1):'ANALOGICAL', (1,0):'ANALOGICAL',
    (2,0):'OBSERVATIONAL', (2,1):'OBSERVATIONAL', (3,0):'OBSERVATIONAL', (3,1):'OBSERVATIONAL',
    (6,7):'OBSERVATIONAL', (6,8):'OBSERVATIONAL', (8,7):'JUDGMENT',
    (4,0):'JUDGMENT', (4,1):'JUDGMENT',
}

# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown("### COERCIVE LEVERAGE INDEX")
    st.markdown("Phase 4 Net Assessment")
    st.caption("International Economics Team")
    st.caption("Preliminary Estimates, April 2026")
    st.divider()

    page = st.radio("Navigate", [
        "Overview",
        "Standalone vs. System",
        "Cross-Tool Interactions",
        "Depreciation Analysis",
        "OISP & Capital Substitution",
        "Mineral Export Controls",
        "Chip Controls & Semiconductors",
        "DFC vs. BRI",
        "Trade Diversion",
    ], index=0)

    st.divider()
    st.markdown("##### Data Sources")
    st.caption(f"CEIC: {df['series_id'].nunique()} series, {len(df):,} observations")
    st.caption("UN Comtrade | AEI CGIT | USGS MCS")
    st.caption("Asian Metal | Fastmarkets | AidData")

# ============================================================
# PAGE: CLM OVERVIEW
# ============================================================
if page == "Overview":
    st.title("Coercive Leverage Matrix")
    st.markdown("### Measuring Effectiveness and Depreciation in U.S.-China Economic Statecraft")

    # ============================================================
    # HERO VISUAL: Competitive Balance at a Glance
    # ============================================================
    st.markdown("---")

    # Build the balance-of-leverage scatter: x = depreciation rate, y = leverage magnitude
    # Bubble size = confidence weight, color = wielder
    hero_data = []
    for t in TOOLS:
        d_val = t['d']
        # Normalize leverage to 0-100 scale for comparability
        l_str = t['L']
        try:
            if '$' in l_str:
                l_num = 40  # inducement tools get mid-range
            elif '%' in l_str:
                l_num = float(l_str.split('%')[0].replace('Ga: ', '').replace('(Hirschman)', '').replace('(est.)', '').strip())
            else:
                l_num = 30
        except:
            l_num = 30

        conf_size = {'High': 35, 'Moderate': 25, 'Low': 18}.get(t['conf'], 18)

        hero_data.append({
            'Tool': t['name'], 'Wielder': t['wielder'], 'Category': t['category'],
            'Depreciation': d_val, 'Leverage': l_num, 'Confidence': conf_size,
            'Label': t['short'],
        })

    hero_df = pd.DataFrame(hero_data)

    fig_hero = go.Figure()

    for wielder, color, symbol in [('U.S.', '#2166ac', 'circle'), ('China', '#b2182b', 'diamond')]:
        subset = hero_df[hero_df['Wielder'] == wielder]
        fig_hero.add_trace(go.Scatter(
            x=subset['Depreciation'], y=subset['Leverage'],
            mode='markers+text', name=wielder,
            marker=dict(size=subset['Confidence'], color=color, symbol=symbol,
                       line=dict(width=1.5, color='white'), opacity=0.85),
            text=subset['Label'], textposition='top center',
            textfont=dict(size=10, color='#333'),
            hovertemplate='<b>%{text}</b><br>Depreciation: %{x:.1f}%/yr<br>Leverage: %{y:.0f}%<extra></extra>',
        ))

    # Add quadrant labels
    fig_hero.add_annotation(x=-20, y=85, text="HIGH LEVERAGE<br>APPRECIATING",
                           font=dict(size=9, color='#1a9850'), showarrow=False, opacity=0.5)
    fig_hero.add_annotation(x=8, y=85, text="HIGH LEVERAGE<br>DEPRECIATING",
                           font=dict(size=9, color='#d73027'), showarrow=False, opacity=0.5)
    fig_hero.add_annotation(x=-20, y=15, text="LOW LEVERAGE<br>APPRECIATING",
                           font=dict(size=9, color='#636363'), showarrow=False, opacity=0.5)
    fig_hero.add_annotation(x=8, y=15, text="LOW LEVERAGE<br>DEPRECIATING",
                           font=dict(size=9, color='#636363'), showarrow=False, opacity=0.5)

    fig_hero.add_vline(x=0, line_width=1.5, line_color='#999', line_dash='solid')
    fig_hero.add_hline(y=50, line_width=1, line_color='#ddd', line_dash='dot')

    fig_hero.update_layout(
        template='plotly_white', height=520,
        title=dict(text="Competitive Balance: Leverage vs. Depreciation", font=dict(size=18)),
        xaxis_title="Annual Depreciation Rate (%)  |  Appreciating  <  0  >  Depreciating",
        yaxis_title="Leverage Magnitude (%)",
        xaxis=dict(range=[-35, 15], zeroline=True),
        yaxis=dict(range=[0, 100]),
        plot_bgcolor='#fafafa', paper_bgcolor='#ffffff',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5,
                   font=dict(size=12)),
    )
    st.plotly_chart(fig_hero, use_container_width=True)

    # Three key takeaways beneath the hero
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            "**U.S. Semiconductor Advantage Is Durable**<br>"
            "<span style='color:#495057; font-size:13px;'>"
            "Chip controls (92% leverage, 3.6%/yr depreciation) sit in the upper-left quadrant: "
            "high leverage, slow erosion. No EUV alternative exists within a decade.</span>",
            unsafe_allow_html=True)
    with col2:
        st.markdown(
            "**Chinese Mineral Leverage Is Depreciating**<br>"
            "<span style='color:#495057; font-size:13px;'>"
            "RE and Ga/Ge controls have high leverage today but allied diversification (Lynas, "
            "Iluka, DoD Texas) is eroding it at 2-4%/yr. Antimony went to zero.</span>",
            unsafe_allow_html=True)
    with col3:
        st.markdown(
            "**U.S. Tariffs Are Undermining U.S. Tools**<br>"
            "<span style='color:#495057; font-size:13px;'>"
            "Tariff leverage (10.2%) is moderate and depreciating at 6.7%/yr. Worse: tariffs "
            "weaken the allied coordination that chip controls and OISP depend on.</span>",
            unsafe_allow_html=True)

    st.markdown("---")

    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Tools Scored", "9", help="Across both U.S. and Chinese toolkits")
    with col2:
        st.metric("CEIC Series", f"{df['series_id'].nunique()}")
    with col3:
        st.metric("Total Observations", f"{len(df):,}")
    with col4:
        st.metric("Cross-Tool Interactions", "22 non-zero")

    st.divider()

    # CLM Summary Table
    st.subheader("CLM Summary Table")

    summary_data = []
    for t in TOOLS:
        flag = "U.S." if t['wielder'] == 'U.S.' else "CN"
        d_val = t['d']
        if d_val < 0:
            d_color = ""
            direction = "Appreciating"
        elif d_val < 3:
            d_color = ""
            direction = "Slow depreciation"
        elif d_val < 10:
            d_color = ""
            direction = "Moderate depreciation"
        else:
            d_color = ""
            direction = "Rapid decline"
        if d_val < 0:
            direction = "Appreciating"

        summary_data.append({
            'Tool': f"{flag} {t['name']}",
            'Category': t['category'],
            'Leverage': t['L'],
            'Depreciation': f"{d_val:+.1f}%/yr",
            'Direction': f"{d_color} {t['dir']}",
            'Confidence': t['conf'],
        })

    st.dataframe(pd.DataFrame(summary_data), use_container_width=True, hide_index=True)

    # Depreciation comparison chart
    st.subheader("Depreciation Rate Comparison")

    dep_df = pd.DataFrame([{'Tool': t['name'], 'Rate': t['d'], 'Wielder': t['wielder']} for t in TOOLS])
    dep_df = dep_df.sort_values('Rate')

    colors = ['#1a9850' if r < 0 else ('#2166ac' if w == 'U.S.' else '#b2182b')
              for r, w in zip(dep_df['Rate'], dep_df['Wielder'])]

    fig_dep = go.Figure(go.Bar(
        y=dep_df['Tool'], x=dep_df['Rate'], orientation='h',
        marker_color=colors, text=[f"{r:+.1f}%/yr" for r in dep_df['Rate']],
        textposition='outside', textfont=dict(size=11),
    ))
    fig_dep.add_vline(x=0, line_width=2, line_color="white")
    fig_dep.update_layout(
        template='plotly_white', height=450,
        xaxis_title="Annual Rate (%)  |  ← Appreciating    Depreciating →",
        yaxis_title="", title="",
        plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
        margin=dict(l=20, r=80),
    )
    st.plotly_chart(fig_dep, use_container_width=True)

    # Tool detail expanders
    st.subheader("Tool Details")
    for t in TOOLS:
        flag = "U.S." if t['wielder'] == 'U.S.' else "CN"
        with st.expander(f"{flag} {t['name']} | {t['category']} | d = {t['d']:+.1f}%/yr"):
            st.markdown(t['desc'])
            col_a, col_b, col_c = st.columns(3)
            col_a.metric("Leverage", t['L'])
            col_b.metric("Depreciation", f"{t['d']:+.1f}%/yr")
            col_c.metric("Confidence", t['conf'])

# ============================================================
# PAGE: STANDALONE VS. SYSTEM VIEW
# ============================================================
elif page == "Standalone vs. System":
    st.title("The CLM\u2019s Core Insight: Tools Look Different in a System")
    st.markdown("Your effectiveness review assessed each tool independently. "
                "The CLM reveals what changes when you account for cross-tool interactions.")

    # Standalone effectiveness from the IE Tools Assessment Chapter
    # Extracted qualitative ratings mapped to numeric scores for visualization
    standalone = {
        'U.S. Tariffs': {
            'Clarity of Purpose': 'Medium', 'Reach & Penetration': 'High',
            'Speed of Impact': 'Mixed', 'Legitimacy': 'Low',
            'Behavioral Impact': 'Medium', 'Blowback Risk': 'High',
            'overall': 2.5, 'overall_label': 'MIXED',
            'standalone_note': 'Brings partners to the table but 96% of costs borne by U.S. consumers. '
                              'Only ~20% of threatened tariffs actually imposed.',
        },
        'U.S. OISP': {
            'Contribution to Advantage': 'Low-Medium', 'Behavioral Impact': 'Medium',
            'Competitive Resilience': 'Medium-High', 'Speed of Impact': 'High',
            'Integration & Synergy': 'Medium',
            'overall': 3.0, 'overall_label': 'MODERATE',
            'standalone_note': 'Powerful in combination with export controls. Regime not yet tested '
                              'through enforcement actions or judicial review.',
        },
        'U.S. Chip Controls': {
            'Chokepoint Control': 'Very High', 'Target Impact': 'High',
            'Allied Coordination': 'High', 'Substitution Risk': 'Low',
            'overall': 4.2, 'overall_label': 'HIGH',
            'standalone_note': 'No EUV alternative exists. SMIC workarounds have very low yields. '
                              'Strongest structural chokepoint in the toolkit.',
        },
        'DFC': {
            'Clarity of Purpose': 'Medium', 'Reach & Penetration': 'Low',
            'Attractiveness': 'High', 'Resource Efficiency': 'High',
            'Scalability': 'Undetermined',
            'overall': 2.8, 'overall_label': 'MODERATE',
            'standalone_note': '57% top-tier projects. But "painfully slow" deployment and '
                              'scope far smaller than BRI.',
        },
        'U.S. EXIM': {
            'Clarity of Purpose': 'High', 'Integration': 'Low',
            'Reach & Penetration': 'Low', 'Resource Efficiency': 'High',
            'Scalability': 'Low',
            'overall': 2.2, 'overall_label': 'LOW-MODERATE',
            'standalone_note': '7th globally. China ECAs 8x larger. CTEP sunsets Dec 2026.',
        },
        'CN RE Controls': {
            'Clarity of Purpose': 'High', 'Integration': 'High',
            'Speed of Impact': 'High', 'Blowback Risk': 'High',
            'overall': 3.5, 'overall_label': 'HIGH (but depreciating)',
            'standalone_note': 'Immediate coercive impact but accelerates the diversification '
                              'that erodes long-term leverage.',
        },
        'CN Ga/Ge Controls': {
            'Clarity of Purpose': 'High', 'Integration': 'High',
            'Speed of Impact': 'Very High', 'Blowback Risk': 'High',
            'overall': 3.3, 'overall_label': 'HIGH (but depreciating)',
            'standalone_note': '97% export cliff overnight. $1.2B/yr coercive tax on non-China users. '
                              'Antimony went to absolute zero.',
        },
        'BRI': {
            'Clarity of Purpose': 'High', 'Speed of Impact': 'Medium',
            'Attractiveness': 'High', 'Resource Efficiency': 'Medium',
            'Blowback Risk': 'Medium',
            'overall': 3.2, 'overall_label': 'MODERATE-HIGH',
            'standalone_note': '$1.4T deployed. Record $213.5B in 2025. But performing share '
                              'collapsed to 42%, rescue lending 58%.',
        },
        'CN Anti-Sanctions Law': {
            'Scope': 'Broad', 'Enforcement': 'None',
            'Deterrent Effect': 'Unknown',
            'overall': 1.5, 'overall_label': 'LOW (untested)',
            'standalone_note': 'Dramatic scope expansion March 2025 but zero enforcement actions.',
        },
    }

    # System-adjusted scores (accounting for cross-tool effects)
    system_adjustments = {
        'U.S. Tariffs':       -1.5,  # Devastating cross-tool damage
        'U.S. OISP':          -0.5,  # Allied hedging erodes; compound effect unclear
        'U.S. Chip Controls': +0.3,  # Reinforced by OISP and mineral retaliation validating alliances
        'DFC':                -0.3,  # Tariff credibility erosion + USAID shutdown
        'U.S. EXIM':          -0.2,  # Tariff credibility erosion
        'CN RE Controls':     -0.5,  # Counterproductive: galvanizes allied diversification
        'CN Ga/Ge Controls':  -0.5,  # Same: galvanizes diversification
        'BRI':                +0.3,  # Tariff disruption increases demand
        'CN Anti-Sanctions Law': 0.0,  # No measurable cross-tool effect
    }

    # Build the comparison chart
    tool_order = ['U.S. Chip Controls', 'CN RE Controls', 'CN Ga/Ge Controls', 'U.S. OISP',
                  'BRI', 'U.S. Tariffs', 'DFC', 'U.S. EXIM', 'CN Anti-Sanctions Law']

    standalone_scores = [standalone[t]['overall'] for t in tool_order]
    adjustments = [system_adjustments[t] for t in tool_order]
    system_scores = [s + a for s, a in zip(standalone_scores, adjustments)]
    wielders = ['U.S.' if 'U.S.' in t or t == 'DFC' else 'China' for t in tool_order]

    fig_compare = go.Figure()

    # Standalone bars (faded)
    fig_compare.add_trace(go.Bar(
        y=tool_order, x=standalone_scores, orientation='h',
        name='Standalone Assessment',
        marker_color=['rgba(33,102,172,0.3)' if w == 'U.S.' else 'rgba(178,24,43,0.3)' for w in wielders],
        text=[standalone[t]['overall_label'] for t in tool_order],
        textposition='inside', textfont=dict(size=10, color='rgba(255,255,255,0.5)'),
    ))

    # System-adjusted bars (solid)
    fig_compare.add_trace(go.Bar(
        y=tool_order, x=system_scores, orientation='h',
        name='System-Adjusted (CLM)',
        marker_color=['#2166ac' if w == 'U.S.' else '#b2182b' for w in wielders],
        text=[f"{s:.1f}" for s in system_scores],
        textposition='outside', textfont=dict(size=11),
    ))

    fig_compare.update_layout(
        template='plotly_white', height=550, barmode='overlay',
        title="Tool Effectiveness: Standalone vs. System-Adjusted",
        xaxis_title="Effectiveness Score (0-5)",
        xaxis=dict(range=[0, 5.5]),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
    )
    st.plotly_chart(fig_compare, use_container_width=True)

    st.markdown("**Faded bars** = standalone assessment (from the effectiveness review, evaluated independently). "
               "**Solid bars** = system-adjusted score (after accounting for cross-tool interactions).")

    st.divider()

    # The key shifts
    st.subheader("What Changes in the System View")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Tools That Lose Effectiveness in a System")
        st.markdown(
            "**U.S. Tariffs** drop the most. Standalone, they bring partners to the table and generate "
            "$264B in revenue. In the system, they undermine the allied coordination that chip controls "
            "and OISP depend on (alpha = -2 on OISP). The systemic damage exceeds the direct benefit."
        )
        st.markdown(
            "**CN Mineral Controls** look powerful standalone (97% Ga cliff, $1.2B coercive tax). "
            "In the system, every deployment validates U.S. diversification arguments and galvanizes "
            "allied industrial policy, accelerating the very depreciation that erodes Chinese leverage."
        )
    with col2:
        st.markdown("#### Tools That Gain or Hold in a System")
        st.markdown(
            "**U.S. Chip Controls** are the strongest tool in both views. In the system, they benefit "
            "from mutual reinforcement with OISP (alpha = +1) and from Chinese mineral retaliation "
            "that strengthens allied resolve (alpha = +1 from mineral controls)."
        )
        st.markdown(
            "**BRI** gains slightly in the system because U.S. tariff disruption increases demand for "
            "alternatives in the developing world. But quality depreciation (9.9%/yr) limits the gain."
        )

    st.divider()

    # Detail expanders
    st.subheader("Tool-by-Tool: Standalone Assessment Details")
    for t_name in tool_order:
        t = standalone[t_name]
        adj = system_adjustments[t_name]
        direction = "\u25BC" if adj < -0.2 else ("\u25B2" if adj > 0.2 else "\u2014")
        with st.expander(f"{direction} {t_name}: {t['overall_label']} standalone, {adj:+.1f} system adjustment"):
            criteria = {k: v for k, v in t.items() if k not in ['overall', 'overall_label', 'standalone_note']}
            for k, v in criteria.items():
                color = '#1a9850' if 'High' in str(v) else ('#f46d43' if 'Low' in str(v) else '#aaa')
                st.markdown(f"<span style='color:{color}'>\u2022 {k}: **{v}**</span>", unsafe_allow_html=True)
            st.caption(t['standalone_note'])

# ============================================================
# PAGE: CROSS-TOOL INTERACTIONS
# ============================================================
elif page == "Cross-Tool Interactions":
    st.title("Cross-Tool Interaction Matrix")
    st.markdown("How deploying one tool changes the effectiveness of another. "
                "**Hover** over any cell for details.")

    # Build hover text
    hover_text = []
    for i in range(9):
        row = []
        for j in range(9):
            val = ALPHA[i][j]
            basis = basis_raw.get((i,j), '')
            if i == j:
                row.append(f"{TOOL_FULL[i]}<br>(self)")
            elif val == 0:
                row.append(f"{TOOL_FULL[i]} → {TOOL_FULL[j]}<br>No identified effect")
            else:
                row.append(f"<b>{TOOL_FULL[i]} → {TOOL_FULL[j]}</b><br>"
                          f"Alpha: {'+' if val > 0 else ''}{val}<br>"
                          f"Basis: {basis if basis else 'N/A'}")
        hover_text.append(row)

    # Annotations
    annotations = []
    for i in range(9):
        for j in range(9):
            val = ALPHA[i][j]
            if val != 0 and i != j:
                text = f"{'+' if val > 0 else ''}{int(val)}"
                basis = basis_raw.get((i,j), '')
                marker = {'EMPIRICAL':'●','OBSERVATIONAL':'◐','ANALOGICAL':'◑','JUDGMENT':'○'}.get(basis, '')
                annotations.append(dict(x=j, y=i, text=f"{text}<br><sub>{marker}</sub>",
                                       showarrow=False, font=dict(size=14, color='white')))

    fig_hm = go.Figure(data=go.Heatmap(
        z=ALPHA, x=TOOL_NAMES, y=TOOL_NAMES,
        colorscale=[[0,'#67001f'],[0.15,'#b2182b'],[0.3,'#d6604d'],[0.45,'#f4a582'],[0.5,'#1a1a2e'],[0.55,'#92c5de'],[0.7,'#4393c3'],[0.85,'#2166ac'],[1,'#053061']],
        zmin=-2.5, zmax=2.5, hovertext=hover_text, hoverinfo='text',
        showscale=True, colorbar=dict(
            title="Effect", tickvals=[-2,-1,0,1,2],
            ticktext=['Strongly<br>Undermines','Weakens','Neutral','Reinforces','Strongly<br>Reinforces'],
        ),
    ))
    fig_hm.update_layout(
        template='plotly_white', height=650,
        xaxis_title="Affected Tool →", yaxis_title="← Deploying Tool",
        yaxis=dict(autorange='reversed'),
        annotations=annotations,
        plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
    )
    st.plotly_chart(fig_hm, use_container_width=True)

    st.markdown("**Basis Legend:** ● Empirical  ◐ Observational  ◑ Analogical  ○ Judgment")

    st.divider()
    st.subheader("Key Finding: U.S. Tariffs Are the Most Systemically Destructive U.S. Tool")
    st.markdown(
        "The Tariffs row contains more negative cross-tool effects than any other U.S. tool. "
        "Tariffs undermine OISP (alpha = **-2**, empirically grounded in 79pp allied FDI divergence) "
        "and chip controls (alpha = **-1**) by pushing allies to hedge. They simultaneously reinforce "
        "Chinese mineral retaliation (alpha = **+1**) and increase demand for BRI alternatives (alpha = **+1**). "
        "Direct tariff leverage (Hirschman ratio 10.2%) is moderate and declining. The systemic damage "
        "to the tools that matter most is severe."
    )

# ============================================================
# PAGE: DEPRECIATION DEEP DIVE
# ============================================================
elif page == "Depreciation Analysis":
    st.title("Depreciation Deep Dive")

    tab1, tab2 = st.tabs(["Historical Calibration", "Depreciation Formula"])

    with tab1:
        st.subheader("Historical Calibration Cases (Table 3.2)")
        cal_data = [
            {'Case': 'China RE mining (post-2010)', 'L₀': '97%', 'Lₜ': '69%', 'Period': '14 yr', 'd': '2.4%/yr'},
            {'Case': 'China RE processing (post-2010)', 'L₀': '~98%', 'Lₜ': '~87%', 'Period': '14 yr', 'd': '0.8%/yr'},
            {'Case': 'OPEC oil (post-1973)', 'L₀': '~55%', 'Lₜ': '~30%', 'Period': '50 yr', 'd': '1.2%/yr'},
            {'Case': 'Japan DRAM (post-1986)', 'L₀': '~80%', 'Lₜ': '~0%', 'Period': '25 yr', 'd': 'Total displacement'},
        ]
        st.dataframe(pd.DataFrame(cal_data), use_container_width=True, hide_index=True)

    with tab2:
        st.subheader("The Depreciation Formula")
        st.latex(r"d = 1 - \left(\frac{L_t}{L_0}\right)^{1/t}")
        st.markdown("Where *d* = annual depreciation rate, *L₀* = leverage at deployment, "
                   "*Lₜ* = leverage *t* years later.")

        st.markdown("#### Try It Yourself")
        col1, col2, col3 = st.columns(3)
        L0 = col1.number_input("L₀ (initial leverage %)", value=97.0, min_value=1.0, max_value=100.0)
        Lt = col2.number_input("Lₜ (current leverage %)", value=69.0, min_value=0.1, max_value=100.0)
        t = col3.number_input("t (years)", value=14, min_value=1, max_value=100)

        d = 1 - (Lt/L0) ** (1/t)
        st.metric("Computed Depreciation Rate", f"{d:.2%}/yr")

# ============================================================
# PAGE: OISP CAPITAL SUBSTITUTION
# ============================================================
elif page == "OISP & Capital Substitution":
    st.title("OISP & Capital Substitution")
    st.markdown("Does non-U.S. capital replace restricted U.S. VC investment in China?")

    # FDI by source country chart
    countries = {
        'United States': '7141601', 'Japan': '7139201', 'Singapore': '7139701',
        'S. Korea': '7139801', 'Germany': '7140401',
    }
    fdi_data = {}
    for name, sid in countries.items():
        s = df[df['series_id'].astype(str) == sid].copy()
        s['year'] = s['date'].dt.year
        fdi_data[name] = s.set_index('year')['value']

    cd = pd.DataFrame(fdi_data)
    norm = cd.copy()
    for col in norm.columns:
        if 2019 in norm.index and norm.loc[2019, col] > 0:
            norm[col] = norm[col] / norm.loc[2019, col] * 100

    fig_fdi = go.Figure()
    colors_fdi = {'United States':'#ffffff', 'Japan':'#2166ac', 'Singapore':'#1a9850',
                  'S. Korea':'#f46d43', 'Germany':'#762a83'}
    for col in ['United States', 'Japan', 'S. Korea', 'Singapore', 'Germany']:
        if col in norm.columns:
            plot_data = norm.loc[2019:]
            dash = 'solid' if col in ['United States', 'Japan', 'S. Korea'] else 'dash'
            width = 3 if col == 'United States' else 2
            fig_fdi.add_trace(go.Scatter(
                x=plot_data.index, y=plot_data[col], mode='lines+markers',
                name=col, line=dict(color=colors_fdi[col], width=width, dash=dash),
                marker=dict(size=8),
            ))

    fig_fdi.add_hline(y=100, line_dash="dot", line_color="gray", opacity=0.5)
    fig_fdi.add_vline(x=2023, line_dash="dash", line_color="#e94560",
                      annotation_text="OISP EO (Aug 2023)", annotation_position="top")
    fig_fdi.update_layout(
        template='plotly_white', height=500,
        title="FDI into China by Source Country (Normalized to 2019 = 100)",
        yaxis_title="Index (2019 = 100)", xaxis_title="Year",
        plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
    )
    st.plotly_chart(fig_fdi, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Allied Pullback")
        st.markdown("- JP Japan: **-43%** (own screening regime)")
        st.markdown("- KR S. Korea: **-57%** (own screening regime)")
    with col2:
        st.markdown("#### Non-Allied Substitution")
        st.markdown("- SG Singapore: **+41%** (no OISP equivalent)")
        st.markdown("- DE Germany: **+16%** (no OISP equivalent)")

    st.divider()
    st.markdown("#### Key Insight: U.S. Total FDI vs. U.S. VC")
    st.markdown(
        "Total U.S. FDI into China held steady ($2.2B-$3.4B) while U.S. VC in restricted sectors "
        "collapsed from $8.3B to $1.3B. **OISP is surgically effective** in target sectors "
        "(AI, semiconductors, quantum) but has no measurable impact on broader U.S. investment."
    )
    st.warning(
        "**Identification caveat:** The VC decline reflects a compound effect of OISP + chip controls + "
        "geopolitical risk repricing. These channels are mutually reinforcing (alpha = +1 in the matrix). "
        "OISP structural depreciation: 5.6%/yr (rate of Chinese domestic VC growth filling the gap). Effectiveness retention: ~66% (non-allied capital replaces only a third of allied pullback)."
    )

# ============================================================
# PAGE: MINERAL EXPORT CONTROLS
# ============================================================
elif page == "Mineral Export Controls":
    st.title("Critical Mineral Export Controls")
    st.markdown("China is deploying mineral restrictions across an expanding set of commodities. "
                "The pattern is systematic, not ad hoc.")

    tab1, tab2, tab3 = st.tabs(["Gallium / Germanium", "Antimony", "Coercive Tax"])

    with tab1:
        st.subheader("The July 2023 Cliff")

        col1, col2 = st.columns(2)
        with col1:
            ga = df[df['series_id'].astype(str) == '509606997'].sort_values('date').copy()
            ga = ga[ga['date'] >= '2021-01-01']
            # Color bars: pre-controls gray, post-controls red
            ga['color'] = ga['date'].apply(lambda d: '#b2182b' if d >= pd.Timestamp('2023-07-01') else '#4a4a5a')
            fig_ga = go.Figure(go.Bar(
                x=ga['date'], y=ga['value'],
                marker_color=ga['color'],
            ))
            fig_ga.add_vline(x=pd.Timestamp('2023-07-01'), line_dash="dash", line_color="#ffffff", line_width=1.5)
            fig_ga.update_layout(
                template='plotly_white', height=380,
                title=dict(text="Gallium Exports (kg th)", font=dict(size=14)),
                yaxis_title="kg (thousands)", xaxis_title="",
                plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
                margin=dict(t=50),
            )
            st.plotly_chart(fig_ga, use_container_width=True)

        with col2:
            ge = df[df['series_id'].astype(str) == '52964301'].sort_values('date').copy()
            ge = ge[ge['date'] >= '2021-01-01']
            ge['color'] = ge['date'].apply(lambda d: '#b2182b' if d >= pd.Timestamp('2023-07-01') else '#4a4a5a')
            fig_ge = go.Figure(go.Bar(
                x=ge['date'], y=ge['value'],
                marker_color=ge['color'],
            ))
            fig_ge.add_vline(x=pd.Timestamp('2023-07-01'), line_dash="dash", line_color="#ffffff", line_width=1.5)
            fig_ge.update_layout(
                template='plotly_white', height=380,
                title=dict(text="Germanium & Articles Exports (USD mn)", font=dict(size=14)),
                yaxis_title="USD million", xaxis_title="",
                plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
                margin=dict(t=50),
            )
            st.plotly_chart(fig_ge, use_container_width=True)

        st.caption("Gray bars = pre-controls period. Red bars = post-controls period. "
                  "Source: CEIC China Premium.")

    with tab2:
        st.subheader("Antimony: Complete Shutoff")
        st.markdown("Antimony controls (effective mid-2024) produced an even more severe outcome "
                   "than gallium/germanium: exports went to **absolute zero**.")

        sb = df[df['series_id'].astype(str) == '52944401'].sort_values('date').copy()
        sb = sb[sb['date'] >= '2022-01-01']
        sb['color'] = sb['date'].apply(lambda d: '#e94560' if d >= pd.Timestamp('2024-06-01') else '#4a4a5a')
        fig_sb = go.Figure(go.Bar(
            x=sb['date'], y=sb['value'],
            marker_color=sb['color'],
        ))
        fig_sb.add_vline(x=pd.Timestamp('2024-06-01'), line_dash="dash", line_color="#ffffff", line_width=1.5)
        fig_sb.update_layout(
            template='plotly_white', height=400,
            title=dict(text="China Unwrought Antimony Exports (tons, monthly)", font=dict(size=14)),
            yaxis_title="Tons", xaxis_title="",
            plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
        )
        st.plotly_chart(fig_sb, use_container_width=True)

        st.markdown(
            "> Antimony exports: effectively **0 tons/month** since June 2024. "
            "This is not a reduction; it is a complete cutoff. More severe than the Ga/Ge cliff (97% drop). "
            "China is building a **systematic denial toolkit** across critical minerals."
        )

    with tab3:
        st.subheader("Quantifying the Coercive Tax")
        st.markdown("The price premium imposed on non-China users measures the realized cost of mineral leverage.")

        col1, col2, col3 = st.columns(3)
        col1.metric("Gallium", "+846%", "$240 to $2,269/kg")
        col2.metric("Germanium", "+3,239%", "$258 to $8,598/kg")
        col3.metric("Annual Coercive Tax", "~$1.2B/yr", "On non-China users")

        st.divider()
        st.markdown(
            "**Computation:** Ex-China consumption (est. 200 MT gallium, 100 MT germanium) "
            "multiplied by the price premium over pre-controls baselines. "
            "Gallium component: ~$406M/yr. Germanium component: ~$834M/yr. "
            "Source: USGS MCS, Asian Metal, Shanghai Metals Market, Fastmarkets (60 price observations)."
        )
        st.caption("Note: US warehouse germanium trades at a 181% premium over China domestic, "
                  "reflecting the market bifurcation created by export controls.")

# ============================================================
# PAGE: CHIP CONTROLS
# ============================================================
elif page == "Chip Controls & Semiconductors":
    st.title("Chip Controls & Semiconductor Data")

    tab1, tab2 = st.tabs(["IC Production Surge", "Equipment Stockpiling"])

    with tab1:
        ic = df[df['series_id'].astype(str) == '3744501'].sort_values('date')
        ic_annual = ic.set_index('date').resample('YE').sum().reset_index()
        ic_annual['year'] = ic_annual['date'].dt.year
        ic_annual = ic_annual[ic_annual['year'] >= 2015]

        fig_ic = px.bar(ic_annual, x='year', y='value',
                       title="China IC Production (Million Pieces, Annual)",
                       color_discrete_sequence=['#2166ac'])
        fig_ic.add_vline(x=2022, line_dash="dash", line_color="#e94560",
                        annotation_text="Oct 7 Controls")
        fig_ic.update_layout(template='plotly_white', height=450,
                           plot_bgcolor='#ffffff', paper_bgcolor='#ffffff')
        st.plotly_chart(fig_ic, use_container_width=True)
        st.info("China IC production surged from 148B pieces (2018) to 410B pieces (2025), "
               "up **+178%** despite controls. Mature-node production is booming; "
               "the EUV chokepoint holds at the leading edge.")

    with tab2:
        if len(comtrade) > 0:
            equip = comtrade[comtrade['commodity_code'] == 8486]
            equip = equip[equip['flow'].str.contains('Import')]
            equip['value_B'] = equip['value_usd'] / 1e9

            fig_eq = px.bar(equip, x='year', y='value_B',
                           title="China Semiconductor Equipment Imports ($ Billion)",
                           color_discrete_sequence=['#4393c3'])
            fig_eq.add_vline(x=2022, line_dash="dash", line_color="#e94560",
                            annotation_text="Oct 7 Controls")
            fig_eq.update_layout(template='plotly_white', height=450,
                               plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
                               yaxis_title="USD Billion")
            st.plotly_chart(fig_eq, use_container_width=True)
            st.warning("Equipment imports surged **+35.6%** post-controls ($34.7B to $47.1B). "
                      "Weight data dropped while value rose, suggesting fewer but more expensive "
                      "machines (stockpiling advanced tools before further restrictions).")

# ============================================================
# PAGE: DFC VS. BRI
# ============================================================
elif page == "DFC vs. BRI":
    st.title("Development Finance: DFC vs. BRI")
    st.markdown("The inducement tool competition. Scale versus quality, speed versus sustainability.")

    # Scale comparison
    st.subheader("The Scale Gap")
    col1, col2, col3 = st.columns(3)
    col1.metric("BRI Cumulative", "$1.4 Trillion", "140+ countries since 2013")
    col2.metric("DFC Portfolio", "$51.5 Billion", "Cap tripled to $205B")
    col3.metric("Scale Ratio", "27:1", "BRI is 27x larger")

    # BRI spending trajectory
    bri_data = pd.DataFrame({
        'Year': [2021, 2022, 2023, 2024, 2025],
        'BRI ($B)': [68.7, 67.8, 92.3, 121.8, 213.5],
        'DFC ($B)': [8.0, 9.0, 10.0, 12.0, 3.5],
    })

    fig_scale = make_subplots(specs=[[{"secondary_y": True}]])
    fig_scale.add_trace(go.Bar(
        x=bri_data['Year'], y=bri_data['BRI ($B)'],
        name='BRI Annual Engagement', marker_color='#b2182b', opacity=0.8,
    ), secondary_y=False)
    fig_scale.add_trace(go.Scatter(
        x=bri_data['Year'], y=bri_data['DFC ($B)'],
        name='DFC Annual Commitments', mode='lines+markers',
        line=dict(color='#2166ac', width=3), marker=dict(size=8),
    ), secondary_y=True)
    fig_scale.update_layout(
        template='plotly_white', height=400,
        title=dict(text="Annual Deployment: BRI vs. DFC", font=dict(size=14)),
        plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
        legend=dict(orientation='h', yanchor='bottom', y=1.02),
    )
    fig_scale.update_yaxes(title_text="BRI ($B)", secondary_y=False, color='#b2182b')
    fig_scale.update_yaxes(title_text="DFC ($B)", secondary_y=True, color='#2166ac')
    st.plotly_chart(fig_scale, use_container_width=True)

    st.divider()

    # Quality comparison
    st.subheader("The Quality Divergence")
    st.markdown("BRI's scale advantage is undermined by quality deterioration. DFC projects are smaller but more sustainable.")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### BRI Quality Trajectory")
        quality_data = pd.DataFrame({
            'Metric': ['Performing Share', 'Rescue Lending', 'Waste/Mismanagement', 'Collateralized Lending'],
            '2014': ['87%', '13%', '~15%', '19%'],
            '2021-24': ['42%', '58%', '>33%', '72%'],
            'Direction': ['Declining', 'Rising', 'Rising', 'Rising'],
        })
        st.dataframe(quality_data, use_container_width=True, hide_index=True)

        st.markdown(
            "> Quality depreciation rate: **9.9%/yr** (AidData methodology). "
            "AEI CGIT suggests a flatter trajectory (~89-90% performing through 2019) "
            "using a narrower definition. The post-2019 deterioration (COVID, debt crises) "
            "likely drove the steepest decline."
        )

    with col2:
        st.markdown("#### DFC Quality Metrics")
        dfc_data = pd.DataFrame({
            'Metric': ['Top-Tier Impact', 'Portfolio Cap', 'Utilization Rate', 'Median Project Size', 'Restructuring Rate'],
            'Value': ['57% (top two tiers)', '$205B (tripled)', '25%', '$14.6M', '60%+ (with staff support)'],
        })
        st.dataframe(dfc_data, use_container_width=True, hide_index=True)

        st.markdown(
            "> DFC appreciation rate: **-11.4%/yr** (portfolio growing). "
            "But appreciation is contingent on deployment speed ('painfully slow,' per DFC CEO) "
            "and the complementary infrastructure that USAID provided before its shutdown."
        )

    st.divider()

    # Depreciation comparison visualization
    st.subheader("CLM Assessment: Opposite Depreciation Trajectories")

    years = list(range(2014, 2031))
    bri_quality = [87 * (1 - 0.099) ** (y - 2014) for y in years]
    dfc_portfolio = [30 * (1 + 0.114) ** (y - 2020) if y >= 2020 else None for y in years]

    fig_dep = go.Figure()
    fig_dep.add_trace(go.Scatter(
        x=years, y=bri_quality, name='BRI Quality (performing %)',
        mode='lines', line=dict(color='#b2182b', width=2.5, dash='solid'),
        fill='tozeroy', fillcolor='rgba(178,24,43,0.1)',
    ))
    fig_dep.add_trace(go.Scatter(
        x=[y for y in years if y >= 2020],
        y=[v for v in dfc_portfolio if v is not None],
        name='DFC Portfolio ($B)', mode='lines',
        line=dict(color='#2166ac', width=2.5, dash='solid'),
    ))
    fig_dep.add_hline(y=50, line_dash="dot", line_color="#555", opacity=0.5,
                     annotation_text="50% threshold", annotation_font_color="#666")
    fig_dep.update_layout(
        template='plotly_white', height=400,
        title=dict(text="Projected Trajectories: BRI Quality vs. DFC Scale", font=dict(size=14)),
        yaxis_title="BRI: Performing % | DFC: Portfolio $B",
        xaxis_title="Year",
        plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
        legend=dict(orientation='h', yanchor='bottom', y=1.02),
    )
    st.plotly_chart(fig_dep, use_container_width=True)
    st.caption("Projection uses constant depreciation/appreciation rates. Actual trajectories are likely nonlinear.")

    st.divider()

    # Public perception
    st.subheader("The Soft Power Dimension")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Afrobarometer:** Africans aware of Chinese loans are concerned about debt. "
                   "Overall, Africans prefer the U.S. development model to China's BRI approach.")
        st.markdown("**Protest data:** Regions hosting Beijing-financed projects are more likely "
                   "to experience protests, suggesting BRI investment can generate anti-China sentiment.")
    with col2:
        st.markdown("**Democratic blowback:** Democratic countries that formally join BRI actually "
                   "receive lower volumes of contracts, suggesting citizen pressure limits engagement.")
        st.markdown("**USAID gap:** As USAID is shuttered and Western aid declines, projected 20% "
                   "decline in bilateral aid to SE Asia by 2026 creates an opening China may fill.")

    st.divider()
    st.markdown(
        "> **The strategic question:** The U.S. cannot compete with BRI on scale. "
        "The question is whether DFC's higher-quality, more sustainable model builds more "
        "durable influence than BRI's faster, larger, but more brittle approach. "
        "The CLM finds BRI depreciating at 9.9%/yr on quality while DFC appreciates at 11.4%/yr on scale. "
        "The trajectories are converging, but institutional constraints (DFC speed, USAID shutdown) "
        "may prevent the U.S. from capitalizing on BRI's quality collapse."
    )

# ============================================================
# PAGE: TRADE DIVERSION
# ============================================================
elif page == "Trade Diversion":
    st.title("Trade Diversion: Hirschman Ratio")

    # Compute Hirschman
    cn_us = df[df['series_id'].astype(str) == '389727017'].copy()
    cn_tot = df[df['series_id'].astype(str) == '352660201'].copy()
    cn_us_a = cn_us.set_index('date').resample('YE').sum()
    cn_tot_a = cn_tot.set_index('date').resample('YE').sum()
    merged = cn_us_a.join(cn_tot_a, lsuffix='_us', rsuffix='_total').dropna()
    merged['hirschman'] = merged['value_us'] / merged['value_total'] * 100
    merged['year'] = merged.index.year

    fig_h = go.Figure()
    fig_h.add_trace(go.Scatter(
        x=merged['year'], y=merged['hirschman'],
        mode='lines+markers+text', fill='tozeroy',
        text=[f"{h:.1f}%" for h in merged['hirschman']],
        textposition='top center', textfont=dict(size=9),
        line=dict(color='#2166ac', width=3),
        fillcolor='rgba(33,102,172,0.15)',
    ))

    for yr, label in [(2018, 'Section 301'), (2022, 'Oct 7 Controls'), (2025, 'Liberation Day')]:
        fig_h.add_vline(x=yr, line_dash="dash", line_color="gray", opacity=0.5,
                       annotation_text=label, annotation_position="top")

    fig_h.update_layout(
        template='plotly_white', height=500,
        title="Hirschman Dependency Ratio: U.S. Tariff Leverage Depreciating",
        yaxis_title="China Exports to U.S. / Total Exports (%)",
        xaxis_title="Year",
        plot_bgcolor='#ffffff', paper_bgcolor='#ffffff',
    )
    st.plotly_chart(fig_h, use_container_width=True)

    col1, col2, col3 = st.columns(3)
    col1.metric("2017 (pre-tariff)", "19.1%")
    col2.metric("2026 (current)", "10.2%", "-8.9pp")
    col3.metric("Depreciation Rate", "6.7%/yr")

    st.divider()
    st.subheader("Depreciation Acceleration")
    col1, col2, col3 = st.columns(3)
    col1.metric("Pre-escalation (2017-2022)", "3.1%/yr")
    col2.metric("Post-escalation (2022-2025)", "12.0%/yr")
    col3.metric("Acceleration", "3.9x", help="Tariff depreciation accelerated nearly 4x after 2022")

    st.markdown("**Trade diversion destinations:** ASEAN +13.4% ($665B), EU +8.4% ($560B), Africa +25.8%. "
               "China posted a record $1.2T trade surplus in 2025 despite a 39% decline in U.S. exports.")

# ============================================================
# FOOTER
# ============================================================
st.divider()
st.caption("Coercive Leverage Matrix | John Blakeslee | International Economics Team | "
          "Preliminary Estimates, April 2026 | See Technical Appendix for methodology and score justifications.")

# ============================================================
# ADDITIONAL PAGE: Add to sidebar navigation
# ============================================================
# (This section is appended; we'll integrate it into the sidebar in the next edit)
