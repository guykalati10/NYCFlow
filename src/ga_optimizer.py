import time

import pygad

from fitness import calculate_trip_fitness
from trip_structure import get_slots_for_pace


INVALID_SLOT_PENALTY = 10000
DUPLICATE_PLACE_PENALTY = 1000


def build_indices_by_type(places: list[dict]) -> dict[str, list[int]]:
    indices_by_type = {}

    for index, place in enumerate(places):
        place_type = str(place.get("type", "")).strip().lower()

        if place_type not in indices_by_type:
            indices_by_type[place_type] = []

        indices_by_type[place_type].append(int(index))

    return indices_by_type


def build_slot_sequence(days: int, pace: str) -> list[str]:
    slots = get_slots_for_pace(pace)
    return slots * days


def build_slot_valid_indices(
    slot_sequence: list[str],
    indices_by_type: dict[str, list[int]],
) -> list[list[int]]:
    slot_valid_indices = []

    for slot in slot_sequence:
        if not indices_by_type.get(slot):
            raise ValueError(f"No places available for required slot type: {slot}")

        slot_valid_indices.append(indices_by_type[slot])

    return slot_valid_indices


def build_gene_space(slot_valid_indices: list[list[int]]) -> list[dict[str, int]]:
    return [
        {
            "low": 0,
            "high": len(valid_indices),
        }
        for valid_indices in slot_valid_indices
    ]


def get_ga_settings(days: int) -> dict:
    if days <= 3:
        return {
            "generations": 200,
            "population": 120,
            "parents": 30,
            "mutation_probability": 0.08,
        }

    if days <= 5:
        return {
            "generations": 400,
            "population": 220,
            "parents": 55,
            "mutation_probability": 0.10,
        }

    return {
        "generations": 350,
        "population": 180,
        "parents": 45,
        "mutation_probability": 0.10,
    }


def solution_to_trip(
    solution,
    days: int,
    pace: str,
    places: list[dict],
    slot_valid_indices: list[list[int]],
) -> list[list[dict]]:
    slots = get_slots_for_pace(pace)
    slots_per_day = len(slots)
    trip = []

    for day_index in range(days):
        day_plan = []

        for slot_index, slot in enumerate(slots):
            gene_index = day_index * slots_per_day + slot_index
            local_index = int(solution[gene_index])
            real_place_index = slot_valid_indices[gene_index][local_index]
            place = places[real_place_index]

            day_plan.append(
                {
                    "slot": slot,
                    "place": place,
                }
            )

        trip.append(day_plan)

    return trip


def constraint_penalty(
    solution,
    slot_sequence: list[str],
    places: list[dict],
    slot_valid_indices: list[list[int]],
) -> float:
    penalty = 0.0
    used_indices = set()

    for gene_index, required_type in enumerate(slot_sequence):
        local_index = int(solution[gene_index])
        valid_indices = slot_valid_indices[gene_index]

        if local_index < 0 or local_index >= len(valid_indices):
            penalty += INVALID_SLOT_PENALTY
            continue

        real_place_index = valid_indices[local_index]
        place = places[real_place_index]
        actual_type = str(place.get("type", "")).strip().lower()

        if actual_type != required_type:
            penalty += INVALID_SLOT_PENALTY

        if real_place_index in used_indices:
            penalty += DUPLICATE_PLACE_PENALTY
        else:
            used_indices.add(real_place_index)

    return penalty


def optimize_trip(days: int, pace: str, selected_interests: list[str], places: list[dict]):
    slot_sequence = build_slot_sequence(days, pace)
    indices_by_type = build_indices_by_type(places)
    slot_valid_indices = build_slot_valid_indices(slot_sequence, indices_by_type)
    gene_space = build_gene_space(slot_valid_indices)
    settings = get_ga_settings(days)
    fitness_history = []

    def fitness_func(ga_instance, solution, solution_idx):
        penalty = constraint_penalty(
            solution,
            slot_sequence,
            places,
            slot_valid_indices,
        )

        if penalty >= INVALID_SLOT_PENALTY:
            return -penalty

        trip = solution_to_trip(solution, days, pace, places, slot_valid_indices)
        return calculate_trip_fitness(trip, selected_interests) - penalty

    def on_generation(ga_instance):
        _, best_fitness, _ = ga_instance.best_solution()
        fitness_history.append(best_fitness)

        generation = ga_instance.generations_completed
        if generation % 10 == 0:
            population_fitness = ga_instance.last_generation_fitness
            average_fitness = sum(population_fitness) / len(population_fitness)
            print(
                f"Generation {generation}: "
                f"best fitness = {best_fitness:.2f}, "
                f"average fitness = {average_fitness:.2f}"
            )

    print(f"Total places: {len(places)}")
    print(f"Number of genes: {len(slot_sequence)}")
    print(f"Slot sequence: {slot_sequence}")
    print(
        "Valid option counts per gene: "
        f"{[len(valid_indices) for valid_indices in slot_valid_indices]}"
    )
    print(
        "GA settings: "
        f"generations={settings['generations']}, "
        f"population={settings['population']}, "
        f"parents={settings['parents']}, "
        f"mutation_probability={settings['mutation_probability']}"
    )

    ga_instance = pygad.GA(
        num_generations=settings["generations"],
        sol_per_pop=settings["population"],
        num_parents_mating=settings["parents"],
        num_genes=len(slot_sequence),
        gene_space=gene_space,
        gene_type=int,
        parent_selection_type="sss",
        crossover_type="single_point",
        mutation_type="random",
        mutation_probability=settings["mutation_probability"],
        mutation_by_replacement=True,
        fitness_func=fitness_func,
        on_generation=on_generation,
        allow_duplicate_genes=True,
        suppress_warnings=True,
    )

    start_time = time.perf_counter()
    ga_instance.run()
    runtime = time.perf_counter() - start_time
    print(f"Optimization runtime: {runtime:.2f} seconds")

    best_solution, best_fitness, _ = ga_instance.best_solution()
    best_trip = solution_to_trip(
        best_solution,
        days,
        pace,
        places,
        slot_valid_indices,
    )

    if not fitness_history:
        fitness_history.append(best_fitness)

    return best_trip, best_fitness, fitness_history
