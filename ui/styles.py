"""Custom CSS styling and selectable color themes for LifeOps AI."""

import streamlit as st


THEMES = {
    "Academic": {
        "accent": "#17365D",
        "accent_hover": "#224A78",
        "accent_light": "#E8EEF5",
        "highlight": "#C7A34B",
        "background": "#F5F2EA",
        "surface": "#FFFFFF",
        "surface_alt": "#EEE9DE",
        "text": "#1E293B",
        "muted": "#596579",
        "border": "#DED8CA",
        "status_pending": "#D97706",
        "status_progress": "#2563EB",
        "status_complete": "#059669",
        "status_overdue": "#DC2626",
        "status_pending_text": "#92400E",
        "status_progress_text": "#1D4ED8",
        "status_complete_text": "#047857",
        "status_overdue_text": "#B91C1C",
    },
    "Ocean": {
        "accent": "#087E8B",
        "accent_hover": "#066873",
        "accent_light": "#DDF3F4",
        "highlight": "#59B8C2",
        "background": "#EFF7F8",
        "surface": "#FFFFFF",
        "surface_alt": "#E1F0F1",
        "text": "#15343A",
        "muted": "#49666C",
        "border": "#C8E0E2",
        "status_pending": "#B45309",
        "status_progress": "#0369A1",
        "status_complete": "#047857",
        "status_overdue": "#B91C1C",
        "status_pending_text": "#92400E",
        "status_progress_text": "#075985",
        "status_complete_text": "#065F46",
        "status_overdue_text": "#991B1B",
    },
    "Forest": {
        "accent": "#38734F",
        "accent_hover": "#2D5D40",
        "accent_light": "#E4F1E8",
        "highlight": "#A3B18A",
        "background": "#F2F6F0",
        "surface": "#FFFFFF",
        "surface_alt": "#E7EEE3",
        "text": "#26372B",
        "muted": "#56685A",
        "border": "#D4E0D1",
        "status_pending": "#A16207",
        "status_progress": "#1D4ED8",
        "status_complete": "#15803D",
        "status_overdue": "#B91C1C",
        "status_pending_text": "#854D0E",
        "status_progress_text": "#1E40AF",
        "status_complete_text": "#166534",
        "status_overdue_text": "#991B1B",
    },
    "Dark": {
        "accent": "#8DB8FF",
        "accent_hover": "#B1CEFF",
        "accent_light": "#263B59",
        "highlight": "#D5AE5B",
        "background": "#111827",
        "surface": "#1F2937",
        "surface_alt": "#273449",
        "text": "#F3F4F6",
        "muted": "#B3BDCC",
        "border": "#3B4658",
        "status_pending": "#FFBD69",
        "status_progress": "#8DB8FF",
        "status_complete": "#63D995",
        "status_overdue": "#FF6B6B",
        "status_pending_text": "#FFBD69",
        "status_progress_text": "#8DB8FF",
        "status_complete_text": "#63D995",
        "status_overdue_text": "#FF6B6B",
    },
    "Black & White": {
        "accent": "#FFFFFF",
        "accent_hover": "#E5E5E5",
        "accent_light": "#333333",
        "highlight": "#FFFFFF",
        "background": "#000000",
        "surface": "#111111",
        "surface_alt": "#1A1A1A",
        "text": "#FFFFFF",
        "muted": "#CCCCCC",
        "border": "#444444",
        "status_pending": "#AAAAAA",
        "status_progress": "#777777",
        "status_complete": "#FFFFFF",
        "status_overdue": "#DDDDDD",
        "status_pending_text": "#FFFFFF",
        "status_progress_text": "#FFFFFF",
        "status_complete_text": "#FFFFFF",
        "status_overdue_text": "#FFFFFF",
    },
}


def apply_custom_styles(theme: str = "Academic") -> None:
    """Apply the selected color palette to the Streamlit interface."""
    if theme not in THEMES:
        raise ValueError(f"Unknown theme: {theme}")
    palette = THEMES[theme]

    st.markdown(
        f"""
        <style>
            :root {{
                --lifeops-accent: {palette["accent"]};
                --lifeops-accent-hover: {palette["accent_hover"]};
                --lifeops-accent-light: {palette["accent_light"]};
                --lifeops-highlight: {palette["highlight"]};
                --lifeops-bg: {palette["background"]};
                --lifeops-surface: {palette["surface"]};
                --lifeops-surface-alt: {palette["surface_alt"]};
                --lifeops-text: {palette["text"]};
                --lifeops-muted: {palette["muted"]};
                --lifeops-border: {palette["border"]};
                --lifeops-status-pending: {palette["status_pending"]};
                --lifeops-status-progress: {palette["status_progress"]};
                --lifeops-status-complete: {palette["status_complete"]};
                --lifeops-status-overdue: {palette["status_overdue"]};
                --lifeops-status-pending-text: {palette["status_pending_text"]};
                --lifeops-status-progress-text: {palette["status_progress_text"]};
                --lifeops-status-complete-text: {palette["status_complete_text"]};
                --lifeops-status-overdue-text: {palette["status_overdue_text"]};
            }}
            body, .stApp {{
                background-color: var(--lifeops-bg);
                color: var(--lifeops-text);
            }}
            .stApp {{
                --primary-color: {palette["accent"]};
                --background-color: {palette["background"]};
                --secondary-background-color: {palette["surface_alt"]};
                --text-color: {palette["text"]};
                color-scheme: {"dark" if theme in ("Dark", "Black & White") else "light"};
            }}
            section[data-testid="stSidebar"] {{
                background-color: var(--lifeops-surface-alt);
                border-right: 1px solid var(--lifeops-border);
            }}
            .stApp header {{
                background-color: transparent;
            }}
            .stApp h1, .stApp h2, .stApp h3, .stApp h4,
            .stApp h5, .stApp h6, .stApp label, .stApp p, .stApp li {{
                color: var(--lifeops-text);
            }}
            .stApp [data-testid="stWidgetLabel"],
            .stApp [data-testid="stWidgetLabel"] p,
            .stApp [data-testid="stMarkdownContainer"],
            .stApp [data-testid="stChatMessage"] {{
                color: var(--lifeops-text);
            }}
            .stApp [data-testid="stCaptionContainer"],
            .stApp [data-testid="stCaptionContainer"] p {{
                color: var(--lifeops-muted);
            }}
            .stApp [data-testid="stAlertContainer"] {{
                background-color: var(--lifeops-surface-alt);
                border: 1px solid var(--lifeops-border);
                color: var(--lifeops-text);
            }}
            .stApp [data-testid^="stAlertContent"] {{
                color: var(--lifeops-text);
            }}
            .stApp [data-testid="stMarkdownContainer"] code,
            .stApp [data-testid="stMarkdownContainer"] pre {{
                color: var(--lifeops-text);
                background-color: var(--lifeops-surface-alt);
            }}
            .stApp [data-baseweb="input"] input,
            .stApp [data-baseweb="textarea"] textarea,
            .stApp [data-baseweb="select"],
            .stApp [data-baseweb="select"] span {{
                color: var(--lifeops-text);
            }}
            .stApp input:not([type="checkbox"]):not([type="radio"]):not([type="file"]),
            .stApp textarea,
            .stApp [role="combobox"] {{
                color: var(--lifeops-text);
                background-color: var(--lifeops-surface);
            }}
            .stApp [data-testid="stSelectbox"] [role="group"] {{
                background-color: var(--lifeops-surface);
                border-color: var(--lifeops-border);
                color: var(--lifeops-text);
            }}
            .stApp input::placeholder,
            .stApp textarea::placeholder {{
                color: var(--lifeops-muted);
                opacity: 1;
            }}
            .stApp [data-baseweb="popover"],
            .stApp [data-baseweb="menu"],
            .stApp [role="listbox"] {{
                background-color: var(--lifeops-surface);
                color: var(--lifeops-text);
            }}
            .stApp [role="option"] {{
                color: var(--lifeops-text);
            }}
            .stApp h1 {{
                border-bottom: 2px solid var(--lifeops-highlight);
                padding-bottom: 0.25rem;
            }}
            .main .block-container {{
                padding-top: 2rem;
                padding-bottom: 3rem;
                max-width: 1200px;
            }}
            .stApp .stButton > button {{
                border-color: var(--lifeops-border);
                color: var(--lifeops-text);
            }}
            .stApp .stButton > button[kind="primary"] {{
                background-color: var(--lifeops-accent);
                border-color: var(--lifeops-accent);
                color: {"#111111" if theme == "Black & White" else "#172033" if theme == "Dark" else "#FFFFFF"};
            }}
            .stApp .stButton > button[kind="primary"]:hover {{
                background-color: var(--lifeops-accent-hover);
                border-color: var(--lifeops-accent-hover);
            }}
            .stApp [data-baseweb="select"] > div,
            .stApp [data-baseweb="input"] > div,
            .stApp textarea {{
                background-color: var(--lifeops-surface);
                border-color: var(--lifeops-border);
                color: var(--lifeops-text);
            }}
            .metric-card, .content-card,
            div[data-testid="stMetric"] {{
                background: var(--lifeops-surface);
                color: var(--lifeops-text);
                border: 1px solid var(--lifeops-border);
                border-radius: 12px;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
            }}
            .metric-card {{
                padding: 1.25rem 1rem;
                transition: transform 0.15s ease, box-shadow 0.15s ease;
                text-align: left;
            }}
            .metric-card:hover {{
                transform: translateY(-2px);
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            }}
            .metric-title {{
                font-size: 0.85rem;
                font-weight: 600;
                color: var(--lifeops-muted);
                letter-spacing: 0.02em;
                margin-bottom: 0.35rem;
            }}
            .metric-value {{
                font-size: 1.85rem;
                font-weight: 700;
                color: var(--lifeops-text);
                line-height: 1.2;
            }}
            .metric-value.status-pending {{ color: var(--lifeops-status-pending-text); }}
            .metric-value.status-progress {{ color: var(--lifeops-status-progress-text); }}
            .metric-value.status-complete {{ color: var(--lifeops-status-complete-text); }}
            .metric-value.status-overdue {{ color: var(--lifeops-status-overdue-text); }}
            .metric-subtext {{
                font-size: 0.75rem;
                color: var(--lifeops-muted);
                margin-top: 0.35rem;
            }}
            .badge-pending, .badge-inprogress, .badge-completed, .badge-overdue {{
                padding: 2px 8px;
                border-radius: 9999px;
                font-size: 0.75rem;
                font-weight: 600;
            }}
            .badge-pending {{ background-color: #FEF3C7; color: #92400E; }}
            .badge-inprogress {{ background-color: #DBEAFE; color: #1E40AF; }}
            .badge-completed {{ background-color: #D1FAE5; color: #065F46; }}
            .badge-overdue {{ background-color: #FEE2E2; color: #991B1B; }}
            {"".join(f".{badge} {{ background-color: #222222; color: #FFFFFF; border: 1px solid #666666; }}" for badge in ("badge-pending", "badge-inprogress", "badge-completed", "badge-overdue")) if theme == "Black & White" else ""}
            .tool-pill {{
                display: inline-block;
                background: var(--lifeops-surface-alt);
                color: var(--lifeops-muted);
                border: 1px solid var(--lifeops-border);
                border-radius: 6px;
                padding: 3px 10px;
                font-size: 0.75rem;
                font-family: monospace;
                margin-right: 6px;
                margin-bottom: 6px;
            }}
            .content-card {{
                padding: 1.5rem;
                margin-bottom: 1.5rem;
            }}
            .distribution-card {{
                background: var(--lifeops-surface);
                border: 1px solid var(--lifeops-border);
                border-radius: 14px;
                padding: 1rem 1.1rem;
            }}
            .distribution-header {{
                display: flex;
                align-items: baseline;
                justify-content: space-between;
                gap: 0.75rem;
                color: var(--lifeops-muted);
                font-size: 0.82rem;
            }}
            .distribution-header strong {{
                color: var(--lifeops-text);
                font-size: 1.4rem;
                letter-spacing: -0.03em;
            }}
            .distribution-rows {{
                display: grid;
                gap: 0.85rem;
                margin-top: 1.1rem;
            }}
            .distribution-row {{
                display: grid;
                gap: 0.4rem;
            }}
            .distribution-row-heading {{
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 0.75rem;
            }}
            .distribution-segment {{
                min-width: 0;
                height: 100%;
                border-radius: 999px;
            }}
            .distribution-pending {{ background: var(--lifeops-status-pending); }}
            .distribution-progress {{ background: var(--lifeops-status-progress); }}
            .distribution-complete {{ background: var(--lifeops-status-complete); }}
            .distribution-label {{
                display: flex;
                align-items: center;
                gap: 0.35rem;
                min-width: 0;
                color: var(--lifeops-text);
                font-size: 0.82rem;
                white-space: nowrap;
            }}
            .distribution-row-value {{
                display: flex;
                align-items: baseline;
                gap: 0.45rem;
                color: var(--lifeops-text);
            }}
            .distribution-row-value strong {{ font-size: 0.9rem; }}
            .distribution-row-value span {{
                color: var(--lifeops-muted);
                font-size: 0.75rem;
            }}
            .distribution-dot {{
                flex: 0 0 8px;
                width: 8px;
                height: 8px;
                border-radius: 50%;
            }}
            .distribution-track {{
                height: 7px;
                overflow: hidden;
                border-radius: 999px;
                background: var(--lifeops-surface-alt);
            }}
            .distribution-overdue {{
                margin-top: 0.75rem;
                padding-top: 0.65rem;
                border-top: 1px solid var(--lifeops-border);
                color: var(--lifeops-muted);
                font-size: 0.75rem;
            }}
            .distribution-overdue.active {{
                color: var(--lifeops-status-overdue-text);
                font-weight: 600;
            }}
            .dashboard-deadline,
            .dashboard-activity {{
                background: var(--lifeops-surface);
                border: 1px solid var(--lifeops-border);
                border-radius: 8px;
                color: var(--lifeops-text);
            }}
            .dashboard-deadline {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 0.75rem;
                padding: 0.75rem;
                margin-bottom: 0.5rem;
            }}
            .dashboard-deadline-title {{ color: var(--lifeops-text); font-weight: 600; }}
            .dashboard-deadline-meta {{ color: var(--lifeops-muted); font-size: 0.8rem; }}
            .dashboard-activity {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 0.75rem;
                padding: 0.65rem 0.85rem;
                margin-bottom: 0.4rem;
                font-size: 0.85rem;
            }}
            .dashboard-activity-name {{ color: var(--lifeops-accent); font-weight: 700; }}
            .dashboard-activity-summary {{ color: var(--lifeops-text); }}
            .dashboard-activity-time {{ color: var(--lifeops-muted); font-size: 0.78rem; }}
            .planner-day {{
                background: var(--lifeops-surface);
                border: 1px solid var(--lifeops-border);
                border-radius: 8px;
                color: var(--lifeops-text);
                min-height: 240px;
                min-width: 0;
                padding: 6px;
            }}
            .planner-day.today {{ border: 2px solid var(--lifeops-accent); }}
            .planner-day-header {{
                background: var(--lifeops-surface-alt);
                border-radius: 4px;
                color: var(--lifeops-text);
                font-size: 0.78rem;
                font-weight: 700;
                margin-bottom: 8px;
                padding: 6px;
                text-align: center;
            }}
            .planner-day-date {{ color: var(--lifeops-muted); font-size: 0.7rem; font-weight: 400; white-space: nowrap; }}
            .planner-no-tasks {{ color: var(--lifeops-muted); font-size: 0.75rem; padding-top: 20px; text-align: center; }}
            .planner-task {{
                background: var(--lifeops-surface-alt);
                border-left: 3px solid var(--lifeops-border);
                border-radius: 4px;
                color: var(--lifeops-text);
                font-size: 0.75rem;
                margin-bottom: 6px;
                padding: 6px;
            }}
            .planner-task.urgent {{ border-left-color: var(--lifeops-status-overdue); }}
            .planner-task.high {{ border-left-color: var(--lifeops-status-pending); }}
            .planner-task.medium {{ border-left-color: var(--lifeops-status-progress); }}
            .planner-task.low {{ border-left-color: var(--lifeops-muted); }}
            .distribution-empty {{
                padding: 1rem;
                background: var(--lifeops-surface);
                border: 1px dashed var(--lifeops-border);
                border-radius: 12px;
                color: var(--lifeops-muted);
                font-size: 0.85rem;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )
