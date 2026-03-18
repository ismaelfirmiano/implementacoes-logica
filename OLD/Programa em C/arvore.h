#ifndef TREE_H
#define TREE_H

#include <stdbool.h>

// Enum para identificar o tipo de nó na árvore
typedef enum {
    NODE_PROPOSITION,
    NODE_NOT,
    NODE_AND,
    NODE_OR,
    NODE_IMPLIES
} NodeType;

// Estrutura do nó da árvore
typedef struct Node {
    NodeType type;
    union {
        char proposition; // Se for uma proposição (ex: 'A')
    } value;
    struct Node *left;
    struct Node *right;
} Node;

// --- Protótipos de Funções Públicas ---
Node* create_node(NodeType type, Node* left, Node* right);
Node* create_prop_node(char prop);
void free_tree(Node* node);

#endif // TREE_H