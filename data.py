import json

# Mapeamento de cores para a interface, usado para colorir o mapa e gráficos.
COLOR_MAP = {
    'Esquerda (Seguro/Assegurado)': '#b30000', 
    'Esquerda (Inclinado)': '#e34a33', 
    'Esquerda (Apertado)': '#fc9272', 
    'Direita (Seguro/Assegurado)': '#08519c', 
    'Direita (Inclinado)': '#3182bd', 
    'Direita (Apertado)': '#9ecae1',
    'Terceira Via (Seguro/Assegurado)': '#238b45',
    'Terceira Via (Inclinado)': '#74c476',
    'Terceira Via (Apertado)': '#c7e9c0',
    'Em Disputa (Toss-up)': '#c0c0c0'
}

# Listas de atributos fixos para a criação e edição de candidatos.
PERFIS_DISPONIVEIS = ["Populista", "Equilibrado", "Técnico"]

PONTOS_FORTES_DISPONIVEIS = [
    "Experiência de Gestão", 
    "Carisma e Popularidade", 
    "Histórico Limpo / Anti-sistema", 
    "Forte Articulação Política"
]

PONTOS_FRACOS_DISPONIVEIS = [
    "Pouca Experiência / Novato", 
    "Histórico de Polêmicas / Rejeição", 
    "Baixa Popularidade / Frio", 
    "Falta de Articulação / Isolado"
]

# Lista de todas as pautas que um candidato pode defender ou que um estado pode priorizar/rejeitar.
PAUTAS_DISPONIVEIS = [
    "Programas Sociais", "Controle de Gastos", "Segurança Pública", "Desenvolvimento Sustentável", 
    "Pautas de Minorias e Direitos Humanos", "Agronegócio", "Reindustrialização", "Reforma Tributária", 
    "Educação e Saúde", "Valores Tradicionais", "Combate à Corrupção", "Privatizações", 
    "Reforma Administrativa", "Infraestrutura e Logística", "Ampliação dos Direitos Trabalhistas", 
    "Flexibilização das Leis Trabalhistas", "Tributação de Grandes Fortunas", "Fortalecimento de Estatais",
    "Ciência e Tecnologia", "Reforma Política", "Incentivo à Pequena e Média Empresa"
]

# Partidos políticos com registro no TSE, para seleção na criação de candidatos.
PARTIDOS_REGISTRADOS = [
    "MDB", "PT", "PSDB", "PP", "PDT", "UNIÃO", "PTB", "PL", "PSB", "REPUBLICANOS", 
    "PODE", "PSD", "PSOL", "PCdoB", "CIDADANIA", "PV", "AVANTE", "SOLIDARIEDADE", 
    "PATRIOTA", "PROS", "NOVO", "REDE", "PMB", "PRTB", "DC", "PCO", "PSTU", "PCB", "UP"
]

# Agrupamento de partidos por espectro ideológico para facilitar cálculos de afinidade.
PARTIDOS_ESQUERDA = ["PT", "PSOL", "PCdoB", "PSTU", "PCO", "UP", "PCB", "REDE"]
PARTIDOS_DIREITA = ["PL", "PP", "REPUBLICANOS", "PTB", "PATRIOTA", "PRTB", "DC", "NOVO"]

IDEOLOGIAS_DISPONIVEIS = [
    "Anarquismo", "Comunismo", "Socialismo Democrático", "Social-Democracia", "Progressismo",
    "Liberalismo Social", "Centrismo", "Terceira Via", "Liberalismo", "Conservadorismo", 
    "Liberalismo Conservador", "Libertarianismo", "Nacionalismo", "Anarcocapitalismo", "Fascismo"
]

# Mapeia uma ideologia específica para um dos três grandes campos (Esquerda, Direita, Terceira Via).
IDEOLOGIA_MAPA = {
    "Anarquismo": "Esquerda", "Comunismo": "Esquerda",
    "Socialismo Democrático": "Esquerda", "Social-Democracia": "Esquerda", "Progressismo": "Esquerda",
    "Liberalismo Social": "Terceira Via", "Centrismo": "Terceira Via", "Terceira Via": "Terceira Via",
    "Liberalismo": "Direita", "Conservadorismo": "Direita", "Liberalismo Conservador": "Direita", "Libertarianismo": "Direita",
    "Nacionalismo": "Direita", "Anarcocapitalismo": "Direita", "Fascismo": "Direita"
}

# Define pautas que são diretamente opostas, usado para calcular penalidades por contradição.
PAUTAS_OPOSTAS = {
    "Ampliação dos Direitos Trabalhistas": "Flexibilização das Leis Trabalhistas",
    "Flexibilização das Leis Trabalhistas": "Ampliação dos Direitos Trabalhistas",
    "Fortalecimento de Estatais": "Privatizações",
    "Privatizações": "Fortalecimento de Estatais",
    "Desenvolvimento Sustentável": "Agronegócio",
    "Agronegócio": "Desenvolvimento Sustentável",
    "Pautas de Minorias e Direitos Humanos": "Valores Tradicionais",
    "Valores Tradicionais": "Pautas de Minorias e Direitos Humanos",
    "Tributação de Grandes Fortunas": "Controle de Gastos",
    "Controle de Gastos": "Tributação de Grandes Fortunas"
}

# Ponto de partida da simulação: define a tendência histórica de cada estado em um eixo Esquerda-Direita.
PISO_HISTORICO_ESTADOS = {
    'PI': -35.2, 'MA': -32.8, 'BA': -30.5, 'CE': -28.0, 'PE': -25.0, 'PB': -24.0, 'RN': -22.0, 'AL': -18.0, 'SE': -16.0,
    'SC': +22.5, 'RO': +23.0, 'RR': +25.0, 'AC': +20.0, 'MT': +18.0, 'GO': +15.0, 'PR': +14.0, 'DF': +12.0, 'MS': +12.0, 'SP': +8.0,
    'MG': -1.5,  'RJ': +5.0,   'RS': +4.0,   'ES': +6.0,   'PA': -6.0,   'AM': +2.0,   'AP': -3.0,   'TO': +12.0
}

# Mapeamento de estados para suas respectivas regiões geográficas.
REGIAO_MAP = {
    'AC': 'Norte', 'AP': 'Norte', 'AM': 'Norte', 'PA': 'Norte', 'RO': 'Norte', 'RR': 'Norte', 'TO': 'Norte',
    'AL': 'Nordeste', 'BA': 'Nordeste', 'CE': 'Nordeste', 'MA': 'Nordeste', 'PB': 'Nordeste', 'PE': 'Nordeste', 'PI': 'Nordeste', 'RN': 'Nordeste', 'SE': 'Nordeste',
    'DF': 'Centro-Oeste', 'GO': 'Centro-Oeste', 'MT': 'Centro-Oeste', 'MS': 'Centro-Oeste',
    'ES': 'Sudeste', 'MG': 'Sudeste', 'RJ': 'Sudeste', 'SP': 'Sudeste',
    'PR': 'Sul', 'RS': 'Sul', 'SC': 'Sul'
}

# Emojis para adicionar um elemento visual e identitário para cada estado na interface.
ESTADOS_EMOJIS = {
    'AC': '🌳', 'AL': '🌊', 'AP': '🐆', 'AM': '🌴', 'BA': '🥁', 
    'CE': '☀️', 'DF': '🏛️', 'ES': '⚓', 'GO': '🌾', 'MA': '🏰', 
    'MT': '🚜', 'MS': '🐂', 'MG': '☕', 'PA': '🛶', 'PB': '🌵', 
    'PR': '🌲', 'PE': '🎭', 'PI': '🏜️', 'RJ': '🏖️', 'RN': '🦐', 
    'RS': '🧉', 'RO': '🪵', 'RR': '⛰️', 'SC': '⛵', 'SP': '🏙️', 
    'SE': '🦀', 'TO': '🌻'
}

# Ícones para as pautas, melhorando a legibilidade e o apelo visual na interface.
PAUTA_ICONS = {
    "Programas Sociais": "🤝", "Controle de Gastos": "💰", "Segurança Pública": "🛡️",
    "Desenvolvimento Sustentável": "🌳", "Pautas de Minorias e Direitos Humanos": "🌈",
    "Agronegócio": "🚜", "Reindustrialização": "🏭", "Reforma Tributária": "💸",
    "Educação e Saúde": "❤️", "Valores Tradicionais": "🙏", "Combate à Corrupção": "🧼",
    "Privatizações": "🏦", "Reforma Administrativa": "🏛️", "Infraestrutura e Logística": "🏗️",
    "Ampliação dos Direitos Trabalhistas": "✊", "Flexibilização das Leis Trabalhistas": "💼",
    "Tributação de Grandes Fortunas": "💎", "Fortalecimento de Estatais": "🏢",
    "Ciência e Tecnologia": "🔬", "Reforma Política": "🗳️", "Incentivo à Pequena e Média Empresa": "📈"
}

# Define o número de delegados (peso) de cada estado no colégio eleitoral. Baseado na soma de deputados federais e senadores.
DELEGADOS_MAP = {
    'SP':73, 'MG':56, 'RJ':49, 'BA':42, 'RS':34, 'PR':33, 'PE':28, 'CE':25, 
    'MA':21, 'GO':20, 'PA':20, 'SC':19, 'PB':15, 'ES':13, 'PI':13, 'AL':12, 
    'AC':11, 'AP':11, 'AM':11, 'DF':11, 'MT':11, 'MS':11, 'RN':11, 'RO':11, 
    'RR':11, 'SE':11, 'TO':11, 'FANTASMA':0
}

# Soma total de delegados, usado para calcular a maioria necessária para vencer (298).
TOTAL_DELEGADOS = sum(DELEGADOS_MAP.values())

# Banco de dados de candidatos pré-definidos, com todos os seus atributos para a simulação.
CANDIDATOS_PREDEFINIDOS = {
    # ESQUERDA
    "Lula (PT)": {
        "id": "Lula", "partido": "PT", "ideologia": "Esquerda", "posicao": "Moderado", "capital_politico": 10,
        "perfil": "Populista", "ponto_forte": "Carisma e Popularidade", "ponto_fraco": "Histórico de Polêmicas / Rejeição",
        "pautas": ["Programas Sociais", "Ampliação dos Direitos Trabalhistas", "Fortalecimento de Estatais", "Reindustrialização", "Educação e Saúde"],
        "genero": "Masculino", "etnia": "Pardo", "religiao": "Católico", "estado_natal": "PE", "regiao_natal": "Nordeste"
    },
    "Fernando Haddad (PT)": {
        "id": "Haddad", "partido": "PT", "ideologia": "Esquerda", "posicao": "Moderado", "capital_politico": 6,
        "perfil": "Técnico", "ponto_forte": "Experiência de Gestão", "ponto_fraco": "Baixa Popularidade / Frio",
        "pautas": ["Reforma Tributária", "Educação e Saúde", "Controle de Gastos", "Programas Sociais", "Ciência e Tecnologia"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "SP", "regiao_natal": "Sudeste"
    },
    "Guilherme Boulos (PSOL)": {
        "id": "Boulos", "partido": "PSOL", "ideologia": "Esquerda", "posicao": "Radical", "capital_politico": 5,
        "perfil": "Populista", "ponto_forte": "Carisma e Popularidade", "ponto_fraco": "Pouca Experiência / Novato",
        "pautas": ["Programas Sociais", "Pautas de Minorias e Direitos Humanos", "Desenvolvimento Sustentável", "Ampliação dos Direitos Trabalhistas", "Tributação de Grandes Fortunas"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Ateu/Agnóstico", "estado_natal": "SP", "regiao_natal": "Sudeste"
    },
    "Jones Manoel (PCB)": {
        "id": "JonesManoel", "partido": "PCB", "ideologia": "Esquerda", "posicao": "Radical", "capital_politico": 2,
        "perfil": "Populista", "ponto_forte": "Carisma e Popularidade", "ponto_fraco": "Pouca Experiência / Novato",
        "pautas": ["Tributação de Grandes Fortunas", "Ampliação dos Direitos Trabalhistas", "Fortalecimento de Estatais", "Programas Sociais", "Reforma Política"],
        "genero": "Masculino", "etnia": "Preto", "religiao": "Ateu/Agnóstico", "estado_natal": "PE", "regiao_natal": "Nordeste"
    },
    "Léo Péricles (UP)": {
        "id": "LeoPericles", "partido": "UP", "ideologia": "Esquerda", "posicao": "Radical", "capital_politico": 2,
        "perfil": "Populista", "ponto_forte": "Histórico Limpo / Anti-sistema", "ponto_fraco": "Pouca Experiência / Novato",
        "pautas": ["Programas Sociais", "Tributação de Grandes Fortunas", "Ampliação dos Direitos Trabalhistas", "Pautas de Minorias e Direitos Humanos", "Fortalecimento de Estatais"],
        "genero": "Masculino", "etnia": "Preto", "religiao": "Ateu/Agnóstico", "estado_natal": "MG", "regiao_natal": "Sudeste"
    },
    "Dilma Rousseff (PT)": {
        "id": "Dilma", "partido": "PT", "ideologia": "Esquerda", "posicao": "Radical", "capital_politico": 7,
        "perfil": "Técnico", "ponto_forte": "Experiência de Gestão", "ponto_fraco": "Histórico de Polêmicas / Rejeição",
        "pautas": ["Fortalecimento de Estatais", "Programas Sociais", "Reindustrialização", "Infraestrutura e Logística", "Educação e Saúde"],
        "genero": "Feminino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "MG", "regiao_natal": "Sudeste"
    },
    "Camilo Santana (PT)": {
        "id": "Camilo", "partido": "PT", "ideologia": "Esquerda", "posicao": "Moderado", "capital_politico": 5,
        "perfil": "Técnico", "ponto_forte": "Experiência de Gestão", "ponto_fraco": "Falta de Articulação / Isolado",
        "pautas": ["Educação e Saúde", "Programas Sociais", "Infraestrutura e Logística", "Ciência e Tecnologia", "Reindustrialização"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "CE", "regiao_natal": "Nordeste"
    },
    "Marina Silva (REDE)": {
        "id": "Marina", "partido": "REDE", "ideologia": "Esquerda", "posicao": "Moderado", "capital_politico": 6,
        "perfil": "Equilibrado", "ponto_forte": "Histórico Limpo / Anti-sistema", "ponto_fraco": "Falta de Articulação / Isolado",
        "pautas": ["Desenvolvimento Sustentável", "Pautas de Minorias e Direitos Humanos", "Combate à Corrupção", "Educação e Saúde", "Programas Sociais"],
        "genero": "Feminino", "etnia": "Pardo", "religiao": "Evangélico", "estado_natal": "AC", "regiao_natal": "Norte"
    },
    "Vera Lúcia (PSTU)": {
        "id": "VeraLucia", "partido": "PSTU", "ideologia": "Esquerda", "posicao": "Radical", "capital_politico": 1,
        "perfil": "Populista", "ponto_forte": "Histórico Limpo / Anti-sistema", "ponto_fraco": "Pouca Experiência / Novato",
        "pautas": ["Ampliação dos Direitos Trabalhistas", "Tributação de Grandes Fortunas", "Fortalecimento de Estatais", "Pautas de Minorias e Direitos Humanos", "Programas Sociais"],
        "genero": "Feminino", "etnia": "Preto", "religiao": "Ateu/Agnóstico", "estado_natal": "BA", "regiao_natal": "Nordeste"
    },

    # TERCEIRA VIA
    "Ciro Gomes (PDT)": {
        "id": "Ciro", "partido": "PDT", "ideologia": "Terceira Via", "posicao": "Moderado", "capital_politico": 7,
        "perfil": "Técnico", "ponto_forte": "Experiência de Gestão", "ponto_fraco": "Histórico de Polêmicas / Rejeição",
        "pautas": ["Reindustrialização", "Reforma Tributária", "Educação e Saúde", "Ciência e Tecnologia", "Reforma Política"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "CE", "regiao_natal": "Nordeste"
    },
    "Simone Tebet (MDB)": {
        "id": "Tebet", "partido": "MDB", "ideologia": "Terceira Via", "posicao": "Moderado", "capital_politico": 6,
        "perfil": "Equilibrado", "ponto_forte": "Forte Articulação Política", "ponto_fraco": "Baixa Popularidade / Frio",
        "pautas": ["Reforma Tributária", "Educação e Saúde", "Combate à Corrupção", "Reforma Administrativa", "Incentivo à Pequena e Média Empresa"],
        "genero": "Feminino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "MS", "regiao_natal": "Centro-Oeste"
    },
    "Geraldo Alckmin (PSB)": {
        "id": "Alckmin", "partido": "PSB", "ideologia": "Terceira Via", "posicao": "Moderado", "capital_politico": 6,
        "perfil": "Técnico", "ponto_forte": "Experiência de Gestão", "ponto_fraco": "Baixa Popularidade / Frio",
        "pautas": ["Controle de Gastos", "Reindustrialização", "Incentivo à Pequena e Média Empresa", "Educação e Saúde", "Reforma Tributária"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "SP", "regiao_natal": "Sudeste"
    },
    "Eduardo Leite (PSDB)": {
        "id": "Leite", "partido": "PSDB", "ideologia": "Terceira Via", "posicao": "Moderado", "capital_politico": 5,
        "perfil": "Equilibrado", "ponto_forte": "Experiência de Gestão", "ponto_fraco": "Baixa Popularidade / Frio",
        "pautas": ["Privatizações", "Reforma Administrativa", "Controle de Gastos", "Pautas de Minorias e Direitos Humanos", "Educação e Saúde"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "RS", "regiao_natal": "Sul"
    },
    "Tabata Amaral (PSB)": {
        "id": "Tabata", "partido": "PSB", "ideologia": "Terceira Via", "posicao": "Moderado", "capital_politico": 4,
        "perfil": "Técnico", "ponto_forte": "Histórico Limpo / Anti-sistema", "ponto_fraco": "Pouca Experiência / Novato",
        "pautas": ["Educação e Saúde", "Ciência e Tecnologia", "Incentivo à Pequena e Média Empresa", "Desenvolvimento Sustentável", "Reforma Política"],
        "genero": "Feminino", "etnia": "Pardo", "religiao": "Católico", "estado_natal": "SP", "regiao_natal": "Sudeste"
    },
    "Luciano Huck (IND)": {
        "id": "LucianoHuck", "partido": "CIDADANIA", "ideologia": "Terceira Via", "posicao": "Moderado", "capital_politico": 5,
        "perfil": "Populista", "ponto_forte": "Carisma e Popularidade", "ponto_fraco": "Pouca Experiência / Novato",
        "pautas": ["Educação e Saúde", "Incentivo à Pequena e Média Empresa", "Programas Sociais", "Desenvolvimento Sustentável", "Combate à Corrupção"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Judeu/Outra", "estado_natal": "SP", "regiao_natal": "Sudeste"
    },

    # DIREITA
    "Jair Bolsonaro (PL)": {
        "id": "JairBolsonaro", "partido": "PL", "ideologia": "Direita", "posicao": "Radical", "capital_politico": 10,
        "perfil": "Populista", "ponto_forte": "Carisma e Popularidade", "ponto_fraco": "Histórico de Polêmicas / Rejeição",
        "pautas": ["Valores Tradicionais", "Segurança Pública", "Agronegócio", "Flexibilização das Leis Trabalhistas", "Privatizações"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "SP", "regiao_natal": "Sudeste"
    },
    "Flávio Bolsonaro (PL)": {
        "id": "FlavioBolsonaro", "partido": "PL", "ideologia": "Direita", "posicao": "Radical", "capital_politico": 4,
        "perfil": "Populista", "ponto_forte": "Forte Articulação Política", "ponto_fraco": "Histórico de Polêmicas / Rejeição",
        "pautas": ["Segurança Pública", "Valores Tradicionais", "Flexibilização das Leis Trabalhistas", "Controle de Gastos", "Agronegócio"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "RJ", "regiao_natal": "Sudeste"
    },
    "Michelle Bolsonaro (PL)": {
        "id": "Michelle", "partido": "PL", "ideologia": "Direita", "posicao": "Radical", "capital_politico": 6,
        "perfil": "Populista", "ponto_forte": "Carisma e Popularidade", "ponto_fraco": "Pouca Experiência / Novato",
        "pautas": ["Valores Tradicionais", "Pautas de Minorias e Direitos Humanos", "Programas Sociais", "Segurança Pública", "Agronegócio"],
        "genero": "Feminino", "etnia": "Branco", "religiao": "Evangélico", "estado_natal": "DF", "regiao_natal": "Centro-Oeste"
    },
    "Tarcísio de Freitas (REP)": {
        "id": "Tarcisio", "partido": "REPUBLICANOS", "ideologia": "Direita", "posicao": "Moderado", "capital_politico": 8,
        "perfil": "Técnico", "ponto_forte": "Experiência de Gestão", "ponto_fraco": "Falta de Articulação / Isolado",
        "pautas": ["Infraestrutura e Logística", "Privatizações", "Controle de Gastos", "Reforma Administrativa", "Flexibilização das Leis Trabalhistas"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "RJ", "regiao_natal": "Sudeste"
    },
    "Nikolas Ferreira (PL)": {
        "id": "Nikolas", "partido": "PL", "ideologia": "Direita", "posicao": "Radical", "capital_politico": 5,
        "perfil": "Populista", "ponto_forte": "Carisma e Popularidade", "ponto_fraco": "Pouca Experiência / Novato",
        "pautas": ["Valores Tradicionais", "Segurança Pública", "Combate à Corrupção", "Flexibilização das Leis Trabalhistas", "Agronegócio"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Evangélico", "estado_natal": "MG", "regiao_natal": "Sudeste"
    },
    "Cleitinho Azevedo (REP)": {
        "id": "Cleitinho", "partido": "REPUBLICANOS", "ideologia": "Direita", "posicao": "Radical", "capital_politico": 5,
        "perfil": "Populista", "ponto_forte": "Carisma e Popularidade", "ponto_fraco": "Pouca Experiência / Novato",
        "pautas": ["Valores Tradicionais", "Combate à Corrupção", "Segurança Pública", "Incentivo à Pequena e Média Empresa", "Controle de Gastos"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Evangélico", "estado_natal": "MG", "regiao_natal": "Sudeste"
    },
    "Romeu Zema (NOVO)": {
        "id": "Zema", "partido": "NOVO", "ideologia": "Direita", "posicao": "Moderado", "capital_politico": 6,
        "perfil": "Técnico", "ponto_forte": "Experiência de Gestão", "ponto_fraco": "Falta de Articulação / Isolado",
        "pautas": ["Privatizações", "Controle de Gastos", "Reforma Administrativa", "Incentivo à Pequena e Média Empresa", "Flexibilização das Leis Trabalhistas"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "MG", "regiao_natal": "Sudeste"
    },
    "Ronaldo Caiado (UNIÃO)": {
        "id": "Caiado", "partido": "UNIÃO", "ideologia": "Direita", "posicao": "Radical", "capital_politico": 6,
        "perfil": "Populista", "ponto_forte": "Experiência de Gestão", "ponto_fraco": "Histórico de Polêmicas / Rejeição",
        "pautas": ["Agronegócio", "Segurança Pública", "Valores Tradicionais", "Flexibilização das Leis Trabalhistas", "Controle de Gastos"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "GO", "regiao_natal": "Centro-Oeste"
    },
    "Renan Santos (UNIÃO)": {
        "id": "RenanSantos", "partido": "UNIÃO", "ideologia": "Direita", "posicao": "Moderado", "capital_politico": 3,
        "perfil": "Técnico", "ponto_forte": "Histórico Limpo / Anti-sistema", "ponto_fraco": "Histórico de Polêmicas / Rejeição",
        "pautas": ["Reforma Administrativa", "Privatizações", "Controle de Gastos", "Combate à Corrupção", "Incentivo à Pequena e Média Empresa"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "SP", "regiao_natal": "Sudeste"
    },
    "Kim Kataguiri (UNIÃO)": {
        "id": "Kim", "partido": "UNIÃO", "ideologia": "Direita", "posicao": "Moderado", "capital_politico": 3,
        "perfil": "Técnico", "ponto_forte": "Histórico Limpo / Anti-sistema", "ponto_fraco": "Baixa Popularidade / Frio",
        "pautas": ["Reforma Administrativa", "Controle de Gastos", "Privatizações", "Combate à Corrupção", "Incentivo à Pequena e Média Empresa"],
        "genero": "Masculino", "etnia": "Amarelo", "religiao": "Ateu/Agnóstico", "estado_natal": "SP", "regiao_natal": "Sudeste"
    },
    "Sergio Moro (UNIÃO)": {
        "id": "Moro", "partido": "UNIÃO", "ideologia": "Direita", "posicao": "Moderado", "capital_politico": 6,
        "perfil": "Técnico", "ponto_forte": "Histórico Limpo / Anti-sistema", "ponto_fraco": "Histórico de Polêmicas / Rejeição",
        "pautas": ["Combate à Corrupção", "Segurança Pública", "Reforma Administrativa", "Controle de Gastos", "Privatizações"],
        "genero": "Masculino", "etnia": "Branco", "religiao": "Católico", "estado_natal": "PR", "regiao_natal": "Sul"
    },
    "Pablo Marçal (PRTB)": {
        "id": "PabloMarcal", "partido": "PRTB", "ideologia": "Direita", "posicao": "Radical", "capital_politico": 4,
        "perfil": "Populista", "ponto_forte": "Carisma e Popularidade", "ponto_fraco": "Histórico de Polêmicas / Rejeição",
        "pautas": ["Incentivo à Pequena e Média Empresa", "Valores Tradicionais", "Privatizações", "Combate à Corrupção", "Flexibilização das Leis Trabalhistas"],
        "genero": "Masculino", "etnia": "Pardo", "religiao": "Evangélico", "estado_natal": "GO", "regiao_natal": "Centro-Oeste"
    },
    "Enéas Carneiro (PRONA)": {
        "id": "Eneas", "partido": "PRTB", "ideologia": "Direita", "posicao": "Radical", "capital_politico": 6,
        "perfil": "Populista", "ponto_forte": "Carisma e Popularidade", "ponto_fraco": "Histórico de Polêmicas / Rejeição",
        "pautas": ["Fortalecimento de Estatais", "Ciência e Tecnologia", "Segurança Pública", "Reindustrialização", "Valores Tradicionais"],
        "genero": "Masculino", "etnia": "Pardo", "religiao": "Católico", "estado_natal": "AC", "regiao_natal": "Norte"
    },
    
    "Nenhum": {"id": "Nenhum", "partido": "", "ideologia": "Nenhum", "posicao": "Nenhum", "capital_politico": 0, "perfil": "Equilibrado", "ponto_forte": "N/A", "ponto_fraco": "N/A", "pautas": [], "genero": "N/A", "etnia": "N/A", "religiao": "N/A", "estado_natal": "N/A", "regiao_natal": "N/A"}
}

# Banco de dados com as características culturais e políticas de cada estado.
# Define as prioridades do eleitorado, pautas e ideologias que são rejeitadas.
# Para estados mais complexos (como SP, MG, RS), há uma divisão por sub-regiões com pesos diferentes.
ESTADOS_INFO = {
    'AC': {'historico': 'Direita', 'prioridades': ['Valores Tradicionais', 'Segurança Pública', 'Agronegócio', 'Controle de Gastos', 'Infraestrutura e Logística'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo', 'Secularismo / Ateísmo']},
    'AL': {'historico': 'Esquerda', 'prioridades': ['Valores Tradicionais', 'Programas Sociais', 'Segurança Pública', 'Educação e Saúde', 'Reforma Tributária'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Secularismo / Ateísmo']},
    'AP': {'historico': 'Swing (Esquerda)', 'prioridades': ['Programas Sociais', 'Desenvolvimento Sustentável', 'Reindustrialização', 'Educação e Saúde', 'Pautas de Minorias e Direitos Humanos'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Anarcocapitalismo']},
    'AM': {'historico': 'Swing (Direita)', 'prioridades': ['Valores Tradicionais', 'Desenvolvimento Sustentável', 'Reindustrialização', 'Infraestrutura e Logística', 'Segurança Pública'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Extrema-Esquerda']},
    'DF': {'historico': 'Swing (Direita)', 'prioridades': ['Segurança Pública', 'Reforma Administrativa', 'Combate à Corrupção', 'Controle de Gastos', 'Infraestrutura e Logística'], 'pautas_rejeitadas': ['Fortalecimento de Estatais', 'Tributação de Grandes Fortunas', 'Ampliação dos Direitos Trabalhistas'], 'ideologias_rejeitadas': ['Extrema-Esquerda', 'Estatismo Radical']},
    'ES': {'historico': 'Direita', 'prioridades': ['Valores Tradicionais', 'Segurança Pública', 'Controle de Gastos', 'Privatizações', 'Infraestrutura e Logística'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda', 'Secularismo / Ateísmo']},
    'GO': {'historico': 'Direita', 'prioridades': ['Valores Tradicionais', 'Agronegócio', 'Segurança Pública', 'Infraestrutura e Logística', 'Controle de Gastos'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo', 'Secularismo / Ateísmo']},
    'MA': {'historico': 'Esquerda', 'prioridades': ['Programas Sociais', 'Valores Tradicionais', 'Reindustrialização', 'Educação e Saúde', 'Pautas de Minorias e Direitos Humanos'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Secularismo / Ateísmo']},
    'MT': {'historico': 'Direita', 'prioridades': ['Agronegócio', 'Valores Tradicionais', 'Desenvolvimento Sustentável', 'Infraestrutura e Logística', 'Segurança Pública'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo', 'Secularismo / Ateísmo']},
    'MS': {'historico': 'Direita', 'prioridades': ['Valores Tradicionais', 'Segurança Pública', 'Agronegócio', 'Infraestrutura e Logística', 'Controle de Gastos'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos', 'Ampliação dos Direitos Trabalhistas'], 'ideologias_rejeitadas': ['Extrema-Esquerda', 'Secularismo / Ateísmo']},
    'PB': {'historico': 'Swing (Esquerda)', 'prioridades': ['Programas Sociais', 'Pautas de Minorias e Direitos Humanos', 'Educação e Saúde', 'Reindustrialização', 'Valores Tradicionais'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Conservadorismo Radical']},
    'PI': {'historico': 'Esquerda', 'prioridades': ['Programas Sociais', 'Valores Tradicionais', 'Pautas de Minorias e Direitos Humanos', 'Educação e Saúde', 'Reforma Tributária'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Secularismo / Ateísmo']},
    'RN': {'historico': 'Esquerda', 'prioridades': ['Programas Sociais', 'Educação e Saúde', 'Pautas de Minorias e Direitos Humanos', 'Reindustrialização', 'Ciência e Tecnologia'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Conservadorismo Radical']},
    'RO': {'historico': 'Direita', 'prioridades': ['Valores Tradicionais', 'Agronegócio', 'Segurança Pública', 'Infraestrutura e Logística', 'Desenvolvimento Sustentável'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo', 'Secularismo / Ateísmo']},
    'RR': {'historico': 'Direita', 'prioridades': ['Valores Tradicionais', 'Segurança Pública', 'Agronegócio', 'Infraestrutura e Logística', 'Controle de Gastos'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos', 'Ampliação dos Direitos Trabalhistas'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo', 'Secularismo / Ateísmo']},
    'SE': {'historico': 'Esquerda', 'prioridades': ['Valores Tradicionais', 'Programas Sociais', 'Reindustrialização', 'Educação e Saúde', 'Segurança Pública'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Secularismo / Ateísmo']},
    'TO': {'historico': 'Direita', 'prioridades': ['Valores Tradicionais', 'Agronegócio', 'Reindustrialização', 'Infraestrutura e Logística', 'Programas Sociais'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda', 'Secularismo / Ateísmo']},

    'RS': {
        'historico': 'Swing (Direita)',
        'subregioes': [
            {'nome': 'Metade Sul, Campanha e Litoral Sul', 'peso': 0.25, 'tendencia': 'Centro-Esquerda / Trabalhismo', 'prioridades': ['Programas Sociais', 'Infraestrutura e Logística', 'Ampliação dos Direitos Trabalhistas'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Anarcocapitalismo']},
            {'nome': 'Serra Gaúcha, Vales e Região Colonial', 'peso': 0.35, 'tendencia': 'Direita Seguro', 'prioridades': ['Incentivo à Pequena e Média Empresa', 'Valores Tradicionais', 'Controle de Gastos'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo', 'Secularismo / Ateísmo']},
            {'nome': 'Porto Alegre e Região Metropolitana', 'peso': 0.25, 'tendencia': 'Swing / Disputado', 'prioridades': ['Segurança Pública', 'Educação e Saúde', 'Desenvolvimento Sustentável'], 'pautas_rejeitadas': ['Valores Tradicionais', 'Privatizações'], 'ideologias_rejeitadas': ['Extrema-Direita', 'Extrema-Esquerda']},
            {'nome': 'Norte e Planalto', 'peso': 0.15, 'tendencia': 'Direita', 'prioridades': ['Agronegócio', 'Infraestrutura e Logística', 'Segurança Pública'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda', 'Estatismo Radical']}
        ]
    },
    'PE': {
        'historico': 'Swing (Esquerda)',
        'subregioes': [
            {'nome': 'Região Metropolitana do Recife (RMR)', 'peso': 0.42, 'tendencia': 'Esquerda / Centro-Esquerda', 'prioridades': ['Programas Sociais', 'Educação e Saúde', 'Pautas de Minorias e Direitos Humanos'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas'], 'ideologias_rejeitadas': ['Conservadorismo Radical', 'Neoliberalismo Radical']},
            {'nome': 'Agreste Pernambucano', 'peso': 0.23, 'tendencia': 'Swing / Centro-Direita', 'prioridades': ['Incentivo à Pequena e Média Empresa', 'Valores Tradicionais', 'Segurança Pública'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos'], 'ideologias_rejeitadas': ['Extrema-Esquerda', 'Secularismo / Ateísmo']},
            {'nome': 'Sertão do São Francisco', 'peso': 0.10, 'tendencia': 'Centro-Direita / Moderado', 'prioridades': ['Agronegócio', 'Infraestrutura e Logística', 'Incentivo à Pequena e Média Empresa'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda', 'Estatismo Radical']},
            {'nome': 'Sertão Central, Pajeú e Araripe', 'peso': 0.25, 'tendencia': 'Esquerda Seguro', 'prioridades': ['Programas Sociais', 'Educação e Saúde', 'Infraestrutura e Logística'], 'pautas_rejeitadas': ['Privatizações', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical']}
        ]
    },
    'PR': {
        'historico': 'Swing (Direita)',
        'subregioes': [
            {'nome': 'Curitiba e Região Metropolitana', 'peso': 0.32, 'tendencia': 'Direita / Centro-Direita', 'prioridades': ['Combate à Corrupção', 'Segurança Pública', 'Controle de Gastos'], 'pautas_rejeitadas': ['Ampliação dos Direitos Trabalhistas', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo']},
            {'nome': 'Norte do Paraná', 'peso': 0.22, 'tendencia': 'Direita Seguro', 'prioridades': ['Agronegócio', 'Incentivo à Pequena e Média Empresa', 'Valores Tradicionais'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos'], 'ideologias_rejeitadas': ['Extrema-Esquerda', 'Secularismo / Ateísmo']},
            {'nome': 'Oeste e Sudoeste', 'peso': 0.26, 'tendencia': 'Direita Seguro', 'prioridades': ['Agronegócio', 'Infraestrutura e Logística', 'Valores Tradicionais'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo', 'Secularismo / Ateísmo']},
            {'nome': 'Litoral, Vale do Ribeira e Centro-Sul', 'peso': 0.20, 'tendencia': 'Swing / Leve Esquerda', 'prioridades': ['Programas Sociais', 'Infraestrutura e Logística', 'Educação e Saúde'], 'pautas_rejeitadas': ['Privatizações', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical']}
        ]
    },
    'PA': {
        'historico': 'Swing (Direita)',
        'subregioes': [
            {'nome': 'Região Metropolitana de Belém e Nordeste Paraense', 'peso': 0.45, 'tendencia': 'Esquerda / Centro-Esquerda', 'prioridades': ['Desenvolvimento Sustentável', 'Programas Sociais', 'Educação e Saúde'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Conservadorismo Radical']},
            {'nome': 'Sul e Sudeste do Pará', 'peso': 0.35, 'tendencia': 'Direita / Conservador Radical', 'prioridades': ['Agronegócio', 'Segurança Pública', 'Infraestrutura e Logística'], 'pautas_rejeitadas': ['Desenvolvimento Sustentável', 'Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo', 'Estatismo Radical']},
            {'nome': 'Oeste Paraense e Calha do Tapajós', 'peso': 0.20, 'tendencia': 'Direita', 'prioridades': ['Infraestrutura e Logística', 'Agronegócio', 'Incentivo à Pequena e Média Empresa'], 'pautas_rejeitadas': ['Pautas de Minorias e Direitos Humanos', 'Tributação de Grandes Fortunas'], 'ideologias_rejeitadas': ['Extrema-Esquerda']}
        ]
    },
    'CE': {
        'historico': 'Swing (Esquerda)',
        'subregioes': [
            {'nome': 'Fortaleza e Região Metropolitana (RMF)', 'peso': 0.42, 'tendencia': 'Swing / Disputado', 'prioridades': ['Segurança Pública', 'Educação e Saúde', 'Reindustrialização'], 'pautas_rejeitadas': ['Privatizações', 'Valores Tradicionais'], 'ideologias_rejeitadas': ['Conservadorismo Radical', 'Neoliberalismo Radical']},
            {'nome': 'Região do Cariri', 'peso': 0.15, 'tendencia': 'Centro-Esquerda / Trabalhismo', 'prioridades': ['Educação e Saúde', 'Programas Sociais', 'Valores Tradicionais'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Secularismo / Ateísmo']},
            {'nome': 'Sertões Central, Inhamuns e Crateús', 'peso': 0.23, 'tendencia': 'Esquerda Seguro', 'prioridades': ['Programas Sociais', 'Educação e Saúde', 'Infraestrutura e Logística'], 'pautas_rejeitadas': ['Privatizações', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical']},
            {'nome': 'Zona Norte / Vale do Acaraú', 'peso': 0.20, 'tendencia': 'Centro-Esquerda / PDT-PT', 'prioridades': ['Educação e Saúde', 'Reindustrialização', 'Ciência e Tecnologia'], 'pautas_rejeitadas': ['Valores Tradicionais', 'Privatizações'], 'ideologias_rejeitadas': ['Conservadorismo Radical']}
        ]
    },
    'SC': {
        'historico': 'Direita',
        'subregioes': [
            {'nome': 'Vale do Itajaí e Norte Catarinense', 'peso': 0.40, 'tendencia': 'Direita Seguro', 'prioridades': ['Incentivo à Pequena e Média Empresa', 'Controle de Gastos', 'Valores Tradicionais'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo', 'Secularismo / Ateísmo']},
            {'nome': 'Oeste Catarinense', 'peso': 0.25, 'tendencia': 'Direita Seguro', 'prioridades': ['Agronegócio', 'Infraestrutura e Logística', 'Valores Tradicionais'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo']},
            {'nome': 'Florianópolis e Litoral Central', 'peso': 0.20, 'tendencia': 'Swing / Leve Progressista', 'prioridades': ['Desenvolvimento Sustentável', 'Ciência e Tecnologia', 'Educação e Saúde'], 'pautas_rejeitadas': ['Valores Tradicionais', 'Flexibilização das Leis Trabalhistas'], 'ideologias_rejeitadas': ['Conservadorismo Radical']},
            {'nome': 'Sul Catarinense e Planalto Serrano', 'peso': 0.15, 'tendencia': 'Direita', 'prioridades': ['Segurança Pública', 'Incentivo à Pequena e Média Empresa', 'Valores Tradicionais'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos'], 'ideologias_rejeitadas': ['Extrema-Esquerda']}
        ]
    },
    'MG': {
        'historico': 'Swing',
        'subregioes': [
            {'nome': 'RMBH e Central', 'peso': 0.35, 'tendencia': 'Swing / Disputado', 'prioridades': ['Segurança Pública', 'Educação e Saúde', 'Reindustrialização'], 'pautas_rejeitadas': ['Privatizações', 'Tributação de Grandes Fortunas'], 'ideologias_rejeitadas': ['Extrema-Esquerda', 'Extrema-Direita']},
            {'nome': 'Norte de Minas e Jequitinhonha', 'peso': 0.20, 'tendencia': 'Esquerda', 'prioridades': ['Programas Sociais', 'Educação e Saúde', 'Infraestrutura e Logística'], 'pautas_rejeitadas': ['Privatizações', 'Flexibilização das Leis Trabalhistas'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Secularismo / Ateísmo']},
            {'nome': 'Triângulo Mineiro e Alto Paranaíba', 'peso': 0.20, 'tendencia': 'Direita', 'prioridades': ['Agronegócio', 'Valores Tradicionais', 'Controle de Gastos'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo', 'Secularismo / Ateísmo']},
            {'nome': 'Sul de Minas e Zona da Mata', 'peso': 0.25, 'tendencia': 'Direita Moderada', 'prioridades': ['Agronegócio', 'Incentivo à Pequena e Média Empresa', 'Valores Tradicionais'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda']}
        ]
    },
    'SP': {
        'historico': 'Swing (Direita)',
        'subregioes': [
            {'nome': 'Capital e Grande SP', 'peso': 0.48, 'tendencia': 'Swing / Disputado', 'prioridades': ['Reindustrialização', 'Ciência e Tecnologia', 'Educação e Saúde'], 'pautas_rejeitadas': ['Valores Tradicionais', 'Agronegócio'], 'ideologias_rejeitadas': ['Extrema-Esquerda', 'Extrema-Direita']},
            {'nome': 'Interior / SP Caipira e Agro', 'peso': 0.42, 'tendencia': 'Direita Seguro', 'prioridades': ['Agronegócio', 'Incentivo à Pequena e Média Empresa', 'Controle de Gastos'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Programas Sociais'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo']},
            {'nome': 'Litoral Paulista', 'peso': 0.10, 'tendencia': 'Direita Moderada', 'prioridades': ['Segurança Pública', 'Infraestrutura e Logística'], 'pautas_rejeitadas': ['Fortalecimento de Estatais'], 'ideologias_rejeitadas': ['Extrema-Esquerda']}
        ]
    },
    'RJ': {
        'historico': 'Swing (Direita)',
        'subregioes': [
            {'nome': 'Capital Zona Sul e Centro', 'peso': 0.20, 'tendencia': 'Esquerda / Terceira Via', 'prioridades': ['Pautas de Minorias e Direitos Humanos', 'Desenvolvimento Sustentável', 'Educação e Saúde'], 'pautas_rejeitadas': ['Valores Tradicionais', 'Segurança Pública'], 'ideologias_rejeitadas': ['Extrema-Direita', 'Conservadorismo Radical']},
            {'nome': 'Baixada Fluminense e Zona Oeste', 'peso': 0.55, 'tendencia': 'Direita Seguro', 'prioridades': ['Segurança Pública', 'Valores Tradicionais', 'Programas Sociais'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Secularismo / Ateísmo'], 'ideologias_rejeitadas': ['Extrema-Esquerda']},
            {'nome': 'Interior, Norte Fluminense e Serrana', 'peso': 0.25, 'tendencia': 'Direita', 'prioridades': ['Agronegócio', 'Infraestrutura e Logística', 'Valores Tradicionais'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Pautas de Minorias e Direitos Humanos'], 'ideologias_rejeitadas': ['Extrema-Esquerda']}
        ]
    },
    'BA': {
        'historico': 'Esquerda',
        'subregioes': [
            {'nome': 'Salvador, Recôncavo e Litoral', 'peso': 0.45, 'tendencia': 'Esquerda Seguro', 'prioridades': ['Pautas de Minorias e Direitos Humanos', 'Programas Sociais', 'Reindustrialização'], 'pautas_rejeitadas': ['Privatizações', 'Valores Tradicionais'], 'ideologias_rejeitadas': ['Neoliberalismo Radical', 'Conservadorismo Radical']},
            {'nome': 'Oeste Baiano / Barreiras e Luis Eduardo Magalhães', 'peso': 0.25, 'tendencia': 'Direita Seguro', 'prioridades': ['Agronegócio', 'Desenvolvimento Sustentável', 'Infraestrutura e Logística'], 'pautas_rejeitadas': ['Tributação de Grandes Fortunas', 'Ampliação dos Direitos Trabalhistas'], 'ideologias_rejeitadas': ['Extrema-Esquerda / Comunismo']},
            {'nome': 'Sertão e Semiárido Baiano', 'peso': 0.30, 'tendencia': 'Esquerda', 'prioridades': ['Programas Sociais', 'Infraestrutura e Logística', 'Educação e Saúde'], 'pautas_rejeitadas': ['Privatizações', 'Controle de Gastos'], 'ideologias_rejeitadas': ['Neoliberalismo Radical']}
        ]
    }
}

# Estrutura de dados vazia, planejada para futuras expansões que possam incluir mais detalhes culturais.
ESTADOS_CULTURA = {}