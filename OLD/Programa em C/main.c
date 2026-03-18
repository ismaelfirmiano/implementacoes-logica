#include <stdio.h>
#include <string.h>
#include <ctype.h>
#include <stdbool.h>

#include "tree.h"
#include "parser.h"
#include "evaluator.h"

void find_propositions(const char* formula, bool present_props[26]) {
    for (int i = 0; formula[i] != '\0'; i++) {
        if (isalpha(formula[i])) {
            present_props[toupper(formula[i]) - 'A'] = true;
        }
    }
}

void get_valuations(bool present_props[26], bool truth_values[26]) {
    printf("\n--- Atribuição de Valores de Verdade ---\n");
    for (int i = 0; i < 26; i++) {
        if (present_props[i]) {
            char prop_char = 'A' + i;
            char input;
            while (true) {
                printf("O valor de '%c' é (V)erdadeiro ou (F)also? ", prop_char);
                scanf(" %c", &input);
                input = toupper(input);
                if (input == 'V') {
                    truth_values[i] = true;
                    break;
                } else if (input == 'F') {
                    truth_values[i] = false;
                    break;
                } else {
                    printf("Entrada inválida. Por favor, digite 'V' ou 'F'.\n");
                }
            }
        }
    }
}

int main() {
    char formula[256];
    bool present_props[26] = {false};
    bool truth_values[26] = {false};

    printf("Calculadora de Lógica Proposicional em C\n");
    printf("Use: ^ (E), v (OU), ~ (NÃO), -> (IMPLICA)\n");
    printf("Exemplo: ((A ^ ~D) -> (~C v B))\n\n");
    printf("Digite a fórmula lógica: ");

    if (fgets(formula, sizeof(formula), stdin) == NULL) return 1;
    formula[strcspn(formula, "\n")] = 0;

    Node* root = build_tree(formula, 0, strlen(formula) - 1);
    if (root == NULL) {
        fprintf(stderr, "Não foi possível analisar a fórmula.\n");
        return 1;
    }

    find_propositions(formula, present_props);
    get_valuations(present_props, truth_values);
    
    bool final_result = evaluate_tree(root, truth_values);

    printf("\n--- Resultado ---\n");
    printf("Fórmula: %s\n", formula);
    printf("Valores:\n");
    for (int i = 0; i < 26; i++) {
        if (present_props[i]) {
            printf("  v(%c) = %s\n", 'A' + i, truth_values[i] ? "V" : "F");
        }
    }
    printf("\nO valor de verdade da fórmula é: %s\n", final_result ? "Verdadeiro" : "Falso");

    free_tree(root);
    return 0;
}