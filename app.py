import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
from datetime import datetime, timedelta, date
import uuid
import streamlit.components.v1 as components
import html as html_lib
import re

st.set_page_config(page_title="Planning Livraisons", page_icon="\U0001f69b", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
* { font-family: 'Inter', sans-serif; }
.main { background: #f4f6f9; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; background: white; padding: 8px; border-radius: 10px; }
.stTabs [data-baseweb="tab"] { border-radius: 8px; padding: 8px 20px; font-weight: 500; }
.stTabs [aria-selected="true"] { background: #1a2340 !important; color: white !important; }
.app-header { background: linear-gradient(135deg, #1c1c1c 0%, #2d2d2d 60%, #3a3a3a 100%); border-left: 5px solid #f97316; color: white; padding: 18px 28px; border-radius: 12px; margin-bottom: 20px; display: flex; align-items: center; gap: 16px; }
.app-header-logo { font-size: 2rem; font-weight: 900; color: #f97316; letter-spacing: -0.04em; line-height: 1; }
.app-header-sub-logo { font-size: 0.6rem; color: #888; letter-spacing: 0.15em; text-transform: uppercase; }
.app-header h1 { margin: 0; font-size: 1.3rem; font-weight: 700; }
.app-header p  { margin: 4px 0 0 0; font-size: 0.82rem; opacity: 0.65; }
.stat-card { background: white; border-radius: 10px; padding: 16px 20px; text-align: center; box-shadow: 0 1px 4px rgba(0,0,0,0.07); }
.stat-num { font-size: 2rem; font-weight: 700; color: #1a2340; }
.stat-label { font-size: 0.8rem; color: #888; margin-top: 2px; }
.card { background: white; border-radius: 10px; padding: 12px 14px; margin-bottom: 4px; border-left: 5px solid #ccc; box-shadow: 0 1px 4px rgba(0,0,0,0.07); }
.card-livraison { border-left-color: #1a2340; }
.card-enlevement { border-left-color: #7c3aed; }
.card-autre { border-left-color: #ea580c; }
.card-divers { border-left-color: #6b7280; }
.card-titre { font-weight: 600; font-size: 0.95rem; margin-bottom: 4px; }
.card-desc { font-weight: 700; font-size: 1.05rem; color: #1a2340; margin: 5px 0 4px 0; line-height: 1.3; }
.card-detail { font-size: 0.82rem; color: #555; line-height: 1.7; }
.badge { display: inline-block; padding: 2px 8px; border-radius: 20px; font-size: 0.72rem; font-weight: 600; margin-right: 6px; }
.badge-planifie { background: #dbeafe; color: #1d4ed8; }
.badge-livre { background: #dcfce7; color: #16a34a; }
.badge-reporte { background: #fee2e2; color: #dc2626; }
.badge-archive { background: #f3f4f6; color: #6b7280; }
.badge-tl { background: #e0e7ff; color: #1a2340; }
.badge-te { background: #ede9fe; color: #7c3aed; }
.badge-ta { background: #ffedd5; color: #ea580c; }
.badge-td { background: #f3f4f6; color: #6b7280; }
.badge-cam { display: inline-block; padding: 2px 10px; border-radius: 20px; font-size: 0.72rem; font-weight: 700; margin-right: 4px; color: white; }
.ouvrage-card { background: white; border-radius: 10px; padding: 12px 16px; margin-bottom: 6px; border-left: 5px solid #16a34a; box-shadow: 0 1px 4px rgba(0,0,0,0.07); }
.ouvrage-label { font-weight: 600; font-size: 0.9rem; color: #1a2340; }
.ouvrage-sub { font-size: 0.78rem; color: #888; margin-top: 2px; }
.col-jour { background: white; border-radius: 10px; padding: 10px; min-height: 120px; box-shadow: 0 1px 4px rgba(0,0,0,0.07); margin-bottom: 8px; }
.col-jour-today { border: 2px solid #f97316; }
.col-jour-header { text-align: center; font-weight: 700; font-size: 0.85rem; color: #1a2340; padding: 4px 0 8px 0; border-bottom: 2px solid #e5e7eb; margin-bottom: 8px; }
.day-num { font-size: 1.6rem; font-weight: 700; display: block; }
.day-vide { text-align:center; color:#ccc; font-size:0.8rem; padding:16px 0; }
.bandeau-jour { background: #1c1c1c; border-left: 4px solid #f97316; color: white; padding: 10px 16px; border-radius: 8px; margin: 12px 0 8px 0; font-weight: 600; }
.archive-card { background: #f9fafb; border-radius: 10px; padding: 10px 14px; margin-bottom: 4px; border-left: 5px solid #9ca3af; box-shadow: 0 1px 3px rgba(0,0,0,0.05); opacity: 0.85; }
.alerte-card { background: #fff7ed; border: 1.5px solid #fb923c; border-left: 5px solid #ea580c; border-radius: 10px; padding: 12px 16px; margin-bottom: 6px; box-shadow: 0 1px 4px rgba(0,0,0,0.07); }
.alerte-titre { font-weight: 700; font-size: 0.95rem; color: #9a3412; margin-bottom: 2px; }
.alerte-detail { font-size: 0.82rem; color: #c2410c; }
.attente-card { background: #f0f9ff; border: 1.5px solid #7dd3fc; border-left: 5px solid #0284c7; border-radius: 10px; padding: 12px 16px; margin-bottom: 6px; box-shadow: 0 1px 4px rgba(0,0,0,0.07); }
.attente-titre { font-weight: 700; font-size: 0.95rem; color: #0c4a6e; margin-bottom: 2px; }
.attente-detail { font-size: 0.82rem; color: #0369a1; }
.legende-cam { display:flex; gap:10px; flex-wrap:wrap; margin:8px 0 16px 0; }
.legende-item { display:flex; align-items:center; gap:6px; font-size:0.8rem; font-weight:600; }
.legende-dot { width:14px; height:14px; border-radius:50%; display:inline-block; }
@media print { header, footer, [data-testid="stToolbar"], [data-testid="stSidebar"], .stTabs, [data-testid="stForm"], button { display: none !important; } }
</style>
""", unsafe_allow_html=True)

SCOPES = ["https://www.googleapis.com/auth/spreadsheets","https://www.googleapis.com/auth/drive"]
SHEET_URL    = "https://docs.google.com/spreadsheets/d/1KbS5fA33r6o1isdXdT_dWZMDIgtbAG17t0TKa9bdDpw"
MOT_DE_PASSE = "atelier2026"
TYPES_TRAJET  = ["Livraison ouvrage","Enlevement / Collecte","Livraison autre","Chargement pour lendemain","Trajet divers"]
DESTINATIONS  = ["Peinture","Galvanisation","Chantier","Autre"]
LIEUX_DEPART  = ["Atelier","Peinture","Galvanisation","Chantier","Autre"]
LIEUX_ARRIVEE = ["Atelier","Peinture","Galvanisation","Chantier","Autre"]
CAMIONS       = ["Camion Denjean","Camion poseur","Camion Agenov","Camion autre Semi","Camion Kangoo"]
STATUTS       = ["Planifie","Livre","Reporte","A confirmer"]
JOURS_FR      = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi"]
JOURS_FR2     = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]

def fr_date_label(d):
    """Retourne ex: 'Lundi 28/10/2026' en français. Accepte date ou Timestamp pandas."""
    if hasattr(d, 'date') and callable(d.date):
        d = d.date()
    return f"{JOURS_FR2[d.weekday()]} {d.strftime('%d/%m/%Y')}"



# Couleurs par camion (dark pour badge/PDF, light pour fond carte)
CAMION_COLORS = {
    "Camion Denjean":    {"dark": "#1a2340", "light": "#e0e7ff", "hex": "#1a2340"},
    "Camion poseur":     {"dark": "#15803d", "light": "#dcfce7", "hex": "#15803d"},
    "Camion Agenov":     {"dark": "#b45309", "light": "#fef3c7", "hex": "#b45309"},
    "Camion autre Semi": {"dark": "#7c3aed", "light": "#ede9fe", "hex": "#7c3aed"},
    "Camion Kangoo":     {"dark": "#dc2626", "light": "#fee2e2", "hex": "#dc2626"},
}
CAMION_DEFAULT = {"dark": "#6b7280", "light": "#f3f4f6", "hex": "#6b7280"}

TYPE_CARD  = {"Livraison ouvrage":"card-livraison","Enlevement / Collecte":"card-enlevement","Livraison autre":"card-autre","Trajet divers":"card-divers"}
TYPE_BADGE = {"Livraison ouvrage":"badge-tl","Enlevement / Collecte":"badge-te","Livraison autre":"badge-ta","Trajet divers":"badge-td"}
TYPE_EMOJI = {"Livraison ouvrage":"\U0001f535","Enlevement / Collecte":"\U0001f7e3","Livraison autre":"\U0001f7e0","Trajet divers":"\u26ab"}
STATUT_BADGE = {"Planifie":"badge-planifie","Livre":"badge-livre","Reporte":"badge-reporte"}
HEADER_LIVRAISONS = ["id_trajet","type_trajet","id_tache","affaire","ouvrage","lieu_depart","lieu_depart_autre","lieu_arrivee","lieu_arrivee_autre","destination","nom_chantier","description","adresse","contact_nom","contact_tel","date_livraison","semaine","heure_debut","heure_fin","camion","statut","commentaire"]
HEADER_ALERTES = ["id_alerte","chauffeur","date_alerte","heure_debut","heure_fin","type_alerte","message"]
HEADER_ATTENTE = ["id_attente","type_trajet","affaire","ouvrage","lieu_depart","lieu_arrivee","description","adresse","contact_nom","contact_tel","camion","commentaire","created"]
HEADER_SANS_LIV = ["id_sl","id_tache","chantier","ouvrage","personne","created"]
HEADER_EXPEDIES  = ["id_exp","id_tache","chantier","ouvrage","personne","created"]

def _parse_h(h):
    """Parse une heure 'HH:MM' depuis n'importe quel format Sheet."""
    m = re.match(r"(\d{1,2})[:h\.](\d{2})", str(h).strip())
    return f"{int(m.group(1)):02d}:{m.group(2)}" if m else "99:99"
TYPES_ALERTE = ["Conge", "RDV medical", "Depart anticipe", "Absent", "Autre"]
CHAUFFEURS = ["Christophe"]
FOURNISSEURS = {
    "— Saisie manuelle —": {"adresse": "", "tel": ""},
    "ACSJ MÉTAL": {"adresse": "497 Rue de l'Industrie, 01480 Jassans Riottier", "tel": "04 74 60 07 74"},
    "ALPHA PLIAGE": {"adresse": "560 Rue de la Maison Rose, 69440 Mornant", "tel": "04 78 07 26 55"},
    "ALU2S": {"adresse": "47 Rue Jean Jaurès, 42190 Charlieu", "tel": "06 19 07 59 10"},
    "AU FAITE": {"adresse": "12 Bis Allée Marc Seguin, 69200 Venissieux", "tel": "04 78 70 73 33"},
    "ATV": {"adresse": "8 Rue de l'Hormet, 42160 Saint Cyprien", "tel": "04 77 36 90 06"},
    "BERTHET ACIER – CMF": {"adresse": "22 Rue de Fos Sur Mer, 69007 Lyon", "tel": "07 78 61 26 71"},
    "BVL Serrulac": {"adresse": "Chemin du Favier, 69230 Saint Genis Laval", "tel": "04 72 39 37 37"},
    "CMCB": {"adresse": "18 Rue Vorlat, 69290 Saint Genis les Ollières", "tel": "06 85 77 68 19"},
    "CORNE": {"adresse": "41-43 Rue Roger Salengro, 69200 Vénissieux", "tel": "04 78 75 84 66"},
    "DESCASYSTEM": {"adresse": "174 Avenue de Pressensé, 69200 Vénissieux", "tel": "04 78 78 50 50"},
    "DEVILLE": {"adresse": "10 Allée de Batailloux, 42680 Saint Marcellin en Forez", "tel": "04 77 36 22 48"},
    "EJ MÉTALLERIE": {"adresse": "3 Chemin de Volpate, 42800 Dargoire", "tel": "07 65 89 66 13"},
    "EKOALU": {"adresse": "Route de Quincieux, 69380 Chasselay", "tel": "04 37 50 36 36"},
    "INSTALLUX": {"adresse": "Chemin du Bois Rond, 69720 Saint Bonnet de Mure", "tel": "04 72 48 31 31"},
    "KLOECKNER METALS (KDI)": {"adresse": "6 Rue Henri Becquerel, 69740 Genas", "tel": "04 78 20 62 02"},
    "L'IDÉE BOIS": {"adresse": "61 Rue Lucette et René Desgrand, 69100 Villeurbanne", "tel": "06 29 85 14 01"},
    "LOUBIER": {"adresse": "14 Rue Léon Blum, 69320 Feyzin", "tel": "04 72 89 33 40"},
    "OD FER": {"adresse": "11 Allée du Manipan, 69590 Saint Symphorien sur Coise", "tel": "07 61 38 41 50"},
    "ODS": {"adresse": "Route de Feurs, 42360 Panissières", "tel": "04 28 53 00 55"},
    "MITS / CMD": {"adresse": "28 Rue des 2 Vallées, 69670 Vaugneray", "tel": "04 78 45 87 17"},
    "PIA GAZIL": {"adresse": "231 Rue Général de Gaulle, 69530 Brignais", "tel": "04 78 05 04 03"},
    "PROLIANS (DESCOURS)": {"adresse": "173 Avenue de Pressensé, 69200 Vénissieux", "tel": "04 78 77 12 12"},
    "PSEP": {"adresse": "18 Rue des Forges, 69290 Grézieu la Varenne", "tel": "04 78 56 69 85"},
    "RAVOUX": {"adresse": "ZI des Platières, 69440 Mornant", "tel": "06 21 42 16 53"},
    "RÉCA": {"adresse": "163 Avenue Franklin Roosevelt, 69150 Décines Charpieu", "tel": "04 37 24 10 10"},
    "SOPRANZI GALVA": {"adresse": "5 Rue Eugène Hénaff, 69200 Vénissieux", "tel": "04 72 50 32 28"},
    "SP COATING": {"adresse": "20 Rue Paul et Marc Barbezat, 69150 Décines Charpieu", "tel": "04 78 23 29 79"},
    "TECH79": {"adresse": "1940 Route des Essarts, 42360 Essertines-en-Donzy", "tel": "06 03 15 66 39"},
    "TECHNOMAT": {"adresse": "5 Rue de l'Avenir, 69740 Genas", "tel": "04 78 51 71 53"},
    "THIVILLON": {"adresse": "604 Chemin de la Rosette, 69440 Taluyers", "tel": "04 78 48 26 60"},
    "VALLET CINTRAGE": {"adresse": "855 Rue de l'Industrie, 01390 Saint André de Corcy", "tel": "04 72 12 17 17"},
    "ZINQ LOIRE (France GALVA)": {"adresse": "801 Rue de la Rive, 42320 La Grand-Croix", "tel": "04 77 73 52 07"},
}

# Dictionnaire inversé pour retrouver le nom depuis l'adresse
ADRESSE_TO_FOURNISSEUR = {v["adresse"].lower().strip(): k for k, v in FOURNISSEURS.items() if k != "— Saisie manuelle —"}



def cam_color(cam, key="dark"):
    return CAMION_COLORS.get(cam, CAMION_DEFAULT)[key]

@st.cache_resource(ttl=3600)
def get_client():
    info = dict(st.secrets["gcp_service_account"])
    info["private_key"] = info["private_key"].replace("\\n","\n")
    creds = Credentials.from_service_account_info(info, scopes=SCOPES)
    return gspread.authorize(creds)


import time as _time
import functools as _functools

def gspread_retry(max_attempts=4, base_delay=3):
    """Décorateur retry pour les appels gspread — gère 429, 503, timeouts."""
    def decorator(fn):
        @_functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return fn(*args, **kwargs)
                except Exception as e:
                    err_str = str(e)
                    # 429 quota / 503 indispo → on attend et on réessaie
                    if any(code in err_str for code in ["429", "503", "RESOURCE_EXHAUSTED", "Quota exceeded"]):
                        if attempt < max_attempts - 1:
                            wait = base_delay * (2 ** attempt)  # 3s, 6s, 12s
                            _time.sleep(wait)
                            continue
                    # Autre erreur → on remonte directement
                    raise
            raise RuntimeError(f"Echec après {max_attempts} tentatives : {fn.__name__}")
        return wrapper
    return decorator

def open_sheet():
    return get_client().open_by_url(SHEET_URL)

def get_ws(name):
    import time
    for attempt in range(3):
        try:
            return open_sheet().worksheet(name)
        except gspread.WorksheetNotFound:
            return None
        except Exception:
            if attempt < 2:
                time.sleep(2)
            else:
                return None

def init_livraisons():
    if st.session_state.get("livraisons_init_done"):
        return get_ws("livraisons")
    try:
        sh = open_sheet()
        try:    ws = sh.worksheet("livraisons")
        except gspread.WorksheetNotFound:
            ws = sh.add_worksheet("livraisons", rows=1000, cols=25)
        try:
            header = ws.row_values(1)
            if header != HEADER_LIVRAISONS:
                ws.clear(); ws.append_row(HEADER_LIVRAISONS)
        except Exception:
            pass
        st.session_state["livraisons_init_done"] = True
        return ws
    except Exception as e:
        st.warning(f"Connexion Google Sheets en cours... ({e})")
        return None

def load_livraisons():
    ensure_cache()
    return st.session_state.get("cache_livraisons", pd.DataFrame())


def load_taches_terminees():
    ensure_cache()
    return st.session_state.get("cache_taches", pd.DataFrame())


def load_alertes():
    ensure_cache()
    return st.session_state.get("cache_alertes", [])



# ─── CACHE SESSION STATE ──────────────────────────────────────────────────────
def _fetch_from_sheets():
    """Charge toutes les données depuis Sheets et les stocke en session_state."""
    import time
    def safe_get(ws_name):
        ws = get_ws(ws_name)
        if ws is None: return []
        for attempt in range(2):
            try: return ws.get_all_records()
            except Exception:
                if attempt < 1: time.sleep(1)
        return []

    raw_liv = safe_get("livraisons")
    if raw_liv:
        df = pd.DataFrame(raw_liv)
        if "date_livraison" in df.columns:
            df["date_livraison"] = pd.to_datetime(df["date_livraison"], errors="coerce")
        for col in ["heure_debut","lieu_depart","lieu_depart_autre","lieu_arrivee","lieu_arrivee_autre"]:
            if col not in df.columns: df[col] = ""
        # Tri à la source — garantit l'ordre dans tout le cache
        if "heure_debut" in df.columns and "date_livraison" in df.columns:
            df["_sort_h"] = df["heure_debut"].apply(_parse_h)
            df = df.sort_values(["date_livraison", "_sort_h"], na_position="last").drop(columns=["_sort_h"]).reset_index(drop=True)
        st.session_state["cache_livraisons"] = df
    else:
        if "cache_livraisons" not in st.session_state:
            st.session_state["cache_livraisons"] = pd.DataFrame()

    raw_alertes = safe_get("alertes_chauffeurs")
    st.session_state["cache_alertes"] = raw_alertes if raw_alertes else []

    raw_attente = safe_get("trajets_attente")
    st.session_state["cache_attente"] = raw_attente if raw_attente else []

    raw_taches = safe_get("taches")
    if raw_taches:
        df_t = pd.DataFrame(raw_taches)
        df_t.columns = [c.lower().strip() for c in df_t.columns]
        col_s = next((c for c in df_t.columns if "statut" in c), None)
        st.session_state["cache_taches"] = df_t[df_t[col_s].str.strip().str.lower() == "termine"].copy() if col_s else pd.DataFrame()
    else:
        if "cache_taches" not in st.session_state:
            st.session_state["cache_taches"] = pd.DataFrame()

    raw_sl = safe_get("sans_livraison")
    st.session_state["cache_sans_livraison"] = raw_sl if raw_sl else []

    raw_exp = safe_get("expedies")
    st.session_state["cache_expedies"] = raw_exp if raw_exp else []

    st.session_state["last_sync"] = datetime.now()

CACHE_VERSION = "v5"

def ensure_cache():
    """Sync auto toutes les 300s, ou si cache absent/obsolète."""
    last = st.session_state.get("last_sync")
    version_ok = st.session_state.get("cache_version") == CACHE_VERSION
    if last is None or not version_ok or (datetime.now() - last).total_seconds() > 300:
        _fetch_from_sheets()
        st.session_state["cache_version"] = CACHE_VERSION

@gspread_retry()
def save_alerte(row_data):
    sh = open_sheet()
    try: ws = sh.worksheet("alertes_chauffeurs")
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet("alertes_chauffeurs", rows=500, cols=len(HEADER_ALERTES))
        ws.append_row(HEADER_ALERTES)
    ws.append_row(row_data)

@gspread_retry()
def delete_alerte(id_alerte):
    ws = get_ws("alertes_chauffeurs")
    if not ws: return
    data = ws.get_all_records()
    for i, r in enumerate(data):
        if str(r.get("id_alerte","")) == str(id_alerte):
            ws.delete_rows(i + 2); break

def load_attente():
    ensure_cache()
    return st.session_state.get("cache_attente", [])


@gspread_retry()
def save_attente(row_data):
    sh = open_sheet()
    try: ws = sh.worksheet("trajets_attente")
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet("trajets_attente", rows=500, cols=len(HEADER_ATTENTE))
        ws.append_row(HEADER_ATTENTE)
    ws.append_row(row_data)

def delete_attente(id_att):
    ws = get_ws("trajets_attente")
    if not ws: return
    data = ws.get_all_records()
    for i, r in enumerate(data):
        if str(r.get("id_attente","")) == str(id_att):
            ws.delete_rows(i + 2); break

@gspread_retry()
def update_attente(id_att, fields: dict):
    """Met à jour les champs d'un trajet en attente."""
    ws = get_ws("trajets_attente")
    if not ws: return
    data = ws.get_all_records()
    header = ws.row_values(1)
    for i, r in enumerate(data):
        if str(r.get("id_attente","")) == str(id_att):
            row_num = i + 2
            for col_name, val in fields.items():
                if col_name in header:
                    col_idx = header.index(col_name) + 1
                    ws.update_cell(row_num, col_idx, val)
            break
    st.session_state["last_sync"] = None

def load_sans_livraison():
    ensure_cache()
    return st.session_state.get("cache_sans_livraison", [])

@gspread_retry()
def save_sans_livraison(id_tache, chantier, ouvrage, personne):
    sh = open_sheet()
    try: ws = sh.worksheet("sans_livraison")
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet("sans_livraison", rows=500, cols=len(HEADER_SANS_LIV))
        ws.append_row(HEADER_SANS_LIV)
    ws.append_row([str(uuid.uuid4())[:8], id_tache, chantier, ouvrage, personne, str(date.today())])
    st.session_state["last_sync"] = None

@gspread_retry()

def load_expedies():
    ensure_cache()
    return st.session_state.get("cache_expedies", [])

@gspread_retry()
def save_expedie(id_tache, chantier, ouvrage, personne):
    sh = open_sheet()
    try: ws = sh.worksheet("expedies")
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet("expedies", rows=500, cols=len(HEADER_EXPEDIES))
        ws.append_row(HEADER_EXPEDIES)
    ws.append_row([str(uuid.uuid4())[:8], id_tache, chantier, ouvrage, personne, str(date.today())])
    st.session_state["last_sync"] = None

@gspread_retry()
def delete_expedie(id_exp):
    ws = get_ws("expedies")
    if not ws: return
    data = ws.get_all_records()
    for i, r in enumerate(data):
        if str(r.get("id_exp","")) == str(id_exp):
            ws.delete_rows(i + 2); break
    st.session_state["last_sync"] = None

def delete_sans_livraison(id_sl):
    ws = get_ws("sans_livraison")
    if not ws: return
    data = ws.get_all_records()
    for i, r in enumerate(data):
        if str(r.get("id_sl","")) == str(id_sl):
            ws.delete_rows(i + 2); break
    st.session_state["last_sync"] = None

def planifier_depuis_attente(id_att, date_liv, semaine, heure_debut, heure_fin, camion):
    ws_att = get_ws("trajets_attente")
    if not ws_att: return
    data = ws_att.get_all_records()
    for i, r in enumerate(data):
        if str(r.get("id_attente","")) == str(id_att):
            row = [str(uuid.uuid4())[:8], r.get("type_trajet","Livraison ouvrage"), "",
                   r.get("affaire",""), r.get("ouvrage",""), r.get("lieu_depart",""), "",
                   r.get("lieu_arrivee",""), "", "", "", r.get("description",""),
                   r.get("adresse",""), r.get("contact_nom",""), r.get("contact_tel",""),
                   str(date_liv), semaine, heure_debut, heure_fin, camion, "Planifie", r.get("commentaire","")]
            save_trajet(row)
            ws_att.delete_rows(i + 2)
            break

def save_trajet(row_data):
    ws = get_ws("livraisons") or init_livraisons()
    ws.append_row(row_data)
    st.session_state["last_sync"] = None

@gspread_retry()
def do_update_statut(ws, row_idx, new_statut, id_trajet=None):
    # Chercher la vraie ligne dans le Sheet par id_trajet
    row_num = None
    if id_trajet:
        try:
            cell = ws.find(str(id_trajet))
            if cell:
                row_num = cell.row
        except Exception:
            pass
    if row_num is None:
        row_num = row_idx + 2  # fallback
    col_idx = HEADER_LIVRAISONS.index("statut") + 1
    ws.update_cell(row_num, col_idx, new_statut)
    st.session_state["last_sync"] = None

@gspread_retry()
def do_update_full(ws, row_idx, new_statut, new_date, new_hd, new_hf, new_cam, new_type=None, new_comment=None, new_desc=None, new_adresse=None, id_trajet=None):
    # Chercher la vraie ligne dans le Sheet par id_trajet (évite les décalages dus au tri en mémoire)
    row_num = None
    if id_trajet:
        try:
            cell = ws.find(str(id_trajet))
            if cell:
                row_num = cell.row
        except Exception:
            pass
    if row_num is None:
        row_num = row_idx + 2  # fallback
    fields = [("statut",new_statut),("date_livraison",str(new_date) if new_date else ""),("heure_debut",new_hd),("heure_fin",new_hf),("camion",new_cam)]
    if new_type is not None: fields.append(("type_trajet", new_type))
    if new_comment is not None: fields.append(("commentaire", new_comment))
    if new_desc is not None: fields.append(("description", new_desc))
    if new_adresse is not None: fields.append(("adresse", new_adresse))
    for field, val in fields:
        col_idx = HEADER_LIVRAISONS.index(field) + 1
        ws.update_cell(row_num, col_idx, val)
    st.session_state["last_sync"] = None

@gspread_retry()
def do_delete_trajet(ws, row_idx, id_trajet=None):
    # Chercher la vraie ligne dans le Sheet par id_trajet
    row_num = None
    if id_trajet:
        try:
            cell = ws.find(str(id_trajet))
            if cell:
                row_num = cell.row
        except Exception:
            pass
    if row_num is None:
        row_num = row_idx + 2  # fallback
    ws.delete_rows(row_num)
    st.session_state["last_sync"] = None

def get_semaines(n=12):
    today  = date.today()
    monday = today - timedelta(days=today.weekday())
    return [f"S{(monday+timedelta(weeks=i)).isocalendar()[1]:02d}-{(monday+timedelta(weeks=i)).isocalendar()[0]}" for i in range(-2,n)]

def semaine_to_dates(s):
    try:
        parts = s.replace("S","").split("-")
        monday = datetime.strptime(f"{parts[1]}-W{int(parts[0]):02d}-1","%G-W%V-%u").date()
        return [monday+timedelta(days=i) for i in range(5)]
    except: return []

def heures_list():
    return [f"{hh:02d}:{mm:02d}" for hh in range(5,22) for mm in [0,15,30,45]]

def sem_courante():
    iso = date.today().isocalendar()
    return f"S{iso[1]:02d}-{iso[0]}"

def is_depasse(row):
    try:
        d = pd.to_datetime(row.get("date_livraison"), errors="coerce")
        if pd.isna(d): return False
        hf = str(row.get("heure_fin",""))
        dt_fin = datetime.combine(d.date(), datetime.strptime(hf,"%H:%M").time()) if hf else datetime.combine(d.date(), datetime.strptime("23:59","%H:%M").time())
        return dt_fin < datetime.now() and str(row.get("statut","")) not in ("Livre", "Reporte")
    except: return False

def cam_badge_html(cam):
    c = cam_color(cam, "dark")
    return f'<span class="badge-cam" style="background:{c};">{cam}</span>'

def card_html(row, archive=False):
    typ=str(row.get("type_trajet","")); desc=str(row.get("description","") or row.get("ouvrage","") or "")
    hd=str(row.get("heure_debut","")); hf=str(row.get("heure_fin",""))
    adr=str(row.get("adresse","")); cnt=str(row.get("contact_nom","")); cam=str(row.get("camion",""))
    stat=str(row.get("statut","Planifie")); affaire=str(row.get("affaire",""))
    l_dep=str(row.get("lieu_depart","")); l_dep_a=str(row.get("lieu_depart_autre",""))
    l_arr=str(row.get("lieu_arrivee","")); l_arr_a=str(row.get("lieu_arrivee_autre",""))
    lieu_dep_label = l_dep_a if l_dep=="Autre" and l_dep_a else l_dep
    lieu_arr_label = l_arr_a if l_arr=="Autre" and l_arr_a else l_arr
    cam_dark  = cam_color(cam, "dark")
    cam_light = cam_color(cam, "light")
    border_style = f"border-left-color:{cam_dark};" if not archive else ""
    cc = "archive-card" if archive else f"card {TYPE_CARD.get(typ,'card-divers')}"
    bc = TYPE_BADGE.get(typ,"badge-td")
    sc = "badge-archive" if archive else STATUT_BADGE.get(stat,"badge-planifie")
    parts=[]
    if lieu_dep_label and lieu_arr_label: parts.append(f"\U0001f4cd {html_lib.escape(lieu_dep_label)} \u2192 {html_lib.escape(lieu_arr_label)}")
    elif lieu_dep_label: parts.append(f"\U0001f4cd Depart : {lieu_dep_label}")
    elif lieu_arr_label: parts.append(f"\U0001f4cd Arrivee : {lieu_arr_label}")
    if affaire and typ=="Livraison ouvrage": parts.append(f"\U0001f3d7\ufe0f {affaire}")
    if hd and hf: parts.append(f"\u23f1 {hd} - {hf}")
    if adr:
        import urllib.parse
        adr_enc = urllib.parse.quote(adr)
        parts.append(f'\U0001f4cc {adr} &nbsp; <a href="https://maps.google.com/?q={adr_enc}" target="_blank" style="color:#f97316;text-decoration:none;font-weight:600;">🗺️ Maps</a> &nbsp; <a href="https://waze.com/ul?q={adr_enc}" target="_blank" style="color:#00bcd4;text-decoration:none;font-weight:600;">🚗 Waze</a>')
        nom_fourn = ADRESSE_TO_FOURNISSEUR.get(adr.lower().strip())
        if nom_fourn:
            parts.append(f'<span style="font-weight:600;color:#f97316;">🏭 {nom_fourn}</span>')
    if cnt: parts.append(f"\U0001f464 {html_lib.escape(cnt)}")
    comm = str(row.get("commentaire","") or "").strip()
    if comm: parts.append(f"\U0001f4ac {html_lib.escape(comm)}")
    cam_html = cam_badge_html(cam) if cam and not archive else (f"\U0001f69a {cam}" if cam else "")
    if cam and not archive:
        parts.append(f"\U0001f69a {cam_badge_html(cam)}")
    elif cam:
        parts.append(f"\U0001f69a {cam}")
    desc_html = f'<div class="card-desc">{html_lib.escape(desc)}</div>' if desc else ''
    return f'<div class="{cc}" style="{border_style}"><div class="card-titre"><span class="badge {bc}">{typ}</span><span class="badge {sc}">{stat}</span></div>{desc_html}<div class="card-detail">{"<br>".join(parts)}</div></div>'


def card_html_depasse(row):
    """Carte style terni pour trajets dont l'horaire est passé et non confirmés."""
    typ=str(row.get("type_trajet","")); desc=str(row.get("description","") or row.get("ouvrage","") or "")
    hd=str(row.get("heure_debut","")); hf=str(row.get("heure_fin",""))
    adr=str(row.get("adresse","")); cnt=str(row.get("contact_nom","")); cam=str(row.get("camion",""))
    affaire=str(row.get("affaire",""))
    l_dep=str(row.get("lieu_depart","")); l_dep_a=str(row.get("lieu_depart_autre",""))
    l_arr=str(row.get("lieu_arrivee","")); l_arr_a=str(row.get("lieu_arrivee_autre",""))
    lieu_dep_label = l_dep_a if l_dep=="Autre" and l_dep_a else l_dep
    lieu_arr_label = l_arr_a if l_arr=="Autre" and l_arr_a else l_arr
    cam_dark = cam_color(cam, "dark")
    parts=[]
    if lieu_dep_label and lieu_arr_label: parts.append(f"\U0001f4cd {html_lib.escape(lieu_dep_label)} \u2192 {html_lib.escape(lieu_arr_label)}")
    elif lieu_dep_label: parts.append(f"\U0001f4cd Depart : {lieu_dep_label}")
    elif lieu_arr_label: parts.append(f"\U0001f4cd Arrivee : {lieu_arr_label}")
    if affaire and typ=="Livraison ouvrage": parts.append(f"\U0001f3d7\ufe0f {affaire}")
    if hd and hf: parts.append(f"\u23f1 {hd} - {hf}")
    if adr:
        import urllib.parse
        adr_enc = urllib.parse.quote(adr)
        parts.append(f'\U0001f4cc {adr} &nbsp; <a href="https://maps.google.com/?q={adr_enc}" target="_blank" style="color:#f97316;text-decoration:none;font-weight:600;">\U0001f5fa\ufe0f Maps</a> &nbsp; <a href="https://waze.com/ul?q={adr_enc}" target="_blank" style="color:#00bcd4;text-decoration:none;font-weight:600;">\U0001f697 Waze</a>')
        nom_fourn = ADRESSE_TO_FOURNISSEUR.get(adr.lower().strip())
        if nom_fourn: parts.append(f'<span style="font-weight:600;color:#f97316;">\U0001f3ed {nom_fourn}</span>')
    if cnt: parts.append(f"\U0001f464 {html_lib.escape(cnt)}")
    comm = str(row.get("commentaire","") or "").strip()
    if comm: parts.append(f"\U0001f4ac {html_lib.escape(comm)}")
    if cam: parts.append(f"\U0001f69a {cam}")
    desc_html = f'<div class="card-desc" style="opacity:0.7;">{html_lib.escape(desc)}</div>' if desc else ''
    badge_dep = '<span style="background:#fed7aa;color:#9a3412;border-radius:4px;padding:2px 7px;font-size:0.72rem;font-weight:600;">\u23f0 A confirmer</span>'
    return f'''<div style="background:#fffbf5;border-left:4px solid #fdba74;border-radius:8px;padding:10px 14px;margin-bottom:6px;opacity:0.85;">
<div class="card-titre"><span class="badge {TYPE_BADGE.get(typ,'badge-td')}">{typ}</span>{badge_dep}</div>
{desc_html}<div class="card-detail" style="opacity:0.75;">{"<br>".join(parts)}</div></div>'''

def legende_camions_html():
    items = ""
    for cam, cols in CAMION_COLORS.items():
        items += f'<div class="legende-item"><span class="legende-dot" style="background:{cols["dark"]};"></span>{cam}</div>'
    return f'<div class="legende-cam">{items}</div>'

def trajet_avec_menu(row, ws, all_rows, key_prefix=""):
    id_t        = str(row.get("id_trajet",""))
    stat_actuel = str(row.get("statut","Planifie"))
    cam_actuel  = str(row.get("camion","Camion Denjean"))
    heures      = heures_list()
    desc        = str(row.get("description","") or row.get("ouvrage","") or "")
    hd_actuel   = str(row.get("heure_debut","08:00"))
    hf_actuel   = str(row.get("heure_fin","10:00"))
    adresse_act = str(row.get("adresse","") or "")
    try:
        date_actuelle = pd.to_datetime(row.get("date_livraison"), errors="coerce")
        date_actuelle = date_actuelle.date() if not pd.isna(date_actuelle) else date.today()
    except:
        date_actuelle = date.today()
    idx_hd  = heures.index(hd_actuel)  if hd_actuel  in heures  else 0
    idx_hf  = heures.index(hf_actuel)  if hf_actuel  in heures  else 4
    idx_cam = CAMIONS.index(cam_actuel) if cam_actuel in CAMIONS else 0

    # Label de l'expander : horaire + titre en gros
    desc_short = desc[:70] + ("…" if len(desc) > 70 else "")
    exp_label  = f"🕐 {hd_actuel} – {hf_actuel}   ·   {desc_short}"

    _depasse = is_depasse(row)
    with st.expander(exp_label, expanded=False):
        if _depasse:
            st.markdown(card_html_depasse(row), unsafe_allow_html=True)
        else:
            st.markdown(card_html(row), unsafe_allow_html=True)
        if _depasse:
            # ── Boutons Effectué / Reporté ─────────────────────────────────
            cb1, cb2, cb3 = st.columns([1, 1, 2])
            with cb1:
                if st.button("✅ Effectué", key=f"eff_{key_prefix}_{id_t}", use_container_width=True, type="primary"):
                    if ws:
                        for ri, r in enumerate(all_rows):
                            if str(r.get("id_trajet","")) == id_t:
                                do_update_statut(ws, ri, "Livre", id_trajet=id_t)
                                st.success("Marqué comme effectué !"); st.rerun(); break
            with cb2:
                if st.button("🔄 Reporté", key=f"rep_{key_prefix}_{id_t}", use_container_width=True):
                    st.session_state[f"show_report_{id_t}"] = not st.session_state.get(f"show_report_{id_t}", False)
            if st.session_state.get(f"show_report_{id_t}", False):
                with st.form(key=f"form_report_{key_prefix}_{id_t}", clear_on_submit=True):
                    st.markdown("**Reporter ce trajet à :**")
                    cr1, cr2, cr3 = st.columns(3)
                    new_date_r = cr1.date_input("Nouvelle date", value=date.today(), key=f"rd_{key_prefix}_{id_t}")
                    heures_r = heures_list()
                    new_hd_r = cr2.selectbox("Heure debut", heures_r, index=heures_r.index(hd_actuel) if hd_actuel in heures_r else 0, key=f"rhd_{key_prefix}_{id_t}")
                    new_hf_r = cr3.selectbox("Heure fin", heures_r, index=heures_r.index(hf_actuel) if hf_actuel in heures_r else 4, key=f"rhf_{key_prefix}_{id_t}")
                    if st.form_submit_button("✅ Confirmer le report", type="primary"):
                        if ws:
                            for ri, r in enumerate(all_rows):
                                if str(r.get("id_trajet","")) == id_t:
                                    from datetime import datetime as _dt
                                    new_sem = f"S{_dt.combine(new_date_r, _dt.min.time()).isocalendar()[1]}-{new_date_r.year}"
                                    do_update_full(ws, ri, "Reporte", new_date_r, new_hd_r, new_hf_r,
                                                   cam_actuel, id_trajet=id_t)
                                    st.session_state[f"show_report_{id_t}"] = False
                                    st.success(f"Reporté au {new_date_r.strftime('%d/%m/%Y')} !"); st.rerun(); break
        else:
            # ── Menu Modifier/Supprimer normal ─────────────────────────────────
            with st.popover("⋮ Modifier / Supprimer"):
                st.markdown("**Modifier le trajet**")
                c1, c2 = st.columns(2)
                with c1:
                    new_stat = st.selectbox("Statut", STATUTS,
                        index=STATUTS.index(stat_actuel) if stat_actuel in STATUTS else 0,
                        key=f"pop_stat_{key_prefix}_{id_t}")
                    new_date = st.date_input("Date", value=date_actuelle,
                        key=f"pop_date_{key_prefix}_{id_t}")
                    new_hd   = st.selectbox("Heure debut", heures, index=idx_hd,
                        key=f"pop_hd_{key_prefix}_{id_t}")
                    new_hf   = st.selectbox("Heure fin", heures, index=idx_hf,
                        key=f"pop_hf_{key_prefix}_{id_t}")
                with c2:
                    new_cam  = st.selectbox("Vehicule", CAMIONS, index=idx_cam,
                        key=f"pop_cam_{key_prefix}_{id_t}")
                    type_actuel = str(row.get("type_trajet",""))
                    idx_type = TYPES_TRAJET.index(type_actuel) if type_actuel in TYPES_TRAJET else 0
                    new_type = st.selectbox("Type de trajet", TYPES_TRAJET, index=idx_type,
                        key=f"pop_type_{key_prefix}_{id_t}")
                    new_desc = st.text_input("Description / Objet du trajet",
                        value=str(row.get("description","") or ""),
                        key=f"pop_desc_{key_prefix}_{id_t}")
                    new_comment = st.text_area("Commentaire",
                        value=str(row.get("commentaire","") or ""),
                        key=f"pop_com_{key_prefix}_{id_t}", height=80)
                new_adresse = st.text_input("Adresse",
                    value=adresse_act,
                    key=f"pop_adr_{key_prefix}_{id_t}")
                c_ok, c_del = st.columns(2)
                with c_ok:
                    if st.button("✅ Valider", key=f"pop_ok_{key_prefix}_{id_t}",
                                 use_container_width=True, type="primary"):
                        if ws:
                            for ri, r in enumerate(all_rows):
                                if str(r.get("id_trajet","")) == id_t:
                                    do_update_full(ws, ri, new_stat, new_date, new_hd, new_hf,
                                                   new_cam, new_type, new_comment, new_desc, new_adresse,
                                                   id_trajet=str(r.get("id_trajet","")))
                                    st.success("Mis a jour !"); st.rerun(); break
                with c_del:
                    if st.button("🗑️ Supprimer", key=f"pop_del_{key_prefix}_{id_t}",
                                 use_container_width=True):
                        if ws:
                            for ri, r in enumerate(all_rows):
                                if str(r.get("id_trajet","")) == id_t:
                                    do_delete_trajet(ws, ri, id_trajet=str(r.get("id_trajet","")))
                                    st.success("Supprime !"); st.rerun(); break

def form_planif_rapide(affaire, ouvrage, id_tache, key_suffix=""):
    semaines=get_semaines(); sem_def=sem_courante()
    idx_s=semaines.index(sem_def) if sem_def in semaines else 2
    heures=heures_list(); idx_8=heures.index("08:00") if "08:00" in heures else 0; idx_10=heures.index("10:00") if "10:00" in heures else 4
    with st.form(key=f"form_rapide_{key_suffix}",clear_on_submit=True):
        st.markdown(f"### \U0001f3d7\ufe0f {affaire}"); st.markdown(f"**Ouvrage :** {ouvrage}"); st.markdown("---")
        c1,c2=st.columns(2)
        with c1: semaine=st.selectbox("Semaine",semaines,index=idx_s,key=f"sem_{key_suffix}")
        with c2: camion=st.selectbox("Vehicule",CAMIONS,key=f"cam_{key_suffix}")
        dates_sem=semaine_to_dates(semaine); opts_dates=[fr_date_label(d) for d in dates_sem]
        c3,c4=st.columns(2)
        with c3: date_str=st.selectbox("Jour",opts_dates,key=f"day_{key_suffix}")
        with c4: destination=st.selectbox("Destination",DESTINATIONS,key=f"dest_{key_suffix}")
        c5,c6=st.columns(2)
        with c5: heure_debut=st.selectbox("Heure debut",heures,index=idx_8,key=f"hd_{key_suffix}")
        with c6: heure_fin=st.selectbox("Heure fin",heures,index=idx_10,key=f"hf_{key_suffix}")
        cl1,cl2=st.columns(2)
        with cl1:
            lieu_depart=st.selectbox("Lieu de depart",LIEUX_DEPART,key=f"ldep_{key_suffix}")
            lieu_depart_autre=st.text_input("Preciser le depart",key=f"ldep_a_{key_suffix}") if lieu_depart=="Autre" else ""
        with cl2:
            lieu_arrivee=st.selectbox("Lieu d arrivee",LIEUX_ARRIVEE,key=f"larr_{key_suffix}")
            lieu_arrivee_autre=st.text_input("Preciser l arrivee",key=f"larr_a_{key_suffix}") if lieu_arrivee=="Autre" else ""
        nom_chantier=st.text_input("Nom du chantier",key=f"ch_{key_suffix}") if destination=="Chantier" else ""
        fournisseur_sel=st.selectbox("Fournisseur (optionnel)",list(FOURNISSEURS.keys()),key=f"fourn_{key_suffix}")
        if fournisseur_sel != "— Saisie manuelle —":
            adr_default = FOURNISSEURS[fournisseur_sel]["adresse"]
            tel_default = FOURNISSEURS[fournisseur_sel]["tel"]
        else:
            adr_default = ""; tel_default = ""
        adresse=st.text_input("Adresse",value=adr_default,key=f"adr_{key_suffix}")
        contact_nom=st.text_input("Contact sur place",key=f"cnt_{key_suffix}")
        contact_tel=st.text_input("Telephone",key=f"tel_{key_suffix}")
        commentaire=st.text_area("Commentaire",height=60,key=f"com_{key_suffix}")
        submitted=st.form_submit_button("Enregistrer la livraison",type="primary",use_container_width=True)
    if submitted:
        if st.session_state.get("sans_date_cb", False):
            row_att = [str(uuid.uuid4())[:8], type_trajet_pre, affaire, ouvrage, lieu_depart, lieu_arrivee,
                       description or f"Livraison {ouvrage}", adresse, contact_nom, contact_tel, camion, commentaire, str(date.today())]
            try:
                save_attente(row_att)
                st.success(f"Trajet enregistre en attente de date : {description or ouvrage}")
                st.snow(); st.rerun()
            except Exception as e: st.error(f"Erreur : {e}")
        else:
            date_liv=""
            if dates_sem and date_str:
                try: idx_d=opts_dates.index(date_str); date_liv=dates_sem[idx_d].strftime("%Y-%m-%d")
                except: date_liv=""
            row=[str(uuid.uuid4())[:8],"Livraison ouvrage",id_tache,affaire,ouvrage,lieu_depart,lieu_depart_autre,lieu_arrivee,lieu_arrivee_autre,destination,nom_chantier,f"Livraison {ouvrage}",adresse,contact_nom,contact_tel,date_liv,semaine,heure_debut,heure_fin,camion,"Planifie",commentaire]
            try: save_trajet(row); st.session_state["last_sync"]=None; st.success(f"Livraison planifiee : {ouvrage} le {date_str}"); st.snow(); st.rerun()
            except Exception as e: st.error(f"Erreur : {e}")

def generate_day_pdf(date_str, trajets):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, HRFlowable, KeepTogether)
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
    import io, datetime as dt2

    FONT_N = "Helvetica"
    FONT_B = "Helvetica-Bold"

    try:    d = dt2.date.fromisoformat(date_str)
    except: d = dt2.date.today()

    MOIS_FR  = {1:"janvier",2:"fevrier",3:"mars",4:"avril",5:"mai",6:"juin",
                7:"juillet",8:"aout",9:"septembre",10:"octobre",11:"novembre",12:"decembre"}
    jour_label = f"{JOURS_FR2[d.weekday()]} {d.day} {MOIS_FR[d.month]} {d.year}"

    ORANGE = colors.HexColor("#f97316")
    LIGHT  = colors.HexColor("#f8fafc")
    BORDER = colors.HexColor("#e2e8f0")
    WHITE  = colors.white

    # Couleurs camions dans PDF
    PDF_CAM_COLORS = {
        "Camion Denjean":    ("#1a2340", "#e0e7ff"),
        "Camion poseur":     ("#15803d", "#dcfce7"),
        "Camion Agenov":     ("#b45309", "#fef3c7"),
        "Camion autre Semi": ("#7c3aed", "#ede9fe"),
        "Camion Kangoo":     ("#dc2626", "#fee2e2"),
    }
    PDF_CAM_DEFAULT = ("#6b7280", "#f3f4f6")

    TYPE_COLORS = {
        "Livraison ouvrage":     colors.HexColor("#1e40af"),
        "Enlevement / Collecte": colors.HexColor("#6d28d9"),
        "Livraison autre":       colors.HexColor("#ea580c"),
        "Trajet divers":         colors.HexColor("#475569"),
    }
    TYPE_LIGHT = {
        "Livraison ouvrage":     colors.HexColor("#dbeafe"),
        "Enlevement / Collecte": colors.HexColor("#ede9fe"),
        "Livraison autre":       colors.HexColor("#ffedd5"),
        "Trajet divers":         colors.HexColor("#f1f5f9"),
    }
    STATUT_COLORS = {
        "Planifie": ("#1d4ed8", "#dbeafe"),
        "Livre":    ("#15803d", "#dcfce7"),
        "Reporte":  ("#dc2626", "#fee2e2"),
    }
    TYPE_LABEL = {
        "Livraison ouvrage":     "LIVRAISON",
        "Enlevement / Collecte": "ENLEVEMENT",
        "Livraison autre":       "LIVRAISON",
        "Trajet divers":         "TRAJET",
    }

    def p(txt, bold=False, size=10, color="#1c1c1c", align=TA_LEFT):
        fn = FONT_B if bold else FONT_N
        return Paragraph(str(txt), ParagraphStyle(
            "_", fontName=fn, fontSize=size,
            textColor=colors.HexColor(color), alignment=align, leading=size*1.4
        ))

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=1.8*cm, rightMargin=1.8*cm,
                            topMargin=1.5*cm,  bottomMargin=1.5*cm)
    story = []

    hdr = Table([[
        p("Denjean", bold=True, size=26, color="#f97316"),
        Table([[p("Planning des livraisons", bold=True, size=15)],
               [p(jour_label, bold=True, size=12, color="#f97316")]],
              colWidths=[10*cm]),
        p(f"Imprime le {dt2.date.today().strftime('%d/%m/%Y')}", size=8, color="#9ca3af", align=TA_RIGHT),
    ]], colWidths=[4*cm, 10*cm, 4*cm])
    hdr.setStyle(TableStyle([
        ("VALIGN",       (0,0),(-1,-1), "MIDDLE"),
        ("LINEBELOW",    (0,0),(-1,0),  3, ORANGE),
        ("BOTTOMPADDING",(0,0),(-1,0),  10),
    ]))
    story.append(hdr)
    story.append(Spacer(1, 0.4*cm))

    # Legende camions dans le PDF
    leg_data = [[]]
    for cam_name, (cdark, clight) in PDF_CAM_COLORS.items():
        badge = Table([[p(cam_name, bold=True, size=7, color="#ffffff")]], colWidths=[3.2*cm])
        badge.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,-1),colors.HexColor(cdark)),
            ("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),3),
            ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
        ]))
        leg_data[0].append(badge)
    leg_table = Table(leg_data, colWidths=[3.4*cm]*5)
    leg_table.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),2)]))
    story.append(leg_table)
    story.append(Spacer(1, 0.4*cm))

    nb = len(trajets)
    recap = Table([[p(f"{nb} trajet(s) planifie(s)", bold=True, size=10)]], colWidths=[18*cm])
    recap.setStyle(TableStyle([
        ("BACKGROUND",   (0,0),(-1,-1), LIGHT),
        ("TOPPADDING",   (0,0),(-1,-1), 7),
        ("BOTTOMPADDING",(0,0),(-1,-1), 7),
        ("LEFTPADDING",  (0,0),(-1,-1), 12),
        ("LINEBELOW",    (0,0),(-1,-1), 0.5, BORDER),
    ]))
    story.append(recap)
    story.append(Spacer(1, 0.5*cm))

    if not trajets:
        story.append(p("Aucun trajet planifie pour cette journee.", size=12, color="#9ca3af", align=TA_CENTER))
    else:
        for t in trajets:
            typ     = str(t.get("type_trajet","Trajet divers"))
            desc    = str(t.get("description","") or t.get("ouvrage","") or "")
            hd      = str(t.get("heure_debut",""))
            hf      = str(t.get("heure_fin",""))
            cam     = str(t.get("camion",""))
            adr     = str(t.get("adresse",""))
            cnt     = str(t.get("contact_nom",""))
            tel     = str(t.get("contact_tel",""))
            stat    = str(t.get("statut","Planifie"))
            affaire = str(t.get("affaire",""))
            ouvrage = str(t.get("ouvrage",""))
            l_dep   = str(t.get("lieu_depart",""))
            l_dep_a = str(t.get("lieu_depart_autre",""))
            l_arr   = str(t.get("lieu_arrivee",""))
            l_arr_a = str(t.get("lieu_arrivee_autre",""))
            comm    = str(t.get("commentaire",""))
            lieu_dep = l_dep_a if l_dep=="Autre" and l_dep_a else l_dep
            lieu_arr = l_arr_a if l_arr=="Autre" and l_arr_a else l_arr

            # Couleur camion pour ce trajet
            cam_dark_hex, cam_light_hex = PDF_CAM_COLORS.get(cam, PDF_CAM_DEFAULT)
            cam_dark_c  = colors.HexColor(cam_dark_hex)
            cam_light_c = colors.HexColor(cam_light_hex)

            tc  = TYPE_COLORS.get(typ, colors.HexColor("#475569"))
            tlc = TYPE_LIGHT.get(typ, LIGHT)
            sc_hex, slc_hex = STATUT_COLORS.get(stat, ("#1d4ed8","#dbeafe"))
            typ_lbl = TYPE_LABEL.get(typ, "TRAJET")

            badge_typ = Table([[p(typ_lbl, bold=True, size=8, color="#ffffff")]], colWidths=[2.6*cm])
            badge_typ.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),tc),
                ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
                ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),8)]))

            badge_stat = Table([[p(stat.upper(), bold=True, size=8, color=sc_hex)]], colWidths=[2.4*cm])
            badge_stat.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor(slc_hex)),
                ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
                ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),8)]))

            # Badge camion colore
            badge_cam = Table([[p(cam, bold=True, size=8, color="#ffffff")]], colWidths=[3.8*cm])
            badge_cam.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),cam_dark_c),
                ("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4),
                ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),8)]))

            titre_row = Table([[
                p(f"{hd}  ->  {hf}", bold=True, size=15),
                badge_typ, badge_stat, badge_cam,
            ]], colWidths=[4*cm, 2.8*cm, 2.6*cm, 4.1*cm])
            titre_row.setStyle(TableStyle([
                ("VALIGN",       (0,0),(-1,-1),"MIDDLE"),
                ("BACKGROUND",   (0,0),(-1,-1), cam_light_c),
                ("TOPPADDING",   (0,0),(-1,-1), 12),
                ("BOTTOMPADDING",(0,0),(-1,-1), 12),
                ("LEFTPADDING",  (0,0),(-1,-1), 14),
                ("RIGHTPADDING", (0,0),(-1,-1), 8),
            ]))

            def field_row(label, value, vsize=10):
                return [p(label, size=8, color="#9ca3af"), p(value, bold=True, size=vsize)]

            body_rows = []
            if desc:    body_rows.append(field_row("OBJET DU TRAJET", desc, 11))
            if affaire or ouvrage:
                val = f"{affaire}  -  {ouvrage}" if affaire and ouvrage else affaire or ouvrage
                body_rows.append(field_row("CHANTIER / OUVRAGE", val))
            if lieu_dep or lieu_arr:
                ts = f"{lieu_dep}  ->  {lieu_arr}" if lieu_dep and lieu_arr else lieu_dep or lieu_arr
                body_rows.append(field_row("TRAJET", ts))
            if adr:     body_rows.append(field_row("ADRESSE", adr))
            if cnt or tel: body_rows.append(field_row("CONTACT", f"{cnt}   {tel}".strip()))
            if comm:    body_rows.append(field_row("NOTE", comm, 9))

            if body_rows:
                body_table = Table(body_rows, colWidths=[4*cm, 12.5*cm])
                body_table.setStyle(TableStyle([
                    ("VALIGN",       (0,0),(-1,-1),"TOP"),
                    ("TOPPADDING",   (0,0),(-1,-1), 6),
                    ("BOTTOMPADDING",(0,0),(-1,-1), 6),
                    ("LEFTPADDING",  (0,0),(-1,-1), 14),
                    ("LINEBELOW",    (0,0),(-1,-2), 0.3, BORDER),
                ]))
                body_wrap = Table([[body_table]], colWidths=[18*cm])
                body_wrap.setStyle(TableStyle([
                    ("BACKGROUND",   (0,0),(-1,-1), WHITE),
                    ("TOPPADDING",   (0,0),(-1,-1), 2),
                    ("BOTTOMPADDING",(0,0),(-1,-1), 6),
                ]))
            else:
                body_wrap = Spacer(1, 0.3*cm)

            card = Table([[titre_row],[body_wrap]], colWidths=[18*cm])
            card.setStyle(TableStyle([
                ("LINEBEFORE", (0,0),(0,-1), 5, cam_dark_c),
                ("LINEABOVE",  (0,0),(-1,0), 0.5, BORDER),
                ("LINEBELOW",  (0,-1),(-1,-1), 0.5, BORDER),
                ("LINEAFTER",  (0,0),(-1,-1), 0.5, BORDER),
            ]))
            story.append(KeepTogether([card]))
            story.append(Spacer(1, 0.5*cm))

    story.append(Spacer(1, 0.3*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER))
    story.append(Spacer(1, 0.15*cm))
    story.append(p(f"Denjean - Artisan du Metal   .   {jour_label}   .   {nb} trajet(s)",
                   size=8, color="#9ca3af", align=TA_CENTER))
    doc.build(story)
    buf.seek(0)
    return buf.read()


def onglet_fournisseurs():
    st.markdown("### 🏭 Répertoire fournisseurs")
    import urllib.parse
    recherche = st.text_input("🔍 Rechercher un fournisseur", placeholder="Nom, ville, adresse...")
    fournisseurs_list = {k: v for k, v in FOURNISSEURS.items() if k != "— Saisie manuelle —"}
    if recherche:
        fournisseurs_list = {k: v for k, v in fournisseurs_list.items()
                             if recherche.lower() in k.lower() or recherche.lower() in v["adresse"].lower()}
    if not fournisseurs_list:
        st.info("Aucun fournisseur trouvé.")
        return
    for nom, info in fournisseurs_list.items():
        adr = info["adresse"]; tel = info["tel"]
        adr_enc = urllib.parse.quote(adr)
        maps_link = f'<a href="geo:0,0?q={adr_enc}" style="color:#f97316;font-weight:600;text-decoration:none;">🗺️ Maps</a>'
        waze_link = f'<a href="waze://?q={adr_enc}&navigate=yes" style="color:#00bcd4;font-weight:600;text-decoration:none;">🚗 Waze</a>'
        tel_link  = f'<a href="tel:{tel.replace(" ","")}" style="color:#1a2340;text-decoration:none;">📞 {tel}</a>' if tel else ""
        st.markdown(f"""<div class="card" style="border-left-color:#f97316;margin-bottom:6px;">
            <div style="font-weight:700;font-size:1rem;color:#1a2340;margin-bottom:4px;">🏭 {nom}</div>
            <div style="font-size:0.85rem;color:#555;line-height:2;">
                📌 {adr} &nbsp;&nbsp; {maps_link} &nbsp; {waze_link}<br>
                {tel_link}
            </div></div>""", unsafe_allow_html=True)

def check_auth():
    if "auth" not in st.session_state: st.session_state.auth=False
    if not st.session_state.auth:
        st.markdown("""<div style='max-width:380px;margin:80px auto;background:white;border-radius:14px;padding:40px;box-shadow:0 8px 32px rgba(0,0,0,0.12);text-align:center;'>
          <div style='font-size:0.65rem;letter-spacing:0.18em;text-transform:uppercase;color:#9ca3af;margin-bottom:4px;'>Artisan du Metal</div>
          <div style='font-size:2.4rem;font-weight:900;color:#1c1c1c;letter-spacing:-0.04em;line-height:1;'>Denjean</div>
          <div style='width:40px;height:3px;background:#f97316;margin:10px auto 20px auto;border-radius:2px;'></div>
          <div style='font-size:0.85rem;color:#6b7280;margin-bottom:24px;'>Planning Livraisons</div>
        </div>""",unsafe_allow_html=True)
        col1,col2,col3=st.columns([1,2,1])
        with col2:
            pwd=st.text_input("Mot de passe",type="password",label_visibility="collapsed",placeholder="Mot de passe")
            if st.button("Connexion",use_container_width=True,type="primary"):
                if pwd==MOT_DE_PASSE: st.session_state.auth=True; st.rerun()
                else: st.error("Mot de passe incorrect")
        st.stop()

def onglet_dashboard(df):
    today=date.today(); sem=sem_courante()
    df_sem=df[df["semaine"]==sem] if not df.empty and "semaine" in df.columns else pd.DataFrame()
    if not df.empty:
        df["_depasse"]=df.apply(is_depasse,axis=1)
        df_actifs=df[~df["_depasse"]].copy(); df_archive=df[df["_depasse"]].copy()
    else: df_actifs=df_archive=pd.DataFrame()
    total=len(df_actifs) if not df_actifs.empty else 0
    planifies=int((df_actifs["statut"]=="Planifie").sum()) if not df_actifs.empty and "statut" in df_actifs.columns else 0
    livres=int((df["statut"]=="Livre").sum()) if not df.empty and "statut" in df.columns else 0
    c1,c2,c3,c4=st.columns(4)
    for col,num,label in [(c1,total,"Trajets actifs"),(c2,len(df_sem),"Cette semaine"),(c3,planifies,"Planifies"),(c4,livres,"Livres total")]:
        with col: st.markdown(f'<div class="stat-card"><div class="stat-num">{num}</div><div class="stat-label">{label}</div></div>',unsafe_allow_html=True)
    st.markdown("---")
    st.markdown(legende_camions_html(), unsafe_allow_html=True)
    ws=get_ws("livraisons"); all_rows=load_livraisons().to_dict("records")

    # ── Alerte Christophe avant 7h30 ──────────────────────────────────────────
    if not df_actifs.empty and "heure_debut" in df_actifs.columns and "camion" in df_actifs.columns:
        df_chris = df_actifs[
            (df_actifs["camion"].str.contains("Denjean", case=False, na=False) |
             df_actifs["camion"].str.contains("Christophe", case=False, na=False) |
             df_actifs["commentaire"].str.contains("Christophe", case=False, na=False)) &
            df_actifs["heure_debut"].apply(lambda h: _parse_h(str(h)) < "07:30") &
            df_actifs["date_livraison"].notna() &
            (df_actifs["date_livraison"].dt.date >= today)
        ].copy()
        if not df_chris.empty:
            st.markdown("---")
            for _, row_c in df_chris.iterrows():
                d_c = row_c["date_livraison"]
                d_label = fr_date_label(d_c.date()) if pd.notna(d_c) else "?"
                hd_c = str(row_c.get("heure_debut", ""))
                desc_c = str(row_c.get("description", "") or row_c.get("ouvrage", "") or "")
                st.markdown(
                    f'''<div style="background:#fff3cd;border-left:5px solid #f97316;border-radius:8px;
                    padding:12px 16px;margin-bottom:8px;font-size:0.95rem;">
                    ⏰ <strong>Attention — Christophe démarre à {hd_c}</strong> le <strong>{d_label}</strong>
                    (avant 7h30) &nbsp;·&nbsp; {html_lib.escape(desc_c)}
                    </div>''', unsafe_allow_html=True)

    st.markdown("### \U0001f7e2 Ouvrages termines \u2014 prets a expedier")
    taches_df=load_taches_terminees()
    if not taches_df.empty:
        ids_planifies=set(df["id_tache"].astype(str).tolist()) if not df.empty and "id_tache" in df.columns else set()
        col_id=next((c for c in taches_df.columns if c in ["id","id_tache","numero"]),None)
        taches_non_planifiees=[]; taches_planifiees=[]
        for _,t in taches_df.iterrows():
            tid=str(t.get(col_id,"")) if col_id else ""
            (taches_planifiees if tid and tid in ids_planifies else taches_non_planifiees).append(t)
        # Charger les ids exclus (pas de livraison)
        sl_list = load_sans_livraison()
        ids_sans_liv = {str(r.get("id_tache","")) for r in sl_list if r.get("id_tache")}
        # Charger les ids expédiés (supprimés de la liste)
        exp_list = load_expedies()
        ids_expedies = {str(r.get("id_tache","")) for r in exp_list if r.get("id_tache")}
        # Filtrer : exclure ceux marqués "pas de livraison" ET ceux expédiés
        def _get_id(t, col):
            """Récupère l'id d'une Series pandas ou d'un dict de façon fiable."""
            if col is None: return ""
            try:
                val = t[col] if hasattr(t, "__getitem__") else t.get(col, "")
                return "" if (val is None or (isinstance(val, float) and __import__("math").isnan(val))) else str(val).strip()
            except Exception: return ""

        taches_affichees = [t for t in taches_non_planifiees if _get_id(t, col_id) not in ids_sans_liv and _get_id(t, col_id) not in ids_expedies]
        taches_exclues   = [t for t in taches_non_planifiees if _get_id(t, col_id) in ids_sans_liv and _get_id(t, col_id) != ""]
        taches_exp_list  = [t for t in taches_non_planifiees if _get_id(t, col_id) in ids_expedies and _get_id(t, col_id) != ""]
        nb_att = len(taches_affichees)
        label_exp = f"\U0001f7e2 {nb_att} ouvrage(s) prêts à expédier" if nb_att else "\u2705 Tous les ouvrages ont une livraison planifiée"
        with st.expander(label_exp, expanded=(nb_att > 0)):
          if not taches_affichees: st.success("Tous les ouvrages termines ont une livraison planifiee \u2713")
          else:
            for t in taches_affichees:
                  affaire=str(t.get("chantier",t.get("affaire",""))); ouvrage=str(t.get("ouvrage",t.get("designation","")))
                  personne=str(t.get("personne","")); id_tache=_get_id(t, col_id)
                  key_suf=f"{affaire}_{ouvrage}_{id_tache}".replace(" ","_")
                  col_info,col_btn,col_excl,col_exp=st.columns([6,2,2,2])
                  with col_info:
                      chantier_label = str(t.get("chantier", t.get("affaire", "")))
                      titre_ouvrage = f"{chantier_label} — {ouvrage}" if chantier_label else ouvrage
                      st.markdown(f'<div class="ouvrage-card"><div><div class="ouvrage-label">\U0001f4e6 {titre_ouvrage}</div><div class="ouvrage-sub">\U0001f477 {personne}</div></div></div>',unsafe_allow_html=True)
                  with col_btn:
                      if st.button("Planifier \u2192",key=f"btn_planif_{key_suf}",use_container_width=True,type="primary"):
                          st.session_state[f"open_form_{key_suf}"]=True
                  with col_excl:
                      if st.button("\u2716 Pas de livraison",key=f"btn_excl_{key_suf}",use_container_width=True):
                          try:
                              save_sans_livraison(id_tache, affaire, ouvrage, personne)
                              st.success(f"{ouvrage} exclu de la liste."); st.rerun()
                          except Exception as e: st.error(f"Erreur : {e}")
                  with col_exp:
                      if st.button("\u2705 Expédie",key=f"btn_exp_{key_suf}",use_container_width=True):
                          try:
                              save_expedie(id_tache, affaire, ouvrage, personne)
                              st.success(f"{ouvrage} marqué comme expédié !"); st.rerun()
                          except Exception as e: st.error(f"Erreur : {e}")
                  if st.session_state.get(f"open_form_{key_suf}",False):
                      with st.container(): form_planif_rapide(affaire,ouvrage,id_tache,key_suffix=key_suf)
        if taches_planifiees:
            with st.expander(f"\u2713 {len(taches_planifiees)} ouvrage(s) deja planifie(s)"):
                for t in taches_planifiees: st.markdown(f"- \U0001f535 **{t.get('ouvrage',t.get('designation',''))}** \u2014 {t.get('affaire','')}")
        # Section ouvrages exclus (réactivation possible)
        if taches_exclues or sl_list:
            with st.expander(f"\u2716 {len(taches_exclues)} ouvrage(s) sans livraison"):
                for t in taches_exclues:
                    affaire_e=str(t.get("chantier",t.get("affaire",""))); ouvrage_e=str(t.get("ouvrage",t.get("designation","")))
                    id_tache_e=_get_id(t, col_id)
                    id_sl = next((str(r.get("id_sl","")) for r in sl_list if str(r.get("id_tache",""))==id_tache_e), None)
                    key_e=f"reac_{id_tache_e}".replace(" ","_")
                    titre_e = f"{affaire_e} — {ouvrage_e}" if affaire_e else ouvrage_e
                    c1e,c2e=st.columns([8,2])
                    with c1e: st.markdown(f"\U0001f6ab **{titre_e}**")
                    with c2e:
                        if st.button("\u21ba Reactiver",key=key_e,use_container_width=True):
                            if id_sl:
                                try: delete_sans_livraison(id_sl); st.success(f"{ouvrage_e} reactivé !"); st.rerun()
                                except Exception as e: st.error(f"Erreur : {e}")
                            else: st.warning("ID introuvable, rafraichis la page.")
        if taches_exp_list:
            with st.expander(f"\u2705 {len(taches_exp_list)} ouvrage(s) expédié(s) — archivés"):
                for t in taches_exp_list:
                    affaire_x=str(t.get("chantier",t.get("affaire",""))); ouvrage_x=str(t.get("ouvrage",t.get("designation","")))
                    id_tache_x=_get_id(t, col_id)
                    id_exp_x = next((str(r.get("id_exp","")) for r in exp_list if str(r.get("id_tache",""))==id_tache_x), None)
                    key_x=f"reac_exp_{id_tache_x}".replace(" ","_")
                    titre_x = f"{affaire_x} — {ouvrage_x}" if affaire_x else ouvrage_x
                    c1x,c2x=st.columns([8,2])
                    with c1x: st.markdown(f"\U0001f7e2 **{titre_x}**")
                    with c2x:
                        if st.button("\u21ba Remettre",key=key_x,use_container_width=True):
                            if id_exp_x:
                                try: delete_expedie(id_exp_x); st.success(f"{ouvrage_x} remis dans la liste."); st.rerun()
                                except Exception as e: st.error(f"Erreur : {e}")
                            else: st.warning("ID introuvable, rafraichis la page.")
    else: st.info("Aucun ouvrage marque Termine dans le planning atelier.")
    alertes = load_alertes()
    today_str = str(date.today())
    alertes_today = [a for a in alertes if str(a.get("date_alerte","")) >= today_str]
    if alertes_today:
        st.markdown("---")
        st.markdown("### \u26a0\ufe0f Alertes chauffeurs")
        for a in sorted(alertes_today, key=lambda x: x.get("date_alerte","")):
            hd = str(a.get("heure_debut","")); hf = str(a.get("heure_fin",""))
            plage = f"{hd} -> {hf}" if hd and hf else hd or ""
            c1, c2 = st.columns([10, 1])
            with c1:
                st.markdown(f'''<div class="alerte-card"><div class="alerte-titre">\u26a0\ufe0f {html_lib.escape(str(a.get("chauffeur","")))} \u2014 {html_lib.escape(str(a.get("type_alerte","")))} \u2014 {html_lib.escape(str(a.get("date_alerte","")))}{" · " + plage if plage else ""}</div><div class="alerte-detail">{html_lib.escape(str(a.get("message","")))}</div></div>''', unsafe_allow_html=True)
            with c2:
                if st.button("\U0001f5d1", key=f"del_alerte_{a.get('id_alerte','')}"):
                    delete_alerte(a.get("id_alerte","")); st.rerun()
    attentes = load_attente()
    if attentes:
        st.markdown("---")
        st.markdown(f"### \U0001f550 Trajets en attente de date ({len(attentes)})")
        heures = heures_list(); idx_8 = heures.index("08:00") if "08:00" in heures else 0; idx_10 = heures.index("10:00") if "10:00" in heures else 4
        semaines = get_semaines(); sem_def = sem_courante(); idx_s = semaines.index(sem_def) if sem_def in semaines else 2
        for a in attentes:
            id_att = str(a.get("id_attente",""))
            c1, c2 = st.columns([8, 3])
            with c1:
                st.markdown(f'''<div class="attente-card"><div class="attente-titre">\U0001f550 {html_lib.escape(str(a.get("affaire","")))} \u2014 {a.get("ouvrage","") or a.get("description","")}</div><div class="attente-detail">\U0001f69b {a.get("camion","") or "Vehicule non defini"} &nbsp;|&nbsp; \U0001f4cd {html_lib.escape(str(a.get("lieu_depart","")))} -> {html_lib.escape(str(a.get("lieu_arrivee","")))}</div><div class="attente-detail">{html_lib.escape(str(a.get("commentaire","")))}</div></div>''', unsafe_allow_html=True)
            with c2:
                if st.button("\U0001f4c5 Planifier", key=f"plan_att_{id_att}", use_container_width=True, type="primary"):
                    st.session_state[f"open_plan_att_{id_att}"] = True
                if st.button("\u270f\ufe0f Modifier", key=f"mod_att_{id_att}", use_container_width=True):
                    st.session_state[f"open_mod_att_{id_att}"] = not st.session_state.get(f"open_mod_att_{id_att}", False)
                if st.button("\U0001f5d1 Supprimer", key=f"del_att_{id_att}", use_container_width=True):
                    delete_attente(id_att); st.rerun()
            if st.session_state.get(f"open_plan_att_{id_att}", False):
                with st.form(f"form_plan_att_{id_att}"):
                    pc1,pc2,pc3,pc4,pc5 = st.columns(5)
                    p_sem = pc1.selectbox("Semaine", semaines, index=idx_s, key=f"psem_{id_att}")
                    dates_p = semaine_to_dates(p_sem); opts_p = [fr_date_label(d) for d in dates_p]
                    p_day = pc2.selectbox("Jour", opts_p, key=f"pday_{id_att}")
                    p_hd  = pc3.selectbox("Heure debut", heures, index=idx_8, key=f"phd_{id_att}")
                    p_hf  = pc4.selectbox("Heure fin", heures, index=idx_10, key=f"phf_{id_att}")
                    p_cam = pc5.selectbox("Vehicule", CAMIONS, key=f"pcam_{id_att}")
                    if st.form_submit_button("Confirmer", type="primary", use_container_width=True):
                        try: idx_d = opts_p.index(p_day); date_liv = dates_p[idx_d]
                        except: date_liv = date.today()
                        planifier_depuis_attente(id_att, date_liv, p_sem, p_hd, p_hf, p_cam)
                        st.session_state.pop(f"open_plan_att_{id_att}", None)
                        st.success("Trajet planifie !"); st.rerun()
            if st.session_state.get(f"open_mod_att_{id_att}", False):
                with st.form(f"form_mod_att_{id_att}", clear_on_submit=False):
                    st.markdown("**✏️ Modifier ce trajet en attente**")
                    mc1, mc2 = st.columns(2)
                    m_type    = mc1.selectbox("Type de trajet", TYPES_TRAJET,
                                    index=TYPES_TRAJET.index(a.get("type_trajet","Livraison ouvrage")) if a.get("type_trajet") in TYPES_TRAJET else 0,
                                    key=f"mtype_{id_att}")
                    m_affaire = mc2.text_input("Affaire / Chantier", value=str(a.get("affaire","")), key=f"maff_{id_att}")
                    mc3, mc4 = st.columns(2)
                    m_ouvrage = mc3.text_input("Ouvrage / Description", value=str(a.get("ouvrage","") or a.get("description","")), key=f"mouv_{id_att}")
                    m_cam     = mc4.selectbox("Véhicule", CAMIONS,
                                    index=CAMIONS.index(a.get("camion","Camion Denjean")) if a.get("camion") in CAMIONS else 0,
                                    key=f"mcam_{id_att}")
                    mc5, mc6 = st.columns(2)
                    m_ldep    = mc5.selectbox("Lieu de départ", LIEUX_DEPART,
                                    index=LIEUX_DEPART.index(a.get("lieu_depart","Atelier")) if a.get("lieu_depart") in LIEUX_DEPART else 0,
                                    key=f"mldep_{id_att}")
                    m_larr    = mc6.selectbox("Lieu d'arrivée", LIEUX_ARRIVEE,
                                    index=LIEUX_ARRIVEE.index(a.get("lieu_arrivee","Chantier")) if a.get("lieu_arrivee") in LIEUX_ARRIVEE else 0,
                                    key=f"mlarr_{id_att}")
                    m_adresse = st.text_input("Adresse", value=str(a.get("adresse","")), key=f"madr_{id_att}")
                    mc7, mc8 = st.columns(2)
                    m_contact = mc7.text_input("Contact sur place", value=str(a.get("contact_nom","")), key=f"mcnt_{id_att}")
                    m_tel     = mc8.text_input("Téléphone", value=str(a.get("contact_tel","")), key=f"mtel_{id_att}")
                    m_comment = st.text_area("Commentaire", value=str(a.get("commentaire","")), height=60, key=f"mcom_{id_att}")
                    if st.form_submit_button("✅ Enregistrer les modifications", type="primary", use_container_width=True):
                        try:
                            update_attente(id_att, {
                                "type_trajet": m_type, "affaire": m_affaire,
                                "ouvrage": m_ouvrage, "camion": m_cam,
                                "lieu_depart": m_ldep, "lieu_arrivee": m_larr,
                                "adresse": m_adresse, "contact_nom": m_contact,
                                "contact_tel": m_tel, "commentaire": m_comment,
                            })
                            st.session_state.pop(f"open_mod_att_{id_att}", None)
                            st.success("Trajet mis à jour !"); st.rerun()
                        except Exception as e: st.error(f"Erreur : {e}")
        st.markdown("---"); st.markdown("### \U0001f4c5 Prochains trajets")
    if df_actifs.empty: st.info("Aucun trajet actif pour le moment.")
    else:
        if "date_livraison" in df_actifs.columns:
            _df_f = df_actifs[
                df_actifs["date_livraison"].notna() &
                (df_actifs["date_livraison"].dt.date >= today) &
                (df_actifs["statut"] != "Livre")
            ].copy()
            _df_f["_sort_h"] = _df_f["heure_debut"].apply(_parse_h)
            df_f = _df_f.sort_values(["date_livraison", "_sort_h"]).drop(columns=["_sort_h"]).reset_index(drop=True)
        else:
            df_f = pd.DataFrame()
        if df_f.empty: st.info("Aucun trajet a venir.")
        else:
            prev_date=None
            for _,row in df_f.head(10).iterrows():
                d=row["date_livraison"]
                if pd.notna(d):
                    d_str=fr_date_label(d)
                    if d_str!=prev_date: st.markdown(f"**{d_str}**"); prev_date=d_str
                trajet_avec_menu(row,ws,all_rows,key_prefix="dash")
    st.markdown("---"); st.markdown("### \U0001f4ca Repartition par type")
    if not df.empty and "type_trajet" in df.columns:
        counts=df["type_trajet"].value_counts(); cols=st.columns(max(len(counts),1))
        for i,(typ,cnt) in enumerate(counts.items()):
            with cols[i]: st.markdown(f'<div class="stat-card"><div style="font-size:1.5rem;">{TYPE_EMOJI.get(typ,"\u26ab")}</div><div class="stat-num" style="font-size:1.5rem;">{cnt}</div><div class="stat-label">{typ}</div></div>',unsafe_allow_html=True)
    st.markdown("---")
    with st.expander(f"\U0001f4c2 Archives ({len(df_archive) if not df_archive.empty else 0})"):
        if df_archive.empty: st.info("Aucun trajet archive.")
        else:
            # Grouper par mois/année, ordre décroissant, tout replié
            df_arch_s = df_archive.copy()
            df_arch_s["_date_parsed"] = pd.to_datetime(df_arch_s["date_livraison"], errors="coerce")
            df_arch_s["_mois_key"] = df_arch_s["_date_parsed"].apply(
                lambda d: d.strftime("%Y-%m") if pd.notna(d) else "0000-00"
            )
            MOIS_FR = ["Janvier","Février","Mars","Avril","Mai","Juin",
                       "Juillet","Août","Septembre","Octobre","Novembre","Décembre"]
            def mois_label(key):
                if key == "0000-00": return "Date inconnue"
                try:
                    y,m = key.split("-"); return f"{MOIS_FR[int(m)-1]} {y}"
                except: return key
            mois_keys = sorted(df_arch_s["_mois_key"].unique(), reverse=True)
            for mk in mois_keys:
                df_m = df_arch_s[df_arch_s["_mois_key"]==mk].sort_values("_date_parsed", ascending=False)
                label_m = f"📅 {mois_label(mk)} — {len(df_m)} trajet(s)"
                with st.expander(label_m, expanded=False):
                    for _,row in df_m.iterrows():
                        col_card,col_menu=st.columns([11,1])
                        with col_card: st.markdown(card_html(row,archive=True),unsafe_allow_html=True)
                        with col_menu:
                            id_t=str(row.get("id_trajet",""))
                            with st.popover("\u22ee"):
                                if st.button("\u21ba Remettre au planning",key=f"arch_replan_{id_t}",use_container_width=True,type="primary"):
                                    if ws:
                                        for ri,r in enumerate(all_rows):
                                            if str(r.get("id_trajet",""))==id_t:
                                                do_update_statut(ws,ri,"Planifie",id_trajet=id_t)
                                                st.success("Trajet remis au planning !"); st.rerun(); break
                                if st.button("\u270f\ufe0f Modifier",key=f"arch_mod_{id_t}",use_container_width=True):
                                    st.session_state[f"open_mod_arch_{id_t}"] = not st.session_state.get(f"open_mod_arch_{id_t}", False)
                                if st.button("Marquer Livre",key=f"arch_livre_{id_t}",use_container_width=True):
                                    if ws:
                                        for ri,r in enumerate(all_rows):
                                            if str(r.get("id_trajet",""))==id_t: do_update_statut(ws,ri,"Livre",id_trajet=id_t); st.success("Mis a jour !"); st.rerun(); break
                                if st.button("\U0001f5d1 Supprimer",key=f"arch_del_{id_t}",use_container_width=True):
                                    if ws:
                                        for ri,r in enumerate(all_rows):
                                            if str(r.get("id_trajet",""))==id_t: do_delete_trajet(ws,ri,id_trajet=id_t); st.success("Supprime !"); st.rerun(); break
                        if st.session_state.get(f"open_mod_arch_{id_t}", False):
                            id_t2 = id_t
                            row_d = row
                            try: date_arch = pd.to_datetime(row_d.get("date_livraison"), errors="coerce").date()
                            except: date_arch = date.today()
                            heures_a = heures_list()
                            hd_a = str(row_d.get("heure_debut","08:00")); hf_a = str(row_d.get("heure_fin","10:00"))
                            cam_a = str(row_d.get("camion","Camion Denjean")); typ_a = str(row_d.get("type_trajet","Livraison ouvrage"))
                            stat_a = str(row_d.get("statut","Planifie"))
                            with st.form(f"form_mod_arch_{id_t2}", clear_on_submit=False):
                                st.markdown(f"**\u270f\ufe0f Modifier le trajet archivé**")
                                fa1,fa2 = st.columns(2)
                                fa_stat = fa1.selectbox("Statut", STATUTS, index=STATUTS.index(stat_a) if stat_a in STATUTS else 0, key=f"fastat_{id_t2}")
                                fa_type = fa2.selectbox("Type", TYPES_TRAJET, index=TYPES_TRAJET.index(typ_a) if typ_a in TYPES_TRAJET else 0, key=f"fatype_{id_t2}")
                                fa3,fa4 = st.columns(2)
                                fa_date = fa3.date_input("Date", value=date_arch, key=f"fadate_{id_t2}")
                                fa_cam  = fa4.selectbox("Véhicule", CAMIONS, index=CAMIONS.index(cam_a) if cam_a in CAMIONS else 0, key=f"facam_{id_t2}")
                                fa5,fa6 = st.columns(2)
                                fa_hd   = fa5.selectbox("Heure début", heures_a, index=heures_a.index(hd_a) if hd_a in heures_a else 0, key=f"fahd_{id_t2}")
                                fa_hf   = fa6.selectbox("Heure fin",   heures_a, index=heures_a.index(hf_a) if hf_a in heures_a else 4, key=f"fahf_{id_t2}")
                                fa_desc = st.text_input("Description", value=str(row_d.get("description","") or ""), key=f"fadesc_{id_t2}")
                                fa_adr  = st.text_input("Adresse", value=str(row_d.get("adresse","") or ""), key=f"faadr_{id_t2}")
                                fa_com  = st.text_area("Commentaire", value=str(row_d.get("commentaire","") or ""), height=60, key=f"facom_{id_t2}")
                                if st.form_submit_button("\u2705 Enregistrer", type="primary", use_container_width=True):
                                    if ws:
                                        for ri,r in enumerate(all_rows):
                                            if str(r.get("id_trajet",""))==id_t2:
                                                do_update_full(ws,ri,fa_stat,fa_date,fa_hd,fa_hf,fa_cam,fa_type,fa_com,fa_desc,fa_adr,id_trajet=id_t2)
                                                st.session_state.pop(f"open_mod_arch_{id_t2}",None)
                                                st.success("Archive mis a jour !"); st.rerun(); break

def onglet_ajouter():
    st.markdown("### \u2795 Nouveau trajet")
    semaines=get_semaines(); sem_def=sem_courante(); idx_s=semaines.index(sem_def) if sem_def in semaines else 2
    heures=heures_list(); idx_8=heures.index("08:00") if "08:00" in heures else 0; idx_10=heures.index("10:00") if "10:00" in heures else 4
    c1,c2=st.columns(2)
    with c1: type_trajet_pre=st.selectbox("Type de trajet *",TYPES_TRAJET,key="type_trajet_sel")
    with c2: semaine=st.selectbox("Semaine *",semaines,index=idx_s,key="semaine_sel")
    affaire=ouvrage=id_tache=""
    source_mode="Saisie manuelle"
    if type_trajet_pre=="Livraison ouvrage":
        source_mode=st.radio("Source de l ouvrage",["Depuis le planning atelier","Saisie manuelle"],horizontal=True,key="source_mode_radio")
        if source_mode=="Depuis le planning atelier":
            taches_df=load_taches_terminees()
            if not taches_df.empty:
                opts_t=taches_df.apply(lambda r:f"{r.get('affaire','')} - {r.get('ouvrage',r.get('designation',''))}",axis=1).tolist()
                choix=st.selectbox("Ouvrage termine *",opts_t,key="ouvrage_termine_sel")
                rt=taches_df.iloc[opts_t.index(choix)]
                affaire=str(rt.get("affaire","")); ouvrage=str(rt.get("ouvrage",rt.get("designation",""))); id_tache=str(rt.get("id",rt.get("id_tache","")))
            else: st.warning("Aucun ouvrage marque Termine dans le planning atelier.")
    sans_date = st.checkbox("\U0001f4cb Trajet sans date (a planifier plus tard)", key="sans_date_cb")
    with st.form("form_trajet",clear_on_submit=True):
        dates_sem=semaine_to_dates(semaine); opts_dates=[fr_date_label(d) for d in dates_sem]
        c3,c4=st.columns(2)
        if not st.session_state.get("sans_date_cb", False):
            with c3: date_str=st.selectbox("Jour *",opts_dates) if opts_dates else st.text_input("Date")
            with c4: camion=st.selectbox("Vehicule *",CAMIONS)
            c5,c6=st.columns(2)
            with c5: heure_debut=st.selectbox("Heure debut",heures,index=idx_8)
            with c6: heure_fin=st.selectbox("Heure fin",heures,index=idx_10)
        else:
            with c3: camion=st.selectbox("Vehicule *",CAMIONS)
            with c4: st.info("\U0001f4cb Date a definir ulterieurement")
            date_str=""; heure_debut=""; heure_fin=""
        cl1,cl2=st.columns(2)
        with cl1:
            lieu_depart=st.selectbox("Lieu de depart *",LIEUX_DEPART)
            lieu_depart_autre=st.text_input("Preciser le lieu de depart") if lieu_depart=="Autre" else ""
        with cl2:
            lieu_arrivee=st.selectbox("Lieu d arrivee *",LIEUX_ARRIVEE)
            lieu_arrivee_autre=st.text_input("Preciser le lieu d arrivee") if lieu_arrivee=="Autre" else ""
        if type_trajet_pre=="Livraison ouvrage" and source_mode=="Saisie manuelle":
            cm1,cm2=st.columns(2)
            with cm1: affaire=st.text_input("Chantier / Affaire")
            with cm2: ouvrage=st.text_input("Ouvrage")
        description=st.text_input("Description / Objet du trajet *")
        fournisseur_aj=st.selectbox("Fournisseur (optionnel)",list(FOURNISSEURS.keys()),key="fourn_aj")
        if fournisseur_aj != "— Saisie manuelle —":
            adr_aj_default = FOURNISSEURS[fournisseur_aj]["adresse"]
            tel_aj_default = FOURNISSEURS[fournisseur_aj]["tel"]
        else:
            adr_aj_default = ""; tel_aj_default = ""
        adresse=st.text_input("Adresse",value=adr_aj_default)
        c7,c8=st.columns(2)
        with c7: contact_nom=st.text_input("Contact sur place")
        with c8: contact_tel=st.text_input("Telephone")
        destination=nom_chantier=""
        if type_trajet_pre in ["Livraison ouvrage","Livraison autre"]:
            c9,c10=st.columns(2)
            with c9: destination=st.selectbox("Destination",DESTINATIONS)
            with c10:
                if destination=="Chantier": nom_chantier=st.text_input("Nom du chantier")
        commentaire=st.text_area("Commentaire",height=70)
        submitted=st.form_submit_button("Enregistrer",type="primary",use_container_width=True)
    if submitted:
        if not description: st.error("La description est obligatoire."); return
        if st.session_state.get("sans_date_cb", False):
            row_att = [str(uuid.uuid4())[:8], type_trajet_pre, affaire, ouvrage, lieu_depart, lieu_arrivee,
                       description, adresse, contact_nom, contact_tel, camion, commentaire, str(date.today())]
            try:
                save_attente(row_att)
                st.success(f"Trajet enregistre en attente de date : {description}")
                st.snow(); st.rerun()
            except Exception as e: st.error(f"Erreur : {e}")
        else:
            date_liv=""
            if dates_sem and date_str:
                try: idx_d=opts_dates.index(date_str); date_liv=dates_sem[idx_d].strftime("%Y-%m-%d")
                except: date_liv=""
            row=[str(uuid.uuid4())[:8],type_trajet_pre,id_tache,affaire,ouvrage,lieu_depart,lieu_depart_autre,lieu_arrivee,lieu_arrivee_autre,destination,nom_chantier,description,adresse,contact_nom,contact_tel,date_liv,semaine,heure_debut,heure_fin,camion,"Planifie",commentaire]
            try: save_trajet(row); st.session_state["last_sync"]=None; st.success(f"Livraison planifiee le {date_str}"); st.snow(); st.rerun()
            except Exception as e: st.error(f"Erreur : {e}")

def onglet_calendrier(df):
    st.markdown("### \U0001f4c5 Calendrier de la semaine")
    semaines=get_semaines(); sem_def=sem_courante(); idx_def=semaines.index(sem_def) if sem_def in semaines else 2
    col_sel,_=st.columns([4,1])
    with col_sel: semaine=st.selectbox("Semaine",semaines,index=idx_def,label_visibility="collapsed")
    dates_sem=semaine_to_dates(semaine)
    if not dates_sem: st.error("Semaine invalide."); return
    today=date.today()
    df_sem=df[df["date_livraison"].dt.date.between(dates_sem[0],dates_sem[4])].copy() if not df.empty and "date_livraison" in df.columns else pd.DataFrame()
    if not df_sem.empty and "heure_debut" in df_sem.columns:
        df_sem["_sort_h_pre"] = df_sem["heure_debut"].apply(_parse_h)
        df_sem = df_sem.sort_values(["date_livraison","_sort_h_pre"]).drop(columns=["_sort_h_pre"]).reset_index(drop=True)
    nb=len(df_sem); d0=dates_sem[0].strftime("%d/%m/%Y"); d4=dates_sem[4].strftime("%d/%m/%Y")
    st.markdown(f'<div style="background:white;border-radius:10px;padding:12px 18px;margin-bottom:8px;border-left:5px solid #f97316;"><strong>Semaine {semaine}</strong> &nbsp;|&nbsp; {d0} au {d4} &nbsp;|&nbsp; <strong>{nb} trajet(s)</strong></div>',unsafe_allow_html=True)
    st.markdown(legende_camions_html(), unsafe_allow_html=True)
    cols=st.columns(5)
    for i,(col,d) in enumerate(zip(cols,dates_sem)):
        today_cls="col-jour-today" if d==today else ""
        if not df_sem.empty and "date_livraison" in df_sem.columns:
            df_jour = df_sem[df_sem["date_livraison"].dt.date==d].copy()
            df_jour["_sort_h"] = df_jour["heure_debut"].apply(_parse_h)
            df_jour = df_jour.sort_values("_sort_h").drop(columns=["_sort_h"]).reset_index(drop=True)
        else:
            df_jour = pd.DataFrame()
        with col:
            def _card_for_row(r):
                s = str(r.get("statut",""))
                if s == "Livre":
                    return f'<div style="background:#f0fdf4;border-left:4px solid #86efac;border-radius:8px;padding:8px 12px;margin-bottom:5px;opacity:0.8;"><span style="font-size:0.7rem;font-weight:600;color:#16a34a;">✅ EFFECTUE</span><br>' + card_html(r, archive=True) + '</div>'
                elif s == "Reporte":
                    return f'<div style="background:#fefce8;border-left:4px solid #fde047;border-radius:8px;padding:8px 12px;margin-bottom:5px;opacity:0.8;"><span style="font-size:0.7rem;font-weight:600;color:#854d0e;">🔄 REPORTE</span><br>' + card_html(r, archive=True) + '</div>'
                return card_html(r)
            cards="".join(_card_for_row(r) for _,r in df_jour.iterrows()) if not df_jour.empty else '<div class="day-vide">\u2014</div>'
            st.markdown(f'<div class="col-jour {today_cls}"><div class="col-jour-header">{JOURS_FR[i]}<br><span class="day-num">{d.day}</span><span style="font-size:0.75rem;color:#888;">{d.strftime("%b").capitalize()}</span></div>{cards}</div>',unsafe_allow_html=True)
            if not df_jour.empty:
                pdf_key = f"pdf_bytes_{d}"
                if st.button("\U0001f5a8\ufe0f PDF", key=f"pdf_btn_{d}", use_container_width=True,
                             help=f"Generer le PDF du {JOURS_FR[i]} {d.strftime('%d/%m/%Y')}"):
                    st.session_state[pdf_key] = generate_day_pdf(str(d), df_jour.to_dict("records"))
                if st.session_state.get(pdf_key):
                    st.download_button(
                        label="\u2b07\ufe0f Telecharger",
                        data=st.session_state[pdf_key],
                        file_name=f"livraisons_{JOURS_FR[i].lower()}_{d.strftime('%d-%m-%Y')}.pdf",
                        mime="application/pdf",
                        key=f"pdf_dl_{d}",
                        use_container_width=True,
                    )
    st.markdown("---"); st.markdown("### \U0001f4cb Detail de la semaine")
    if df_sem.empty: st.info("Aucun trajet cette semaine."); return
    ws=get_ws("livraisons"); all_rows=load_livraisons().to_dict("records")
    for i,d in enumerate(dates_sem):
        if not df_sem.empty and "date_livraison" in df_sem.columns:
            df_jour = df_sem[df_sem["date_livraison"].dt.date==d].copy()
            df_jour["_sort_h"] = df_jour["heure_debut"].apply(_parse_h)
            df_jour = df_jour.sort_values("_sort_h").drop(columns=["_sort_h"]).reset_index(drop=True)
        else:
            df_jour = pd.DataFrame()
        if df_jour.empty: continue
        st.markdown(f'<div class="bandeau-jour">{JOURS_FR[i]} {d.strftime("%d/%m/%Y")} &nbsp;\u2014&nbsp; {len(df_jour)} trajet(s)</div>',unsafe_allow_html=True)
        for _,row in df_jour.iterrows(): trajet_avec_menu(row,ws,all_rows,key_prefix=f"cal_{i}")

def onglet_alertes_attente():
    st.markdown("### \u26a0\ufe0f Alertes chauffeurs")
    with st.expander("\u2795 Ajouter une alerte", expanded=False):
        with st.form("form_alerte", clear_on_submit=True):
            c1,c2,c3 = st.columns(3)
            chauffeur   = c1.selectbox("Chauffeur", CHAUFFEURS)
            type_alerte = c2.selectbox("Type", TYPES_ALERTE)
            date_alerte = c3.date_input("Date", value=date.today())
            c4,c5 = st.columns(2)
            heure_debut = c4.selectbox("Heure debut (optionnel)", [""]+heures_list())
            heure_fin   = c5.selectbox("Heure fin (optionnel)",   [""]+heures_list())
            message = st.text_area("Message / precision", height=70)
            if st.form_submit_button("Enregistrer l alerte", type="primary", use_container_width=True):
                row = [str(uuid.uuid4())[:8], chauffeur, str(date_alerte), heure_debut, heure_fin, type_alerte, message]
                try: save_alerte(row); st.session_state["last_sync"]=None; st.success(f"Alerte enregistree pour {chauffeur} le {date_alerte} !"); st.rerun()
                except Exception as e: st.error(f"Erreur : {e}")
    alertes = load_alertes()
    if not alertes: st.info("Aucune alerte enregistree.")
    else:
        today_str = str(date.today())
        alertes_f = sorted([a for a in alertes if str(a.get("date_alerte","")) >= today_str], key=lambda x: x.get("date_alerte",""))
        alertes_p = sorted([a for a in alertes if str(a.get("date_alerte","")) < today_str],  key=lambda x: x.get("date_alerte",""), reverse=True)
        for a in alertes_f:
            hd = str(a.get("heure_debut","")); hf = str(a.get("heure_fin",""))
            plage = f"{hd} -> {hf}" if hd and hf else hd or ""
            c1,c2 = st.columns([10,1])
            with c1: st.markdown(f'''<div class="alerte-card"><div class="alerte-titre">\u26a0\ufe0f {html_lib.escape(str(a.get("chauffeur","")))} \u2014 {html_lib.escape(str(a.get("type_alerte","")))} \u2014 {html_lib.escape(str(a.get("date_alerte","")))}{" · " + plage if plage else ""}</div><div class="alerte-detail">{html_lib.escape(str(a.get("message","")))}</div></div>''', unsafe_allow_html=True)
            with c2:
                if st.button("\U0001f5d1", key=f"del_al2_{a.get('id_alerte','')}"):
                    delete_alerte(a.get("id_alerte","")); st.rerun()
        if alertes_p:
            with st.expander(f"\U0001f4c2 Alertes passees ({len(alertes_p)})"):
                for a in alertes_p:
                    c1,c2 = st.columns([10,1])
                    with c1: st.markdown(f'''<div class="archive-card"><strong>{html_lib.escape(str(a.get("chauffeur","")))} \u2014 {html_lib.escape(str(a.get("type_alerte","")))} \u2014 {html_lib.escape(str(a.get("date_alerte","")))}</strong><br><span style="font-size:0.8rem;color:#6b7280;">{html_lib.escape(str(a.get("message","")))}</span></div>''', unsafe_allow_html=True)
                    with c2:
                        if st.button("\U0001f5d1", key=f"del_alp_{a.get('id_alerte','')}"):
                            delete_alerte(a.get("id_alerte","")); st.rerun()



def main():
    check_auth()
    st.markdown('<div class="app-header"><div><div class="app-header-logo">Denjean</div><div class="app-header-sub-logo">Artisan du Metal</div></div><div style="width:2px;height:40px;background:#444;border-radius:1px;"></div><div><h1>\U0001f69b Planning Livraisons &amp; Tournees</h1><p>Gestion des livraisons et tournees</p></div></div>',unsafe_allow_html=True)
    init_livraisons()
    ensure_cache()
    col_r1, col_r2 = st.columns([8,2])
    with col_r2:
        last = st.session_state.get("last_sync")
        last_str = last.strftime("%H:%M:%S") if last else "—"
        if st.button(f"\U0001f504 Rafraichir (sync: {last_str})", use_container_width=True):
            _fetch_from_sheets()
            st.rerun()
    df=load_livraisons()
    tab1,tab2,tab3,tab4,tab5=st.tabs(["\U0001f3e0 Tableau de bord","\u2795 Ajouter un trajet","\U0001f4c5 Calendrier","\u26a0\ufe0f Alertes & Attente","\U0001f3ed Fournisseurs"])
    with tab1: onglet_dashboard(df)
    with tab2: onglet_ajouter()
    with tab3: onglet_calendrier(df)
    with tab4: onglet_alertes_attente()
    with tab5: onglet_fournisseurs()

if __name__ == "__main__":
    main()
