#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct TreeNode {
    char *value;
    struct TreeNode *father;
    struct TreeNode *sibling;
    struct TreeNode *first_child;
} TreeNode;

/* Helper to duplicate strings portably in standard C11 */
static char *tree_str_dup(const char *s) {
    if (!s) return NULL;
    size_t len = strlen(s) + 1;
    char *copy = malloc(len);
    if (copy) {
        memcpy(copy, s, len);
    }
    return copy;
}

TreeNode *tree_node_create(const char *value, TreeNode *father) {
    TreeNode *node = malloc(sizeof(TreeNode));
    if (!node) return NULL;

    node->value = tree_str_dup(value);
    if (value && !node->value) {
        free(node);
        return NULL;
    }

    node->father = father;
    node->sibling = NULL;
    node->first_child = NULL;
    return node;
}

void tree_node_add_children(TreeNode *parent, const char * const *values, size_t count) {
    if (!parent || !values || count == 0) return;

    TreeNode *previous = NULL;

    for (size_t i = 0; i < count; i++) {
        TreeNode *node = tree_node_create(values[i], parent);
        if (!node) return; /* Allocation failure */

        if (parent->first_child == NULL) {
            parent->first_child = node;
        } else {
            previous->sibling = node;
        }
        previous = node;
    }
}

void print_tree(const TreeNode *node, int depth) {
    if (!node) return;

    for (int i = 0; i < depth; i++) {
        printf("  ");
    }
    printf("%s\n", node->value ? node->value : "(null)");

    const TreeNode *child = node->first_child;
    while (child) {
        print_tree(child, depth + 1);
        child = child->sibling;
    }
}

/* Helper to find a node's BFS index (replaces Python's `indexes` dictionary) */
static int find_node_index(TreeNode * const *nodes, size_t count, const TreeNode *target) {
    if (!target) return -1;
    for (size_t i = 0; i < count; i++) {
        if (nodes[i] == target) {
            return (int)i;
        }
    }
    return -1;
}

int save_tree_table(TreeNode *root, const char *filename) {
    if (!root || !filename) return -1;

    size_t capacity = 16;
    size_t count = 0;
    TreeNode **nodes = malloc(capacity * sizeof(TreeNode *));
    if (!nodes) return -1;

    /* Use the `nodes` array itself as the BFS queue with a read cursor `head` */
    nodes[count++] = root;
    size_t head = 0;

    while (head < count) {
        TreeNode *current = nodes[head++];
        TreeNode *child = current->first_child;

        while (child) {
            if (count == capacity) {
                capacity *= 2;
                TreeNode **resized = realloc(nodes, capacity * sizeof(TreeNode *));
                if (!resized) {
                    free(nodes);
                    return -1;
                }
                nodes = resized;
            }
            nodes[count++] = child;
            child = child->sibling;
        }
    }

    FILE *file = fopen(filename, "w");
    if (!file) {
        free(nodes);
        return -1;
    }

    fprintf(file, "Index | Value | Father | FirstChild | Sibling\n");

    for (size_t i = 0; i < count; i++) {
        TreeNode *node = nodes[i];
        int father_idx = find_node_index(nodes, count, node->father);
        int child_idx = find_node_index(nodes, count, node->first_child);
        int sibling_idx = find_node_index(nodes, count, node->sibling);

        fprintf(file, "%zu | %s | %d | %d | %d\n",
                i,
                node->value ? node->value : "",
                father_idx,
                child_idx,
                sibling_idx);
    }

    fclose(file);
    free(nodes);
    return 0;
}

void tree_free(TreeNode *node) {
    if (!node) return;

    TreeNode *child = node->first_child;
    while (child) {
        TreeNode *next = child->sibling;
        tree_free(child);
        child = next;
    }

    free(node->value);
    free(node);
}
