formulas = []

x = 1

formulas = formulas[:x] + formulas[x:] + [formulas[x][2:]]

print(*formulas)