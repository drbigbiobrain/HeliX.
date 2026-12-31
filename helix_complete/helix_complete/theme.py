"""
theme.py
Everything about LOOKS lives here:
  1. The Miami Sunset colours, in a DARK and a LIGHT version
  2. One CSS string, split into commented sections
  3. The matplotlib style used by every chart
No biology logic in this file.
"""

import math

# ---------------------------------------------------------------
# 1. COLOURS
# Miami Sunset: lavender (#b79ad8) -> pink (#f4a3bd) -> peach (#ffc78f),
# deep purple (#7a5aa8) and dark plum (#3b1f4a).
# ---------------------------------------------------------------

# Each nucleotide always has the SAME colour, in every chart and in both modes
NUCLEOTIDE_COLORS = {"A": "#ef7fa8", "T": "#9b7fd4", "G": "#f6a964", "C": "#5ab5c9"}

MIAMI_GRADIENT = "linear-gradient(135deg, #b79ad8 0%, #f4a3bd 55%, #ffc78f 100%)"

# The big banner on the Overview page (white text is readable on all of it)
BANNER_GRADIENT = "linear-gradient(105deg, #b8446e 0%, #a2457f 38%, #5b2b5e 74%, #341a3f 100%)"

DARK_MODE = {
    "background": ("radial-gradient(900px 520px at 88% -8%, rgba(183,154,216,0.20), transparent 60%), "
                   "radial-gradient(800px 620px at -8% 35%, rgba(224,95,130,0.18), transparent 60%), "
                   "radial-gradient(900px 600px at 50% 115%, rgba(255,199,143,0.09), transparent 60%), #1e0f1d"),
    "sidebar": "#190b18",
    "card": "#2c1629",
    "card_hover": "#3c2038",
    "input": "#221020",
    "border": "rgba(255, 255, 255, 0.08)",
    "border_strong": "rgba(255, 255, 255, 0.20)",
    "text": "#fbeff5",
    "muted": "#c0a2b8",
    "accent": "#f4a3bd",
    "ring": "rgba(244, 163, 189, 0.25)",
    "tag": "rgba(244, 163, 189, 0.16)",
    "on_gradient": "#2a1636",
    "shadow": "0 12px 28px rgba(0, 0, 0, 0.28)",
    "chart_bg": "#2c1629",
    "chart_text": "#fbeff5",
    "chart_muted": "#c0a2b8",
    "chart_grid": "#4a2c45",
}

LIGHT_MODE = {
    "background": ("radial-gradient(900px 520px at 88% -8%, rgba(183,154,216,0.35), transparent 60%), "
                   "radial-gradient(700px 520px at -8% 35%, rgba(244,163,189,0.25), transparent 60%), "
                   "radial-gradient(900px 600px at 50% 115%, rgba(255,199,143,0.30), transparent 60%), #f8f3f9"),
    "sidebar": "#fcf9fd",
    "card": "#ffffff",
    "card_hover": "#f8f2fb",
    "input": "#faf6fc",
    "border": "#ece1f1",
    "border_strong": "#d9c8e3",
    "text": "#2e1d3b",
    "muted": "#7a6789",
    "accent": "#7a5aa8",
    "ring": "rgba(122, 90, 168, 0.20)",
    "tag": "rgba(183, 154, 216, 0.30)",
    "on_gradient": "#2a1636",
    "shadow": "0 10px 28px rgba(90, 60, 120, 0.08)",
    "chart_bg": "#ffffff",
    "chart_text": "#2e1d3b",
    "chart_muted": "#7a6789",
    "chart_grid": "#efe6f3",
}


def get_palette(dark_mode):
    """Return the dark or the light version of the Miami Sunset colours."""
    if dark_mode:
        return DARK_MODE
    return LIGHT_MODE


# ---------------------------------------------------------------
# 2. THE CSS STRING
# Words like __TEXT__ are placeholders. build_css() replaces them with
# real colours. (We avoid str.format because CSS uses { } a lot.)
# ---------------------------------------------------------------
# The fonts are in their own snippet, so switching dark/light does not load them again.
FONT_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500&display=swap');
</style>
"""

CSS_TEMPLATE = """
<style>
/* ===== 1. PAGE BACKGROUND AND WIDTH ===== */
/* The background is one fixed layer behind the page, so scrolling never repaints it. */
.stApp { background: transparent; color: __TEXT__; }
.stApp::before { content: ""; position: fixed; inset: 0; z-index: -1; background: __BACKGROUND__; }
.block-container { position: relative; z-index: 1; padding-top: 2.4rem; padding-bottom: 3rem; max-width: 1280px; }
/* Snippets that only hold CSS should not take up any space. */
[data-testid="stElementContainer"]:has(style) { display: none; }
/* Streamlit fades old content while it works, which looks like flicker. Keep it solid. */
[data-stale="true"], [data-testid="stElementContainer"] { opacity: 1 !important; transition: none !important; }

/* ===== 2. STREAMLIT CHROME =====
   Hide only the menu, deploy button and footer.
   The header stays (transparent) because it holds the button
   that re-opens the sidebar after you close it. */
#MainMenu, footer, [data-testid="stMainMenu"], [data-testid="stAppDeployButton"],
.stDeployButton, [data-testid="stDecoration"] { display: none !important; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] { visibility: visible !important; }
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] button,
[data-testid="collapsedControl"] button {
  background: __CARD__ !important; border: 1px solid __BORDER__ !important;
  border-radius: 12px !important; color: __TEXT__ !important; }

/* ===== 3. FONTS AND TEXT ===== */
.stApp, .stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea,
.stApp button, .stApp td, .stApp [data-testid="stMarkdownContainer"] div, .stApp th, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
  font-family: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif; }
[data-testid="stIconMaterial"] { font-family: 'Material Symbols Rounded' !important; }
.stApp [data-testid="stMarkdownContainer"] p, .stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stWidgetLabel"] p, .stApp label { color: __TEXT__; font-size: 15px; }
[data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
[data-testid="stMarkdownContainer"] > p:last-child { margin-bottom: 0 !important; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: __TEXT__; letter-spacing: -0.01em; }
.stApp h2 { font-size: 22px; font-weight: 700; }
.stApp h3 { font-size: 17px; font-weight: 700; }
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] p {
  color: __MUTED__; font-size: 13px; opacity: 1; }
.stApp hr { border-color: __BORDER__; }
[data-testid="stCheckbox"] p, [data-testid="stToggle"] p { color: __TEXT__ !important; }

/* ===== 4. SIDEBAR ===== */
[data-testid="stSidebarCollapseButton"] * { color: __MUTED__ !important; }
[data-testid="stSidebar"] { background: __SIDEBAR__; border-right: 1px solid __BORDER__; }
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label { color: __TEXT__; }
[data-testid="stSidebarHeader"] { height: 2.6rem; padding-bottom: 0; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.55rem; }
/* Page buttons: quiet rows; the open page gets the sunset gradient */
.st-key-nav [data-testid="stVerticalBlock"], .st-key-nav { gap: 3px !important; }
.stApp .st-key-nav button { justify-content: flex-start !important; min-height: 38px; padding: 6px 12px !important; }
.stApp .st-key-nav button > div { justify-content: flex-start !important; }
.stApp .st-key-nav button[data-testid^="stBaseButton-secondary"] { background: transparent; border-color: transparent; color: __MUTED__; }
.stApp .st-key-nav button[data-testid^="stBaseButton-secondary"]:hover { background: __CARD__; color: __TEXT__; transform: none; }
.stApp .st-key-nav button[data-testid^="stBaseButton-primary"] { box-shadow: 0 6px 18px rgba(244, 163, 189, 0.22); }
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] { padding: 10px; }
/* On a phone the sidebar is closed, so a page menu is shown at the top instead */
.st-key-phone_nav { display: none; }
@media (max-width: 768px) { .st-key-phone_nav { display: flex; } }

/* ===== 5. BUTTONS =====
   Normal buttons are quiet cards; "primary" buttons use the sunset gradient. */
[data-testid="stElementContainer"]:has([data-testid="stButton"], [data-testid="stDownloadButton"], [data-testid="stFormSubmitButton"], [data-testid="stPopover"]),
[data-testid="stButton"], [data-testid="stDownloadButton"], [data-testid="stFormSubmitButton"], [data-testid="stPopover"] {
  width: 100% !important; }
.stApp button[data-testid^="stBaseButton-secondary"], [data-testid="stDownloadButton"] button,
[data-testid="stPopover"] button {
  background: __CARD__; color: __TEXT__; border: 1px solid __BORDER__; border-radius: 12px;
  font-weight: 600; transition: transform 0.18s ease, background-color 0.18s ease, border-color 0.18s ease; width: 100%; }
.stApp button[data-testid^="stBaseButton-secondary"]:hover, [data-testid="stDownloadButton"] button:hover,
[data-testid="stPopover"] button:hover {
  border-color: __ACCENT__; color: __TEXT__; transform: translateY(-1px); background: __CARD_HOVER__; }
.stApp button[data-testid^="stBaseButton-primary"] {
  background: __GRADIENT__; color: __ON_GRADIENT__; border: none; border-radius: 12px;
  font-weight: 700; width: 100%; box-shadow: 0 8px 22px rgba(244, 163, 189, 0.28); transition: transform 0.18s ease, background-color 0.18s ease, border-color 0.18s ease; }
.stApp button[data-testid^="stBaseButton-primary"]:hover { transform: translateY(-1px); filter: brightness(1.04);
  color: __ON_GRADIENT__; }
.stApp button:active { transform: scale(0.98) !important; }
.stApp button:focus-visible { outline: 3px solid __RING__; outline-offset: 2px; }
.stApp button p { color: inherit !important; font-weight: inherit; font-size: 14px; }

/* ===== 6. TEXT AND SELECT BOXES =====
   Streamlit paints these with its OWN light/dark colours, which may not
   match our mode. So we repaint every part of them with !important. */
[data-testid="stTextInput"] div, [data-testid="stSelectbox"] div, [data-testid="stMultiSelect"] div,
[data-testid="stNumberInput"] div, [data-testid="stTextArea"] div {
  background-color: __INPUT__ !important; color: __TEXT__ !important; border-color: __BORDER__ !important; }
[data-testid="stTextInput"] > div, [data-testid="stSelectbox"] > div, [data-testid="stMultiSelect"] > div,
[data-testid="stNumberInput"] > div, [data-testid="stTextArea"] > div { border-radius: 12px !important; }
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] div, [data-testid="InputInstructions"] {
  background-color: transparent !important; }
.stApp input, .stApp textarea { color: __TEXT__ !important; -webkit-text-fill-color: __TEXT__; caret-color: __ACCENT__; }
.stApp input::placeholder { color: __MUTED__ !important; -webkit-text-fill-color: __MUTED__; }
[data-testid="stTextInput"] svg, [data-testid="stSelectbox"] svg { color: __MUTED__ !important; fill: __MUTED__; }
[data-testid="stTextInput"] button { background: transparent !important; color: __MUTED__ !important; }

/* ===== 7. DROPDOWN LISTS AND POP-UP MENUS (drawn outside the page, so no .stApp) ===== */
ul[role="listbox"], div[role="listbox"], [data-baseweb="menu"], [data-baseweb="popover"] > div {
  background-color: __CARD__ !important; border-radius: 12px; }
li[role="option"], [role="option"] { background-color: __CARD__ !important; color: __TEXT__ !important; }
li[role="option"]:hover, [role="option"][aria-selected="true"] { background-color: __CARD_HOVER__ !important; }
[role="option"] div, [role="option"] span { color: __TEXT__ !important; background-color: transparent !important; }
[data-testid="stPopoverBody"] { background: __CARD__ !important; border: 1px solid __BORDER__; border-radius: 16px; }
[data-testid="stPopoverBody"] p, [data-testid="stPopoverBody"] label, [data-testid="stPopoverBody"] span {
  color: __TEXT__ !important; }

[data-testid="stPopoverBody"] * { font-family: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif; }
[data-testid="stPopoverBody"] [data-testid="stIconMaterial"] { font-family: 'Material Symbols Rounded' !important; }
[data-testid="stPopoverBody"] button { background: __CARD_HOVER__ !important; color: __TEXT__ !important;
  border: 1px solid __BORDER__ !important; border-radius: 12px; width: 100%; }

/* ===== 8. FILE UPLOADER ===== */
[data-testid="stFileChip"], [data-testid="stFileChip"] > div { background-color: __CARD_HOVER__ !important; color: __TEXT__ !important; }
[data-testid="stFileUploaderDropzone"] { background: __INPUT__; border: 1.5px dashed __BORDER_STRONG__;
  border-radius: 16px; transition: border-color 0.15s; }
[data-testid="stFileUploaderDropzone"]:hover { border-color: __ACCENT__; }
[data-testid="stFileUploaderDropzone"] span, [data-testid="stFileUploaderDropzone"] small { color: __MUTED__; }
[data-testid="stFileUploaderFile"], [data-testid="stFileUploaderFile"] div {
  background-color: __CARD_HOVER__ !important; color: __TEXT__ !important; border-radius: 12px; }
[data-testid="stFileUploaderFile"] small, [data-testid="stFileUploaderFile"] span { color: __MUTED__ !important; }
[data-testid="stFileUploaderFile"] svg { color: __TEXT__ !important; }
[data-testid="stFileUploader"] section + div button, [data-testid="stFileUploaderDeleteBtn"] button {
  background: transparent !important; color: __MUTED__ !important; border: none !important; }

/* ===== 9. TABS (inside Tools) ===== */
.stTabs [role="tablist"] { gap: 6px; border-bottom: 1px solid __BORDER__; }
.stTabs [role="tab"] { background: transparent !important; padding: 10px 6px; }
.stTabs [role="tab"] p { color: __MUTED__ !important; font-weight: 600; font-size: 14px; }
.stTabs [role="tab"][aria-selected="true"] p { color: __TEXT__ !important; }
.stTabs [data-baseweb="tab-highlight"] { background: __GRADIENT__ !important; height: 3px; border-radius: 3px; }
.stTabs [data-baseweb="tab-border"] { background: __BORDER__ !important; }

/* ===== 10. TABLES ===== */
[data-testid="stTable"] table { width: 100%; border-collapse: separate; border-spacing: 0;
  background: __CARD__; border: 1px solid __BORDER__; border-radius: 16px; overflow: hidden; }
[data-testid="stTable"] thead th { background: __CARD_HOVER__; color: __MUTED__ !important; font-size: 12px;
  text-transform: uppercase; letter-spacing: 0.04em; font-weight: 700; padding: 12px 14px;
  border: none !important; border-bottom: 1px solid __BORDER__ !important; }
[data-testid="stTable"] tbody th { color: __TEXT__ !important; font-weight: 700; }
[data-testid="stTable"] td, [data-testid="stTable"] tbody th { color: __TEXT__; font-size: 14px; padding: 11px 14px;
  border: none !important; border-bottom: 1px solid __BORDER__ !important; }
[data-testid="stTable"] tbody tr:last-child td, [data-testid="stTable"] tbody tr:last-child th {
  border-bottom: none !important; }
[data-testid="stTable"] tbody tr:hover td, [data-testid="stTable"] tbody tr:hover th { background: __CARD_HOVER__; }

/* ===== 11. CODE BOXES, ALERTS, EXPANDERS, FORMS, TOASTS, CHART IMAGES ===== */
[data-testid="stCode"] pre { background: __INPUT__ !important; border: 1px solid __BORDER__; border-radius: 14px; }
[data-testid="stCode"] code { background: transparent !important; font-family: 'JetBrains Mono', monospace !important; font-size: 13.5px;
  color: __TEXT__ !important; }
[data-testid="stAlertContainer"] { background: __CARD__ !important; border: 1px solid __BORDER__;
  border-left: 4px solid #b79ad8; border-radius: 14px; }
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) [data-testid="stAlertContainer"] { border-left-color: #f6a964; }
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) [data-testid="stAlertContainer"] { border-left-color: #ef6a8a; }
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) [data-testid="stAlertContainer"] { border-left-color: #5ab5c9; }
[data-testid="stAlertContainer"] p { color: __TEXT__ !important; }
[data-testid="stExpander"] details { background: __CARD__; border: 1px solid __BORDER__; border-radius: 14px; }
[data-testid="stExpander"] summary { background: transparent !important; }
[data-testid="stExpander"] summary p, [data-testid="stExpander"] summary span { color: __TEXT__ !important; }
[data-testid="stForm"] { background: __CARD__; border: 1px solid __BORDER__; border-radius: 20px;
  padding: 1.5rem 1.4rem; box-shadow: __SHADOW__; }
[data-testid="stToast"] { background: __CARD__ !important; border: 1px solid __BORDER__; border-radius: 14px; }
[data-testid="stToast"] p { color: __TEXT__ !important; }
[data-testid="stImage"] img, [data-testid="stImageContainer"] img { border-radius: 16px; border: 1px solid __BORDER__; }

/* ===== 12. TOP BAR, NAVIGATION AND SIDEBAR PIECES ===== */
.stApp button p { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.page-title { font-size: 24px; font-weight: 800; color: __TEXT__; letter-spacing: -0.02em; line-height: 1.25; }
.page-sub { color: __MUTED__; font-size: 14px; margin-top: 4px; max-width: 70ch; }
.section-title { font-size: 18px; font-weight: 700; color: __TEXT__; margin-top: 10px; }
.section-title span { font-size: 13px; font-weight: 500; color: __MUTED__; margin-left: 10px; }
.greeting { font-size: 28px; font-weight: 800; color: __TEXT__; letter-spacing: -0.02em; line-height: 1.2; }
.greeting span { background: __GRADIENT__; -webkit-background-clip: text; background-clip: text; color: transparent; }
.subtitle { color: __MUTED__; font-size: 14px; margin-top: 4px; }
.eyebrow { color: __MUTED__; font-size: 12px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
  margin: 18px 0 8px 0; }
.brand { display: flex; align-items: center; gap: 10px; font-size: 20px; font-weight: 800; color: __TEXT__;
  margin-bottom: 6px; }
.brand svg { width: 36px; height: 36px; flex-shrink: 0; filter: drop-shadow(0 4px 12px rgba(244, 163, 189, 0.35)); }
.user-chip { display: flex; align-items: center; gap: 10px; padding: 10px; border-radius: 14px;
  background: __CARD__; border: 1px solid __BORDER__; margin-bottom: 10px; }
.avatar { width: 36px; height: 36px; border-radius: 50%; background: __GRADIENT__; color: __ON_GRADIENT__;
  display: flex; align-items: center; justify-content: center; font-weight: 800; }
.user-name { font-weight: 700; color: __TEXT__; font-size: 14px; }
.user-role { color: __MUTED__; font-size: 12px; }

/* ===== 13. STAT CARDS, BANNER, SPOTLIGHT BUTTONS AND RING ===== */
.stat-card { background: __CARD__; border: 1px solid __BORDER__; border-radius: 20px; padding: 16px 20px; }
.stat-label { color: __MUTED__; font-size: 13px; font-weight: 600; }
.stat-value { color: __TEXT__; font-size: 28px; font-weight: 800; letter-spacing: -0.02em; margin-top: 2px; }
.stat-note { color: __MUTED__; font-size: 12px; margin-top: 2px; }
.banner { position: relative; overflow: hidden; height: 236px; border-radius: 28px; background: __BANNER__;
  box-shadow: __SHADOW__; }
.banner-text { position: relative; z-index: 2; padding: 26px 28px; max-width: 54%; }
.banner-pill { display: inline-block; background: #fdeeb8; color: #2a1636; font-size: 12px; font-weight: 700;
  padding: 5px 14px; border-radius: 999px; }
.banner-title { color: #ffffff; font-size: 34px; font-weight: 800; letter-spacing: -0.02em; line-height: 1.15;
  margin: 14px 0 8px 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.banner-sub { color: #ffe9f1; font-size: 14px; line-height: 1.5; }
.banner .helix { position: absolute; right: -96px; top: -92px; width: 420px; height: 420px; margin: 0; }
.banner .helix-body { transform: rotate(38deg) scale(1.05); }
[class*="st-key-spot_"] button { min-height: 68px; border-radius: 20px !important; justify-content: flex-start !important;
  padding: 10px 18px !important; }
[class*="st-key-spot_"] button > div { justify-content: flex-start !important; }
[class*="st-key-spot_"] [data-testid="stIconMaterial"] { color: __ACCENT__; font-size: 24px; }
.ring-panel { background: __CARD__; border: 1px solid __BORDER__; border-radius: 28px; padding: 24px 18px; text-align: center; }
.ring { position: relative; width: 196px; height: 196px; margin: 18px auto 34px auto; }
.ring-blob { position: absolute; inset: -13px; opacity: 0.42; border-radius: 38% 62% 60% 40% / 56% 40% 60% 44%;
  animation: turn 16s linear infinite; will-change: transform; }
.ring-blob-1 { background: #f4a3bd; }
.ring-blob-2 { background: #b79ad8; animation-duration: 23s; animation-direction: reverse; }
.ring-blob-3 { background: #ffc78f; animation-duration: 31s; }
.ring-data { position: absolute; inset: 0; border-radius: 50%; }
.ring-centre { position: absolute; inset: 17px; border-radius: 50%; background: __CARD__; display: flex;
  flex-direction: column; align-items: center; justify-content: center; }
.ring-value { color: __TEXT__; font-size: 29px; font-weight: 800; letter-spacing: -0.02em; }
.ring-label { color: __MUTED__; font-size: 12px; font-weight: 600; }
.base-row { display: flex; justify-content: space-around; }
.base-badge { width: 44px; height: 44px; margin: 0 auto 6px auto; border-radius: 50%; color: #2a1636; font-weight: 800; font-size: 17px;
  display: flex; align-items: center; justify-content: center; }
.base-percent { color: __TEXT__; font-size: 13px; font-weight: 700; }

/* ===== 14. SWIPEABLE CAROUSELS (scroll-snap: swipe on touch, scroll sideways on a trackpad) ===== */
.carousel { display: flex; gap: 14px; overflow-x: auto; scroll-snap-type: x proximity; scroll-behavior: smooth;
  padding: 6px 6px 22px 6px; margin: 0 -6px;
  scrollbar-width: thin; scrollbar-color: __BORDER_STRONG__ transparent; }
.seq-card { flex: 0 0 270px; scroll-snap-align: start; background: __CARD__; border: 1px solid __BORDER__;
  border-radius: 20px; padding: 18px; transition: transform 0.18s ease, background-color 0.18s ease, border-color 0.18s ease; }
.seq-card:hover { transform: translateY(-3px); border-color: __ACCENT__; }
.barcode { height: 34px; border-radius: 10px; margin-bottom: 14px; }
.seq-id { font-weight: 800; font-size: 16px; color: __TEXT__; }
.seq-desc { color: __MUTED__; font-size: 13px; margin: 4px 0 12px 0; height: 36px; overflow: hidden; }
.pill { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 700;
  background: __TAG__; color: __TEXT__; margin: 0 6px 6px 0; }
.pill-bad { background: rgba(239, 106, 138, 0.18); color: #ef6a8a; }
.comp-bar { display: flex; height: 8px; border-radius: 999px; overflow: hidden; margin-top: 8px; background: __BORDER__; }
.legend { color: __MUTED__; font-size: 12px; margin-top: 8px; }
.legend i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin: 0 4px 0 10px; }
.chart-slide { flex: 0 0 auto; max-width: 94%; scroll-snap-align: center; background: __CARD__; border: 1px solid __BORDER__;
  border-radius: 20px; padding: 14px; box-shadow: __SHADOW__; }
.chart-slide img { height: 430px; width: auto; max-width: 100%; object-fit: contain; border-radius: 12px; display: block; }
.chart-card { background: __CARD__; border: 1px solid __BORDER__; border-radius: 20px; padding: 14px; }
.chart-card img { width: 100%; border-radius: 12px; display: block; }
.chart-narrow { max-width: 680px; margin: 0 auto; }
.swipe-hint { color: __MUTED__; font-size: 13px; margin: 2px 0 8px 0; }

/* ===== 15. MOTIF HIGHLIGHT ===== */
.stApp .sequence-box { font-family: 'JetBrains Mono', monospace !important; font-size: 14px; line-height: 1.9; letter-spacing: 0.04em;
  word-break: break-all; background: __INPUT__; border: 1px solid __BORDER__; border-radius: 14px;
  padding: 14px 16px; color: __TEXT__; }
.motif-hit { background: __GRADIENT__; color: __ON_GRADIENT__; border-radius: 4px; font-weight: 700; }

/* ===== 16. HERO AND DNA HELIX =====
   A real 3D helix. Every row is one base pair: a rung that turns around the
   vertical axis, and two beads that follow its two ends. Only "transform" and
   "opacity" are animated, because the graphics card can do those by itself. */
.hero { text-align: center; padding-top: 14px; }
[data-testid="stPopover"] > div, [data-testid="stPopover"] > div > button { width: 100%; }
.hero-title { font-family: 'Instrument Serif', Georgia, serif !important; font-size: 64px; line-height: 1;
  color: __TEXT__; letter-spacing: -0.01em; }
.hero-title em { font-family: inherit; background: __GRADIENT__; -webkit-background-clip: text; background-clip: text; color: transparent; }
.hero-sub { color: __MUTED__; font-size: 16px; max-width: 440px; margin: 6px auto 0 auto; }
.helix { position: relative; height: 380px; display: flex; align-items: center; justify-content: center; perspective: 900px; }
.helix-body { transform: rotate(-24deg); transform-style: preserve-3d; }
.helix-glow { position: absolute; width: 330px; height: 330px; border-radius: 50%;
  background: radial-gradient(circle, rgba(244,163,189,0.34), rgba(183,154,216,0.17) 45%, transparent 70%);
  animation: breathe 6s ease-in-out infinite; }
.base-pair { position: relative; width: 172px; height: 14px; transform-style: preserve-3d; }
.rung { position: absolute; left: 6px; right: 6px; top: 5px; height: 4px; border-radius: 4px; opacity: 0.85;
  animation: rung-turn 7s linear infinite; }
.bead { position: absolute; left: 50%; top: -1px; width: 15px; height: 15px; margin-left: -7.5px; border-radius: 50%;
  animation: bead-turn 7s linear infinite; }
.bead-a { background: radial-gradient(circle at 32% 28%, #ffe6ee, #f4a3bd 45%, #c25f86); }
.bead-b { background: radial-gradient(circle at 32% 28%, #efe4fb, #b79ad8 45%, #6f4da0); }
/* Letters floating slowly behind the page */
.dna-air { position: fixed; inset: 0; overflow: hidden; pointer-events: none; z-index: -1; }
.dna-air i { position: absolute; bottom: -60px; font-style: normal; font-weight: 800; opacity: 0;
  animation: float-up 22s linear infinite; }
/* Ribbon of codons and their amino acids, sliding sideways without end */
.ribbon { overflow: hidden; margin-top: 18px; -webkit-mask-image: linear-gradient(90deg, transparent, #000 12%, #000 88%, transparent);
  mask-image: linear-gradient(90deg, transparent, #000 12%, #000 88%, transparent); }
.ribbon-track { display: flex; width: max-content; animation: slide 48s linear infinite; }
.codon { display: flex; align-items: center; gap: 8px; margin-right: 10px; padding: 6px 12px; border-radius: 999px;
  background: __CARD__; border: 1px solid __BORDER__; font-size: 13px; color: __MUTED__; }
.codon b { font-family: 'JetBrains Mono', monospace; letter-spacing: 0.08em; }
.feature-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-top: 10px; }

/* ===== 17. ANIMATIONS (CSS only) ===== */
__HELIX_KEYFRAMES__
@keyframes rung-turn { from { transform: rotateY(0deg); } to { transform: rotateY(360deg); } }
@keyframes turn { to { transform: rotate(360deg); } }
@keyframes breathe { 50% { transform: scale(1.12); opacity: 0.75; } }
@keyframes slide { to { transform: translateX(-50%); } }
@keyframes float-up { 0% { transform: translateY(0) rotate(0deg); opacity: 0; } 12% { opacity: 0.2; } 85% { opacity: 0.14; }
  100% { transform: translateY(-112vh) rotate(160deg); opacity: 0; } }
__PAGE_ANIMATIONS__
/* People who switched animations off in Windows / macOS get a still picture */
@media (prefers-reduced-motion: reduce) { .stApp *, .stApp *::before { animation: none !important; transition: none !important; }
  .bead-a { transform: translateX(-80px); } .bead-b { transform: translateX(80px); } }
@media (max-width: 768px) { .chart-slide img { height: auto; } .banner-text { max-width: 78%; } .hero-title { font-size: 44px; }
  .hero .helix { height: 230px; } .hero .helix-body { transform: rotate(-24deg) scale(0.62); } .hero-sub { font-size: 14px; }
  .banner .helix { right: -190px; opacity: 0.6; } }
</style>
"""

# Extra CSS used only on the login page: no sidebar there
LOGIN_PAGE_CSS = """
<style>
[data-testid="stSidebar"], [data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] { display: none !important; }
</style>
"""


def helix_keyframes():
    """Write the CSS animation of one helix bead: a full circle in 24 small steps.

    A point on a circle is x = cos(angle), depth = sin(angle).
    """
    radius = 80
    steps = 24
    lines = ["@keyframes bead-turn {"]
    for step in range(steps + 1):
        angle = 2 * math.pi * step / steps
        x = round(-radius * math.cos(angle), 1)
        depth = round(radius * math.sin(angle), 1)
        opacity = round(0.72 + 0.28 * math.sin(angle), 2)          # beads at the back look fainter
        lines.append(str(round(100 * step / steps, 2)) + "% { transform: translate3d(" + str(x) + "px, 0, "
                     + str(depth) + "px); opacity: " + str(opacity) + "; }")
    lines.append("}")
    return "\n".join(lines)


def page_animations(page_count=8):
    """A short fade when a page opens. Each page has its own animation NAME,
    because a browser only restarts an animation when its name changes."""
    lines = []
    for number in range(page_count):
        name = "page-in-" + str(number)
        lines.append("@keyframes " + name + " { from { opacity: 0; transform: translateY(10px); } }")
        lines.append(".st-key-page_" + str(number) + " { animation: " + name + " 0.32s ease-out; }")
    return "\n".join(lines)


def build_css(palette):
    """Fill the CSS template with the colours of the chosen mode."""
    css = CSS_TEMPLATE
    css = css.replace("__HELIX_KEYFRAMES__", helix_keyframes())
    css = css.replace("__PAGE_ANIMATIONS__", page_animations())
    css = css.replace("__BANNER__", BANNER_GRADIENT)
    css = css.replace("__BACKGROUND__", palette["background"])
    css = css.replace("__GRADIENT__", MIAMI_GRADIENT)
    css = css.replace("__SIDEBAR__", palette["sidebar"])
    css = css.replace("__CARD_HOVER__", palette["card_hover"])
    css = css.replace("__CARD__", palette["card"])
    css = css.replace("__INPUT__", palette["input"])
    css = css.replace("__BORDER_STRONG__", palette["border_strong"])
    css = css.replace("__BORDER__", palette["border"])
    css = css.replace("__TEXT__", palette["text"])
    css = css.replace("__MUTED__", palette["muted"])
    css = css.replace("__ACCENT__", palette["accent"])
    css = css.replace("__RING__", palette["ring"])
    css = css.replace("__TAG__", palette["tag"])
    css = css.replace("__ON_GRADIENT__", palette["on_gradient"])
    css = css.replace("__SHADOW__", palette["shadow"])
    return css


# ---------------------------------------------------------------
# 3. MATPLOTLIB STYLE (used by every chart in charts.py)
# ---------------------------------------------------------------
def style_axes(figure, axes, palette, title, x_label, y_label):
    """Give a chart a clean look: card background, soft grid, no box around it."""
    figure.patch.set_facecolor(palette["chart_bg"])
    axes.set_facecolor(palette["chart_bg"])
    axes.set_title(title, color=palette["chart_text"], fontsize=13, fontweight="bold", loc="left", pad=12)
    axes.set_xlabel(x_label, color=palette["chart_muted"])
    axes.set_ylabel(y_label, color=palette["chart_muted"])
    axes.tick_params(colors=palette["chart_muted"], length=0)
    axes.spines["top"].set_visible(False)
    axes.spines["right"].set_visible(False)
    axes.spines["left"].set_color(palette["chart_grid"])
    axes.spines["bottom"].set_color(palette["chart_grid"])
    axes.grid(axis="y", color=palette["chart_grid"], linewidth=0.8)
    axes.set_axisbelow(True)                       # grid lines go behind the bars
    handles, labels = axes.get_legend_handles_labels()
    if len(labels) > 0:
        legend = axes.legend(frameon=False, fontsize=9)
        for text in legend.get_texts():
            text.set_color(palette["chart_text"])
    figure.tight_layout()
