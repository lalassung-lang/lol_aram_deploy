import streamlit as st
import requests

DDRAGON_BASE = "https://ddragon.leagueoflegends.com"

# Data Dragon API가 실패하거나 아이템 이름이 변경됐을 때를 대비한 안전망
FALLBACK_ITEMS = {
    "infinity edge": "3031",
    "rabadon's deathcap": "3089",
    "zhonya's hourglass": "3157",
    "void staff": "3135",
    "morellonomicon": "3165",
    "shadowflame": "4645",
    "lich bane": "3100",
    "nashor's tooth": "3115",
    "banshee's veil": "3102",
    "cosmic drive": "4629",
    "rylai's crystal scepter": "3116",
    "bloodthirster": "3072",
    "lord dominik's regards": "3036",
    "mortal reminder": "3033",
    "phantom dancer": "3046",
    "rapid firecannon": "3094",
    "runaan's hurricane": "3085",
    "essence reaver": "3508",
    "the collector": "6676",
    "youmuu's ghostblade": "3142",
    "edge of night": "3814",
    "death's dance": "6333",
    "black cleaver": "3071",
    "eclipse": "6692",
    "blade of the ruined king": "3153",
    "serylda's grudge": "6694",
    "warmog's armor": "3083",
    "thornmail": "3075",
    "spirit visage": "3065",
    "randuin's omen": "3143",
    "dead man's plate": "3742",
    "gargoyle stoneplate": "3193",
    "frozen heart": "3110",
    "redemption": "3107",
    "staff of flowing water": "6616",
    "ardent censer": "3504",
    "mikael's blessing": "3222",
    "sorcerer's shoes": "3020",
    "berserker's greaves": "3006",
    "mercury's treads": "3111",
    "plated steelcaps": "3047",
    "ionian boots of lucidity": "3158",
    "boots of swiftness": "3009",
    "navori quickblades": "6675",
    "mercurial scimitar": "3139",
    "guardian angel": "3026",
    "statikk shiv": "3087",
    "abyssal mask": "3001",
    "locket of the iron solari": "3190",
    "imperial mandate": "4005",
    "moonstone renewer": "6617",
    "muramana": "3004",
    "sterak's gage": "3053",
    "kraken slayer": "6672",
    "sunfire aegis": "3068",
    "stormrazor": "3095",
    "luden's companion": "6655",
    "luden's tempest": "6655",
    "liandry's torment": "6653",
    "liandry's anguish": "6653",
}


@st.cache_data(ttl=86400)
def get_latest_version():
    try:
        resp = requests.get(f"{DDRAGON_BASE}/api/versions.json", timeout=5)
        resp.raise_for_status()
        return resp.json()[0]
    except Exception:
        return "14.24.1"


@st.cache_data(ttl=3600)
def load_champion_data(version: str) -> dict:
    try:
        url = f"{DDRAGON_BASE}/cdn/{version}/data/ko_KR/champion.json"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return resp.json()["data"]
    except Exception:
        return {}


@st.cache_data(ttl=3600)
def load_item_data(version: str) -> tuple[dict, dict]:
    """
    Returns:
        name_to_id: 영문 아이템 이름(소문자) → 아이템 ID
        id_to_ko_name: 아이템 ID → 한글 아이템 이름
    """
    name_to_id: dict[str, str] = {}
    id_to_ko_name: dict[str, str] = {}

    try:
        en_url = f"{DDRAGON_BASE}/cdn/{version}/data/en_US/item.json"
        en_data = requests.get(en_url, timeout=10).json()["data"]
        for item_id, info in en_data.items():
            name_to_id[info["name"].lower()] = item_id

        ko_url = f"{DDRAGON_BASE}/cdn/{version}/data/ko_KR/item.json"
        ko_data = requests.get(ko_url, timeout=10).json()["data"]
        for item_id, info in ko_data.items():
            id_to_ko_name[item_id] = info["name"]
    except Exception:
        pass

    for name, item_id in FALLBACK_ITEMS.items():
        if name not in name_to_id:
            name_to_id[name] = item_id

    return name_to_id, id_to_ko_name


def resolve_item(name: str, name_to_id: dict) -> str | None:
    return name_to_id.get(name.lower())


def champion_icon_url(version: str, champion_id: str) -> str:
    return f"{DDRAGON_BASE}/cdn/{version}/img/champion/{champion_id}.png"


def item_icon_url(version: str, item_id: str) -> str:
    return f"{DDRAGON_BASE}/cdn/{version}/img/item/{item_id}.png"


# ── Rune Data ────────────────────────────────────────────────

TREE_COLORS = {
    "precision": "#C8AA6E",
    "domination": "#D44242",
    "sorcery": "#9B6ACD",
    "resolve": "#3D9A54",
    "inspiration": "#49AAF5",
}


def _norm(s: str) -> str:
    return s.lower().replace(" ", "").replace("'", "").replace(":", "").replace("-", "")


@st.cache_data(ttl=3600)
def load_rune_data(version: str) -> list[dict]:
    """Data Dragon runesReforged.json (ko_KR) 로드."""
    try:
        url = f"{DDRAGON_BASE}/cdn/{version}/data/ko_KR/runesReforged.json"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return []


def rune_icon_url(icon_path: str) -> str:
    return f"{DDRAGON_BASE}/cdn/img/{icon_path}"


def find_rune_tree(trees: list[dict], tree_name: str) -> dict | None:
    n = _norm(tree_name)
    for t in trees:
        if _norm(t["key"]) == n:
            return t
    return None


def is_rune_selected(rune_key: str, selected_set: set[str]) -> bool:
    return _norm(rune_key) in selected_set


def build_selected_set(rune_config: dict) -> set[str]:
    s = {_norm(rune_config["keystone"])}
    for r in rune_config.get("primary_runes", []):
        s.add(_norm(r))
    for r in rune_config.get("secondary_runes", []):
        s.add(_norm(r))
    return s
