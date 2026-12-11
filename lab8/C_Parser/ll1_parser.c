#include "ll1_parser.h"

LL1Parser *ll1_parser_create(const Grammar *grammar) {
    if (!grammar) return NULL;

    LL1Parser *p = calloc(1, sizeof(LL1Parser));
    if (!p) return NULL;

    p->grammar = grammar;
    string_set_init(&p->table_terminals);

    for (size_t i = 0; i < grammar->terminals.count; i++) {
        string_set_add(&p->table_terminals, grammar->terminals.items[i]);
    }
    string_set_add(&p->table_terminals, "$");

    size_t rows = grammar->nonterminals.count;
    size_t cols = p->table_terminals.count;
    p->table = calloc(rows * cols, sizeof(const Production *));
    if (!p->table) {
        string_set_free(&p->table_terminals);
        free(p);
        return NULL;
    }

    return p;
}

static bool productions_equal(const Production *a, const Production *b) {
    if (a == b) return true;
    if (!a || !b || a->rhs_count != b->rhs_count) return false;
    if (strcmp(a->lhs, b->lhs) != 0) return false;
    for (size_t i = 0; i < a->rhs_count; i++) {
        if (strcmp(a->rhs[i], b->rhs[i]) != 0) return false;
    }
    return true;
}

static void ll1_parser_add_entry(LL1Parser *p, const char *lhs, const char *terminal, const Production *prod) {
    int row = string_set_index_of(&p->grammar->nonterminals, lhs);
    int col = string_set_index_of(&p->table_terminals, terminal);
    if (row < 0 || col < 0) return;

    size_t idx = (size_t)row * p->table_terminals.count + (size_t)col;
    const Production *existing = p->table[idx];

    if (existing != NULL && !productions_equal(existing, prod)) {
        if (p->conflict_count == p->conflict_capacity) {
            size_t new_cap = p->conflict_capacity == 0 ? 4 : p->conflict_capacity * 2;
            ParseConflict *resized = realloc(p->conflicts, new_cap * sizeof(ParseConflict));
            if (!resized) return;
            p->conflicts = resized;
            p->conflict_capacity = new_cap;
        }
        ParseConflict *c = &p->conflicts[p->conflict_count++];
        c->nonterminal = str_dup(lhs);
        c->terminal = str_dup(terminal);
        c->existing = existing;
        c->incoming = prod;
    } else {
        p->table[idx] = prod;
    }
}

void ll1_parser_build_table(LL1Parser *p) {
    if (!p || !p->grammar) return;

    size_t cells = p->grammar->nonterminals.count * p->table_terminals.count;
    memset(p->table, 0, cells * sizeof(const Production *));

    for (size_t i = 0; i < p->conflict_count; i++) {
        free(p->conflicts[i].nonterminal);
        free(p->conflicts[i].terminal);
    }
    p->conflict_count = 0;

    for (size_t i = 0; i < p->grammar->prod_count; i++) {
        const Production *prod = &p->grammar->productions[i];
        StringSet first_rhs = grammar_compute_first_of_sequence(p->grammar, prod->rhs, prod->rhs_count);

        for (size_t j = 0; j < first_rhs.count; j++) {
            const char *term = first_rhs.items[j];
            if (strcmp(term, "epsilon") != 0) {
                ll1_parser_add_entry(p, prod->lhs, term, prod);
            }
        }

        if (string_set_contains(&first_rhs, "epsilon")) {
            int lhs_idx = string_set_index_of(&p->grammar->nonterminals, prod->lhs);
            if (lhs_idx >= 0 && p->grammar->follow) {
                const StringSet *follow_lhs = &p->grammar->follow[lhs_idx];
                for (size_t j = 0; j < follow_lhs->count; j++) {
                    ll1_parser_add_entry(p, prod->lhs, follow_lhs->items[j], prod);
                }
            }
        }

        string_set_free(&first_rhs);
    }
}

static const Production *ll1_parser_lookup(const LL1Parser *p, const char *nonterminal, const char *terminal) {
    int row = string_set_index_of(&p->grammar->nonterminals, nonterminal);
    int col = string_set_index_of(&p->table_terminals, terminal);
    if (row < 0 || col < 0) return NULL;
    return p->table[(size_t)row * p->table_terminals.count + (size_t)col];
}

void ll1_parser_free(LL1Parser *p) {
    if (!p) return;
    free(p->table);
    string_set_free(&p->table_terminals);
    for (size_t i = 0; i < p->conflict_count; i++) {
        free(p->conflicts[i].nonterminal);
        free(p->conflicts[i].terminal);
    }
    free(p->conflicts);
    free(p);
}


static void record_step(ParseResult *res, const StackItem *stack, size_t stack_count,
                        const char *top, char * const *tokens, size_t total_tokens, size_t index) {
    if (res->step_count == res->step_capacity) {
        size_t new_cap = res->step_capacity == 0 ? 16 : res->step_capacity * 2;
        ParseStep *resized = realloc(res->steps, new_cap * sizeof(ParseStep));
        if (!resized) return;
        res->steps = resized;
        res->step_capacity = new_cap;
    }

    ParseStep *step = &res->steps[res->step_count++];
    step->stack_count = stack_count + 1;
    step->stack_symbols = malloc(step->stack_count * sizeof(char *));
    for (size_t i = 0; i < stack_count; i++) {
        step->stack_symbols[i] = str_dup(stack[i].symbol);
    }
    step->stack_symbols[stack_count] = str_dup(top);

    step->input_count = total_tokens - index;
    step->remaining_input = malloc(step->input_count * sizeof(char *));
    for (size_t i = 0; i < step->input_count; i++) {
        step->remaining_input[i] = str_dup(tokens[index + i]);
    }
    step->action = str_dup("");
}

static void record_production(ParseResult *res, const Production *prod) {
    if (res->prod_count == res->prod_capacity) {
        size_t new_cap = res->prod_capacity == 0 ? 16 : res->prod_capacity * 2;
        const Production **resized = realloc(res->productions, new_cap * sizeof(const Production *));
        if (!resized) return;
        res->productions = resized;
        res->prod_capacity = new_cap;
    }
    res->productions[res->prod_count++] = prod;
}

static void update_derivation(ParseResult *res, const Production *prod) {
    bool is_epsilon = (prod->rhs_count == 1 && strcmp(prod->rhs[0], "epsilon") == 0);

    for (size_t i = 0; i < res->deriv_count; i++) {
        if (strcmp(res->derivation[i], prod->lhs) == 0) {
            free(res->derivation[i]);

            if (is_epsilon) {
                memmove(&res->derivation[i], &res->derivation[i + 1],
                        (res->deriv_count - i - 1) * sizeof(char *));
                res->deriv_count--;
            } else {
                size_t needed = res->deriv_count - 1 + prod->rhs_count;
                if (needed > res->deriv_capacity) {
                    size_t new_cap = needed * 2;
                    char **resized = realloc(res->derivation, new_cap * sizeof(char *));
                    if (!resized) return;
                    res->derivation = resized;
                    res->deriv_capacity = new_cap;
                }
                memmove(&res->derivation[i + prod->rhs_count], &res->derivation[i + 1],
                        (res->deriv_count - i - 1) * sizeof(char *));
                for (size_t j = 0; j < prod->rhs_count; j++) {
                    res->derivation[i + j] = str_dup(prod->rhs[j]);
                }
                res->deriv_count = needed;
            }
            break;
        }
    }
}

ParseResult *ll1_parse(const LL1Parser *parser, const char * const *input_tokens, size_t token_count) {
    ParseResult *res = calloc(1, sizeof(ParseResult));
    if (!res) return NULL;

    /* Copy tokens and append '$' */
    size_t total_tokens = token_count + 1;
    char **tokens = malloc(total_tokens * sizeof(char *));
    for (size_t i = 0; i < token_count; i++) {
        tokens[i] = str_dup(input_tokens[i]);
    }
    tokens[token_count] = str_dup("$");

    res->root = tree_node_create(parser->grammar->start_symbol, NULL);

    /* Initialize derivation = [start_symbol] */
    res->deriv_capacity = 8;
    res->derivation = malloc(res->deriv_capacity * sizeof(char *));
    res->derivation[0] = str_dup(parser->grammar->start_symbol);
    res->deriv_count = 1;

    /* Initialize stack = [('$', NULL), (start_symbol, root)] */
    size_t stack_cap = 16;
    size_t stack_count = 0;
    StackItem *stack = malloc(stack_cap * sizeof(StackItem));
    stack[stack_count++] = (StackItem){str_dup("$"), NULL};
    stack[stack_count++] = (StackItem){str_dup(parser->grammar->start_symbol), res->root};

    size_t index = 0;
    char err_buf[256];

    while (stack_count > 0) {
        StackItem current = stack[--stack_count];
        char *top = current.symbol;
        TreeNode *node = current.node;
        const char *current_token = tokens[index];

        record_step(res, stack, stack_count, top, tokens, total_tokens, index);

        if (strcmp(top, "$") == 0) {
            if (strcmp(current_token, "$") == 0) {
                res->accepted = true;
            } else {
                snprintf(err_buf, sizeof(err_buf), "unexpected token  %s", current_token);
                res->error = str_dup(err_buf);
            }
            free(top);
            goto cleanup;
        }

        if (string_set_contains(&parser->grammar->terminals, top)) {
            if (strcmp(top, current_token) == 0) {
                index++;
                free(top);
                continue;
            }
            snprintf(err_buf, sizeof(err_buf), "Expected %s, got %s", top, current_token);
            res->error = str_dup(err_buf);
            free(top);
            goto cleanup;
        }

        /* Nonterminal lookup */
        const Production *prod = ll1_parser_lookup(parser, top, current_token);
        if (!prod) {
            snprintf(err_buf, sizeof(err_buf), "No rule for (%s, %s)", top, current_token);
            res->error = str_dup(err_buf);
            free(top);
            goto cleanup;
        }

        record_production(res, prod);
        update_derivation(res, prod);

        bool is_epsilon = (prod->rhs_count == 1 && strcmp(prod->rhs[0], "epsilon") == 0);
        if (is_epsilon) {
            const char *eps[] = {"epsilon"};
            tree_node_add_children(node, eps, 1);
        } else {
            tree_node_add_children(node, (const char * const *)prod->rhs, prod->rhs_count);

            /* Collect child pointers and push onto stack in reverse order */
            TreeNode **children = malloc(prod->rhs_count * sizeof(TreeNode *));
            TreeNode *child = node->first_child;
            size_t c_idx = 0;
            while (child && c_idx < prod->rhs_count) {
                children[c_idx++] = child;
                child = child->sibling;
            }

            for (size_t i = prod->rhs_count; i > 0; i--) {
                size_t idx = i - 1;
                if (stack_count == stack_cap) {
                    stack_cap *= 2;
                    StackItem *resized = realloc(stack, stack_cap * sizeof(StackItem));
                    if (!resized) break;
                    stack = resized;
                }
                stack[stack_count++] = (StackItem){str_dup(prod->rhs[idx]), children[idx]};
            }
            free(children);
        }

        free(top);
    }

    res->error = str_dup("Stack emptied unexpectedly");

cleanup:
    for (size_t i = 0; i < stack_count; i++) {
        free(stack[i].symbol);
    }
    free(stack);
    for (size_t i = 0; i < total_tokens; i++) {
        free(tokens[i]);
    }
    free(tokens);
    return res;
}

void parse_result_free(ParseResult *res) {
    if (!res) return;
    free(res->error);
    free(res->productions);
    for (size_t i = 0; i < res->deriv_count; i++) {
        free(res->derivation[i]);
    }
    free(res->derivation);
    tree_free(res->root);

    for (size_t i = 0; i < res->step_count; i++) {
        for (size_t j = 0; j < res->steps[i].stack_count; j++) {
            free(res->steps[i].stack_symbols[j]);
        }
        free(res->steps[i].stack_symbols);
        for (size_t j = 0; j < res->steps[i].input_count; j++) {
            free(res->steps[i].remaining_input[j]);
        }
        free(res->steps[i].remaining_input);
        free(res->steps[i].action);
    }
    free(res->steps);
    free(res);
}

char **pif_to_tokens(const PIFEntry *pif, size_t pif_count) {
    char **tokens = malloc(pif_count * sizeof(char *));
    if (!tokens) return NULL;
    for (size_t i = 0; i < pif_count; i++) {
        tokens[i] = str_dup(pif[i].token);
    }
    return tokens;
}

void print_productions(const Production * const *productions, size_t count) {
    printf("\nProductions string:\n");
    for (size_t i = 0; i < count; i++) {
        printf("%s ->", productions[i]->lhs);
        for (size_t j = 0; j < productions[i]->rhs_count; j++) {
            printf(" %s", productions[i]->rhs[j]);
        }
        printf("\n");
    }
}

void print_derivation(char * const *derivation, size_t count) {
    printf("\nDerivation string:\n");
    for (size_t i = 0; i < count; i++) {
        printf("%s\n", derivation[i]);
    }
}

void print_parsing_table(const LL1Parser *parser) {
    printf("\nLL(1) parsing table:\n");

    /* Sort nonterminals and terminals alphabetically to match sorted(parser.table.items()) */
    size_t n_nt = parser->grammar->nonterminals.count;
    size_t n_term = parser->table_terminals.count;

    const char **sorted_nts = malloc(n_nt * sizeof(const char *));
    const char **sorted_terms = malloc(n_term * sizeof(const char *));
    for (size_t i = 0; i < n_nt; i++) sorted_nts[i] = parser->grammar->nonterminals.items[i];
    for (size_t i = 0; i < n_term; i++) sorted_terms[i] = parser->table_terminals.items[i];

    qsort(sorted_nts, n_nt, sizeof(const char *), cmp_str_ptr);
    qsort(sorted_terms, n_term, sizeof(const char *), cmp_str_ptr);

    for (size_t i = 0; i < n_nt; i++) {
        for (size_t j = 0; j < n_term; j++) {
            const Production *prod = ll1_parser_lookup(parser, sorted_nts[i], sorted_terms[j]);
            if (prod) {
                printf("M[%s, %s] = %s ->", sorted_nts[i], sorted_terms[j], prod->lhs);
                for (size_t k = 0; k < prod->rhs_count; k++) {
                    printf(" %s", prod->rhs[k]);
                }
                printf("\n");
            }
        }
    }

    free(sorted_nts);
    free(sorted_terms);
}

ParseResult *run_parser(const PIFEntry *pif, size_t pif_count) {
    Grammar *grammar = grammar_load("grammar.txt");
    if (!grammar) return NULL;

    grammar_compute_first(grammar);
    grammar_compute_follow(grammar);

    printf("\n=== GRAMMAR ANALYSIS ===\n");
    grammar_print_first_follow(grammar);

    LL1Parser *parser = ll1_parser_create(grammar);
    ll1_parser_build_table(parser);

    if (parser->conflict_count > 0) {
        printf("\nGrammar is NOT LL(1). Conflicts:\n");
        for (size_t i = 0; i < parser->conflict_count; i++) {
            ParseConflict *c = &parser->conflicts[i];
            printf("((%s, %s), %s -> ..., %s -> ...)\n",
                   c->nonterminal, c->terminal, c->existing->lhs, c->incoming->lhs);
        }
        ll1_parser_free(parser);
        grammar_free(grammar);
        return NULL;
    }

    printf("\nGrammar is LL(1).\n");
    print_parsing_table(parser);

    char **tokens = pif_to_tokens(pif, pif_count);
    ParseResult *result = ll1_parse(parser, (const char * const *)tokens, pif_count);

    for (size_t i = 0; i < pif_count; i++) free(tokens[i]);
    free(tokens);

    printf("\nAccepted: %s\n", result->accepted ? "True" : "False");
    if (!result->accepted && result->error) {
        printf("Error: %s\n", result->error);
    }

    print_productions(result->productions, result->prod_count);
    print_derivation(result->derivation, result->deriv_count);

    printf("\nParsing tree:\n");
    print_tree(result->root, 0);

    save_tree_table(result->root, "parse_tree.txt");

    ll1_parser_free(parser);
    grammar_free(grammar);
    return result; /* Caller frees via parse_result_free(result) */
}

int main(void) {
    FILE *file = fopen("pif.txt", "r");
    if (!file) {
        fprintf(stderr, "Failed to open pif.txt\n");
        return 1;
    }

    PIFEntry *pif = NULL;
    size_t pif_count = 0;
    size_t pif_capacity = 0;
    char line[1024];

    while (fgets(line, sizeof(line), file)) {
        char token[512];
        int position = 0;

        char *open = strchr(line, '\'');
        if (!open) continue;
        char *close = strchr(open + 1, '\'');
        if (!close) continue;

        size_t token_len = (size_t)(close - open - 1);
        if (token_len >= sizeof(token)) token_len = sizeof(token) - 1;
        memcpy(token, open + 1, token_len);
        token[token_len] = '\0';

        char *comma = strchr(close + 1, ',');
        if (comma) sscanf(comma + 1, "%d", &position);

        if (pif_count == pif_capacity) {
            size_t new_capacity = pif_capacity == 0 ? 16 : pif_capacity * 2;
            PIFEntry *resized = realloc(pif, new_capacity * sizeof(PIFEntry));
            if (!resized) {
                fclose(file);
                for (size_t i = 0; i < pif_count; i++) free(pif[i].token);
                free(pif);
                return 1;
            }
            pif = resized;
            pif_capacity = new_capacity;
        }

        pif[pif_count].token = str_dup(token);
        pif[pif_count].position = position;
        pif_count++;
    }
    fclose(file);

    if (pif_count == 0) {
        fprintf(stderr, "pif.txt contains no PIF entries\n");
        free(pif);
        return 1;
    }

    ParseResult *result = run_parser(pif, pif_count);

    for (size_t i = 0; i < pif_count; i++) free(pif[i].token);
    free(pif);

    if (!result) return 1;

    int status = result->accepted ? 0 : 1;
    parse_result_free(result);
    return status;
}