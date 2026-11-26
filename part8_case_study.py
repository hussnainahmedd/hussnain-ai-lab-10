# =====================================================================
# CS344L - AI Lab | Week 10 | PART 8 of 8
# Topic : THE CASE STUDY - a workshop diagnosis system
# Teacher: Raja Faisal Umar
# Run    : python part8_case_study.py
# =====================================================================
# Everything from Parts 2 to 7, joined into one working program.
#
#   THE SEMANTIC NETWORK knows what each bike IS, and therefore what
#   parts it HAS. (Parts 2, 3, 4)
#
#   THE RULE BASE knows what symptoms MEAN. (Part 5)
#
#   THE INFERENCE ENGINE joins them. (Parts 6, 7)
#
# The join is the interesting bit, and it is one line of thinking:
#
#     never ask about a part the bike does not have
#
# An electric bike has no spark plug, so the system must not ask
# whether the plug is sooty - and must not offer "replace the spark
# plug" as a possible answer either. The network supplies that, and
# the rule base never has to know electric bikes exist.
#
# We also add the thing that turns a rule engine into an EXPERT
# SYSTEM: an EXPLANATION FACILITY. The system can answer "why do you
# say that?" by replaying the rules it used. A diagnosis nobody can
# check is a diagnosis nobody should trust.
# =====================================================================

from part2_semantic_network import NETWORK
from part4_exceptions import all_parts_with_exceptions
from part5_rules import RULES, readable, ASKABLE, matches
from part6_forward_chaining import forward_chain

# ---------------------------------------------------------------------
# THE JOIN: which part must exist before a question makes sense?
# ---------------------------------------------------------------------
FACT_NEEDS_PART = {
    "lights_dim": "Lights",
    "no_lights": "Lights",
    "starter_slow": "Battery",
    "no_starter_sound": "Battery",
    "battery_old": "Battery",
    "engine_cranks": "Engine",
    "no_spark": "SparkPlug",
    "spark_ok": "SparkPlug",
    "plug_black": "SparkPlug",
    "plug_clean": "SparkPlug",
    "tank_empty": "FuelTank",
    "tank_has_fuel": "FuelTank",
    "fuel_old": "FuelTank",
}


def askable_for(bike):
    """Questions that make sense for THIS bike, given what it has."""
    parts = all_parts_with_exceptions(bike)
    return [fact for fact in ASKABLE
            if FACT_NEEDS_PART.get(fact, "") in parts]


def usable_rules(bike):
    """Rules that could ever fire for this bike.

    A rule is usable if every condition is either a question this bike
    can answer, or something another usable rule concludes. We repeat
    until the set stops growing, because dropping one rule can make
    another one unreachable too.
    """
    reachable = set(askable_for(bike))
    usable = []
    while True:
        grew = False
        for rule in RULES:
            if rule in usable:
                continue
            if all(c in reachable for c in rule["If"]):
                usable.append(rule)
                reachable.add(rule["then"])
                grew = True
        if not grew:
            return usable


def diagnose(bike, observations):
    """Run the engine using only the rules this bike can support."""
    allowed_rules = usable_rules(bike)
    known = list(observations)
    fired = []

    while True:
        added = False
        for rule in allowed_rules:
            if rule in [f[0] for f in fired]:
                continue
            if matches(rule, known):
                known.append(rule["then"])
                fired.append((rule, rule["then"]))
                added = True
        if not added:
            break

    return known, fired


def explain(fact, fired, depth=0):
    """Answer 'why do you say that?' by replaying the rules used."""
    pad = "      " + "   " * depth
    for rule, result in fired:
        if result == fact:
            print(f"{pad}{readable(fact)}")
            print(f"{pad} because {rule['name']}: {rule['because']}")
            for condition in rule["If"]:
                explain(condition, fired, depth + 1)
            return
    print(f"{pad}{readable(fact)}              (you told me this)")


def session(bike, observations, title):
    """One complete customer visit, printed as a workshop would see it."""
    print(f"\n   {'-' * 58}")
    print(f"   {title}")
    print(f"   {'-' * 58}")

    parts = all_parts_with_exceptions(bike)
    questions = askable_for(bike)
    rules = usable_rules(bike)

    print(f"       bike                     : {bike}")
    print(f"       parts it has             : {len(parts)}")
    print(f"       questions to ask         : {len(questions)} of {len(ASKABLE)}")
    print(f"       rules that apply         : {len(rules)} of {len(RULES)}")

    skipped = [q for q in ASKABLE if q not in questions]
    if skipped:
        print(f"   never asked       : "
              f"{', '.join(readable(q) for q in skipped[:4])}")
        if len(skipped) > 4:
            print(f"                       "
                  f"{', '.join(readable(q) for q in skipped[4:])}")

    print(f"\n   mechanic observes : "
          f"{', '.join(readable(o) for o in observations)}")

    known, fired = diagnose(bike, observations)
    if not fired:
        print("   DIAGNOSIS         : no rule applies - needs a human")
        return

    causes = [readable(r["then"]) for r, _ in fired
              if r["then"] in ("battery_weak", "battery_dead",
                               "ignition_fault")]
    actions = [(r["then"]) for r, _ in fired
               if r["then"].startswith(("charge", "replace", "refuel",
                                        "drain", "check"))]
    action = actions[0] if actions else None
    print(f"   FAULT FOUND       : {causes[0] if causes else 'see action'}")
    print(f"   ACTION TO TAKE    : "
          f"{readable(action) if action else 'needs a human'}")
    if "bike_will_start" in known:
        print(f"        expected result          : the bike will start")

    if action:
        print(f"\n   why do you say that?")
        explain(action, fired)


if __name__ == "__main__":
    print("PART 8: the case study - a workshop diagnosis system")
    print("=" * 70)

    # ---------- A: the join ----------------------------------------------
    print("\n[A] What the network contributes to the rules")
    print(f"\n    {'bike':<16}{'parts':>7}{'questions':>11}{'rules':>8}")
    for bike in ["Honda CD70", "Suzuki GS150", "Electric Bike",
                 "Race Bike"]:
        print(f"    {bike:<16}{len(all_parts_with_exceptions(bike)):>7}"
              f"{len(askable_for(bike)):>11}{len(usable_rules(bike)):>8}")

    print("\n   The rule base is identical for all four. What changes is")
    print("   which rules can possibly apply - and the network decided")
    print("   that, without the rules knowing anything about it.")
    # ---------- B: an ordinary bike ---------------------------------------
    print("\n[B] Three customers")
    session("Honda CD70",
            ["lights_dim", "starter_slow"],
            "Customer 1: Honda CD70, will not start")

    session("Honda CD70",
            ["engine_cranks", "no_spark", "plug_black"],
            "Customer 2: Honda CD70, turns over but will not fire")

    # ---------- C: the electric bike --------------------------------------
    session("Electric Bike",
            ["no_lights", "no_starter_sound", "battery_old"],
            "Customer 3: Electric Bike, completely dead")

    print("\n   Look at what did NOT happen. The system never asked")
    print("   about the spark plug, the tank or the fuel, and never")
    print("   offered 'replace the spark plug' as an answer. Nobody")
    print("   wrote a rule about electric bikes - the network's no_part")
    print("   links did all of it.")

    # ---------- D: the explanation facility --------------------------------
    print("\n[D] Why the explanation matters")
    known, fired = diagnose("Honda CD70",
                            ["engine_cranks", "no_spark", "plug_black"])
    print("   The system said: replace spark plug. A mechanic who")
    print("   disagrees can ask it to justify itself:\n")
    explain("bike_will_start", fired)

    print("\n   Every line is a rule the workshop can read, argue with,")
    print("   and correct. That is the difference between an expert")
    print("   system and a black box - and it is why rule-based systems")
    print("   are still used where someone must sign off the decision:")
    print("   loan approvals, tax rules, air traffic, medical triage.")

    # ---------- E: what it cost -------------------------------------------
    print("\n[E] What the whole system cost to build")
    network_links = sum(len(v.get("is_a", [])) + len(v.get("has_part", []))
                        + len(v.get("no_part", []))
                        + len(v.get("property", {}))
                        for v in NETWORK.values())
    print(f"   nodes in the network   : {len(NETWORK)}")
    print(f"   links in the network   : {network_links}")
    print(f"   rules in the rule base : {len(RULES)}")
    print(f"   lines of engine code   : about 40")
    print(f"\n   bikes it can diagnose : every bike in the network")
    print(f"       new bike model costs            : 1 line (is_a Motorcycle)")
    print(f"       new symptom costs               : 1 rule, written in English")

    print("\n   Compare Part 1: the flat propositional version needed")
    print("   48 facts just to say what six bikes are made of, and")
    print("   could not diagnose anything at all.")

    # ---------- F: the honest limits ---------------------------------------
    print("\n[F] Four things this system cannot do")
    print("   1. IT CANNOT SAY 'MAYBE'. Every fact is true or false.")
    print("      A real mechanic says 'probably the battery, 80%'.")
    print("      Adding that needs probability - which is Week 6's")
    print("      Markov models, and later Bayesian networks.")
    print("\n   2. IT CANNOT LEARN. Fix a thousand bikes and it is")
    print("      exactly as good as on day one. Every rule was typed")
    print("      by a human. Learning from data is the neural network")
    print("      and machine learning half of this course.")
    print("\n   3. IT FAILS SILENTLY AT THE EDGE. Give it a symptom no")
    print("      rule covers and it concludes nothing - it does not")
    print("      know that it does not know.")
    known, fired = diagnose("Honda CD70", ["strange_noise"])
    print(f"      example: observed 'strange noise' -> "
          f"{len(fired)} rules fired")
    print("\n        4. RULES CONFLICT AS THEY MULTIPLY. Twelve rules are")
    print("           easy. Real systems reached several thousand, and then")
    print("           two rules recommend opposite things and nobody can")
    print("           tell which should win. That is the KNOWLEDGE")
    print("           ACQUISITION BOTTLENECK, and it is what ended the")
    print("           expert system boom of the 1980s.")

    # ---------- G: the week in eight lines ---------------------------------
    print("\n[G] WEEK 10 IN EIGHT LINES")
    print("   1. Propositional logic repeats itself; structured")
    print("      knowledge says a thing once.")
    print("   2. A semantic network is nodes joined by labelled links.")
    print("   3. is_a inherits, has_part does not. Mixing them breaks")
    print("      everything, quietly.")
    print("   4. Inheritance means a thing has whatever its kind has.")
    print("   5. Exceptions make that a DEFAULT, and defaults are")
    print("      non-monotonic: new facts can remove old conclusions.")
    print("   6. A rule-based system separates knowledge, facts and")
    print("      engine - so the expert need not be a programmer.")
    print("   7. Forward chaining finds everything; backward chaining")
    print("      asks the fewest questions. Real systems use both.")
    print("   8. An expert system must EXPLAIN itself, or nobody can")
    print("      be responsible for what it decides.")
