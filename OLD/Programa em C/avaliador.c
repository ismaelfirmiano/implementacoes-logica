#include "evaluator.h"
#include <stdio.h>
#include <stdlib.h>

bool evaluate_tree(Node* node, bool truth_values[26]) {
    if (!node) {
        fprintf(stderr, "Erro: tentando avaliar um nó nulo.\n");
        exit(1);
    }

    switch (node->type) {
        case NODE_PROPOSITION:
            return truth_values[node->value.proposition - 'A'];
        case NODE_NOT:
            return !evaluate_tree(node->left, truth_values);
        case NODE_AND:
            return evaluate_tree(node->left, truth_values) && evaluate_tree(node->right, truth_values);
        case NODE_OR:
            return evaluate_tree(node->left, truth_values) || evaluate_tree(node->right, truth_values);
        case NODE_IMPLIES:
            return !evaluate_tree(node->left, truth_values) || evaluate_tree(node->right, truth_values);
        default:
            return false;
    }
}