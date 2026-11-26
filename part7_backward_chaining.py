# =====================================================================
# CS344L - AI Lab | Week 10 | PART 7 of 8
# Topic : BACKWARD CHAINING - start from the answer you are testing
# Teacher: Raja Faisal Umar
# Run    : python part7_backward_chaining.py
# =====================================================================
# Part 6 asked the mechanic to check everything first. Backward
# chaining turns that round. You name a GOAL - a thing you suspect -
# and the engine works out the shortest way to test it.
#
#     to prove       bike_will_start
#     find a rule    R10: IF charge_battery THEN bike_will_start
#     so now prove   charge_battery
#     find a rule    R3: IF battery_weak THEN charge_battery
#     so now prove   battery_weak
#     find a rule    R1: IF lights_dim AND starter_slow THEN ...
#     neither is concluded by any rule, so ASK the mechanic
#
# It is called GOAL DRIVEN, and it is how a doctor works: you do not
# run every test in the hospital, you form a suspicion and order the
# two tests that would confirm it.
#
# The function below calls ITSELF. Proving a goal means proving the
# conditions of some rule, and each of those is a goal in its own
# right. That is the same recursion idea as evaluate() in Week 9.
# =====================================================================

from part5_rules import (RULES, readable, rules_that_conclude, ASKABLE,
                         matches)
from part6_forward_chaining import forward_chain


def prove(goal, known, asked, depth=0, trace=False):
    """Can we establish this goal? Ask the mechanic only if we must.

    known - facts we have already established
    asked - what the mechanic has answered, as {fact: True/False}
    """
    pad = "      " + "   " * depth

    if goal in known:
        if trace:
            print(f"{pad}{readable(goal)} - already known")
        return True

    if goal in asked:
        if trace:
            verdict = "yes" if asked[goal] else "no"
            print(f"{pad}{readable(goal)} - mechanic said {verdict}")
        return asked[goal]

    makers = rules_that_conclude(goal)

    if not makers:
        # Nothing concludes it, so the only way to know is to look.
        if trace:
            print(f"{pad}{readable(goal)} - nothing proves this, ASK")
        return None                      # unanswered question

    for rule in makers:
        if trace:
            print(f"{pad}to show {readable(goal)}, try {rule['name']}")
        results = [prove(c, known, asked, depth + 1, trace)
                   for c in rule["If"]]
        if all(r is True for r in results):
            known.append(goal)
            if trace:
                print(f"{pad}{rule['name']} succeeds -> {readable(goal)}")
            return True
        if trace:
            print(f"{pad}{rule['name']} fails")

    return False


def questions_needed(goal, asked):
    """Which observations would the engine have to ask for this goal?"""
    wanted, seen = [], set()

    def walk(target, depth=0):
        if target in seen or depth > 8:
            return
        seen.add(target)
        makers = rules_that_conclude(target)
        if not makers:
            if target in ASKABLE and target not in wanted:
                wanted.append(target)
            return
        for rule in makers:
            for condition in rule["If"]:
                walk(condition, depth + 1)
    walk(goal)
    return wanted


if __name__ == "__main__":
    print("PART 7: backward chaining")
    print("=" * 66)

    # ---------- A: one goal, traced -------------------------------------
    print("\n[A] Testing a suspicion: 'is it the battery?'")
    print("    goal: charge battery\n")
    answers = {"lights_dim": True, "starter_slow": True}
    known = []
    result = prove("charge_battery", known, answers, trace=True)
    print(f"\n    proved? {result}")
    print("\n    The engine never looked at the spark plug, the tank or")
    print("    the fuel. It followed the goal down to two questions and")
    print("    stopped.")

    # ---------- B: when the suspicion is wrong ---------------------------
    print("\n[B] The same goal, a different bike")
    answers = {"lights_dim": False, "starter_slow": False}
    known = []
    result = prove("charge_battery", known, answers, trace=True)
    print(f"\n    proved? {result}")
    print("\n    R1 needed both conditions and got neither, so the")
    print("    battery theory is dropped. The mechanic moves on to the")
    print("    next suspicion instead of charging a healthy battery.")

    # ---------- C: which questions each goal costs -----------------------
    print("\n[C] What each suspicion would cost to test")
    print(f"\n   {'goal':<24}{'questions':>11}   which ones")
    for goal in ["charge_battery", "replace_battery",
                 "replace_spark_plug", "check_ignition_coil",
                 "refuel", "drain_fuel"]:
        needed = questions_needed(goal, {})
        names = ", ".join(readable(q) for q in needed)
        if len(names) > 38:
            names = names[:35] + "..."
        print(f"   {readable(goal):<24}{len(needed):>11}   {names}")

    print(f"\n    The whole system has {len(ASKABLE)} askable facts.")
    print("    No single suspicion needs more than four of them.")

    # ---------- D: the two engines, side by side -------------------------
    print("\n[D] Forward against backward, on the same bike")
    bike = ["no_lights", "no_starter_sound", "battery_old"]

    known, fired, passes = forward_chain(bike)
    print(f"\n   FORWARD (needs every fact up front)")
    print(f"      facts the mechanic must gather first : "
          f"{len(ASKABLE)} possible")
    print(f"      rules fired                          : {len(fired)}")
    print(f"      conclusion                           : "
          f"{readable(fired[-1][1])}")

    answers = {"no_lights": True, "no_starter_sound": True,
               "battery_old": True}
    known = []
    ok = prove("replace_battery", known, answers)
    needed = questions_needed("replace_battery", {})
    print(f"\n   BACKWARD (asks only what the goal needs)")
    print(f"      questions it would ask               : {len(needed)}")
    print(f"      goal tested                          : replace battery")
    print(f"      proved?                              : {ok}")

    print(f"\n   Same answer. Forward wants up to {len(ASKABLE)} facts")
    print(f"   before it starts; backward asks {len(needed)} and stops.")
    # ---------- E: the honest catch --------------------------------------
    print("\n[E] The catch nobody mentions")
    print("   Backward chaining is only cheap if you GUESS WELL. It")
    print("   tests the goal you name, and nothing else.")
    print("\n   Suppose the mechanic suspects the wrong thing first:")

    answers = {"lights_dim": False, "starter_slow": False,
               "engine_cranks": True, "no_spark": True, "plug_black": True}
    order = ["charge_battery", "refuel", "replace_spark_plug"]
    total = 0
    for goal in order:
        known = []
        ok = prove(goal, known, answers)
        cost = len(questions_needed(goal, {}))
        total += cost
        verdict = "CORRECT" if ok is True else "wrong guess"
        print(f"       try {readable(goal):<20} {cost} questions  {verdict}")

    print(f"\n    Three guesses, {total} questions, and the answer was in")
    print("    the third one. Guess badly enough and backward chaining")
    print("    costs MORE than just checking everything.")

    # ---------- F: choosing between them ---------------------------------
    print("\n[F] How to choose")
    print(f"\n   {'':4}{'FORWARD':<30}{'BACKWARD'}")
    rows = [
        ("driven by", "the facts you have", "the goal you name"),
        ("finds", "everything that follows", "one answer, yes or no"),
        ("asks for", "every fact, up front", "only what the goal needs"),
        ("best when", "facts arrive free", "facts are expensive"),
        ("suffers when", "most facts are useless", "you guess the goal badly"),
        ("real example", "a monitoring system", "a doctor, or a helpdesk"),
    ]
    for label, left, right in rows:
        print(f"   {label:<14}{left:<30}{right}")

    print("\n   Real expert systems use BOTH. Forward chaining runs on")
    print("   whatever is already known to narrow things down, then")
    print("   backward chaining picks the cheapest question to ask next.")
    print("\n   Part 8 builds exactly that, and joins it to the semantic")
    print("   network so it never asks about a part the bike does not")
    print("   have.")
