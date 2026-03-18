def buscarOperador(f):

    x = 0
    i = 1

    while x > 0 or not f[i] in ['v', '^', '>']:
        if f[i] == ')': x -= 1
        if f[i] == '(': x += 1
        i += 1
    
    return i

def resolverTableaux(formulas):

    # VERIFICAR SE TEM ALGUMA CONTRADIÇÃO
    for f in formulas:
        if len(f) == 1 and f'~{f}' in formulas:
            return False

    # VERIFICANDO SE TODAS FORMULAS COMPLEXAS FORAM RESOLVIDAS ^v>
    if len(max(formulas, key=len)) < 3:
        print("ARGUMENTO INVÁLIDO: ")
        for f in formulas:
            if len(f) < 3:
                print(f, end=" ")
        print()
        return True

    # ENCONTRANDO PRIMEIRA FORMULA COMPLEXA
    i = 0
    while len(formulas[i]) < 3:
        i += 1
    
    ramo = formulas[:i] + formulas[i+1:]
    
    # SE FOR OPERADOR BINÁRIO
    if formulas[i][0] == '(':
        j = buscarOperador(formulas[i])
        
        esq = formulas[i][1:j]
        dir = formulas[i][j+1:-1]

        if formulas[i][j] == '^': # REGRA 1
            return resolverTableaux(ramo + [esq, dir])
        
        elif formulas[i][j] == 'v': # REGRA 2
            return resolverTableaux(ramo + [esq]) or resolverTableaux(ramo + [dir])
        
        elif formulas[i][j] == '>': # REGRA 3
            return resolverTableaux(ramo + [f'~{esq}']) or resolverTableaux(ramo + [dir])

        else:
            print(f"Operador [{formulas[i][j]}] é inválido.")
        
    
    # SE FOR NEGAÇÃO
    elif formulas[i][0] == '~':
        if formulas[i][1] == '~':
            return resolverTableaux(ramo + [formulas[i][2:]]) # REGRA 4

        elif formulas[i][1] == '(':
            j = buscarOperador(formulas[i][1:]) + 1
            
            esq = formulas[i][2:j]
            dir = formulas[i][j+1:-1]
                
            if formulas[i][j] == '^': # REGRA 5
                return resolverTableaux(ramo + [f'~{esq}']) or resolverTableaux(ramo + [f'~{dir}'])
            elif formulas[i][j] == 'v': # REGRA 6
                return resolverTableaux(ramo + [f'~{esq}', f'~{dir}'])
            elif formulas[i][j] == '>': # REGRA 7
                return resolverTableaux(ramo + [esq, f'~{dir}'])
            else:
                print(f"Operador [{formulas[i][i]}] é inválido.")

# e: 			^
# ou: 			v
# se...então: 	>
# negação: 		~
# sempre vai ter () quando tiver um conectivo (^v>)

n = int(input("Quantidade de premissas: "))
f = []

for i in range(n):
    f.append(input(f'Premissa {i+1}: '))

f.append('~' + input('Pergunta: '))

if not resolverTableaux(f):
    print("TODOS OS RAMOS FORAM FECHADOS")