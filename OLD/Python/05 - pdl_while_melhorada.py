import copy

def localizar(formula, op):
    camada = 0
    i = 0

    while camada > 0 or formula[i] not in op:
        if formula[i] == ')': camada -= 1
        if formula[i] == '(': camada += 1
        i += 1
    
    return i

def resolve(E, F, R):

    # PEGA AS FORMULAS DO ESTADO ATUAL
    formulasEstadoAtual = F[E]

    # SEMPRE QUE EXECUTAR, VAMOS PRECISAR PROPRAGAR AS CAIXAS []
    for formula in formulasEstadoAtual:
        if formula.startswith('['):

            rotulo_formula = formula[1]
            sub_formula = formula[3:]

            for origem, rotulo, destino in R:
                if origem == E and rotulo == rotulo_formula and sub_formula not in F[destino]:
                    F[destino].append(sub_formula)
    
    # VERIFICA SE HÁ UMA CONTRADIÇÃO
    for formula in formulasEstadoAtual:
        if f'~{formula}' in formulasEstadoAtual:
            return False
    
    # ENCONTRAR A PRIMEIRA FÓRMULA COMPLEXA NO MUNDO ATUAL (E)
    formulaAtual = next((
            f for f in formulasEstadoAtual
            if len(f) >= 3 and not f.startswith('[')), 
        None
    )

    # SE NÃO HOUVER FÓRMULA COMPLEXA NO MUNDO ATUAL (E), BUSCAMOS TRABALHO EM OUTROS MUNDOS
    if formulaAtual is None:
        
        proximoEstadoComComplexa = None
        
        for proximoEstado, listaFormulas in F.items():
            if any(len(f) >= 3 and not f.startswith('[') for f in listaFormulas):
                proximoEstadoComComplexa = proximoEstado
                break

        if proximoEstadoComComplexa is not None:
            return resolve(proximoEstadoComComplexa, F, R)
        
        # SE NENHUM MUNDO TIVER FÓRMULAS COMPLEXAS: RAMO ABERTO!
        print("RAMO ABERTO:")
        print("ESTADOS:", {k: [l for l in v if len(l) <= 2] for k, v in F.items()})
        print("RELAÇÕES:", R)
        return True

    # SE ENCONTRAMOS A COMPLEXA, CONTINUAMOS AQUI PARA PROCESSAR
    ramo = formulasEstadoAtual[:i] + formulasEstadoAtual[i+1:]
    
    copiaF = copy.deepcopy(F)

    # TRATAR OPERADOR POSSIBILIDADE
    if formulaAtual.startswith('<'):
        x = localizar(formulaAtual, ';>')
        
        programa = formulaAtual[1:x]
        
        restante = 'x'
        if formulaAtual[x] == ';':
            restante = '<' + formulaAtual[x+1:]
        else:
            restante = formulaAtual[x+1:]
            
        # SIMPLES
        if len(programa) == 1:
            novoE = max(F.keys()) + 1 if F else 1

            novoR = copy.copy(R)
            novoR.add((E, programa, novoE))

            copiaF[E] = ramo

            copiaF[novoE].append(restante)

            # for f_box in F[E]:
            #     if f_box.startswith('['):
            #         novoF[novoE].append(f_box[3:])

            return resolve(novoE, copiaF, novoR)
        
        y = localizar(programa, '*?')

        # WHILE - Sintaxe esperada: <P*(a)>Q

        if programa[y] == "*":
            
            teste = programa[:y]         # Pega tudo antes do *
            corpo = programa[y+1:]       # Pega tudo depois do * (ex: "(a)")
            
            # Remove parênteses do corpo se houver, ex: (a) vira a
            if corpo.startswith('(') and corpo.endswith(')'):
                corpo = corpo[1:-1]
            
            # Ramo 1: A condição falha (~P) e seguimos para o resto (sub)
            formula_parada = f"(~({teste})^{sub})"
            
            # Ramo 2: A condição é verdadeira (P), executamos corpo (<a>) e repetimos o While
            formula_loop = f"(({teste})^<{corpo}>{formulaAtual})"
            
            # Cria a disjunção e adiciona à lista
            formula_final = f"({formula_parada}v{formula_loop})"
            copiaF[E].append(formula_final)
            
            return resolve(E, copiaF, R)



        # IF
        if programa[y] == "?":
            # Sintaxe: <P?(a):(b)>R
            z = localizar(programa, ':')
            teste = programa[0:y]
            p1 = programa[y+2:z-1]
            p2 = programa[z+2:-1]
            
            # Regra R_If: <pi1 +phi pi2> alpha => (phi ^ <pi1>alpha) v (~phi ^ <pi2>alpha)
            
            # Formula do Ramo 1
            formula1 = f"({teste}^<{p1}>{restante})"
            
            # Formula do Ramo 2
            formula2 = f"(~{teste}^<{p2}>{restante})"
            
            formula_disjuntiva = f"({formula1}v{formula2})"
            copiaF[E][i] = formula_disjuntiva
            
            return resolve(E, copiaF, R)
    
    if formulaAtual.startswith('~<'):
        rotulo = formulaAtual[2:formulaAtual.index()]
        sub = '[' + rotulo + ']~' + formulaAtual[formulaAtual.index()+1:] 
        copiaF[E] = ramo + [sub] 
        return resolve(E, copiaF, R)
    
    if formulaAtual.startswith('~['):
        rotulo = formulaAtual[2:formulaAtual.index()]
        sub = '<' + rotulo + '>~' + formulaAtual[formulaAtual.index()+1:] 
        copiaF[E] = ramo + [sub] 
        return resolve(E, copiaF, R)
    
    
    # TRATAR DUPLA NEGAÇÃO
    if formulaAtual.startswith('~~'):
        a = 1
    

    # TRATAR FORMULA COM OPERADORES BINÁRIOS

    x = localizar(formulaAtual, '^v>')
    op = formulaAtual[x]

    esquerda = formulaAtual[formulaAtual.index('(')+1:x]
    direita = formulaAtual[x+1:-1]

    if formulaAtual.startswith('(') and op == '^':
        copiaF[E].extend([esquerda, direita])
        return resolve(E, copiaF, R)

    if formulaAtual.startswith('(') and op == 'v':
        copiaF[E].append(esquerda)
        copiaF_aux = copy.deepcopy(copiaF)
        copiaF_aux[E].append(direita)

        return  resolve(E, copiaF, R) or \
                resolve(E, copiaF_aux, R)

    if formulaAtual.startswith('(') and op == '>':
        copiaF[E].append(f'~{esquerda}')
        copiaF_aux = copy.deepcopy(copiaF)
        copiaF_aux[E].append(direita)

        return  resolve(E, copiaF, R) or \
                resolve(E, copiaF_aux, R)

    if formulaAtual.startswith('~(') and op == '^':
        copiaF_aux = copy.deepcopy(copiaF)
        copiaF[E].append(f'~{esquerda}')
        copiaF_aux[E].append(f'~{direita}')
        
        return resolve(E, copiaF, R) or resolve(E, copiaF_aux, R)

    if formulaAtual.startswith('~(') and op == 'v':
        copiaF[E].extend([f'~{esquerda}', f'~{direita}'])
        return resolve(E, copiaF, R)

    if formulaAtual.startswith('~(') and op == '>':
        copiaF[E].extend([esquerda, f'~{direita}'])
        return resolve(E, copiaF, R)
    
n = int(input("Quantidade de premissas: "))
f = []

for i in range(n):
    f.append(input())

f.append('~' + input())

F = {1: f}
R = set()

if not resolve(1, F, R):
    print("\nARGUMENTO VÁLIDO.\nTODOS OS RAMOS FORAM FECHADOS.")
else:
    print("\nARGUMENTO INVÁLIDO.\nRAMO ABERTO ENCONTRADO.")