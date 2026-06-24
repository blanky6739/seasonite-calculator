from fractions import Fraction


class Act():
    def __init__(self, name, outcomes):
        self.name = name
        self.outcomes = outcomes
        self.offset = -min(outcomes)

    def __str__(self):
        return self.name

    def __len__(self):
        return len(self.outcomes)


class Actions():
    knock_hard = Act("Knock Hard", range(3, 7))  # 3 to 6
    refine = Act("Refine", range(-3, 3))  # -3 to 2
    stabilise = Act("Add Stabilizer", range(0, 5))  # 0 to 4

    choices = (knock_hard, refine, stabilise)


# global vars
max_acts = 8
max_distance = 15
max_refines = 3
max_stabilises = 3


class Simulation():
    def __init__(self, parent=None, act_added=None, distance_added=0):
        if parent is None:
            self.acts = 0
            self.distance = 0
            self.refines = 0
            self.stabilises = 0
        else:
            self.acts = parent.acts + 1
            self.distance = parent.distance + distance_added
            self.refines = parent.refines + (act_added == Actions.refine)
            self.stabilises = parent.stabilises + \
                (act_added == Actions.stabilise)

            if self.acts > max_acts - max(max_refines, max_stabilises):
                # if 6 set to 1, if 7 set to 2, if 8 set to 3
                self.refines = max(
                    self.refines,    self.acts - (max_acts - max_refines))
                self.stabilises = max(
                    self.stabilises, self.acts - (max_acts - max_stabilises))

        # super epic (15), top super epic (15, 13), epics (15, 12, 11, 10)
        self.knock_hard_wins = [0, 0, 0]
        self.refine_wins = [0, 0, 0]
        self.stabilise_wins = [0, 0, 0]

    def refine_limit(self):
        """returns true if can still refine"""
        return self.refines < max_refines

    def stabilise_limit(self):
        """returns true if can still stabilise"""
        return self.stabilises < max_stabilises

    def distance_limit(self):
        """returns true if can still continue"""
        return self.distance <= max_distance

    def act_limit(self):
        return self.acts < max_acts

    def act_to_wins(self, act):
        """returns the wins list for the given act"""
        match act:
            case Actions.knock_hard:
                return self.knock_hard_wins
            case Actions.refine:
                return self.refine_wins
            case Actions.stabilise:
                return self.stabilise_wins

    def add_wins(self, next_act, wins):
        """adds the given wins to the given act"""
        wins_list = self.act_to_wins(next_act)

        for win_type in range(3):
            # adds fractions using Fraction
            wins_list[win_type] += wins[win_type]

    def best_choice(self, outcome: int = 0):
        """returns best choice for the given outcome, with their win percentages"""
        win_percentages = (act[outcome] for act in
                           (self.knock_hard_wins, self.refine_wins, self.stabilise_wins))

        return max(zip(Actions.choices, win_percentages), key=lambda x: x[1])
        # this biases primacy in choices, which in turn affects secondary chances
        # however this is never shown becuase it routes only the best moves so its fine

    def __str__(self):
        return f"past acts: {self.acts}, distance: {self.distance}\n" + \
            f"refines: {self.refines}, stabilises: {self.stabilises}"

    def __repr__(self):
        return self.__str__() + "\n" + \
            f"knock_hard_wins: {self.knock_hard_wins}, " + \
            f"refine_wins: {self.refine_wins}, " + \
            f"stabilise_wins: {self.stabilise_wins}"


def simulate(past_act, focus=0):
    state_key = (past_act.acts, past_act.distance,
                 past_act.refines, past_act.stabilises)

    if state_key in state_cache:
        cached_wins = state_cache[state_key]
        past_act.knock_hard_wins[:] = cached_wins[0]
        past_act.refine_wins[:] = cached_wins[1]
        past_act.stabilise_wins[:] = cached_wins[2]
        return past_act.act_to_wins(past_act.best_choice(focus)[0])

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

    for act in Actions.choices:
        if act == Actions.refine and not past_act.refine_limit():
            continue
        if act == Actions.stabilise and not past_act.stabilise_limit():
            continue

        # i think the game prevents negatives by rerolling, so the length needs to be changed
        # this may be incorrect but it works and i dont think it changes the optimal strategy

        # if there is no chance of going below 0
        if past_act.distance >= 3 or not past_act.refine_limit() or act != Actions.refine:
            for distance in act.outcomes:
                past_act.add_wins(act, tuple(x * Fraction(1, len(act))
                                  for x in simulate(Simulation(past_act, act, distance), focus)))
        else:  # if it might go below 0
            # 3 opts always safe, the rest dictated by distance
            # 2 -> 1, 1 -> 2, 0 -> 3 nonnegatives = -min(refine)-dist = 3-dist
            # 2 -> 5, 1 -> 4, 0 -> 3 denominator = len(refines)-(zeroes) = 6-(3-dist) = 3+dist
            nonnegatives = 3 + past_act.distance

            for distance in act.outcomes:
                if distance + past_act.distance < 0:
                    continue

                past_act.add_wins(act, tuple(x * Fraction(1, nonnegatives)
                                  for x in simulate(Simulation(past_act, act, distance), focus)))

    cached_wins = (tuple(past_act.knock_hard_wins),
                   tuple(past_act.refine_wins),
                   tuple(past_act.stabilise_wins))
    state_cache[state_key] = cached_wins

    return past_act.act_to_wins(past_act.best_choice(focus)[0])


focus_names = ("Final Super Epic", "Top-Grade Super Epic", "High-Grade Epic")

for foci in range(3):
    state_cache = {}
    if foci == 1:
        max_acts = 7
        simulate(Simulation(), foci)
        max_acts = 8
    else:
        simulate(Simulation(), foci)

    with open(f"map_{focus_names[foci]}.py", "w", encoding="utf-8") as f:
        f.write("from fractions import Fraction\n\n")
        f.write("cache = {\n")
        f.write(
            "\n".join(map(lambda x: f"    {x[0]}: {x[1]},", state_cache.items())))
        f.write("\n}\n")
        f.close()
