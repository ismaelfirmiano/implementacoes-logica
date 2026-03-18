#include "parser.h"
#include <string.h>
#include <ctype.h>
#include <stdio.h>

// Função auxiliar estática (visível apenas neste arquivo)
static int find_main_operator(const char* formula, int start, int end, const char* op) {
    int paren_level = 0;
    int op_len = strlen(op);

    for (int i = end; i >= start; i--) {
        if (formula[i] == ')') paren_level++;
        else if (formula[i] == '(') paren_level--;
        else if (paren_level == 0 && strncmp(&formula[i], op, op_len) == 0) {
            return i;
        }
    }
    return -1;
}

Node* build_tree(const char* formula, int start, int end) {
    while (start <= end && isspace(formula[start])) start++;
    while (end >= start && isspace(formula[end])) end--;

    if (start > end) return NULL;

    if (formula[start] == '(' && formula[end] == ')') {
        int paren_level = 0;
        bool balanced = true;
        for (int i = start + 1; i < end; i++) {
            if (formula[i] == '(') paren_level++;
            else if (formula[i] == ')') paren_level--;
            if (paren_level < 0) {
                balanced = false;
                break;
            }
        }
        if (balanced && paren_level == 0) {
            return build_tree(formula, start + 1, end - 1);
        }
    }

    int op_pos;
    if ((op_pos = find_main_operator(formula, start, end, "->")) != -1) {
        return create_node(NODE_IMPLIES, build_tree(formula, start, op_pos - 1), build_tree(formula, op_pos + 2, end));
    }
    if ((op_pos = find_main_operator(formula, start, end, "v")) != -1) {
        return create_node(NODE_OR, build_tree(formula, start, op_pos - 1), build_tree(formula, op_pos + 1, end));
    }
    if ((op_pos = find_main_operator(formula, start, end, "^")) != -1) {
        return create_node(NODE_AND, build_tree(formula, start, op_pos - 1), build_tree(formula, op_pos + 1, end));
    }
    if (formula[start] == '~') {
        return create_node(NODE_NOT, build_tree(formula, start + 1, end), NULL);
    }
    if (start == end && isalpha(formula[start])) {
        return create_prop_node(toupper(formula[start]));
    }

    fprintf(stderr, "Erro de sintaxe na fórmula perto de '%.*s'\n", end - start + 1, &formula[start]);
    return NULL;
}