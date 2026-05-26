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


def build_gene_space(slot_sequence: list[str], indices_by_type: dict[str, list[int]]):
    for slot in slot_sequence:
        if not indices_by_type.get(slot):
            raise ValueError(f"No places available for required slot type: {slot}")


def solution_to_trip(
    solution,
    days: int,
    pace: str,
    places: list[dict],
) -> list[list[dict]]:
    slots = get_slots_for_pace(pace)
    slots_per_day = len(slots)
    trip = []

    for day_index in range(days):
        day_plan = []

        for slot_index, slot in enumerate(slots):
            gene_index = day_index * slots_per_day + slot_index
            place_index = int(solution[gene_index])
            place = places[place_index]

            day_plan.append(
                {
                    "slot": slot,
                    "place": place,
                }
            )

        trip.append(day_plan)

    return trip


def constraint_penalty(solution, slot_sequence: list[str], places: list[dict]) -> float:
    penalty = 0.0
    used_indices = set()

    for gene, required_type in zip(solution, slot_sequence):
        place_index = int(gene)

        if place_index < 0 or place_index >= len(places):
            penalty += INVALID_SLOT_PENALTY
            continue

        place = places[place_index]
        actual_type = str(place.get("type", "")).strip().lower()

        if actual_type != required_type:
            penalty += INVALID_SLOT_PENALTY

        if place_index in used_indices:
            penalty += DUPLICATE_PLACE_PENALTY
        else:
            used_indices.add(place_index)

    return penalty


def optimize_trip(days: int, pace: str, selected_interests: list[str], places: list[dict]):
    slot_sequence = build_slot_sequence(days, pace)
    indices_by_type = build_indices_by_type(places)
    build_gene_space(slot_sequence, indices_by_type)
    gene_space = {"low": 0, "high": len(places)}
    fitness_history = []

    def fitness_func(ga_instance, solution, solution_idx):
        penalty = constraint_penalty(solution, slot_sequence, places)

        if penalty >= INVALID_SLOT_PENALTY:
            return -penalty

        trip = solution_to_trip(solution, days, pace, places)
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
    print(f"Gene space used: {gene_space}")

    ga_instance = pygad.GA(
        num_generations=200,
        sol_per_pop=120,
        num_parents_mating=30,
        num_genes=len(slot_sequence),
        gene_space=gene_space,
        gene_type=int,
        parent_selection_type="sss",
        crossover_type="single_point",
        mutation_type="random",
        mutation_probability=0.08,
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
    best_trip = solution_to_trip(best_solution, days, pace, places)

    if not fitness_history:
        fitness_history.append(best_fitness)

    return best_trip, best_fitness, fitness_history
