from fractions import Fraction

knock_hard = range(3, 7)  # 6+1
refine = range(-3, 3)  # 2+1
stabilise = range(5)  # 4+1
choices = (knock_hard, refine, stabilise)

# Cache to avoid recomputing the same game states

act_to_offset = {knock_hard: -3,
                 refine: 3,
                 stabilise: 0}


class actions():
    def __init__(self, parent=None, act_added=None, distance_added=0, max_acts=8, max_distance=15, max_refines=3, max_stabilises=3):
        if parent is None:
            self.max_acts = max_acts
            self.max_distance = max_distance
            self.max_refines = max_refines
            self.max_stabilises = max_stabilises
            self.acts = 0
            self.distance = 0
            self.refines = 0
            self.stabilises = 0
        else:
            self.max_acts = parent.max_acts
            self.max_distance = parent.max_distance
            self.max_refines = parent.max_refines
            self.max_stabilises = parent.max_stabilises
            self.acts = parent.acts + 1
            self.distance = parent.distance + distance_added
            self.refines = parent.refines + (act_added == refine)
            self.stabilises = parent.stabilises + (act_added == stabilise)

            if self.acts > self.max_acts - max(self.max_refines, self.max_stabilises):
                # if 6 set to 1, if 7 set to 2, if 8 set to 3
                self.refines = max(self.refines, self.acts -
                                   (self.max_acts - self.max_refines))
                self.stabilises = max(
                    self.stabilises, self.acts - (self.max_acts - self.max_stabilises))

        self.knock_hard = [0, 0, 0]
        self.refine = [0, 0, 0]
        self.stabilise = [0, 0, 0]

        self.act_to_wins = {knock_hard: self.knock_hard,
                            refine: self.refine,
                            stabilise: self.stabilise}

    def refine_limit(self):
        return self.refines < self.max_refines

    def stabilise_limit(self):
        return self.stabilises < self.max_stabilises

    def distance_limit(self):
        return self.distance <= self.max_distance

    def act_limit(self):
        return self.acts < self.max_acts

    def add_wins(self, next_act, wins):
        wins_list = self.act_to_wins[next_act]
        wins_list[0] += wins[0]
        wins_list[1] += wins[1]
        wins_list[2] += wins[2]

    def best_choice(self, outcome: int = 0):
        win_percentages = (act[outcome] for act in
                           (self.knock_hard, self.refine, self.stabilise))

        return max(zip(choices, win_percentages), key=lambda x: x[1])
        # this biases primacy in choices, which in turn affects secondary chances
        # however this is never shown becuase it routes only the best moves so its fine

    def __str__(self):
        return f"past acts: {self.acts}, distance: {self.distance}"

    def __repr__(self):
        return f"past acts: {self.acts}, distance: {self.distance}\n" + \
            f"knock_hard: {self.knock_hard}, refine: {self.refine}, stabilise: {self.stabilise}"


def simulate(past_act, focus=0):
    state_key = (past_act.acts, past_act.distance,
                 past_act.refines, past_act.stabilises)

    if state_key in state_cache:
        cached_wins = state_cache[state_key]
        past_act.knock_hard[:] = cached_wins[0]
        past_act.refine[:] = cached_wins[1]
        past_act.stabilise[:] = cached_wins[2]
        return past_act.act_to_wins[past_act.best_choice(focus)[0]]

    if not past_act.distance_limit():
        return (0, 0, 0)

    if not past_act.act_limit():
        match past_act.distance:
            case 15:  # high super epic
                return (1, 1, 1)
            case 13:  # top super epic
                return (0, 1, 0)
            case 12 | 11 | 10:  # epics
                return (0, 0, 1)
            case _:
                return (0, 0, 0)

    for act in choices:
        if act == refine and not past_act.refine_limit():
            continue
        if act == stabilise and not past_act.stabilise_limit():
            continue

        # i think the game prevents negatives by rerolling, so the length needs to be changed
        # this may be incorrect but it works and i dont think it changes the optimal strategy so whatever
        # if there is no chance of going below 0
        if past_act.distance >= 3 or not past_act.refine_limit() or act != refine:
            for distance in act:
                past_act.add_wins(act, tuple(x * Fraction(1, len(act))
                                  for x in simulate(actions(past_act, act, distance), focus)))
        else:  # if it might go below 0
            for distance in act:
                if distance + past_act.distance < 0:
                    continue

                # 2 -> 1, 1 -> 2, 0 -> 3 zeroes = -min(refine)-dist = 3-dist
                # 2 -> 5, 1 -> 4, 0 -> 3 denominator = len(refines)-(zeroes) = 6-(3-dist) = 3+dist
                nonzeroes = 3 + past_act.distance
                past_act.add_wins(act, tuple(x * Fraction(1, nonzeroes)
                                  for x in simulate(actions(past_act, act, distance), focus)))

    cached_wins = (tuple(past_act.knock_hard), tuple(
        past_act.refine), tuple(past_act.stabilise))
    state_cache[state_key] = cached_wins

    return past_act.act_to_wins[past_act.best_choice(focus)[0]]


for foci in range(3):
    state_cache = {}
    if foci == 1:
        simulate(actions(max_acts=7), foci)
    else:
        simulate(actions(), foci)

    with open(f"map_{foci}.py", "w", encoding="utf-8") as f:
        f.write("from fractions import Fraction\n\n")
        f.write("cache = {\n")
        f.write(
            "\n".join(map(lambda x: f"    {x[0]}: {x[1]},", state_cache.items())))
        f.write("\n}\n")
        f.close()
