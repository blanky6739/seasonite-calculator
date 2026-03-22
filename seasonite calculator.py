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

        self.knock_hard = [0, 0]
        self.refine = [0, 0]
        self.stabilise = [0, 0]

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

    def best_choice(self):
        win_percentages = [win_chance(act) for act in
                           (self.knock_hard, self.refine, self.stabilise)]
        return max(zip(choices, win_percentages), key=lambda x: x[1])

    def __str__(self):
        return f"act: {self.act}, past acts: {self.acts}, distance: {self.distance}"

    def __repr__(self):
        return f"act: {self.act}, past acts: {self.acts}, distance: {self.distance}\n" + \
               f"knock_hard: {self.knock_hard}, refine: {self.refine}, stabilise: {self.stabilise}"

""" iterative
    start = actions()
    stack = [start]

    while len(stack) > 0:
        past_actions = stack.pop()

        if not past_actions.distance_limit():
            if past_actions.act == knock_hard:
                past_actions.parent.knock_hard[0] += 1
            elif past_actions.act == refine:
                past_actions.parent.refine[0] += 1
            elif past_actions.act == stabilise:
                past_actions.parent.stabilise[0] += 1
            # give a 0 to parent
            continue

        if not past_actions.act_limit():
            if past_actions.distance == 15:
                if past_actions.act == knock_hard:
                    past_actions.parent.knock_hard[1] += 1
                elif past_actions.act == refine:
                    past_actions.parent.refine[1] += 1
                elif past_actions.act == stabilise:
                    past_actions.parent.stabilise[1] += 1
                # give a 1 to parent
                continue
            if past_actions.act == knock_hard:
                past_actions.parent.knock_hard[0] += 1
            elif past_actions.act == refine:
                past_actions.parent.refine[0] += 1
            elif past_actions.act == stabilise:
                past_actions.parent.stabilise[0] += 1
            continue
            # give a 0 to parent

        for act in [knock_hard, refine, stabilise]:
            if act == refine and not past_actions.refine_limit():
                continue
            if act == stabilise and not past_actions.stabilise_limit():
                continue

            for dist in act:
                new_act = actions(past_actions, act, dist)
                stack.append(new_act)

                if act == knock_hard:
                    past_actions.knock_hard_children[dist - 3] = new_act
                elif act == refine:
                    past_actions.refine_children[dist + 3] = new_act
                elif act == stabilise:
                    past_actions.stabilise_children[dist] = new_act

    print(start.knock_hard)
    print(start.refine)
    print(start.stabilise)
    print(start.best_choice())
"""

def div(a, b):
    return 0 if b == 0 else a/b

def win_chance(wins):
    return 0 if not sum(wins) else wins[1]/sum(wins)

def simulate(past_act):
    state_key = (past_act.acts, past_act.distance, past_act.refines, past_act.stabilises)

    if state_key in state_cache:
        cached_wins = state_cache[state_key]
        past_act.knock_hard[:] = cached_wins[0]
        past_act.refine[:] = cached_wins[1]
        past_act.stabilise[:] = cached_wins[2]
        return past_act.act_to_wins[past_act.best_choice()[0]]

    if not past_act.distance_limit():
        return [1, 0]

    if not past_act.act_limit():
        if past_act.distance == 15:
            return [0, 1]
        return [1, 0]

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
    f.write("\n".join(map(str, state_cache.items())))
    f.close()

print(f"\nKnock Hard: {win_chance(start.knock_hard)}, ",
      f"Refine: {win_chance(start.refine)}, ",
      f"Add Stabiliser: {win_chance(start.stabilise)}")

auto_best = bool(input("Automatically take the best option? (y/n)\n").lower() == "y")

if auto_best:
    choice = start.best_choice()[0]
    print(f"\nBest Choice: {range_to_act_name[choice]}\n")
else:
    choice = choices[int(input("Which choice from knock hard, refine, or add stabiliser? (1, 2, 3)\n")) - 1]
    print(f"Choice: {range_to_act_name[choice]}\n")

while True:
    if (dist := int(input(
        f"How far did you move? (from {choice[0]} to {choice[-1]})\n"))) not in choice:
        print("not possible")
        continue

    start = start.act_to_children[choice][dist + act_to_offset[choice]]
    if start is None:
        print("Done :3")
        start = actions()

    print(f"\nKnock Hard: {win_chance(start.knock_hard)}, ",
          f"Refine: {win_chance(start.refine)}, ",
          f"Add Stabiliser: {win_chance(start.stabilise)}\n",
          f"Distance: {start.distance}, Steps = {start.acts}", sep="")

    if auto_best:
        choice = start.best_choice()[0]
        print(f"Best Choice: {range_to_act_name[choice]}\n")
    else:
        choice = choices[int(input(
            "Which choice from knock hard, refine, or add stabiliser? (1, 2, 3)\n")) - 1]
        print(f"Choice: {range_to_act_name[choice]}\n")
