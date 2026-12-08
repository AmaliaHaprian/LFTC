class TreeNode:
    def __init__(self, value, father=None):
        self.value = value
        self.father = father
        self.sibling = None
        self.first_child = None

    def add_children(self, values):
        previous = None

        for value in values:
            node = TreeNode(value, self)

            if self.first_child is None:
                self.first_child = node
            else:
                previous.sibling = node

            previous = node

def print_tree(node, depth=0):
    if node is None:
        return

    print("  " * depth + str(node.value))

    child = node.first_child

    while child:
        print_tree(child, depth + 1)
        child = child.sibling

def save_tree_table(root, filename):
    nodes = []
    queue = [root]

    while queue:
        node = queue.pop(0)
        nodes.append(node)

        child = node.first_child
        while child:
            queue.append(child)
            child = child.sibling

    with open(filename, "w") as file:
        file.write("Index | Value | Father | FirstChild | Sibling\n")

        indexes = {node: i for i, node in enumerate(nodes)}

        for i, node in enumerate(nodes):
            father = indexes.get(node.father, -1)
            child = indexes.get(node.first_child, -1)
            sibling = indexes.get(node.sibling, -1)

            file.write(
                f"{i} | {node.value} | {father} | "
                f"{child} | {sibling}\n"
            )