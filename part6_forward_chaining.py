# =====================================================================
# CS344L - AI Lab | Week 10 | PART 6 of 8
# Topic : FORWARD CHAINING - from what you see to what it means
# Teacher: Raja Faisal Umar
# Run    : python part6_forward_chaining.py
# =====================================================================
# FORWARD CHAINING is the simplest inference engine there is:
#
#     keep going round the rules
#     any rule whose IF part is fully satisfied, fire it
#     add its THEN part to working memory
#     stop when a whole pass adds nothing new
#
# It is called DATA DRIVEN because it starts from the facts you have
# and pushes forward to see what follows. You do not tell it what you
# are looking for; it finds everything it can.
#
# The important part is that a fired rule can satisfy another rule.
# One observation at the start can set off a chain:
#
#     lights dim + starter slow -> battery weak
#                   battery weak -> charge the battery
#                 charge battery -> the bike will start
#
# Nobody wrote that three-step chain. The engine built it by firing
# one rule at a time.
# =====================================================================

from part5_rules import RULES, matches, readable, ASKABLE


def forward_chain(facts, trace=False):
    """Fire every rule that can fire, over and over, until nothing new.

    Returns the final working memory and a record of what fired.
    """
    known = list(facts)                 # working memory
    fired = []                          # which rules fired, in order
    passes = 0

    while True:
        passes += 1
        added_this_pass = []

        for rule in RULES:
            if rule in [f[0] for f in fired]:
                continue                                    # already used
            if matches(rule, known):
                known.append(rule["then"])
                fired.append((rule, rule["then"]))
                added_this_pass.append(rule["then"])
                if trace:
                    print(f"      pass {passes}: {rule['name']} fires"
                          f" -> {readable(rule['then'])}")

        if not added_this_pass:
            break                                           # a quiet pass: we are done

    return known, fired, passes


def show_chain(fired):
    """Print the chain of reasoning as a readable story."""
    for i, (rule, result) in enumerate(fired, 1):
        conditions = " and ".join(readable(c) for c in rule["If"])
        print(f"       {i}. because {conditions},")
        print(f"          {rule['name']} concludes: {readable(result)}")


if __name__ == "__main__":
    print("PART 6: forward chaining")
    print("=" * 66)
    # ---------- A: the three-step chain ----------------------------------
    print("\n[A] A weak battery, worked out in three steps")
    observed = ["lights_dim", "starter_slow"]
    print(f"   what the mechanic saw: "
          f"{', '.join(readable(f) for f in observed)}\n")

    known, fired, passes = forward_chain(observed, trace=True)

    print(f"\n   started with : {len(observed)} facts")
    print(f"   ended with   : {len(known)} facts")
    print(f"   rules fired : {len(fired)}")
    print(f"   passes taken : {passes}")

    print("\n   The reasoning, in order:")
    show_chain(fired)

    print("\n   Nobody wrote that chain. R1 produced a fact that let R3")
    print("   fire, and R3 produced a fact that let R10 fire.")

    # ---------- B: a different bike --------------------------------------
    print("\n[B] A different customer, the same rules")
    cases = [
        ("dead battery, old",
         ["no_lights", "no_starter_sound", "battery_old"]),
        ("turns over, sooty plug",
         ["engine_cranks", "no_spark", "plug_black"]),
        ("turns over, clean plug",
         ["engine_cranks", "no_spark", "plug_clean"]),
        ("turns over, empty tank",
         ["engine_cranks", "spark_ok", "tank_empty"]),
        ("turns over, stale fuel",
         ["engine_cranks", "spark_ok", "tank_has_fuel", "fuel_old"]),
    ]
    print(f"\n   {'what was seen':<26}{'rules fired':<16}{'conclusion'}")
    for label, observed in cases:
        known, fired, _ = forward_chain(observed)
        names = ",".join(r["name"] for r, _ in fired)
        conclusion = readable(fired[-1][1]) if fired else "nothing"
        print(f"   {label:<26}{names:<16}{conclusion}")

    print("\n   One rule base, five different bikes, five different")
    print("   answers. Nothing in the engine knows anything about")
    print("   motorcycles - all the knowledge is in the rules.")

    # ---------- C: watch it stop ------------------------------------------
    print("\n[C] How the engine knows it has finished")
    observed = ["engine_cranks", "no_spark", "plug_black"]
    known = list(observed)
    fired_names = []
    print(f"    starting facts: {len(known)}\n")
    for pass_number in range(1, 5):
        added = []
        for rule in RULES:
            if rule["name"] in fired_names:
                continue
            if matches(rule, known):
                known.append(rule["then"])
                fired_names.append(rule["name"])
                added.append(f"{rule['name']}->{readable(rule['then'])}")
        status = ", ".join(added) if added else "nothing new - STOP"
        print(f"    pass {pass_number}: {status}")
        if not added:
            break

    print("\n   A pass that adds nothing means no rule can ever fire")
    print("   again, because the facts will not change by themselves.")

    # ---------- D: what it costs -----------------------------------------
    print("\n[D] The cost of being thorough")
    observed = ["lights_dim", "starter_slow"]
    known, fired, passes = forward_chain(observed)
    checks = passes * len(RULES)
    print(f"    rules in the base        : {len(RULES)}")
    print(f"    passes over them         : {passes}")
    print(f"    rule checks performed    : about {checks}")
    print(f"    rules that actually fired: {len(fired)}")
    print(f"\n    We tested roughly {checks} rules to fire {len(fired)}.")
    print("    On twelve rules that is nothing. On a real expert system")
    print("    with 3,000 rules it is 9,000 checks per pass.")

    # ---------- E: the real weakness ---------------------------------------
    print("\n[E] The weakness that matters more than speed")
    print("    Forward chaining needs the facts BEFORE it can start.")
    print("    To use it properly the mechanic must check everything")
    print("    first - lights, starter, spark, plug, tank, fuel age -")
    print("    and only then feed it in.")
    print(f"\n    That is {len(ASKABLE)} checks on every bike, including")
    print("    the ones that turn out to be irrelevant.")

    print("\n   Watch the waste. Here is a bike with a flat battery:")
    observed = ["no_lights", "no_starter_sound", "battery_old"]
    known, fired, _ = forward_chain(observed)
    print(f"      conclusion reached : {readable(fired[-1][1])}")
    print("      spark checked?     : never needed")
    print("      tank checked?      : never needed")
    print("           fuel age checked?          : never needed")

    print("\n   The battery answer was available after three checks.")
    print("   A system that asks all thirteen anyway wastes the")
    print("   mechanic's morning.")

    # ---------- F: so when is it right? ------------------------------------
    print("\n[F] When forward chaining is the right choice")
    print("   USE IT when the facts arrive on their own and you want to")
    print("   know everything that follows:")
    print("      - sensors reporting into a control system")
    print("      - a monitoring tool watching a server")
    print("      - fraud checks running over each new transaction")
    print("\n   AVOID IT when gathering a fact is expensive - a test, a")
    print("   question, a measurement - and you only need one answer.")
    print("\n   For that you run the rules BACKWARDS, from the answer")
    print("   you are testing to the questions worth asking. Part 7.")
