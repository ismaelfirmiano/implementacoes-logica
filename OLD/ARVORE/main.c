#include <stdio.h>
#include "arvore.h"


/*
    PROPOSICAO: A,B,C,...,Z
    NEGACAO:    ~
    CONJUNCAO:  ^
    DISJUNCAO:  v
    IMPLICACAO: >
*/

int main() {
    No * raiz = NULL;

    char formula[20];
    printf("Digite a fórmula: ");
    scanf("%s", formula);

    raiz = gerar_arvore(formula);

    imprimir_estrutura_arvore(raiz, 0);
    printf("\n");

    liberar_arvore(raiz);

    return 0;
}