import copy

def buscarOperador(f):

    x = 0
    i = 1

    while x > 0 or not f[i] in ['v', '^', '>']:
        if f[i] == ')': x -= 1
        if f[i] == '(': x += 1
        i += 1
    
    return i

def resolve(E, F, R):
    formulas = F[E]
    mudanca_ocorreu = True

    while mudanca_ocorreu:
        mudanca_ocorreu = False
        acessiveis = [(j, k) for i, j, k in R if i == E]
        for f in formulas:
            if f.startswith('['):
                rotulo_formula = f[1]
                sub = f[3:]
                for rotulo, filho in acessiveis:
                    if rotulo == rotulo_formula and sub not in F[filho]:
                        F[filho].append(sub)
                        mudanca_ocorreu = True # Marcamos que uma mudança foi feita

    # VERIFICAR SE TEM ALGUMA CONTRADIÇÃO
    for f in formulas:
        if len(f) == 1 and f'~{f}' in formulas:
            return False
        if f.startswith('~') and len(f) == 2 and f[1] in formulas:
             return False

    # 1 - ENCONTRAR A PRIMEIRA FÓRMULA COMPLEXA NO MUNDO ATUAL (E)
    i = 0
    complexa = None
    while i < len(formulas):
        if len(formulas[i]) >= 3 and not formulas[i].startswith('['):
            complexa = formulas[i]
            break
        i += 1
    
    # 2 - SE NÃO HOUVER FÓRMULA COMPLEXA NO MUNDO ATUAL (E), BUSCAMOS TRABALHO EM OUTROS MUNDOS
    if complexa is None:
        
        proximo_estado_com_trabalho = None
        
        for proximo_estado, f_list in F.items():
            if any(len(f) >= 3 and not f.startswith('[') for f in f_list):
                proximo_estado_com_trabalho = proximo_estado
                break

        if proximo_estado_com_trabalho is not None:
            return resolve(proximo_estado_com_trabalho, F, R)
        
        # SE NENHUM MUNDO TIVER FÓRMULAS COMPLEXAS: RAMO ABERTO!
        print("RAMO ABERTO:")
        print("ESTADOS:", {k: [l for l in v if len(l) <= 2] for k, v in F.items()})
        print("RELAÇÕES:", R)
        return True

    # 3 - SE ENCONTRAMOS A COMPLEXA, CONTINUAMOS AQUI PARA PROCESSAR
    ramo = formulas[:i] + formulas[i+1:]

    # TRATAR OPERADORES MODAIS
    if complexa.startswith('<'):
        rotulo = complexa[1]
        sub = complexa[3:]

        novoE = max(F.keys()) + 1 if F else 1
        
        novoF = copy.deepcopy(F)

        novoR = copy.copy(R)
        novoR.add((E, rotulo, novoE))
        
        novoF[novoE] = [] 

        novoF[E] = ramo

        novoF[novoE].append(sub)

        for f_box in F[E]:
            if f_box.startswith('['):
                 novoF[novoE].append(f_box[3:])

        return resolve(novoE, novoF, novoR)
    
    elif complexa.startswith('~<'):
        rotulo = complexa[2]
        sub = '[' + rotulo + ']~' + complexa[4:] 

        copiaF = copy.deepcopy(F)
        copiaF[E] = ramo + [sub] 

        return resolve(E, copiaF, R)


    elif complexa.startswith('~['):
        rotulo = complexa[2]

        sub = '<' + rotulo + '>~' + complexa[4:] 

        copiaF = copy.deepcopy(F)
        copiaF[E] = ramo + [sub] 

        return resolve(E, copiaF, R)
    
    # SE FOR OPERADOR BINÁRIO
    elif complexa[0] == '(':
        j = buscarOperador(complexa)
        
        esq = complexa[1:j]
        dir = complexa[j+1:-1]

        copiaF = copy.deepcopy(F)
        copiaF[E] = ramo
        
        
        if complexa[j] == '^': # REGRA 1
            copiaF[E].extend([esq, dir])
            return resolve(E, copiaF, R)
        
        elif complexa[j] == 'v': # REGRA 2
            # Ramo 1: com 'esq'
            copiaF_1 = copy.deepcopy(copiaF)
            copiaF_1[E].append(esq)
            
            # Ramo 2: com 'dir'
            copiaF_2 = copy.deepcopy(copiaF)
            copiaF_2[E].append(dir)
            
            return resolve(E, copiaF_1, R) or \
                   resolve(E, copiaF_2, R)
        
        elif complexa[j] == '>': # REGRA 3
            copiaF_1 = copy.deepcopy(copiaF)
            copiaF_1[E].append(f'~{esq}')
            
            # Ramo 2: com 'dir'
            copiaF_2 = copy.deepcopy(copiaF)
            copiaF_2[E].append(dir)
            
            return resolve(E, copiaF_1, R) or \
                   resolve(E, copiaF_2, R)
        
    
    # SE FOR NEGAÇÃO
    elif complexa[0] == '~':
        if complexa[1] == '~': # REGRA 4
            copiaF = copy.deepcopy(F)
            copiaF[E] = ramo + [complexa[2:]]
            return resolve(E, copiaF, R) 

        elif complexa[1] == '(':
            j = buscarOperador(complexa[1:]) + 1
            
            esq = complexa[2:j]
            dir = complexa[j+1:-1]
            
            copiaF = copy.deepcopy(F)
            copiaF[E] = ramo

            if complexa[j] == '^': # REGRA 5

                copiaF_1 = copy.deepcopy(copiaF)
                copiaF_1[E].append(f'~{esq}')

                copiaF_2 = copy.deepcopy(copiaF)
                copiaF_2[E].append(f'~{dir}')

                return resolve(E, copiaF_1, R) or resolve(E, copiaF_2, R)
            
            elif complexa[j] == 'v': # REGRA 6
                copiaF[E].extend([f'~{esq}', f'~{dir}'])
                return resolve(E, copiaF, R)
            
            elif complexa[j] == '>': # REGRA 7
                copiaF[E].extend([esq, f'~{dir}'])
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