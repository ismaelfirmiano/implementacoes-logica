import copy
import sys

# Aumenta o limite para loops profundos
sys.setrecursionlimit(3000)

def localizar(formula, op):
    """Localiza o índice do operador 'op' na camada 0 de parênteses."""
    camada = 0
    i = 0
    while i < len(formula):
        if formula[i] == '(': camada += 1
        if formula[i] == ')': camada -= 1
        
        # Só retorna se estiver na camada superficial e for o char procurado
        if camada == 0 and formula[i] in op:
            return i
        i += 1
    return -1

def remover_parenteses(formula):
    """Remove parênteses externos redundantes. Ex: ((A v B)) -> (A v B)."""
    if not (formula.startswith('(') and formula.endswith(')')):
        return formula
    
    # Verifica se o primeiro '(' só fecha no último ')'
    camada = 0
    for i in range(len(formula) - 1): # Vai até o penúltimo caractere
        if formula[i] == '(': camada += 1
        if formula[i] == ')': camada -= 1
        if camada == 0:
            # Se a camada zerou antes do final, é do tipo (A)^(B)
            # Não podemos remover os externos.
            return formula
            
    # Se chegou aqui, o primeiro parêntese engloba a string inteira
    return formula[1:-1]

def resolve(E, F, R):
    # PEGA AS FORMULAS DO ESTADO ATUAL
    formulasEstadoAtual = F[E]

    # --- 1. PROPAGAÇÃO DE CAIXAS ---
    # Se existe [a]phi e relação (E, a, Destino), propaga phi
    mudanca = True
    while mudanca:
        mudanca = False
        for formula in formulasEstadoAtual:
            if formula.startswith('['):
                x = localizar(formula, ']')
                if x != -1:
                    rotulo_prog = formula[1:x]
                    sub_formula = formula[x+1:]
                    
                    for origem, rotulo, destino in R:
                        if origem == E and rotulo == rotulo_prog:
                            if sub_formula not in F[destino]:
                                F[destino].append(sub_formula)
                                # Se propagou, o destino precisa ser reavaliado (recursão cuidará)

    # --- 2. VERIFICA CONTRADIÇÃO (FECHAMENTO) ---
    for formula in formulasEstadoAtual:
        # Verifica P e ~P
        if f'~{formula}' in formulasEstadoAtual:
            return False 
        # Verifica ~P e P (caso a formula da iteração comece com ~)
        if formula.startswith('~') and formula[1:] in formulasEstadoAtual:
            return False

    # --- 3. SELEÇÃO DA PRÓXIMA FÓRMULA COMPLEXA ---
    formulaAtual = None
    indice = -1
    
    for k, f in enumerate(formulasEstadoAtual):
        # Ignora literais simples (P, ~P, q)
        # Critério: tam > 2 ou (tam=2 e não é literal negado simples)
        eh_literal_negado = (len(f) == 2 and f.startswith('~')) # ex: ~P
        if len(f) > 2 or (len(f) == 2 and not eh_literal_negado):
            # Não expande [a]phi aqui (elas são passivas)
            if not f.startswith('['): 
                formulaAtual = f
                indice = k
                break
    
    # SE NÃO TEM FÓRMULA COMPLEXA NESTE MUNDO, TENTA OUTROS
    if formulaAtual is None:
        for proximoEstado in F:
            if proximoEstado == E: continue
            
            # Verifica se o outro estado tem pendências
            temComplexa = False
            for f in F[proximoEstado]:
                 eh_lit_neg = (len(f) == 2 and f.startswith('~'))
                 if (len(f) > 2 or (len(f) == 2 and not eh_lit_neg)) and not f.startswith('['):
                    temComplexa = True
                    break
            
            if temComplexa:
                return resolve(proximoEstado, F, R)
        
        # SE NINGUÉM TEM PENDÊNCIAS E NÃO FECHOU: CONTRA-EXEMPLO ENCONTRADO
        print("\n=== RAMO ABERTO (CONTRA-EXEMPLO) ===")
        print("Mundo | Fórmulas")
        for k, v in F.items():
            # Filtra para mostrar apenas os literais finais para facilitar leitura
            literais = [l for l in v if len(l) <= 2] 
            print(f"  {k}   | {literais}")
        print(f"Relações: {R}")
        return True

    # REMOVE A FÓRMULA ATUAL DA LISTA (será substituída pela expansão)
    ramo = formulasEstadoAtual[:indice] + formulasEstadoAtual[indice+1:]
    copiaF = copy.deepcopy(F)
    copiaF[E] = ramo

    # --- 4. REGRAS DE EXPANSÃO ---

    # A) Diamante <pi>
    if formulaAtual.startswith('<'):
        x = localizar(formulaAtual, '>')
        programa = formulaAtual[1:x]
        restante = formulaAtual[x+1:]
        
        # Sequencial: <a;b>phi -> <a><b>phi
        ponto_virgula = localizar(programa, ';')
        if ponto_virgula != -1:
            pi1 = programa[:ponto_virgula]
            pi2 = programa[ponto_virgula+1:]
            nova = f"<{pi1}><{pi2}>{restante}"
            copiaF[E].append(nova)
            return resolve(E, copiaF, R)

        # While: <P*(a)>Q -> (~P ^ Q) v (P ^ <a><Loop>Q)
        asterisco = localizar(programa, '*')
        if asterisco != -1:
            teste = programa[:asterisco]
            corpo = programa[asterisco+1:]
            if corpo.startswith('(') and corpo.endswith(')'): corpo = corpo[1:-1]
            
            # Stop condition: (~B ^ Resto)
            f_stop = f"(~{teste}^{restante})"
            # Loop condition: (B ^ <corpo><orig>Resto)
            f_loop = f"({teste}^<{corpo}>{formulaAtual})"
            
            # Cria disjunção
            nova = f"({f_stop}v{f_loop})"
            copiaF[E].append(nova)
            return resolve(E, copiaF, R)

        # If: <P?(a):(b)>Q
        interrogacao = localizar(programa, '?')
        dois_pontos = localizar(programa, ':')
        if interrogacao != -1 and dois_pontos != -1:
            teste = programa[:interrogacao]
            then_prog = programa[interrogacao+1:dois_pontos]
            else_prog = programa[dois_pontos+1:]
            if then_prog.startswith('(') and then_prog.endswith(')'): then_prog = then_prog[1:-1]
            if else_prog.startswith('(') and else_prog.endswith(')'): else_prog = else_prog[1:-1]

            f_then = f"({teste}^<{then_prog}>{restante})"
            f_else = f"(~{teste}^<{else_prog}>{restante})"
            nova = f"({f_then}v{f_else})"
            copiaF[E].append(nova)
            return resolve(E, copiaF, R)

        # Atômico: <a>phi
        # Cria novo mundo
        novoE = max(F.keys()) + 1 if F else 2
        novoR = copy.copy(R)
        novoR.add((E, programa, novoE))
        
        copiaF[novoE] = [restante]
        
        # Passa as caixas [a]psi do pai para o filho
        for f_antiga in F[E]:
            if f_antiga.startswith(f"[{programa}]"):
                conteudo = f_antiga[len(programa)+2:]
                copiaF[novoE].append(conteudo)
        
        return resolve(novoE, copiaF, novoR)

    # B) Negação de modalidade
    if formulaAtual.startswith('~<'):
        x = localizar(formulaAtual, '>')
        rotulo = formulaAtual[2:x]
        sub = '[' + rotulo + ']~' + formulaAtual[x+1:]
        copiaF[E].append(sub)
        return resolve(E, copiaF, R)
    
    if formulaAtual.startswith('~['):
        x = localizar(formulaAtual, ']')
        rotulo = formulaAtual[2:x]
        sub = '<' + rotulo + '>~' + formulaAtual[x+1:]
        copiaF[E].append(sub)
        return resolve(E, copiaF, R)

    # C) Dupla Negação
    if formulaAtual.startswith('~~'):
        copiaF[E].append(formulaAtual[2:])
        return resolve(E, copiaF, R)

    # D) Operadores Binários (^, v, >)
    
    # LIMPEZA CRÍTICA: Remove parenteses externos redundantes antes de procurar operador
    # Ex: ((A^B)) vira A^B para o localizar funcionar
    formula_limpa = remover_parenteses(formulaAtual)
    
    x = localizar(formula_limpa, '^v>')
    
    if x != -1:
        op = formula_limpa[x]
        esquerda = formula_limpa[:x]
        direita = formula_limpa[x+1:]
        
        # Lida com casos ~(A op B) e (A op B)
        # Se a original começava com ~, precisamos inverter a lógica
        # Mas atenção: removemos parenteses da formulaAtual. 
        # Se formulaAtual era ~(A^B), formula_limpa é ~(A^B). O ~ está lá.
        # Se formulaAtual era ((A^B)), formula_limpa é A^B.
        
        negado = False
        if formula_limpa.startswith('~'):
            # Se começa com ~, o operador x deve estar dentro do escopo do ~?
            # Se formula_limpa é ~A^B (significando (~A) ^ B), x aponta pro ^.
            # Se for ~(A^B), remover_parenteses NÃO removeu o ~ externo.
            # Precisamos checar se é negação DO operador principal.
            if formula_limpa.startswith('~(') and formula_limpa.endswith(')'):
                # Caso ~(A op B)
                # Removemos o ~ e os parenteses externos para pegar o miolo
                miolo = formula_limpa[2:-1]
                x_miolo = localizar(miolo, '^v>')
                if x_miolo != -1:
                    op = miolo[x_miolo]
                    esquerda = miolo[:x_miolo]
                    direita = miolo[x_miolo+1:]
                    negado = True
            elif formula_limpa.startswith('~') and localizar(formula_limpa, '^v>') == -1:
                 # É apenas um literal negado que escapou, ignora
                 pass
        
        if not negado:
            if op == '^': # Alpha
                copiaF[E].extend([esquerda, direita])
                return resolve(E, copiaF, R)
            if op == 'v': # Beta
                copiaF_aux = copy.deepcopy(copiaF)
                copiaF[E].append(esquerda)
                copiaF_aux[E].append(direita)
                return resolve(E, copiaF, R) or resolve(E, copiaF_aux, R)
            if op == '>': # Beta (~A v B)
                copiaF_aux = copy.deepcopy(copiaF)
                copiaF[E].append(f'~{esquerda}')
                copiaF_aux[E].append(direita)
                return resolve(E, copiaF, R) or resolve(E, copiaF_aux, R)
        else: # Casos Negados
            if op == '^': # ~(A^B) -> ~A v ~B
                copiaF_aux = copy.deepcopy(copiaF)
                copiaF[E].append(f'~{esquerda}')
                copiaF_aux[E].append(f'~{direita}')
                return resolve(E, copiaF, R) or resolve(E, copiaF_aux, R)
            if op == 'v': # ~(AvB) -> ~A ^ ~B
                copiaF[E].extend([f'~{esquerda}', f'~{direita}'])
                return resolve(E, copiaF, R)
            if op == '>': # ~(A>B) -> A ^ ~B
                copiaF[E].extend([esquerda, f'~{direita}'])
                return resolve(E, copiaF, R)

    # Fallback se algo estranho passou
    return True

# --- EXECUÇÃO ---
n = int(input("Quantidade de premissas: "))
f_input = []
for i in range(n):
    f_input.append(input(f"Premissa {i+1}: "))
conclusao = input("Conclusão: ")
f_input.append(f"~{conclusao}")

F = {1: f_input}
R = set()

print("\n--- PROCESSANDO ---")
if not resolve(1, F, R):
    print("\n>>> ARGUMENTO VÁLIDO.")
else:
    print("\n>>> ARGUMENTO INVÁLIDO (Contra-exemplo acima).")