# =====================================================================
# CS344L - AI Lab | Week 10 | PART 3 of 8
# Topic : INHERITANCE - one fact, written once, true everywhere below
# Teacher: Raja Faisal Umar
# Run    : python part3_inheritance.py
# =====================================================================
# The Honda CD70 node stores no parts at all. Yet the workshop knows
# it has an engine, a spark plug and two wheels.
#
# It works that out by WALKING UP the is_a links:
#
#     Honda CD70 --is_a--> Motorcycle --is_a--> Vehicle
#
# and collecting everything it finds on the way. That is INHERITANCE.
#
# The rule in one line:
#
#     a thing has whatever its KIND has
#
# Two things to notice about the code below. First, it is a loop up a
# chain - about ten lines. Second, it is exactly the same idea as a
# subclass inheriting from a parent class in Python, except that here
# the hierarchy is DATA we can edit at runtime, not code we have to
# recompile. A workshop manager can add a bike model without a
# programmer.
# =====================================================================

from part2_semantic_network import NETWORK, links_of


def ancestors(node):
    """Walk up the is_a links and list every kind this node falls under.

    Honda CD70 -> ['Motorcycle', 'Vehicle']
    """
    chain, current = [], node
    while True:
        parents = links_of(current, "is_a")
        if not parents:
            break
        current = parents[0]          # one parent per node in this network
        if current in chain:          # safety net against a loop
            break
        chain.append(current)
    return chain


def all_parts(node):
    """Every part this node has, its own plus everything inherited."""
    found = []
    for level in [node] + ancestors(node):
        for part in links_of(level, "has_part"):
            if part not in found:
                found.append(part)
    return found


def all_properties(node):
    """Every property, with the NEAREST value winning.

    We walk from the node upwards, so a value stored on the node
    itself is seen first and is never overwritten by a general one.
    """
    found = {}
    for level in [node] + ancestors(node):
        for key, value in links_of(level, "property").items():
            if key not in found:       # first one wins - the most specific
                found[key] = (value, level)
    return found


def explain_part(node, part):
    """Which level in the chain actually supplies this part?"""
    for level in [node] + ancestors(node):
        if part in links_of(level, "has_part"):
            return level
    return None


if __name__ == "__main__":
    print("PART 3: inheritance")
    print("=" * 66)

    # ---------- A: the chain upwards ------------------------------------
    print("\n[A] Walking up the is_a links")
    for node in ["Honda CD70", "Suzuki GS150", "Toyota Corolla",
                 "Motorcycle"]:
        chain = " -> ".join([node] + ancestors(node))
        print(f"   {chain}")

    print("\n   Each arrow is one is_a link. Inheritance is just")
    print("   following them and collecting what you pass.")

    # ---------- B: parts, and where each one came from -------------------
    print("\n[B] What a Honda CD70 has, and who supplied it")
    print(f"\n   {'part':<14}{'inherited from'}")
    for part in all_parts("Honda CD70"):
        source = explain_part("Honda CD70", part)
        label = "its own node" if source == "Honda CD70" else source
        print(f"   {part:<14}{label}")
    own = len(links_of("Honda CD70", "has_part"))
    total = len(all_parts("Honda CD70"))
    print(f"\n    stored on the node itself : {own}")
    print(f"    known after inheritance   : {total}")
    print("\n    Nine parts from zero stored facts. Nothing was typed")
    print("    twice, and nothing can fall out of step.")

    # ---------- C: the same for every machine ---------------------------
    print("\n[C] Every machine in the workshop")
    print(f"\n    {'machine':<16}{'own parts':>11}{'after inheriting':>19}")
    for node in ["Honda CD70", "Suzuki GS150", "Toyota Corolla"]:
        print(f"    {node:<16}{len(links_of(node, 'has_part')):>11}"
              f"{len(all_parts(node)):>19}")

    # ---------- D: properties, and which value wins ----------------------
    print("\n[D] Properties: the nearest value wins")
    print(f"\n   {'property':<14}{'value':<22}{'came from'}")
    for key, (value, level) in sorted(all_properties("Honda CD70").items()):
        label = "its own node" if level == "Honda CD70" else level
        print(f"   {key:<14}{value:<22}{label}")

    print("\n   'engine_cc' comes from the bike itself, 'wheels' from")
    print("   Motorcycle, 'purpose' all the way from Vehicle. The")
    print("   search stops at the first level that has an answer.")
    # ---------- E: adding a new bike ------------------------------------
    print("\n[E] Adding a brand new model to the workshop")
    print("   The workshop starts servicing the Yamaha YBR125.")
    print("   Here is the ENTIRE change needed:\n")
    print('      NETWORK["Yamaha YBR125"] = {')
    print('          "is_a": ["Motorcycle"],')
    print('          "property": {"engine_cc": "125"},')
    print('      }')

    NETWORK["Yamaha YBR125"] = {
        "is_a": ["Motorcycle"],
        "property": {"engine_cc": "125"},
    }

    parts = all_parts("Yamaha YBR125")
    print(f"\n    parts the system now knows it has : {len(parts)}")
    print(f"       {', '.join(parts)}")
    print(f"    parts we had to type               : 0")
    print("\n    In Part 1, the flat version needed eight new facts and")
    print("    a chance to forget one. Here there is nothing to forget.")

    # ---------- F: the honest warning -----------------------------------
    print("\n[F] Where this goes wrong")
    print("   Inheritance is only as good as the is_a links. Put a node")
    print("   under the wrong kind and every fact below it is wrong at")
    print("   once - quietly, with no error message.")
    print("\n   Watch what happens if somebody files a spark plug as a")
    print("   kind of motorcycle rather than a part of one:\n")

    NETWORK["SparkPlug"] = {"is_a": ["Motorcycle"]}
    wrong = all_parts("SparkPlug")
    print(f"      a SparkPlug now 'has' {len(wrong)} parts:")
    print(f"         {', '.join(wrong[:5])}")
    print(f"         {', '.join(wrong[5:])}")
    print("\n   The system is now certain that a spark plug contains an")
    print("   engine, a fuel tank and another spark plug. No warning,")
    print("   no crash - just confident nonsense.")
    del NETWORK["SparkPlug"]

    print("\n   And there is a second problem this file cannot handle at")
    print("   all. An electric bike IS a motorcycle, but it has no fuel")
    print("   tank and no spark plug. Inheritance as written gives it")
    print("   both. Fixing that is Part 4.")
