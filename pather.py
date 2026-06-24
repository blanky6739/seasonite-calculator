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
    return (state[0],
            max(state[1], 0),
            max(state[2], state[0] - (max_acts - max_refines)),
            max(state[3], state[0] - (max_acts - max_stabilises)))


def next_state(state, distance, act=Actions.knock_hard):
    state = (state[0] + 1, state[1] + distance,
             state[2] + (act == Actions.refine),
             state[3] + (act == Actions.stabilise))
    return clamp(state)


def float_format(num):
    num = str(float(num))
    if num.index(".") == 2:
        return num

    return "0" + num


def get_percentage(state, cache_num, focus=0):
    return float_format(caches[cache_num].get(state, ((0,) * 3,) * 3)[focus][cache_num] * 100)


def get_percentages_str(state, focus=0):
    return " | ".join(f"{get_percentage(state, cache_num, focus):<19}%" for cache_num in range(3))


def get_act_percentages_str(state):
    return "\n| " + " |\n| ".join(
        f"{act.name:<15} | " + get_percentages_str(state, focus) for
        focus, act in enumerate(Actions.choices)) + \
        " |"


def get_best_per_focus(state):
    best_per_focus = []
    for focus in range(3):
        win_percentages = (caches[focus].get(
            state, ((0,) * 3,) * 3)[y][focus] for y in range(3))
        act_win_percentages = zip(Actions.choices, win_percentages)
        best_per_focus.append(max(act_win_percentages, key=lambda x: x[1])[0])
    return best_per_focus


def get_best_per_focus_names(state):
    return (f"{act.name:^20}" for act in get_best_per_focus(state))


def get_best_per_focus_str(state):
    return f"\n| {'1st Best Choice':<15} | " + \
        " | ".join(get_best_per_focus_names(state)) + \
        " |"


table_title = f"\n| {'Action':<15} | " + \
    " | ".join(f"{name:^20}" for name in ("Final Super Epic",
                                          "Both Super Epics",
                                          "Epic or Super Epic")) + \
    " |"

table_break = "\n " + "-" * 86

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
        if auto_best == 1:
            max_acts = 7
        cache = caches[auto_best]  # focus will remain on this until restart
    else:
        auto_best = None

    while curr_state[0] < max_acts and curr_state[1] <= max_distance:
        print(table_break.join(("",
                                table_title,
                                get_act_percentages_str(curr_state),
                                get_best_per_focus_str(curr_state),
                                "")))

        print("Steps: {}, Distance: {}, Refines Done: {}, Stabilisers Added: {}".format(
            *curr_state))

        if auto_best is None:
            choices = [Actions.knock_hard]

            if curr_state[2] < max_refines:
                choices.append(Actions.refine)
            if curr_state[3] < max_stabilises:
                choices.append(Actions.stabilise)

            if len(choices) == 1:
                choice = choices[0]
            else:
                choice = choices[int(input("\nWhich choice?\n" +
                                           "\n".join(f"    {x+1} {y}" for x, y in enumerate(choices)) +
                                           "\n")) - 1]
        else:
            bests = best_choice(curr_state, auto_best)
            if len(bests) == 1:
                choice = bests[0]
            # if the chance is equal, ask the user
            else:
                choice = bests[int(input("\nMultiple best choices. Choose between:\n" +
                                         "\n".join(f"    {x+1} {y}" for x, y in enumerate(bests)) +
                                         "\n")) - 1]

        print(f"\nChoice: {choice}")

        if (dist := int(input(
                f"How far did you move? (from {choice.outcomes[0]} to {choice.outcomes[-1]})\n"))) not in choice.outcomes:
            print("\nNot possible.")
            continue

        curr_state = next_state(curr_state, dist, choice)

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
