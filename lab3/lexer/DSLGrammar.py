def clean_symbol(symbol):
    symbol = symbol.strip()

    if symbol.startswith("<") and symbol.endswith(">"):
        return symbol[1:-1].strip()

    return symbol
class Grammar:
    def __init__(self, filename):
        self.productions = []
        self.nonterminals = set()
        self.terminals = set()
        self.start_symbol = None
        self.first = {}
        self.follow = {}

        self.read_grammar(filename)

    def read_grammar(self, filename):
        with open(filename, "r") as file:
            for line in file:
                line = line.strip()

                if not line or line.startswith("#"):
                    continue
                lhs, rhs = line.split("::=", 1)

                lhs = clean_symbol(lhs)
                alternatives = rhs.strip().split("|")

                self.nonterminals.add(lhs)

                for alternative in alternatives:
                    symbols = alternative.strip().split()

                    if not symbols:
                        symbols = ["epsilon"]

                    symbols = [clean_symbol(s) for s in symbols]

                    self.productions.append((lhs, symbols))

        self.start_symbol = self.productions[0][0]

        # Find terminals: RHS symbols that are not nonterminals
        for lhs, rhs in self.productions:
            for symbol in rhs:
                if symbol != "epsilon" and symbol not in self.nonterminals:
                    self.terminals.add(symbol)

    def compute_first_of_sequence(self, sequence):
        result = set()

        if not sequence or sequence == ["epsilon"]:
            return {"epsilon"}

        for symbol in sequence:
            if symbol == "epsilon":
                result.add("epsilon")
                break

            if symbol in self.terminals:
                result.add(symbol)
                break

            # Nonterminal
            result.update(self.first[symbol] - {"epsilon"})

            if "epsilon" not in self.first[symbol]:
                break
        else:
            result.add("epsilon")

        return result

    def compute_first(self):
        self.first = {
            nt: set() for nt in self.nonterminals
        }

        changed = True

        while changed:
            changed = False

            for lhs, rhs in self.productions:
                result = self.compute_first_of_sequence(rhs)

                old_size = len(self.first[lhs])
                self.first[lhs].update(result)

                if len(self.first[lhs]) > old_size:
                    changed = True

        return self.first

    def compute_follow(self):
        if not self.first:
            self.compute_first()

        self.follow = {
            nt: set() for nt in self.nonterminals
        }

        self.follow[self.start_symbol].add("$")

        changed = True

        while changed:
            changed = False

            for lhs, rhs in self.productions:
                for i, symbol in enumerate(rhs):

                    if symbol not in self.nonterminals:
                        continue

                    beta = rhs[i + 1:]
                    first_beta = self.compute_first_of_sequence(beta)

                    # FIRST(beta) - epsilon goes to FOLLOW(symbol)
                    additions = first_beta - {"epsilon"}

                    old_size = len(self.follow[symbol])
                    self.follow[symbol].update(additions)

                    if len(self.follow[symbol]) > old_size:
                        changed = True

                    # If beta is empty or nullable,
                    # FOLLOW(lhs) goes to FOLLOW(symbol)
                    if not beta or "epsilon" in first_beta:
                        old_size = len(self.follow[symbol])

                        self.follow[symbol].update(self.follow[lhs])

                        if len(self.follow[symbol]) > old_size:
                            changed = True

        return self.follow

    def print_first_follow(self):
        print("\nFIRST sets:")
        for nt in sorted(self.nonterminals):
            print(f"FIRST({nt}) = {self.first[nt]}")

        print("\nFOLLOW sets:")
        for nt in sorted(self.nonterminals):
            print(f"FOLLOW({nt}) = {self.follow[nt]}")