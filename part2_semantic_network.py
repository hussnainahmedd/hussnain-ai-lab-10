# =====================================================================
# CS344L - AI Lab | Week 10 | PART 2 of 8
# Topic : SEMANTIC NETWORKS - knowledge drawn as a graph
# Teacher: Raja Faisal Umar
# Run    : python part2_semantic_network.py
# =====================================================================
# A SEMANTIC NETWORK is knowledge stored as a graph:
#
#     NODES are things        Motorcycle, Engine, Honda CD70
#     LINKS are relations     is_a, has_part, property
#
# One link is one fact, and you read it as a short sentence:
#
#     Honda CD70 --is_a-->      Motorcycle
#     Motorcycle --has_part--> Engine
#     Motorcycle --wheels-->    2
#
# Three kinds of link do almost all the work:
#
#     is_a       this is a KIND of that       (Honda CD70 is a Motorcycle)
#     has_part   this CONTAINS that           (Motorcycle has an Engine)
#     property   this has this VALUE          (Motorcycle wheels = 2)
#
# Keep is_a and has_part apart in your head. A wheel is PART of a
# motorcycle; it is not a KIND of motorcycle. Mixing the two is the
# classic beginner mistake and it breaks inheritance in Part 3.
# =====================================================================

# ---------------------------------------------------------------------
# THE NETWORK
# Each node maps a relation name to what it points at. That is all a
# semantic network is - a dictionary of dictionaries.
# ---------------------------------------------------------------------
NETWORK = {
    "Vehicle": {
        "has_part": ["Wheels", "Brakes", "Lights", "Frame"],
        "property": {"purpose": "transport"},
    },
    "Motorcycle": {
        "is_a": ["Vehicle"],
        "has_part": ["Engine", "FuelTank", "SparkPlug", "Battery", "Chain"],
        "property": {"wheels": "2", "licence": "motorcycle licence"},
    },
    "Car": {
        "is_a": ["Vehicle"],
        "has_part": ["Engine", "FuelTank", "SparkPlug", "Battery",
                     "Gearbox", "Doors"],
        "property": {"wheels": "4", "licence": "car licence"},
    },
    "Honda CD70": {
        "is_a": ["Motorcycle"],
        "property": {"engine_cc": "70", "made_by": "Atlas Honda",
                     "starter": "kick only"},
    },
    "Suzuki GS150": {
        "is_a": ["Motorcycle"],
        "property": {"engine_cc": "150", "made_by": "Pak Suzuki",
                     "starter": "kick and electric"},
    },
    "Toyota Corolla": {
        "is_a": ["Car"],
        "property": {"engine_cc": "1300", "made_by": "Indus Motors"},
    },
}


def links_of(node, relation):
    """What this node points at with this relation - nothing inherited."""
    entry = NETWORK.get(node, {})
    value = entry.get(relation, [] if relation != "property" else {})
    return value


def every_link():
    """Flatten the whole network into one list of (from, label, to)."""
    triples = []
    for node, relations in NETWORK.items():
        for target in relations.get("is_a", []):
            triples.append((node, "is_a", target))
        for part in relations.get("has_part", []):
            triples.append((node, "has_part", part))
        for key, value in relations.get("property", {}).items():
            triples.append((node, key, value))
    return triples


def draw_branch(node, depth=0, seen=None):
    """Print the is_a tree downwards from a node."""
    seen = seen or set()
    if node in seen:
        return
    seen.add(node)
    print("   " + "    " * depth + ("" if depth == 0 else "`-- ") + node)
    for child in sorted(children_of(node)):
        draw_branch(child, depth + 1, seen)


def children_of(node):
    """Which nodes say 'is_a' about this one?"""
    return [other for other, relations in NETWORK.items()
            if node in relations.get("is_a", [])]


if __name__ == "__main__":
    print("PART 2: semantic networks")
    print("=" * 66)

    # ---------- A: the whole network as plain sentences ----------------
    print("\n[A] Every link in the network, read as a sentence")
    triples = every_link()
    for source, label, target in triples:
        print(f"   {source:<16} --{label:<10}--> {target}")
    print(f"\n   {len(triples)} links, {len(NETWORK)} nodes")

    # ---------- B: the shape of it --------------------------------------
    print("\n[B] The is_a tree - the backbone of the network")
    draw_branch("Vehicle")
    print("\n   Everything hangs off Vehicle. The deeper a node sits,")
    print("   the more specific it is: a Honda CD70 is a Motorcycle is")
    print("   a Vehicle.")

    # ---------- C: the three kinds of link ------------------------------
    print("\n[C] Why the three kinds of link are different")
    print(f"\n   {'link':<12}{'question it answers':<30}{'example'}")
    rows = [
        ("is_a", "what KIND of thing is it?", "Honda CD70 is_a Motorcycle"),
        ("has_part", "what is INSIDE it?", "Motorcycle has_part Engine"),
        ("property", "what VALUE does it have?", "Motorcycle wheels = 2"),
    ]
    for label, question, example in rows:
        print(f"   {label:<12}{question:<30}{example}")

    print("\n   is_a is the only one that INHERITS. Parts and properties")
    print("   travel down is_a links, which is Part 3. If you wrongly")
    print("   write 'Wheels is_a Motorcycle', the network will start")
    print("   claiming a wheel has an engine.")

    # ---------- D: what one node knows by itself ------------------------
    print("\n[D] What each node stores on its own")
    for node in ["Vehicle", "Motorcycle", "Honda CD70"]:
        parts = links_of(node, "has_part")
        props = links_of(node, "property")
        print(f"\n    {node}")
        print(f"       is_a       : {links_of(node, 'is_a') or '(nothing)'}")
        print(f"       has_part : {parts if parts else '(nothing)'}")
        if not props:
            print(f"        property : (nothing)")
        for key, value in props.items():
            print(f"        property : {key} = {value}")

    print("\n   Look at Honda CD70. It stores NO parts at all - not one.")
    print("   Yet the workshop knows it has an engine, a spark plug and")
    print("   two wheels. Working that out is inheritance, in Part 3.")

    # ---------- E: asking the network a question ------------------------
    print("\n[E] A question the network can already answer")
    print("   'Which vehicles does the workshop know about?'")
    for node in sorted(NETWORK):
        depth = 0
        current = node
        while links_of(current, "is_a"):
            current = links_of(current, "is_a")[0]
            depth += 1
        kind = "general kind" if children_of(node) else "an actual machine"
        print(f"       {node:<16} {depth} levels below Vehicle  {kind}")

    # ---------- F: what a semantic network is good at -------------------
    print("\n[F] What this shape buys us")
    print("   1. One fact, written once. 'A motorcycle has an engine'")
    print("      appears on exactly one link.")
    print("   2. A new bike costs ONE link: is_a Motorcycle. Everything")
    print("      else is already known.")
    print("   3. The links are readable. A workshop manager who has")
    print("      never seen code can check them and spot a mistake.")
    print("\n   That last point is why semantic networks survived. A")
    print("   knowledge base nobody can read is a knowledge base nobody")
    print("   can correct.")
