# =====================================================================
# CS344L - AI Lab | Week 10 | PART 1 of 8
# Topic : WHY PROPOSITIONAL LOGIC IS NOT ENOUGH
# Teacher: Raja Faisal Umar
# Run    : python part1_why_structure.py
# =====================================================================
# Week 9 ended with a complaint. Propositional logic could not say
#
#     "for every square, a breeze means a pit next door"
#
# It could only say it about ONE square at a time, so a 4x4 cave
# needed sixteen near-identical rules and a 100x100 cave needs ten
# thousand.
#
# This week we fix that, but not by adding "for every". We fix it by
# changing WHAT WE STORE. Instead of a flat list of sentences we store
# a structure that already knows:
#
#     - what KIND of thing each object is
#     - what every thing of that kind has
#
# Then one fact written once is automatically true of everything
# below it. That idea is called INHERITANCE, and the structure that
# carries it is a SEMANTIC NETWORK.
#
# Our domain all week is a motorcycle workshop in Rawalpindi. A bike
# comes in, it will not start, and the workshop has to work out why.
# =====================================================================

# ---------------------------------------------------------------------
# THE WORKSHOP'S VEHICLES
# These are the actual machines the workshop sees.
# ---------------------------------------------------------------------
BIKES = ["Honda CD70", "Honda CG125", "Suzuki GS150",
         "Yamaha YBR125", "United US70", "Road Prince RP70"]

# Every one of them has these parts. The workshop knows this, but
# propositional logic has no way to say it once.
SHARED_PARTS = ["Engine", "FuelTank", "SparkPlug", "Battery",
                "Chain", "Wheels", "Brakes", "Lights"]


def flat_facts(bikes, parts):
    """Write one propositional fact per bike per part, Week 9 style."""
    facts = []
    for bike in bikes:
        for part in parts:
            name = bike.replace(" ", "")
            facts.append(f"Has_{name}_{part}")
    return facts


if __name__ == "__main__":
    print("PART 1: why propositional logic is not enough")
    print("=" * 66)

    # ---------- A: the workshop -----------------------------------------
    print("\n[A] The workshop and what it knows")
    print(f"   bikes it services : {len(BIKES)}")
    for bike in BIKES:
        print(f"       {bike}")
    print(f"\n   parts every one of them has : {len(SHARED_PARTS)}")
    print(f"      {', '.join(SHARED_PARTS)}")

    # ---------- B: writing it the Week 9 way ----------------------------
    print("\n[B] Storing that in propositional logic")
    facts = flat_facts(BIKES, SHARED_PARTS)
    print(f"\n   We need one symbol per bike per part:")
    for fact in facts[:5]:
        print(f"      {fact}")
    print(f"      ... and {len(facts) - 5} more")
    print(f"\n   total facts: {len(BIKES)} bikes x {len(SHARED_PARTS)} parts "
          f"= {len(facts)}")

    # ---------- C: and it gets worse ------------------------------------
    print("\n[C] What happens as the workshop grows")
    print(f"\n    {'bikes':>8}{'parts':>8}{'facts to store':>18}")
    for count in (6, 20, 100, 500):
        print(f"    {count:>8}{len(SHARED_PARTS):>8}"
              f"{count * len(SHARED_PARTS):>18,}")

    print("\n   Every single one of those facts says the SAME THING:")
    print("   'a motorcycle has an engine'. We are writing it again and")
    print("   again because propositional logic has no way to talk")
    print("   about a KIND of thing - only about one thing at a time.")

    # ---------- D: the three things that break --------------------------
    print("\n[D] Three things that break, not just one")

    print("\n        1. SIZE. A new bike model means eight new facts, typed")
    print("           by hand. Forget one and the system silently fails.")

    print("\n        2. NO CONNECTION. These facts are separate symbols:")
    print("              Has_HondaCD70_Engine")
    print("              Has_SuzukiGS150_Engine")
    print("           Nothing in the logic says they are related. The system")
    print("           does not know both are motorcycles, or even that")
    print("           'Engine' in one is the same 'Engine' as in the other.")

    print("\n        3. NO EXCEPTIONS. Suppose an electric bike arrives. It")
    print("           is a motorcycle, but it has no fuel tank and no spark")
    print("           plug. In a flat list you must remember to leave those")
    print("           two facts out - and nothing checks that you did.")

    # ---------- E: what we want instead ---------------------------------
    print("\n[E] What we want to write instead")
    print("""
      Vehicle         has Wheels, Brakes, Lights
      Motorcycle      is a Vehicle
                     has Engine, FuelTank, SparkPlug, Battery, Chain
      Honda CD70      is a Motorcycle
      Suzuki GS150    is a Motorcycle
      ... one line per bike ...
    """)
    structured = 2 + len(BIKES)
    print(f"   lines needed : {structured}")
    print(f"   flat facts    : {len(facts)}")
    print(f"   saving        : {len(facts) - structured} fewer lines, and")
    print("                   a new bike costs ONE line, not eight")
    print("\n   Nothing here lists the parts of a Honda CD70. The system")
    print("   works them out by following 'is a' upwards. That step is")
    print("   called INHERITANCE and it is the whole point of Part 3.")

    # ---------- F: the two halves of this week --------------------------
    print("\n[F] The two halves of this week")
    print(f"\n   {'':4}{'SEMANTIC NETWORK':<26}{'RULE-BASED SYSTEM'}")
    rows = [
        ("stores", "what things ARE", "what to DO about them"),
        ("shape", "nodes joined by links", "IF ... THEN ... rules"),
        ("answers", "what parts does it have?", "why will it not start?"),
        ("parts", "2, 3 and 4", "5, 6 and 7"),
    ]
    for label, left, right in rows:
        print(f"   {label:<10}{left:<26}{right}")

    print("\n   Part 8 joins them: the network tells the rules which")
    print("   parts a particular bike actually has, so the system never")
    print("   asks an electric bike owner about their spark plug.")
    print("\n   That combined program is the case study for this week.")
