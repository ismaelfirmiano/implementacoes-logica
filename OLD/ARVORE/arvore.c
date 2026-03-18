#include "arvore.h"

No* criar_no_proposicao(char p) {
    No* novoNo = (No*)malloc(sizeof(No));
    if (novoNo == NULL) exit(1);
    
    novoNo->tipo = NO_PROPOSICAO;
    novoNo->proposicao = p;
    novoNo->esquerda = NULL;
    novoNo->direita = NULL;
    return novoNo;
}

No* criar_no_negacao(No* filho) {
    No* novoNo = (No*)malloc(sizeof(No));
    if (novoNo == NULL) exit(1);
    
    novoNo->tipo = NO_NEGACAO;
    novoNo->proposicao = '~';
    novoNo->esquerda = filho;
    novoNo->direita = NULL;
    return novoNo;
}

No* criar_no_binario(TipoNo tipo, No* esquerda, No* direita) {
    No* novoNo = (No*)malloc(sizeof(No));
    if (novoNo == NULL) exit(1);
    
    novoNo->tipo = tipo;
    novoNo->esquerda = esquerda;
    novoNo->direita = direita;

    switch (tipo) {
        case NO_CONJUNCAO:
            novoNo->proposicao = '^';
            break;
        case NO_DISJUNCAO:
            novoNo->proposicao = 'v';
            break;
        case NO_IMPLICACAO:
            novoNo->proposicao = '>';
            break;
        default:
            novoNo->proposicao = '?';
            break;
    }
    return novoNo;
}

No* analisar_expressao(const char* formula, int inicio, int fim) {
    if (formula[inicio] == '(' && formula[fim] == ')') {
        int nivel_parenteses = 0;
        int par_correspondente = 1;
        for (int i = inicio + 1; i < fim; ++i) {
            if (formula[i] == '(') nivel_parenteses++;
            else if (formula[i] == ')') nivel_parenteses--;
            if (nivel_parenteses < 0) {
                par_correspondente = 0;
                break;
            }
        }
        
        if (par_correspondente && nivel_parenteses == 0) {
            return analisar_expressao(formula, inicio + 1, fim - 1);
        }
    }

    
    if (inicio == fim && isupper(formula[inicio])) {
        return criar_no_proposicao(formula[inicio]);
    }

    
    if (formula[inicio] == '~') {
        No* filho = analisar_expressao(formula, inicio + 1, fim);
        return criar_no_negacao(filho);
    }
    
    int nivel_parenteses = 0;
    for (int i = fim; i >= inicio; --i) {
        if (formula[i] == ')') nivel_parenteses++;
        else if (formula[i] == '(') nivel_parenteses--;
        
        
        if (nivel_parenteses == 0) {
            char op = formula[i];
            if (op == '>' || op == '^' || op == 'v') {
                No* esq = analisar_expressao(formula, inicio, i - 1);
                No* dir = analisar_expressao(formula, i + 1, fim);
                
                if (op == '>') return criar_no_binario(NO_IMPLICACAO, esq, dir);
                if (op == '^') return criar_no_binario(NO_CONJUNCAO, esq, dir);
                if (op == 'v') return criar_no_binario(NO_DISJUNCAO, esq, dir);
            }
        }
    }
    
    return NULL; 
}

No* gerar_arvore(const char* formula) {
    if (formula == NULL || strlen(formula) == 0) {
        return NULL;
    }
    return analisar_expressao(formula, 0, strlen(formula) - 1);
}

void imprimir_formula(No* raiz) {
    if (raiz == NULL) return;

    switch (raiz->tipo) {
        case NO_PROPOSICAO:
            printf("%c", raiz->proposicao);
            break;

        case NO_NEGACAO:
            printf("%c", raiz->proposicao);
            imprimir_formula(raiz->esquerda);
            break;

        case NO_CONJUNCAO:
        case NO_DISJUNCAO:
        case NO_IMPLICACAO:
            printf("(");
            imprimir_formula(raiz->esquerda);
            printf("%c", raiz->proposicao);
            imprimir_formula(raiz->direita);
            printf(")");
            break;
    }
}

void imprimir_estrutura_arvore(No* raiz, int nivel) {
    if (raiz == NULL) return;

    imprimir_estrutura_arvore(raiz->esquerda, nivel + 1);
    for (int i = 0; i < nivel; i++) {
        printf("   ");
    }
    printf("%c\n", raiz->proposicao);
    imprimir_estrutura_arvore(raiz->direita, nivel + 1);
}

void liberar_arvore(No* raiz) {
    if (raiz == NULL) return;
    liberar_arvore(raiz->esquerda);
    liberar_arvore(raiz->direita);
    free(raiz);
}
