# =====================================================================
# CS344L - AI Lab | Week 10 | PART 4 of 8
# Topic : EXCEPTIONS - when the general rule has to be overruled
# Teacher: Raja Faisal Umar
# Run    : python part4_exceptions.py
# =====================================================================
# An electric bike arrives at the workshop. It IS a motorcycle - two
# wheels, a chain, brakes, a licence plate. So the network puts it
# under Motorcycle, and inheritance immediately gives it a fuel tank
# and a spark plug.
#
# It has neither.
#
# This is the oldest problem in knowledge representation, and the
# textbook version is about birds: every bird flies, a penguin is a
# bird, so a penguin flies. The fix is the same in both cases.
#
# We stop treating inherited facts as certainties and start treating
# them as DEFAULTS:
#
#     a thing has whatever its kind has,
#     UNLESS the thing itself says otherwise
#
# The thing itself always wins. We add one new link, no_part, and the
# inheritance walk learns to respect it.
#
# This is called DEFAULT REASONING, and it has a surprising property:
# adding a new fact can REMOVE a conclusion the system already had.
# Ordinary logic can never do that, and Section E measures it.
# =====================================================================

from part2_semantic_network import NETWORK, links_of
from part3_inheritance import ancestors


# ---------------------------------------------------------------------
# The electric bike, and a racing bike with no lights. Both are real
# motorcycles that break one general rule each.
# ---------------------------------------------------------------------
NETWORK["Electric Bike"] = {
    "is_a": ["Motorcycle"],
    "has_part": ["ElectricMotor", "ChargingPort"],
    "no_part": ["FuelTank", "SparkPlug", "Engine"],
    "property": {"engine_cc": "0", "fuel": "electricity"},
}

NETWORK["Race Bike"] = {
    "is_a": ["Motorcycle"],
    "no_part": ["Lights"],
    "property": {"road_legal": "no"},
}


def blocked_parts(node):
    """Parts this node explicitly refuses to inherit."""
    blocked = []
    for level in [node] + ancestors(node):
        for part in NETWORK.get(level, {}).get("no_part", []):
            if part not in blocked:
                blocked.append(part)
    return blocked


def all_parts_with_exceptions(node):
    """Inheritance, but a no_part link cancels the inherited part.

    We collect the blocked list FIRST, then walk the chain and skip
    anything on it. The node's own wishes beat the general rule.
    """
    blocked = blocked_parts(node)
    found = []
    for level in [node] + ancestors(node):
        for part in links_of(level, "has_part"):
            if part in blocked:
                continue                 # the exception wins
            if part not in found:
                found.append(part)
    return found


def wrapped(parts, indent, width=58):
    """Print a long list of parts over several lines."""
    line = ""
    out = []
    for part in parts:
        if len(line) + len(part) + 2 > width:
            out.append(line.rstrip(", "))
            line = ""
        line += part + ", "
    out.append(line.rstrip(", "))
    for i, piece in enumerate(out):
        print(" " * indent + piece)


def compare(node):
    """What plain inheritance says against what defaults say."""
    from part3_inheritance import all_parts
    naive = all_parts(node)
    careful = all_parts_with_exceptions(node)
    removed = [p for p in naive if p not in careful]
    added = [p for p in careful if p not in naive]
    return naive, careful, removed, added


if __name__ == "__main__":
    print("PART 4: inheritance with exceptions")
    print("=" * 66)

    # ---------- A: the problem, in one line ------------------------------
    print("\n[A] The problem")
    from part3_inheritance import all_parts
    print("   An electric bike is filed under Motorcycle.")
    print("   Plain inheritance from Part 3 then says it has:\n")
    wrapped(all_parts("Electric Bike"), 6)
    print("\n   A fuel tank and a spark plug on a battery-powered bike.")
    print("   The network is confidently wrong.")

    # ---------- B: the fix ------------------------------------------------
    print("\n[B] The fix: one new kind of link")
    print("""
      NETWORK["Electric Bike"] = {
          "is_a":     ["Motorcycle"],
          "has_part": ["ElectricMotor", "ChargingPort"],
          "no_part": ["FuelTank", "SparkPlug", "Engine"],    # <-- new
      }
    """)
    print("   no_part means: whatever my kind says, I do not have this.")

    # ---------- C: the result ---------------------------------------------
    print("\n[C] Before and after")
    for node in ["Electric Bike", "Race Bike"]:
        naive, careful, removed, added = compare(node)
        print(f"\n   {node}")
        print("      plain inheritance :")
        wrapped(naive, 9)
        print("      with exceptions   :")
        wrapped(careful, 9)
        print(f"      cancelled         : {', '.join(removed) or '(none)'}")
        print(f"      added by itself   : {', '.join(added) or '(none)'}")

    # ---------- D: the rest of the workshop is untouched -------------------
    print("\n[D] The ordinary bikes are not affected")
    print(f"\n   {'machine':<16}{'parts':>7}{'cancelled':>12}")
    for node in ["Honda CD70", "Suzuki GS150", "Electric Bike",
                 "Race Bike"]:
        parts = all_parts_with_exceptions(node)
        print(f"   {node:<16}{len(parts):>7}"
              f"{len(blocked_parts(node)):>12}")

    print("\n   This is the point of defaults. The general rule still")
    print("   covers everything, and only the odd case carries the cost")
    print("   of being odd - one extra line, on its own node.")

    # ---------- E: the strange property -----------------------------------
    print("\n[E] Something ordinary logic can never do")
    print("   Watch what adding a fact does to an existing conclusion.")

    NETWORK["Test Bike"] = {"is_a": ["Motorcycle"]}
    before = all_parts_with_exceptions("Test Bike")
    print(f"\n   step 1 a new bike, nothing special said about it")
    print(f"           has a FuelTank? {('FuelTank' in before)}")

    NETWORK["Test Bike"]["no_part"] = ["FuelTank"]
    after = all_parts_with_exceptions("Test Bike")
    print(f"\n   step 2 we ADD one fact: it has no fuel tank")
    print(f"           has a FuelTank? {('FuelTank' in after)}")

    print("\n        We added knowledge and a conclusion DISAPPEARED.")
    print("   In Week 9 that was impossible: more sentences in the")
    print("   knowledge base could only ever mean more entailments,")
    print("   never fewer. That property is called MONOTONIC.")
    print("\n   Default reasoning is NON-MONOTONIC, and real life is")
    print("   too. 'The shop opens at nine' is true until you learn it")
    print("   is a public holiday.")
    del NETWORK["Test Bike"]

    # ---------- F: the price ----------------------------------------------
    print("\n[F] What non-monotonic reasoning costs you")
    print("   1. Conclusions are provisional. Anything the system told")
    print("      you may be withdrawn when the next fact arrives.")
    print("\n   2. Order can matter. If two levels disagree, something")
    print("      has to decide which wins. Our rule is simple - the")
    print("      more specific node wins - and it is enough here.")
    print("\n   3. You cannot prove things the Week 9 way any more. The")
    print("      guarantee is gone; what you get instead is a system")
    print("      that can describe the real world without drowning in")
    print("      special cases.")
    print("\n   That trade is why almost every practical knowledge base")
    print("   uses defaults, and why almost every one of them")
    print("   occasionally says something it has to take back.")
