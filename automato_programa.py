# a
# X;Ys
# XUY
# X*
# P?
def acharOperador(p):

    # Nível da parentização
    x = 0
    i = 0

    while x > 0 or not p[i] in [';', 'U']:
        if p[i] == ')': x -= 1
        if p[i] == '(': x += 1
        i += 1
    
    return i

prog = input()

