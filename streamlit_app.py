import streamlit as st
import pandas as pd
import requests
import html
import ast
import math
from datetime import datetime, date, timedelta
import time

st.set_page_config(page_title="Minecraft Server Portal", page_icon="⛏️", layout="wide")

# ─── AUTO-REFRESH CONFIGURATION ──────────────────────────────────
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()

# ─── THEME: DEEPSLATE / LIGHT MODE ────────────────────────────────
# The switch lives in the sidebar and persists for the current session.
if "light_mode" not in st.session_state:
    st.session_state.light_mode = False

light_mode = st.sidebar.toggle(
    "☀️ Light mode" if st.session_state.light_mode else "🌙 Dark mode",
    key="light_mode",
)

if light_mode:
    THEME_PALETTE = """
    --s0:#f4f6f8; --s1:#ffffff; --s2:#e8edf2; --s3:#cbd5df; --edge:#9aa8b6;
    --stone:#202a35; --muted:#647487;
    --lantern:#d99116; --lantern-ink:#241700;
    --diamond:#087f83; --glint:#7950b5; --ok:#16834f; --bad:#c83f3a;
    --input-text:#202a35; --button-hover:#263746;
    """
else:
    THEME_PALETTE = """
    --s0:#171b1f; --s1:#1f252a; --s2:#29313a; --s3:#36414c; --edge:#0d1013;
    --stone:#dde3e8; --muted:#93a0ac;
    --lantern:#f0b142; --lantern-ink:#2a1d05;
    --diamond:#6fe6e4; --glint:#b794ff; --ok:#5ed39a; --bad:#ef6b63;
    --input-text:#dde3e8; --button-hover:#ffffff;
    """

THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&family=Pixelify+Sans:wght@500;600;700&display=swap');
:root{__PALETTE__}
html, body, .stApp, [class*="css"]{font-family:'Figtree',system-ui,sans-serif;}
.stApp{background:var(--s0); color:var(--stone);}
[data-testid="stAppViewContainer"], [data-testid="stHeader"]{background:var(--s0);}
header[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:2rem; max-width:1180px;}
h1,h2,h3,h4{font-family:'Pixelify Sans','Figtree',sans-serif !important; letter-spacing:.01em; color:var(--stone);}
p, label, .stMarkdown, .stCaption, [data-testid="stWidgetLabel"]{color:var(--stone);}
h2{font-size:1.9rem !important;}
h3{font-size:1.4rem !important;}
.hero{border-left:8px solid var(--lantern); padding:.2rem 0 .2rem 1rem; margin-bottom:1.2rem;}
.hero-title{font-family:'Pixelify Sans',sans-serif; font-weight:700; font-size:2.5rem; line-height:1.1; text-shadow:3px 3px 0 var(--edge);}
.hero-sub{color:var(--muted); font-size:1.02rem; margin-top:.35rem; max-width:60ch;}
section[data-testid="stSidebar"]{background:var(--s1); border-right:2px solid var(--edge);}
.stTabs [data-baseweb="tab-list"]{gap:.25rem; border-bottom:2px solid var(--s3);}
.stTabs [data-baseweb="tab"]{font-family:'Pixelify Sans',sans-serif; font-size:1.08rem; padding:.55rem 1rem; color:var(--muted);}
.stTabs [aria-selected="true"]{color:var(--lantern) !important;}
.stTabs [data-baseweb="tab-highlight"]{background:var(--lantern); height:3px;}
.stButton > button, .stDownloadButton > button{
  font-weight:600; border-radius:2px; border:2px solid var(--edge);
  background:var(--s3); color:var(--stone);
  box-shadow: inset -3px -3px 0 rgba(0,0,0,.18), inset 3px 3px 0 rgba(255,255,255,.10);
  transition: filter .12s ease;
}
.stButton > button:hover{filter:brightness(1.08); border-color:var(--edge); color:var(--button-hover);}
.stButton > button:active{box-shadow: inset 3px 3px 0 rgba(0,0,0,.2), inset -3px -3px 0 rgba(255,255,255,.08);}
.stButton > button:focus-visible{outline:3px solid var(--diamond); outline-offset:2px;}
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"]{
  background:var(--lantern); color:var(--lantern-ink);
}
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div, textarea{
  border-radius:2px !important; background:var(--s0) !important; color:var(--input-text) !important;
}
[data-baseweb="input"] input, [data-baseweb="base-input"] input, textarea{color:var(--input-text) !important;}
[data-baseweb="input"], [data-baseweb="select"] > div{border:2px solid var(--s3) !important;}
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within{border-color:var(--lantern) !important;}
[data-testid="stExpander"]{border:2px solid var(--s3) !important; border-radius:2px !important; background:var(--s1);}
[data-testid="stExpander"] summary{font-weight:600;}
[class*="st-key-card_"]{
  background:var(--s1); border:2px solid var(--edge) !important; border-radius:2px !important;
  box-shadow: inset 0 0 0 2px var(--s2); padding:.4rem .35rem;
}
[data-testid="stMetric"]{background:var(--s1); border:2px solid var(--s3); padding:.8rem 1rem; border-radius:2px;}
[data-testid="stMetricValue"]{font-family:'Pixelify Sans',sans-serif; color:var(--diamond);}
[data-testid="stProgress"] > div > div > div{background:var(--s3) !important; border-radius:2px;}
[data-testid="stProgress"] > div > div > div > div{background:var(--lantern) !important; border-radius:2px;}
hr{border-color:var(--s3) !important;}
.item-name{font-family:'Pixelify Sans',sans-serif; font-weight:600; font-size:1.4rem; line-height:1.2;}
.item-name .qty{color:var(--muted); font-size:1.05rem; margin-left:.25rem;}
.meta{color:var(--muted); font-size:.92rem; margin:.15rem 0 .45rem 0;}
.meta b{color:var(--stone);}
.px-price{font-family:'Pixelify Sans',sans-serif; font-weight:600; font-size:1.55rem; color:var(--diamond);}
.px-price.strike{color:var(--muted); text-decoration:line-through; font-size:1.15rem;}
.price-row{display:flex; gap:1.6rem; flex-wrap:wrap; align-items:flex-end; margin:.3rem 0 .2rem 0;}
.price-cell small{display:block; color:var(--muted); font-size:.78rem; margin-bottom:-.15rem;}
.chip{display:inline-block; margin:0 .4rem .4rem 0; padding:.12rem .55rem; border-radius:2px; font-size:.84rem; font-weight:500;
  color:var(--glint); background:var(--s2); border:1px solid var(--glint);
  background-image:linear-gradient(110deg,transparent 35%,rgba(255,255,255,.22) 50%,transparent 65%); background-size:250% 100%; background-position:120% 0;}
.chip:hover{background-position:-20% 0; transition:background-position .7s ease;}
.pill{display:inline-block; padding:.1rem .55rem; margin-left:.6rem; border-radius:2px; font-size:.78rem; font-weight:700; border:2px solid; vertical-align:middle; font-family:'Figtree',sans-serif;}
.pill-open{color:var(--diamond); border-color:var(--diamond);}
.pill-quoted{color:var(--lantern); border-color:var(--lantern);}
.pill-progress{color:var(--glint); border-color:var(--glint);}
.pill-done{color:var(--ok); border-color:var(--ok);}
.note{border-left:3px solid var(--s3); padding-left:.7rem; color:var(--muted); font-style:italic; margin:.3rem 0;}
@media (prefers-reduced-motion: reduce){ .chip:hover{transition:none;} .stButton > button{transition:none;} }
</style>
"""
THEME_CSS = THEME_CSS.replace("__PALETTE__", THEME_PALETTE)
st.markdown(THEME_CSS, unsafe_allow_html=True)

# ─── CONFIGURATION & DATA (MAPPED TO: (PRICE, SUGGESTED_AMOUNT)) ───
MAX_TPS = 3
TODAY = str(date.today())

PRICE_SUGGESTIONS = {
    "Custom Item / Jiný předmět": (0, 1),
    "Netherite Ingot": (8, 1),
    "Diamond Block": (9, 1),
    "Elytra": (150, 1),
    "Shulker Box": (20, 1),
    "Beacon": (40, 1),
    "Totem of Undying": (30, 1),
    "Nether Star": (30, 1),
    "Ancient Debris": (2, 1),
    "Mending Book": (50, 1),
    "Silk Touch Book": (30, 1),
    "Unbreaking III Book": (30, 1),
    "Efficiency V Book": (40, 1),
    "Trident": (80, 1),
    "Horse (Tamed / High Stats)": (5, 1),
    "Donkey / Mule": (4, 1),
    "Villager (Unemployed)": (6, 1),
    "Mending Villager": (25, 1),
    "Armorer Villager (Master)": (15, 1),
    "Wolf / Dog": (2, 1),
    "Cat": (2, 1),
    "Axolotl (Blue Rare)": (10, 1),
    "Axolotl (Standard)": (2, 1),
    "Bee Nest (With 3 Bees)": (4, 1),
    "Frog / Toad": (2, 1),
    "Camel": (6, 1),
    "Sniffer Egg": (8, 1),
    "Enchanted Golden Apple": (10, 1),
    "Golden Apple": (1, 1),
    "Block of Netherite": (72, 1),
    "Emerald Block": (2, 1),
    "Gold Block": (3, 1),
    "Iron Block": (1, 1),
    "Sea Lantern (Stack)": (4, 64),
    "Glowstone (Stack)": (2, 64),
    "Rocket's x16": (1, 16),
    "Crying Obsidian (Stack)": (3, 64),
    "Wither Skeleton Skull": (5, 3),
    "Sponge Block": (2, 1),
    "Blaze Rod (Stack)": (3, 64),
    "Ender Pearl (Stack)": (2, 16),
    "Gunpowder (Stack)": (3, 64),
    "Phantom Membrane": (1, 1),
    "Slimeball (Stack)": (2, 64),
    "Dragon's Breath": (2, 1)
}

# ─── MINECRAFT 1.20.4 ENCHANTMENTS (JAVA) ────────────────────────
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V"}
CUSTOM_KIND = "Other / custom item"
ARMOR4 = {"Helmet", "Chestplate", "Leggings", "Boots"}
DIG4 = {"Pickaxe", "Axe", "Shovel", "Hoe"}
ALL_DURABLE = DIG4 | ARMOR4 | {"Sword", "Bow", "Crossbow", "Trident", "Fishing Rod", "Shears", "Elytra", "Shield"}

TOOL_MATS = ["Netherite", "Diamond", "Iron", "Golden", "Stone", "Wooden"]
ARMOR_MATS = ["Netherite", "Diamond", "Iron", "Golden", "Chainmail", "Leather"]
ITEM_MATERIALS = {
    "Pickaxe": TOOL_MATS, "Axe": TOOL_MATS, "Shovel": TOOL_MATS, "Hoe": TOOL_MATS, "Sword": TOOL_MATS,
    "Helmet": ARMOR_MATS + ["Turtle Shell"], "Chestplate": ARMOR_MATS, "Leggings": ARMOR_MATS, "Boots": ARMOR_MATS,
    "Bow": [], "Crossbow": [], "Trident": [], "Fishing Rod": [], "Shears": [], "Elytra": [], "Shield": [],
    CUSTOM_KIND: [],
}

# name: (max level, items it can go on)
ENCHANTS = {
    "Protection": (4, ARMOR4),
    "Fire Protection": (4, ARMOR4),
    "Blast Protection": (4, ARMOR4),
    "Projectile Protection": (4, ARMOR4),
    "Thorns": (3, ARMOR4),
    "Respiration": (3, {"Helmet"}),
    "Aqua Affinity": (1, {"Helmet"}),
    "Feather Falling": (4, {"Boots"}),
    "Depth Strider": (3, {"Boots"}),
    "Frost Walker": (2, {"Boots"}),
    "Soul Speed": (3, {"Boots"}),
    "Swift Sneaking": (3, {"Leggings"}),
    "Sharpness": (5, {"Sword", "Axe"}),
    "Smite": (5, {"Sword", "Axe"}),
    "Bane of Arthropods": (5, {"Sword", "Axe"}),
    "Knockback": (2, {"Sword"}),
    "Fire Aspect": (2, {"Sword"}),
    "Looting": (3, {"Sword"}),
    "Sweeping Edge": (3, {"Sword"}),
    "Efficiency": (5, DIG4 | {"Shears"}),
    "Silk Touch": (1, DIG4),
    "Fortune": (3, DIG4),
    "Power": (5, {"Bow"}),
    "Punch": (2, {"Bow"}),
    "Flame": (1, {"Bow"}),
    "Infinity": (1, {"Bow"}),
    "Multishot": (1, {"Crossbow"}),
    "Piercing": (4, {"Crossbow"}),
    "Quick Charge": (3, {"Crossbow"}),
    "Impaling": (5, {"Trident"}),
    "Riptide": (3, {"Trident"}),
    "Loyalty": (3, {"Trident"}),
    "Channeling": (1, {"Trident"}),
    "Luck of the Sea": (3, {"Fishing Rod"}),
    "Lure": (3, {"Fishing Rod"}),
    "Unbreaking": (3, ALL_DURABLE),
    "Mending": (1, ALL_DURABLE),
    "Curse of Vanishing": (1, ALL_DURABLE),
    "Curse of Binding": (1, ARMOR4 | {"Elytra"}),
}
EXCLUSIVE = [
    {"Protection", "Fire Protection", "Blast Protection", "Projectile Protection"},
    {"Sharpness", "Smite", "Bane of Arthropods"},
    {"Silk Touch", "Fortune"},
    {"Depth Strider", "Frost Walker"},
    {"Infinity", "Mending"},
    {"Multishot", "Piercing"},
    {"Riptide", "Loyalty"},
    {"Riptide", "Channeling"},
]

def find_conflicts(names):
    out = []
    for grp in EXCLUSIVE:
        hit = [n for n in names if n in grp]
        if len(hit) > 1:
            out.append(hit)
    return out

def enchant_label(name, lvl):
    return name if ENCHANTS[name][0] == 1 else f"{name} {ROMAN[lvl]}"

# ─── TRANSLATION DICTIONARY ──────────────────────────────────────
LOCALES = {
    "English": {
        "title": "⛏️ Minecraft Server Portal",
        "auth_header": "User Authentication",
        "choose_action": "Choose Action",
        "username": "Username",
        "password": "Password",
        "login": "Login",
        "register": "Register",
        "logout": "Logout",
        "tabs": ["🛒 Trade Store", "📜 Custom Orders", "⚡ Tracker & Arrests", "🎟️ Sale Codes"],
        "marketplace": "Server Marketplace & Exchange",
        "create_listing": "➕ Create Listing (Sale / Sale Delay / Auction)",
        "item_name": "Item Selection (Type to Search)",
        "custom_item": "Enter Custom Item Name",
        "item_amount": "Amount / Quantity",
        "suggested": "💡 Suggested:",
        "diamonds": "Diamonds",
        "enchantable": "Enchantable?",
        "enchants_placeholder": "Enchants (comma separated)",
        "format": "Listing Format",
        "fixed_price": "Standard Fix Price",
        "auction_format": "Auction (Bidding)",
        "duration_settings": "##### Duration Settings",
        "stay_forever": "Stay Forever (No Expiration Timer)",
        "time_amount": "Time Amount",
        "time_unit": "Time Unit",
        "base_price": "Base Price (Diamonds)",
        "start_bid": "Starting Bid Price (Diamonds)",
        "publish": "Publish Listing",
        "active_listings": "Active Listings",
        "global_coupon_label": "🎟️ Apply Promo / Sale Code for Checkout",
        "global_coupon_placeholder": "Enter code (e.g. VOLBA25) and press Enter",
        "no_items": "No items on sale right now.",
        "forever": "Stay Forever",
        "remove_listing": "❌ Remove Listing",
        "refresh_btn": "🔄 Force Refresh Data",
        "code_header": "🎟️ Promo & Sale Codes Manager",
        "create_code": "➕ Create New Sale Code",
        "code_input": "Sale Code Name (e.g. VOLBA25)",
        "code_pct": "Discount Percentage",
        "code_scope": "Code Target Scope",
        "scope_global": "Global (All your items)",
        "scope_choose_one": "Global (Customer chooses 1 item)",
        "scope_specific": "Specific Listing IDs only",
        "specific_help": "Enter comma separated IDs (e.g. 1, 4, 12)",
        "btn_create_code": "Generate Code",
        "code_success": "✅ Code Applied! Price updated.",
        "code_already_used": "⚠️ You have reached the usage limit for this code!",
        "code_banned_expl": "🚫 Banned Item Names or Listing IDs (Comma Separated)",
        "code_blocked_msg": "🚫 Code blocked! This item or listing ID is blacklisted by the shop owner.",
        "not_owned_err": "⚠️ Security Alert: You cannot blacklist Listing IDs that you do not own!",
        "stock_settings_header": "##### 📦 Stock Settings",
        "stock_label": "Stock / Quantity Available",
        "stock_infinite": "♾️ Infinite Stock (Until Manually Removed)",
        "stock_remaining": "📦 Stock Remaining:",
        "stock_unlimited": "♾️ Unlimited",
        "stock_adjust_header": "##### 📦 Adjust Stock / Quantity Available",
        "stock_set_infinite_btn": "Set to Infinite Stock",
        "stock_update_btn": "Update Stock Amount",
        "filter_label": "🔍 Filter Listings",
        "filter_all": "All",
        "filter_on_sale": "🔥 On Sale",
        "filter_upcoming": "⏳ Upcoming Sales",
        "filter_ending_soon": "⌛ Ending Soonest",
        "filter_auctions": "🔨 Auctions",
        "filter_free": "🎁 Free Items",
        "filter_other": "📦 Other",
    },
    "Čeština": {
        "title": "⛏️ Minecraft Server Portál",
        "auth_header": "Autentizace Uživatele",
        "choose_action": "Vyberte Akci",
        "username": "Uživatelské jméno",
        "password": "Heslo",
        "login": "Přihlásit se",
        "register": "Registrovat",
        "logout": "Odhlásit se",
        "tabs": ["🛒 Obchod / Tržiště", "📜 Zakázky / Objednávky", "⚡ Tracker a Tresty", "🎟️ Slevové Kódy"],
        "marketplace": "Serverové Tržiště a Výměna",
        "create_listing": "➕ Vytvořit Nabídku (Sleva / Zpožděný prodej / Aukce)",
        "item_name": "Výběr Předmětu (Pište pro hledání)",
        "custom_item": "Zadejte vlastní název předmětu",
        "item_amount": "Množství / Počet",
        "suggested": "💡 Doporučeno:",
        "diamonds": "Diamantů",
        "enchantable": "Očarovatelný (Enchanty)?",
        "enchants_placeholder": "Enchanty (oddělené čárkou)",
        "format": "Formát Nabídky",
        "fixed_price": "Standardní Pevná Cena",
        "auction_format": "Aukce (Přihazování)",
        "duration_settings": "##### Nastavení Doby Trvání",
        "stay_forever": "Zůstanu navždy (Bez časovače expirace)",
        "time_amount": "Množství času",
        "time_unit": "Časová jednotka",
        "base_price": "Základní Cena (Diamanty)",
        "start_bid": "Vyvolávací Cena (Diamanty)",
        "publish": "Publikovat Nabídku",
        "active_listings": "Aktivní Nabídky",
        "global_coupon_label": "🎟️ Použít slevový / promo kód pro nákup",
        "global_coupon_placeholder": "Zadejte kód (např. VOLBA25) a stiskněte Enter",
        "no_items": "Momentálně nejsou v nabídce žádné položky.",
        "forever": "Navždy",
        "remove_listing": "❌ Odstranit Nabídku",
        "refresh_btn": "🔄 Vynutit Obnovení Dat",
        "code_header": "🎟️ Správce Slevových Kódů",
        "create_code": "➕ Vytvořit Nový Slevový Kód",
        "code_input": "Název kódu (např. VOLBA25)",
        "code_pct": "Výše slevy v procentech",
        "code_scope": "Rozsah Platnosti Kódu",
        "scope_global": "Globální (Všechny moje předměty)",
        "scope_choose_one": "Globální (Zákazník si vybere 1 položku)",
        "scope_specific": "Pouze specifické ID nabídek",
        "specific_help": "Zadejte ID oddělená čárkou (např. 1, 4, 12)",
        "btn_create_code": "Generovat Kód",
        "code_success": "✅ Kód uplatněn! Cena byla upravena.",
        "code_already_used": "⚠️ Dosáhl jsi limitu použití tohoto kódu!",
        "code_banned_expl": "🚫 Zakázané názvy předmětů nebo ID nabídek (oddělené čárkou)",
        "code_blocked_msg": "🚫 Kód zablokován! Tento předmět nebo ID nabídky je majitelem na černé listině.",
        "not_owned_err": "⚠️ Bezpečnostní upozornění: Nemůžete zablokovat ID nabídek, které nevlastníte!",
        "stock_settings_header": "##### 📦 Nastavení Skladu",
        "stock_label": "Sklad / Dostupné Množství",
        "stock_infinite": "♾️ Neomezený Sklad (Dokud Nesmažete Ručně)",
        "stock_remaining": "📦 Zbývající Sklad:",
        "stock_unlimited": "♾️ Neomezeno",
        "stock_adjust_header": "##### 📦 Upravit Sklad / Dostupné Množství",
        "stock_set_infinite_btn": "Nastavit na Neomezený Sklad",
        "stock_update_btn": "Aktualizovat Množství Skladu",
        "filter_label": "🔍 Filtrovat Nabídky",
        "filter_all": "Vše",
        "filter_on_sale": "🔥 Ve Slevě",
        "filter_upcoming": "⏳ Nadcházející Slevy",
        "filter_ending_soon": "⌛ Nejdříve Končící",
        "filter_auctions": "🔨 Aukce",
        "filter_free": "🎁 Zdarma",
        "filter_other": "📦 Ostatní",
    }
}

# Strings for the new tagline + Custom Orders board
ORD = {
    "English": {
        "tagline": "Trade items, commission gear, track every sale.",
        "o_title": "📜 Custom Orders",
        "o_sub": "Post what you need and your price. A crafter can take it at your price or quote their own.",
        "o_new": "➕ Post a new order",
        "o_type": "What do you need?",
        "o_material": "Material",
        "o_custom_name": "Item name",
        "o_qty": "Quantity",
        "o_pick": "Enchantments (1.20.4)",
        "o_pick_help": "Only enchantments that fit this item are listed.",
        "o_conflict": "These can't be on the same item:",
        "o_ask": "Your asking price (💎 for the whole order)",
        "o_note": "Note for the crafter (optional)",
        "o_post": "Post order",
        "o_preview": "Preview",
        "o_none": "No orders here yet. Post the first one above.",
        "o_show": "Show",
        "o_mine": "Only my orders",
        "o_name_missing": "Give the item a name first.",
        "st_all": "All", "st_open": "Open", "st_quoted": "Quoted", "st_progress": "In progress", "st_done": "Delivered",
        "o_by": "Ordered by", "o_crafter": "Crafter",
        "o_asking": "Asking price", "o_quote": "Crafter's price", "o_final": "Final price",
        "o_take": "🔨 Take this order",
        "o_your_price": "Your price (💎)",
        "o_markup": "Extra on top (%)",
        "o_final_prev": "Buyer pays",
        "o_send_quote": "Send quote",
        "o_take_asking": "Take it at the asking price",
        "o_accept": "Accept quote",
        "o_decline": "Decline quote",
        "o_withdraw": "Withdraw",
        "o_deliver": "Mark delivered",
        "o_cancel": "Cancel order",
        "o_edit_ask": "Change asking price",
        "o_save": "Save",
        "o_delivered_qty": "Delivered quantity",
        "o_quote_sent": "Quote sent. The buyer has to accept it.",
        "o_taken": "Order taken at the asking price.",
        "o_wait_buyer": "Waiting for the buyer to accept the quote.",
    },
    "Čeština": {
        "tagline": "Obchoduj, zadávej zakázky a sleduj každý prodej.",
        "o_title": "📜 Zakázky na míru",
        "o_sub": "Zadej, co potřebuješ, a svou cenu. Řemeslník ji může přijmout, nebo nabídnout vlastní.",
        "o_new": "➕ Zadat novou zakázku",
        "o_type": "Co potřebuješ?",
        "o_material": "Materiál",
        "o_custom_name": "Název předmětu",
        "o_qty": "Množství",
        "o_pick": "Očarování (1.20.4)",
        "o_pick_help": "Zobrazují se jen očarování, která na předmět jdou.",
        "o_conflict": "Tohle nejde mít na jednom předmětu:",
        "o_ask": "Tvoje nabízená cena (💎 za celou zakázku)",
        "o_note": "Poznámka pro řemeslníka (volitelné)",
        "o_post": "Zveřejnit zakázku",
        "o_preview": "Náhled",
        "o_none": "Zatím tu nejsou žádné zakázky. Zadej první nahoře.",
        "o_show": "Zobrazit",
        "o_mine": "Jen moje zakázky",
        "o_name_missing": "Nejdřív zadej název předmětu.",
        "st_all": "Vše", "st_open": "Otevřená", "st_quoted": "Nabídnuta", "st_progress": "Rozpracovaná", "st_done": "Dodaná",
        "o_by": "Zadal", "o_crafter": "Řemeslník",
        "o_asking": "Nabízená cena", "o_quote": "Cena řemeslníka", "o_final": "Konečná cena",
        "o_take": "🔨 Vzít zakázku",
        "o_your_price": "Tvoje cena (💎)",
        "o_markup": "Příplatek navíc (%)",
        "o_final_prev": "Kupující zaplatí",
        "o_send_quote": "Odeslat nabídku",
        "o_take_asking": "Vzít za nabízenou cenu",
        "o_accept": "Přijmout nabídku",
        "o_decline": "Odmítnout nabídku",
        "o_withdraw": "Stáhnout",
        "o_deliver": "Označit jako dodané",
        "o_cancel": "Zrušit zakázku",
        "o_edit_ask": "Změnit nabízenou cenu",
        "o_save": "Uložit",
        "o_delivered_qty": "Dodané množství",
        "o_quote_sent": "Nabídka odeslána. Kupující ji musí přijmout.",
        "o_taken": "Zakázka přijata za nabízenou cenu.",
        "o_wait_buyer": "Čeká se, až kupující nabídku přijme.",
    },
}

st.sidebar.header("🌐 Language / Jazyk")
lang = st.sidebar.selectbox("Choose Language", ["English", "Čeština"])
T = {**LOCALES[lang], **ORD[lang]}

esc = html.escape

st.markdown(
    f'<div class="hero"><div class="hero-title">{esc(T["title"])}</div>'
    f'<div class="hero-sub">{esc(T["tagline"])}</div></div>',
    unsafe_allow_html=True,
)

if "public_gsheets_url" not in st.secrets:
    st.error("Missing configuration. Please check your public_gsheets_url in Streamlit Secrets.")
    st.stop()

base_url = st.secrets["public_gsheets_url"]
if "/edit" in base_url: base_url = base_url.split("/edit")[0]
if not base_url.endswith("/"): base_url += "/"

# ─── ORDERS SHEET LAYOUT ─────────────────────────────────────────
# First six columns are the original ones. reward_diamonds is the buyer's asking price.
ORDER_COLS = ["id", "buyer", "item", "target_qty", "current_qty", "reward_diamonds",
              "enchants", "counter_price", "markup_pct", "fulfiller", "status", "note"]

def get_sheet_data(worksheet_name):
    csv_url = f"{base_url}gviz/tq?tqx=out:csv&sheet={worksheet_name}"
    try: return pd.read_csv(csv_url)
    except: return pd.DataFrame()

def norm_orders(df):
    if df is None or df.empty:
        return pd.DataFrame(columns=ORDER_COLS)
    df = df.reindex(columns=ORDER_COLS).astype(object)
    for c in ["enchants", "counter_price", "markup_pct", "fulfiller", "note", "buyer", "item"]:
        df[c] = df[c].where(df[c].notna(), "")
    st_col = df["status"].where(df["status"].notna(), "").astype(str).str.strip().str.lower()
    df["status"] = st_col.replace({"": "open", "nan": "open"})
    return df

def save_sheet_data(df, worksheet_name):
    if "gsheets_write_url" not in st.secrets: return
    if worksheet_name == "users": cols = ["username", "password"]
    elif worksheet_name == "trades": cols = ["id", "seller", "item", "amount", "enchants", "price", "created_at", "expires_at", "sale_price", "sale_at", "is_auction", "highest_bid", "highest_bidder", "stock"]
    elif worksheet_name == "codes": cols = ["code", "creator", "discount", "target_ids", "banned_items", "max_uses"]
    elif worksheet_name == "claimed_codes": cols = ["username", "code"]
    elif worksheet_name == "tps": cols = ["username", "remaining_tps"]
    elif worksheet_name == "jail": cols = ["username", "jail_reason", "jail_until"]
    elif worksheet_name == "orders": cols = ORDER_COLS
    elif worksheet_name == "sales_ledger": cols = ["timestamp", "seller", "buyer", "item", "amount", "final_price"]
    elif worksheet_name == "pending_buys": cols = ["trade_id", "seller", "buyer", "item", "amount", "locked_price", "timestamp"]

    df_save = df.reindex(columns=cols).fillna("")
    payload = {"action": "clear_and_save", "sheet": worksheet_name, "data": df_save.values.tolist()}
    try: requests.post(st.secrets["gsheets_write_url"], json=payload)
    except: pass

def calculate_delta(amount, unit):
    if unit in ["Minutes", "Minuty"]: return timedelta(minutes=amount)
    elif unit in ["Hours", "Hodiny"]: return timedelta(hours=amount)
    else: return timedelta(days=amount)

def format_time_remaining(target_iso):
    if pd.isna(target_iso) or str(target_iso).strip() in ["", "nan", "Permanent"]: return T["forever"]
    try:
        delta = datetime.fromisoformat(str(target_iso)) - datetime.now()
        total_seconds = delta.total_seconds()
        if total_seconds <= 0: return "Expired"
        if total_seconds < 3600: return f"{round(total_seconds / 60, 1)}m"
        elif total_seconds < 86400: return f"{round(total_seconds / 3600, 1)}h"
        else: return f"{round(total_seconds / 86400, 1)}d"
    except: return T["forever"]

def extract_numeric_price(price_str):
    try: return int(''.join(filter(str.isdigit, str(price_str))))
    except: return 0

def ival(x, default=0):
    try:
        if x is None or str(x).strip() in ["", "nan"]: return default
        return int(float(x))
    except: return default

def safe_dt(s):
    try: return datetime.fromisoformat(str(s))
    except: return None

def parse_enchants(raw):
    """Accepts '[a, b]' list strings (marketplace) or 'a; b' strings (orders)."""
    s = str(raw).strip()
    if s in ["", "nan", "[]"]: return []
    if s.startswith("["):
        try: return [str(x) for x in ast.literal_eval(s)]
        except: pass
    return [p.strip() for p in s.strip("[]").replace(",", ";").split(";") if p.strip()]

def chips_html(items):
    return "".join(f'<span class="chip">{esc(i)}</span>' for i in items)

def order_prices(row):
    ask = ival(row.get("reward_diamonds"))
    counter = ival(row.get("counter_price"), 0)
    pct = float(row.get("markup_pct") or 0) if str(row.get("markup_pct")).strip() not in ["", "nan"] else 0.0
    base = counter if counter > 0 else ask
    final = calc_final(base, pct)
    return ask, counter, pct, final

def calc_final(base, pct):
    return int(math.ceil(base * (100 + pct) / 100 - 1e-9))

# Initialize structures
if "df_users" not in st.session_state: st.session_state.df_users = get_sheet_data("users")
if "df_trades" not in st.session_state: st.session_state.df_trades = get_sheet_data("trades")
if "df_codes" not in st.session_state: st.session_state.df_codes = get_sheet_data("codes")
if "df_claimed" not in st.session_state: st.session_state.df_claimed = get_sheet_data("claimed_codes")
if "df_tps" not in st.session_state: st.session_state.df_tps = get_sheet_data("tps")
if "df_jail" not in st.session_state: st.session_state.df_jail = get_sheet_data("jail")
if "df_orders" not in st.session_state: st.session_state.df_orders = norm_orders(get_sheet_data("orders"))
if "df_ledger" not in st.session_state: st.session_state.df_ledger = get_sheet_data("sales_ledger")
if "df_pending" not in st.session_state: st.session_state.df_pending = get_sheet_data("pending_buys")
if "current_user" not in st.session_state: st.session_state.current_user = None
if "impersonated_user" not in st.session_state: st.session_state.impersonated_user = None
if "order_nonce" not in st.session_state: st.session_state.order_nonce = 0

if st.button(T["refresh_btn"], use_container_width=True):
    st.session_state.df_users = get_sheet_data("users")
    st.session_state.df_trades = get_sheet_data("trades")
    st.session_state.df_codes = get_sheet_data("codes")
    st.session_state.df_claimed = get_sheet_data("claimed_codes")
    st.session_state.df_orders = norm_orders(get_sheet_data("orders"))
    st.session_state.df_tps = get_sheet_data("tps")
    st.session_state.df_jail = get_sheet_data("jail")
    st.session_state.df_ledger = get_sheet_data("sales_ledger")
    st.session_state.df_pending = get_sheet_data("pending_buys")
    st.rerun()

# Determine active context user (True identity vs Spoofed choice)
active_session_user = st.session_state.impersonated_user if st.session_state.impersonated_user else st.session_state.current_user

# ─── TRUE ADMIN-ACTING-AS-ADMIN FLAG ───
# True only when the logged in user IS admin AND admin is NOT impersonating anyone.
# While impersonating, every admin-only control in the MAIN CONTENT is hidden so the
# page shows exactly what that player would see. The SIDEBAR stays untouched.
is_admin_acting_as_admin = (st.session_state.current_user == "admin") and (st.session_state.impersonated_user is None)

# Authentication UI
st.sidebar.header(T["auth_header"])
if st.session_state.current_user is None:
    auth_action = st.sidebar.radio(T["choose_action"], [T["login"], T["register"]])
    auth_user = st.sidebar.text_input(T["username"]).strip().lower()
    auth_pass = st.sidebar.text_input(T["password"], type="password")

    if auth_action == T["login"]:
        if st.sidebar.button(T["login"]):
            df = st.session_state.df_users
            user_row = df[df['username'].astype(str).str.strip().str.lower() == auth_user]
            if not user_row.empty and str(user_row.iloc[0]['password']).strip() == str(auth_pass).strip():
                st.session_state.current_user = auth_user
                st.rerun()
            else:
                st.sidebar.error("Invalid credentials.")
    else:
        if st.sidebar.button(T["register"]):
            df = st.session_state.df_users
            if not auth_user or not auth_pass: st.sidebar.error("Fields cannot be empty.")
            elif auth_user in df['username'].astype(str).str.lower().values: st.sidebar.error("Username already exists.")
            else:
                new_user = pd.DataFrame([{"username": auth_user, "password": auth_pass}])
                st.session_state.df_users = pd.concat([df, new_user], ignore_index=True)
                save_sheet_data(st.session_state.df_users, "users")
                st.rerun()
else:
    st.sidebar.success(f"Logged in as: **{st.session_state.current_user}**")

    # ─── ADMIN FEATURE: IMPERSONATE ANY REGISTERED ACCOUNT ───
    if st.session_state.current_user == "admin":
        st.sidebar.markdown("---")
        st.sidebar.subheader("🎭 Admin Identity Hijack Overrides")
        all_players_list = ["None / Use Admin Profile"] + list(st.session_state.df_users['username'].astype(str).values)
        selected_spoof = st.sidebar.selectbox("Impersonate/Login As:", all_players_list)
        if selected_spoof == "None / Use Admin Profile":
            if st.session_state.impersonated_user is not None:
                st.session_state.impersonated_user = None
                st.rerun()
        else:
            if st.session_state.impersonated_user != selected_spoof:
                st.session_state.impersonated_user = selected_spoof
                st.rerun()
        if st.session_state.impersonated_user:
            st.sidebar.warning(f"Active Identity: **{st.session_state.impersonated_user}**")

    with st.sidebar.expander("🔑 Password Settings" if lang == "English" else "🔑 Nastavení Hesla"):
        df_u = st.session_state.df_users
        if st.session_state.current_user == "admin":
            st.markdown("**Admin Master Override**")
            target_player = st.selectbox("Select Player Account", df_u['username'].astype(str).values)
            new_override_pass = st.text_input("Set New Password for Player", type="password")
            if st.button("Force Apply Reset"):
                if new_override_pass:
                    df_u.loc[df_u['username'].astype(str) == target_player, 'password'] = new_override_pass
                    st.session_state.df_users = df_u
                    save_sheet_data(df_u, "users")
                    st.success(f"Password updated for {target_player}!")
        else:
            self_new_pass = st.text_input("Enter New Password", type="password")
            if st.button("Update My Password"):
                if self_new_pass:
                    df_u.loc[df_u['username'].astype(str) == st.session_state.current_user, 'password'] = self_new_pass
                    st.session_state.df_users = df_u
                    save_sheet_data(df_u, "users")
                    st.success("Your password has been changed!")

    if st.sidebar.button(T["logout"]):
        st.session_state.current_user = None
        st.session_state.impersonated_user = None
        st.rerun()

tab1, tab2, tab3, tab4 = st.tabs(T["tabs"])

# ==========================================
# TAB 1: MARKETPLACE / OBCHOD
# ==========================================
with tab1:
    st.header(T["marketplace"])
    df_trades = st.session_state.df_trades
    df_codes = st.session_state.df_codes
    df_claimed = st.session_state.df_claimed
    df_ledger = st.session_state.df_ledger
    df_pending = st.session_state.df_pending

    if active_session_user:
        # EXPANDER 1: CREATE NEW ITEMS
        with st.expander(T["create_listing"]):
            selected_item_key = st.selectbox(T["item_name"], list(PRICE_SUGGESTIONS.keys()))
            suggested_val, suggested_amount = PRICE_SUGGESTIONS[selected_item_key]

            if selected_item_key == "Custom Item / Jiný předmět":
                final_item_name = st.text_input(T["custom_item"]).strip()
            else:
                final_item_name = selected_item_key
                st.caption(f"{T['suggested']} **{suggested_val} {T['diamonds']}** | Qty: **{suggested_amount}x**")

            item_amount_val = st.number_input(T["item_amount"], min_value=1, value=suggested_amount)
            is_enchantable = st.checkbox(T["enchantable"])
            enchants = []
            if is_enchantable:
                text_input = st.text_input(T["enchants_placeholder"])
                enchants = [e.strip() for e in text_input.split(",") if e.strip()]

            st.markdown(T["stock_settings_header"])
            stock_infinite_create = st.checkbox(T["stock_infinite"])
            if stock_infinite_create:
                stock_val_input = "INF"
                st.caption(T["stock_unlimited"])
            else:
                stock_val_input = st.number_input(T["stock_label"], min_value=1, value=1)

            listing_type = st.radio(T["format"], ["Standard Fix Price", "Flash Sale / Discount", "Scheduled Sale Delay", "Auction (Bidding)"])
            force_free_on_create = st.checkbox("🎁 Make this listing entirely FREE from the start")

            st.markdown(T["duration_settings"])
            is_permanent = st.checkbox(T["stay_forever"], value=False)

            duration_amount = 2
            duration_unit = "Hours" if lang == "English" else "Hodiny"
            if not is_permanent:
                col_dur, col_unit = st.columns([2, 2])
                with col_dur: duration_amount = st.number_input(T["time_amount"], min_value=1, value=2)
                with col_unit: duration_unit = st.selectbox(T["time_unit"], ["Minutes", "Hours", "Days"] if lang == "English" else ["Minuty", "Hodiny", "Dny"], index=1)

            is_auction_val = False
            sale_price_val = ""
            sale_at_val = ""

            if force_free_on_create:
                price_string = "🎁 FREE / DAROVÁNO"
                sale_price_val = "0"
                sale_at_val = datetime.now().isoformat()
                base_price_val = 0
            else:
                if listing_type == "Standard Fix Price":
                    base_price_val = st.number_input(T["base_price"], min_value=1, value=suggested_val if suggested_val > 0 else 10)
                    price_string = f"{base_price_val} Diamonds"
                elif listing_type == "Flash Sale / Discount":
                    base_price_val = st.number_input("Original Price (Diamonds)", min_value=1, value=suggested_val if suggested_val > 0 else 10)
                    sale_price_input = st.number_input("Direct Sale Price (Diamonds)", min_value=1, value=max(1, suggested_val - 2))
                    price_string = f"🔥 SALE: {sale_price_input} Diamonds (Was {base_price_val} 💎)"
                    sale_price_val = str(sale_price_input)
                    sale_at_val = datetime.now().isoformat()
                elif listing_type == "Scheduled Sale Delay":
                    base_price_val = st.number_input("Standard Starting Price (Diamonds)", min_value=1, value=suggested_val if suggested_val > 0 else 10)
                    delay_pct = st.slider("Future Discount Percentage (%)", 5, 95, 25)
                    delay_amount = st.number_input("Delay Count Duration", min_value=1, value=15)
                    delay_unit = st.selectbox("Delay Time Units", ["Minutes", "Hours", "Days"])

                    calculated_markdown = round(base_price_val * (1 - delay_pct / 100))
                    st.info(f"📊 **Live Math Preview:** Price will automatically drop from {base_price_val} 💎 down to **{calculated_markdown} Diamonds** ({delay_pct}% off) when the countdown finishes.")

                    price_string = f"{base_price_val} Diamonds"
                    sale_price_val = f"DELAYED_{delay_pct}_{base_price_val}"
                    sale_at_val = (datetime.now() + calculate_delta(delay_amount, delay_unit)).isoformat()
                else:
                    base_price_val = st.number_input(T["start_bid"], min_value=1, value=suggested_val if suggested_val > 0 else 5)
                    price_string = f"Starting bid: {base_price_val} Diamonds"
                    is_auction_val = True

            if st.button(T["publish"], type="primary"):
                if final_item_name:
                    next_id = int(df_trades["id"].max() + 1) if not df_trades.empty and 'id' in df_trades.columns else 1
                    exp_time = "Permanent" if is_permanent else (datetime.now() + calculate_delta(duration_amount, duration_unit)).isoformat()

                    new_trade = pd.DataFrame([{
                        "id": next_id, "seller": active_session_user, "item": final_item_name,
                        "amount": int(item_amount_val), "enchants": str(enchants), "price": price_string,
                        "created_at": datetime.now().isoformat(), "expires_at": exp_time, "sale_price": sale_price_val,
                        "sale_at": sale_at_val, "is_auction": is_auction_val, "highest_bid": base_price_val if is_auction_val else "", "highest_bidder": "",
                        "stock": stock_val_input
                    }])
                    st.session_state.df_trades = pd.concat([df_trades, new_trade], ignore_index=True)
                    save_sheet_data(st.session_state.df_trades, "trades")
                    st.rerun()

        # EXPANDER 2: MANAGEMENT PANEL & PENDING APPROVALS
        with st.expander("🏷️ Shop Owner Control Panel & Pending Approvals"):
            st.markdown("#### ⏳ Pending Sales Awaiting Your Confirmation")
            if df_pending is not None and not df_pending.empty:
                # ─── ADMIN FEATURE: ADMIN CAN SEE AND CONTROL ALL SALES GLOBALLY (hidden while impersonating) ───
                if is_admin_acting_as_admin:
                    my_pending = df_pending
                else:
                    my_pending = df_pending[df_pending['seller'].astype(str).str.lower() == active_session_user.lower()]

                if my_pending.empty:
                    st.caption("No one is waiting for delivery right now.")
                else:
                    for p_idx, p_row in my_pending.iterrows():
                        st.info(f"👤 [Seller: {p_row['seller']}] | **{p_row['buyer']}** wants to buy **{p_row['item']}** ({p_row['amount']}x) for the locked price of **{p_row['locked_price']}**")
                        c_app, c_rej = st.columns(2)
                        with c_app:
                            if st.button(f"✅ Accept Buy & Deliver (Locked: {p_row['locked_price']})", key=f"app_{p_idx}"):
                                if df_ledger is None or df_ledger.empty:
                                    df_ledger = pd.DataFrame(columns=["timestamp", "seller", "buyer", "item", "amount", "final_price"])
                                record = pd.DataFrame([{
                                    "timestamp": datetime.now().isoformat(), "seller": p_row['seller'], "buyer": p_row['buyer'],
                                    "item": p_row['item'], "amount": int(p_row['amount']), "final_price": p_row['locked_price']
                                }])
                                st.session_state.df_ledger = pd.concat([df_ledger, record], ignore_index=True)
                                save_sheet_data(st.session_state.df_ledger, "sales_ledger")

                                st.session_state.df_pending = df_pending.drop(p_idx)
                                save_sheet_data(st.session_state.df_pending, "pending_buys")
                                st.success("Trade completed and archived!")
                                st.rerun()
                        with c_rej:
                            if st.button("❌ Deny & Put Item Back Online", key=f"rej_{p_idx}"):
                                st.session_state.df_pending = df_pending.drop(p_idx)
                                save_sheet_data(st.session_state.df_pending, "pending_buys")
                                st.warning("Request rejected.")
                                st.rerun()
            else:
                st.caption("No pending requests.")

            st.divider()

            st.markdown("#### ⚙️ Edit Active Run-time Items")
            if not df_trades.empty and 'seller' in df_trades.columns:
                # ─── ADMIN FEATURE: ADMIN CONTROLS ALL USERS' ACTIVE RUN-TIME ITEMS (hidden while impersonating) ───
                if is_admin_acting_as_admin:
                    user_items = df_trades[df_trades['is_auction'] == False]
                else:
                    user_items = df_trades[(df_trades['seller'].astype(str).str.lower() == active_session_user.lower()) & (df_trades['is_auction'] == False)]

                if not user_items.empty:
                    item_options = {f"ID {r['id']} - [{r['seller']}] {r['item']} ({r['amount']}x) [Current: {r['price']}]": r['id'] for _, r in user_items.iterrows()}
                    selected_target_str = st.selectbox("Choose active item:", list(item_options.keys()))
                    target_id = item_options[selected_target_str]
                    matching_idx = df_trades[df_trades['id'] == target_id].index[0]
                    orig_price_str = df_trades.at[matching_idx, 'price']
                    orig_num = extract_numeric_price(orig_price_str)

                    col_pct, col_free = st.columns(2)
                    with col_pct:
                        st.markdown("##### Apply Percentage Discount")
                        instant_discount_pct = st.slider("Select Discount Percentage (%)", 5, 95, 20)
                        if orig_num > 0:
                            preview_calc = round(orig_num * (1 - instant_discount_pct / 100))
                            st.write(f"New targeted price will be: **{preview_calc} 💎**")

                        if st.button("Apply Markdown Price", use_container_width=True):
                            if orig_num > 0:
                                new_markdown = round(orig_num * (1 - instant_discount_pct / 100))
                                df_trades.at[matching_idx, 'price'] = f"🔥 SALE: {new_markdown} Diamonds (Was {orig_num} 💎)"
                                df_trades.at[matching_idx, 'sale_price'] = str(new_markdown)
                                df_trades.at[matching_idx, 'sale_at'] = datetime.now().isoformat()
                                save_sheet_data(df_trades, "trades")
                                st.success("Discount applied successfully!")
                                st.rerun()
                    with col_free:
                        st.markdown("##### Clear Out Item Price")
                        st.write("Instantly make this active trade entirely free for any player to grab.")
                        if st.button("🎁 Set Item to Free", type="primary", use_container_width=True):
                            df_trades.at[matching_idx, 'price'] = "🎁 FREE / DAROVÁNO"
                            df_trades.at[matching_idx, 'sale_price'] = "0"
                            df_trades.at[matching_idx, 'sale_at'] = datetime.now().isoformat()
                            save_sheet_data(df_trades, "trades")
                            st.success("Listing updated to Free!")
                            st.rerun()

                    st.markdown(T["stock_adjust_header"])
                    current_stock_raw = str(df_trades.at[matching_idx, 'stock']).strip() if 'stock' in df_trades.columns else "1"
                    is_currently_infinite = current_stock_raw.upper() == "INF"
                    new_infinite = st.checkbox(T["stock_infinite"], value=is_currently_infinite, key=f"stockinf_{target_id}")
                    if new_infinite:
                        if st.button(T["stock_set_infinite_btn"], use_container_width=True, key=f"setinf_{target_id}"):
                            df_trades.at[matching_idx, 'stock'] = "INF"
                            save_sheet_data(df_trades, "trades")
                            st.success("Stock set to infinite!")
                            st.rerun()
                    else:
                        default_stock_val = 1 if is_currently_infinite or current_stock_raw in ["", "nan"] else int(float(current_stock_raw))
                        new_stock_val = st.number_input(T["stock_label"], min_value=1, value=default_stock_val, key=f"stockval_{target_id}")
                        if st.button(T["stock_update_btn"], use_container_width=True, key=f"setstock_{target_id}"):
                            df_trades.at[matching_idx, 'stock'] = int(new_stock_val)
                            save_sheet_data(df_trades, "trades")
                            st.success("Stock amount updated!")
                            st.rerun()

    st.subheader(T["active_listings"])
    global_promo_input = st.text_input(T["global_coupon_label"], placeholder=T["global_coupon_placeholder"]).strip().upper() if active_session_user else ""

    filter_choice = st.selectbox(T["filter_label"], [T["filter_all"], T["filter_on_sale"], T["filter_upcoming"], T["filter_ending_soon"], T["filter_auctions"], T["filter_free"], T["filter_other"]])

    df_view = df_trades.copy()
    if not df_view.empty and 'item' in df_view.columns:
        def _is_on_sale_row(r):
            return "SALE" in str(r.get('price', '')).upper() and "DELAYED_" not in str(r.get('sale_price', ''))
        def _is_upcoming_row(r):
            return "DELAYED_" in str(r.get('sale_price', '')) and str(r.get('sale_at', '')).strip() not in ["", "nan"]
        def _is_auction_row(r):
            return str(r.get('is_auction', '')).strip().lower() == "true"
        def _is_free_row(r):
            return "FREE" in str(r.get('price', '')).upper()
        def _seconds_left_row(r):
            exp = str(r.get('expires_at', '')).strip()
            if exp in ["", "nan", "Permanent"]: return float('inf')
            try: return (datetime.fromisoformat(exp) - datetime.now()).total_seconds()
            except: return float('inf')

        if filter_choice == T["filter_on_sale"]:
            df_view = df_view[df_view.apply(_is_on_sale_row, axis=1)]
        elif filter_choice == T["filter_upcoming"]:
            df_view = df_view[df_view.apply(_is_upcoming_row, axis=1)]
        elif filter_choice == T["filter_auctions"]:
            df_view = df_view[df_view.apply(_is_auction_row, axis=1)]
        elif filter_choice == T["filter_free"]:
            df_view = df_view[df_view.apply(_is_free_row, axis=1)]
        elif filter_choice == T["filter_other"]:
            df_view = df_view[~df_view.apply(lambda r: _is_on_sale_row(r) or _is_upcoming_row(r) or _is_auction_row(r) or _is_free_row(r), axis=1)]
        elif filter_choice == T["filter_ending_soon"]:
            df_view = df_view.assign(_secs_left=df_view.apply(_seconds_left_row, axis=1)).sort_values("_secs_left").drop(columns="_secs_left")

    if df_view.empty or 'item' not in df_view.columns:
        st.info(T["no_items"])
    else:
        for idx, row in df_view.iterrows():
            display_price = str(row.get('price', 'Free'))
            item_name_lower = str(row.get('item', '')).lower()
            row_id_str = str(row.get('id', '')).strip()

            sale_price_field = str(row.get('sale_price', ''))
            sale_at_field = str(row.get('sale_at', ''))
            sale_trigger = safe_dt(sale_at_field)
            if "DELAYED_" in sale_price_field and sale_trigger:
                try:
                    if datetime.now() >= sale_trigger:
                        parts = sale_price_field.split("_")
                        pct_val = int(parts[1])
                        orig_val = int(parts[2])
                        discounted_val = round(orig_val * (1 - pct_val / 100))

                        display_price = f"🔥 SALE: {discounted_val} Diamonds (Was {orig_val} 💎)"
                        df_trades.at[idx, 'price'] = display_price
                        df_trades.at[idx, 'sale_price'] = str(discounted_val)
                        save_sheet_data(df_trades, "trades")
                except: pass

            code_success_msg = None
            if global_promo_input and not df_codes.empty:
                matched_code = df_codes[df_codes['code'].astype(str).str.upper() == global_promo_input]
                if not matched_code.empty:
                    code_row = matched_code.iloc[0]
                    discount_amt = int(code_row.get('discount', 0))
                    max_allowed = int(code_row.get('max_uses', 1)) if pd.notna(code_row.get('max_uses')) and str(code_row.get('max_uses')).strip() != "" else 1

                    times_used = 0
                    if not df_claimed.empty and "code" in df_claimed.columns:
                        times_used = len(df_claimed[(df_claimed['username'].astype(str) == str(active_session_user)) & (df_claimed['code'].astype(str).str.upper() == global_promo_input)])

                    is_banned = False
                    if pd.notna(code_row.get('banned_items')) and str(code_row.get('banned_items')).strip():
                        banned_tokens = [bk.strip().lower() for bk in str(code_row['banned_items']).split(",") if bk.strip()]
                        for token in banned_tokens:
                            if token == row_id_str or token in item_name_lower: is_banned = True

                    if str(code_row.get('creator', '')).strip().lower() == str(active_session_user).lower() and not is_admin_acting_as_admin:
                        code_success_msg = "OWN_CODE_PROHIBITED"
                    elif is_banned:
                        code_success_msg = "BLOCKED_BLACKLIST"
                    elif times_used >= max_allowed:
                        code_success_msg = "ALREADY_USED"
                    else:
                        base_num = extract_numeric_price(display_price)
                        if "FREE" not in display_price.upper():
                            display_price = f"✨ {round(base_num * (1 - discount_amt / 100))} Diamonds ({discount_amt}% OFF)"
                        code_success_msg = f"{T['code_success']}"

            with st.container(border=True, key=f"card_listing_{row['id']}_{idx}"):
                col1, col2 = st.columns([4, 2])
                with col1:
                    st.markdown(
                        f'<div class="item-name">{esc(str(row["item"]))}<span class="qty">×{ival(row["amount"], 1)}</span></div>'
                        f'<div class="meta">Listing #{esc(row_id_str)} by <b>{esc(str(row["seller"]))}</b></div>',
                        unsafe_allow_html=True)
                    ench_list = parse_enchants(row.get('enchants', ''))
                    if ench_list:
                        st.markdown(chips_html(ench_list), unsafe_allow_html=True)
                    st.markdown(f'<span class="px-price">{esc(display_price)}</span>', unsafe_allow_html=True)

                    stock_display_raw = str(row.get('stock', '1')).strip()
                    if stock_display_raw.upper() == "INF":
                        st.caption(f"{T['stock_remaining']} {T['stock_unlimited']}")
                    elif stock_display_raw not in ["", "nan"]:
                        st.caption(f"{T['stock_remaining']} {stock_display_raw}")

                    if "DELAYED_" in sale_price_field and sale_trigger and datetime.now() < sale_trigger:
                        st.info(f"⏳ Scheduled Markdown starting in: {format_time_remaining(sale_at_field)}")

                    if code_success_msg == "OWN_CODE_PROHIBITED":
                        st.warning("⚠️ Access Denied: You cannot use promo codes you created. This code has been rendered invalid for your account.")
                    elif code_success_msg == "BLOCKED_BLACKLIST": st.error(T["code_blocked_msg"])
                    elif code_success_msg == "ALREADY_USED": st.error(T["code_already_used"])
                    elif code_success_msg: st.success(code_success_msg)
                with col2:
                    if active_session_user:
                        # ─── ADMIN FEATURE: ADMIN CAN FORCE TERMINATE OR BUY ANY RUNNING LISTING (hidden while impersonating) ───
                        if str(row.get('seller')).lower() != active_session_user.lower() or is_admin_acting_as_admin:
                            if st.button("🛒 Buy / Lock Price", key=f"buy_lock_{row['id']}", use_container_width=True, type="primary"):
                                if df_pending is None or df_pending.empty:
                                    df_pending = pd.DataFrame(columns=["trade_id", "seller", "buyer", "item", "amount", "locked_price", "timestamp"])

                                new_pending_entry = pd.DataFrame([{
                                    "trade_id": row['id'], "seller": row['seller'], "buyer": active_session_user,
                                    "item": row['item'], "amount": int(row['amount']), "locked_price": display_price,
                                    "timestamp": datetime.now().isoformat()
                                }])
                                st.session_state.df_pending = pd.concat([df_pending, new_pending_entry], ignore_index=True)
                                save_sheet_data(st.session_state.df_pending, "pending_buys")

                                stock_raw_buy = str(row.get('stock', '1')).strip()
                                is_infinite_buy = stock_raw_buy.upper() == "INF"
                                if is_infinite_buy:
                                    st.session_state.df_trades = df_trades
                                    st.success(f"Locked at {display_price}! Waiting for shop owner delivery confirmation. (♾️ Unlimited stock remains)")
                                else:
                                    try:
                                        stock_count_buy = int(float(stock_raw_buy)) if stock_raw_buy not in ["", "nan"] else 1
                                    except:
                                        stock_count_buy = 1
                                    if stock_count_buy > 1:
                                        df_trades.at[idx, 'stock'] = stock_count_buy - 1
                                        st.session_state.df_trades = df_trades
                                        save_sheet_data(st.session_state.df_trades, "trades")
                                        st.success(f"Locked at {display_price}! Waiting for shop owner delivery confirmation. ({stock_count_buy - 1} left in stock)")
                                    else:
                                        st.session_state.df_trades = df_trades.drop(idx)
                                        save_sheet_data(st.session_state.df_trades, "trades")
                                        st.success(f"Locked at {display_price}! Waiting for shop owner delivery confirmation.")
                                st.rerun()

                        if str(row.get('seller')).lower() == active_session_user.lower() or is_admin_acting_as_admin:
                            if st.button("🗑️ Force Cancel/Delete", key=f"del_{row['id']}", use_container_width=True):
                                st.session_state.df_trades = df_trades.drop(idx)
                                save_sheet_data(st.session_state.df_trades, "trades")
                                st.rerun()

    # --- HISTORICAL SALES TRACKING LEDGER ---
    st.markdown("---")
    st.subheader("📈 Shop Sales & Purchase History Ledger" if lang == "English" else "📈 Kniha realizovaných prodejů a nákupů")
    if df_ledger is not None and not df_ledger.empty:
        user_lower = str(active_session_user).lower() if active_session_user else ""
        if is_admin_acting_as_admin:
            display_ledger_df = df_ledger
        else:
            display_ledger_df = df_ledger[(df_ledger['seller'].astype(str).str.lower() == user_lower) | (df_ledger['buyer'].astype(str).str.lower() == user_lower)]

        if not display_ledger_df.empty:
            st.dataframe(display_ledger_df.sort_values(by="timestamp", ascending=False), use_container_width=True, hide_index=True)
        else:
            st.caption("No finalized trades recorded matching your account yet.")
    else:
        st.caption("The server sales logbook is currently empty.")

# ==========================================
# TAB 2: CUSTOM ORDERS / ZAKÁZKY
# ==========================================
def commit_orders(df):
    st.session_state.df_orders = df
    save_sheet_data(df, "orders")

def update_order(oid, **fields):
    df = st.session_state.df_orders.copy()
    mask = pd.to_numeric(df["id"], errors="coerce") == oid
    for k, v in fields.items():
        df.loc[mask, k] = v
    commit_orders(df)

def remove_order(oid):
    df = st.session_state.df_orders
    mask = pd.to_numeric(df["id"], errors="coerce") != oid
    commit_orders(df[mask].copy())

STATUS_ORDER = ["open", "quoted", "progress", "done"]

with tab2:
    st.header(T["o_title"])
    st.caption(T["o_sub"])
    df_orders = st.session_state.df_orders
    nz = st.session_state.order_nonce
    me = str(active_session_user).lower() if active_session_user else ""

    # ── Post a new order ──
    if active_session_user:
        with st.expander(T["o_new"], expanded=df_orders.empty):
            kind = st.selectbox(T["o_type"], list(ITEM_MATERIALS.keys()), key=f"o_kind_{nz}")
            mats = ITEM_MATERIALS[kind]
            c_a, c_b, c_c = st.columns([2, 2, 1])
            with c_a:
                if kind == CUSTOM_KIND:
                    item_label = st.text_input(T["o_custom_name"], key=f"o_name_{nz}").strip()
                elif mats:
                    material = st.selectbox(T["o_material"], mats, key=f"o_mat_{kind}_{nz}")
                    item_label = "Turtle Shell" if material == "Turtle Shell" else f"{material} {kind}"
                else:
                    item_label = kind
            with c_c:
                order_qty = st.number_input(T["o_qty"], min_value=1, value=1, key=f"o_qty_{nz}")

            available = [e for e, (mx, items) in ENCHANTS.items() if kind == CUSTOM_KIND or kind in items]
            picked = st.multiselect(
                T["o_pick"], available, key=f"o_ench_{kind}_{nz}", help=T["o_pick_help"],
                format_func=lambda e: e if ENCHANTS[e][0] == 1 else f"{e} (max {ROMAN[ENCHANTS[e][0]]})")

            chosen = {}
            if picked:
                lvl_cols = st.columns(3)
                for i, e in enumerate(picked):
                    mx = ENCHANTS[e][0]
                    with lvl_cols[i % 3]:
                        if mx > 1:
                            chosen[e] = st.select_slider(e, options=list(range(1, mx + 1)), value=mx,
                                                         format_func=lambda v: ROMAN[v], key=f"o_lvl_{kind}_{e}_{nz}")
                        else:
                            chosen[e] = 1

            conflicts = find_conflicts(list(chosen.keys()))
            for grp in conflicts:
                st.error(f"{T['o_conflict']} {', '.join(grp)}")

            ask_price = st.number_input(T["o_ask"], min_value=1, value=10, key=f"o_ask_{nz}")
            order_note = st.text_input(T["o_note"], key=f"o_note_{nz}").strip()

            ench_strs = [enchant_label(e, l) for e, l in chosen.items()]
            if item_label:
                st.markdown(
                    f'<div class="meta">{esc(T["o_preview"])}</div>'
                    f'<div class="item-name">{esc(item_label)}<span class="qty">×{int(order_qty)}</span></div>'
                    f'{chips_html(ench_strs)}'
                    f'<div class="price-row"><span class="px-price">{int(ask_price)} 💎</span></div>',
                    unsafe_allow_html=True)

            if st.button(T["o_post"], type="primary", key=f"o_post_{nz}"):
                if not item_label:
                    st.warning(T["o_name_missing"])
                elif conflicts:
                    st.error(T["o_conflict"])
                else:
                    ids = pd.to_numeric(df_orders["id"], errors="coerce").dropna() if not df_orders.empty else []
                    next_oid = int(max(ids)) + 1 if len(ids) else 1
                    new_o = pd.DataFrame([{
                        "id": next_oid, "buyer": active_session_user, "item": item_label,
                        "target_qty": int(order_qty), "current_qty": 0, "reward_diamonds": int(ask_price),
                        "enchants": "; ".join(ench_strs), "counter_price": "", "markup_pct": "",
                        "fulfiller": "", "status": "open", "note": order_note,
                    }]).astype(object)
                    base_df = df_orders if not df_orders.empty else pd.DataFrame(columns=ORDER_COLS)
                    commit_orders(pd.concat([base_df, new_o], ignore_index=True))
                    st.session_state.order_nonce += 1
                    st.rerun()

    # ── Filters ──
    f1, f2 = st.columns([4, 1])
    with f1:
        status_filter = st.radio(T["o_show"], ["all"] + STATUS_ORDER, horizontal=True,
                                 format_func=lambda s: T[f"st_{s}"], label_visibility="collapsed")
    with f2:
        only_mine = st.checkbox(T["o_mine"], disabled=not active_session_user)

    view = df_orders.copy()
    if not view.empty:
        if status_filter != "all":
            view = view[view["status"] == status_filter]
        if only_mine and me:
            view = view[(view["buyer"].astype(str).str.lower() == me) | (view["fulfiller"].astype(str).str.lower() == me)]
        view = view.assign(_n=pd.to_numeric(view["id"], errors="coerce")).sort_values("_n", ascending=False)

    if view.empty:
        st.info(T["o_none"])

    for _, o in view.iterrows():
        oid = ival(o["id"])
        status = str(o["status"])
        if status not in STATUS_ORDER: status = "open"
        buyer_l = str(o["buyer"]).strip().lower()
        fulf = str(o["fulfiller"]).strip()
        fulf_l = fulf.lower()
        ask, counter, pct, final = order_prices(o)
        target, curr = max(1, ival(o["target_qty"], 1)), ival(o["current_qty"])

        is_owner = bool(me) and me == buyer_l
        is_crafter = bool(me) and bool(fulf_l) and me == fulf_l
        can_buyer = is_owner or is_admin_acting_as_admin
        can_crafter = is_crafter or is_admin_acting_as_admin

        with st.container(border=True, key=f"card_order_{oid}"):
            left, right = st.columns([3, 2])
            with left:
                head = (f'<div class="item-name">{esc(str(o["item"]))}<span class="qty">×{target}</span>'
                        f'<span class="pill pill-{status}">{esc(T["st_" + status])}</span></div>')
                meta = f'<div class="meta">Order #{oid}. {esc(T["o_by"])} <b>{esc(str(o["buyer"]))}</b>'
                if fulf: meta += f'. {esc(T["o_crafter"])} <b>{esc(fulf)}</b>'
                meta += '</div>'
                st.markdown(head + meta, unsafe_allow_html=True)
                ench_list = parse_enchants(o["enchants"])
                if ench_list:
                    st.markdown(chips_html(ench_list), unsafe_allow_html=True)
                if str(o["note"]).strip():
                    st.markdown(f'<div class="note">{esc(str(o["note"]))}</div>', unsafe_allow_html=True)

                cells = f'<div class="price-cell"><small>{esc(T["o_asking"])}</small><span class="px-price{" strike" if final != ask and status != "open" else ""}">{ask} 💎</span></div>'
                if status != "open" and final != ask:
                    detail = f"{counter if counter > 0 else ask} 💎"
                    if pct > 0: detail += f" + {pct:g}%"
                    cells += f'<div class="price-cell"><small>{esc(T["o_quote"])} ({esc(detail)})</small><span class="px-price">{final} 💎</span></div>'
                st.markdown(f'<div class="price-row">{cells}</div>', unsafe_allow_html=True)

                if target > 1 and status in ["progress", "done"]:
                    st.progress(min(1.0, curr / target))
                    st.caption(f"{curr} / {target}")
            with right:
                # ----- OPEN: a crafter takes it -----
                if status == "open":
                    if active_session_user and (not is_owner or is_admin_acting_as_admin):
                        with st.expander(T["o_take"]):
                            my_price = st.number_input(T["o_your_price"], min_value=1, value=max(1, ask), key=f"tk_price_{oid}")
                            my_pct = st.select_slider(T["o_markup"], options=[0, 2, 5, 10, 15, 20, 25, 30, 40, 50], value=0, key=f"tk_pct_{oid}")
                            my_final = calc_final(my_price, my_pct)
                            st.markdown(f'<div class="meta">{esc(T["o_final_prev"])}</div><span class="px-price">{my_final} 💎</span>', unsafe_allow_html=True)
                            same_as_ask = (my_final == ask)
                            label = T["o_take_asking"] if same_as_ask else T["o_send_quote"]
                            if st.button(label, type="primary", key=f"tk_go_{oid}", use_container_width=True):
                                if same_as_ask:
                                    update_order(oid, fulfiller=active_session_user, counter_price="", markup_pct="", status="progress")
                                else:
                                    update_order(oid, fulfiller=active_session_user, counter_price=int(my_price), markup_pct=my_pct, status="quoted")
                                st.rerun()
                    if can_buyer:
                        with st.expander(T["o_edit_ask"]):
                            new_ask = st.number_input(T["o_ask"], min_value=1, value=max(1, ask), key=f"ed_ask_{oid}")
                            if st.button(T["o_save"], key=f"ed_go_{oid}", use_container_width=True):
                                update_order(oid, reward_diamonds=int(new_ask))
                                st.rerun()
                        if st.button(T["o_cancel"], key=f"cx_{oid}", use_container_width=True):
                            remove_order(oid)
                            st.rerun()

                # ----- QUOTED: buyer accepts or declines -----
                elif status == "quoted":
                    if can_buyer:
                        if st.button(f"{T['o_accept']} ({final} 💎)", type="primary", key=f"acc_{oid}", use_container_width=True):
                            update_order(oid, status="progress")
                            st.rerun()
                        if st.button(T["o_decline"], key=f"dec_{oid}", use_container_width=True):
                            update_order(oid, fulfiller="", counter_price="", markup_pct="", status="open")
                            st.rerun()
                    elif can_crafter:
                        st.caption(T["o_wait_buyer"])
                    if can_crafter:
                        if st.button(T["o_withdraw"], key=f"wd_{oid}", use_container_width=True):
                            update_order(oid, fulfiller="", counter_price="", markup_pct="", status="open")
                            st.rerun()

                # ----- IN PROGRESS: crafter delivers -----
                elif status == "progress":
                    if can_crafter:
                        if target > 1:
                            new_curr = st.number_input(T["o_delivered_qty"], min_value=0, max_value=target, value=min(curr, target), key=f"dq_{oid}")
                            if new_curr != curr:
                                update_order(oid, current_qty=int(new_curr))
                                st.rerun()
                        if st.button(T["o_deliver"], type="primary", key=f"dl_{oid}", use_container_width=True):
                            ledger = st.session_state.df_ledger
                            if ledger is None or ledger.empty:
                                ledger = pd.DataFrame(columns=["timestamp", "seller", "buyer", "item", "amount", "final_price"])
                            ench_txt = str(o["enchants"]).strip()
                            item_txt = f"{o['item']} [{ench_txt}]" if ench_txt else str(o["item"])
                            rec = pd.DataFrame([{"timestamp": datetime.now().isoformat(), "seller": fulf, "buyer": o["buyer"],
                                                 "item": item_txt, "amount": target, "final_price": f"{final} Diamonds"}])
                            st.session_state.df_ledger = pd.concat([ledger, rec], ignore_index=True)
                            save_sheet_data(st.session_state.df_ledger, "sales_ledger")
                            update_order(oid, current_qty=target, status="done")
                            st.rerun()
                    if is_admin_acting_as_admin:
                        if st.button(T["o_cancel"], key=f"cxp_{oid}", use_container_width=True):
                            remove_order(oid)
                            st.rerun()

                # ----- DONE -----
                else:
                    if can_buyer:
                        if st.button("🗑️", key=f"rm_{oid}", help=T["o_cancel"], use_container_width=True):
                            remove_order(oid)
                            st.rerun()

# ==========================================
# TAB 3: TRACKER & ARRESTS / TRESTY
# ==========================================
with tab3:
    st.header(lang == "English" and "⚡ Teleport Tracker & ⚖️ Arrest Record Logs" or "⚡ Tracker portů a ⚖️ Evidence Trestů")
    df_tps = st.session_state.df_tps
    df_jail = st.session_state.df_jail

    st.subheader(lang == "English" and "🕵️ Teleport Quota Checker" or "🕵️ Kontrola kvóty teleportů")
    tp_username = st.text_input(lang == "English" and "Player Minecraft Account Name" or "Minecraft jméno hráče", value=active_session_user if active_session_user else "").strip().lower()

    if tp_username:
        if df_tps is None or df_tps.empty or 'username' not in df_tps.columns:
            df_tps = pd.DataFrame(columns=["username", "remaining_tps"])

        user_row = df_tps[df_tps['username'].astype(str).str.lower() == tp_username]

        if user_row.empty:
            curr_tps = MAX_TPS
            new_tp = pd.DataFrame([{"username": tp_username, "remaining_tps": curr_tps}])
            df_tps = pd.concat([df_tps, new_tp], ignore_index=True)
            st.session_state.df_tps = df_tps
            save_sheet_data(df_tps, "tps")
        else:
            curr_tps = int(user_row.iloc[0]['remaining_tps'])

        st.metric(lang == "English" and "Teleports Available Today" or "Dnes zbývající teleporty", f"{curr_tps} / {MAX_TPS}")

        if is_admin_acting_as_admin:
            st.markdown("##### 🛠️ Admin Quota Quick Modification")
            match_idx = df_tps[df_tps['username'].astype(str).str.lower() == tp_username].index[0]

            # The widget key is scoped per-username and cleared whenever the +/-1 buttons
            # change the value behind its back, otherwise the stale widget value would be
            # treated as a fresh manual edit and re-saved over the new value.
            tp_widget_key = f"admin_tp_int_{tp_username}"
            new_tp_selection = st.number_input("Set Teleport Balance Value:", min_value=0, max_value=100, value=curr_tps, key=tp_widget_key)
            if new_tp_selection != curr_tps:
                df_tps.at[match_idx, 'remaining_tps'] = int(new_tp_selection)
                st.session_state.df_tps = df_tps
                save_sheet_data(df_tps, "tps")
                st.rerun()

            c_plus, c_minus = st.columns(2)
            with c_plus:
                if st.button("➕ Add 1 Teleport Token", use_container_width=True):
                    df_tps.at[match_idx, 'remaining_tps'] = curr_tps + 1
                    st.session_state.df_tps = df_tps
                    save_sheet_data(df_tps, "tps")
                    st.session_state.pop(tp_widget_key, None)
                    st.rerun()
            with c_minus:
                if st.button("➖ Deduct 1 Teleport Token", use_container_width=True):
                    df_tps.at[match_idx, 'remaining_tps'] = max(0, curr_tps - 1)
                    st.session_state.df_tps = df_tps
                    save_sheet_data(df_tps, "tps")
                    st.session_state.pop(tp_widget_key, None)
                    st.rerun()

    st.markdown("---")

    st.subheader(lang == "English" and "⚖️ Server Prison & Jail Registry" or "⚖️ Serverový Vězeňský Rejstřík (Tresty)")
    if is_admin_acting_as_admin:
        with st.expander(lang == "English" and "🚨 Sentence Player to Jail" or "🚨 Uvěznit / Potrestat hráče"):
            jail_user = st.text_input(lang == "English" and "Convicted Player Username" or "Uživatelské jméno hříšníka").strip().lower()
            jail_reason = st.text_input(lang == "English" and "Crime / Reason for Sentence" or "Důvod trestu / Přestupek")
            jail_duration = st.number_input(lang == "English" and "Sentence Duration (Hours)" or "Doba trestu (v hodinách)", min_value=1, value=24)

            if st.button(lang == "English" and "Execute Arrest Warrant" or "Uplatnit trest", type="primary"):
                if jail_user:
                    until_time = (datetime.now() + timedelta(hours=jail_duration)).isoformat()
                    if df_jail.empty or 'username' not in df_jail.columns:
                        df_jail = pd.DataFrame(columns=["username", "jail_reason", "jail_until"])

                    if jail_user in df_jail['username'].astype(str).str.lower().values:
                        idx = df_jail[df_jail['username'].astype(str).str.lower() == jail_user].index[0]
                        df_jail.at[idx, 'jail_reason'] = jail_reason
                        df_jail.at[idx, 'jail_until'] = until_time
                    else:
                        new_jail = pd.DataFrame([{"username": jail_user, "jail_reason": jail_reason, "jail_until": until_time}])
                        df_jail = pd.concat([df_jail, new_jail], ignore_index=True)
                    st.session_state.df_jail = df_jail
                    save_sheet_data(df_jail, "jail")
                    st.success(f"⚖️ {jail_user} jailed successfully.")
                    st.rerun()

    if not df_jail.empty and "jail_until" in df_jail.columns:
        active_jails = df_jail[df_jail['jail_until'].astype(str).str.strip() != ""]
        if not active_jails.empty:
            for j_idx, j_row in active_jails.iterrows():
                with st.container(border=True, key=f"card_jail_{j_idx}"):
                    st.markdown(f'<div class="item-name">🔒 {esc(str(j_row["username"]).upper())}</div>', unsafe_allow_html=True)
                    st.write(f"**{lang == 'English' and 'Reason' or 'Důvod'}:** {j_row['jail_reason']}")
                    st.caption(f"Remaining: {format_time_remaining(j_row['jail_until'])}")
                    if is_admin_acting_as_admin:
                        if st.button("Pardon / Release", key=f"unjail_{j_row['username']}"):
                            df_jail.at[j_idx, 'jail_reason'] = ""
                            df_jail.at[j_idx, 'jail_until'] = ""
                            save_sheet_data(df_jail, "jail")
                            st.rerun()

# ==========================================
# TAB 4: CODES / SLEVOVÉ KÓDY
# ==========================================
with tab4:
    st.header(T["code_header"])
    df_codes = st.session_state.df_codes
    df_trades = st.session_state.df_trades
    df_claimed = st.session_state.df_claimed

    if active_session_user:
        with st.expander(T["create_code"]):
            new_code_str = st.text_input(T["code_input"], value="VOLBA25").strip().upper()
            code_discount = st.slider(T["code_pct"], 1, 100, 15)
            selected_scope = st.radio(T["code_scope"], [T["scope_global"], T["scope_choose_one"], T["scope_specific"]])

            target_ids_val = "GLOBAL"
            if selected_scope == T["scope_choose_one"]: target_ids_val = "CHOOSE_ONE"
            elif selected_scope == T["scope_specific"]: target_ids_val = st.text_input(T["specific_help"]).strip()

            banned_items_input = st.text_input(T["code_banned_expl"])
            usage_limit = st.slider("Usage Limit per Player" if lang == "English" else "Limit použití na hráče", min_value=1, max_value=10, value=1)

            if st.button(T["btn_create_code"], type="primary"):
                if new_code_str:
                    is_duplicate = False
                    if not df_codes.empty and "code" in df_codes.columns:
                        if new_code_str in df_codes['code'].astype(str).str.upper().values:
                            is_duplicate = True

                    if is_duplicate:
                        existing_code = df_codes[df_codes['code'].astype(str).str.upper() == new_code_str].iloc[0]
                        max_allowed_uses = int(existing_code.get('max_uses', 1)) if pd.notna(existing_code.get('max_uses')) else 1

                        already_claimed_count = 0
                        if not df_claimed.empty and "code" in df_claimed.columns:
                            already_claimed_count = len(df_claimed[(df_claimed['username'].astype(str) == str(active_session_user)) & (df_claimed['code'].astype(str).str.upper() == new_code_str)])

                        remaining_slots = max(0, max_allowed_uses - already_claimed_count)
                        if remaining_slots > 0:
                            bulk_claims = [{"username": active_session_user, "code": new_code_str} for _ in range(remaining_slots)]
                            df_claims_new = pd.DataFrame(bulk_claims)
                            st.session_state.df_claimed = pd.concat([df_claimed, df_claims_new], ignore_index=True)
                            save_sheet_data(st.session_state.df_claimed, "claimed_codes")

                        st.error(f"❌ Duplicate generation blocked! Code `{new_code_str}` already exists. All available uses have been consumed for your account and it is now permanently invalid for you.")
                    else:
                        passed_ownership_check = True
                        banned_tokens = [t.strip() for t in banned_items_input.split(",") if t.strip()]
                        for token in banned_tokens:
                            if token.isdigit():
                                matched_listing = df_trades[df_trades['id'].astype(float) == float(token)]
                                if not matched_listing.empty:
                                    listing_owner = str(matched_listing.iloc[0].get('seller', '')).strip().lower()
                                    if listing_owner != active_session_user.lower() and not is_admin_acting_as_admin:
                                        passed_ownership_check = False

                        if not passed_ownership_check:
                            st.error(T["not_owned_err"])
                        else:
                            new_entry = pd.DataFrame([{"code": new_code_str, "creator": active_session_user, "discount": code_discount, "target_ids": target_ids_val, "banned_items": banned_items_input.strip(), "max_uses": usage_limit}])
                            st.session_state.df_codes = pd.concat([df_codes, new_entry], ignore_index=True)
                            save_sheet_data(st.session_state.df_codes, "codes")
                            st.rerun()

        if not df_codes.empty and "code" in df_codes.columns:
            st.subheader("📋 Your Active Promo Codes & Analytics" if lang == "English" else "📋 Vaše Slevové Kódy a Statistiky")

            for c_idx, c_row in df_codes.iterrows():
                current_code_name = str(c_row['code']).upper()
                creator_lower = str(c_row.get('creator', '')).strip().lower()
                viewer_lower = active_session_user.lower()

                # ─── ADMIN FEATURE: ADMIN VISUALIZES AND CONTROLS EVERY CODE GLOBALLY (hidden while impersonating) ───
                if is_admin_acting_as_admin or creator_lower == viewer_lower:
                    code_claims_df = pd.DataFrame()
                    claims_count = 0
                    if not df_claimed.empty and "code" in df_claimed.columns:
                        code_claims_df = df_claimed[df_claimed['code'].astype(str).str.upper() == current_code_name]
                        claims_count = len(code_claims_df)

                    with st.container(border=True, key=f"card_code_{c_idx}"):
                        col_info, col_act = st.columns([4, 2])
                        with col_info:
                            st.markdown(f'<div class="item-name">🎟️ {esc(current_code_name)}<span class="qty">{esc(str(c_row["discount"]))}% off</span></div>', unsafe_allow_html=True)
                            st.caption(f"Created by: {c_row['creator']} | Max Uses Per Player: {c_row.get('max_uses', 1)}")
                            st.markdown(f"📈 **Total Claims recorded:** `{claims_count}`")

                        with col_act:
                            if st.button("❌ Terminate Code", key=f"del_code_{current_code_name}", use_container_width=True):
                                st.session_state.df_codes = df_codes.drop(c_idx)
                                save_sheet_data(st.session_state.df_codes, "codes")
                                st.rerun()

                            if claims_count > 0:
                                if st.button("♻️ Wipe Total Usage", key=f"wipe_all_{current_code_name}", use_container_width=True):
                                    st.session_state.df_claimed = df_claimed[df_claimed['code'].astype(str).str.upper() != current_code_name]
                                    save_sheet_data(st.session_state.df_claimed, "claimed_codes")
                                    st.rerun()

                        # ─── ADMIN FEATURE: ADMIN MANUALLY INJECTS CUSTOM TARGET CLAIMS (hidden while impersonating) ───
                        if is_admin_acting_as_admin:
                            with st.expander("🛠️ Admin: Inject New Code Target Usage Entry"):
                                inject_target_user = st.text_input("Username to record use for:", key=f"inj_usr_{current_code_name}").strip().lower()
                                if st.button("Force Inject Custom Claim Entry", key=f"inj_btn_{current_code_name}"):
                                    if inject_target_user:
                                        new_claim_row = pd.DataFrame([{"username": inject_target_user, "code": current_code_name}])
                                        st.session_state.df_claimed = pd.concat([df_claimed, new_claim_row], ignore_index=True)
                                        save_sheet_data(st.session_state.df_claimed, "claimed_codes")
                                        st.success(f"Injected usage claim entry for {inject_target_user}!")
                                        st.rerun()

                        if claims_count > 0:
                            with st.expander(f"🔍 View Users / Delete Specific Usage ({claims_count})"):
                                for claim_idx, claim_row in code_claims_df.iterrows():
                                    claim_user = claim_row['username']
                                    c_user_col, c_btn_col = st.columns([4, 2])
                                    with c_user_col:
                                        st.text(f"👤 Player: {claim_user}")
                                    with c_btn_col:
                                        if st.button("Delete Entry", key=f"rem_entry_{current_code_name}_{claim_user}_{claim_idx}"):
                                            st.session_state.df_claimed = df_claimed.drop(claim_idx)
                                            save_sheet_data(st.session_state.df_claimed, "claimed_codes")
                                            st.rerun()
