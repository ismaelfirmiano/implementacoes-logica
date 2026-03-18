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
    
    # PROPAGAÇÃO DO BOX
    while mudanca_ocorreu:
        mudanca_ocorreu = False
        
        # acessiveis_rotulados: lista de (rótulo, filho)
        acessiveis_rotulados = [(rotulo, filho) for origem, rotulo, filho in R if origem == E]
        
        for f in formulas:
            if f.startswith('['):
                rotulo_formula = f[1]
                sub = f[3:]
                
                for rotulo_r, filho in acessiveis_rotulados:
                    # Verifica se o rótulo da fórmula (f[1]) corresponde ao rótulo da relação
                    if rotulo_r == rotulo_formula and sub not in F[filho]:
                        F[filho].append(sub)
                        mudanca_ocorreu = True

    # VERIFICAR SE TEM ALGUMA CONTRADIÇÃO
    for f in formulas:
        if len(f) == 1 and f'~{f}' in formulas:
            return False
        if f.startswith('~') and len(f) == 2 and f[1] in formulas:
             return False

    # ENCONTRAR A PRIMEIRA FÓRMULA COMPLEXA NO MUNDO ATUAL (E)
    i = 0
    complexa = None
    while i < len(formulas):
        # Ignoramos Boxes ([a]P), pois já foram tratados no loop while
        if len(formulas[i]) >= 3 and not formulas[i].startswith('['): 
            complexa = formulas[i]
            break
        i += 1
    
    # SE NÃO HOUVER FÓRMULA COMPLEXA NO MUNDO ATUAL (E), BUSCAMOS TRABALHO EM OUTROS MUNDOS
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

    # SE ENCONTRAMOS A COMPLEXA, CONTINUAMOS AQUI PARA PROCESSAR
    ramo = formulas[:i] + formulas[i+1:]

    # POSSIBILIDADE ROTULADA (<PROGRAMA>P)
    if complexa.startswith('<'):
        
        # Tenta encontrar o fim do programa para isolar a subfórmula P
        program_end_index = complexa.find('>')
        
        # Fallback para o caso antigo '<a >P'
        if program_end_index == -1:
            program_end_index = complexa.find(' ') 
            if program_end_index != -1:
                programa_completo = complexa[1:program_end_index] 
                sub = complexa[program_end_index + 1:]
            else:
                 programa_completo = complexa[1]
                 sub = complexa[3:]

        else:
            programa_completo = complexa[1:program_end_index] # e.g., 'a;b' ou 'P?a:b'
            sub = complexa[program_end_index + 1:]             # e.g., 'R'
        
        copiaF = copy.deepcopy(F)
        copiaF[E] = ramo # Remove a fórmula complexa
        
        # SEQ <a;b;c;d> _> <a> <b;c>
        if ';' in programa_completo:

            pi1, pi2_resto = programa_completo.split(';', 1) 
            
            nova_formula = f"<{pi1}><{pi2_resto}>{sub}"
            copiaF[E].append(nova_formula)
            return resolve(E, copiaF, R)
        
        # IF
        elif '?' in programa_completo and ':' in programa_completo:
            
            # Sintaxe: <P?a:b>R
            partes = programa_completo.split('?') 
            phi = partes[0]
            pi1_pi2 = partes[1].split(':')       
            pi1 = pi1_pi2[0]    # a
            pi2 = pi1_pi2[1]    # b
            
            # Regra R_If: <pi1 +phi pi2> alpha => (phi ^ <pi1>alpha) v (~phi ^ <pi2>alpha)
            
            # Formula do Ramo 1
            formula1 = f"(({phi})^<{pi1}>{sub})"
            
            # Formula do Ramo 2
            formula2 = f"(~({phi})^<{pi2}>{sub})"
            
            formula_disjuntiva = f"({formula1}v{formula2})"
            copiaF[E].append(formula_disjuntiva)
            
            return resolve(E, copiaF, R)

        elif '*' in programa_completo: # REGRA DO WHILE (Rwhile)
            
            programa_sem_parenteses = programa_completo
            if programa_completo.startswith('(') and programa_completo.endswith(')'):
                programa_sem_parenteses = programa_completo[1:-1] # Remove os parênteses: pi*b
            
            partes = programa_sem_parenteses.split('*')
            pi = partes[0] # Programa (ex: 'a')
            b = partes[1]  # Condição (ex: 'P')
            
            
            # formula_ramo1 = f"({b}^<{pi}>{complexa})"
            
            # formula_ramo2 = f"(~{b}^{sub})"
            
            formula_ramo1 = f"({b}^~<{pi}><({pi}*{b})>{complexa})"
            formula_ramo2 = f"(~{b}^~{sub})"
            
            formula_disjuntiva = f"({formula_ramo1}v{formula_ramo2})"
            
            copiaF[E].append(formula_disjuntiva)
            return resolve(E, copiaF, R)
        

        else:
            rotulo = programa_completo.strip() # Remove espaços
            
            novoE = max(F.keys()) + 1 if F else 1
            novoR = copy.copy(R)
            
            # Relação agora é uma tripla (origem, rótulo, destino)
            novoR.add((E, rotulo, novoE)) 
            
            novoF = copy.deepcopy(F)
            novoF[E] = ramo # A complexa já foi removida
            novoF[novoE] = [] 

            novoF[novoE].append(sub) # Adiciona 'Q' ao Mundo 2

            # Propagação dos Box (Tipo E) 
            for f_box in F[E]: # Itera sobre as fórmulas no Mundo 1
                if f_box.startswith('['):
                    rotulo_box = f_box[1]
                    # CORREÇÃO: Só propaga se o rótulo for o mesmo
                    if rotulo_box == rotulo: 
                        novoF[novoE].append(f_box[3:])

            return resolve(novoE, novoF, novoR)
    
    # DUAIS (sem alteração, pois dependem apenas do rotulo de 1 char)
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
    
    # SE FOR OPERADOR BINÁRIO OU NEGAÇÃO (Regras Proposicionais)
    # ... (Restante do seu código proposicional continua aqui) ...

    # SE FOR OPERADOR BINÁRIO
    if complexa[0] == '(':
        j = buscarOperador(complexa)
        
        esq = complexa[1:j]
        dir = complexa[j+1:-1]

        copiaF = copy.deepcopy(F)
        copiaF[E] = ramo
        
        
        if complexa[j] == '^': # REGRA 1 [cite: 21]
            copiaF[E].extend([esq, dir])
            return resolve(E, copiaF, R)
        
        elif complexa[j] == 'v': # REGRA 2 [cite: 22]
            copiaF_1 = copy.deepcopy(copiaF)
            copiaF_1[E].append(esq)
            
            copiaF_2 = copy.deepcopy(copiaF)
            copiaF_2[E].append(dir)
            
            return resolve(E, copiaF_1, R) or \
                   resolve(E, copiaF_2, R)
        
        elif complexa[j] == '>': # REGRA 3 [cite: 25]
            copiaF_1 = copy.deepcopy(copiaF)
            copiaF_1[E].append(f'~{esq}')
            
            copiaF_2 = copy.deepcopy(copiaF)
            copiaF_2[E].append(dir)
            
            return resolve(E, copiaF_1, R) or \
                   resolve(E, copiaF_2, R)
        
    
    # SE FOR NEGAÇÃO
    elif complexa[0] == '~':
        if complexa[1] == '~': # REGRA 4 [cite: 26]
            copiaF = copy.deepcopy(F)
            copiaF[E] = ramo + [complexa[2:]]
            return resolve(E, copiaF, R) 

        elif complexa[1] == '(':# Regras de negação de binário
            j = buscarOperador(complexa[1:]) + 1
            
            esq = complexa[2:j]
            dir = complexa[j+1:-1]
            
            copiaF = copy.deepcopy(F)
            copiaF[E] = ramo

            if complexa[j] == '^': # REGRA 5 [cite: 29]

                copiaF_1 = copy.deepcopy(copiaF)
                copiaF_1[E].append(f'~{esq}')

                copiaF_2 = copy.deepcopy(copiaF)
                copiaF_2[E].append(f'~{dir}')

                return resolve(E, copiaF_1, R) or resolve(E, copiaF_2, R)
            
            elif complexa[j] == 'v': # REGRA 6 [cite: 30]
                copiaF[E].extend([f'~{esq}', f'~{dir}'])
                return resolve(E, copiaF, R)
            
            elif complexa[j] == '>': # REGRA 7 (Implicação é R3 no PDF, sua negação não está)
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
else:
    print("\nARGUMENTO INVÁLIDO.\nRAMO ABERTO ENCONTRADO.")