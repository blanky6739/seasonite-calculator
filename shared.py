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

focus_names = ("Final Super Epic", "Top-Grade Super Epic", "High-Grade Epic")
