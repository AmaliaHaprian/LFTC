#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char *lhs;
    char **rhs;
    size_t rhs_count;
} Production;

typedef struct {
    char **items;
    size_t count;
    size_t capacity;
} StringSet;

typedef struct {
    Production *productions;
    size_t prod_count;
    size_t prod_capacity;

    StringSet nonterminals;
    StringSet terminals;
    char *start_symbol;

    StringSet *first;
    StringSet *follow;
} Grammar;

/* --- String & Set Helpers --- */

static char *str_dup(const char *s) {
    if (!s) return NULL;
    size_t len = strlen(s) + 1;
    char *copy = malloc(len);
    if (copy) {
        memcpy(copy, s, len);
    }
    return copy;
}

static char *trim_whitespace(char *str) {
    while (isspace((unsigned char)*str)) str++;
    if (*str == '\0') return str;

    char *end = str + strlen(str) - 1;
    while (end > str && isspace((unsigned char)*end)) end--;
    end[1] = '\0';
    return str;
}

/* Equivalent to Python's clean_symbol(symbol) - returns a newly allocated string */
char *clean_symbol(const char *symbol) {
    if (!symbol) return NULL;

    char *buf = str_dup(symbol);
    if (!buf) return NULL;

    char *trimmed = trim_whitespace(buf);
    size_t len = strlen(trimmed);

    if (len >= 2 && trimmed[0] == '<' && trimmed[len - 1] == '>') {
        trimmed[len - 1] = '\0';
        trimmed = trim_whitespace(trimmed + 1);
    }

    char *result = str_dup(trimmed);
    free(buf);
    return result;
}

static void string_set_init(StringSet *set) {
    set->items = NULL;
    set->count = 0;
    set->capacity = 0;
}

static bool string_set_contains(const StringSet *set, const char *str) {
    for (size_t i = 0; i < set->count; i++) {
        if (strcmp(set->items[i], str) == 0) {
            return true;
        }
    }
    return false;
}

static bool string_set_add(StringSet *set, const char *str) {
    if (string_set_contains(set, str)) {
        return true;
    }

    if (set->count == set->capacity) {
        size_t new_cap = set->capacity == 0 ? 8 : set->capacity * 2;
        char **resized = realloc(set->items, new_cap * sizeof(char *));
        if (!resized) return false;
        set->items = resized;
        set->capacity = new_cap;
    }

    char *copy = str_dup(str);
    if (!copy) return false;

    set->items[set->count++] = copy;
    return true;
}

static void string_set_free(StringSet *set) {
    for (size_t i = 0; i < set->count; i++) {
        free(set->items[i]);
    }
    free(set->items);
    set->items = NULL;
    set->count = 0;
    set->capacity = 0;
}
static int string_set_index_of(const StringSet *set, const char *str) {
    if (!str) return -1;
    for (size_t i = 0; i < set->count; i++) {
        if (strcmp(set->items[i], str) == 0) {
            return (int)i;
        }
    }
    return -1;
}

/* Adds all elements from `src` into `dest`, optionally skipping `exclude` (pass NULL to include all).
 * Returns true if `dest` grew in size. */
static bool string_set_union_except(StringSet *dest, const StringSet *src, const char *exclude) {
    size_t old_count = dest->count;
    for (size_t i = 0; i < src->count; i++) {
        if (exclude && strcmp(src->items[i], exclude) == 0) {
            continue;
        }
        string_set_add(dest, src->items[i]);
    }
    return dest->count > old_count;
}

/* --- Grammar Management --- */

static bool grammar_add_production(Grammar *g, const char *lhs, char **rhs, size_t rhs_count) {
    if (g->prod_count == g->prod_capacity) {
        size_t new_cap = g->prod_capacity == 0 ? 16 : g->prod_capacity * 2;
        Production *resized = realloc(g->productions, new_cap * sizeof(Production));
        if (!resized) return false;
        g->productions = resized;
        g->prod_capacity = new_cap;
    }

    Production *p = &g->productions[g->prod_count++];
    p->lhs = str_dup(lhs);
    p->rhs = rhs;
    p->rhs_count = rhs_count;
    return p->lhs != NULL;
}

/* Parses a single alternative branch (e.g., "<StmtList> ;") into an array of cleaned symbols */
static char **parse_alternative(const char *alt_str, size_t *out_count) {
    char *copy = str_dup(alt_str);
    if (!copy) return NULL;

    size_t capacity = 4;
    size_t count = 0;
    char **symbols = malloc(capacity * sizeof(char *));
    if (!symbols) {
        free(copy);
        return NULL;
    }

    char *tok = strtok(copy, " \t\r\n");
    while (tok) {
        if (count == capacity) {
            capacity *= 2;
            char **resized = realloc(symbols, capacity * sizeof(char *));
            if (!resized) {
                for (size_t i = 0; i < count; i++) free(symbols[i]);
                free(symbols);
                free(copy);
                return NULL;
            }
            symbols = resized;
        }
        symbols[count++] = clean_symbol(tok);
        tok = strtok(NULL, " \t\r\n");
    }

    free(copy);

    /* If empty alternative, default to ["epsilon"] */
    if (count == 0) {
        symbols[0] = str_dup("epsilon");
        count = 1;
    }

    *out_count = count;
    return symbols;
}

Grammar *grammar_load(const char *filename) {
    FILE *file = fopen(filename, "r");
    if (!file) return NULL;

    Grammar *g = calloc(1, sizeof(Grammar));
    if (!g) {
        fclose(file);
        return NULL;
    }

    string_set_init(&g->nonterminals);
    string_set_init(&g->terminals);

    char line[4096];
    while (fgets(line, sizeof(line), file)) {
        char *trimmed = trim_whitespace(line);

        if (trimmed[0] == '\0' || trimmed[0] == '#') {
            continue;
        }

        char *sep = strstr(trimmed, "::=");
        if (!sep) {
            continue; /* Skip malformed lines without ::= */
        }

        *sep = '\0';
        char *raw_lhs = trimmed;
        char *raw_rhs = sep + 3;

        char *lhs = clean_symbol(raw_lhs);
        if (!lhs) continue;

        string_set_add(&g->nonterminals, lhs);

        /* Split rhs by '|' without using nested strtok */
        char *alt_start = raw_rhs;
        while (alt_start) {
            char *pipe = strchr(alt_start, '|');
            if (pipe) {
                *pipe = '\0';
            }

            size_t rhs_count = 0;
            char **rhs_symbols = parse_alternative(alt_start, &rhs_count);
            if (rhs_symbols) {
                grammar_add_production(g, lhs, rhs_symbols, rhs_count);
            }

            alt_start = pipe ? (pipe + 1) : NULL;
        }

        free(lhs);
    }

    fclose(file);

    if (g->prod_count > 0) {
        g->start_symbol = str_dup(g->productions[0].lhs);
    }

    /* Find terminals: RHS symbols that are not "epsilon" and not in nonterminals */
    for (size_t i = 0; i < g->prod_count; i++) {
        Production *p = &g->productions[i];
        for (size_t j = 0; j < p->rhs_count; j++) {
            const char *sym = p->rhs[j];
            if (strcmp(sym, "epsilon") != 0 && !string_set_contains(&g->nonterminals, sym)) {
                string_set_add(&g->terminals, sym);
            }
        }
    }

    return g;
}

void grammar_free(Grammar *g) {
    if (!g) return;

    for (size_t i = 0; i < g->prod_count; i++) {
        free(g->productions[i].lhs);
        for (size_t j = 0; j < g->productions[i].rhs_count; j++) {
            free(g->productions[i].rhs[j]);
        }
        free(g->productions[i].rhs);
    }
    free(g->productions);
    if (g->first) {
        for (size_t i = 0; i < g->nonterminals.count; i++) {
            string_set_free(&g->first[i]);
        }
        free(g->first);
    }
    if (g->follow) {
        for (size_t i = 0; i < g->nonterminals.count; i++) {
            string_set_free(&g->follow[i]);
        }
        free(g->follow);
    }
    string_set_free(&g->nonterminals);
    string_set_free(&g->terminals);
    free(g->start_symbol);
    free(g);
}

StringSet grammar_compute_first_of_sequence(const Grammar *g, char * const *sequence, size_t len) {
    StringSet result;
    string_set_init(&result);

    if (!sequence || len == 0 || (len == 1 && strcmp(sequence[0], "epsilon") == 0)) {
        string_set_add(&result, "epsilon");
        return result;
    }

    bool all_nullable = true;

    for (size_t i = 0; i < len; i++) {
        const char *symbol = sequence[i];

        if (strcmp(symbol, "epsilon") == 0) {
            string_set_add(&result, "epsilon");
            all_nullable = false;
            break;
        }

        if (string_set_contains(&g->terminals, symbol)) {
            string_set_add(&result, symbol);
            all_nullable = false;
            break;
        }

        /* Nonterminal */
        int nt_idx = string_set_index_of(&g->nonterminals, symbol);
        if (nt_idx >= 0 && g->first) {
            string_set_union_except(&result, &g->first[nt_idx], "epsilon");

            if (!string_set_contains(&g->first[nt_idx], "epsilon")) {
                all_nullable = false;
                break;
            }
        } else {
            all_nullable = false;
            break;
        }
    }

    /* Equivalent to Python's `for ... else: result.add("epsilon")` */
    if (all_nullable) {
        string_set_add(&result, "epsilon");
    }

    return result;
}

void grammar_compute_first(Grammar *g) {
    if (!g || g->nonterminals.count == 0) return;

    /* Clean up existing FIRST sets if recomputing */
    if (g->first) {
        for (size_t i = 0; i < g->nonterminals.count; i++) {
            string_set_free(&g->first[i]);
        }
        free(g->first);
    }

    g->first = calloc(g->nonterminals.count, sizeof(StringSet));
    if (!g->first) return;

    bool changed = true;
    while (changed) {
        changed = false;

        for (size_t i = 0; i < g->prod_count; i++) {
            const Production *p = &g->productions[i];
            int lhs_idx = string_set_index_of(&g->nonterminals, p->lhs);
            if (lhs_idx < 0) continue;

            StringSet seq_first = grammar_compute_first_of_sequence(g, p->rhs, p->rhs_count);

            if (string_set_union_except(&g->first[lhs_idx], &seq_first, NULL)) {
                changed = true;
            }

            string_set_free(&seq_first);
        }
    }
}

void grammar_compute_follow(Grammar *g) {
    if (!g || g->nonterminals.count == 0) return;

    if (!g->first) {
        grammar_compute_first(g);
    }

    if (g->follow) {
        for (size_t i = 0; i < g->nonterminals.count; i++) {
            string_set_free(&g->follow[i]);
        }
        free(g->follow);
    }

    g->follow = calloc(g->nonterminals.count, sizeof(StringSet));
    if (!g->follow) return;

    int start_idx = string_set_index_of(&g->nonterminals, g->start_symbol);
    if (start_idx >= 0) {
        string_set_add(&g->follow[start_idx], "$");
    }

    bool changed = true;
    while (changed) {
        changed = false;

        for (size_t p_idx = 0; p_idx < g->prod_count; p_idx++) {
            const Production *p = &g->productions[p_idx];
            int lhs_idx = string_set_index_of(&g->nonterminals, p->lhs);
            if (lhs_idx < 0) continue;

            for (size_t i = 0; i < p->rhs_count; i++) {
                const char *symbol = p->rhs[i];
                int sym_idx = string_set_index_of(&g->nonterminals, symbol);

                /* Skip terminals and "epsilon" */
                if (sym_idx < 0) {
                    continue;
                }

                /* Slice beta = rhs[i + 1 :] using pointer arithmetic */
                char * const *beta = (i + 1 < p->rhs_count) ? &p->rhs[i + 1] : NULL;
                size_t beta_len = (i + 1 < p->rhs_count) ? (p->rhs_count - (i + 1)) : 0;

                StringSet first_beta = grammar_compute_first_of_sequence(g, beta, beta_len);

                /* FIRST(beta) - {"epsilon"} goes to FOLLOW(symbol) */
                if (string_set_union_except(&g->follow[sym_idx], &first_beta, "epsilon")) {
                    changed = true;
                }

                /* If beta is empty or nullable, FOLLOW(lhs) goes to FOLLOW(symbol) */
                if (beta_len == 0 || string_set_contains(&first_beta, "epsilon")) {
                    if (string_set_union_except(&g->follow[sym_idx], &g->follow[lhs_idx], NULL)) {
                        changed = true;
                    }
                }

                string_set_free(&first_beta);
            }
        }
    }
}

static int cmp_str_ptr(const void *a, const void *b) {
    const char *sa = *(const char * const *)a;
    const char *sb = *(const char * const *)b;
    return strcmp(sa, sb);
}

void grammar_print_first_follow(const Grammar *g) {
    if (!g || !g->first || !g->follow) return;

    /* Create a temporary sorted list of nonterminal names to match Python's sorted() */
    size_t n = g->nonterminals.count;
    const char **sorted_nts = malloc(n * sizeof(const char *));
    if (!sorted_nts) return;

    for (size_t i = 0; i < n; i++) {
        sorted_nts[i] = g->nonterminals.items[i];
    }
    qsort(sorted_nts, n, sizeof(const char *), cmp_str_ptr);

    printf("\nFIRST sets:\n");
    for (size_t i = 0; i < n; i++) {
        int idx = string_set_index_of(&g->nonterminals, sorted_nts[i]);
        printf("FIRST(%s) = {", sorted_nts[i]);
        for (size_t j = 0; j < g->first[idx].count; j++) {
            printf("%s%s", g->first[idx].items[j], (j + 1 < g->first[idx].count) ? ", " : "");
        }
        printf("}\n");
    }

    printf("\nFOLLOW sets:\n");
    for (size_t i = 0; i < n; i++) {
        int idx = string_set_index_of(&g->nonterminals, sorted_nts[i]);
        printf("FOLLOW(%s) = {", sorted_nts[i]);
        for (size_t j = 0; j < g->follow[idx].count; j++) {
            printf("%s%s", g->follow[idx].items[j], (j + 1 < g->follow[idx].count) ? ", " : "");
        }
        printf("}\n");
    }

    free(sorted_nts);
}