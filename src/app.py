import html
import textwrap

import folium
import matplotlib.pyplot as plt
import streamlit as st
from streamlit_folium import st_folium

from data_loader import load_places
from distance import trip_day_distance, trip_total_distance
from ga_optimizer import optimize_trip


DAY_COLORS = [
    "#2563eb",
    "#16a34a",
    "#dc2626",
    "#9333ea",
    "#ea580c",
    "#0f766e",
    "#be123c",
]

FOLIUM_COLORS = [
    "blue",
    "green",
    "red",
    "purple",
    "orange",
    "cadetblue",
    "darkred",
]

INTERESTS = ["museum", "park", "music", "theater", "comedy"]

SLOT_ICONS = {
    "breakfast": "☕",
    "meal": "🍽️",
    "activity": "📍",
    "evening": "🌙",
}

CATEGORY_ICONS = {
    "museum": "🏛️",
    "park": "🌳",
    "music": "🎵",
    "theater": "🎭",
    "comedy": "😂",
    "landmark": "⭐",
    "attraction": "⭐",
}


def generate_place_explanation(
    place: dict,
    day_number: int,
    selected_interests: list[str],
) -> str:
    return (
        f"This stop fits naturally into Day {day_number}, balancing NYC highlights "
        "with the selected trip preferences."
    )


@st.cache_data
def cached_load_places() -> list[dict]:
    return load_places()


def initialize_state() -> None:
    if "page" not in st.session_state:
        st.session_state.page = "setup"
    if "selected_interests_setup" not in st.session_state:
        st.session_state.selected_interests_setup = ["museum", "park", "music"]


def apply_custom_css() -> None:
    st.markdown(
        """
        <style>
        header[data-testid="stHeader"] {
            background: transparent;
            height: 0rem;
        }
        div[data-testid="stToolbar"] {
            visibility: hidden;
            height: 0%;
            position: fixed;
        }
        .stApp {
            background: #f5f7fb;
        }
        .block-container {
            padding-top: 1rem;
            padding-bottom: 2rem;
            max-width: 100%;
        }
        .setup-wrap {
            max-width: 680px;
            margin: 2rem auto 0 auto;
            text-align: center;
        }
        .setup-title {
            font-size: 3rem;
            font-weight: 820;
            color: #10233f;
            margin-bottom: 0.4rem;
        }
        .setup-subtitle {
            color: #526173;
            font-size: 1.05rem;
            line-height: 1.55;
            margin-bottom: 2rem;
        }
        .panel-card {
            background: white;
            border: 1px solid #e1e7ef;
            border-radius: 18px;
            padding: 22px;
            box-shadow: 0 12px 32px rgba(20, 35, 60, 0.08);
        }
        .top-nav {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            height: 52px;
            color: white;
            background: #10233f;
            z-index: 99990;
            display: flex;
            align-items: center;
            padding: 0 24px;
            box-shadow: 0 8px 22px rgba(16, 35, 63, 0.22);
        }
        .top-nav-brand {
            font-size: 1.18rem;
            font-weight: 820;
        }
        div.st-key-new_trip_nav {
            position: fixed;
            top: 7px;
            right: 22px;
            z-index: 100000;
            width: 170px;
        }
        div.st-key-new_trip_nav button {
            background: #ffffff;
            color: #10233f;
            border: 1px solid rgba(255, 255, 255, 0.65);
            min-height: 36px;
            height: 36px;
            padding: 0 16px;
            box-shadow: none;
        }
        div.st-key-new_trip_nav button:hover {
            background: #eaf2ff;
            color: #10233f;
        }
        .metric-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 12px;
            margin-bottom: 12px;
        }
        .metric-card {
            background: white;
            border: 1px solid #e4e8f0;
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 8px 24px rgba(20, 35, 60, 0.07);
        }
        .metric-label {
            color: #64748b;
            font-size: 0.84rem;
            margin-bottom: 5px;
        }
        .metric-value {
            color: #0f172a;
            font-size: 1.35rem;
            font-weight: 780;
        }
        .selected-card {
            background: #fff7ed;
            border: 1px solid #fdba74;
            border-radius: 16px;
            padding: 16px;
            margin-bottom: 12px;
        }
        .day-title {
            font-weight: 780;
        }
        .stop-card {
            border: 1px solid #e7edf5;
            border-radius: 12px;
            padding: 13px 15px;
            margin: 10px 0;
            background: #fbfdff;
        }
        .stop-card.iconic {
            border-color: #f4c95d;
            background: #fffaf0;
        }
        .stop-slot {
            color: #475569;
            font-size: 0.82rem;
            font-weight: 760;
            text-transform: uppercase;
        }
        .stop-name {
            color: #0f172a;
            font-size: 1.04rem;
            font-weight: 780;
            margin: 3px 0 6px 0;
        }
        .stop-meta {
            color: #64748b;
            font-size: 0.9rem;
        }
        .iconic-badge {
            display: inline-block;
            background: #fde68a;
            color: #7c4a03;
            border-radius: 999px;
            padding: 2px 8px;
            font-size: 0.76rem;
            font-weight: 760;
            margin-left: 6px;
        }
        .map-card {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 10px;
            box-shadow: 0 12px 32px rgba(20, 35, 60, 0.08);
        }
        .map-sticky {
            position: sticky;
            top: 72px;
        }
        .map-card iframe {
            border-radius: 12px;
        }
        div[data-testid="stExpander"] {
            border-radius: 12px;
            border-color: #e1e7ef;
            margin-bottom: 8px;
            background: #ffffff;
        }
        div[data-testid="stButton"] button {
            border-radius: 999px;
            min-height: 42px;
            font-weight: 700;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def format_slot(slot: str) -> str:
    return slot.replace("_", " ").title()


def get_slot_icon(slot: str) -> str:
    return SLOT_ICONS.get(slot, "📍")


def get_category_icon(category: str) -> str:
    return CATEGORY_ICONS.get(category, "📍")


def marker_icon_for_place(slot: str, category: str) -> str:
    if category in CATEGORY_ICONS:
        return CATEGORY_ICONS[category]
    return SLOT_ICONS.get(slot, "📍")


def escape(value) -> str:
    return html.escape(str(value))


def render_html(content: str) -> None:
    st.markdown(textwrap.dedent(content).strip(), unsafe_allow_html=True)


def create_fitness_figure(fitness_history: list[float]):
    generations = range(1, len(fitness_history) + 1)
    final_fitness = fitness_history[-1] if fitness_history else 0

    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.plot(
        generations,
        fitness_history,
        marker="o",
        markersize=3,
        linewidth=1.8,
    )
    ax.set_title(f"GA Fitness Progress - Final: {final_fitness:.2f}")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Best Fitness")
    ax.grid(True, linestyle="--", alpha=0.6)
    fig.tight_layout()
    return fig


def render_metric_card(label: str, value: str) -> str:
    return f"""
    <div class="metric-card">
        <div class="metric-label">{escape(label)}</div>
        <div class="metric-value">{escape(value)}</div>
    </div>
    """


def render_stop_card(
    item: dict,
    day_number: int,
    selected_interests: list[str],
) -> str:
    slot = item["slot"]
    place = item["place"]
    category = str(place.get("category", ""))
    importance = str(place.get("importance", "regular"))
    is_iconic = importance == "iconic"
    iconic_badge = '<span class="iconic-badge">⭐ Iconic</span>' if is_iconic else ""
    card_class = "stop-card iconic" if is_iconic else "stop-card"
    explanation = generate_place_explanation(place, day_number, selected_interests)

    return textwrap.dedent(
        f"""
        <div class="{card_class}">
            <div class="stop-slot">
                {get_slot_icon(slot)} {escape(format_slot(slot))}
            </div>
            <div class="stop-name">
                {escape(place['name'])} {iconic_badge}
            </div>
            <div class="stop-meta">
                {get_category_icon(category)} {escape(category)}
                &nbsp;|&nbsp; rating {place['rating']}
                &nbsp;|&nbsp; importance {escape(importance)}
            </div>
            <div class="stop-meta" style="margin-top: 8px;">
                {escape(explanation)}
            </div>
        </div>
        """
    ).strip()


def find_clicked_place(trip: list[list[dict]], clicked: dict | None) -> dict | None:
    if not clicked:
        return None

    clicked_lat = clicked.get("lat")
    clicked_lng = clicked.get("lng")
    if clicked_lat is None or clicked_lng is None:
        return None

    for day_number, day_plan in enumerate(trip, start=1):
        for item in day_plan:
            place = item["place"]
            if (
                abs(place["latitude"] - clicked_lat) < 0.00001
                and abs(place["longitude"] - clicked_lng) < 0.00001
            ):
                return {
                    "day_number": day_number,
                    "slot": item["slot"],
                    "place": place,
                }

    return None


def create_trip_map(trip: list[list[dict]]) -> folium.Map:
    all_places = [item["place"] for day in trip for item in day]

    if not all_places:
        return folium.Map(location=[40.7128, -74.0060], zoom_start=11)

    center_latitude = sum(place["latitude"] for place in all_places) / len(all_places)
    center_longitude = sum(place["longitude"] for place in all_places) / len(all_places)

    trip_map = folium.Map(
        location=[center_latitude, center_longitude],
        zoom_start=12,
        tiles="CartoDB positron",
    )

    for day_index, day_plan in enumerate(trip):
        color = FOLIUM_COLORS[day_index % len(FOLIUM_COLORS)]
        route_color = DAY_COLORS[day_index % len(DAY_COLORS)]
        route_points = []

        for item in day_plan:
            slot = item["slot"]
            place = item["place"]
            category = str(place.get("category", ""))
            location = [place["latitude"], place["longitude"]]
            route_points.append(location)
            emoji = marker_icon_for_place(slot, category)

            popup_text = (
                f"<b>{escape(place['name'])}</b><br>"
                f"Day: {day_index + 1}<br>"
                f"Slot: {escape(format_slot(slot))}<br>"
                f"Category: {escape(category)}<br>"
                f"Rating: {place['rating']}"
            )

            folium.Marker(
                location=location,
                popup=folium.Popup(popup_text, max_width=260),
                tooltip=f"Day {day_index + 1}: {format_slot(slot)}",
                icon=folium.DivIcon(
                    html=f"""
                    <div style="
                        font-size: 22px;
                        width: 34px;
                        height: 34px;
                        line-height: 32px;
                        text-align: center;
                        background: white;
                        border: 3px solid {route_color};
                        border-radius: 999px;
                        box-shadow: 0 3px 10px rgba(0,0,0,0.22);
                    ">{emoji}</div>
                    """
                ),
            ).add_to(trip_map)

        folium.PolyLine(
            route_points,
            color=color,
            weight=4,
            opacity=0.75,
            tooltip=f"Day {day_index + 1} route",
        ).add_to(trip_map)

    return trip_map


def clear_trip_and_return() -> None:
    for key in [
        "trip",
        "best_fitness",
        "fitness_history",
        "generated_interests",
        "generated_days",
        "generated_pace",
        "selected_place",
    ]:
        st.session_state.pop(key, None)
    st.session_state.page = "setup"
    st.rerun()


def render_results_navbar() -> None:
    render_html(
        """
        <script>
        document.body.classList.add("results-mode");
        </script>
        <div class="top-nav">
            <div class="top-nav-brand">NYCFlow</div>
        </div>
        """
    )
    st.button(
        "Plan a new trip",
        key="new_trip_nav",
        on_click=clear_trip_and_return,
        use_container_width=True,
    )


def render_setup_page() -> None:
    render_html(
        """
        <script>
        document.body.classList.remove("results-mode");
        </script>
        """
    )
    render_html(
        """
        <div class="setup-wrap">
            <div class="setup-title">Plan your NYC trip</div>
            <div class="setup-subtitle">
                Choose your pace and interests. NYCFlow will use a Genetic
                Algorithm to optimize a multi-day route across restaurants,
                attractions, parks, museums, and evening experiences.
            </div>
        </div>
        """
    )

    _, center, _ = st.columns([1, 1.25, 1])
    with center:
        with st.container(border=False):
            render_html('<div class="panel-card">')
            days = st.number_input("Number of days", min_value=1, max_value=7, value=2)
            pace = st.selectbox("Pace", ["low", "regular", "high"], index=1)
            st.caption("Low = relaxed | Regular = balanced | High = packed")

            st.markdown("**Interests**")
            selected_interests = st.pills(
                "Choose interests",
                INTERESTS,
                selection_mode="multi",
                default=st.session_state.selected_interests_setup,
                label_visibility="collapsed",
            )
            st.session_state.selected_interests_setup = list(selected_interests)

            st.write("")
            generate_button = st.button(
                "Generate Trip",
                type="primary",
                use_container_width=True,
            )
            render_html("</div>")

    if generate_button:
        places = cached_load_places()
        selected_interests = list(selected_interests)

        with st.spinner("Optimizing your NYC itinerary..."):
            trip, best_fitness, fitness_history = optimize_trip(
                days=int(days),
                pace=pace,
                selected_interests=selected_interests,
                places=places,
            )

        st.session_state.trip = trip
        st.session_state.best_fitness = best_fitness
        st.session_state.fitness_history = fitness_history
        st.session_state.generated_interests = selected_interests
        st.session_state.generated_days = int(days)
        st.session_state.generated_pace = pace
        st.session_state.selected_place = None
        st.session_state.page = "results"
        st.rerun()


def render_selected_place_card(selected_place: dict | None, interests: list[str]) -> None:
    if not selected_place:
        return

    item = {
        "slot": selected_place["slot"],
        "place": selected_place["place"],
    }
    day_number = selected_place["day_number"]
    render_html(
        f"""
        <div class="selected-card">
            <div class="stop-slot">Selected place</div>
            {render_stop_card(item, day_number, interests)}
        </div>
        """
    )


def render_day_expanders(trip: list[list[dict]], interests: list[str]) -> None:
    for day_number, day_plan in enumerate(trip, start=1):
        color = DAY_COLORS[(day_number - 1) % len(DAY_COLORS)]
        label = f"Day {day_number}"
        with st.expander(label, expanded=False):
            render_html(
                f"""
                <div style="
                    border-left: 6px solid {color};
                    padding-left: 12px;
                    margin-bottom: 8px;
                    color: #10233f;
                    font-weight: 780;
                ">
                    Route details
                </div>
                """
            )
            for item in day_plan:
                st.markdown(
                    render_stop_card(item, day_number, interests),
                    unsafe_allow_html=True,
                )


def render_results_page() -> None:
    if "trip" not in st.session_state:
        st.session_state.page = "setup"
        st.rerun()

    trip = st.session_state.trip
    best_fitness = st.session_state.best_fitness
    fitness_history = st.session_state.fitness_history
    interests = st.session_state.generated_interests
    days = st.session_state.generated_days
    pace = st.session_state.generated_pace
    total_distance = trip_total_distance(trip)

    render_results_navbar()

    left, right = st.columns([1, 1], gap="large")

    with right:
        render_html('<div class="map-sticky">')
        render_html('<div class="map-card">')
        if not trip or not any(day for day in trip):
            st.info("No map data available.")
        else:
            trip_map = create_trip_map(trip)
            map_result = st_folium(
                trip_map,
                use_container_width=True,
                height=760,
                key="trip_map",
            )
            clicked_place = find_clicked_place(
                trip,
                map_result.get("last_object_clicked") if map_result else None,
            )
            if clicked_place:
                st.session_state.selected_place = clicked_place
        render_html("</div>")
        render_html("</div>")

    with left:
        st.markdown(
            f"### Your itinerary · {days} day(s) · {pace} pace"
        )
        st.caption(
            f"Interests: {', '.join(interests) if interests else 'none'}"
        )
        metrics_html = textwrap.dedent(
            f"""
            <div class="metric-grid">
                {render_metric_card("Total distance", f"{total_distance:.2f} km")}
                {render_metric_card("Best fitness", f"{best_fitness:.2f}")}
                {render_metric_card("Places", str(sum(len(day) for day in trip)))}
                {render_metric_card("Days", str(days))}
            </div>
            """
        )
        render_html(metrics_html)

        st.markdown("#### Daily distances")
        distance_cols = st.columns(len(trip))
        for index, day_plan in enumerate(trip):
            distance_cols[index].metric(
                f"Day {index + 1}",
                f"{trip_day_distance(day_plan):.2f} km",
            )

        render_selected_place_card(st.session_state.get("selected_place"), interests)
        render_day_expanders(trip, interests)

        with st.expander("Fitness progress", expanded=False):
            st.pyplot(create_fitness_figure(fitness_history))


def main() -> None:
    st.set_page_config(page_title="NYCFlow", layout="wide")
    initialize_state()
    apply_custom_css()

    if st.session_state.page == "results":
        render_results_page()
    else:
        render_setup_page()


if __name__ == "__main__":
    main()
