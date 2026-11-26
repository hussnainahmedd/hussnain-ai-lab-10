# =====================================================================
# CS344L - AI Lab | Week 10 | PART 5 of 8
# Topic : RULE-BASED SYSTEMS - knowledge as IF ... THEN ...
# Teacher: Raja Faisal Umar
# Run    : python part5_rules.py
# =====================================================================
# The semantic network stores what things ARE. It cannot tell the
# workshop what to DO when a bike will not start.
#
# For that we need a second kind of knowledge: RULES.
#
#     IF   the lights are dim AND the starter turns slowly
#     THEN the battery is weak
#
# A RULE-BASED SYSTEM has exactly three pieces:
#
#     RULE BASE       a list of IF-THEN rules (the knowledge)
#     WORKING MEMORY the facts known right now (the situation)
#     INFERENCE ENGINE the loop that applies rules to facts
#
# Keep those three apart. The rule base is written once by a mechanic
# who knows bikes. Working memory is different for every customer who
# walks in. The engine is ordinary code that never changes.
#
# That separation is the whole reason this design was used to build
# real expert systems: the person with the knowledge does not have to
# be the person who can program.
# =====================================================================

# ---------------------------------------------------------------------
# A rule is a dictionary. "if" is a list of facts that must ALL be
# true. "then" is the single fact we may add when they are.
# ---------------------------------------------------------------------
RULES = [
    dict(name="R1",
         If=["lights_dim", "starter_slow"],
         then="battery_weak",
         because="dim lights and a slow starter point at the battery"),

    dict(name="R2",
         If=["no_lights", "no_starter_sound"],
         then="battery_dead",
         because="nothing electrical works at all"),

    dict(name="R3",
         If=["battery_weak"],
         then="charge_battery",
         because="a weak battery can usually be charged"),
    dict(name="R4",
         If=["battery_dead", "battery_old"],
         then="replace_battery",
         because="an old battery that is fully flat will not hold charge"),

    dict(name="R5",
         If=["engine_cranks", "no_spark"],
         then="ignition_fault",
         because="the engine turns but nothing is lighting the fuel"),

    dict(name="R6",
         If=["ignition_fault", "plug_black"],
         then="replace_spark_plug",
         because="a sooty plug cannot make a spark"),

    dict(name="R7",
         If=["ignition_fault", "plug_clean"],
         then="check_ignition_coil",
         because="a clean plug with no spark means the fault is upstream"),

    dict(name="R8",
         If=["engine_cranks", "spark_ok", "tank_empty"],
         then="refuel",
         because="spark is fine, so the engine simply has nothing to burn"),

    dict(name="R9",
         If=["engine_cranks", "spark_ok", "tank_has_fuel", "fuel_old"],
         then="drain_fuel",
         because="fuel left standing for months stops igniting"),

    dict(name="R10",
         If=["charge_battery"],
         then="bike_will_start",
         because="with charge restored the bike should turn over"),

    dict(name="R11",
         If=["replace_spark_plug"],
         then="bike_will_start",
         because="a new plug restores the spark"),

    dict(name="R12",
         If=["refuel"],
         then="bike_will_start",
         because="with fuel in the tank the engine can run"),
]
def readable(fact):
    """Turn battery_weak into 'battery weak' for printing."""
    return fact.replace("_", " ")


def show_rule(rule):
    conditions = " AND ".join(readable(f) for f in rule["If"])
    return f"IF {conditions}\n       THEN {readable(rule['then'])}"


def matches(rule, facts):
    """Is every condition of this rule in working memory?"""
    return all(condition in facts for condition in rule["If"])


def missing(rule, facts):
    """Which conditions of this rule are not satisfied yet?"""
    return [c for c in rule["If"] if c not in facts]


def rules_that_conclude(goal):
    """Every rule whose THEN part is this fact - used in Part 7."""
    return [r for r in RULES if r["then"] == goal]
# Facts the workshop can establish only by looking at the bike.
# Nothing concludes these, so the system has to ASK.
ASKABLE = [
    "lights_dim", "no_lights", "starter_slow", "no_starter_sound",
    "engine_cranks", "no_spark", "spark_ok", "plug_black", "plug_clean",
    "tank_empty", "tank_has_fuel", "fuel_old", "battery_old",
]


if __name__ == "__main__":
    print("PART 5: rule-based systems")
    print("=" * 66)

    # ---------- A: the rule base ----------------------------------------
    print("\n[A] The workshop's rule base")
    for rule in RULES:
        print(f"\n   {rule['name']} {show_rule(rule)}")

    print(f"\n    {len(RULES)} rules. A mechanic wrote these, not a")
    print("    programmer. Each one is a sentence you could say out loud.")

    # ---------- B: the three pieces -------------------------------------
    print("\n[B] The three pieces of a rule-based system")
    print(f"\n   {'piece':<20}{'what it holds':<30}{'changes?'}")
    rows = [
        ("RULE BASE", "the IF-THEN rules", "rarely"),
        ("WORKING MEMORY", "facts about THIS bike", "every customer"),
        ("INFERENCE ENGINE", "the loop that applies them", "never"),
    ]
    for label, holds, changes in rows:
        print(f"   {label:<20}{holds:<30}{changes}")

    print("\n   This is why expert systems took off in the 1980s. The")
    print("   expert writes rules in their own words; the programmer")
    print("   writes the engine once and never touches the knowledge.")

    # ---------- C: working memory for one customer -----------------------
    print("\n[C] A customer walks in")
    facts = ["lights_dim", "starter_slow", "battery_old"]
    print("   The mechanic looks at the bike and notes three things:")
    for fact in facts:
        print(f"       {readable(fact)}")

    print("\n   Which rules can fire right now?")
    for rule in RULES:
        if matches(rule, facts):
            print(f"      {rule['name']} fires ->            {readable(rule['then'])}")
    print("\n   Only R1. Every other rule is waiting for something it")
    print("   has not got yet.")

    # ---------- D: how close the others are ------------------------------
    print("\n[D] What the other rules are still waiting for")
    print(f"\n   {'rule':<7}{'still needs'}")
    for rule in RULES:
        gap = missing(rule, facts)
        if gap and len(gap) < len(rule["If"]):     # partly satisfied only
            print(f"   {rule['name']:<7}{', '.join(readable(g) for g in gap)}")

    print("\n   R4 is one fact away: it already has 'battery old' and")
    print("   only needs 'battery dead'. Nothing will supply that here,")
    print("   because this battery is weak, not dead.")

    # ---------- E: facts the system cannot work out ----------------------
    print("\n[E] Facts that can only come from looking")
    print(f"\n   {'fact':<22}{'concluded by a rule?'}")
    for fact in ["battery_weak", "lights_dim", "charge_battery",
                 "plug_black", "bike_will_start"]:
        makers = rules_that_conclude(fact)
        source = (f"yes - {', '.join(r['name'] for r in makers)}"
                  if makers else "NO - must be observed")
        print(f"        {readable(fact):<22}{source}")

    print(f"\n    {len(ASKABLE)} facts in this system can only come from")
    print("    the mechanic looking at the bike. Everything else the")
    print("    system works out for itself.")
    print("\n    Knowing which is which is what lets Part 7 ask good")
    print("    questions instead of all of them.")

    # ---------- F: what a rule is not ------------------------------------
    print("\n[F] One thing a rule is NOT")
    print("   A rule is not an instruction to run in order. These twelve")
    print("   rules have no order - R12 can fire before R2 if the facts")
    print("   happen to arrive that way.")
    print("\n   That is the difference between a rule base and a program.")
    print("   A program says WHEN to do things. A rule base says WHAT IS")
    print("   TRUE, and lets the engine work out the order.")
    print("\n   Part 6 is that engine, running forwards from the facts.")
