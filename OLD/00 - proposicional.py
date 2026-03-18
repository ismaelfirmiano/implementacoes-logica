def resolver(formulas):
    #VERIFICAR SE HÁ CONTRADIÇÕES
    for f in formulas:
        if f'~{f}' in formulas:
            return True
    
    #ACHAR FORMULA COMPLEXA
    x = 0
    while len(formulas[x]) < 3 and x < len(formulas):
        x = x + 1
    
    if x == len(formulas):
        print("Inválido - Ramo Aberto")
        print(*formulas)
    
    
    if formulas[0] == '~' and formulas[1] == '~': #REGRA 1
        formulas = formulas[:x] + formulas[x:] + [formulas[x][2:]]

    #REGRA 2
    #REGRA 3
    #REGRA 4
    #REGRA 5
    #REGRA 6
    #REGRA 7

    


n = int(input('Total de Premissas: '))

formulas = []

for i in range(n):
    formulas.append(input())

formulas.append(f'~{input()}')

if resolver(formulas):
    print("Válida - Todos ramos fechados")