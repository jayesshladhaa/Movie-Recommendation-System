import requests
import streamlit as st

# =============================
# CONFIG
# =============================
API_BASE = "https://movie-rec-466x.onrender.com"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")

# =============================
# STYLES — warm, editorial movie UI
# =============================
st.markdown(
    """
<style>
:root { --cream:#F4F0EB; --rose:#D5B0B0; --slate:#3B3B5E; --navy:#1A1D46; --paper:#fffdfb; }
.stApp { background:var(--cream); color:var(--navy); }
.block-container { padding-top:1rem; padding-bottom:3rem; max-width:1450px; }
header[data-testid="stHeader"] { background:transparent; }
[data-testid="stMarkdownContainer"] p { color:var(--navy); }
.small-muted { color:#68677d; font-size:.92rem; }
.movie-title { color:var(--navy); font-size:.94rem; line-height:1.25rem; min-height:2.5rem; font-weight:700; margin:.55rem 0 .3rem; }
.card { border:1px solid rgba(59,59,94,.14); border-radius:18px; padding:18px; background:var(--paper); box-shadow:0 8px 24px rgba(26,29,70,.055); }
[data-testid="stImage"] img { border-radius:12px; transition:transform .2s ease, box-shadow .2s ease; }
[data-testid="stImage"] img:hover { transform:translateY(-4px); box-shadow:0 14px 28px rgba(26,29,70,.18); }
.stButton > button { background:var(--rose); color:#000 !important; border:1px solid #c69b9b; border-radius:999px; font-weight:800 !important; min-height:2.35rem; transition:all .15s ease; }
.stButton > button:hover { background:#c99b9b; border-color:var(--slate); transform:translateY(-1px); }
.stButton > button p { color:#000 !important; font-weight:800 !important; }
[data-testid="stHorizontalBlock"] { align-items:flex-start; }
hr { border-color:rgba(59,59,94,.16); }
.nav-wrap { background:var(--paper); border:1px solid rgba(59,59,94,.13); border-radius:999px; padding:.45rem .9rem; margin-bottom:1.5rem; box-shadow:0 5px 18px rgba(26,29,70,.045); }
[data-testid="stRadio"] label { color:var(--navy) !important; font-weight:750; }
[data-testid="stSelectbox"] label, [data-testid="stSlider"] label { color:var(--navy) !important; font-weight:700; }
.hero { background:linear-gradient(115deg, #fffdfb 0%, #f0e5e2 100%); border:1px solid rgba(59,59,94,.12); border-radius:24px; padding:1.5rem 1.8rem; margin:.3rem 0 1.2rem; }
.hero-kicker { color:#77718b; text-transform:uppercase; letter-spacing:.12em; font-size:.75rem; font-weight:800; }
.hero-title { color:var(--navy); font-size:clamp(1.8rem,3vw,2.8rem); line-height:1.12; font-weight:850; margin:.35rem 0 .5rem; }
.hero-copy { color:#5f5c75; font-size:1rem; max-width:680px; }
.section-heading { color:var(--navy); font-size:1.35rem; font-weight:800; margin:.3rem 0 .15rem; }
div[data-testid="stTextInput"] input { border-radius:999px; background:#fffdfb; border:1px solid rgba(59,59,94,.22); min-height:3rem; }
.td-top { background:var(--paper); border:1px solid rgba(59,59,94,.12); border-radius:20px; padding:1rem 1.25rem; margin-bottom:1rem; box-shadow:0 8px 24px rgba(26,29,70,.06); }
.td-brand { text-align:center; }
.td-brand-mark { display:inline-block; color:var(--navy); font-size:1.85rem; font-weight:900; letter-spacing:-.065em; line-height:1.1; }
.td-brand-mark span { color:#b66e82; }
.td-brand-tag { color:#77718b; font-size:.68rem; letter-spacing:.19em; text-transform:uppercase; font-weight:800; margin-top:.2rem; }
.td-account button { background:var(--rose) !important; border:1px solid #c69b9b !important; color:#000 !important; font-weight:800 !important; border-radius:999px !important; white-space:nowrap; }
.td-search div[data-testid="stTextInput"] input { background:#f0f1f2; border:1px solid #d9d9e0; border-radius:10px; min-height:3.1rem; font-size:1rem; padding:0 1rem; box-shadow:inset 0 1px 2px rgba(26,29,70,.04); }
.td-search div[data-testid="stTextInput"] input:focus { border-color:var(--slate); box-shadow:0 0 0 3px rgba(59,59,94,.12); }
.td-tagline { color:#66647b; text-align:center; font-size:.92rem; margin:.15rem 0 1.25rem; }
.stButton > button { background:var(--rose); color:#000 !important; border:1px solid #c69b9b; border-radius:12px; font-weight:800 !important; min-height:2.35rem; transition:all .15s ease; box-shadow:0 3px 0 rgba(26,29,70,.10); }
.stButton > button:hover { background:#c99b9b; border-color:var(--slate); transform:translateY(-1px); }
.stButton > button p { color:#000 !important; font-weight:800 !important; }
.stButton > button:active { transform:translateY(1px); box-shadow:none; }
@media (max-width: 800px) { .block-container { padding-left:1rem; padding-right:1rem; } .td-top { border-radius:14px; padding:.65rem; } }


</style>
""",
    unsafe_allow_html=True,
)

# =============================
# STATE + ROUTING (single-file pages)
# =============================
if "view" not in st.session_state:
    st.session_state.view = "home"  # home | details | favorites
if "favorites" not in st.session_state:
    st.session_state.favorites = {}
if "selected_tmdb_id" not in st.session_state:
    st.session_state.selected_tmdb_id = None

qp_view = st.query_params.get("view")
qp_id = st.query_params.get("id")
if qp_view in ("home", "details", "favorites"):
    st.session_state.view = qp_view
if qp_id:
    try:
        st.session_state.selected_tmdb_id = int(qp_id)
        st.session_state.view = "details"
    except:
        pass


def goto_home():
    st.session_state.view = "home"
    st.query_params["view"] = "home"
    if "id" in st.query_params:
        del st.query_params["id"]
    st.rerun()


def goto_details(tmdb_id: int):
    st.session_state.view = "details"
    st.session_state.selected_tmdb_id = int(tmdb_id)
    st.query_params["view"] = "details"
    st.query_params["id"] = str(int(tmdb_id))
    st.rerun()


# =============================
# API HELPERS
# =============================
@st.cache_data(ttl=30)  # short cache for autocomplete
def api_get_json(path: str, params: dict | None = None):
    try:
        r = requests.get(f"{API_BASE}{path}", params=params, timeout=25)
        if r.status_code >= 400:
            return None, f"HTTP {r.status_code}: {r.text[:300]}"
        return r.json(), None
    except Exception as e:
        return None, f"Request failed: {e}"


def poster_grid(cards, cols=6, key_prefix="grid"):
    if not cards:
        st.info("No movies to show.")
        return

    rows = (len(cards) + cols - 1) // cols
    idx = 0
    for r in range(rows):
        colset = st.columns(cols)
        for c in range(cols):
            if idx >= len(cards):
                break
            m = cards[idx]
            idx += 1

            tmdb_id = m.get("tmdb_id")
            title = m.get("title", "Untitled")
            poster = m.get("poster_url")

            with colset[c]:
                if poster:
                    st.image(poster, use_container_width=True)
                else:
                    st.write("🖼️ No poster")

                action_left, action_right = st.columns([1, 1], gap="small")
                with action_left:
                    if st.button("View", key=f"{key_prefix}_open_{r}_{c}_{idx}_{tmdb_id}", use_container_width=True):
                        if tmdb_id:
                            goto_details(tmdb_id)
                with action_right:
                    saved = bool(tmdb_id and str(tmdb_id) in st.session_state.favorites)
                    label = "♥ Saved" if saved else "♡ Save"
                    if st.button(label, key=f"{key_prefix}_save_{r}_{c}_{idx}_{tmdb_id}", use_container_width=True):
                        if tmdb_id:
                            key = str(tmdb_id)
                            if key in st.session_state.favorites:
                                del st.session_state.favorites[key]
                            else:
                                st.session_state.favorites[key] = {
                                    "tmdb_id": tmdb_id, "title": title, "poster_url": poster
                                }
                            st.rerun()

                st.markdown(
                    f"<div class='movie-title'>{title}</div>", unsafe_allow_html=True
                )


def to_cards_from_tfidf_items(tfidf_items):
    cards = []
    for x in tfidf_items or []:
        tmdb = x.get("tmdb") or {}
        if tmdb.get("tmdb_id"):
            cards.append(
                {
                    "tmdb_id": tmdb["tmdb_id"],
                    "title": tmdb.get("title") or x.get("title") or "Untitled",
                    "poster_url": tmdb.get("poster_url"),
                }
            )
    return cards


# =============================
# IMPORTANT: Robust TMDB search parsing
# Supports BOTH API shapes:
# 1) raw TMDB: {"results":[{id,title,poster_path,...}]}
# 2) list cards: [{tmdb_id,title,poster_url,...}]
# =============================
def parse_tmdb_search_to_cards(data, keyword: str, limit: int = 24):
    """
    Returns:
      suggestions: list[(label, tmdb_id)]
      cards: list[{tmdb_id,title,poster_url}]
    """
    keyword_l = keyword.strip().lower()

    # A) If API returns dict with 'results'
    if isinstance(data, dict) and "results" in data:
        raw = data.get("results") or []
        raw_items = []
        for m in raw:
            title = (m.get("title") or "").strip()
            tmdb_id = m.get("id")
            poster_path = m.get("poster_path")
            if not title or not tmdb_id:
                continue
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": f"{TMDB_IMG}{poster_path}" if poster_path else None,
                    "release_date": m.get("release_date", ""),
                }
            )

    # B) If API returns already as list
    elif isinstance(data, list):
        raw_items = []
        for m in data:
            # might be {tmdb_id,title,poster_url}
            tmdb_id = m.get("tmdb_id") or m.get("id")
            title = (m.get("title") or "").strip()
            poster_url = m.get("poster_url")
            if not title or not tmdb_id:
                continue
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": poster_url,
                    "release_date": m.get("release_date", ""),
                }
            )
    else:
        return [], []

    # Word-match filtering (contains)
    matched = [x for x in raw_items if keyword_l in x["title"].lower()]

    # If nothing matched, fallback to raw list (so never blank)
    final_list = matched if matched else raw_items

    # Suggestions = top 10 labels
    suggestions = []
    for x in final_list[:10]:
        year = (x.get("release_date") or "")[:4]
        label = f"{x['title']} ({year})" if year else x["title"]
        suggestions.append((label, x["tmdb_id"]))

    # Cards = top N
    cards = [
        {"tmdb_id": x["tmdb_id"], "title": x["title"], "poster_url": x["poster_url"]}
        for x in final_list[:limit]
    ]
    return suggestions, cards


# =============================
# CINEVY TOP HEADER — centered identity, search, and watchlist
# =============================
left_spacer, brand_col, account_col = st.columns([1.2, 3.6, 1.2], vertical_alignment="center")
with brand_col:
    st.markdown(
        '<div class="td-brand"><div class="td-brand-mark">cine<span>vy</span></div>'
        '<div class="td-brand-tag">find your next favourite</div></div>',
        unsafe_allow_html=True,
    )
with account_col:
    if st.button("♥ My movies", key="my_movies", use_container_width=True):
        st.session_state.view = "favorites"
        st.query_params["view"] = "favorites"
        if "id" in st.query_params:
            del st.query_params["id"]
        st.rerun()

search_left, search_col, search_right = st.columns([1.2, 3.6, 1.2], vertical_alignment="center")
with search_col:
    typed = st.text_input("Search movies", placeholder="Find something great", label_visibility="collapsed", key="movie_search")
st.markdown(
    '<div class="td-tagline">A little curiosity. A great movie. Your next obsession starts here.</div>',
    unsafe_allow_html=True,
)

home_category = st.selectbox(
    "Feed", ["trending", "popular", "top_rated", "now_playing", "upcoming"],
    index=0, format_func=lambda x: x.replace("_", " ").title(),
    label_visibility="collapsed", key="feed_category",
)
grid_cols = 6

# =============================
# HEADER — discovery-first, inspired by TasteDive
# =============================
if st.session_state.view == "home":
    st.markdown("<div class='section-heading'>Movies worth discovering</div><div class='small-muted'>Find something great to watch next.</div>", unsafe_allow_html=True)
elif st.session_state.view == "favorites":
    st.markdown("<div class='section-heading'>Your saved movies</div><div class='small-muted'>A personal watchlist, saved in this session.</div>", unsafe_allow_html=True)
else:
    st.markdown("<div class='hero-kicker'>CineMatch · Movie discovery</div>", unsafe_allow_html=True)

# ==========================================================
# VIEW: HOME
# ==========================================================
if st.session_state.view == "home":
    # SEARCH MODE (Autocomplete + word-match results)
    if typed.strip():
        if len(typed.strip()) < 2:
            st.caption("Type at least 2 characters for suggestions.")
        else:
            data, err = api_get_json("/tmdb/search", params={"query": typed.strip()})

            if err or data is None:
                st.error(f"Search failed: {err}")
            else:
                suggestions, cards = parse_tmdb_search_to_cards(
                    data, typed.strip(), limit=24
                )

                # Dropdown
                if suggestions:
                    labels = ["-- Select a movie --"] + [s[0] for s in suggestions]
                    selected = st.selectbox("Suggestions", labels, index=0)

                    if selected != "-- Select a movie --":
                        # map label -> id
                        label_to_id = {s[0]: s[1] for s in suggestions}
                        goto_details(label_to_id[selected])
                else:
                    st.info("No suggestions found. Try another keyword.")

                st.markdown("### Results")
                poster_grid(cards, cols=grid_cols, key_prefix="search_results")

        st.stop()

    # HOME FEED MODE
    st.markdown(f"<div class='section-heading'>Popular movies · {home_category.replace('_',' ').title()}</div><div class='small-muted'>A few good places to start</div>", unsafe_allow_html=True)

    home_cards, err = api_get_json(
        "/home", params={"category": home_category, "limit": 24}
    )
    if err or not home_cards:
        st.error(f"Home feed failed: {err or 'Unknown error'}")
        st.stop()

    poster_grid(home_cards, cols=grid_cols, key_prefix="home_feed")

# ==========================================================
# VIEW: FAVORITES
# ==========================================================
elif st.session_state.view == "favorites":
    saved_cards = list(st.session_state.favorites.values())
    if not saved_cards:
        st.info("Your list is empty. Tap ♡ Save on any movie to add it here.")
    else:
        st.caption(f"{len(saved_cards)} saved movie(s)")
        poster_grid(saved_cards, cols=grid_cols, key_prefix="saved_movies")

# ==========================================================
# VIEW: DETAILS
# ==========================================================
elif st.session_state.view == "details":
    tmdb_id = st.session_state.selected_tmdb_id
    if not tmdb_id:
        st.warning("No movie selected.")
        if st.button("← Back to Home"):
            goto_home()
        st.stop()

    # Top bar
    a, b = st.columns([3, 1])
    with a:
        st.markdown("### 📄 Movie Details")
    with b:
        if st.button("← Back to Home"):
            goto_home()

    # Details (your FastAPI safe route)
    data, err = api_get_json(f"/movie/id/{tmdb_id}")
    if err or not data:
        st.error(f"Could not load details: {err or 'Unknown error'}")
        st.stop()

    # Layout: Poster LEFT, Details RIGHT
    left, right = st.columns([1, 2.4], gap="large")

    with left:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        if data.get("poster_url"):
            st.image(data["poster_url"], use_container_width=True)
        else:
            st.write("🖼️ No poster")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown(f"## {data.get('title','')}")
        release = data.get("release_date") or "-"
        genres = ", ".join([g["name"] for g in data.get("genres", [])]) or "-"
        st.markdown(
            f"<div class='small-muted'>Release: {release}</div>", unsafe_allow_html=True
        )
        st.markdown(
            f"<div class='small-muted'>Genres: {genres}</div>", unsafe_allow_html=True
        )
        st.markdown("---")
        st.markdown("### Overview")
        st.write(data.get("overview") or "No overview available.")
        st.markdown("</div>", unsafe_allow_html=True)

    if data.get("backdrop_url"):
        st.markdown("#### Backdrop")
        st.image(data["backdrop_url"], use_container_width=True)

    st.divider()
    st.markdown("### ✅ Recommendations")

    # Recommendations (TF-IDF + Genre) via your bundle endpoint
    title = (data.get("title") or "").strip()
    if title:
        bundle, err2 = api_get_json(
            "/movie/search",
            params={"query": title, "tfidf_top_n": 12, "genre_limit": 12},
        )

        if not err2 and bundle:
            st.markdown("#### 🔎 Similar Movies (TF-IDF)")
            poster_grid(
                to_cards_from_tfidf_items(bundle.get("tfidf_recommendations")),
                cols=grid_cols,
                key_prefix="details_tfidf",
            )

            st.markdown("#### 🎭 More Like This (Genre)")
            poster_grid(
                bundle.get("genre_recommendations", []),
                cols=grid_cols,
                key_prefix="details_genre",
            )
        else:
            st.info("Showing Genre recommendations (fallback).")
            genre_only, err3 = api_get_json(
                "/recommend/genre", params={"tmdb_id": tmdb_id, "limit": 18}
            )
            if not err3 and genre_only:
                poster_grid(
                    genre_only, cols=grid_cols, key_prefix="details_genre_fallback"
                )
            else:
                st.warning("No recommendations available right now.")
    else:
        st.warning("No title available to compute recommendations.")
