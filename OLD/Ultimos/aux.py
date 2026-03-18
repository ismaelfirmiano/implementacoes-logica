import copy

def dividir_balanceado(texto, delimitadores):
    """
    Encontra o índice do primeiro delimitador que ocorre no nível 0 de parênteses/chaves.
    Isso diferencia ';' de sequência do ';' dentro de um bloco.
    """
    nivel = 0
    for i, char in enumerate(texto):
        if char in ['(', '<', '[']:
            nivel += 1
        elif char in [')', '>', ']']:
            nivel -= 1
        elif nivel == 0 and char in delimitadores:
            return i, char
    return -1, None

def separar_programa_formula(modalidade):
    """
    Recebe algo como <Prog>Formula e separa em (Prog, Formula).
    Assume que a string começa com <.
    """
    nivel = 0
    for i, char in enumerate(modalidade):
        if char == '<':
            nivel += 1
        elif char == '>':
            nivel -= 1
            if nivel == 0:
                programa = modalidade[1:i] # O que está dentro do <>
                resto = modalidade[i+1:]   # O que vem depois
                return programa, resto
    return None, None

def analisar_programa(prog):
    """
    Identifica o tipo de programa (Sequência, If, While, Atômico)
    respeitando a precedência e aninhamento.
    """
    # 1. Verifica Sequência (;)
    idx, _ = dividir_balanceado(prog, [';'])
    if idx != -1:
        return 'SEQ', prog[:idx], prog[idx+1:]
    
    # 2. Verifica If (P?(A):(B)) -> Procura por ':' e '?'
    # A sintaxe do user é P?(A):(B). Vamos achar o ':' central.
    idx_dois_pontos, _ = dividir_balanceado(prog, [':'])
    if idx_dois_pontos != -1:
        # Achamos o meio do IF/ELSE. Agora precisamos achar a condição '?' antes disso.
        parte_esquerda = prog[:idx_dois_pontos]
        parte_direita = prog[idx_dois_pontos+1:] # (B)
        
        idx_interrogacao, _ = dividir_balanceado(parte_esquerda, ['?'])
        if idx_interrogacao != -1:
            condicao = parte_esquerda[:idx_interrogacao]
            corpo_true = parte_esquerda[idx_interrogacao+1:] # (A)
            
            # Remove parenteses externos dos corpos se existirem para limpar
            if corpo_true.startswith('(') and corpo_true.endswith(')'): corpo_true = corpo_true[1:-1]
            if parte_direita.startswith('(') and parte_direita.endswith(')'): parte_direita = parte_direita[1:-1]
            
            return 'IF', condicao, corpo_true, parte_direita

    # 3. Verifica While (P*(A)) -> Procura por '*'
    idx_ast, _ = dividir_balanceado(prog, ['*'])
    if idx_ast != -1:
        condicao = prog[:idx_ast]
        corpo = prog[idx_ast+1:] # (A)
        if corpo.startswith('(') and corpo.endswith(')'): corpo = corpo[1:-1]
        return 'WHILE', condicao, corpo

    # 4. Atômico
    return 'ATOMIC', prog, None

def resolve(E, F, R):
    formulas = F[E]
    
    # 0. Verificação de Contradição (Prioridade Máxima)
    for f in formulas:
        if f.startswith('~'):
            atom = f[1:]
            if atom in formulas:
                # print(f"Contradição encontrada no estado {E}: {atom} e ~{atom}")
                return False # Ramo fechado
    
    # Propagação de Box (Sempre que executamos, verificamos se há Boxes para propagar para vizinhos existentes)
    # Nota: Em PDL puro, propagamos quando CRIAMOS o mundo ou quando o box aparece. 
    # Aqui faremos sob demanda na regra atômica.
    
    # 1. Busca por regra aplicável (Alpha, Beta, Delta)
    # Vamos priorizar regras que não ramificam (Alpha) e regras Modais simples
    
    formula_para_expandir = None
    idx_f = -1
    
    # Estratégia: Procura Alpha/Modais primeiro, depois Beta
    tipos_prioridade = []
    
    for i, f in enumerate(formulas):
        # Ignora literais simples (P, ~P)
        if len(f) <= 2 and not (f.startswith('<') or f.startswith('[')): 
            continue
            
        # Classificação básica
        is_neg = f.startswith('~')
        content = f[1:] if is_neg else f
        
        # Converte Box e Negação de Diamante para formato padrão
        if is_neg and content.startswith('<'): # ~<A>B -> [A]~B
            formula_para_expandir = (i, f, 'NEG_DIAMOND')
            break
        if not is_neg and content.startswith('['): # [A]B -> ~<A>~B (PDL clássico trata box assim ou propaga)
            # Vamos tratar [A]B propagando se for atômico, ou convertendo se for complexo
            # Para simplificar a implementação complexa: [Complexo]B -> ~<Complexo>~B
            # [Atômico]B -> Mantém e propaga
            prog, _ = separar_programa_formula(content)
            tipo_prog, _, _, _ = analisar_programa(prog) if prog else ('ATOMIC',0,0,0) # Hack rápido
            if tipo_prog != 'ATOMIC':
                formula_para_expandir = (i, f, 'BOX_COMPLEX')
                break
        
        if is_neg and content.startswith('['): # ~[A]B -> <A>~B
            formula_para_expandir = (i, f, 'NEG_BOX')
            break
            
        # Regras Proposicionais
        idx_op, op = dividir_balanceado(content, ['^', 'v', '>'])
        if idx_op != -1:
            if not is_neg:
                if op == '^': tipo = 'ALPHA'
                elif op == 'v': tipo = 'BETA'
                elif op == '>': tipo = 'BETA'
            else:
                if op == '^': tipo = 'BETA' # ~(A^B) -> ~A v ~B
                elif op == 'v': tipo = 'ALPHA' # ~(AvB) -> ~A ^ ~B
                elif op == '>': tipo = 'ALPHA' # ~(A>B) -> A ^ ~B
            
            if tipo == 'ALPHA':
                formula_para_expandir = (i, f, 'PROP_ALPHA')
                break # Alpha tem prioridade
            elif formula_para_expandir is None:
                formula_para_expandir = (i, f, 'PROP_BETA')
        
        # Regras Modais (<A>B)
        elif not is_neg and f.startswith('<'):
            formula_para_expandir = (i, f, 'DIAMOND')
            # Não damos break aqui pois Alpha proposicional é mais barato que criar mundos

    # Se não achou nada no loop, pega o Beta ou Diamond que ficou salvo
    if formula_para_expandir is None:
        # Nenhuma regra aplicável neste mundo?
        # Verifica se há outros mundos para processar? 
        # Na recursão, se retornamos True, significa que este ramo satisfez.
        # Se não há contradição e não há regras, o ramo está aberto e satisfeito.
        return True

    idx, f_atual, regra = formula_para_expandir
    
    # Remove a fórmula expandida da lista (para não expandir infinitamente)
    # Cuidado: Para Box [A]B e While P*, às vezes precisamos manter.
    # No caso do While, a regra gera uma fórmula menor ou deslocada, então podemos remover a original.
    
    novas_formulas = formulas[:idx] + formulas[idx+1:]
    F_copia = copy.deepcopy(F)
    F_copia[E] = novas_formulas
    
    # --- APLICAÇÃO DAS REGRAS ---
    
    # 1. Negações e Box
    if regra == 'NEG_DIAMOND': # ~<A>B -> [A]~B
        conteudo = f_atual[1:] # <A>B
        prog, resto = separar_programa_formula(conteudo)
        nova_f = f"[{prog}]~{resto}"
        F_copia[E].append(nova_f)
        return resolve(E, F_copia, R)
        
    if regra == 'NEG_BOX': # ~[A]B -> <A>~B
        conteudo = f_atual[2:] # [A]B -> pega só B (errado, pega tudo depois do ~)
        # f_atual é ~[A]B. conteudo é [A]B.
        conteudo = f_atual[1:]
        # Precisamos parsear [A]B para pegar A e B
        # Assume sintaxe igual <A>B mas com []
        prog = conteudo[1:conteudo.index(']')] # Parse simplificado (cuidado com nesting)
        resto = conteudo[conteudo.index(']')+1:]
        # Parse robusto seria ideal, mas assumindo simetria:
        nova_f = f"<{prog}>~{resto}"
        F_copia[E].append(nova_f)
        return resolve(E, F_copia, R)

    if regra == 'BOX_COMPLEX': # [Complex]B -> ~<Complex>~B
        # Só converte para usar as regras de decomposição do Diamante
        conteudo = f_atual # [A]B
        prog = conteudo[1:conteudo.index(']')] # Parse simplificado
        resto = conteudo[conteudo.index(']')+1:]
        nova_f = f"~<{prog}>~{resto}"
        F_copia[E].append(nova_f)
        return resolve(E, F_copia, R)

    # 2. Diamante <A>B (O CORAÇÃO DO SEU PEDIDO)
    if regra == 'DIAMOND':
        prog, resto = separar_programa_formula(f_atual)
        tipo, p1, p2, p3 = analisar_programa(prog) # p1, p2, p3 variam conforme tipo
        
        if tipo == 'SEQ': # <A;B>Q -> <A><B>Q
            # p1 = A, p2 = B
            nova_f = f"<{p1}><{p2}>{resto}"
            F_copia[E].append(nova_f)
            return resolve(E, F_copia, R)
            
        elif tipo == 'IF': # <P?(A):(B)>Q
            # p1 = P (condição), p2 = A, p3 = B
            # Regra: (P ^ <A>Q) v (~P ^ <B>Q)
            ramo1 = f"({p1}^<{p2}>{resto})"
            ramo2 = f"(~{p1}^<{p3}>{resto})"
            
            # Bifurcação (Beta)
            # Ramo 1
            F1 = copy.deepcopy(F_copia)
            F1[E].append(ramo1)
            res1 = resolve(E, F1, R)
            if res1: return True
            
            # Ramo 2
            F2 = copy.deepcopy(F_copia)
            F2[E].append(ramo2)
            return resolve(E, F2, R)
            
        elif tipo == 'WHILE': # <P*(A)>Q
            # p1 = P, p2 = A
            # Regra: (P ^ <A><P*(A)>Q) v (~P ^ Q)
            # Ramo Loop
            loop_part = f"({p1}^<{p2}>{f_atual})" # f_atual é <P*(A)>Q
            # Ramo Saída
            exit_part = f"(~{p1}^{resto})"
            
            # Bifurcação
            F1 = copy.deepcopy(F_copia)
            F1[E].append(loop_part)
            res1 = resolve(E, F1, R)
            if res1: return True
            
            F2 = copy.deepcopy(F_copia)
            F2[E].append(exit_part)
            return resolve(E, F2, R)
            
        elif tipo == 'ATOMIC': # <atomic>Q
            # Cria novo mundo
            novo_E = max(F.keys()) + 1
            novo_R = copy.deepcopy(R)
            novo_R.add((E, p1, novo_E)) # Adiciona aresta (E --atomic--> NovoE)
            
            F_novo = copy.deepcopy(F_copia) # Usa o copia onde a formula <a...> já foi removida
            F_novo[novo_E] = [resto] # Adiciona Q no novo mundo
            
            # BOX PROPAGATION: Para todo [a]X em E, adicionar X em novo_E
            # Como tratamos Box complexo convertendo, aqui só sobram Box atômicos ou literais
            # Precisamos varrer as formulas ORIGINAIS de E (antes de remover a atual) para achar boxes
            for f_orig in F[E]:
                if f_orig.startswith('['):
                    # Checa se é o mesmo programa atômico
                    # Assumindo [a]...
                    idx_fecha = f_orig.find(']')
                    prog_box = f_orig[1:idx_fecha]
                    conteudo_box = f_orig[idx_fecha+1:]
                    if prog_box == p1:
                        F_novo[novo_E].append(conteudo_box)
            
            # Continua a resolução (Profundidade)
            # Nota: O tableaux deve tentar fechar TODOS os ramos gerados. 
            # A regra atômica não bifurca a lógica, ela estende a estrutura. 
            # Se o novo mundo fechar (false), então este caminho falhou.
            return resolve(novo_E, F_novo, novo_R)

    # 3. Regras Proposicionais (Alpha/Beta)
    # Lógica padrão de tableaux proposicional
    idx_op, op = dividir_balanceado(f_atual[1:] if f_atual.startswith('~') else f_atual, ['^', 'v', '>'])
    neg = f_atual.startswith('~')
    
    esquerda = (f_atual[1:] if neg else f_atual)[:idx_op]
    direita = (f_atual[1:] if neg else f_atual)[idx_op+1:]
    
    # Remove parenteses externos se sobrarem
    if esquerda.startswith('(') and esquerda.endswith(')'): esquerda = esquerda[1:-1]
    if direita.startswith('(') and direita.endswith(')'): direita = direita[1:-1]

    # Configurações das regras
    formulas_adicionar = []
    bifurcar = False
    
    if op == '^':
        if not neg: # A ^ B -> Adiciona A, Adiciona B
            formulas_adicionar = [esquerda, direita]
        else: # ~(A ^ B) -> ~A v ~B (Bifurca)
            formulas_adicionar = [[f"~{esquerda}"], [f"~{direita}"]]
            bifurcar = True
    elif op == 'v':
        if not neg: # A v B -> Bifurca
            formulas_adicionar = [[esquerda], [direita]]
            bifurcar = True
        else: # ~(A v B) -> ~A, ~B
            formulas_adicionar = [f"~{esquerda}", f"~{direita}"]
    elif op == '>':
        if not neg: # A > B -> ~A v B (Bifurca)
            formulas_adicionar = [[f"~{esquerda}"], [direita]]
            bifurcar = True
        else: # ~(A > B) -> A, ~B
            formulas_adicionar = [esquerda, f"~{direita}"]

    if not bifurcar:
        F_copia[E].extend(formulas_adicionar)
        return resolve(E, F_copia, R)
    else:
        # Ramo 1
        F1 = copy.deepcopy(F_copia)
        F1[E].extend(formulas_adicionar[0])
        res1 = resolve(E, F1, R)
        if res1: return True # Se um ramo abriu e satisfaz, ok (para SAT). Para validade, cuidado com a lógica.
        
        # Se estamos testando satisfatibilidade: return res1 or res2
        # Se estamos testando validade (refutação): Queremos que FECHE (return False).
        # O código original parece buscar "Argumento Válido" se fechar tudo.
        # Mas a função retorna True se achou um Ramo Aberto.
        
        # Ramo 2
        F2 = copy.deepcopy(F_copia)
        F2[E].extend(formulas_adicionar[1])
        return resolve(E, F2, R)

# --- EXECUÇÃO ---
# Exemplo de uso para testar o parser e a lógica
if __name__ == "__main__":
    print("Digite as premissas (Enter vazio p/ terminar):")
    premissas = []
    while True:
        try:
            l = input()
            if not l: break
            premissas.append(l)
        except EOFError:
            break
            
    conclusao = input("Digite a conclusão: ")
    
    # Monta tableaux para refutação: Premissas ^ ~Conclusão
    F_inicial = {1: premissas + [f"~{conclusao}"]}
    R_inicial = set()
    
    print("\nIniciando Tableaux...")
    resultado_aberto = resolve(1, F_inicial, R_inicial)
    
    if not resultado_aberto:
        print("\nRESULTADO: O argumento é VÁLIDO (Todos os ramos fecharam).")
    else:
        print("\nRESULTADO: O argumento é INVÁLIDO (Existe um contra-modelo/ramo aberto).")