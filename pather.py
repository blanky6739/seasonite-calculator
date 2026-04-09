from map import cache

def win_chance(wins, outcome = "high super epic"):
    if isinstance(outcome, str):
        try:
            outcome = ("high super epic", "top super epic", "epic").index(outcome)
        except Exception:
            return 0

    return wins[outcome]

knock_hard = range(3, 7) # 6+1
refine = range(-3, 3) # 2+1
stabilise = range(5) # 4+1
choices = (knock_hard, refine, stabilise)

range_to_act_name = {knock_hard: "Knock Hard",
                     refine: "Refine",
                     stabilise: "Add Stabilizer"}

def next_state(state, distance, act = "Knock Hard"):
    return (state[0] + 1, state[1] + distance,
                max(state[2] + (act == "Refine"), state[0] - 4) if state[0] > 4 else state[2] + (act == "Refine"),
                max(state[3] + (act == "Add Stabilizer"), state[0] - 4) if state[0] > 4 else state[3] + (act == "Add Stabilizer"))


auto_best = int(input("\n".join((
    "\nWhich outcome to automatically choose to optimize for?",
    "    1 Final Super Epic",
    "    2 Top-Grade Super Epic",
    "    3 High-Grade Epic",
    "    4 None\n")))) - 1

if auto_best not in range(3):
    auto_best = None

curr_state = (0, 0, 0, 0)

while True:
    print("\n", " " * 13, "-" * 68,
        f"\n{'':<13} |",
        f"{'Final Super Epic':<20} |",
        f"{'Both Super Epics':<20} |",
        f"{'Epic or Super Epic':<20}",
        "|\n", "-" * 82,
        f"\n| {'Best Choice':<11} |",
            " | ".join(f"{range_to_act_name[x[0]]:<20}" for x in cache[curr_state]),
            f"|\n| {'':<11} |",
            " | ".join(f"{float(x[1] * 100):<19}%" for x in cache[curr_state]),
        "|\n", "-" * 82)

    print("Steps: {}, Distance: {}, Refines Done: {}, Stabilisers Added: {}".format(*curr_state))

    if auto_best is None:
        choice = choices[int(input("\n".join((
            "\nWhich choice?",
            "    1 Knock Hard",
            "    2 Refine",
            "    3 Add Stabiliser\n")))) - 1]
        print(f"\nChoice: {range_to_act_name[choice]}")
    else:
        choice = cache[curr_state][auto_best][0]
        print(f"\nBest Choice: {range_to_act_name[choice]}")

    if (dist := int(input(
        f"How far did you move? (from {choice[0]} to {choice[-1]})\n"))) not in choice:
        print("Not possible.")
        continue

    curr_state = next_state(curr_state, dist, range_to_act_name[choice])

    if curr_state[0] == 8 or curr_state[1] > 15:
        print("\nDone :3")
        curr_state = (0, 0, 0, 0)
