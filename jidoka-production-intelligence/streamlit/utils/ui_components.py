"""
Reusable UI Components for VoltStream OPE Dashboard
====================================================

Styled components following SNOWFLAKE_STREAMLIT_GUIDELINES.md:
- No st.expander for important content
- Scrollable containers instead of hidden content
- Inline AI content cards
- Dark theme styling

Color palette (Tailwind Slate):
- Background: #0f172a (slate-900)
- Surface: #1e293b (slate-800)
- Border: #334155 (slate-700)
- Text: #e2e8f0 (slate-200)
- Muted: #94a3b8 (slate-400)
- Accent: #3b82f6 (blue-500)
- Success: #10b981 (emerald-500)
- Warning: #f59e0b (amber-500)
- Danger: #ef4444 (red-500)
"""

import streamlit as st
from typing import List, Dict, Any, Optional


# =============================================================================
# THEME CONSTANTS
# =============================================================================

COLORS = {
    'background': '#0f172a',
    'surface': '#1e293b',
    'border': '#334155',
    'text': '#e2e8f0',
    'muted': '#94a3b8',
    'accent': '#3b82f6',
    'success': '#10b981',
    'warning': '#f59e0b',
    'danger': '#ef4444',
    'snowflake': '#29B5E8',
}

PLOTLY_THEME = {
    'paper_bgcolor': COLORS['background'],
    'plot_bgcolor': COLORS['background'],
    'font': {'color': COLORS['text']},
    'hoverlabel': {
        'bgcolor': COLORS['surface'],
        'bordercolor': COLORS['border'],
        'font': {'size': 12, 'color': COLORS['text']}
    }
}


# =============================================================================
# METRIC CARDS
# =============================================================================

def render_metric_card(
    label: str,
    value: str,
    delta: Optional[str] = None,
    delta_color: str = "normal",
    icon: Optional[str] = None
):
    """
    Render a styled metric card using native st.metric for reliable SiS rendering.
    
    Args:
        label: Metric label
        value: Main value to display
        delta: Optional delta/change text
        delta_color: "normal" (green for positive), "inverse" (red for positive), "off" (no color)
        icon: Optional emoji icon (prepended to label)
    """
    # Prepend icon to label if provided
    display_label = f"{icon} {label}" if icon else label
    
    # Normalize delta_color to valid st.metric values
    valid_delta_colors = ["normal", "inverse", "off"]
    normalized_delta_color = delta_color if delta_color in valid_delta_colors else "off"
    
    # Use native st.metric for reliable rendering in Streamlit in Snowflake
    st.metric(
        label=display_label,
        value=value,
        delta=delta,
        delta_color=normalized_delta_color
    )


def render_metric_row(metrics: List[Dict[str, Any]]):
    """
    Render a row of metric cards.
    
    Args:
        metrics: List of dicts with keys: label, value, delta, delta_color, icon
    """
    cols = st.columns(len(metrics))
    for col, metric in zip(cols, metrics):
        with col:
            render_metric_card(
                label=metric.get('label', ''),
                value=metric.get('value', ''),
                delta=metric.get('delta'),
                delta_color=metric.get('delta_color', 'normal'),
                icon=metric.get('icon')
            )


# =============================================================================
# ALERT CARDS
# =============================================================================

def get_risk_color(level: str) -> str:
    """Get color for risk level."""
    level_upper = level.upper()
    if level_upper in ['CRITICAL', 'HIGH']:
        return COLORS['danger']
    elif level_upper in ['MEDIUM', 'MODERATE', 'WARNING']:
        return COLORS['warning']
    else:
        return COLORS['success']


def render_alert_card(
    title: str,
    subtitle: str,
    risk_level: str,
    details: Dict[str, str],
    recommendation: Optional[str] = None,
    badge_text: Optional[str] = None
):
    """
    Render a styled alert card with risk coloring.
    
    Args:
        title: Alert title
        subtitle: Secondary text
        risk_level: "CRITICAL", "HIGH", "MEDIUM", "LOW"
        details: Dict of label-value pairs to display
        recommendation: Optional recommendation text
        badge_text: Optional custom badge text (defaults to risk_level if not provided)
    """
    color = get_risk_color(risk_level)
    display_badge = badge_text if badge_text else risk_level
    
    details_html = ''.join([
        f'<span style="color: {COLORS["muted"]};">{k}: <strong style="color: {COLORS["text"]};">{v}</strong></span><br>'
        for k, v in details.items()
    ])
    
    rec_html = f'''
    <div style="margin-top: 0.75rem; padding-top: 0.75rem; border-top: 1px solid {COLORS['border']};">
        <strong style="color: {COLORS['text']};">Recommendation:</strong>
        <span style="color: {COLORS['muted']};">{recommendation}</span>
    </div>
    ''' if recommendation else ''
    
    st.markdown(f'''
    <div style="background: rgba({int(color[1:3], 16)}, {int(color[3:5], 16)}, {int(color[5:7], 16)}, 0.1);
                border-left: 4px solid {color}; padding: 1rem; border-radius: 0 8px 8px 0;
                margin-bottom: 0.75rem;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
            <div>
                <strong style="color: {COLORS['text']};">{title}</strong>
                <div style="color: {COLORS['muted']}; font-size: 0.875rem; margin-top: 0.25rem;">{subtitle}</div>
            </div>
            <span style="background: {color}; color: white; padding: 2px 8px; border-radius: 12px;
                         font-size: 0.75rem; font-weight: 600;">{display_badge}</span>
        </div>
        <div style="margin-top: 0.75rem; font-size: 0.875rem;">
            {details_html}
        </div>
        {rec_html}
    </div>
    ''', unsafe_allow_html=True)


# =============================================================================
# AI INSIGHT CARDS (Not expander - inline display)
# =============================================================================

def render_ai_insight(content: str, title: str = "AI Analysis"):
    """
    Render an inline AI insight card (NOT in expander per guidelines).
    
    Args:
        content: AI-generated text content
        title: Card title
    """
    st.markdown(f'''
    <div style="background: rgba(59, 130, 246, 0.08); border-left: 3px solid {COLORS['accent']}; 
                padding: 0.75rem 1rem; margin-top: 0.5rem; border-radius: 0 8px 8px 0;">
        <div style="color: {COLORS['accent']}; font-size: 0.75rem; text-transform: uppercase; 
                    letter-spacing: 0.05em; margin-bottom: 0.25rem;">{title}</div>
        <p style="color: {COLORS['text']}; line-height: 1.5; margin: 0;">{content}</p>
    </div>
    ''', unsafe_allow_html=True)


# =============================================================================
# SCROLLABLE CONTAINERS (Alternative to expanders)
# =============================================================================

def render_scrollable_list(items: List[str], max_height: int = 150, title: Optional[str] = None):
    """
    Render a scrollable list container (alternative to expander).
    
    Args:
        items: List of text items
        max_height: Maximum height in pixels
        title: Optional title above the list
    """
    if title:
        st.markdown(f"**{title}**")
    
    items_html = ''.join([
        f'<div style="padding: 0.5rem; border-bottom: 1px solid {COLORS["border"]}; color: {COLORS["text"]};">{item}</div>'
        for item in items
    ])
    
    st.markdown(f'''
    <div style="max-height: {max_height}px; overflow-y: auto; background: {COLORS['surface']};
                border-radius: 8px; border: 1px solid {COLORS['border']};">
        {items_html}
    </div>
    ''', unsafe_allow_html=True)


def render_chip_list(items: List[str], max_height: int = 120):
    """
    Render items as chips in a scrollable container.
    
    Args:
        items: List of chip labels
        max_height: Maximum height in pixels
    """
    chips_html = ''.join([
        f'''<span style="display: inline-block; background: {COLORS['surface']}; 
                        border: 1px solid {COLORS['border']}; border-radius: 16px;
                        padding: 4px 12px; margin: 4px; color: {COLORS['text']};
                        font-size: 0.875rem;">{item}</span>'''
        for item in items
    ])
    
    st.markdown(f'''
    <div style="max-height: {max_height}px; overflow-y: auto; padding: 8px; 
                background: rgba(15, 23, 42, 0.5); border-radius: 8px;">
        {chips_html}
    </div>
    ''', unsafe_allow_html=True)


# =============================================================================
# DATA SOURCE BADGES
# =============================================================================

def render_data_source_badge(source_type: str, label: str):
    """
    Render a data source badge with correct coloring per About page guidelines.
    
    Args:
        source_type: "internal", "external", or "model"
        label: Badge text
    """
    colors = {
        'internal': ('#1e40af', '#60a5fa'),  # Blue
        'external': ('#b45309', '#fbbf24'),  # Amber
        'model': ('#166534', '#4ade80'),     # Green
    }
    
    bg, text = colors.get(source_type.lower(), ('#6b7280', '#e2e8f0'))
    
    st.markdown(f'''
    <span style="display: inline-block; background: rgba({int(bg[1:3], 16)}, {int(bg[3:5], 16)}, {int(bg[5:7], 16)}, 0.2);
                 border-left: 4px solid {bg}; padding: 0.5rem 1rem; border-radius: 0 8px 8px 0;
                 margin: 0.25rem 0;">
        <strong style="color: {text};">{source_type.title()}</strong>
        <span style="color: {COLORS['muted']}; margin-left: 0.5rem;">{label}</span>
    </span>
    ''', unsafe_allow_html=True)


# =============================================================================
# LEGEND COMPONENTS
# =============================================================================

def render_legend(items: List[Dict[str, str]]):
    """
    Render a horizontal legend.
    
    Args:
        items: List of dicts with 'color' and 'label' keys
    """
    legend_html = '<div style="display: flex; gap: 1.5rem; justify-content: center; margin: 0.5rem 0;">'
    for item in items:
        legend_html += f'''
            <span style="color: {COLORS['muted']};">
                <span style="color: {item['color']};">●</span> {item['label']}
            </span>
        '''
    legend_html += '</div>'
    st.markdown(legend_html, unsafe_allow_html=True)


# =============================================================================
# SECTION HEADERS
# =============================================================================

def render_section_header(title: str, subtitle: Optional[str] = None, icon: Optional[str] = None):
    """
    Render a styled section header.
    
    Args:
        title: Section title
        subtitle: Optional subtitle text
        icon: Optional emoji icon
    """
    icon_html = f'{icon} ' if icon else ''
    subtitle_html = f'<div style="color: {COLORS["muted"]}; font-size: 0.875rem; font-style: italic;">{subtitle}</div>' if subtitle else ''
    
    st.markdown(f'''
    <div style="margin-top: 1.5rem; margin-bottom: 1rem;">
        <h4 style="color: {COLORS['text']}; margin-bottom: 0.25rem;">{icon_html}{title}</h4>
        {subtitle_html}
    </div>
    ''', unsafe_allow_html=True)


# =============================================================================
# GLOBAL STYLES
# =============================================================================

def apply_global_styles():
    """Apply global dark theme styles to the app."""
    st.markdown(f"""
    <style>
        /* Dark theme with Snowflake blue accents */
        .stApp {{
            background-color: {COLORS['background']};
        }}
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {{
            background-color: {COLORS['surface']};
        }}
        
        /* ===== SIDEBAR NAVIGATION STYLING ===== */
        /* Navigation links - button style */
        [data-testid="stSidebarNavLink"] {{
            background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%) !important;
            border: 1px solid rgba(41, 181, 232, 0.2) !important;
            border-radius: 10px !important;
            margin: 4px 8px !important;
            padding: 8px 12px !important;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2) !important;
        }}
        
        /* Navigation text */
        [data-testid="stSidebarNav"] a,
        [data-testid="stSidebarNav"] span,
        [data-testid="stSidebarNavItems"] a,
        [data-testid="stSidebarNavItems"] span,
        [data-testid="stSidebarNavLink"] span,
        section[data-testid="stSidebar"] nav a,
        section[data-testid="stSidebar"] nav span {{
            color: {COLORS['text']} !important;
            font-weight: 500 !important;
            letter-spacing: 0.3px !important;
        }}
        
        /* Hover effect - glow */
        [data-testid="stSidebarNavLink"]:hover {{
            background: linear-gradient(135deg, rgba(41, 181, 232, 0.15) 0%, rgba(30, 41, 59, 0.95) 100%) !important;
            border-color: rgba(41, 181, 232, 0.5) !important;
            box-shadow: 0 4px 15px rgba(41, 181, 232, 0.25), 0 0 20px rgba(41, 181, 232, 0.1) !important;
            transform: translateX(4px) !important;
        }}
        
        [data-testid="stSidebarNavLink"]:hover span {{
            color: {COLORS['snowflake']} !important;
        }}
        
        /* Active navigation item */
        [data-testid="stSidebarNavLink"][aria-selected="true"] {{
            background: linear-gradient(135deg, rgba(41, 181, 232, 0.2) 0%, rgba(41, 181, 232, 0.05) 100%) !important;
            border-color: {COLORS['snowflake']} !important;
            box-shadow: 0 0 15px rgba(41, 181, 232, 0.3), inset 0 0 20px rgba(41, 181, 232, 0.05) !important;
        }}
        
        [data-testid="stSidebarNavLink"][aria-selected="true"] span {{
            color: {COLORS['snowflake']} !important;
            font-weight: 600 !important;
        }}
        
        /* Title styling */
        h1 {{
            color: #f8fafc !important;
            font-weight: 700 !important;
        }}
        
        h2, h3, h4, h5 {{
            color: {COLORS['text']} !important;
        }}
        
        /* Metric styling */
        [data-testid="stMetricValue"] {{
            color: {COLORS['snowflake']} !important;
        }}
        
        /* Metric labels (Average OEE, OEE-OPE Gap, etc.) */
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] label,
        [data-testid="stMetricLabel"] p,
        [data-testid="stMetricLabel"] div {{
            color: {COLORS['text']} !important;
        }}
        
        /* Slider labels */
        [data-testid="stSlider"] label,
        [data-testid="stSlider"] p,
        .stSlider label,
        .stSlider p {{
            color: {COLORS['text']} !important;
        }}
        
        /* Chart/plot titles and labels */
        [data-testid="stVegaLiteChart"] text,
        [data-testid="stPlotlyChart"] text,
        .js-plotly-plot .gtitle,
        .js-plotly-plot .xtitle,
        .js-plotly-plot .ytitle,
        .js-plotly-plot .legendtext {{
            fill: {COLORS['text']} !important;
            color: {COLORS['text']} !important;
        }}
        
        /* General text/paragraph elements */
        [data-testid="stMarkdown"] p,
        [data-testid="stText"],
        .stMarkdown p {{
            color: {COLORS['text']} !important;
        }}
        
        /* Subheaders - st.subheader() */
        [data-testid="stSubheader"],
        [data-testid="stSubheaderContainer"],
        [data-testid="stMarkdown"] h2,
        [data-testid="stMarkdown"] h3,
        [data-testid="stMarkdown"] h4,
        [data-testid="stMarkdown"] h5,
        .stMarkdown h2,
        .stMarkdown h3,
        .stMarkdown h4,
        .stMarkdown h5 {{
            color: {COLORS['text']} !important;
        }}
        
        /* Subheaders and captions */
        [data-testid="stCaptionContainer"],
        .stCaption {{
            color: #94a3b8 !important;
        }}
        
        /* Expander text and content */
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary span,
        [data-testid="stExpander"] p,
        [data-testid="stExpander"] li,
        .streamlit-expanderHeader,
        .streamlit-expanderContent p,
        .streamlit-expanderContent li {{
            color: {COLORS['text']} !important;
        }}
        
        /* Lists - bullet points and numbered */
        [data-testid="stMarkdown"] ul li,
        [data-testid="stMarkdown"] ol li,
        .stMarkdown ul li,
        .stMarkdown ol li,
        ul li,
        ol li {{
            color: {COLORS['text']} !important;
        }}
        
        /* Strong/bold text in lists */
        [data-testid="stMarkdown"] li strong,
        .stMarkdown li strong,
        li strong {{
            color: {COLORS['snowflake']} !important;
        }}
        
        /* Checkbox labels */
        [data-testid="stCheckbox"] label,
        [data-testid="stCheckbox"] label p,
        [data-testid="stCheckbox"] span,
        [data-testid="stCheckbox"] p,
        .stCheckbox label,
        .stCheckbox label p,
        .stCheckbox span,
        .stCheckbox p {{
            color: {COLORS['text']} !important;
        }}
        
        /* Metric labels only (keep values cyan) */
        [data-testid="stMetricLabel"] {{
            color: {COLORS['text']} !important;
        }}
        
        /* All markdown text spans */
        [data-testid="stMarkdown"] span,
        .stMarkdown span {{
            color: {COLORS['text']} !important;
        }}
        
        /* Italicized/secondary text */
        [data-testid="stMarkdown"] em,
        .stMarkdown em {{
            color: {COLORS['muted']} !important;
        }}
        
        /* Table styling - headers and cells */
        [data-testid="stMarkdown"] table,
        [data-testid="stMarkdown"] th,
        [data-testid="stMarkdown"] td,
        [data-testid="stTable"] th,
        [data-testid="stTable"] td,
        .stMarkdown table,
        .stMarkdown th,
        .stMarkdown td,
        table th,
        table td {{
            color: {COLORS['text']} !important;
            border-color: {COLORS['surface']} !important;
        }}
        
        /* Table header styling */
        [data-testid="stMarkdown"] th,
        [data-testid="stTable"] th,
        .stMarkdown th,
        table th {{
            color: {COLORS['snowflake']} !important;
            background-color: rgba(41, 181, 232, 0.1) !important;
        }}
        
        /* All paragraph text in markdown */
        [data-testid="stMarkdown"] p,
        .stMarkdown p {{
            color: {COLORS['text']} !important;
        }}
        
        /* Text after colons in lists (normal weight spans) */
        [data-testid="stMarkdown"] li *,
        .stMarkdown li * {{
            color: {COLORS['text']} !important;
        }}
        
        /* Keep bold/strong text highlighted */
        [data-testid="stMarkdown"] strong,
        .stMarkdown strong,
        strong {{
            color: {COLORS['snowflake']} !important;
        }}
        
        /* Dataframe styling */
        .stDataFrame {{
            background-color: {COLORS['surface']};
        }}
        
        /* Dataframe cells */
        .stDataFrame td,
        .stDataFrame th,
        [data-testid="stDataFrame"] td,
        [data-testid="stDataFrame"] th {{
            color: {COLORS['text']} !important;
        }}
        
        /* Inline code styling (backticks) */
        [data-testid="stMarkdown"] code,
        .stMarkdown code,
        code {{
            background-color: rgba(41, 181, 232, 0.15) !important;
            color: {COLORS['snowflake']} !important;
            padding: 2px 6px !important;
            border-radius: 4px !important;
        }}
    </style>
    """, unsafe_allow_html=True)

