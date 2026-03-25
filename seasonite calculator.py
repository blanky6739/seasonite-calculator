knock_hard = range(3, 7) # 6+1
refine = range(-3, 3) # 2+1
stabilise = range(5) # 4+1
choices = (knock_hard, refine, stabilise)

# Cache to avoid recomputing the same game states
state_cache = {}

range_to_act_name = {knock_hard: "Knock Hard",
                     refine: "Refine",
                     stabilise: "Add Stabilizer"}

act_to_offset = {knock_hard: -3,
                 refine: 3,
                 stabilise: 0}

class actions:
    def __init__(self, parent = None, act_added = None, distance_added = 0):
        if parent is None:
            self.act = None
            self.acts = 0
            self.distance = 0
            self.refines = 0
            self.stabilises = 0
            self.parent = None
        else:
            self.act = act_added
            self.acts = parent.acts + 1
            self.distance = 0 if (distance:=parent.distance + distance_added) < 0 else distance
            self.refines = parent.refines + (act_added == refine)
            self.stabilises = parent.stabilises + (act_added == stabilise)
            self.parent = parent

            if self.acts > 5: # if 6 set to 1, if 7 set to 2, if 8 set to 3
                self.refines = max(self.refines, self.acts - 5)
                self.stabilises = max(self.stabilises, self.acts - 5)


        self.knock_hard = [0, 0, 0, 0]
        self.refine = [0, 0, 0, 0]
        self.stabilise = [0, 0, 0, 0]

        self.knock_hard_children = [None] * 4
        self.refine_children = [None] * 6
        self.stabilise_children = [None] * 5

        self.act_to_children = {knock_hard: self.knock_hard_children,
                                refine: self.refine_children,
                                stabilise: self.stabilise_children}

        self.act_to_wins = {knock_hard: self.knock_hard,
                            refine: self.refine,
                            stabilise: self.stabilise}

    def refine_limit(self):
        return self.refines < 3

    def stabilise_limit(self):
        return self.stabilises < 3

    def distance_limit(self):
        return self.distance <= 15

    def act_limit(self):
        return self.acts < 8

    def add_child(self, child, distance):
        self.act_to_children[child.act][distance + act_to_offset[child.act]] = child

    def add_wins(self, winner, wins):
        wins_list = self.act_to_wins[winner.act]
        wins_list[0] += wins[0]
        wins_list[1] += wins[1]
        wins_list[2] += wins[2]
        wins_list[3] += wins[3]

    def best_choice(self, outcome: str = "high super epic"):
        win_percentages = [win_chance(act, outcome) for act in
                           (self.knock_hard, self.refine, self.stabilise)]

        return max(zip(choices, win_percentages), key=lambda x: x[1])

    def __str__(self):
        return f"act: {self.act}, past acts: {self.acts}, distance: {self.distance}"

    def __repr__(self):
        return f"act: {self.act}, past acts: {self.acts}, distance: {self.distance}\n" + \
               f"knock_hard: {self.knock_hard}, refine: {self.refine}, stabilise: {self.stabilise}"

def div(a, b):
    return 0 if b == 0 else a/b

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

def simulate(past_act):
    state_key = (past_act.acts, past_act.distance, past_act.refines, past_act.stabilises)

    if state_key in state_cache:
        cached_wins = state_cache[state_key]
        past_act.knock_hard[:] = cached_wins[0]
        past_act.refine[:] = cached_wins[1]
        past_act.stabilise[:] = cached_wins[2]
        return past_act.act_to_wins[past_act.best_choice()[0]]

    if not past_act.distance_limit():
        return [1, 0, 0, 0]

    if not past_act.act_limit():
        match past_act.distance:
            case 15:
                return [0, 1, 0, 0]
            case 13:
                return [0, 0, 1, 0]
            case 12:
                return [0, 0, 0, 1]
            case 11:
                return [0, 0, 0, 1]
            case _:
                return [1, 0, 0, 0]

    for act in choices:
        if act == refine and not past_act.refine_limit():
            continue
        if act == stabilise and not past_act.stabilise_limit():
            continue

        for distance in act:
            new_act = actions(past_act, act, distance)

            if new_act.act_limit():
                past_act.add_child(new_act, distance)

            wins = simulate(new_act)

            past_act.add_wins(new_act, wins)

    cached_wins = (tuple(past_act.knock_hard), tuple(past_act.refine), tuple(past_act.stabilise))
    state_cache[state_key] = cached_wins

    return past_act.act_to_wins[past_act.best_choice()[0]]


simulate(start := actions())

with open("seasonite cache.py", "w", encoding="utf-8") as f:
    f.write("cache = {\n")
    f.write("\n".join(map(lambda x: f"    {x[0]}: {x[1]},", state_cache.items())))
    f.write("\n}\n")
    f.close()

auto_best = int(input("\n".join((
    "\nWhich outcome to automatically choose to optimize for?",
    "    1 Final Super Epic",
    "    2 Top-Grade Super Epic",
    "    3 High-Grade Epic",
    "    4 None\n"))))

if auto_best not in range(1, 4):
    auto_best = None

while True:
    print(f"\n{'Action':<14}:",
            f"{'Final Super Epic':<19}",
            f"{'Both Super Epics':<19}",
            f"{'Epic or Super Epic':<19}",
        f"\n{'Knock Hard':<14}:",
            " ".join(f"{win_chance(start.knock_hard, x):<19}" for x in range(1, 4)),
        f"\n{'Refine':<14}:",
            " ".join(f"{win_chance(start.refine, x):<19}" for x in range(1, 4)),
        f"\n{'Add Stabiliser':<14}:",
            " ".join(f"{win_chance(start.stabilise, x):<19}" for x in range(1, 4)))
    
    print(f"Steps: {start.acts}, Distance: {start.distance}")

    if auto_best:
        choice = start.best_choice()[0]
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

    start = start.act_to_children[choice][dist + act_to_offset[choice]]
    if start is None:
        print("Done :3")
        start = actions()
