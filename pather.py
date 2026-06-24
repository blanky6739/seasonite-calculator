from map_0 import cache as cache_0
from map_1 import cache as cache_1
from map_2 import cache as cache_2

knock_hard = range(3, 7)  # 6+1
refine = range(-3, 3)  # 2+1
stabilise = range(5)  # 4+1
choices = (knock_hard, refine, stabilise)

range_to_act_name = {knock_hard: "Knock Hard",
                     refine: "Refine",
                     stabilise: "Add Stabilizer"}

cache_num = [cache_0, cache_1, cache_2]


def best_choice(state, outcome: int = 0):
    win_percentages = tuple(zip(choices, (act[outcome] for act in
                                          (cache[state][0], cache[state][1], cache[state][2]))))

    maxima = []
    highest = max(tuple(win_percentages), key=lambda x: x[1])[1]

    for act, chance in win_percentages:
        if chance == highest:
            maxima.append(act)

    return maxima


def clamp(state, max_acts=8):
    return (min(state[0], 6 if max_acts == 7 else state[0]), state[1],
            max(state[2], state[0] - (max_acts - 3)),
            max(state[3], state[0] - (max_acts - 3)))


def next_state(state, distance, act="Knock Hard", max_acts=8):
    state = (state[0] + 1, state[1] + distance,
             state[2] + (act == "Refine"),
             state[3] + (act == "Add Stabilizer"))
    return clamp(state, max_acts)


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
        cache = cache_num[auto_best]  # focus will remain on this until restart
    else:
        auto_best = None

    while curr_state[0] < 8 and curr_state[1] <= 15:
        print("\n", "-" * 85,
              f"\n| {'Action':<15} |",
              f"{'Final Super Epic':^20} |",
              f"{'Both Super Epics':^20} |",
              f"{'Epic or Super Epic':^20} |",
              "\n", "-" * 85,
              f"\n| {'Knock Hard':<15} |",
              " | ".join(
                  f"{float(cache_num[x][clamp(curr_state, 7 if x == 1 else 8)][0][x] * 100):<19}%" for x in range(3)),
              # " |\n", "-" * 85,
              f"|\n| {'Refine':<15} |",
              " | ".join(
                  f"{float(cache_num[x][clamp(curr_state, 7 if x == 1 else 8)][1][x] * 100):<19}%" for x in range(3)),
              # " |\n", "-" * 85,
              f"|\n| {'Add Stabiliser':<15} |",
              " | ".join(
                  f"{float(cache_num[x][clamp(curr_state, 7 if x == 1 else 8)][2][x] * 100):<19}%" for x in range(3)),
              "|\n", "-" * 85,
              f"\n| {'1st Best Choice':<15} |",
              " | ".join(
                  f"{range_to_act_name[max(zip(choices, (cache_num[x][clamp(curr_state, 7 if x == 1 else 8)][y][x] for y in range(3))), key=lambda z: z[1])[0]]:^20}" for x in range(3)),
              # genuinely horrible code but it was fun to work it out
              # biases primacy but whatever
              "|\n", "-" * 85)

        print("Steps: {}, Distance: {}, Refines Done: {}, Stabilisers Added: {}".format(
            *curr_state))

        if auto_best is None:
            choice = choices[int(input("\nWhich choice?\n" +
                                       "\n".join(f"    {x+1} {y}" for x, y in enumerate(range_to_act_name.values())) +
                                       "\n")) - 1]
        else:
            bests = best_choice(curr_state, auto_best)
            if len(bests) == 1:
                choice = bests[0]
            # if the chance is equal, ask the user
            else:
                choice = bests[int(input("\nMultiple best choices. Choose between:\n" +
                                         "\n".join(f"    {x+1} {range_to_act_name[y]}" for x, y in enumerate(bests)) +
                                         "\n")) - 1]

        if (curr_state[2] >= 3 and choice == refine) or (curr_state[3] >= 3 and choice == stabilise):
            print("\nNot Possible.")
            continue

        print(f"\nChoice: {range_to_act_name[choice]}")

        if (dist := int(input(
                f"How far did you move? (from {choice[0]} to {choice[-1]})\n"))) not in choice:
            print("\nNot possible.")
            continue

        curr_state = next_state(curr_state, dist, range_to_act_name[choice])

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
