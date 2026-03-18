#ifndef EVALUATOR_H
#define EVALUATOR_H

#include "tree.h"
#include <stdbool.h>

// --- Protótipo da Função Pública ---
bool evaluate_tree(Node* node, bool truth_values[26]);

#endif // EVALUATOR_H