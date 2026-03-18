#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

typedef enum {
    NO_PROPOSICAO,
    NO_NEGACAO,
    NO_CONJUNCAO,
    NO_DISJUNCAO,
    NO_IMPLICACAO
} TipoNo;

typedef struct NO {
    TipoNo tipo;
    char proposicao;
    struct NO* esquerda;
    struct NO* direita;
} No;

No* criar_no_proposicao(char p);
No* criar_no_negacao(No* filho);
No* criar_no_binario(TipoNo tipo, No* esquerda, No* direita);
void imprimir_formula(No* raiz);
void imprimir_estrutura_arvore(No* raiz, int nivel);
void liberar_arvore(No* raiz);
No* gerar_arvore(const char* formula);
