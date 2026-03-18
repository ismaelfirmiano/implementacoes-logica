#include "tree.h"
#include <stdlib.h>
#include <stdio.h>

Node* create_node(NodeType type, Node* left, Node* right) {
    Node* new_node = (Node*)malloc(sizeof(Node));
    if (!new_node) {
        perror("Falha ao alocar memória para o nó");
        exit(1);
    }
    new_node->type = type;
    new_node->left = left;
    new_node->right = right;
    return new_node;
}

Node* create_prop_node(char prop) {
    Node* new_node = create_node(NODE_PROPOSITION, NULL, NULL);
    new_node->value.proposition = prop;
    return new_node;
}

void free_tree(Node* node) {
    if (node == NULL) {
        return;
    }
    free_tree(node->left);
    free_tree(node->right);
    free(node);
}