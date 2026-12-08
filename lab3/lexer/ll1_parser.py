import scanner
from tree import TreeNode, print_tree, save_tree_table
from DSLGrammar import Grammar

def pif_to_tokens(pif):
    return [token for token, position in pif]

class LL1Parser:
    def __init__(self, grammar):
        self.grammar = grammar
        self.table = {}
        self.conflicts = []

    def build_table(self):
        self.table = {}
        self.conflicts = []

        for lhs, rhs in self.grammar.productions:
            first_rhs = self.grammar.compute_first_of_sequence(rhs)

            for terminal in first_rhs - {"epsilon"}:
                self._add_entry(lhs, terminal, (lhs, rhs))

            if "epsilon" in first_rhs:
                for terminal in self.grammar.follow[lhs]:
                    self._add_entry(lhs, terminal, (lhs, rhs))
        return self.table

    def _add_entry(self, lhs, terminal, production):
        key = (lhs, terminal)

        if key in self.table and self.table[key]!=production:
            self.conflicts.append((key, self.table[key], production))
        else:
            self.table[key] = production

    def ll1_parser(self, tokens):
        tokens = list(tokens) + ['$']  #tokens
        root = TreeNode(self.grammar.start_symbol)
        stack = [('$', None), (self.grammar.start_symbol, root)]

        index = 0
        steps = []
        productions = []
        derivation = [self.grammar.start_symbol]

        while stack:
            top, node = stack.pop()

            current_token = tokens[index]
            steps.append({
                "stack": [item[0] for item in stack] + [top],
                "input": tokens[index:],
                "action": ""
            })
            if top == '$':
                if current_token == '$':
                    return {
                        "accepted": True,
                        "productions": productions,
                        "derivation": derivation,
                        "root": root,
                        "steps": steps,
                    }
                return {
                    "accepted": False,
                    "error": f"unexpected token  {current_token}",
                    "productions": productions,
                    "derivation": derivation,
                    "root": root,
                    "steps": steps,
                }

            if top in self.grammar.terminals:
                if top == current_token:
                    index += 1
                    continue

                return {
                    "accepted": False,
                    "error": f"Expected {top}, got {current_token}",
                    "productions": productions,
                    "derivation": derivation,
                    "root": root,
                    "steps": steps,
                }
            else:
                production = self.table.get((top, current_token))
                if production is None:
                    return {
                        "accepted": False,
                        "error": f"No rule for ({top}, {current_token})",
                        "productions": productions,
                        "derivation": derivation,
                        "root": root,
                        "steps": steps
                    }
                lhs, rhs = production
                productions.append((lhs,rhs))

                for i, symbol in enumerate(derivation):
                    if symbol == lhs:
                        if rhs == ["epsilon"]:
                            derivation.pop(i)
                        else:
                            derivation[i:i+1] = rhs
                        break
                if rhs == ["epsilon"]:
                    node.add_children(["epsilon"])
                else:
                    node.add_children(rhs)

                if rhs != ["epsilon"]:
                    children = []
                    child = node.first_child

                    while child:
                        children.append(child)
                        child = child.sibling

                    for symbol, child_node in reversed(list(zip(rhs, children))):
                        stack.append((symbol, child_node))

        return {"accepted": False,
                "error": "Stack emptied unexpectedly",
                "productions": productions,
                "derivation": derivation,
                "root": root,
                "steps": steps
                }

def print_productions(productions):
    print("\nProductions string:")

    for lhs, rhs in productions:
        print(f"{lhs} -> {' '.join(rhs)}")

def print_derivation(derivation):
    print("\nDerivation string:")

    for step in derivation:
        print(step)

def print_parsing_table(parser):
    print("\nLL(1) parsing table:")

    for (nonterminal, terminal), production in sorted(parser.table.items()):
        lhs, rhs = production
        print(
            f"M[{nonterminal}, {terminal}] = "
            f"{lhs} -> {' '.join(rhs)}"
        )

pif, st = scanner.scan()

def run_parser():
    grammar = Grammar("grammar.txt")
    # print("Start symbol:", grammar.start_symbol)
    #
    # print("\nNonterminals:")
    # print(sorted(grammar.nonterminals))
    #
    # print("\nTerminals:")
    # print(sorted(grammar.terminals))
    #
    # print("\nProductions:")
    # for lhs, rhs in grammar.productions:
    #     print(lhs, "->", " ".join(rhs))

    grammar.compute_first()
    grammar.compute_follow()

    print("\n=== GRAMMAR ANALYSIS ===")
    grammar.print_first_follow()

    parser = LL1Parser(grammar)
    parser.build_table()

    if parser.conflicts:
        print("\nGrammar is NOT LL(1). Conflicts:")
        for conflict in parser.conflicts:
            print(conflict)
        return

    print("\nGrammar is LL(1).")

    print_parsing_table(parser)

    result = parser.ll1_parser(pif_to_tokens(pif))

    print("\nAccepted:", result["accepted"])

    if not result["accepted"]:
        print("Error:", result["error"])

    print_productions(result["productions"])
    print_derivation(result["derivation"])

    print("\nParsing tree:")
    print_tree(result["root"])

    save_tree_table(result["root"], "parse_tree.txt")

    return result

if __name__ == "__main__":
    run_parser()