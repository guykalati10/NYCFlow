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
        st.subheader(f"Day {day_number}")

        for item in day_plan:
            slot = item["slot"]
            place = item["place"]

            with st.container(border=True):
                st.markdown(f"**{format_slot(slot)}:** {place['name']}")
                st.caption(
                    f"{place['category']} | rating {place['rating']} | "
                    f"{place.get('importance', 'regular')}"
                )
                st.write(
                    generate_place_explanation(
                        place,
                        day_number,
                        selected_interests,
                    )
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

    metric_columns = st.columns(3)
    metric_columns[0].metric("Total Distance", f"{total_distance:.2f} km")
    metric_columns[1].metric("Best Fitness", f"{best_fitness:.2f}")
    metric_columns[2].metric("Places", sum(len(day) for day in trip))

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

    st.title("NYCFlow")
    st.caption("Genetic Algorithm powered NYC itinerary planner")

    with st.sidebar:
        st.header("Trip Settings")
        days = st.number_input("Number of days", min_value=1, max_value=7, value=2)
        pace = st.selectbox("Pace", ["low", "regular", "high"], index=1)
        selected_interests = st.multiselect(
            "Interests",
            ["museum", "park", "music", "theater", "comedy"],
            default=["museum", "park", "music"],
        )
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
