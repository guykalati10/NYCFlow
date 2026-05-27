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
    "blue",
    "green",
    "red",
    "purple",
    "orange",
    "darkred",
    "cadetblue",
]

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
        f"This stop fits nicely into Day {day_number} as part of a balanced "
        "first-time NYC itinerary."
    )


@st.cache_data
def cached_load_places() -> list[dict]:
    return load_places()


def format_slot(slot: str) -> str:
    return slot.replace("_", " ").title()


def get_slot_icon(slot: str) -> str:
    return SLOT_ICONS.get(slot, "📍")


def get_category_icon(category: str) -> str:
    return CATEGORY_ICONS.get(category, "📍")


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
            padding-bottom: 3rem;
        }
        .hero {
            background: linear-gradient(135deg, #10233f 0%, #246b73 100%);
            color: white;
            padding: 28px 32px;
            border-radius: 18px;
            margin-bottom: 24px;
            box-shadow: 0 14px 35px rgba(16, 35, 63, 0.18);
        }
        .hero h1 {
            font-size: 2.7rem;
            margin: 0 0 4px 0;
            letter-spacing: 0;
        }
        .hero h3 {
            font-weight: 500;
            margin: 0 0 14px 0;
            color: #dbeafe;
        }
        .hero p {
            max-width: 850px;
            margin: 0;
            color: #edf6ff;
            line-height: 1.55;
        }
        .metric-card {
            background: white;
            border: 1px solid #e4e8f0;
            border-radius: 14px;
            padding: 18px 20px;
            box-shadow: 0 8px 24px rgba(20, 35, 60, 0.07);
        }
        .metric-label {
            color: #64748b;
            font-size: 0.88rem;
            margin-bottom: 6px;
        }
        .metric-value {
            color: #0f172a;
            font-size: 1.55rem;
            font-weight: 760;
        }
        .day-card {
            background: white;
            border: 1px solid #e1e7ef;
            border-radius: 16px;
            padding: 20px;
            margin: 0 0 20px 0;
            box-shadow: 0 8px 24px rgba(20, 35, 60, 0.06);
        }
        .day-title {
            font-size: 1.35rem;
            font-weight: 760;
            color: #10233f;
            margin-bottom: 14px;
        }
        .stop-card {
            border: 1px solid #e7edf5;
            border-radius: 12px;
            padding: 13px 15px;
            margin-top: 10px;
            background: #fbfdff;
        }
        .stop-card.iconic {
            border-color: #f4c95d;
            background: #fffaf0;
        }
        .stop-slot {
            color: #475569;
            font-size: 0.88rem;
            font-weight: 700;
            text-transform: uppercase;
        }
        .stop-name {
            color: #0f172a;
            font-size: 1.08rem;
            font-weight: 760;
            margin: 3px 0 6px 0;
        }
        .stop-meta {
            color: #64748b;
            font-size: 0.92rem;
        }
        .iconic-badge {
            display: inline-block;
            background: #fde68a;
            color: #7c4a03;
            border-radius: 999px;
            padding: 2px 8px;
            font-size: 0.78rem;
            font-weight: 700;
            margin-left: 6px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>NYCFlow</h1>
            <h3>AI-powered NYC itinerary optimizer</h3>
            <p>
                NYCFlow uses a Genetic Algorithm to search through many possible
                day-by-day plans, balancing travel distance, place quality,
                iconic NYC experiences, and your selected interests.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(label: str, value: str) -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{html.escape(label)}</div>
            <div class="metric-value">{html.escape(value)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def create_fitness_figure(fitness_history: list[float]):
    generations = range(1, len(fitness_history) + 1)
    final_fitness = fitness_history[-1] if fitness_history else 0

    fig, ax = plt.subplots(figsize=(9, 4.5))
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
        color = DAY_COLORS[day_index % len(DAY_COLORS)]
        route_points = []

        for item in day_plan:
            slot = item["slot"]
            place = item["place"]
            location = [place["latitude"], place["longitude"]]
            route_points.append(location)

            popup_text = (
                f"<b>{place['name']}</b><br>"
                f"Slot: {format_slot(slot)}<br>"
                f"Category: {place['category']}<br>"
                f"Rating: {place['rating']}"
            )

            folium.Marker(
                location=location,
                popup=folium.Popup(popup_text, max_width=260),
                tooltip=f"Day {day_index + 1}: {format_slot(slot)}",
                icon=folium.Icon(color=color),
            ).add_to(trip_map)

        folium.PolyLine(
            route_points,
            color=color,
            weight=4,
            opacity=0.75,
            tooltip=f"Day {day_index + 1} route",
        ).add_to(trip_map)

    return trip_map


def display_itinerary(trip: list[list[dict]], selected_interests: list[str]) -> None:
    for day_number, day_plan in enumerate(trip, start=1):
        stops_html = []

        for item in day_plan:
            slot = item["slot"]
            place = item["place"]
            category = str(place.get("category", ""))
            importance = str(place.get("importance", "regular"))
            is_iconic = importance == "iconic"
            iconic_badge = '<span class="iconic-badge">⭐ Iconic</span>' if is_iconic else ""
            card_class = "stop-card iconic" if is_iconic else "stop-card"
            explanation = generate_place_explanation(
                place,
                day_number,
                selected_interests,
            )

            stops_html.append(
                textwrap.dedent(
                    f"""
                    <div class="{card_class}">
                        <div class="stop-slot">
                            {get_slot_icon(slot)} {html.escape(format_slot(slot))}
                        </div>
                        <div class="stop-name">
                            {html.escape(place['name'])} {iconic_badge}
                        </div>
                        <div class="stop-meta">
                            {get_category_icon(category)} {html.escape(category)}
                            &nbsp;|&nbsp; rating {place['rating']}
                            &nbsp;|&nbsp; importance {html.escape(importance)}
                        </div>
                        <div class="stop-meta" style="margin-top: 8px;">
                            {html.escape(explanation)}
                        </div>
                    </div>
                    """
                ).strip()
            )

        html_content = textwrap.dedent(
            f"""
            <div class="day-card">
                <div class="day-title">Day {day_number}</div>
                {''.join(stops_html)}
            </div>
            """
        ).strip()

        st.markdown(
            html_content,
            unsafe_allow_html=True,
        )


def display_trip_results() -> None:
    trip = st.session_state.trip
    best_fitness = st.session_state.best_fitness
    fitness_history = st.session_state.fitness_history
    selected_interests = st.session_state.generated_interests
    days = st.session_state.generated_days
    pace = st.session_state.generated_pace
    total_distance = trip_total_distance(trip)

    st.success("Trip generated.")
    st.caption(
        f"{days} day(s) | {pace} pace | interests: "
        f"{', '.join(selected_interests) if selected_interests else 'none'}"
    )

    metric_columns = st.columns(4)
    with metric_columns[0]:
        render_metric_card("Total Distance", f"{total_distance:.2f} km")
    with metric_columns[1]:
        render_metric_card("Best Fitness", f"{best_fitness:.2f}")
    with metric_columns[2]:
        render_metric_card("Places", str(sum(len(day) for day in trip)))
    with metric_columns[3]:
        render_metric_card("Days", str(days))

    st.subheader("Distance Per Day")
    distance_columns = st.columns(len(trip))
    for index, day_plan in enumerate(trip):
        distance_columns[index].metric(
            f"Day {index + 1}",
            f"{trip_day_distance(day_plan):.2f} km",
        )

    itinerary_tab, map_tab, fitness_tab = st.tabs(
        ["Itinerary", "Map", "Fitness Progress"]
    )

    with itinerary_tab:
        display_itinerary(trip, selected_interests)

    with map_tab:
        if not trip or not any(day for day in trip):
            st.info("No map data available.")
        else:
            st.write("Rendering map...")
            trip_map = create_trip_map(st.session_state.trip)
            st_folium(
                trip_map,
                use_container_width=True,
                height=650,
            )

    with fitness_tab:
        st.pyplot(create_fitness_figure(fitness_history))


def main() -> None:
    st.set_page_config(page_title="NYCFlow", layout="wide")

    apply_custom_css()
    render_header()

    with st.sidebar:
        st.header("Plan Your Trip")
        st.caption("Choose the basic trip shape. The optimizer handles the route.")
        days = st.number_input("Number of days", min_value=1, max_value=7, value=2)
        st.subheader("Pace")
        pace = st.selectbox("Pace", ["low", "regular", "high"], index=1)
        st.caption("Low = relaxed | Regular = balanced | High = packed")
        st.subheader("Interests")
        selected_interests = st.multiselect(
            "Interests",
            ["museum", "park", "music", "theater", "comedy"],
            default=["museum", "park", "music"],
        )
        st.divider()
        generate_button = st.button("Generate NYC Trip", type="primary")

    if generate_button:
        places = cached_load_places()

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

    if "trip" not in st.session_state:
        st.info("Choose your trip settings, then generate an optimized NYC trip.")
        return

    display_trip_results()


if __name__ == "__main__":
    main()
