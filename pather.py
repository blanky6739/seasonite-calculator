from map import *

def win_chance(wins, outcome = "high super epic"):
    endings = sum(wins)
    if not endings:
        return 0

    if isinstance(outcome, str):
        try:
            outcome = ("high super epic", "top super epic", "epic").index(outcome) + 1
        except Exception:
            return 0

    match outcome:
        case 1:
            return wins[outcome]/sum(wins)
        case 2:
            return (wins[outcome] + wins[1])/sum(wins)
        case 3:
            return (wins[outcome] + wins[1])/sum(wins)
        case _:
            return 0

knock_hard = range(3, 7) # 6+1
refine = range(-3, 3) # 2+1
stabilise = range(5) # 4+1
choices = (knock_hard, refine, stabilise)

range_to_act_name = {knock_hard: "Knock Hard",
                     refine: "Refine",
                     stabilise: "Add Stabilizer"}

def best_choice(state, outcome: str = "high super epic"):
    win_percentages = [win_chance(act, outcome) for act in
                       (cache[state][0], cache[state][1], cache[state][2])]

    return max(zip(choices, win_percentages), key=lambda x: x[1])[0]

def next_state(state, distance, act = "Knock Hard"):
    return (state[0] + 1, state[1] + distance,
            state[2] + (act == "Refine"), state[3] + (act == "Add Stabilizer"))


auto_best = int(input("\n".join((
    "\nWhich outcome to automatically choose to optimize for?",
    "    1 Final Super Epic",
    "    2 Top-Grade Super Epic",
    "    3 High-Grade Epic",
    "    4 None\n"))))

if auto_best not in range(1, 4):
    auto_best = None

curr_state = (0, 0, 0, 0)

while True:
    print( "\n", "-" * 83,
        f"\n| {'Action':<14} |",
        f"{'Final Super Epic':<19} |",
        f"{'Both Super Epics':<19} |",
        f"{'Epic or Super Epic':<19}",
        " |\n", "-" * 83,
        f"\n| {'Knock Hard':<14} |",
            " | ".join(f"{win_chance(cache[curr_state][0], x):<19}" for x in range(1, 4)),
        # " |\n", "-" * 83,
        f" |\n| {'Refine':<14} |",
            " | ".join(f"{win_chance(cache[curr_state][1], x):<19}" for x in range(1, 4)),
        # " |\n", "-" * 83,
        f" |\n| {'Add Stabiliser':<14} |",
            " | ".join(f"{win_chance(cache[curr_state][2], x):<19}" for x in range(1, 4)),
        " |\n", "-" * 83, 
        f"\n| {'Best Choice':<14} |",
            " | ".join(f"{range_to_act_name[max(zip(choices, (win_chance(cache[curr_state][y], x) for y in range(3))), key=lambda z: z[1])[0]]:<19}" for x in range(1, 4)),
            # genuinely horrible code but it was fun to work it out
        " |\n", "-" * 83)

    print(f"Steps: {curr_state[0]}, Distance: {curr_state[1]}")

    if auto_best:
        choice = best_choice(curr_state)
        print(f"\nBest Choice: {range_to_act_name[choice]}")
    else:
        choice = choices[int(input("\n".join((
            "\nWhich choice?",
            "    1 Knock Hard",
            "    2 Refine",
            "    3 Add Stabiliser\n")))) - 1]
        print(f"\nChoice: {range_to_act_name[choice]}")

    if (dist := int(input(
        f"How far did you move? (from {choice[0]} to {choice[-1]})\n"))) not in choice:
        print("Not possible.")
        continue

    curr_state = next_state(curr_state, dist, range_to_act_name[choice])

    if curr_state[0] == 8 or curr_state[1] > 15:
        print("Done :3")
        curr_state = (0, 0, 0, 0)
