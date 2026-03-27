import json
from pathlib import Path

import streamlit as st

from utils.data_loader import (
    get_latest_version,
    load_champion_data,
    load_item_data,
    load_rune_data,
    resolve_item,
    champion_icon_url,
    item_icon_url,
    rune_icon_url,
    find_rune_tree,
    build_selected_set,
    is_rune_selected,
    TREE_COLORS,
    _norm,
)

# ── Page config ──────────────────────────────────────────────
st.set_page_config(page_title="칼바람 빌드 추천", page_icon="⚔️", layout="centered")

ROOT = Path(__file__).parent

# ── Custom CSS ───────────────────────────────────────────────
css_file = ROOT / "styles" / "custom.css"
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

# ── Data loading ─────────────────────────────────────────────
@st.cache_data
def load_builds():
    with open(ROOT / "data" / "builds.json", encoding="utf-8") as f:
        return json.load(f)


version = get_latest_version()
_champ_dd = load_champion_data(version)
item_name_to_id, item_id_to_ko = load_item_data(version)
rune_trees = load_rune_data(version)
builds_raw = load_builds()
META = builds_raw["meta"]
CHAMPIONS = builds_raw["champions"]

ROLES = ["전체", "탱커", "파이터", "마법사", "원딜", "암살자", "서포터"]
TIER_COLORS = {
    "S": "#C89B3C",
    "A": "#0AC8B9",
    "B": "#1E7A31",
    "C": "#5B5A56",
    "D": "#9B1C1C",
}


# ── Helper: render item icons ────────────────────────────────
def render_items(item_names: list[str]) -> None:
    parts = ['<div class="item-row">']
    for name in item_names:
        iid = resolve_item(name, item_name_to_id)
        if iid:
            url = item_icon_url(version, iid)
            ko = item_id_to_ko.get(iid, name)
            parts.append(
                f'<div class="item-card">'
                f'<img src="{url}" class="item-icon" alt="{ko}" title="{ko}"'
                f' onerror="this.style.display=\'none\'">'
                f'<span class="item-name">{ko}</span></div>'
            )
        else:
            parts.append(
                f'<div class="item-card">'
                f'<div class="item-icon-placeholder">?</div>'
                f'<span class="item-name">{name}</span></div>'
            )
    parts.append("</div>")
    st.markdown("".join(parts), unsafe_allow_html=True)


# ── Helper: render in-game rune page ─────────────────────────
def _render_rune_page(rune_config: dict) -> None:
    """Data Dragon 룬 이미지를 사용해 인게임 스타일 룬 페이지 렌더링."""
    primary = find_rune_tree(rune_trees, rune_config["primary_tree"])
    secondary = find_rune_tree(rune_trees, rune_config["secondary_tree"])

    if not primary or not secondary:
        st.markdown(
            f'<div class="rune-info">'
            f'<span class="rune-keystone-badge">{rune_config["keystone"]}</span>'
            f'<span class="rune-trees">{rune_config["primary_tree"]} + {rune_config["secondary_tree"]}</span>'
            f"</div>",
            unsafe_allow_html=True,
        )
        return

    selected = build_selected_set(rune_config)
    pri_color = TREE_COLORS.get(_norm(rune_config["primary_tree"]), "#C89B3C")
    sec_color = TREE_COLORS.get(_norm(rune_config["secondary_tree"]), "#C89B3C")

    def _rune_slot_html(rune, sel, color, is_keystone=False):
        cls = "selected" if sel else "dimmed"
        size = "keystone" if is_keystone else ""
        border = f"border-color:{color};" if sel else ""
        glow = f"--glow:{color}40;" if sel else ""
        out = (
            f'<div class="rune-slot {cls}" style="{glow}">'
            f'<img src="{rune_icon_url(rune["icon"])}" class="rune-img {size}"'
            f' title="{rune["name"]}" style="{border}">'
        )
        if sel:
            out += f'<span class="rune-label">{rune["name"]}</span>'
        return out + "</div>"

    h = ['<div class="rune-page">']

    # ── LEFT: primary tree ──
    h.append('<div class="rune-col rune-primary">')
    h.append(
        f'<div class="rune-tree-header">'
        f'<img src="{rune_icon_url(primary["icon"])}" class="rune-tree-icon">'
        f'<span class="rune-tree-name" style="color:{pri_color};">{primary["name"]}</span>'
        f"</div>"
    )
    for idx, slot in enumerate(primary["slots"]):
        h.append('<div class="rune-row">')
        for rune in slot["runes"]:
            sel = is_rune_selected(rune["key"], selected)
            h.append(_rune_slot_html(rune, sel, pri_color, is_keystone=(idx == 0)))
        h.append("</div>")
    h.append("</div>")

    # ── RIGHT: secondary tree ──
    h.append('<div class="rune-col rune-secondary">')
    h.append(
        f'<div class="rune-tree-header">'
        f'<img src="{rune_icon_url(secondary["icon"])}" class="rune-tree-icon">'
        f'<span class="rune-tree-name" style="color:{sec_color};">{secondary["name"]}</span>'
        f"</div>"
    )
    for slot in secondary["slots"][1:]:
        h.append('<div class="rune-row">')
        for rune in slot["runes"]:
            sel = is_rune_selected(rune["key"], selected)
            h.append(_rune_slot_html(rune, sel, sec_color))
        h.append("</div>")
    h.append("</div>")

    h.append("</div>")
    st.markdown("".join(h), unsafe_allow_html=True)


# ── Header ───────────────────────────────────────────────────
st.markdown(
    f"""
    <div class="app-header">
        <h1>⚔️ 칼바람 빌드 추천</h1>
        <p class="patch-info">패치 {META['patch']} · 업데이트 {META['last_updated']}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Role filter ──────────────────────────────────────────────
selected_role = st.radio(
    "역할군 필터", ROLES, horizontal=True, label_visibility="collapsed"
)

if selected_role == "전체":
    filtered = CHAMPIONS
else:
    filtered = {k: v for k, v in CHAMPIONS.items() if v["role"] == selected_role}

if not filtered:
    st.info("해당 역할군의 챔피언 데이터가 아직 없습니다.")
    st.stop()

# ── Champion select ──────────────────────────────────────────
tier_order = {"S": 0, "A": 1, "B": 2, "C": 3, "D": 4}
champ_keys = sorted(
    filtered.keys(),
    key=lambda k: (tier_order.get(filtered[k]["tier"], 9), filtered[k]["name_ko"]),
)

selected = st.selectbox(
    "챔피언 선택",
    options=champ_keys,
    index=None,
    placeholder="챔피언을 선택하세요...",
    format_func=lambda k: f"{filtered[k]['name_ko']}  ({filtered[k]['tier']}티어)",
    label_visibility="collapsed",
)

if selected is None:
    st.markdown(
        '<div class="empty-state"><p>👆 챔피언을 선택하면 칼바람 추천 빌드를 보여드립니다!</p></div>',
        unsafe_allow_html=True,
    )
    st.stop()

# ── Build display ────────────────────────────────────────────
build = CHAMPIONS[selected]
icon = champion_icon_url(version, selected)
tier_color = TIER_COLORS.get(build["tier"], "#5B5A56")

# Champion card
st.markdown(
    f"""
    <div class="champ-card">
        <div class="champ-header">
            <img src="{icon}" class="champ-icon"
                 onerror="this.src='https://ddragon.leagueoflegends.com/cdn/{version}/img/profileicon/1.png'">
            <div class="champ-meta">
                <h2 class="champ-name">{build['name_ko']}</h2>
                <div class="champ-stats">
                    <span class="tier-badge" style="background:{tier_color};">{build['tier']}티어</span>
                    <span class="stat">승률 <b>{build['win_rate']}%</b></span>
                    <span class="stat">픽률 <b>{build['pick_rate']}%</b></span>
                </div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("---")

# Core items
st.markdown('<p class="section-title">🗡️ 코어 아이템</p>', unsafe_allow_html=True)
render_items(build["core_items"])

# Situational items
st.markdown('<p class="section-title">🛡️ 상황별 아이템</p>', unsafe_allow_html=True)
render_items(build["situational_items"])

# Boots
st.markdown('<p class="section-title">👟 신발</p>', unsafe_allow_html=True)
render_items(build["boots"])

# Skill order
st.markdown(
    f'<p class="section-title">📊 스킬 오더</p>'
    f'<div class="skill-order">{build["skill_order"]}</div>',
    unsafe_allow_html=True,
)

# Runes — in-game style page
st.markdown('<p class="section-title">🔮 룬</p>', unsafe_allow_html=True)
_render_rune_page(build["runes"])

# Tips
st.markdown(
    f"""
    <div class="tips-box">
        <p class="tips-title">💡 칼바람 팁</p>
        <p class="tips-text">{build['tips']}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Footer
st.markdown(
    """
    <div class="app-footer">
        <p>이 앱은 Riot Games와 관련이 없으며, Riot Games의 정책에 따라 제작되었습니다.</p>
        <p>게임 내 데이터의 저작권은 Riot Games에 있습니다.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
