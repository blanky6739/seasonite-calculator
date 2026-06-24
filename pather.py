from importlib import import_module
from shared import (Actions,
                    focus_names,
                    max_distance,
                    max_acts,
                    max_refines,
                    max_stabilises)

caches = [getattr(import_module(
    f"map_{module_name}"), "cache") for module_name in focus_names]


def best_choice(state, outcome: int = 0):
    """returns all best choices for the given outcome"""
    win_percentages = tuple(zip(Actions.choices, (act[outcome] for act in (
        caches[x][state][x] for x in range(3)))))

    maxima = []
    highest = max(win_percentages, key=lambda x: x[1])[
        1]  # gets the maximum win %

    for act, chance in win_percentages:
        if chance == highest:
            maxima.append(act)  # gets all acts with max win %

    return maxima


def clamp(state):
    return (state[0], state[1],
            max(state[2], state[0] - (max_acts - max_refines)),
            max(state[3], state[0] - (max_acts - max_stabilises)))


def next_state(state, distance, act=Actions.knock_hard):
    state = (state[0] + 1, state[1] + distance,
             state[2] + (act == Actions.refine),
             state[3] + (act == Actions.stabilise))
    return clamp(state)


def get_percentage(state, cache_num, focus=0):
    return float(caches[cache_num][state][focus][cache_num] * 100)


def get_percentages_str(state, focus=0):
    return " | ".join(f"{get_percentage(state, cache_num, focus):<19}%" for cache_num in range(3))


def get_act_percentages_str(state):
    return "\n| " + " |\n| ".join(
        f"{act.name:<15} | " + get_percentages_str(state, focus) for
        focus, act in enumerate(Actions.choices)) + \
        " |"


table_title = f"\n| {'Action':<15} | " + \
    " | ".join(f"{name:^20}" for name in ("Final Super Epic",
                                          "Both Super Epics",
                                          "Epic or Super Epic")) + \
    " |"

table_break = "\n" + "-" * 86

while True:
    if 'n' in (input_state := input("Input a state? (state/n)\n").lower()):
        curr_state = (0, 0, 0, 0)
    else:
        curr_state = eval(input_state)

    auto_best = int(input("\n".join((
        "\nWhich outcome to automatically choose to optimize for?",
        "    1 Final Super Epic",
        "    2 Top-Grade Super Epic",
        "    3 High-Grade Epic",
        "    4 None\n")))) - 1

    if auto_best in range(3):
        cache = caches[auto_best]  # focus will remain on this until restart
    else:
        auto_best = None
    while curr_state[0] < 8 and curr_state[1] <= 15:
        print(table_break,
              table_title,
              table_break,
              get_act_percentages_str(curr_state),
              table_break,
              f"\n| {'1st Best Choice':<15} |",
              " | ".join(
                  f"{max(zip(Actions.choices, (caches[x][curr_state][y][x] for y in range(3))), key=lambda z: z[1])[0].name:^20}" for x in range(3)),
              # genuinely horrible code but it was fun to work it out
              # biases primacy but whatever
              # (caches[x][curr_state][y][x] for y in range(3)) gets win % for each focus
              # zip(Actions.choices, per focus win %) matches the win % for each focus to an act
              # "{max(act-win %), key=lambda z: z[1])[0].name:^20}" gets the max % for a focus
              # f"max focus act-win % for x in range(3)) gets the best act for each focus
              table_break)

        print("Steps: {}, Distance: {}, Refines Done: {}, Stabilisers Added: {}".format(
            *curr_state))

        if auto_best is None:
            choice = Actions.choices[int(input("\nWhich choice?\n" +
                                               "\n".join(f"    {x+1} {y}" for x, y in enumerate(Actions.choices)) +
                                               "\n")) - 1]
        else:
            bests = best_choice(curr_state, auto_best)
            if len(bests) == 1:
                choice = bests[0]
            # if the chance is equal, ask the user
            else:
                choice = bests[int(input("\nMultiple best choices. Choose between:\n" +
                                         "\n".join(f"    {x+1} {y.name}" for x, y in enumerate(bests)) +
                                         "\n")) - 1]

        if (curr_state[2] >= 3 and choice == Actions.refine) or (curr_state[3] >= 3 and choice == Actions.stabilise):
            print("\nNot Possible.")
            continue

        print(f"\nChoice: {choice.name}")

        if (dist := int(input(
                f"How far did you move? (from {choice.outcomes[0]} to {choice.outcomes[-1]})\n"))) not in choice.outcomes:
            print("\nNot possible.")
            continue

        curr_state = next_state(curr_state, dist, choice.name)

    match curr_state[1]:
        case 15:
            outputs = ("Super Epic", "Super Epic")
        case 13:
            outputs = ("Rare", "Super Epic")
        case 12 | 11 | 10:
            outputs = ("Epic", "Epic")
        case _:
            outputs = ("Rare", "Epic")
    print("\n\nHigh-grade output:\n    {}\nTop-grade output:\n    {}\n\n".format(*outputs))
