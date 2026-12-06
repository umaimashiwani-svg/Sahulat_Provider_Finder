"""
Sahulat Provider Finder
=======================

Streamlit entry point. Running `streamlit run app.py` opens this screen
in your web browser.

WHAT THIS SCREEN DOES
---------------------
- Premium marketplace UI (hero, search panel, provider cards, service
  cards, verified badges, PKR price ranges) using the Sahulat palette.
- Search is connected to the REAL data via `data_loader.py` (safe CSV
  loading + service join) and `matching.py` (service + area filtering).
- `app.py` only ORCHESTRATES; no provider data is created here.

HONESTY / DATA RULES
--------------------
- NO fake provider information, ratings, prices, availability, reviews,
  verification details, testimonials, or booking results are created.
- Every provider card is rendered from a real matching CSV row.
- Verified badges reflect only the real `verified` column.
- PKR prices come only from services.csv (min/max price per service).
- Areas are the real semicolon-separated `areas_served` values.
- Missing values are simply not shown; nothing is filled in.
- Booking and availability matching are NOT implemented here.
"""

import html

import streamlit as st

from data_loader import load_providers, load_services, merge_service_details
from matching import find_providers

# ----------------------------------------------------------------------
# DESIGN TOKENS  (Sahulat palette)
# ----------------------------------------------------------------------
PURPLE = "#6C4CF1"    # Royal Purple
CORAL = "#FF6B6B"     # Coral
TURQUOISE = "#20C9B0" # Turquoise
YELLOW = "#FFC857"    # Sunny Yellow
LAVENDER = "#F2EEFF"  # Soft Lavender
WHITE = "#FFFFFF"     # White
INK = "#1F1B2E"       # near-black for readable text
MUTED = "#5B5670"     # accessible muted text

ACCENTS = [PURPLE, CORAL, TURQUOISE, YELLOW]

# Icons are purely decorative (no data meaning). Emoji need no internet.
SERVICE_ICONS = {
    "ac repair": "\u2744\ufe0f",
    "electrician": "\u26a1",
    "plumber": "\U0001f6bf",
    "deep cleaning": "\U0001f9fc",
    "carpenter": "\U0001fa9a",
    "pest control": "\U0001f41e",
    "gp consultation": "\U0001fa7a",
    "lab test at home": "\U0001f9ea",
    "physiotherapy session": "\U0001f486",
    "dental check-up": "\U0001f9b7",
    "electricity bill": "\U0001f4a1",
    "mobile top-up": "\U0001f4f1",
    "internet bill": "\U0001f310",
    "gas bill": "\U0001f525",
    "home tutor (math)": "\U0001f4d0",
    "quran tutor": "\U0001f4d6",
    "coding class": "\U0001f4bb",
}
CATEGORY_ICONS = {
    "home services": "\U0001f6e0\ufe0f",
    "health": "\U0001fa7a",
    "bills & top-ups": "\U0001f9fe",
    "education": "\U0001f393",
}
DEFAULT_ICON = "\u2728"

# ----------------------------------------------------------------------
# CUSTOM CSS  (single injected block -> consistent design everywhere)
# Contrast notes (WCAG AA targets):
#   white on Royal Purple ~5.3:1 ; ink on Coral/Turquoise/Yellow >4.5:1
#   Coral/yellow/turquoise chips use dark ink text, never white.
# ----------------------------------------------------------------------
CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

:root{
  --sp-purple:#6C4CF1; --sp-coral:#FF6B6B; --sp-turquoise:#20C9B0;
  --sp-yellow:#FFC857; --sp-lavender:#F2EEFF; --sp-white:#FFFFFF;
  --sp-ink:#1F1B2E; --sp-muted:#5B5670;
  --sp-radius:18px; --sp-radius-lg:28px;
  --sp-shadow:0 10px 30px rgba(31,27,46,.10);
  --sp-shadow-hover:0 18px 44px rgba(31,27,46,.18);
  --sp-font:'Inter', system-ui, -apple-system, BlinkMacSystemFont,
            'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  --sp-display:'Plus Jakarta Sans', var(--sp-font);
}

/* Base */
html, body, .stApp, [data-testid="stApp"]{
  font-family:var(--sp-font); color:var(--sp-ink);
}
.stApp, [data-testid="stApp"]{
  background:
    radial-gradient(1200px 500px at 10% -5%, rgba(108,76,241,.10), transparent 60%),
    radial-gradient(900px 420px at 100% 0%, rgba(255,107,107,.08), transparent 55%),
    linear-gradient(180deg, #F8F4FF 0%, #F2EEFF 45%, #FFFFFF 100%);
}
[data-testid="stHeader"]{ background:transparent; border:none; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"]{
  visibility:hidden; height:0;
}
.block-container, [data-testid="stMainBlockContainer"], .main .block-container{
  max-width:1180px; padding-top:1.5rem; padding-bottom:3rem;
}
h1,h2,h3,h4{ font-family:var(--sp-display); color:var(--sp-ink); letter-spacing:-.01em; }

/* Accessibility: visible keyboard focus + reduced motion */
:focus-visible{ outline:3px solid var(--sp-yellow); outline-offset:3px; border-radius:8px; }
a:focus-visible, button:focus-visible, input:focus-visible,
[role="button"]:focus-visible, [data-testid="stTextInput"] input:focus-visible{
  outline:3px solid var(--sp-yellow); outline-offset:2px;
}
@media (prefers-reduced-motion: reduce){
  *, *::before, *::after{
    animation-duration:.001ms !important; animation-iteration-count:1 !important;
    transition-duration:.001ms !important; scroll-behavior:auto !important;
  }
}

/* ---------- Hero ---------- */
.sp-hero{
  position:relative; overflow:hidden; border-radius:32px;
  padding:60px 52px 52px; margin:6px 0 30px; color:#fff;
  background:
    radial-gradient(700px 320px at 88% 8%, rgba(255,200,87,.38), transparent 60%),
    radial-gradient(600px 300px at 8% 92%, rgba(32,201,176,.28), transparent 60%),
    linear-gradient(120deg, #4B2ED8 0%, #6C4CF1 42%, #8B5CF6 68%, #FF6B6B 115%);
  box-shadow:0 28px 70px rgba(76,46,214,.35);
  border:1px solid rgba(255,255,255,.14);
}
/* subtle dark overlay -> guarantees white-text contrast */
.sp-hero::before{
  content:""; position:absolute; inset:0;
  background:linear-gradient(180deg, rgba(24,18,48,.10), rgba(24,18,48,.32));
  pointer-events:none;
}
.sp-hero::after{
  content:""; position:absolute; right:-110px; bottom:-130px; width:340px; height:340px;
  border-radius:50%; border:52px solid rgba(255,255,255,.08); pointer-events:none;
}
.sp-hero-inner{ position:relative; z-index:1; max-width:820px; }
.sp-eyebrow{
  display:inline-flex; align-items:center; gap:8px; padding:7px 15px; border-radius:999px;
  background:rgba(255,255,255,.16); color:#fff; font-weight:600;
  font-size:.82rem; letter-spacing:.05em; text-transform:uppercase; margin-bottom:18px;
  border:1px solid rgba(255,255,255,.28); backdrop-filter:blur(6px);
}
.sp-hero-title{
  font-family:var(--sp-display);
  font-size:clamp(2.1rem, 5.2vw, 3.6rem); line-height:1.06; font-weight:800;
  margin:0 0 16px; color:#fff; text-shadow:0 2px 22px rgba(28,24,48,.35);
}
.sp-hero-title .sp-accent{ color:var(--sp-yellow); }
.sp-hero-sub{
  font-size:clamp(1rem,2.2vw,1.18rem); line-height:1.6; color:#fff; opacity:.97;
  margin:0 0 26px; max-width:640px;
}
.sp-hero-actions{ display:flex; flex-wrap:wrap; gap:14px; margin-bottom:22px; }
.sp-btn{
  display:inline-flex; align-items:center; justify-content:center; gap:9px;
  padding:13px 24px; border-radius:14px; font-weight:700; font-size:1rem;
  text-decoration:none !important; cursor:pointer; border:2px solid transparent;
  transition:transform .18s ease, box-shadow .18s ease, background .18s ease, color .18s ease;
}
.sp-btn-primary{ background:var(--sp-coral); color:var(--sp-ink) !important; border-color:var(--sp-coral); }
.sp-btn-primary:hover{ background:#E85555; border-color:#E85555; color:var(--sp-ink) !important; transform:translateY(-2px); box-shadow:0 16px 34px rgba(232,85,85,.35); }
.sp-btn-secondary{ background:#fff; color:var(--sp-purple) !important; border-color:#fff; }
.sp-btn-secondary:hover{ background:var(--sp-lavender); color:var(--sp-purple) !important; transform:translateY(-2px); box-shadow:0 16px 34px rgba(0,0,0,.16); }
.sp-hero-note{ font-size:.9rem; color:#fff; opacity:.92; margin:0; }

/* Hero stat pills (real counts only) */
.sp-hero-stats{ display:flex; flex-wrap:wrap; gap:12px; margin-top:26px; }
.sp-stat{
  min-width:116px; padding:12px 16px; border-radius:16px;
  background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.24);
  backdrop-filter:blur(8px);
}
.sp-stat strong{ display:block; font-family:var(--sp-display); font-size:1.35rem; line-height:1.1; color:#fff; }
.sp-stat span{ font-size:.78rem; letter-spacing:.04em; text-transform:uppercase; color:rgba(255,255,255,.88); }

/* ---------- Buttons: solid royal purple + white text ----------
   Streamlit renders a wrapper [data-testid="stFormSubmitButton"] around a
   button [data-testid="stBaseButton-primary"]. We style both so the rule
   cannot be missed, plus explicit hover / focus / active contrast states. */
.stForm button,
[data-testid="stFormSubmitButton"] button,
[data-testid="stFormSubmitButton"] [data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primary"],
[data-testid="stDownloadButton"] button{
  background:#6C4CF1 !important; color:#FFFFFF !important;
  border:1px solid #5A3CD6 !important;
  border-radius:14px !important; font-weight:700 !important;
  padding:.7rem 1.4rem !important;
  box-shadow:0 10px 24px rgba(108,76,241,.28) !important;
  transition:transform .18s ease, box-shadow .18s ease, background .18s ease !important;
}
.stForm button:hover,
[data-testid="stFormSubmitButton"] button:hover,
[data-testid="stFormSubmitButton"] [data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stDownloadButton"] button:hover{
  background:#5A3CD6 !important; color:#FFFFFF !important; border-color:#4729B8 !important;
  transform:translateY(-2px); box-shadow:0 16px 34px rgba(108,76,241,.36) !important;
}
.stForm button:focus, .stForm button:focus-visible,
[data-testid="stFormSubmitButton"] button:focus,
[data-testid="stFormSubmitButton"] button:focus-visible,
[data-testid="stBaseButton-primary"]:focus,
[data-testid="stBaseButton-primary"]:focus-visible,
[data-testid="stDownloadButton"] button:focus-visible{
  background:#5A3CD6 !important; color:#FFFFFF !important;
  outline:3px solid #FFC857 !important; outline-offset:3px !important;
}
.stForm button:active,
[data-testid="stFormSubmitButton"] button:active,
[data-testid="stBaseButton-primary"]:active,
[data-testid="stDownloadButton"] button:active{
  background:#4729B8 !important; color:#FFFFFF !important; transform:translateY(0) !important;
}

/* ---------- Search panel ---------- */
[data-testid="stForm"], .stForm{
  background:#fff !important; border-radius:26px !important;
  padding:30px 30px 26px !important; box-shadow:0 18px 50px rgba(31,27,46,.10) !important;
  border:1px solid rgba(108,76,241,.12) !important; margin-bottom:34px;
  position:relative; overflow:hidden;
}
[data-testid="stForm"]::before, .stForm::before{
  content:""; position:absolute; left:0; right:0; top:0; height:5px;
  background:linear-gradient(90deg, #6C4CF1 0%, #20C9B0 35%, #FFC857 68%, #FF6B6B 100%);
}
.sp-section-title{
  font-family:var(--sp-display); font-size:1.5rem; font-weight:800;
  margin:0 0 4px; color:var(--sp-ink); display:flex; align-items:center; gap:10px;
}
.sp-section-sub{ color:var(--sp-muted); margin:0 0 18px; font-size:.98rem; }
.sp-title-icon{
  display:inline-flex; align-items:center; justify-content:center;
  width:38px; height:38px; border-radius:12px; font-size:1.1rem;
  background:var(--sp-lavender); border:1px solid rgba(108,76,241,.16);
}

/* Inputs */
[data-testid="stTextInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input,
[data-testid="stNumberInput"] input{
  border-radius:13px !important; border:1.5px solid rgba(108,76,241,.22) !important;
  padding:.7rem .9rem !important; background:#FDFCFF !important;
}
[data-testid="stTextInput"] input:hover,
[data-testid="stDateInput"] input:hover,
[data-testid="stTimeInput"] input:hover{ border-color:rgba(108,76,241,.45) !important; }
[data-testid="stTextInput"] input:focus,
[data-testid="stDateInput"] input:focus,
[data-testid="stTimeInput"] input:focus{
  border-color:var(--sp-purple) !important; box-shadow:0 0 0 4px rgba(108,76,241,.14) !important;
}
[data-testid="stWidgetLabel"] p, label{ color:var(--sp-ink) !important; font-weight:600 !important; }

/* ---------- Service cards (real services.csv) ---------- */
.sp-grid{
  display:grid; grid-template-columns:repeat(auto-fill, minmax(235px, 1fr));
  gap:18px; margin:10px 0 22px;
}
.sp-service{
  position:relative; display:flex; gap:14px; align-items:flex-start;
  background:#fff; border-radius:18px; padding:18px;
  border:1px solid rgba(108,76,241,.10);
  box-shadow:0 8px 24px rgba(31,27,46,.07);
  transition:transform .2s ease, box-shadow .2s ease, border-color .2s ease;
  overflow:hidden;
}
.sp-service::after{
  content:""; position:absolute; right:-26px; top:-26px; width:72px; height:72px; border-radius:50%;
  background:var(--accent, var(--sp-purple)); opacity:.10;
}
.sp-service-icon{
  width:48px; height:48px; flex:0 0 48px; border-radius:14px;
  display:flex; align-items:center; justify-content:center; font-size:1.35rem;
  background:var(--sp-lavender); border:1px solid rgba(108,76,241,.14);
}
.sp-service-body{ min-width:0; }
.sp-service-title{ font-family:var(--sp-display); font-size:1rem; font-weight:700; margin:1px 0 3px; color:var(--sp-ink); }
.sp-service-cat{ font-size:.78rem; color:var(--sp-muted); margin:0 0 8px; }
.sp-service-price{ font-size:.86rem; font-weight:700; color:var(--sp-ink); margin:0 0 8px; }
.sp-service-price span{ color:var(--sp-muted); font-weight:600; font-size:.75rem; }
.sp-count{
  display:inline-block; font-size:.72rem; font-weight:700; padding:4px 10px; border-radius:999px;
  background:var(--sp-lavender); color:var(--sp-purple);
  border:1px solid rgba(108,76,241,.16);
}
@media (hover:hover){
  .sp-service:hover{ transform:translateY(-4px); box-shadow:0 16px 36px rgba(31,27,46,.14); border-color:rgba(108,76,241,.22); }
}

/* ---------- Provider cards (real matching rows) ---------- */
.sp-provider-grid{
  display:grid; grid-template-columns:repeat(auto-fill, minmax(320px, 1fr));
  gap:20px; margin:14px 0 24px;
}
.sp-provider{
  position:relative; background:#fff; border-radius:20px; padding:22px;
  border:1px solid rgba(108,76,241,.10);
  box-shadow:0 10px 30px rgba(31,27,46,.08);
  transition:transform .2s ease, box-shadow .2s ease, border-color .2s ease;
  display:flex; flex-direction:column; gap:14px; overflow:hidden;
}
.sp-provider::before{
  content:""; position:absolute; left:0; top:0; bottom:0; width:5px;
  background:var(--accent, var(--sp-purple));
}
.sp-provider-top{ display:flex; align-items:flex-start; gap:12px; }
.sp-avatar{
  width:48px; height:48px; flex:0 0 48px; border-radius:14px;
  display:flex; align-items:center; justify-content:center;
  font-family:var(--sp-display); font-weight:800; font-size:1rem; color:var(--sp-ink);
  background:var(--sp-lavender); border:2px solid var(--accent, var(--sp-purple));
}
.sp-provider-head{ min-width:0; flex:1; }
.sp-provider-name{ font-family:var(--sp-display); font-size:1.05rem; font-weight:800; margin:0 0 3px; color:var(--sp-ink); }
.sp-provider-service{ font-size:.84rem; color:var(--sp-muted); margin:0; }
.sp-badge{
  display:inline-flex; align-items:center; gap:4px; white-space:nowrap;
  font-size:.7rem; font-weight:800; letter-spacing:.02em;
  padding:5px 10px; border-radius:999px; border:1px solid transparent;
}
.sp-badge-verified{ background:#E5FBF6; color:#0A7A68; border-color:rgba(32,201,176,.35); }
.sp-badge-neutral{ background:#F4F2F8; color:var(--sp-muted); border-color:rgba(91,86,112,.18); }
.sp-meta{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
.sp-meta-item{
  font-size:.78rem; font-weight:600; color:var(--sp-ink);
  background:#FAF8FF; border:1px solid rgba(108,76,241,.14);
  padding:5px 9px; border-radius:9px;
}
.sp-meta-id{ font-family:ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; color:var(--sp-muted); }
.sp-price{
  display:flex; align-items:center; justify-content:space-between; gap:10px;
  background:linear-gradient(135deg, rgba(108,76,241,.07), rgba(32,201,176,.07));
  border:1px solid rgba(108,76,241,.12); border-radius:12px; padding:10px 12px;
}
.sp-price-label{ font-size:.74rem; letter-spacing:.03em; text-transform:uppercase; color:var(--sp-muted); font-weight:700; }
.sp-price-value{ font-family:var(--sp-display); font-size:.95rem; font-weight:800; color:var(--sp-purple); }
.sp-areas{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; }
.sp-areas-label{ font-size:.74rem; font-weight:700; color:var(--sp-muted); text-transform:uppercase; letter-spacing:.03em; margin-right:2px; }
.sp-chip{
  font-size:.74rem; font-weight:600; color:var(--sp-ink);
  background:var(--sp-lavender); border:1px solid rgba(108,76,241,.16);
  padding:4px 9px; border-radius:999px;
}
.sp-chip-more{ background:#fff; color:var(--sp-muted); border-style:dashed; }
@media (hover:hover){
  .sp-provider:hover{ transform:translateY(-4px); box-shadow:0 20px 46px rgba(31,27,46,.16); border-color:rgba(108,76,241,.22); }
}

/* ---------- Notes / alerts ---------- */
.sp-results-head{ display:flex; flex-wrap:wrap; align-items:baseline; gap:10px; margin-bottom:4px; }
.sp-results-count{ color:var(--sp-muted); font-size:.92rem; margin:0 0 6px; }
.sp-results-count strong{ color:var(--sp-ink); }
.sp-alert{
  border-radius:16px; padding:18px 20px; margin:10px 0 24px;
  border:1px solid rgba(255,107,107,.25); background:#fff; color:var(--sp-ink);
  box-shadow:var(--sp-shadow); border-left:5px solid var(--sp-coral);
}
.sp-empty{
  border-radius:16px; padding:18px 20px; margin:10px 0 24px;
  background:#fff; color:var(--sp-ink); border-left:5px solid var(--sp-turquoise);
  box-shadow:var(--sp-shadow);
}
.sp-note{
  background:#fff; border-left:5px solid var(--sp-purple); border-radius:14px;
  padding:16px 18px; color:var(--sp-ink); box-shadow:var(--sp-shadow); margin:8px 0 24px; font-size:.92rem;
}
.sp-note code{ background:var(--sp-lavender); padding:2px 6px; border-radius:6px; }

/* Dataframe */
[data-testid="stDataFrame"], .stDataFrame{
  border-radius:16px !important; overflow:hidden !important;
  box-shadow:var(--sp-shadow) !important; border:1px solid rgba(108,76,241,.12) !important;
}
[data-testid="stExpander"]{
  border:1px solid rgba(108,76,241,.14) !important; border-radius:14px !important;
  background:#fff !important; box-shadow:0 6px 18px rgba(31,27,46,.06) !important;
}

/* ---------- Responsive ---------- */
@media (max-width: 900px){
  .sp-provider-grid{ grid-template-columns:repeat(2, 1fr); }
  .sp-grid{ grid-template-columns:repeat(2, 1fr); }
}
@media (max-width: 640px){
  .sp-hero{ padding:42px 24px 38px; border-radius:22px; }
  .sp-hero-actions{ flex-direction:column; }
  .sp-btn{ width:100%; }
  .block-container, [data-testid="stMainBlockContainer"], .main .block-container{
    padding-left:1rem !important; padding-right:1rem !important;
  }
  [data-testid="stForm"], .stForm{ padding:22px !important; border-radius:20px !important; }
  .sp-provider-grid{ grid-template-columns:1fr; }
  .sp-grid{ grid-template-columns:1fr; }
  .sp-stat{ flex:1 1 40%; }
}
"""


# ----------------------------------------------------------------------
# SMALL FORMATTING HELPERS (visual only; never invent values)
# ----------------------------------------------------------------------
def _is_present(value) -> bool:
    """True only if a real value exists (not None/NaN/blank)."""
    if value is None:
        return False
    try:
        if value != value:  # NaN check
            return False
    except Exception:
        pass
    return str(value).strip().lower() not in ("", "nan", "none", "<na>")


def _fmt_pkr(value):
    """'PKR 2,500' for a real number, else None. Never guesses."""
    if not _is_present(value):
        return None
    try:
        return f"PKR {int(round(float(value))):,}"
    except (TypeError, ValueError):
        return None


def _price_range(min_value, max_value):
    lo, hi = _fmt_pkr(min_value), _fmt_pkr(max_value)
    if lo and hi:
        return f"{lo} \u2013 {hi}"
    return lo or hi


def _initials(name: str) -> str:
    words = [w for w in str(name).split() if w]
    if not words:
        return "?"
    return "".join(w[0].upper() for w in words[:2])


def _service_icon(service_name, category) -> str:
    key = str(service_name or "").strip().lower()
    if key in SERVICE_ICONS:
        return SERVICE_ICONS[key]
    cat = str(category or "").strip().lower()
    return CATEGORY_ICONS.get(cat, DEFAULT_ICON)


def _is_verified(value) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("true", "1", "yes", "verified")


def _area_chips(areas_served, limit: int = 4) -> str:
    tokens = [t.strip() for t in str(areas_served or "").split(";") if t.strip()]
    tokens = tokens[:limit] + ([] if len(tokens) <= limit else ["+" + str(len(tokens) - limit) + " more"])
    chips = []
    for i, token in enumerate(tokens):
        cls = "sp-chip sp-chip-more" if token.startswith("+") else "sp-chip"
        chips.append(f'<span class="{cls}">{html.escape(token)}</span>')
    return "".join(chips)


def filtered_results_to_csv(matches) -> bytes:
    """Turn the ALREADY FILTERED real rows into CSV bytes for download.

    No new rows are added and no values are filled in: this only writes
    what is in the DataFrame returned by matching.py.
    """
    if matches is None:
        return b""
    return matches.to_csv(index=False).encode("utf-8")


# ----------------------------------------------------------------------
# RENDER HELPERS
# ----------------------------------------------------------------------
def inject_css() -> None:
    """Inject the custom stylesheet once. Called right after set_page_config."""
    st.markdown(f"<style>{CUSTOM_CSS}</style>", unsafe_allow_html=True)


def render_hero(stats: dict = None) -> None:
    """Premium gradient hero with branding, real-count stats and CTAs."""
    stats = stats or {}
    pills = ""
    for key, label in (
        ("providers", "providers"),
        ("services", "services"),
        ("areas", "areas"),
        ("categories", "categories"),
    ):
        value = stats.get(key)
        if value is not None:
            pills += (
                f'<div class="sp-stat"><strong>{int(value)}</strong>'
                f'<span>{html.escape(label)}</span></div>'
            )
    stats_html = f'<div class="sp-hero-stats">{pills}</div>' if pills else ""
    st.markdown(
        f"""
        <section class="sp-hero" aria-label="Sahulat Provider Finder">
          <div class="sp-hero-inner">
            <span class="sp-eyebrow">\U0001f1f5\U0001f1f0 Sahulat &middot; provider marketplace</span>
            <h1 class="sp-hero-title">Find the right help,<br/>right <span class="sp-accent">where you live.</span></h1>
            <p class="sp-hero-sub">
              Real service providers for your home, health, bills and learning
              needs. Search by service and area, compare real ratings and PKR
              price ranges, and pick the provider that fits.
            </p>
            <div class="sp-hero-actions">
              <a class="sp-btn sp-btn-primary" href="#provider-search">\U0001f50d Find a provider</a>
              <a class="sp-btn sp-btn-secondary" href="#service-categories">\U0001f9f0 Browse services</a>
            </div>
            <p class="sp-hero-note">
              Verified badges, ratings and prices come only from the Sahulat
              dataset. Nothing is made up.
            </p>
            {stats_html}
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_search(service_options=None, area_options=None,
                  rating_bounds=None, experience_bounds=None) -> dict:
    """Search panel: real dropdowns + optional typed input + real filters.

    The dropdown choices come ONLY from services.csv and providers.csv.
    "Type my own..." keeps the original free-text behaviour. Date and Time
    are kept because they already existed; they do NOT affect matching.
    """
    service_options = list(service_options or [])
    area_options = list(area_options or [])
    service_placeholder = "e.g. " + ", ".join(service_options[:3]) if service_options else "e.g. Plumber, AC Repair"
    area_placeholder = "e.g. " + ", ".join(area_options[:3]) if area_options else "e.g. Clifton, DHA"

    st.markdown('<div id="provider-search"></div>', unsafe_allow_html=True)
    with st.form("provider_search", clear_on_submit=False):
        st.markdown(
            """
            <h2 class="sp-section-title"><span class="sp-title-icon">\U0001f50e</span> Find a provider near you</h2>
            <p class="sp-section-sub">
              Pick a real service and area from the Sahulat data, choose a date
              and time if you like, then press Search Provider.
            </p>
            """,
            unsafe_allow_html=True,
        )
        col1, col2 = st.columns(2)
        with col1:
            service_choice = st.selectbox(
                "Service",
                ["Select a service"] + service_options + ["Type my own service"],
                index=0,
            )
            if service_choice == "Type my own service":
                service = st.text_input("Service name", placeholder=service_placeholder)
            else:
                service = "" if service_choice == "Select a service" else service_choice
        with col2:
            area_choice = st.selectbox(
                "Your area",
                ["Select an area"] + area_options + ["Type my own area"],
                index=0,
            )
            if area_choice == "Type my own area":
                area = st.text_input("Area name", placeholder=area_placeholder)
            else:
                area = "" if area_choice == "Select an area" else area_choice

        min_rating = None
        min_experience = None
        if rating_bounds is not None and experience_bounds is not None:
            rlo, rhi = float(rating_bounds[0]), float(rating_bounds[1])
            if rhi <= rlo:
                rhi = rlo + 0.1
            elo, ehi = int(experience_bounds[0]), int(experience_bounds[1])
            if ehi <= elo:
                ehi = elo + 1
            col5, col6 = st.columns(2)
            with col5:
                min_rating = st.slider(
                    "Minimum rating", min_value=rlo, max_value=rhi,
                    value=rlo, step=0.1, help="Only providers with at least this rating.",
                )
            with col6:
                min_experience = st.slider(
                    "Minimum experience (years)", min_value=elo, max_value=ehi,
                    value=elo, step=1, help="Only providers with at least this many years.",
                )

        col3, col4 = st.columns(2)
        with col3:
            chosen_date = st.date_input("Date", value=None)
        with col4:
            chosen_time = st.time_input("Time slot", value=None)

        submitted = st.form_submit_button("Search Provider", type="primary", width="stretch")

    return {
        "submitted": bool(submitted),
        "service": service,
        "area": area,
        "date": chosen_date,   # kept for later steps; unused in matching
        "time": chosen_time,   # kept for later steps; unused in matching
        "min_rating": min_rating,
        "min_experience": min_experience,
    }


def build_service_categories(services_df, providers_df):
    """Real service cards from services.csv (+ real provider counts).

    No service is invented: every card is a row of services.csv. Counts come
    from providers.csv by service_id; missing data is omitted, not guessed.
    """
    categories = []
    if services_df is None:
        return categories
    counts = None
    if providers_df is not None and "service_id" in providers_df.columns:
        try:
            counts = providers_df["service_id"].astype(str).str.strip().value_counts()
        except Exception:
            counts = None

    for _, row in services_df.iterrows():
        service_id = str(row.get("service_id", "")).strip()
        name = row.get("service_name")
        category = row.get("category")
        price = _price_range(row.get("min_price_pkr"), row.get("max_price_pkr"))
        count = int(counts.get(service_id, 0)) if counts is not None else None
        if count is None:
            badge = None
        elif count == 1:
            badge = "1 provider"
        else:
            badge = f"{count} providers"
        categories.append({
            "icon": _service_icon(name, category),
            "label": name,
            "subtitle": category,
            "price": price,
            "badge": badge,
        })
    return categories


def render_service_cards(categories, heading="Service categories",
                         subheading="Browse what your Sahulat CSV offers.",
                         preview_note=None, badge=None) -> None:
    """Responsive grid of colourful REAL service cards.

    `categories`: list of {"icon", "label", optional "subtitle",
    optional "price", optional "badge"} built from services.csv.
    """
    cards = []
    for i, cat in enumerate(categories):
        icon = html.escape(str(cat.get("icon", DEFAULT_ICON)))
        label = html.escape(str(cat.get("label", "Service")))
        subtitle = html.escape(str(cat.get("subtitle") or "Sahulat service"))
        accent = ACCENTS[i % len(ACCENTS)]
        price = cat.get("price")
        card_badge = cat.get("badge")
        price_html = (
            f'<p class="sp-service-price"><span>PKR</span> {html.escape(str(price).replace("PKR ", ""))}</p>'
            if price else ""
        )
        badge_html = f'<span class="sp-count">{html.escape(str(card_badge))}</span>' if card_badge else ""
        cards.append(
            f'<article class="sp-service" style="--accent:{accent};">'
            f'<div class="sp-service-icon" aria-hidden="true">{icon}</div>'
            f'<div class="sp-service-body">'
            f'<h3 class="sp-service-title">{label}</h3>'
            f'<p class="sp-service-cat">{subtitle}</p>'
            f'{price_html}{badge_html}'
            f'</div></article>'
        )

    note_html = (
        f'<p class="sp-section-sub" style="margin-top:2px;">{html.escape(preview_note)}</p>'
        if preview_note else ""
    )
    st.markdown(
        f'<section id="service-categories" aria-label="Service categories">'
        f'<h2 class="sp-section-title"><span class="sp-title-icon">\U0001f9f0</span> {html.escape(heading)}</h2>'
        f'<p class="sp-section-sub">{html.escape(subheading)}</p>'
        f'<div class="sp-grid">{"".join(cards)}</div>'
        f'{note_html}</section>',
        unsafe_allow_html=True,
    )


def _provider_card_html(row, accent) -> str:
    """One provider card built ONLY from real row values."""
    name = row.get("provider_name")
    service_name = row.get("service_name")
    category = row.get("category")
    rating = row.get("rating_avg")
    years = row.get("years_experience")
    verified = row.get("verified")
    provider_id = row.get("provider_id")
    areas = row.get("areas_served")
    price = _price_range(row.get("min_price_pkr"), row.get("max_price_pkr"))

    name_text = html.escape(str(name)) if _is_present(name) else "Provider"
    service_text = html.escape(str(service_name)) if _is_present(service_name) else "Service details unavailable"
    cat_text = html.escape(str(category)) if _is_present(category) else ""
    service_line = service_text + (f" &middot; {cat_text}" if cat_text else "")

    if _is_verified(verified):
        badge = '<span class="sp-badge sp-badge-verified">\u2713 Verified</span>'
    else:
        badge = '<span class="sp-badge sp-badge-neutral">Unverified</span>'

    meta = []
    if _is_present(rating):
        try:
            meta.append(f'<span class="sp-meta-item">\u2b50 {float(rating):.2f}</span>')
        except (TypeError, ValueError):
            pass
    if _is_present(years):
        try:
            meta.append(f'<span class="sp-meta-item">\U0001f6e0\ufe0f {int(float(years))} yrs exp</span>')
        except (TypeError, ValueError):
            pass
    if _is_present(provider_id):
        meta.append(f'<span class="sp-meta-item sp-meta-id">#{html.escape(str(provider_id))}</span>')
    meta_html = f'<div class="sp-meta">{"".join(meta)}</div>' if meta else ""

    price_html = (
        f'<div class="sp-price"><span class="sp-price-label">Service price range</span>'
        f'<span class="sp-price-value">{html.escape(price)}</span></div>'
        if price else ""
    )
    areas_html = (
        f'<div class="sp-areas"><span class="sp-areas-label">Serves</span>{_area_chips(areas)}</div>'
        if _is_present(areas) else ""
    )

    return (
        f'<article class="sp-provider" style="--accent:{accent};">'
        f'<div class="sp-provider-top">'
        f'<div class="sp-avatar" aria-hidden="true">{html.escape(_initials(name_text))}</div>'
        f'<div class="sp-provider-head">'
        f'<h3 class="sp-provider-name">{name_text}</h3>'
        f'<p class="sp-provider-service">{service_line}</p>'
        f'</div>{badge}</div>'
        f'{meta_html}{price_html}{areas_html}'
        f'</article>'
    )


def render_results(load_result, search) -> None:
    """Show matching providers from REAL data only, as modern cards.

    Safe states: missing CSV, no search yet, invalid input, no matches,
    matches, optional filters, and CSV download of the filtered rows.
    Nothing is invented at any point.
    """
    st.markdown(
        '<section id="provider-results" aria-label="Matching providers">'
        '<h2 class="sp-section-title"><span class="sp-title-icon">\U0001f465</span> Matching providers</h2>'
        '</section>',
        unsafe_allow_html=True,
    )

    # 1. Dataset state first (missing CSV, empty, corrupt, ...)
    if not getattr(load_result, "ok", False):
        status = html.escape(str(getattr(load_result, "status", "error")))
        message = html.escape(str(getattr(load_result, "message", "Data could not be loaded.")))
        st.markdown(
            f'<div class="sp-alert" role="status">'
            f'<strong>Dataset unavailable.</strong> '
            f'No provider results can be shown because the real Sahulat CSV '
            f'could not be loaded (status: <code>{status}</code>). '
            f'Place your CSV at <code>data/providers.csv</code>. '
            f'<br/><span style="opacity:.85;">{message}</span></div>',
            unsafe_allow_html=True,
        )
        return

    # 2. Nothing searched yet -> hint (no fake results)
    if not search.get("submitted"):
        st.markdown(
            '<div class="sp-empty">'
            'Choose a <strong>service</strong> and your <strong>area</strong>, '
            'then press <strong>Search Provider</strong>. Only real matches '
            'from your CSV will appear here.</div>',
            unsafe_allow_html=True,
        )
        return

    # 3. Validate the two selections before touching the data.
    service = str(search.get("service") or "").strip()
    area = str(search.get("area") or "").strip()
    if (not service or service.lower() == "select a service" or
            not area or area.lower() == "select an area"):
        st.markdown(
            '<div class="sp-alert" role="alert">'
            '<strong>Please choose a service and an area.</strong> '
            'Pick real values from the dropdowns, or type your own, then '
            'press Search Provider again.</div>',
            unsafe_allow_html=True,
        )
        return

    # 4. Real matching (matching.py). Service + exact area token.
    df = getattr(load_result, "dataframe", None)
    try:
        matches = find_providers(df, service=service, area=area)
    except Exception:
        matches = None
    if matches is None:
        matches = df.iloc[0:0].copy() if df is not None else None

    # 5. Optional filters, using ONLY real rating/experience columns.
    try:
        min_rating = search.get("min_rating")
        if min_rating is not None and matches is not None and "rating_avg" in matches.columns:
            matches = matches[matches["rating_avg"] >= float(min_rating)]
        min_experience = search.get("min_experience")
        if min_experience is not None and matches is not None and "years_experience" in matches.columns:
            matches = matches[matches["years_experience"] >= int(min_experience)]
    except Exception:
        pass  # keep the unfiltered real matches if a filter cannot be applied

    n = 0 if matches is None else len(matches)

    if n == 0:
        st.markdown(
            f'<div class="sp-empty">'
            f'<strong>No matching providers.</strong> No provider in your CSV '
            f'matches <strong>{html.escape(service)}</strong> in '
            f'<strong>{html.escape(area)}</strong>'
            f' with the selected filters. No provider records were created; '
            f'try another service, area or filter.</div>',
            unsafe_allow_html=True,
        )
        return

    # 6. Summary + real provider cards + preserved table + CSV export.
    st.markdown(
        f'<p class="sp-results-count">'
        f'<strong>{n}</strong> provider(s) found for '
        f'<strong>{html.escape(service)}</strong> in '
        f'<strong>{html.escape(area)}</strong>. '
        f'Only real CSV values are shown; blanks stay as-is.</p>',
        unsafe_allow_html=True,
    )
    cards = []
    for i, (_, row) in enumerate(matches.iterrows()):
        cards.append(_provider_card_html(row, ACCENTS[i % len(ACCENTS)]))
    st.markdown(f'<div class="sp-provider-grid">{"".join(cards)}</div>', unsafe_allow_html=True)

    st.download_button(
        label="Download matching providers (CSV)",
        data=filtered_results_to_csv(matches),
        file_name="sahulat_matching_providers.csv",
        mime="text/csv",
    )

    with st.expander("View results as a table", expanded=False):
        st.dataframe(matches, width="stretch", hide_index=True)


# ----------------------------------------------------------------------
# PAGE
# ----------------------------------------------------------------------
def _build_stats(load_result, services_result) -> dict:
    """Real counts only, for the hero pills. Missing data -> omitted."""
    stats = {}
    df = getattr(load_result, "dataframe", None) if getattr(load_result, "ok", False) else None
    if df is not None:
        try:
            stats["providers"] = int(len(df))
            areas = set()
            for value in df["areas_served"].dropna():
                for token in str(value).split(";"):
                    if token.strip():
                        areas.add(token.strip().lower())
            stats["areas"] = len(areas)
            stats["categories"] = int(df["category"].dropna().nunique())
        except Exception:
            pass
    sdf = getattr(services_result, "dataframe", None) if getattr(services_result, "ok", False) else None
    if sdf is not None:
        try:
            stats["services"] = int(sdf["service_id"].dropna().nunique())
        except Exception:
            pass
    return stats


def main() -> None:
    # `set_page_config` must be the first Streamlit call in the script.
    st.set_page_config(
        page_title="Sahulat Provider Finder",
        page_icon=":mag:",
        layout="wide",
    )
    inject_css()

    # Load real CSVs (safe; never crashes).
    load_result = load_providers()                 # data/providers.csv
    services_result = load_services()              # data/services.csv
    if load_result.ok:
        load_result.dataframe = merge_service_details(
            load_result.dataframe,
            services_result.dataframe if services_result.ok else None,
        )

    stats = _build_stats(load_result, services_result)
    render_hero(stats)

    # Dropdown choices come only from the real CSVs.
    service_options = []
    area_options = []
    rating_bounds = None
    experience_bounds = None
    if services_result.ok:
        try:
            service_options = [
                str(v).strip() for v in
                services_result.dataframe["service_name"].dropna().unique().tolist()
                if str(v).strip()
            ]
        except Exception:
            service_options = []
    if load_result.ok:
        try:
            found = []
            for value in load_result.dataframe["areas_served"].dropna():
                for token in str(value).split(";"):
                    token = token.strip()
                    if token and token not in found:
                        found.append(token)
            area_options = found
            rating_bounds = (
                float(load_result.dataframe["rating_avg"].min()),
                float(load_result.dataframe["rating_avg"].max()),
            )
            experience_bounds = (
                int(load_result.dataframe["years_experience"].min()),
                int(load_result.dataframe["years_experience"].max()),
            )
        except Exception:
            area_options, rating_bounds, experience_bounds = [], None, None

    search = render_search(service_options, area_options,
                           rating_bounds, experience_bounds)
    render_results(load_result, search)

    if services_result.ok:
        categories = build_service_categories(
            services_result.dataframe,
            load_result.dataframe if load_result.ok else None,
        )
        render_service_cards(
            categories,
            heading="Browse services",
            subheading=f"{len(categories)} real services \u00b7 prices in PKR \u00b7 provider counts from the Sahulat dataset.",
        )
    else:
        st.markdown(
            '<div class="sp-alert"><strong>Service list unavailable.</strong> '
            'data/services.csv could not be loaded, so service cards are hidden. '
            'Nothing is invented.</div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="sp-note">
          <strong>Real data only.</strong> Providers come from
          <code>data/providers.csv</code>, services and PKR price ranges from
          <code>data/services.csv</code> (joined on <code>service_id</code>).
          You can download the actual filtered results as CSV.
          <strong>Booking and live availability are not implemented yet</strong>
          \u2014 nothing is confirmed or invented on this screen.
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
