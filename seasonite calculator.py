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
