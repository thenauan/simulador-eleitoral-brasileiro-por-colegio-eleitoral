import numpy as np
from data import PISO_HISTORICO_ESTADOS, REGIAO_MAP, DELEGADOS_MAP

def get_ideology_score(cand):
    """
    Converte a ideologia e o posicionamento de um candidato em um score numérico.
    Isso é usado para ordenar e agrupar candidatos na barra de resultados.
    """
    ideologia = cand.get('ideologia', 'Terceira Via')
    posicao = cand.get('posicao', 'Moderado')
    
    if ideologia == 'Esquerda':
        return 1 if posicao == 'Radical' else 2
    if ideologia == 'Terceira Via':
        pautas_prog = ["Programas Sociais", "Pautas de Minorias e Direitos Humanos", "Desenvolvimento Sustentável"]
        tem_prog = any(p in pautas_prog for p in cand.get('pautas', []))
        return 3 if tem_prog else 4
    if ideologia == 'Direita':
        return 5 if posicao == 'Moderado' else 6
    return 3.5

def get_conjuntura_modifier(cand, info_regiao, conjuntura_pais, conjuntura_candidato):
    """
    Calcula um modificador de score baseado no cenário macro (nacional) e micro (do candidato).
    Isso permite simular o impacto de eventos como crises econômicas, escândalos ou apoios importantes.
    """
    mod = 0.0
    status = conjuntura_candidato.get('status', 'desafiante')
    atentado = conjuntura_candidato.get('atentado', False)
    polemica = conjuntura_candidato.get('polemica', False)
    apoio = conjuntura_candidato.get('apoio', False)

    economia = conjuntura_pais.get('economia', 'neutra')
    inflacao = conjuntura_pais.get('inflacao', 'neutra')
    avaliacao = conjuntura_pais.get('avaliacao', 'regular')

    # 1. Modificador por Status do Candidato (Reeleição, Sucessão, Oposição) e Cenário Econômico/Avaliação do Governo.
    if status == 'reeleicao':
        if avaliacao == 'otimo_bom': mod += 7.0
        elif avaliacao == 'ruim_pessimo': mod -= 8.0
        
        if economia == 'alta' and inflacao == 'baixa': mod += 8.0
        elif economia == 'crise' or inflacao == 'alta': mod -= 10.0

    elif status == 'sucessao':
        if avaliacao == 'otimo_bom': mod += 4.5
        elif avaliacao == 'ruim_pessimo': mod -= 5.0
        
        if economia == 'alta' and inflacao == 'baixa': mod += 5.0
        elif economia == 'crise' or inflacao == 'alta': mod -= 6.0

    elif status == 'desafiante':
        if avaliacao == 'ruim_pessimo' or economia == 'crise': mod += 4.0

    elif status == 'sucessao_oposicao':
        if avaliacao == 'ruim_pessimo' or economia == 'crise': mod += 3.5
        elif avaliacao == 'otimo_bom' and economia == 'alta': mod -= 3.0

    # 2. Bônus para candidatos com pauta de segurança em um cenário de crise na área.
    if conjuntura_pais.get('seguranca') == 'crise':
        if 'Segurança Pública' in cand.get('pautas', []) or cand.get('ideologia') == 'Direita':
            mod += 6.0 if 'Segurança Pública' in info_regiao.get('prioridades', []) else 3.0

    # 3. Modificadores por eventos de campanha (atentado, polêmica, apoio).
    if atentado: mod += 12.0
    if polemica: mod -= 8.0
    if apoio: mod += 4.0

    # 4. Candidato Frequente
    if status == 'frequente': mod -= 2.5

    # 5. Modificador por interferência ou apoio geopolítico externo.
    interf = conjuntura_pais.get('interferencia', 'nenhuma')
    
    if interf == 'pacifico_esq':
        if cand.get('ideologia') == 'Esquerda': mod += 3.5
    elif interf == 'pacifico_dir':
        if cand.get('ideologia') == 'Direita': mod += 3.5
    elif interf == 'pacifico_ambos':
        pass # Ambos apoiados pacificamente = se anulam
    elif interf == 'agressivo_esq':
        # Pressão hostil contra a esquerda beneficia a oposição/direita
        if cand.get('ideologia') == 'Direita': mod += 4.0
        if cand.get('ideologia') == 'Esquerda': mod -= 2.0
    elif interf == 'agressivo_dir':
        # Pressão hostil contra a direita beneficia a esquerda
        if cand.get('ideologia') == 'Esquerda': mod += 4.0
        if cand.get('ideologia') == 'Direita': mod -= 2.0
    elif interf == 'agressivo_ambos':
        pass # Pressão hostil a ambos = efeito mútuo se anula

    # 6. Bônus ou penalidade com base no capital político inerente do candidato.
    cap_pol = cand.get('capital_politico', 5)
    mod += (cap_pol - 5) * 2.5

    return mod

def calcular_score_regiao(cand, uf, info_regiao, conjuntura_pais, conjuntura_candidato):
    """
    Calcula o score de afinidade de um candidato com uma determinada região (estado ou sub-região).
    Este é o núcleo do motor de simulação, combinando dados históricos, pautas, perfil e conjuntura.
    """
    ideologia = cand.get('ideologia', 'Terceira Via')
    posicao = cand.get('posicao', 'Moderado')
    piso_uf = PISO_HISTORICO_ESTADOS.get(uf, 0.0)
    score = 0.0

    # 1. Ancoragem Histórica: O score inicial é definido pelo piso histórico do estado.
    # Candidatos de direita se beneficiam em estados historicamente à direita (piso positivo) e vice-versa.
    if ideologia == 'Direita': score = piso_uf
    elif ideologia == 'Esquerda': score = -piso_uf
    else: score = 10.0 - abs(piso_uf) * 0.3

    # 2. Bônus por Pautas: Adiciona pontos para cada pauta do candidato que coincide com as prioridades da região.
    pautas_cand = set(cand.get('pautas', []))
    prioridades_reg = set(info_regiao.get('prioridades', []))
    pautas_em_comum = pautas_cand & prioridades_reg
    score += len(pautas_em_comum) * 4.0

    # 3. Penalidade por Pautas: Remove pontos para cada pauta do candidato que a região rejeita.
    pautas_rejeitadas = set(info_regiao.get('pautas_rejeitadas', []))
    score -= len(pautas_cand & pautas_rejeitadas) * 5.0

    # 4. Ideologias Rejeitadas (-7.0)
    ideol_rejeitadas = set(info_regiao.get('ideologias_rejeitadas', []))
    is_swing = info_regiao.get('historico', '').find('Swing') >= 0 or uf in ['MG', 'RJ', 'RS', 'ES', 'AP', 'TO']
    penalty_mult = 0.5 if (cand.get('perfil') == 'Equilibrado' and is_swing) else 1.0

    if ('Extrema-Esquerda' in ideol_rejeitadas or 'Extrema-Esquerda / Comunismo' in ideol_rejeitadas) and ideologia == 'Esquerda' and posicao == 'Radical':
        score -= 7.0 * penalty_mult
    if 'Neoliberalismo Radical' in ideol_rejeitadas and ideologia == 'Direita' and posicao == 'Radical' and 'Privatizações' in pautas_cand:
        score -= 7.0 * penalty_mult
    if 'Conservadorismo Radical' in ideol_rejeitadas and ideologia == 'Direita' and posicao == 'Radical' and 'Valores Tradicionais' in pautas_cand:
        score -= 7.0 * penalty_mult
    if ('Secularismo' in ideol_rejeitadas or 'Secularismo / Ateísmo' in ideol_rejeitadas) and cand.get('religiao') == 'Ateu/Agnóstico':
        score -= 6.0 * penalty_mult

    # 5. Bônus por Perfil: Adiciona um bônus se o perfil do candidato (Populista, Técnico) tem sinergia com as pautas da região.
    perfil = cand.get('perfil', 'Equilibrado')
    if perfil == 'Populista':
        if any(p in prioridades_reg for p in ['Programas Sociais', 'Educação e Saúde', 'Valores Tradicionais', 'Segurança Pública']):
            score += 3.5
    elif perfil == 'Técnico':
        if any(p in prioridades_reg for p in ['Controle de Gastos', 'Reforma Tributária', 'Reforma Administrativa', 'Ciência e Tecnologia', 'Infraestrutura e Logística']):
            score += 3.5
    elif perfil == 'Equilibrado':
        score += 2.0

    # 6. Bônus por Ponto Forte: Adiciona pontos se o ponto forte do candidato é relevante para a região.
    ponto_forte = cand.get('ponto_forte', 'N/A')
    if ponto_forte == 'Experiência de Gestão':
        if uf in ['SP', 'MG', 'RJ', 'RS', 'BA', 'PR', 'PE', 'CE']: score += 3.0
    elif ponto_forte == 'Carisma e Popularidade':
        score += 3.0
    elif ponto_forte == 'Histórico Limpo / Anti-sistema':
        if 'Combate à Corrupção' in prioridades_reg: score += 4.0
    elif ponto_forte == 'Forte Articulação Política':
        if is_swing: score += 3.0

    # 7. Penalidade por Ponto Fraco: Remove pontos com base nas fraquezas do candidato.
    ponto_fraco = cand.get('ponto_fraco', 'N/A')
    if ponto_fraco == 'Pouca Experiência / Novato':
        if uf in ['SP', 'MG', 'RJ']: score -= 3.0
    elif ponto_fraco == 'Histórico de Polêmicas / Rejeição':
        if 'Combate à Corrupção' in prioridades_reg or 'Valores Tradicionais' in prioridades_reg: score -= 3.5
    elif ponto_fraco == 'Baixa Popularidade / Frio':
        score -= 2.5
    elif ponto_fraco == 'Falta de Articulação / Isolado':
        if is_swing: score -= 3.0

    # 8. Bônus de Regionalismo: Concede um grande bônus se o candidato é do próprio estado e um bônus menor se é da mesma região.
    if cand.get('estado_natal') == uf: score += 10.0
    elif cand.get('regiao_natal') == REGIAO_MAP.get(uf): score += 3.5

    # 9. Efeito Barômetro de MG: Minas Gerais, como um estado "termômetro", bonifica moderados e penaliza radicais.
    if uf == 'MG':
        if posicao == 'Moderado': score += 4.0
        elif posicao == 'Radical': score -= 5.0

    # 10. Aplicação do Modificador de Conjuntura: Adiciona o score calculado a partir do cenário nacional e de campanha.
    score += get_conjuntura_modifier(cand, info_regiao, conjuntura_pais, conjuntura_candidato)

    return score

def calcular_score_estado_agregado(cand, uf, info_estado, conjuntura_pais, conjuntura_candidato):
    """
    Calcula o score final de um candidato para um estado.
    - Se o estado tem sub-regiões definidas (ex: SP, MG), calcula o score para cada uma e faz uma média ponderada.
    - Se não, calcula o score para o estado como um todo.
    """
    subregioes = info_estado.get('subregioes')
    if subregioes:
        total_score = 0.0
        for sub in subregioes:
            score_sub = calcular_score_regiao(cand, uf, sub, conjuntura_pais, conjuntura_candidato)
            total_score += score_sub * sub.get('peso', 1.0 / len(subregioes))
        return total_score
    else:
        return calcular_score_regiao(cand, uf, info_estado, conjuntura_pais, conjuntura_candidato)