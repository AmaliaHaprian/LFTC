#ifndef LL1_PARSER_H
#define LL1_PARSER_H

#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tree.c"
#include "DSLGrammar.c"

/* Assumes TreeNode and Grammar (with StringSet, Production, str_dup,
 * grammar_load, grammar_compute_first, grammar_compute_follow,
 * tree_node_create, tree_node_add_children, print_tree, save_tree_table)
 * are included from the previous two parts. */

typedef struct {
    char *token;
    int position;
} PIFEntry;

typedef struct {
    char *nonterminal;
    char *terminal;
    const Production *existing;
    const Production *incoming;
} ParseConflict;

typedef struct {
    const Grammar *grammar;

    /* 2D lookup table indexed by [nonterminal_idx * col_count + terminal_idx]
     * Columns are grammar->terminals plus "$" at index grammar->terminals.count.
     * Stores pointer to Production in grammar->productions (or NULL if empty). */
    const Production **table;
    StringSet table_terminals; /* grammar->terminals + "$" */

    ParseConflict *conflicts;
    size_t conflict_count;
    size_t conflict_capacity;
} LL1Parser;

typedef struct {
    char **stack_symbols;
    size_t stack_count;
    char **remaining_input;
    size_t input_count;
    char *action;
} ParseStep;

typedef struct {
    bool accepted;
    char *error;

    const Production **productions;
    size_t prod_count;
    size_t prod_capacity;

    char **derivation;
    size_t deriv_count;
    size_t deriv_capacity;

    TreeNode *root;

    ParseStep *steps;
    size_t step_count;
    size_t step_capacity;
} ParseResult;

typedef struct {
    char *symbol;
    TreeNode *node;
} StackItem;

#endif