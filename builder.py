import os
import json
import copy
import requests
import pandas as pd
import plotly.express as px
from data import (
    COLOR_MAP, CANDIDATOS_PREDEFINIDOS, ESTADOS_INFO, ESTADOS_CULTURA, 
    DELEGADOS_MAP, PISO_HISTORICO_ESTADOS, REGIAO_MAP, PAUTAS_OPOSTAS, 
    IDEOLOGIA_MAPA, PAUTAS_DISPONIVEIS, PARTIDOS_REGISTRADOS, 
    PARTIDOS_ESQUERDA, PARTIDOS_DIREITA, IDEOLOGIAS_DISPONIVEIS, 
    PAUTA_ICONS, TOTAL_DELEGADOS, PERFIS_DISPONIVEIS, 
    PONTOS_FORTES_DISPONIVEIS, PONTOS_FRACOS_DISPONIVEIS, ESTADOS_EMOJIS
)

GEOJSON_FILE = "brazil_states.json"
URL_GEOJSON = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"

def get_clean_geojson():
    """
    Busca o arquivo GeoJSON com as fronteiras dos estados brasileiros.
    Primeiro, tenta ler de um cache local (brazil_states.json).
    Se não encontrar ou falhar, baixa o arquivo da URL e o salva localmente para uso futuro.
    """
    if os.path.exists(GEOJSON_FILE):
        try:
            with open(GEOJSON_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass

    print("Baixando malha geográfica e criando cache local...")
    try:
        response = requests.get(URL_GEOJSON, timeout=10)
        geojson_data = response.json()
        with open(GEOJSON_FILE, "w", encoding="utf-8") as f:
            json.dump(geojson_data, f)
        return geojson_data
    except Exception as e:
        print(f"Erro ao baixar GeoJSON: {e}")
        return {"type": "FeatureCollection", "features": []}

def build_simulator_html():
    """
    Constrói o arquivo HTML completo do simulador.
    Esta função é o coração do builder: ela lê todos os dados Python, os serializa para JSON,
    e os injeta dentro de uma tag <script> em um grande template HTML.
    O resultado é um único arquivo .html que contém toda a lógica e dados,
    funcionando de forma independente no navegador.
    """
    raw_geojson = get_clean_geojson()
    geojson_brasil = copy.deepcopy(raw_geojson)

    # Define a lista de chaves de cores e adiciona "features fantasmas" ao GeoJSON. 
    # Isso é um truque para garantir que a escala de cores do Plotly
    # seja consistente e inclua todas as cores possíveis, mesmo que nenhuma delas esteja sendo usada no mapa no momento.
    color_keys = list(COLOR_MAP.keys())
    for i, cat in enumerate(color_keys):
        geojson_brasil['features'].append({
            "type": "Feature", 
            "properties": {"sigla": f"FANTASMA_{i}", "name": "Fantasma"},
            "geometry": {"type": "Polygon", "coordinates": [[[0, 0], [0, 0.01], [0.01, 0.01], [0, 0]]]}
        })

    # Serializa todos os dicionários e listas do Python para strings JSON.
    # Essas strings serão inseridas no HTML para serem lidas pelo JavaScript no front-end.
    json_data = f"""
    <script>
        const geojson_brasil = {json.dumps(geojson_brasil)};
        const color_map = {json.dumps(COLOR_MAP)};
        const candidatos_predefinidos = {json.dumps(CANDIDATOS_PREDEFINIDOS)};
        const estados_info = {json.dumps(ESTADOS_INFO)};
        const estados_emojis = {json.dumps(ESTADOS_EMOJIS)};
        const estados_cultura = {json.dumps(ESTADOS_CULTURA)};
        const delegados_map = {json.dumps(DELEGADOS_MAP)};
        const piso_historico_estados = {json.dumps(PISO_HISTORICO_ESTADOS)};
        const regiao_map = {json.dumps(REGIAO_MAP)};
        const pautas_opostas = {json.dumps(PAUTAS_OPOSTAS)};
        const ideologia_mapa = {json.dumps(IDEOLOGIA_MAPA)};
        const pautas_disponiveis = {json.dumps(PAUTAS_DISPONIVEIS)};
        const partidos_registrados = {json.dumps(PARTIDOS_REGISTRADOS)};
        const partidos_esquerda = {json.dumps(PARTIDOS_ESQUERDA)};
        const partidos_direita = {json.dumps(PARTIDOS_DIREITA)};
        const ideologias_disponiveis = {json.dumps(IDEOLOGIAS_DISPONIVEIS)};
        const perfis_disponiveis = {json.dumps(PERFIS_DISPONIVEIS)};
        const pontos_fortes_disponiveis = {json.dumps(PONTOS_FORTES_DISPONIVEIS)};
        const pontos_fracos_disponiveis = {json.dumps(PONTOS_FRACOS_DISPONIVEIS)};
        const PAUTA_ICONS = {json.dumps(PAUTA_ICONS)};
        const color_map_keys = {json.dumps(color_keys)};
        const TOTAL_DEL = {TOTAL_DELEGADOS};
    </script>
    """

    # O template HTML contém todo o CSS e JavaScript da aplicação.
    # A marcação "<!-- SCRIPT_DATA_INJECTION -->" é onde os dados JSON serão inseridos.
    html_template = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Simulador de Eleição por Colégio Eleitoral - Brasil</title>
    <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
    <!-- SCRIPT_DATA_INJECTION -->
    <style>
        :root {
            --bg-color: #ffffff;
            --surface-color: #ffffff;
            --text-color: #0f172a;
            --text-secondary-color: #64748b;
            --border-color: #e2e8f0;
            --card-border: #f1f5f9;
            --radius-unified: 16px;
            --radius-modal: 24px;
            --select-arrow: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%23475569'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' stroke-width='2' d='M19 9l-7 7-7-7'%3E%3C/path%3E%3C/svg%3E");
        }
        /* MODO ESCURO 100% PRETO E CINZAS NEUTROS (SEM AZULADOS) */
        html.dark-mode, body.dark-mode {
            --bg-color: #000000;
            --surface-color: #121212;
            --text-color: #f5f5f5;
            --text-secondary-color: #a3a3a3;
            --border-color: #262626;
            --card-border: #262626;
            --select-arrow: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%23a3a3a3'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' stroke-width='2' d='M19 9l-7 7-7-7'%3E%3C/path%3E%3C/svg%3E");
        }

        body { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; 
            margin: 0; background-color: var(--bg-color); color: var(--text-color);
            overflow-x: hidden; transition: background-color 0.3s, color 0.3s;
        }

        /* HEADER PRINCIPAL */
        .app-header {
            background: var(--surface-color);
            border-bottom: 1px solid var(--border-color);
            padding: 10px 30px; display: flex; justify-content: space-between; align-items: center;
            position: sticky; top: 0; z-index: 200; height: 44px;
        }
        .header-brand { display: flex; align-items: center; gap: 12px; }
        .brand-icon { font-size: 24px; }
        .brand-title { margin: 0; font-size: 18px; font-weight: 800; letter-spacing: -0.3px; }
        .brand-subtitle { font-size: 11px; font-weight: 600; color: var(--text-secondary-color); text-transform: uppercase; }
        .header-actions { display: flex; gap: 10px; }

        .svg-icon {
            width: 15px;
            height: 15px;
            fill: none;
            stroke: currentColor;
            stroke-width: 2;
            stroke-linecap: round;
            stroke-linejoin: round;
            display: inline-block;
            vertical-align: middle;
        }

        /* BOTÕES UNIFICADOS */
        .btn-nav, .btn-action {
            padding: 8px 18px;
            border-radius: var(--radius-unified);
            font-weight: 700;
            font-size: 13px;
            font-family: inherit;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 7px;
            transition: background-color 0.2s, transform 0.15s;
            border: none !important;
            outline: none;
            color: #ffffff !important;
            box-shadow: none !important;
        }

        .btn-nav:hover, .btn-action:hover {
            transform: translateY(-1px);
            filter: brightness(1.1);
        }

        .btn-nav:active, .btn-action:active {
            transform: translateY(0);
            filter: brightness(0.95);
        }

        .btn-action:disabled {
            opacity: 0.4 !important;
            cursor: not-allowed;
            transform: none !important;
        }

        #btn-dark-mode-head { background: #404040; }
        #btn-download-head { background: #0369a1; }
        #btn-history-head { background: #0f766e; }
        #btn-info { background: #334155; }

        .actions-bar { display: flex; justify-content: center; align-items: center; gap: 12px; padding: 10px 30px 20px 30px; flex-wrap: wrap; }
        
        .mode-toggle-group { display: flex; background: var(--surface-color); border: 1px solid var(--border-color); border-radius: var(--radius-unified); padding: 3px; }
        .btn-mode { 
            background: transparent; 
            color: var(--text-color) !important; 
            padding: 7px 16px !important; 
            border-radius: var(--radius-unified) !important; 
            font-size: 13px; 
            font-weight: 700; 
            cursor: pointer; 
            transition: all 0.2s; 
            border: none; 
            display: inline-flex; 
            align-items: center; 
            gap: 6px; 
        }
        .btn-mode.active { background: #1e40af !important; color: #ffffff !important; }

        #btn-simular { background: #047857; }
        #btn-reset { background: #b91c1c; }
        #btn-add-tv { background: #1d4ed8; }
        #btn-novo-cand { background: #6d28d9; }
        #btn-edit-cands { background: #0284c7; }

        /* CARDS CONTAINER */
        .cards-scroll-wrapper {
            width: 100%;
            overflow-x: auto;
            padding: 20px 0;
            box-sizing: border-box;
        }
        .cards-container { 
            display: flex; 
            justify-content: flex-start; 
            gap: 18px; 
            padding: 0 40px; 
            width: max-content; 
            margin: 0 auto; 
            box-sizing: border-box;
        }
        .candidate-card {
            flex: 0 0 300px;
            width: 300px;
            border: 1px solid var(--card-border);
            border-radius: var(--radius-unified);
            padding: 18px;
            box-shadow: none !important;
            display: flex; flex-direction: column;
            justify-content: space-between; position: relative;
            transition: transform 0.2s, background-color 0.3s;
            box-sizing: border-box;
        }

        .card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
        .card-header-title { font-weight: 800; font-size: 14px; display: flex; align-items: center; gap: 6px; }

        select, input[type="text"], input[type="number"] {
            width: 100%;
            height: 40px;
            padding: 8px 34px 8px 14px;
            border-radius: var(--radius-unified);
            border: 1px solid var(--border-color);
            font-size: 13px;
            font-weight: 600;
            background-color: transparent !important;
            color: var(--text-color) !important;
            box-sizing: border-box;
            outline: none;
            appearance: none;
            -webkit-appearance: none;
            -moz-appearance: none;
            background-image: var(--select-arrow);
            background-repeat: no-repeat;
            background-position: right 12px center;
            background-size: 16px;
            transition: border-color 0.2s;
        }
        input[type="text"], input[type="number"] {
            background-image: none !important;
            padding-right: 14px;
        }
        select:focus, input[type="text"]:focus, input[type="number"]:focus {
            border-color: #2563eb;
        }
        select option {
            background: var(--surface-color);
            color: var(--text-color);
        }

        .remove-slot-btn { 
            position: absolute; 
            top: 10px; right: 10px; 
            background: transparent; 
            color: #ef4444; 
            border: none; 
            cursor: pointer; 
            font-weight: 800; 
            padding: 4px;
            line-height: 1;
            display: flex; 
            align-items: center; 
            justify-content: center; 
            transition: transform 0.2s, color 0.2s;
        }
        .remove-slot-btn:hover { 
            color: #dc2626; 
            transform: scale(1.25); 
        }

        .metadata-list { list-style: none; padding: 0; margin: 10px 0; font-size: 12px; color: var(--text-secondary-color); }
        .metadata-list li { margin-bottom: 4px; }
        .metadata-list li strong { color: var(--text-color); }

        .pautas-pills { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
        .pauta-pill { 
            padding: 5px 10px; 
            border-radius: var(--radius-unified); 
            font-size: 11px; 
            font-weight: 600; 
            display: flex; 
            align-items: center; 
            gap: 4px; 
            border: 1px solid rgba(0,0,0,0.06);
        }
        .pauta-pill.apoiada { 
            background-color: rgba(16, 185, 129, 0.15) !important; 
            border-color: rgba(16, 185, 129, 0.3) !important; 
            color: #059669 !important; 
        }
        .pauta-pill.rejeitada { 
            background-color: rgba(220, 38, 38, 0.15) !important; 
            border-color: rgba(220, 38, 38, 0.3) !important; 
            color: #dc2626 !important; 
        }

        /* PLACAR STICKY COM 3X MAIS ESPAÇO PARA O CABEÇALHO */
        .scoreboard-sticky-container {
            position: sticky;
            top: 44px;
            z-index: 100;
            background: var(--bg-color);
            padding-top: 48px; 
            transition: background-color 0.3s;
            border-bottom: 1px solid var(--border-color);
        }

        /* CONTAINER DE RÓTULOS DOS CANDIDATOS SOBRE A BARRA */
        .track-labels-container {
            display: flex;
            align-items: flex-end;
            padding: 0 50px 8px 50px;
            max-width: 1600px;
            margin: 0 auto;
            min-height: 65px;
            box-sizing: border-box;
            position: relative;
        }

        .cand-bar-segment-label {
            display: flex;
            flex-direction: column;
            justify-content: flex-end;
            transition: width 0.4s ease;
            box-sizing: border-box;
            position: relative;
            overflow: visible; /* Garante que os textos centrais invadam os lados sem cortar */
        }

        .cand-bar-segment-label .nome {
            font-size: 13px;
            font-weight: 800;
            margin: 0 0 2px 0;
            white-space: nowrap; /* Impede a quebra de linha nas pontas e meios */
            line-height: 1.2;
            pointer-events: none;
        }

        .cand-bar-segment-label .votos {
            font-size: 34px;
            font-weight: 900;
            margin: 0;
            line-height: 1;
            white-space: nowrap;
        }

        /* ALINHAMENTOS PRECISOS */
        .cand-bar-segment-label.pos-left {
            align-items: flex-start;
            text-align: left;
        }
        .cand-bar-segment-label.pos-left .nome,
        .cand-bar-segment-label.pos-left .votos {
            text-align: left;
            position: relative;
            left: 0;
            transform: none;
        }

        .cand-bar-segment-label.pos-right {
            align-items: flex-end;
            text-align: right;
        }
        .cand-bar-segment-label.pos-right .nome,
        .cand-bar-segment-label.pos-right .votos {
            text-align: right;
            position: relative;
            left: auto;
            right: 0;
            transform: none;
        }

        .cand-bar-segment-label.pos-center {
            align-items: center;
            text-align: center;
        }
        .cand-bar-segment-label.pos-center .nome,
        .cand-bar-segment-label.pos-center .votos {
            text-align: center;
            position: relative;
            left: 50%;
            transform: translateX(-50%);
            width: max-content;
        }

        .container-barra { padding: 4px 50px 14px 50px; max-width: 1600px; margin: 0 auto; position: relative; }
        .barra-fundo { height: 32px; background: #e2e8f0; border-radius: var(--radius-unified); position: relative; width: 100%; overflow: hidden; display: flex; }
        .linha-vitoria { position: absolute; left: 50.168%; top: -4px; height: 40px; width: 4px; background: #0f172a; z-index: 10; border-radius: 2px; }

        .monte-carlo-panel { max-width: 1600px; margin: 10px auto 20px auto; padding: 18px 30px; background: var(--surface-color); border: 1px solid var(--border-color); border-radius: var(--radius-unified); display: none; transition: opacity 0.3s ease; }
        .mc-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 10px; }
        .mc-card { padding: 14px; border-radius: var(--radius-unified); background: var(--surface-color); border: 1px solid var(--border-color); text-align: center; }
        .mc-prob { font-size: 28px; font-weight: 900; }

        /* POP-UPS */
        .modal { 
            display: flex; 
            position: fixed; 
            z-index: 1000; 
            left: 0; top: 0; 
            width: 100%; height: 100%; 
            background-color: rgba(0, 0, 0, 0.75); 
            backdrop-filter: blur(4px); 
            align-items: center; justify-content: center; 
            opacity: 0; 
            visibility: hidden; 
            transition: opacity 0.25s ease, visibility 0.25s ease;
        }
        .modal.show { 
            opacity: 1; 
            visibility: visible;
        }
        .modal-content { 
            background-color: var(--surface-color); 
            margin: auto; 
            border-radius: var(--radius-modal); 
            width: 90%; 
            max-width: 620px; 
            max-height: 85vh; 
            border: 1px solid var(--border-color); 
            display: flex; 
            flex-direction: column; 
            overflow: hidden; 
            transform: scale(0.95) translateY(10px); 
            transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .modal.show .modal-content {
            transform: scale(1) translateY(0);
        }

        .modal-header { 
            padding: 16px 24px; 
            border-bottom: 1px solid var(--border-color); 
            display: flex; 
            justify-content: space-between; 
            align-items: center; 
            background: var(--surface-color); 
            position: sticky; 
            top: 0; 
            z-index: 10; 
            flex-shrink: 0;
        }
        .modal-header h2 { margin: 0; font-size: 18px; font-weight: 800; color: var(--text-color); display: flex; align-items: center; gap: 8px; }
        
        .close-button { 
            color: #ef4444; 
            font-size: 24px; 
            font-weight: 800; 
            cursor: pointer; 
            border: none; 
            background: transparent; 
            line-height: 1;
            transition: transform 0.2s, color 0.2s; 
            padding: 4px;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .close-button:hover { 
            color: #dc2626; 
            transform: scale(1.2); 
        }

        .modal-body { 
            padding: 20px 24px; 
            overflow-y: auto; 
            flex: 1; 
        }

        .modal-footer {
            padding: 14px 24px;
            border-top: 1px solid var(--border-color);
            background: var(--surface-color);
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-shrink: 0;
        }

        .btn-modal-green { background: #059669 !important; color: white !important; border: none !important; }
        .btn-modal-green:hover { background: #047857 !important; }
        .btn-modal-blue { background: #2563eb !important; color: white !important; border: none !important; }
        .btn-modal-blue:hover { background: #1d4ed8 !important; }

        .form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px 16px; }
        .field-full-width { grid-column: span 2; }
        label { display: block; margin-bottom: 5px; font-weight: 700; font-size: 11px; text-transform: uppercase; color: var(--text-secondary-color); }

        #pautas-container { border: 1px solid var(--border-color); padding: 12px; border-radius: var(--radius-unified); max-height: 220px; overflow-y: auto; background: transparent; }
        #pautas-checkboxes { display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; }
        .pauta-option { display: flex; align-items: center; gap: 8px; background: transparent; border: 1px solid var(--border-color); padding: 8px 12px; border-radius: var(--radius-unified); cursor: pointer; font-size: 12px; font-weight: 600; color: var(--text-color); }

        .state-stats-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 15px; }
        .stat-card { background: transparent; border: 1px solid var(--border-color); padding: 12px; border-radius: var(--radius-unified); display: flex; flex-direction: column; gap: 4px; }
        .stat-label { font-size: 11px; font-weight: 700; text-transform: uppercase; color: var(--text-secondary-color); }
        .stat-value { font-size: 20px; font-weight: 800; }

        .info-section { margin-bottom: 20px; padding-bottom: 15px; border-bottom: 1px solid var(--border-color); }
        .info-section:last-child { border-bottom: none; }
        .info-section h3 { margin-top: 0; font-size: 15px; color: #2563eb; display: flex; align-items: center; gap: 6px; }
        .info-section p, .info-section ul { margin: 6px 0; font-size: 13px; color: var(--text-color); }
        .info-section ul { padding-left: 20px; }
        .info-section li { margin-bottom: 6px; }

        /* LISTA DO HISTÓRICO - SEM EFEITO DE HOVER NO CARD */
        .history-list { display: flex; flex-direction: column; gap: 10px; }
        .history-item {
            padding: 14px 18px;
            border-radius: var(--radius-unified);
            border: 1px solid var(--border-color);
            background: var(--surface-color);
            display: flex;
            justify-content: space-between;
            align-items: center;
            cursor: default;
        }

        .map-outer-wrapper {
            display: flex;
            justify-content: center;
            align-items: center;
            width: 100%;
            margin: 0 auto;
            padding: 10px 0 30px 0;
        }
        #plotly_map {
            width: 100%;
            max-width: 1000px;
            height: 620px;
            margin: 0 auto;
        }
    </style>
</head>
<body>

<header class="app-header">
    <div class="header-brand">
        <span class="brand-icon">🗳️</span>
        <div class="brand-text">
            <h1 class="brand-title">Simulador Eleitoral</h1>
            <span class="brand-subtitle">Brasil • Colégio Eleitoral</span>
        </div>
    </div>
    <div class="header-actions">
        <button id="btn-dark-mode-head" class="btn-nav" onclick="toggleDarkMode()">
            <svg class="svg-icon" id="theme-icon" viewBox="0 0 24 24"><path d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/></svg>
            <span id="theme-text">Modo Escuro</span>
        </button>
        <button id="btn-download-head" class="btn-nav" onclick="downloadScreenshot()">
            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z"/><path d="M15 13a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
            <span>Baixar Tela</span>
        </button>
        <button id="btn-history-head" class="btn-nav" onclick="openHistoryModal()">
            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/><path d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/></svg>
            <span>Histórico</span>
        </button>
        <button id="btn-info" class="btn-nav" onclick="openInfoModal()">
            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
            <span>Informações</span>
        </button>
    </div>
</header>

<div id="capture-area">
    <div class="cards-scroll-wrapper">
        <div class="cards-container" id="cards-container"></div>
    </div>

    <div class="actions-bar">
        <div class="mode-toggle-group">
            <button id="btn-mode-simple" class="btn-mode active" onclick="setSimulationMode('simple')">
                <svg class="svg-icon" viewBox="0 0 24 24"><path d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
                <span>Simulação Simples</span>
            </button>
            <button id="btn-mode-complex" class="btn-mode" onclick="setSimulationMode('complex')">
                <svg class="svg-icon" viewBox="0 0 24 24"><path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"/></svg>
                <span>Simulação Complexa</span>
            </button>
        </div>
        <button id="btn-simular" class="btn-action" onclick="runSimulation()" disabled>
            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/></svg>
            <span>Simular Eleição</span>
        </button>
        <button id="btn-reset" class="btn-action" onclick="resetSimulation()" style="display: none;">
            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
            <span>Apagar Simulação</span>
        </button>
        <button id="btn-add-tv" class="btn-action" onclick="addThirdWaySlot()">
            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M12 4v16m8-8H4"/></svg>
            <span>Adicionar Terceira Via</span>
        </button>
        <button id="btn-novo-cand" class="btn-action" onclick="openNewCandidateModal()">
            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z"/></svg>
            <span>Criar Candidato</span>
        </button>
        <button id="btn-edit-cands" class="btn-action" onclick="openManageCandidatesModal()" style="display: none;">
            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/></svg>
            <span>Editar candidatos criados</span>
        </button>
    </div>

    <!-- PAINEL MONTE CARLO -->
    <div id="mc-panel" class="monte-carlo-panel">
        <h3 style="margin:0 0 5px 0; font-size:16px;">Resultado Monte Carlo (1.000 Rodadas)</h3>
        <span style="font-size:12px; color:var(--text-secondary-color);">Probabilidade de vitória no Colégio Eleitoral (Maioria de 298 delegados):</span>
        <div id="mc-grid" class="mc-grid"></div>
    </div>

    <!-- PLACAR E BARRA DE DELEGADOS FIXOS AO ROLAR -->
    <div class="scoreboard-sticky-container">
        <div class="track-labels-container" id="track-labels-dinamico"></div>

        <div class="container-barra">
            <div class="barra-fundo" id="barra-resultado"></div>
            <div class="linha-vitoria"></div>
            <p style="text-align:center; font-size:11px; font-weight:bold; margin-top:10px; margin-bottom:5px;">298 DELEGADOS NECESSÁRIOS PARA VENCER</p>
        </div>
    </div>

    <!-- CONTAINER DO MAPA -->
    <div class="map-outer-wrapper">
        <div id="plotly_map"></div>
    </div>
</div>

<!-- MODAL GERENCIAR CANDIDATOS CRIADOS -->
<div id="manageCandidatesModal" class="modal">
    <div class="modal-content" style="max-width: 720px; width: 95%;">
        <div class="modal-header">
            <h2>👥 Candidatos Criados</h2>
            <button class="close-button" onclick="closeManageCandidatesModal()">
                <svg class="svg-icon" style="width:20px; height:20px;" viewBox="0 0 24 24"><path d="M6 18L18 6M6 6l12 12"/></svg>
            </button>
        </div>
        <div class="modal-body">
            <div id="custom-candidates-list" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 14px;"></div>
        </div>
    </div>
</div>

<!-- MODAL HISTÓRICO DE ELEIÇÕES -->
<div id="historyModal" class="modal">
    <div class="modal-content" style="max-width: 680px;">
        <div class="modal-header">
            <h2>📜 Histórico de Simulações</h2>
            <button class="close-button" onclick="closeHistoryModal()">
                <svg class="svg-icon" style="width:20px; height:20px;" viewBox="0 0 24 24"><path d="M6 18L18 6M6 6l12 12"/></svg>
            </button>
        </div>
        <div class="modal-body">
            <div id="history-container" class="history-list"></div>
        </div>
    </div>
</div>

<!-- MODAL ESTADO COM EMOJIS E PÍLULAS ESTILIZADAS -->
<div id="stateModal" class="modal">
    <div class="modal-content">
        <div class="modal-header">
            <h2 id="modalStateName">Detalhes do Estado</h2>
            <button class="close-button" onclick="closeModal()">
                <svg class="svg-icon" style="width:20px; height:20px;" viewBox="0 0 24 24"><path d="M6 18L18 6M6 6l12 12"/></svg>
            </button>
        </div>
        <div class="modal-body">
            <div class="state-stats-grid">
                <div class="stat-card">
                    <span class="stat-label">Delegados no Colégio</span>
                    <span class="stat-value" id="modalDelegados">0</span>
                </div>
                <div class="stat-card">
                    <span class="stat-label">Tendência Histórica</span>
                    <span class="stat-value" id="modalHistorico" style="font-size:14px;">-</span>
                </div>
            </div>
            <div style="margin-top: 15px;">
                <h5 style="margin-bottom: 6px;">Prioridades do Eleitorado (Apoiadas)</h5>
                <div class="pautas-pills" id="modalPrioridadesPills"></div>
            </div>
            <div style="margin-top: 15px;">
                <h5 style="margin-bottom: 6px;">Pautas e Ideologias Rejeitadas</h5>
                <div class="pautas-pills" id="modalRejeicoesPills"></div>
            </div>
        </div>
    </div>
</div>

<!-- MODAL NOVO CANDIDATO -->
<div id="newCandidateModal" class="modal">
    <div class="modal-content" style="max-width: 680px;">
        <div class="modal-header">
            <h2>👤 Criar Novo Candidato</h2>
            <button class="close-button" onclick="closeNewCandidateModal()">
                <svg class="svg-icon" style="width:20px; height:20px;" viewBox="0 0 24 24"><path d="M6 18L18 6M6 6l12 12"/></svg>
            </button>
        </div>
        <div class="modal-body">
            <form id="form-novo-candidato" onsubmit="addNewCandidate(event)">
                <div class="form-grid">
                    <div><label for="cand-nome">Nome do Candidato:</label><input type="text" id="cand-nome" placeholder="Ex: Nome do Candidato" required></div>
                    <div><label for="cand-partido">Partido:</label><select id="cand-partido" required></select></div>
                    <div><label for="cand-ideologia">Ideologia:</label><select id="cand-ideologia" required></select></div>
                    <div><label for="cand-posicao">Posicionamento:</label><select id="cand-posicao" required><option value="Moderado">Moderado</option><option value="Radical">Radical</option></select></div>
                    <div><label for="cand-perfil">Perfil do Candidato:</label><select id="cand-perfil" required></select></div>
                    <div><label for="cand-capital">Capital Político (1 a 10):</label><input type="number" id="cand-capital" min="1" max="10" value="5" required></div>
                    <div><label for="cand-forte">Ponto Mais Forte:</label><select id="cand-forte" required></select></div>
                    <div><label for="cand-fraco">Ponto Mais Fraco:</label><select id="cand-fraco" required></select></div>
                    <div><label for="cand-genero">Gênero:</label><select id="cand-genero"><option>Masculino</option><option>Feminino</option><option>Outro</option></select></div>
                    <div><label for="cand-etnia">Etnia:</label><select id="cand-etnia" required><option>Branco</option><option>Pardo</option><option>Preto</option><option>Amarelo</option><option>Indígena</option></select></div>
                    <div><label for="cand-religiao">Religião:</label><select id="cand-religiao" required><option>Católico</option><option>Evangélico</option><option>Budismo</option><option>Espírita</option><option>Matriz Africana</option><option>Judeu</option><option>Ateu/Agnóstico</option><option>Outra</option></select></div>
                    <div><label for="cand-estado-natal">Estado Natal:</label><select id="cand-estado-natal" required></select></div>
                </div>
                <div style="margin-top: 15px;">
                    <label>Pautas Principais (escolha de 3 a 5):</label>
                    <div id="pautas-container">
                        <div id="pautas-checkboxes"></div>
                    </div>
                </div>
            </form>
        </div>
        <div class="modal-footer" style="justify-content: flex-end;">
            <button type="button" onclick="document.getElementById('form-novo-candidato').requestSubmit()" class="btn-action btn-modal-green">
                <svg class="svg-icon" viewBox="0 0 24 24"><path d="M5 13l4 4L19 7"/></svg>
                <span>Salvar Candidato</span>
            </button>
        </div>
    </div>
</div>

<!-- MODAL CONJUNTURA (EM ETAPAS) -->
<div id="modalConjuntura" class="modal">
    <div class="modal-content" style="max-width: 900px; width: 95%;">
        <div class="modal-header">
            <h2>⚙️ Conjuntura Política e Eventos de Campanha</h2>
            <button class="close-button" onclick="closeConjunturaModal()">
                <svg class="svg-icon" style="width:20px; height:20px;" viewBox="0 0 24 24"><path d="M6 18L18 6M6 6l12 12"/></svg>
            </button>
        </div>
        
        <div id="conjuntura-step-1" class="modal-body">
            <h3 style="font-size:15px; margin-top:0; margin-bottom:15px; color:var(--text-color); font-weight:800;">1. Situação Geral do País</h3>
            <div class="form-grid">
                <div>
                    <label>Avaliação do Governo:</label>
                    <select id="macro-avaliacao">
                        <option value="otimo_bom">Ótimo / Bom (Aprovação Alta)</option>
                        <option value="regular" selected>Regular / Neutro</option>
                        <option value="ruim_pessimo">Ruim / Péssimo (Rejeição Alta)</option>
                    </select>
                </div>
                <div>
                    <label>Situação Econômica:</label>
                    <select id="macro-economia">
                        <option value="alta">Economia em Alta / Crescimento</option>
                        <option value="neutra" selected>Economia Estável / Neutra</option>
                        <option value="crise">Crise Econômica / Recessão</option>
                    </select>
                </div>
                <div>
                    <label>Inflação e Custo de Vida:</label>
                    <select id="macro-inflacao">
                        <option value="baixa">Inflação Controlada</option>
                        <option value="neutra" selected>Inflação Moderada</option>
                        <option value="alta">Inflação Alta / Custo de Vida Elevado</option>
                    </select>
                </div>
                <div>
                    <label>Segurança Pública:</label>
                    <select id="macro-seguranca">
                        <option value="crise">Crise Grave de Segurança</option>
                        <option value="neutra" selected>Situação Normal</option>
                        <option value="pacificado">Avanço na Pacificação</option>
                    </select>
                </div>
                <div>
                    <label>Ambiente Político:</label>
                    <select id="macro-polarizacao">
                        <option value="alta" selected>Hiperpolarizado (Voto Útil Forte)</option>
                        <option value="media">Polarização Moderada</option>
                        <option value="baixa">Abertura a Novas Ideias / Terceira Via</option>
                    </select>
                </div>
                <div>
                    <label>Apoio / Ingerência Externa:</label>
                    <select id="macro-interferencia">
                        <option value="nenhuma" selected>Neutra / Sem Interferência</option>
                        <option value="pacifico_esq">Apoio Pacífico à Esquerda (+3.5 pts Esquerda)</option>
                        <option value="pacifico_dir">Apoio Pacífico à Direita (+3.5 pts Direita)</option>
                        <option value="pacifico_ambos">Apoio Pacífico a Ambos (Neutro / Se Anula)</option>
                        <option value="agressivo_esq">Ataque / Pressão Hostil à Esquerda (+4.0 pts Direita / Rebote)</option>
                        <option value="agressivo_dir">Ataque / Pressão Hostil à Direita (+4.0 pts Esquerda / Rebote)</option>
                        <option value="agressivo_ambos">Interferência Hostil Geral (Neutro / Se Anula)</option>
                    </select>
                </div>
            </div>
        </div>

        <div id="conjuntura-step-2" class="modal-body" style="display: none;">
            <h3 style="font-size:15px; margin-top:0; margin-bottom:15px; color:var(--text-color); font-weight:800;">2. Informações e Eventos dos Candidatos</h3>
            <div id="candidates-events-container" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 14px;"></div>
        </div>

        <div class="modal-footer">
            <div id="footer-step-1" style="width: 100%; display: flex; justify-content: flex-end;">
                <button onclick="goToConjunturaStep(2)" class="btn-action btn-modal-green">
                    <span>Salvar e ir para informações dos candidatos</span>
                    <svg class="svg-icon" viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg>
                </button>
            </div>
            <div id="footer-step-2" style="width: 100%; display: none; justify-content: space-between; align-items: center;">
                <button onclick="goToConjunturaStep(1)" class="btn-action btn-modal-blue">
                    <svg class="svg-icon" viewBox="0 0 24 24"><path d="M15 19l-7-7 7-7"/></svg>
                    <span>Voltar ao Cenário Nacional</span>
                </button>
                <button onclick="saveConjunturaAndSimulate()" class="btn-action btn-modal-green">
                    <svg class="svg-icon" viewBox="0 0 24 24"><path d="M5 13l4 4L19 7"/></svg>
                    <span>Salvar e Simular Eleição</span>
                </button>
            </div>
        </div>
    </div>
</div>

<!-- MODAL INFO EXPLICATIVO -->
<div id="infoModal" class="modal">
    <div class="modal-content" style="max-width: 850px; width: 95%;">
        <div class="modal-header">
            <h2>ℹ️ Manual e Modelo Matemático do Simulador</h2>
            <button class="close-button" onclick="closeInfoModal()">
                <svg class="svg-icon" style="width:20px; height:20px;" viewBox="0 0 24 24"><path d="M6 18L18 6M6 6l12 12"/></svg>
            </button>
        </div>
        <div class="modal-body" style="line-height: 1.6; font-size: 13px;">
            <div class="state-stats-grid">
                <div class="stat-card">
                    <span class="stat-label">Total de Delegados da União</span>
                    <span class="stat-value">594</span>
                </div>
                <div class="stat-card">
                    <span class="stat-label">Maioria Necessária p/ Vitória</span>
                    <span class="stat-value">298</span>
                </div>
            </div>

            <div class="info-section">
                <h3>1. O Colégio Eleitoral e a Regra Vencedor Leva Tudo (Winner-Take-All)</h3>
                <p>O simulador projeta um modelo presidencialista baseado em um <strong>Colégio Eleitoral de 594 delegados</strong>:</p>
                <ul>
                    <li><strong>Composição Proporcional:</strong> O total de delegados de cada estado equivale à soma de seus parlamentares federais (<strong>513 Deputados Federais + 81 Senadores</strong>, sendo 3 senadores por UF).</li>
                    <li><strong>Origem das Bancadas:</strong> São Paulo possui <strong>73 delegados</strong>, Minas Gerais possui <strong>56</strong>, Rio de Janeiro possui <strong>49</strong>, Bahia possui <strong>42</strong>, até o piso mínimo de <strong>11 delegados</strong>.</li>
                    <li><strong>Regra Winner-Take-All:</strong> O candidato mais votado em uma UF arremata 100% dos seus delegados.</li>
                    <li><strong>Condição de Vitória:</strong> Quem alcançar primeiro <strong>298 delegados</strong> (50% + 1) vence.</li>
                </ul>
            </div>

            <div class="info-section">
                <h3>2. Algoritmo de Afinidade Eleitoral e Pesos (Simulação Simples)</h3>
                <p>A pontuação final deriva de:</p>
                <ul>
                    <li><strong>Piso Histórico (2010-2022):</strong> Fixa a âncora de cada estado.</li>
                    <li><strong>Pautas Convergentes (+4.0 pts):</strong> Bônus de afinidade com o estado.</li>
                    <li><strong>Pautas Rejeitadas (-5.0 pts):</strong> Penalidade de rejeição local.</li>
                    <li><strong>Rejeição Ideológica (-7.0 pts):</strong> Penalidade para radicais (50% menor para Equilibrados em Swing States).</li>
                    <li><strong>Perfil do Candidato (+3.5 pts / +2.0 pts):</strong> Vantagem para Populistas, Técnicos e Equilibrados.</li>
                    <li><strong>Pontos Fortes e Fracos (+3.0 a -3.5 pts):</strong> Modificadores táticos.</li>
                    <li><strong>Regionalismo:</strong> Estado Natal (+10.0 pts), Região Natal (+3.5 pts).</li>
                    <li><strong>Efeito Barômetro de MG:</strong> Até +5.0 pts de momentum aos Swing States.</li>
                </ul>
            </div>

            <div class="info-section">
                <h3>3. Modelo Estocástico de Monte Carlo e Simulação Complexa</h3>
                <p>O método de <strong>Monte Carlo</strong> simula 1.000 eleições completas e independentes sob condições de incerteza estatística:</p>
                <ul>
                    <li><strong>Geração Gaussiana (Transformação de Box-Muller):</strong> A cada rodada, o algoritmo introduz variações estocásticas normais:
                        <br>1. <i>Choque de Onda Nacional:</i> Flutuação macro de humor do eleitorado (média 0, desvio padrão 2.5).
                        <br>2. <i>Volatilidade Própria do Candidato:</i> Candidatos em primeira eleição ou herdeiros de oposição possuem maior amplitude de desvio (desvio 3.5), enquanto veteranos possuem estabilidade maior (desvio 1.5).
                        <br>3. <i>Erro Amostral Estadual:</i> Variação aleatória local em cada um dos 27 estados (desvio 2.0).
                    </li>
                    <li><strong>Probabilidade de Vitória (%):</strong> Mede a frequência relativa em que o candidato atingiu ou superou os 298 delegados em 1.000 eleições simuladas.</li>
                    <li><strong>Valor Esperado e Quota Hare-Niemeyer:</strong> A média de delegados obtida nas 1.000 iterações é processada pelo método do maior resto (Hare-Niemeyer) para garantir que a soma dos delegados médios de todos os participantes resulte exatamente no total de 594 delegados da União.</li>
                    <li><strong>Mapeamento por Gradiente de Certeza:</strong> Estados com mais de 80% de vitórias para um candidato são pintados no tom forte/escuro; entre 60% e 80% no tom médio; acima de 50% no tom claro; e empates exatos de 50.0% permanecem em cinza (Toss-up).</li>
                </ul>
            </div>
        </div>
    </div>
</div>

<script>
    const PALETA_ESQUERDA = ['#dc2626', '#f97316', '#e11d48', '#b91c1c'];
    const PALETA_DIREITA = ['#1d4ed8', '#0284c7', '#4338ca', '#0369a1'];
    const PALETA_TERCEIRA_VIA = ['#059669', '#7c3aed', '#d97706', '#db2777', '#0891b2', '#4f46e5'];

    const SHADES_MAP = {
        '#dc2626': { forte: '#dc2626', medio: '#f87171', claro: '#fecaca' },
        '#f97316': { forte: '#f97316', medio: '#fb923c', claro: '#ffedd5' },
        '#e11d48': { forte: '#e11d48', medio: '#fb7185', claro: '#ffe4e6' },
        '#b91c1c': { forte: '#b91c1c', medio: '#ef4444', claro: '#fee2e2' },

        '#1d4ed8': { forte: '#1d4ed8', medio: '#60a5fa', claro: '#dbeafe' },
        '#0284c7': { forte: '#0284c7', medio: '#38bdf8', claro: '#e0f2fe' },
        '#4338ca': { forte: '#4338ca', medio: '#818cf8', claro: '#e0e7ff' },
        '#0369a1': { forte: '#0369a1', medio: '#0ea5e9', claro: '#bae6fd' },

        '#059669': { forte: '#059669', medio: '#34d399', claro: '#d1fae5' },
        '#7c3aed': { forte: '#7c3aed', medio: '#a78bfa', claro: '#ede9fe' },
        '#d97706': { forte: '#d97706', medio: '#fbbf24', claro: '#fef3c7' },
        '#db2777': { forte: '#db2777', medio: '#f472b6', claro: '#fce7f3' },
        '#0891b2': { forte: '#0891b2', medio: '#22d3ee', claro: '#cffafe' },
        '#4f46e5': { forte: '#4f46e5', medio: '#6366f1', claro: '#e0e7ff' }
    };

    let modoSimulacao = 'simple';
    let conjunturaPais = { economia: 'neutra', inflacao: 'neutra', seguranca: 'neutra', polarizacao: 'alta', interferencia: 'nenhuma', avaliacao: 'regular' };
    let conjunturaCandidatos = {};
    let currentResultMap = null;
    let historicoSimulacoes = [];
    let candidatos_customizados = [];
    let editingCandidateOriginalKey = null;

    let slotsAtivos = [
        { id: 'slot-0', tipo: 'Esquerda', candNome: '' },
        { id: 'slot-1', tipo: 'Direita', candNome: '' }
    ];
    let slotCounter = 2;

    function randomGaussian(mean = 0, stdev = 1) {
        const u1 = 1.0 - Math.random();
        const u2 = 1.0 - Math.random();
        const z0 = Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
        return z0 * stdev + mean;
    }

    function getCandidateAssignedColor(cand, indexInList) {
        if (!cand) return '#94a3b8';
        
        let countSameIdeologyBefore = 0;
        for (let i = 0; i < indexInList; i++) {
            const slot = slotsAtivos[i];
            if (slot && slot.candNome && candidatos_predefinidos[slot.candNome]) {
                if (candidatos_predefinidos[slot.candNome].ideologia === cand.ideologia) {
                    countSameIdeologyBefore++;
                }
            }
        }

        if (cand.ideologia === 'Esquerda') {
            return PALETA_ESQUERDA[countSameIdeologyBefore % PALETA_ESQUERDA.length];
        } else if (cand.ideologia === 'Direita') {
            return PALETA_DIREITA[countSameIdeologyBefore % PALETA_DIREITA.length];
        } else {
            return PALETA_TERCEIRA_VIA[countSameIdeologyBefore % PALETA_TERCEIRA_VIA.length];
        }
    }

    function getGradientColorForWinner(baseColor, level) {
        const shades = SHADES_MAP[baseColor];
        if (shades) {
            if (level === 'forte') return shades.forte;
            if (level === 'medio') return shades.medio;
            return shades.claro;
        }
        return baseColor;
    }

    function createMapTraces(resultMap = null) {
        const traces = [];
        const isDark = document.documentElement.classList.contains('dark-mode');
        const borderColor = isDark ? '#262626' : '#ffffff';

        if (!resultMap) {
            traces.push({
                type: 'choropleth',
                geojson: geojson_brasil,
                locations: Object.keys(delegados_map).filter(uf => uf !== 'FANTASMA'),
                featureidkey: 'properties.sigla',
                z: Object.keys(delegados_map).filter(uf => uf !== 'FANTASMA').map(() => 1),
                colorscale: [[0, '#c0c0c0'], [1, '#c0c0c0']],
                showscale: false,
                hoverinfo: 'text',
                text: Object.keys(delegados_map).filter(uf => uf !== 'FANTASMA').map(uf => `<b>${uf}</b><br>Delegados: ${delegados_map[uf]}`),
                marker: { line: { color: borderColor, width: 1 } }
            });
            return traces;
        }

        const colorGroups = {};
        for (const [uf, data] of resultMap.entries()) {
            const hexColor = data.cor || '#c0c0c0';
            if (!colorGroups[hexColor]) colorGroups[hexColor] = { ufs: [], texts: [] };
            colorGroups[hexColor].ufs.push(uf);
            colorGroups[hexColor].texts.push(`<b>${uf}</b><br>Vencedor: ${data.candidato}<br>Delegados: ${data.delegados}<br>Margem/Prob: ${data.margem}`);
        }

        for (const [hexColor, group] of Object.entries(colorGroups)) {
            traces.push({
                type: 'choropleth',
                geojson: geojson_brasil,
                locations: group.ufs,
                featureidkey: 'properties.sigla',
                z: group.ufs.map(() => 1),
                colorscale: [[0, hexColor], [1, hexColor]],
                showscale: false,
                name: hexColor,
                hoverinfo: 'text',
                text: group.texts,
                marker: { line: { color: borderColor, width: 1 } }
            });
        }

        return traces;
    }

    function renderMap(resultMap = null) {
        currentResultMap = resultMap;
        const mapDiv = document.getElementById('plotly_map');
        if (!mapDiv || typeof Plotly === 'undefined') return;

        const traces = createMapTraces(resultMap);
        const isDark = document.documentElement.classList.contains('dark-mode');

        const layout = {
            margin: { t: 0, b: 0, l: 0, r: 0 },
            height: 620,
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            showlegend: false,
            geo: { fitbounds: 'locations', visible: false, bgcolor: 'rgba(0,0,0,0)' },
            hoverlabel: {
                bgcolor: isDark ? '#121212' : '#ffffff',
                font: { color: isDark ? '#f5f5f5' : '#1c1c1e', family: 'sans-serif' },
                bordercolor: isDark ? '#262626' : '#d1d1d6'
            }
        };

        const config = { responsive: true, displayModeBar: false };

        Plotly.react('plotly_map', traces, layout, config).then(() => {
            Plotly.Plots.resize('plotly_map');
            const plotDiv = document.getElementById('plotly_map');
            if (plotDiv && plotDiv.removeAllListeners) {
                plotDiv.removeAllListeners('plotly_click');
            }
            if (plotDiv && plotDiv.on) {
                plotDiv.on('plotly_click', function(data){
                    if (data && data.points && data.points[0]) {
                        openModal(data.points[0].location);
                    }
                });
            }
        }).catch(err => {
            console.error("Erro ao renderizar mapa Plotly:", err);
        });
    }

    function setSimulationMode(mode) {
        modoSimulacao = mode;
        document.getElementById('btn-mode-simple').classList.toggle('active', mode === 'simple');
        document.getElementById('btn-mode-complex').classList.toggle('active', mode === 'complex');

        const mcPanel = document.getElementById('mc-panel');
        if (mcPanel && mode === 'simple') mcPanel.style.display = 'none';

        const container = document.getElementById('cards-container');
        container.classList.add('fade-out');

        setTimeout(() => {
            container.classList.remove('fade-out');
            container.classList.add('fade-in');
            setTimeout(() => container.classList.remove('fade-in'), 300);

            if (mode === 'complex') {
                const activeSelectedNames = slotsAtivos.map(s => s.candNome).filter(n => n && n !== 'Nenhum');
                if (activeSelectedNames.length >= 2) {
                    openConjunturaModal();
                }
            }
        }, 200);
    }

    function getIdeologyScore(cand) {
        const ideologia = cand.ideologia;
        const posicao = cand.posicao;
        if (ideologia === 'Esquerda') return posicao === 'Radical' ? 1 : 2;
        if (ideologia === 'Terceira Via') {
            const pautasProg = ["Programas Sociais", "Pautas de Minorias e Direitos Humanos", "Desenvolvimento Sustentável"];
            return cand.pautas.some(p => pautasProg.includes(p)) ? 3 : 4;
        }
        if (ideologia === 'Direita') return posicao === 'Moderado' ? 5 : 6;
        return 3.5;
    }

    function getConjunturaModifier(cand, info_estado) {
        let mod = 0.0;
        const events = conjunturaCandidatos[cand.id] || { status: 'desafiante', atentado: false, polemica: false, apoio: false };

        const economia = conjunturaPais.economia || 'neutra';
        const inflacao = conjunturaPais.inflacao || 'neutra';
        const avaliacao = conjunturaPais.avaliacao || 'regular';

        if (events.status === 'reeleicao') {
            if (avaliacao === 'otimo_bom') mod += 7.0;
            else if (avaliacao === 'ruim_pessimo') mod -= 8.0;
            
            if (economia === 'alta' && inflacao === 'baixa') mod += 8.0;
            else if (economia === 'crise' || inflacao === 'alta') mod -= 10.0;

        } else if (events.status === 'sucessao') {
            if (avaliacao === 'otimo_bom') mod += 4.5;
            else if (avaliacao === 'ruim_pessimo') mod -= 5.0;
            
            if (economia === 'alta' && inflacao === 'baixa') mod += 5.0;
            else if (economia === 'crise' || inflacao === 'alta') mod -= 6.0;

        } else if (events.status === 'desafiante') {
            if (avaliacao === 'ruim_pessimo' || economia === 'crise') mod += 4.0;

        } else if (events.status === 'sucessao_oposicao') {
            if (avaliacao === 'ruim_pessimo' || economia === 'crise') mod += 3.5;
            else if (avaliacao === 'otimo_bom' && economia === 'alta') mod -= 3.0;
        }

        if (conjunturaPais.seguranca === 'crise') {
            if (cand.pautas.includes('Segurança Pública') || cand.ideologia === 'Direita') {
                mod += (info_estado.prioridades || []).includes('Segurança Pública') ? 6.0 : 3.0;
            }
        }
        if (events.atentado) mod += 12.0;
        if (events.polemica) mod -= 8.0;
        if (events.apoio) mod += 4.0;
        if (events.status === 'frequente') mod -= 2.5;

        // GEOPOLÍTICA E INGERÊNCIA EXTERNA
        const interf = conjunturaPais.interferencia || 'nenhuma';
        if (interf === 'pacifico_esq') {
            if (cand.ideologia === 'Esquerda') mod += 3.5;
        } else if (interf === 'pacifico_dir') {
            if (cand.ideologia === 'Direita') mod += 3.5;
        } else if (interf === 'agressivo_esq') {
            if (cand.ideologia === 'Direita') mod += 4.0;
            if (cand.ideologia === 'Esquerda') mod -= 2.0;
        } else if (interf === 'agressivo_dir') {
            if (cand.ideologia === 'Esquerda') mod += 4.0;
            if (cand.ideologia === 'Direita') mod -= 2.0;
        }

        const cap_pol = cand.capital_politico || 5;
        mod += (cap_pol - 5) * 2.5;

        return mod;
    }

    function calcularScoreRegiaoJS(cand, uf, info_regiao) {
        const ideologia = cand.ideologia;
        const posicao = cand.posicao;
        const piso_uf = piso_historico_estados[uf] || 0.0;
        let score = 0;

        if (ideologia === 'Direita') score = piso_uf;
        else if (ideologia === 'Esquerda') score = -piso_uf;
        else score = 10.0 - Math.abs(piso_uf) * 0.3;

        const pautas_cand = new Set(cand.pautas || []);
        const prioridades_reg = new Set(info_regiao.prioridades || []);
        score += [...pautas_cand].filter(p => prioridades_reg.has(p)).length * 4.0;

        const pautas_rejeitadas_reg = new Set(info_regiao.pautas_rejeitadas || []);
        score -= [...pautas_cand].filter(p => pautas_rejeitadas_reg.has(p)).length * 5.0;

        const ideol_rej = new Set(info_regiao.ideologias_rejeitadas || []);
        const isSwing = info_regiao.historico?.includes('Swing') || ['MG', 'RJ', 'RS', 'ES', 'AP', 'TO'].includes(uf);
        const penaltyMult = (cand.perfil === 'Equilibrado' && isSwing) ? 0.5 : 1.0;

        if (ideol_rej.has('Extrema-Esquerda') && ideologia === 'Esquerda' && posicao === 'Radical') score -= 7.0 * penaltyMult;
        if (ideol_rej.has('Neoliberalismo Radical') && ideologia === 'Direita' && posicao === 'Radical' && pautas_cand.has('Privatizações')) score -= 7.0 * penaltyMult;
        if (ideol_rej.has('Conservadorismo Radical') && ideologia === 'Direita' && posicao === 'Radical' && pautas_cand.has('Valores Tradicionais')) score -= 7.0 * penaltyMult;
        if (ideol_rej.has('Secularismo') && cand.religiao === 'Ateu/Agnóstico') score -= 6.0 * penaltyMult;

        const perfil = cand.perfil || 'Equilibrado';
        if (perfil === 'Populista') {
            if ([...prioridades_reg].some(p => ['Programas Sociais', 'Educação e Saúde', 'Valores Tradicionais', 'Segurança Pública'].includes(p))) {
                score += 3.5;
            }
        } else if (perfil === 'Técnico') {
            if ([...prioridades_reg].some(p => ['Controle de Gastos', 'Reforma Tributária', 'Reforma Administrativa', 'Ciência e Tecnologia', 'Infraestrutura e Logística'].includes(p))) {
                score += 3.5;
            }
        } else if (perfil === 'Equilibrado') {
            score += 2.0;
        }

        const forte = cand.ponto_forte || 'N/A';
        if (forte === 'Experiência de Gestão' && ['SP', 'MG', 'RJ', 'RS', 'BA', 'PR', 'PE', 'CE'].includes(uf)) score += 3.0;
        else if (forte === 'Carisma e Popularidade') score += 3.0;
        else if (forte === 'Histórico Limpo / Anti-sistema' && prioridades_reg.has('Combate à Corrupção')) score += 4.0;
        else if (forte === 'Forte Articulação Política' && isSwing) score += 3.0;

        const fraco = cand.ponto_fraco || 'N/A';
        if (fraco === 'Pouca Experiência / Novato' && ['SP', 'MG', 'RJ'].includes(uf)) score -= 3.0;
        else if (fraco === 'Histórico de Polêmicas / Rejeição' && (prioridades_reg.has('Combate à Corrupção') || prioridades_reg.has('Valores Tradicionais'))) score -= 3.5;
        else if (fraco === 'Baixa Popularidade / Frio') score -= 2.5;
        else if (fraco === 'Falta de Articulação / Isolado' && isSwing) score -= 3.0;

        if (cand.estado_natal === uf) score += 10.0;
        else if (cand.regiao_natal === regiao_map[uf]) score += 3.5;

        if (uf === 'MG') {
            if (posicao === 'Moderado') score += 4.0;
            else if (posicao === 'Radical') score -= 5.0;
        }

        score += getConjunturaModifier(cand, info_regiao);
        return score;
    }

    function calcularScoreEstadoAgregadoJS(cand, uf, info_estado) {
        if (info_estado.subregioes && info_estado.subregioes.length > 0) {
            let total_score = 0;
            info_estado.subregioes.forEach(sub => {
                const sub_info = {
                    prioridades: sub.prioridades || [],
                    pautas_rejeitadas: sub.pautas_rejeitadas || [],
                    ideologias_rejeitadas: sub.ideologias_rejeitadas || [],
                    historico: sub.tendencia || 'Swing'
                };
                total_score += calcularScoreRegiaoJS(cand, uf, sub_info) * (sub.peso || (1.0 / info_estado.subregioes.length));
            });
            return total_score;
        } else {
            return calcularScoreRegiaoJS(cand, uf, info_estado);
        }
    }

    function applyStrategicVoting(scores, cands) {
        if (cands.length <= 2) return scores;
        let sorted = cands.map(c => ({ id: c.id, score: scores[c.id] || 0, cand: c })).sort((a, b) => b.score - a.score);
        let leader1 = sorted[0], leader2 = sorted[1];

        let squeezeRate = conjunturaPais.polarizacao === 'alta' ? 0.75 : (conjunturaPais.polarizacao === 'baixa' ? 0.25 : 0.55);

        for (let i = 2; i < sorted.length; i++) {
            let third = sorted[i];
            let gap = leader2.score - third.score;

            if (gap > 2.0) {
                let squeezed = third.score * squeezeRate;
                scores[third.id] -= squeezed;

                let same1 = (third.cand.ideologia === leader1.cand.ideologia);
                let same2 = (third.cand.ideologia === leader2.cand.ideologia);

                if (same1 && !same2) {
                    scores[leader1.id] += squeezed * 0.80;
                    scores[leader2.id] += squeezed * 0.20;
                } else if (same2 && !same1) {
                    scores[leader2.id] += squeezed * 0.80;
                    scores[leader1.id] += squeezed * 0.20;
                } else {
                    scores[leader1.id] += squeezed * 0.50;
                    scores[leader2.id] += squeezed * 0.50;
                }
            }
        }
        return scores;
    }

    function simulateInJS(candidatos) {
        let scoresPreliminares = {};
        for (const uf in estados_info) {
            scoresPreliminares[uf] = {};
            candidatos.forEach(c => {
                scoresPreliminares[uf][c.id] = calcularScoreEstadoAgregadoJS(c, uf, estados_info[uf]);
            });
        }

        const scoresMG = scoresPreliminares['MG'] || {};
        const sortedMG = Object.entries(scoresMG).sort((a, b) => b[1] - a[1]);
        const mgWinnerId = sortedMG.length > 0 ? sortedMG[0][0] : null;
        const mgRunnerUpId = sortedMG.length > 1 ? sortedMG[1][0] : null;
        const mgMargin = mgRunnerUpId ? (sortedMG[0][1] - sortedMG[1][1]) : (sortedMG[0] ? sortedMG[0][1] : 0);
        const mgMomentumBoost = Math.min(Math.max(mgMargin * 0.4, 1.5), 5.0);

        let resultados = [];
        let placar_parcial = {};

        for (const uf in estados_info) {
            let scoresFinais = { ...scoresPreliminares[uf] };
            const hist = estados_info[uf].historico || '';
            const isSwing = hist.includes('Swing') || ['MG', 'RJ', 'RS', 'ES', 'AP', 'TO'].includes(uf);

            if (isSwing && uf !== 'MG' && mgWinnerId && scoresFinais[mgWinnerId] !== undefined) {
                scoresFinais[mgWinnerId] += mgMomentumBoost;
            }

            applyStrategicVoting(scoresFinais, candidatos);

            const sortedScores = Object.entries(scoresFinais).sort((a, b) => b[1] - a[1]);
            const vencedor_id = sortedScores.length > 0 ? sortedScores[0][0] : "N/A";
            const margem = sortedScores.length > 1 ? (sortedScores[0][1] - sortedScores[1][1]) : (sortedScores[0] ? sortedScores[0][1] : 0);

            if (vencedor_id !== "N/A") {
                placar_parcial[vencedor_id] = (placar_parcial[vencedor_id] || 0) + (delegados_map[uf] || 0);
            }

            const vencedor_info = candidatos.find(c => c.id === vencedor_id);
            resultados.push({
                uf: uf,
                candidato: Object.keys(candidatos_predefinidos).find(k => candidatos_predefinidos[k].id === vencedor_id) || "N/A",
                cand_id: vencedor_id,
                campo: vencedor_info ? vencedor_info.ideologia : "N/A",
                margem: margem,
                delegados: delegados_map[uf]
            });
        }
        return resultados;
    }

    function runMonteCarloJS(candidatos, numIteracoes = 1000) {
        let vitoriasNacionais = {};
        let vitoriasEstados = {};
        let somaDelegados = {};

        candidatos.forEach(c => {
            vitoriasNacionais[c.id] = 0;
            somaDelegados[c.id] = 0;
        });

        for (const uf in estados_info) {
            vitoriasEstados[uf] = {};
            candidatos.forEach(c => vitoriasEstados[uf][c.id] = 0);
        }

        for (let i = 0; i < numIteracoes; i++) {
            const choqueNatEsq = randomGaussian(0, 2.5);
            const choqueNatDir = randomGaussian(0, 2.5);

            let choqueCand = {};
            candidatos.forEach(c => {
                const st = (conjunturaCandidatos[c.id] || {}).status;
                choqueCand[c.id] = randomGaussian(0, (st === 'primeira' || st === 'sucessao_oposicao') ? 3.5 : 1.5);
            });

            let placarRodada = {};
            candidatos.forEach(c => placarRodada[c.id] = 0);

            for (const uf in estados_info) {
                let scoresRodada = {};
                candidatos.forEach(cand => {
                    let scoreBase = calcularScoreEstadoAgregadoJS(cand, uf, estados_info[uf]);
                    let ruudoNat = cand.ideologia === 'Esquerda' ? choqueNatEsq : (cand.ideologia === 'Direita' ? choqueNatDir : 0);
                    scoresRodada[cand.id] = scoreBase + ruudoNat + (choqueCand[cand.id] || 0) + randomGaussian(0, 2.0);
                });

                applyStrategicVoting(scoresRodada, candidatos);

                const sortedUF = Object.entries(scoresRodada).sort((a, b) => b[1] - a[1]);
                const winnerUF = sortedUF[0][0];

                vitoriasEstados[uf][winnerUF]++;
                placarRodada[winnerUF] += (delegados_map[uf] || 0);
            }

            const sortedNacional = Object.entries(placarRodada).sort((a, b) => b[1] - a[1]);
            const winnerNacional = sortedNacional[0][0];

            if (sortedNacional[0][1] >= 298) {
                vitoriasNacionais[winnerNacional]++;
            }

            candidatos.forEach(c => {
                somaDelegados[c.id] += placarRodada[c.id];
            });
        }

        return { vitoriasNacionais, vitoriasEstados, somaDelegados, numIteracoes };
    }

    function calculateExactMonteCarloDelegates(mcResult, cands_simulados) {
        let rawAvgs = [];
        let integerSum = 0;

        cands_simulados.forEach(c => {
            let exactAvg = mcResult.somaDelegados[c.id] / 1000.0;
            let floorVal = Math.floor(exactAvg);
            let rem = exactAvg - floorVal;
            integerSum += floorVal;
            rawAvgs.push({ id: c.id, exact: exactAvg, floor: floorVal, rem: rem });
        });

        let diff = TOTAL_DEL - integerSum;
        rawAvgs.sort((a, b) => b.rem - a.rem);

        let finalDelegates = {};
        rawAvgs.forEach((item, index) => {
            finalDelegates[item.id] = item.floor + (index < diff ? 1 : 0);
        });

        return finalDelegates;
    }

    function arrangeCandidatesForBar(candidatosComDelegados) {
        if (candidatosComDelegados.length <= 2) {
            return [...candidatosComDelegados].sort((a, b) => a.ideologyScore - b.ideologyScore);
        }

        const leftGroup = candidatosComDelegados.filter(c => c.ideologyScore < 3.5);
        const rightGroup = candidatosComDelegados.filter(c => c.ideologyScore >= 3.5);

        leftGroup.sort((a, b) => b.delegados - a.delegados);
        const leftLeader = leftGroup.length > 0 ? leftGroup[0] : null;
        const leftRemaining = leftGroup.slice(1);

        rightGroup.sort((a, b) => b.delegados - a.delegados);
        const rightLeader = rightGroup.length > 0 ? rightGroup[0] : null;
        const rightRemaining = rightGroup.slice(1);

        const centerCandidates = [...leftRemaining, ...rightRemaining].sort((a, b) => a.ideologyScore - b.ideologyScore);

        const ordered = [];
        if (leftLeader) ordered.push(leftLeader);
        ordered.push(...centerCandidates);
        if (rightLeader) ordered.push(rightLeader);

        return ordered;
    }

    function renderDelegateBarAndPlacar(resultadosSimulacao, cands_simulados, mcDelegadosMedios = null) {
        let placarIndividual = {};
        cands_simulados.forEach((c, idx) => {
            const nomeCompleto = Object.keys(candidatos_predefinidos).find(k => candidatos_predefinidos[k].id === c.id);
            if (nomeCompleto) {
                placarIndividual[nomeCompleto] = { 
                    votos: 0, 
                    campo: c.ideologia,
                    cor: getCandidateAssignedColor(c, idx)
                };
            }
        });

        if (mcDelegadosMedios) {
            cands_simulados.forEach(c => {
                const nomeCompleto = Object.keys(candidatos_predefinidos).find(k => candidatos_predefinidos[k].id === c.id);
                if (nomeCompleto && mcDelegadosMedios[c.id] !== undefined) {
                    placarIndividual[nomeCompleto].votos = mcDelegadosMedios[c.id];
                }
            });
        } else if (resultadosSimulacao) {
            resultadosSimulacao.forEach(r => {
                if (placarIndividual[r.candidato]) placarIndividual[r.candidato].votos += r.delegados;
            });
        }

        let candidatosLista = Object.entries(placarIndividual)
            .map(([nome, data]) => {
                const candObj = candidatos_predefinidos[nome];
                return {
                    nome: nome, id: candObj.id, delegados: data.votos,
                    ideologia: candObj.ideologia, posicao: candObj.posicao,
                    ideologyScore: getIdeologyScore(candObj), cor: data.cor
                };
            })
            .filter(c => c.delegados > 0);

        if (candidatosLista.length === 0) {
            document.getElementById('track-labels-dinamico').innerHTML = '';
            document.getElementById('barra-resultado').innerHTML = '';
            return;
        }

        const sequenciaBarra = arrangeCandidatesForBar(candidatosLista);
        const totalExibidos = sequenciaBarra.length;

        const trackLabelsContainer = document.getElementById('track-labels-dinamico');
        trackLabelsContainer.innerHTML = sequenciaBarra.map((cand, idx) => {
            const pctWidth = ((cand.delegados / TOTAL_DEL) * 100).toFixed(4);
            
            let posClass = 'pos-center';
            if (idx === 0) posClass = 'pos-left';
            else if (idx === totalExibidos - 1) posClass = 'pos-right';

            return `
                <div class="cand-bar-segment-label ${posClass}" style="width: ${pctWidth}%;">
                    <p class="nome" style="color: ${cand.cor};">${cand.nome}</p>
                    <p class="votos" style="color: ${cand.cor};">${cand.delegados}</p>
                </div>
            `;
        }).join('');

        const barraFundo = document.getElementById('barra-resultado');
        barraFundo.innerHTML = sequenciaBarra.map(cand => {
            const pctWidth = ((cand.delegados / TOTAL_DEL) * 100).toFixed(4);
            return `<div style="width: ${pctWidth}%; height: 100%; background-color: ${cand.cor}; transition: width 0.4s ease;" title="${cand.nome}: ${cand.delegados} delegados"></div>`;
        }).join('');
    }

    function updateManageCandidatesButtonVisibility() {
        const btn = document.getElementById('btn-edit-cands');
        if (btn) {
            btn.style.display = candidatos_customizados.length > 0 ? 'inline-flex' : 'none';
        }
    }

    function renderCards() {
        const container = document.getElementById('cards-container');
        if (!container) return;
        container.innerHTML = '';

        const allCandidatesNames = Object.keys(candidatos_predefinidos).filter(k => k !== 'Nenhum').sort();
        const isDark = document.documentElement.classList.contains('dark-mode');

        slotsAtivos.forEach((slot, index) => {
            const card = document.createElement('div');
            card.className = 'candidate-card';
            card.id = `card-${slot.id}`;

            const cand = slot.candNome ? candidatos_predefinidos[slot.candNome] : null;
            const candColor = getCandidateAssignedColor(cand, index);
            
            let cardBg = isDark ? '#121212' : '#ffffff';
            let pillBg = isDark ? '#262626' : '#f1f5f9';
            let cardBorder = isDark ? '#262626' : '#e2e8f0';

            if (cand) {
                cardBg = isDark ? candColor + '1f' : candColor + '12';
                pillBg = isDark ? candColor + '38' : candColor + '20';
                cardBorder = isDark ? candColor + '55' : candColor + '35';
            }

            card.style.backgroundColor = cardBg;
            card.style.borderColor = cardBorder;

            let optionsHTML = '<option value="">Selecione um candidato</option>';
            allCandidatesNames.forEach(name => {
                optionsHTML += `<option value="${name}">${name}</option>`;
            });
            optionsHTML += '<option value="Nenhum">Nenhum</option>';

            const pautasHTML = cand ? cand.pautas.map(p => `<span class="pauta-pill" style="background-color: ${pillBg};"><span class="pauta-icon">${PAUTA_ICONS[p] || '🔹'}</span>${p}</span>`).join('') : '';

            card.innerHTML = `
                ${index >= 2 ? `
                    <button class="remove-slot-btn" onclick="removeSlot('${slot.id}')">
                        <svg class="svg-icon" style="width:16px; height:16px;" viewBox="0 0 24 24"><path d="M6 18L18 6M6 6l12 12"/></svg>
                    </button>
                ` : ''}
                <div class="card-header">
                    <div class="card-header-title">
                        <span>${cand ? cand.ideologia : `Candidato ${index + 1}`}</span>
                        ${cand ? `<span class="position-badge ${cand.posicao}" style="font-size:11px; padding:3px 10px; border-radius:var(--radius-unified); background:${pillBg};">${cand.posicao}</span>` : ''}
                    </div>
                </div>
                <select id="select-${slot.id}" onchange="handleSelectChange('${slot.id}', this.value)">${optionsHTML}</select>
                <div class="card-body">
                    ${cand ? `
                        <ul class="metadata-list">
                            <li><strong>Perfil:</strong> ${cand.perfil || 'Equilibrado'}</li>
                            <li><strong>Ponto Forte:</strong> ${cand.ponto_forte || 'N/A'}</li>
                            <li><strong>Ponto Fraco:</strong> ${cand.ponto_fraco || 'N/A'}</li>
                            <li><strong>Religião:</strong> ${cand.religiao}</li>
                            <li><strong>Estado Natal:</strong> ${cand.estado_natal}</li>
                        </ul>
                        <div>
                            <div style="font-size: 11px; font-weight: 700; margin-top: 8px; color: var(--text-secondary-color);">PAUTAS PRINCIPAIS</div>
                            <div class="pautas-pills">${pautasHTML}</div>
                        </div>
                    ` : `<div style="padding: 20px 0; text-align: center; font-style: italic; color: #888;">Selecione um candidato acima</div>`}
                </div>
            `;
            container.appendChild(card);
            document.getElementById(`select-${slot.id}`).value = slot.candNome || '';
        });

        const btnAddTv = document.getElementById('btn-add-tv');
        if (btnAddTv) btnAddTv.disabled = slotsAtivos.length >= 5;
    }

    function handleSelectChange(slotId, selectedValue) {
        const slot = slotsAtivos.find(s => s.id === slotId);
        if (slot) {
            slot.candNome = selectedValue;
            checkSimulateButton();
            renderCards();

            if (modoSimulacao === 'complex') {
                const activeSelectedNames = slotsAtivos.map(s => s.candNome).filter(n => n && n !== 'Nenhum');
                if (activeSelectedNames.length >= 2) {
                    openConjunturaModal();
                }
            }
        }
    }

    function addThirdWaySlot() {
        if (slotsAtivos.length < 5) {
            slotsAtivos.push({ id: `slot-${slotCounter++}`, tipo: 'Terceira Via', candNome: '' });
            renderCards();
        }
    }

    function removeSlot(slotId) {
        slotsAtivos = slotsAtivos.filter(s => s.id !== slotId);
        checkSimulateButton();
        renderCards();
    }

    function resetSimulation() {
        renderMap(null);
        document.getElementById('track-labels-dinamico').innerHTML = '';
        document.getElementById('barra-resultado').innerHTML = '';
        document.getElementById('btn-reset').style.display = 'none';

        const mcPanel = document.getElementById('mc-panel');
        if (mcPanel) mcPanel.style.display = 'none';
    }

    function checkSimulateButton() {
        const nomes = slotsAtivos.map(s => s.candNome).filter(n => n && n !== 'Nenhum');
        const btnSimular = document.getElementById('btn-simular');
        if (btnSimular) btnSimular.disabled = (new Set(nomes).size < 2);
    }

    async function runSimulation() {
        const nomes = slotsAtivos.map(s => s.candNome).filter(n => n && n !== 'Nenhum');
        if (nomes.length < 2 || new Set(nomes).size !== nomes.length) return;

        const cands_to_simulate = nomes.map(n => candidatos_predefinidos[n]);

        if (modoSimulacao === 'complex') {
            const mcResult = runMonteCarloJS(cands_to_simulate, 1000);
            const mcDelegadosMedios = calculateExactMonteCarloDelegates(mcResult, cands_to_simulate);

            const mcGrid = document.getElementById('mc-grid');
            mcGrid.innerHTML = cands_to_simulate.map((c, idx) => {
                const prob = ((mcResult.vitoriasNacionais[c.id] / 1000) * 100).toFixed(1);
                const avgDel = mcDelegadosMedios[c.id];
                const candColor = getCandidateAssignedColor(c, idx);
                return `
                    <div class="mc-card">
                        <div style="font-weight: 800; font-size: 14px; color: ${candColor};">${c.id}</div>
                        <div class="mc-prob" style="color: ${candColor};">${prob}%</div>
                        <div style="font-size: 11px; color: var(--text-secondary-color);">${avgDel} delegados médios</div>
                    </div>
                `;
            }).join('');
            
            document.getElementById('mc-panel').style.display = 'block';

            const resultMap = new Map();
            for (const uf in estados_info) {
                const ufWins = mcResult.vitoriasEstados[uf];
                const sortedUFWins = Object.entries(ufWins).sort((a, b) => b[1] - a[1]);
                const winnerId = sortedUFWins[0][0];
                const winnerCand = cands_to_simulate.find(c => c.id === winnerId);
                const winRate = (sortedUFWins[0][1] / 1000) * 100;

                const fullWinnerName = Object.keys(candidatos_predefinidos).find(k => candidatos_predefinidos[k].id === winnerId);
                const candIdx = cands_to_simulate.findIndex(c => c.id === winnerId);
                const baseColor = getCandidateAssignedColor(winnerCand, candIdx);

                let level = 'forte';
                if (winRate < 60) level = 'claro';
                else if (winRate < 80) level = 'medio';

                const finalColor = winRate <= 50.0 ? '#c0c0c0' : getGradientColorForWinner(baseColor, level);

                resultMap.set(uf, {
                    candidato: fullWinnerName,
                    delegados: delegados_map[uf],
                    margem: `${winRate.toFixed(1)}% vitória`,
                    cor: finalColor
                });
            }

            renderMap(resultMap);
            renderDelegateBarAndPlacar(null, cands_to_simulate, mcDelegadosMedios);

            salvarSimulacaoNoHistorico({
                modo: 'Complexa',
                candidatos: nomes,
                slots: JSON.parse(JSON.stringify(slotsAtivos)),
                mcDelegadosMedios: mcDelegadosMedios,
                mcResult: mcResult,
                resultMapEntries: Array.from(resultMap.entries())
            });

        } else {
            document.getElementById('mc-panel').style.display = 'none';
            let resultados = simulateInJS(cands_to_simulate);

            const resultMap = new Map();
            resultados.forEach(r => {
                const candIdx = cands_to_simulate.findIndex(c => c.id === r.cand_id);
                const winnerCand = cands_to_simulate[candIdx];
                const baseColor = getCandidateAssignedColor(winnerCand, candIdx);
                const m = parseFloat(r.margem);

                let level = 'forte';
                if (m <= 5) level = 'claro';
                else if (m <= 12) level = 'medio';

                const finalColor = (isNaN(m) || m <= 0.0) ? '#c0c0c0' : getGradientColorForWinner(baseColor, level);

                resultMap.set(r.uf, {
                    candidato: r.candidato,
                    delegados: r.delegados,
                    margem: `${r.margem.toFixed(1)} pts`,
                    cor: finalColor
                });
            });

            renderMap(resultMap);
            renderDelegateBarAndPlacar(resultados, cands_to_simulate);

            salvarSimulacaoNoHistorico({
                modo: 'Simples',
                candidatos: nomes,
                slots: JSON.parse(JSON.stringify(slotsAtivos)),
                resultados: resultados,
                resultMapEntries: Array.from(resultMap.entries())
            });
        }

        document.getElementById('btn-reset').style.display = 'inline-block';
    }

    function salvarSimulacaoNoHistorico(data) {
        const timeStr = new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
        const dateStr = new Date().toLocaleDateString('pt-BR');
        data.id = Date.now();
        data.horario = `${dateStr} às ${timeStr}`;
        historicoSimulacoes.unshift(data);
    }

    function openHistoryModal() {
        const container = document.getElementById('history-container');
        if (historicoSimulacoes.length === 0) {
            container.innerHTML = `<div style="text-align:center; color:var(--text-secondary-color); padding: 30px 0;">Nenhuma simulação registrada nesta sessão. Realize uma simulação para salvá-la aqui.</div>`;
        } else {
            container.innerHTML = historicoSimulacoes.map(item => {
                return `
                    <div class="history-item">
                        <div>
                            <div style="font-weight: 800; font-size: 13px; color: var(--text-color);">
                                ${item.candidatos.join(' vs. ')}
                            </div>
                            <div style="font-size: 11px; color: var(--text-secondary-color); margin-top: 3px;">
                                Modo ${item.modo} • ${item.horario}
                            </div>
                        </div>
                        <button class="btn-action btn-modal-blue" onclick="restaurarSimulacaoDoHistorico(${item.id})">
                            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/><path d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/></svg>
                            <span>Visualizar resultado</span>
                        </button>
                    </div>
                `;
            }).join('');
        }

        const modal = document.getElementById('historyModal');
        modal.classList.add('show');
    }

    function closeHistoryModal() {
        const modal = document.getElementById('historyModal');
        modal.classList.remove('show');
    }

    function restaurarSimulacaoDoHistorico(id) {
        const item = historicoSimulacoes.find(h => h.id === id);
        if (!item) return;

        slotsAtivos = JSON.parse(JSON.stringify(item.slots));
        setSimulationMode(item.modo === 'Complexa' ? 'complex' : 'simple');
        renderCards();
        checkSimulateButton();

        const cands_to_simulate = item.candidatos.map(n => candidatos_predefinidos[n]);
        const resultMap = new Map(item.resultMapEntries);

        if (item.modo === 'Complexa') {
            const mcGrid = document.getElementById('mc-grid');
            mcGrid.innerHTML = cands_to_simulate.map((c, idx) => {
                const prob = ((item.mcResult.vitoriasNacionais[c.id] / 1000) * 100).toFixed(1);
                const avgDel = item.mcDelegadosMedios[c.id];
                const candColor = getCandidateAssignedColor(c, idx);
                return `
                    <div class="mc-card">
                        <div style="font-weight: 800; font-size: 14px; color: ${candColor};">${c.id}</div>
                        <div class="mc-prob" style="color: ${candColor};">${prob}%</div>
                        <div style="font-size: 11px; color: var(--text-secondary-color);">${avgDel} delegados médios</div>
                    </div>
                `;
            }).join('');
            document.getElementById('mc-panel').style.display = 'block';

            renderMap(resultMap);
            renderDelegateBarAndPlacar(null, cands_to_simulate, item.mcDelegadosMedios);
        } else {
            document.getElementById('mc-panel').style.display = 'none';
            renderMap(resultMap);
            renderDelegateBarAndPlacar(item.resultados, cands_to_simulate);
        }

        document.getElementById('btn-reset').style.display = 'inline-block';
        closeHistoryModal();
    }

    function openManageCandidatesModal() {
        renderManageCandidatesList();
        const modal = document.getElementById('manageCandidatesModal');
        modal.classList.add('show');
    }

    function closeManageCandidatesModal() {
        const modal = document.getElementById('manageCandidatesModal');
        modal.classList.remove('show');
    }

    function renderManageCandidatesList() {
        const container = document.getElementById('custom-candidates-list');
        if (!container) return;

        if (candidatos_customizados.length === 0) {
            container.innerHTML = `<div style="text-align:center; color:var(--text-secondary-color); padding:30px 0; grid-column:1/-1;">Nenhum candidato criado pelo usuário.</div>`;
            return;
        }

        const isDark = document.documentElement.classList.contains('dark-mode');

        container.innerHTML = candidatos_customizados.map(fullName => {
            const cand = candidatos_predefinidos[fullName];
            if (!cand) return '';

            let candColor = '#059669';
            if (cand.ideologia === 'Esquerda') candColor = '#dc2626';
            else if (cand.ideologia === 'Direita') candColor = '#1d4ed8';

            let cardBg = isDark ? candColor + '1f' : candColor + '12';
            let pillBg = isDark ? candColor + '38' : candColor + '20';
            let cardBorder = isDark ? candColor + '55' : candColor + '35';

            const pautasHTML = (cand.pautas || []).map(p => `<span class="pauta-pill" style="background-color: ${pillBg};"><span class="pauta-icon">${PAUTA_ICONS[p] || '🔹'}</span>${p}</span>`).join('');

            return `
                <div class="candidate-card" style="background-color: ${cardBg}; border-color: ${cardBorder}; padding: 16px; width: 100%; box-sizing: border-box;">
                    <div class="card-header" style="margin-bottom: 6px;">
                        <div class="card-header-title">
                            <span>${cand.ideologia}</span>
                            <span class="position-badge ${cand.posicao}" style="font-size:11px; padding:3px 10px; border-radius:var(--radius-unified); background:${pillBg};">${cand.posicao}</span>
                        </div>
                    </div>
                    <div style="font-weight: 800; font-size: 15px; margin-bottom: 8px; color: ${candColor};">${fullName}</div>
                    
                    <ul class="metadata-list" style="margin: 4px 0 10px 0; font-size: 11px;">
                        <li><strong>Perfil:</strong> ${cand.perfil || 'Equilibrado'}</li>
                        <li><strong>Ponto Forte:</strong> ${cand.ponto_forte || 'N/A'}</li>
                        <li><strong>Ponto Fraco:</strong> ${cand.ponto_fraco || 'N/A'}</li>
                        <li><strong>Religião:</strong> ${cand.religiao}</li>
                        <li><strong>Estado Natal:</strong> ${cand.estado_natal}</li>
                    </ul>

                    <div style="margin-bottom: 12px;">
                        <div style="font-size: 10px; font-weight: 700; color: var(--text-secondary-color); margin-bottom: 4px;">PAUTAS PRINCIPAIS</div>
                        <div class="pautas-pills">${pautasHTML}</div>
                    </div>

                    <div style="display: flex; gap: 8px; margin-top: 12px;">
                        <button class="btn-action btn-modal-blue" style="flex: 1; padding: 7px 12px; font-size: 12px;" onclick="editCustomCandidate('${fullName}')">
                            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"/></svg>
                            <span>Editar</span>
                        </button>
                        <button class="btn-action" style="flex: 1; padding: 7px 12px; font-size: 12px; background: #dc2626;" onclick="deleteCustomCandidate('${fullName}')">
                            <svg class="svg-icon" viewBox="0 0 24 24"><path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
                            <span>Excluir</span>
                        </button>
                    </div>
                </div>
            `;
        }).join('');
    }

    function editCustomCandidate(fullName) {
        const cand = candidatos_predefinidos[fullName];
        if (!cand) return;

        editingCandidateOriginalKey = fullName;
        closeManageCandidatesModal();
        openNewCandidateModal(cand, fullName);
    }

    function deleteCustomCandidate(fullName) {
        if (!confirm(`Deseja realmente excluir o candidato "${fullName}"?`)) return;

        delete candidatos_predefinidos[fullName];
        candidatos_customizados = candidatos_customizados.filter(name => name !== fullName);

        slotsAtivos.forEach(slot => {
            if (slot.candNome === fullName) {
                slot.candNome = '';
            }
        });

        renderCards();
        checkSimulateButton();
        updateManageCandidatesButtonVisibility();
        renderManageCandidatesList();

        if (candidatos_customizados.length === 0) {
            closeManageCandidatesModal();
        }
    }

    function openNewCandidateModal(candToEdit = null, fullName = null) {
        document.getElementById('form-novo-candidato').reset();
        document.getElementById('cand-partido').innerHTML = partidos_registrados.map(p => `<option value="${p}">${p}</option>`).join('');
        document.getElementById('cand-ideologia').innerHTML = ideologias_disponiveis.map(i => `<option value="${i}">${i}</option>`).join('');
        document.getElementById('cand-perfil').innerHTML = perfis_disponiveis.map(p => `<option value="${p}">${p}</option>`).join('');
        document.getElementById('cand-forte').innerHTML = pontos_fortes_disponiveis.map(pf => `<option value="${pf}">${pf}</option>`).join('');
        document.getElementById('cand-fraco').innerHTML = pontos_fracos_disponiveis.map(pf => `<option value="${pf}">${pf}</option>`).join('');

        const selEstadoNatal = document.getElementById('cand-estado-natal');
        selEstadoNatal.innerHTML = '<option value="N/A">Nenhum / N/A</option>';
        selEstadoNatal.innerHTML += Object.keys(estados_info).sort().map(uf => `<option value="${uf}">${uf}</option>`).join('');

        const pautasDiv = document.getElementById('pautas-checkboxes');
        pautasDiv.innerHTML = pautas_disponiveis.map(p => `
            <label class="pauta-option" for="pauta-${p}">
                <input type="checkbox" id="pauta-${p}" value="${p}">
                <span class="pauta-icon">${PAUTA_ICONS[p] || '🔹'}</span>
                <span class="pauta-text">${p}</span>
            </label>
        `).join('');

        const modalTitle = document.querySelector('#newCandidateModal .modal-header h2');
        const submitBtnSpan = document.querySelector('#newCandidateModal .modal-footer button span');

        if (candToEdit) {
            if (modalTitle) modalTitle.innerHTML = '👤 Editar Candidato';
            if (submitBtnSpan) submitBtnSpan.innerText = 'Atualizar Candidato';

            document.getElementById('cand-nome').value = candToEdit.nome_simples || fullName.replace(/ \\([^)]+\\)$/, '');
            document.getElementById('cand-partido').value = candToEdit.partido || partidos_registrados[0];
            document.getElementById('cand-ideologia').value = candToEdit.ideologia_especifica || ideologias_disponiveis[0];
            document.getElementById('cand-posicao').value = candToEdit.posicao || 'Moderado';
            document.getElementById('cand-perfil').value = candToEdit.perfil || 'Equilibrado';
            document.getElementById('cand-capital').value = candToEdit.capital_politico || 5;
            document.getElementById('cand-forte').value = candToEdit.ponto_forte || pontos_fortes_disponiveis[0];
            document.getElementById('cand-fraco').value = candToEdit.ponto_fraco || pontos_fracos_disponiveis[0];
            document.getElementById('cand-genero').value = candToEdit.genero || 'Masculino';
            document.getElementById('cand-etnia').value = candToEdit.etnia || 'Branco';
            document.getElementById('cand-religiao').value = candToEdit.religiao || 'Católico';
            document.getElementById('cand-estado-natal').value = candToEdit.estado_natal || 'N/A';

            (candToEdit.pautas || []).forEach(p => {
                const cb = document.getElementById(`pauta-${p}`);
                if (cb) cb.checked = true;
            });
        } else {
            editingCandidateOriginalKey = null;
            if (modalTitle) modalTitle.innerHTML = '👤 Criar Novo Candidato';
            if (submitBtnSpan) submitBtnSpan.innerText = 'Salvar Candidato';
        }

        const modal = document.getElementById('newCandidateModal');
        modal.classList.add('show');
    }

    function closeNewCandidateModal() {
        const modal = document.getElementById('newCandidateModal');
        modal.classList.remove('show');
    }

    function addNewCandidate(event) {
        event.preventDefault();
        const nome = document.getElementById('cand-nome').value.trim();
        const partido = document.getElementById('cand-partido').value;
        const pautasChecked = document.querySelectorAll('#pautas-checkboxes input:checked');

        if (pautasChecked.length < 3 || pautasChecked.length > 5) {
            alert("Por favor, selecione entre 3 e 5 pautas.");
            return;
        }

        const ideologiaEspecifica = document.getElementById('cand-ideologia').value;
        const estadoNatal = document.getElementById('cand-estado-natal').value;
        const regiaoNatal = estadoNatal !== "N/A" ? regiao_map[estadoNatal] : "N/A";
        const capitalInput = parseInt(document.getElementById('cand-capital').value) || 5;

        const novoCand = {
            id: nome.replace(/\\s+/g, ''),
            nome_simples: nome,
            partido: partido,
            ideologia: ideologia_mapa[ideologiaEspecifica],
            ideologia_especifica: ideologiaEspecifica,
            posicao: document.getElementById('cand-posicao').value,
            perfil: document.getElementById('cand-perfil').value,
            ponto_forte: document.getElementById('cand-forte').value,
            ponto_fraco: document.getElementById('cand-fraco').value,
            capital_politico: Math.min(Math.max(capitalInput, 1), 10),
            pautas: Array.from(pautasChecked).map(cb => cb.value), 
            estado_natal: estadoNatal,
            regiao_natal: regiaoNatal,
            genero: document.getElementById('cand-genero').value,
            etnia: document.getElementById('cand-etnia').value,
            religiao: document.getElementById('cand-religiao').value,
            is_custom: true
        };

        const nomeCompleto = `${nome} (${partido})`;

        if (editingCandidateOriginalKey) {
            if (editingCandidateOriginalKey !== nomeCompleto) {
                delete candidatos_predefinidos[editingCandidateOriginalKey];
                candidatos_customizados = candidatos_customizados.filter(name => name !== editingCandidateOriginalKey);

                slotsAtivos.forEach(slot => {
                    if (slot.candNome === editingCandidateOriginalKey) {
                        slot.candNome = nomeCompleto;
                    }
                });
            }
        }

        candidatos_predefinidos[nomeCompleto] = novoCand;
        if (!candidatos_customizados.includes(nomeCompleto)) {
            candidatos_customizados.push(nomeCompleto);
        }

        editingCandidateOriginalKey = null;

        renderCards();
        checkSimulateButton();
        updateManageCandidatesButtonVisibility();
        closeNewCandidateModal();
    }

    function goToConjunturaStep(stepNumber) {
        const step1 = document.getElementById('conjuntura-step-1');
        const step2 = document.getElementById('conjuntura-step-2');
        const footer1 = document.getElementById('footer-step-1');
        const footer2 = document.getElementById('footer-step-2');

        if (stepNumber === 1) {
            step1.style.display = 'block';
            step2.style.display = 'none';
            footer1.style.display = 'flex';
            footer2.style.display = 'none';
        } else if (stepNumber === 2) {
            step1.style.display = 'none';
            step2.style.display = 'block';
            footer1.style.display = 'none';
            footer2.style.display = 'flex';
        }
    }

    function openConjunturaModal() {
        const activeSelectedNames = slotsAtivos.map(s => s.candNome).filter(n => n && n !== 'Nenhum');

        if (activeSelectedNames.length === 0) {
            alert("Selecione pelo menos um candidato nos cards antes de configurar a conjuntura da Simulação Complexa.");
            return;
        }

        const isDark = document.documentElement.classList.contains('dark-mode');
        const container = document.getElementById('candidates-events-container');

        container.innerHTML = activeSelectedNames.map((fullName, idx) => {
            const cand = candidatos_predefinidos[fullName];
            const ev = conjunturaCandidatos[cand.id] || { status: 'desafiante', atentado: false, polemica: false, apoio: false };
            const candColor = getCandidateAssignedColor(cand, idx);

            let cardBg = isDark ? candColor + '1f' : candColor + '12';
            let pillBg = isDark ? candColor + '38' : candColor + '20';
            let cardBorder = isDark ? candColor + '55' : candColor + '35';

            const pautasHTML = (cand.pautas || []).map(p => `<span class="pauta-pill" style="background-color: ${pillBg};"><span class="pauta-icon">${PAUTA_ICONS[p] || '🔹'}</span>${p}</span>`).join('');

            return `
                <div class="candidate-card" style="background-color: ${cardBg}; border-color: ${cardBorder}; padding: 16px; width: 100%; box-sizing: border-box;" data-cand-id="${cand.id}">
                    <div class="card-header" style="margin-bottom: 6px;">
                        <div class="card-header-title">
                            <span>${cand.ideologia}</span>
                            <span class="position-badge ${cand.posicao}" style="font-size:11px; padding:3px 10px; border-radius:var(--radius-unified); background:${pillBg};">${cand.posicao}</span>
                        </div>
                    </div>
                    <div style="font-weight: 800; font-size: 14px; margin-bottom: 8px; color: ${candColor};">${fullName}</div>
                    
                    <ul class="metadata-list" style="margin: 4px 0 10px 0; font-size: 11px;">
                        <li><strong>Perfil:</strong> ${cand.perfil || 'Equilibrado'}</li>
                        <li><strong>Ponto Forte:</strong> ${cand.ponto_forte || 'N/A'}</li>
                        <li><strong>Ponto Fraco:</strong> ${cand.ponto_fraco || 'N/A'}</li>
                        <li><strong>Religião:</strong> ${cand.religiao}</li>
                        <li><strong>Estado Natal:</strong> ${cand.estado_natal}</li>
                    </ul>

                    <div style="margin-bottom: 12px;">
                        <div style="font-size: 10px; font-weight: 700; color: var(--text-secondary-color); margin-bottom: 4px;">PAUTAS PRINCIPAIS</div>
                        <div class="pautas-pills">${pautasHTML}</div>
                    </div>

                    <div style="margin-bottom: 10px;">
                        <label style="font-size: 10px;">Status Político:</label>
                        <select class="micro-status-select" style="height: 38px; font-size: 12px;">
                            <option value="desafiante" ${ev.status === 'desafiante' ? 'selected' : ''}>Desafiante / Oposição</option>
                            <option value="sucessao_oposicao" ${ev.status === 'sucessao_oposicao' ? 'selected' : ''}>🎯 Sucessor da Oposição</option>
                            <option value="reeleicao" ${ev.status === 'reeleicao' ? 'selected' : ''}>🏛️ Reeleição (Incumbente)</option>
                            <option value="sucessao" ${ev.status === 'sucessao' ? 'selected' : ''}>🤝 Sucessão do Governo (Apoiado)</option>
                            <option value="primeira" ${ev.status === 'primeira' ? 'selected' : ''}>🐣 Primeira Eleição Presidencial</option>
                            <option value="frequente" ${ev.status === 'frequente' ? 'selected' : ''}>🔄 Candidato Frequente (Veterano)</option>
                        </select>
                    </div>

                    <div style="font-size: 10px; font-weight: 700; text-transform: uppercase; color: var(--text-secondary-color); margin-bottom: 6px;">Eventos de Campanha:</div>
                    <div style="display: flex; flex-direction: column; gap: 6px; font-size: 11px;">
                        <label class="pauta-option" style="padding: 6px 10px; background: transparent; border-color: ${cardBorder};">
                            <input type="checkbox" class="micro-atentado-chk" ${ev.atentado ? 'checked' : ''}> ⚡ Vítima de Atentado (+12.0)
                        </label>
                        <label class="pauta-option" style="padding: 6px 10px; background: transparent; border-color: ${cardBorder};">
                            <input type="checkbox" class="micro-polemica-chk" ${ev.polemica ? 'checked' : ''}> 💣 Escândalo Grave (-8.0)
                        </label>
                        <label class="pauta-option" style="padding: 6px 10px; background: transparent; border-color: ${cardBorder};">
                            <input type="checkbox" class="micro-apoio-chk" ${ev.apoio ? 'checked' : ''}> 🤝 Apoio de Grande Liderança (+4.0)
                        </label>
                    </div>
                </div>
            `;
        }).join('');

        goToConjunturaStep(1);
        const modal = document.getElementById('modalConjuntura');
        modal.classList.add('show');
    }

    function closeConjunturaModal() {
        const modal = document.getElementById('modalConjuntura');
        modal.classList.remove('show');
    }

    function openInfoModal() {
        const modal = document.getElementById('infoModal');
        modal.classList.add('show');
    }

    function closeInfoModal() {
        const modal = document.getElementById('infoModal');
        modal.classList.remove('show');
    }

    function readAndSaveConjunturaData() {
        conjunturaPais.economia = document.getElementById('macro-economia').value;
        conjunturaPais.inflacao = document.getElementById('macro-inflacao').value;
        conjunturaPais.seguranca = document.getElementById('macro-seguranca').value;
        conjunturaPais.polarizacao = document.getElementById('macro-polarizacao').value;
        conjunturaPais.interferencia = document.getElementById('macro-interferencia').value;
        conjunturaPais.avaliacao = document.getElementById('macro-avaliacao').value;

        const candidateBlocks = document.querySelectorAll('#candidates-events-container > div');
        candidateBlocks.forEach(block => {
            const candId = block.getAttribute('data-cand-id');
            if (candId) {
                conjunturaCandidatos[candId] = {
                    status: block.querySelector('.micro-status-select').value,
                    atentado: block.querySelector('.micro-atentado-chk').checked,
                    polemica: block.querySelector('.micro-polemica-chk').checked,
                    apoio: block.querySelector('.micro-apoio-chk').checked
                };
            }
        });
    }

    function saveConjunturaAndSimulate() {
        readAndSaveConjunturaData();
        closeConjunturaModal();
        runSimulation();
    }

    function downloadScreenshot() {
        const captureElement = document.getElementById('capture-area');
        const button = document.getElementById('btn-download-head');
        const textSpan = button.querySelector('span');
        const originalText = textSpan.innerText;
        textSpan.innerText = 'Gerando...'; 
        button.disabled = true;

        html2canvas(captureElement, {
            useCORS: true, allowTaint: true,
            backgroundColor: document.documentElement.classList.contains('dark-mode') ? '#000000' : '#ffffff',
        }).then(canvas => {
            const link = document.createElement('a');
            link.href = canvas.toDataURL('image/png');
            link.download = 'simulador_eleitoral.png';
            link.click();
            textSpan.innerText = originalText;
            button.disabled = false;
        });
    }

    function attachPlotlyListener() {
        const mapDiv = document.getElementById('plotly_map');
        if (mapDiv && mapDiv.on) {
            mapDiv.on('plotly_click', function(data){
                if (data && data.points && data.points[0]) {
                    openModal(data.points[0].location);
                }
            });
        } else {
            setTimeout(attachPlotlyListener, 150);
        }
    }

    function toggleDarkMode() {
        const htmlEl = document.documentElement;
        const bodyEl = document.body;
        
        htmlEl.classList.toggle('dark-mode');
        bodyEl.classList.toggle('dark-mode');
        
        const isDark = bodyEl.classList.contains('dark-mode');
        const textSpan = document.getElementById('theme-text');
        const iconSvg = document.getElementById('theme-icon');
        
        if (textSpan) {
            textSpan.innerText = isDark ? 'Modo Claro' : 'Modo Escuro';
        }
        if (iconSvg) {
            if (isDark) {
                iconSvg.innerHTML = '<circle cx="12" cy="12" r="5"/><path d="M12 1v2m0 18v2M4.22 4.22l1.42 1.42m12.72 12.72l1.42 1.42M1 12h2m18 0h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>';
            } else {
                iconSvg.innerHTML = '<path d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/>';
            }
        }

        renderCards();
        renderMap(currentResultMap);
    }

    function openModal(uf) {
        let stateInfo = estados_info[uf];
        if (!stateInfo) {
            stateInfo = { historico: 'Indefinido', prioridades: [], pautas_rejeitadas: [], ideologias_rejeitadas: [] };
        }

        const nomesEstados = {
            'AC': 'Acre', 'AL': 'Alagoas', 'AP': 'Amapá', 'AM': 'Amazonas', 'BA': 'Bahia',
            'CE': 'Ceará', 'DF': 'Distrito Federal', 'ES': 'Espírito Santo', 'GO': 'Goiás',
            'MA': 'Maranhão', 'MT': 'Mato Grosso', 'MS': 'Mato Grosso do Sul', 'MG': 'Minas Gerais',
            'PA': 'Pará', 'PB': 'Paraíba', 'PR': 'Paraná', 'PE': 'Pernambuco', 'PI': 'Piauí',
            'RJ': 'Rio de Janeiro', 'RN': 'Rio Grande do Norte', 'RS': 'Rio Grande do Sul',
            'RO': 'Rondônia', 'RR': 'Roraima', 'SC': 'Santa Catarina', 'SP': 'São Paulo',
            'SE': 'Sergipe', 'TO': 'Tocantins'
        };

        const emoji = estados_emojis[uf] || '📍';
        const nomeCompleto = nomesEstados[uf] || uf;
        
        document.getElementById('modalStateName').innerText = `${emoji} ${nomeCompleto} (${uf}) - Detalhes do Estado`;
        document.getElementById('modalDelegados').innerText = `${delegados_map[uf] || 0} Delegados`;
        document.getElementById('modalHistorico').innerText = stateInfo.historico || 'Toss-up';

        let prioridades = stateInfo.prioridades || [];
        let pautasRej = stateInfo.pautas_rejeitadas || [];
        let ideoRej = stateInfo.ideologias_rejeitadas || [];

        if (stateInfo.subregioes && stateInfo.subregioes.length > 0) {
            if (prioridades.length === 0) {
                const prioSet = new Set();
                stateInfo.subregioes.forEach(sub => (sub.prioridades || []).forEach(p => prioSet.add(p)));
                prioridades = Array.from(prioSet);
            }
            if (pautasRej.length === 0) {
                const pRejSet = new Set();
                stateInfo.subregioes.forEach(sub => (sub.pautas_rejeitadas || []).forEach(p => pRejSet.add(p)));
                pautasRej = Array.from(pRejSet);
            }
            if (ideoRej.length === 0) {
                const iRejSet = new Set();
                stateInfo.subregioes.forEach(sub => (sub.ideologias_rejeitadas || []).forEach(i => iRejSet.add(i)));
                ideoRej = Array.from(iRejSet);
            }
        }

        const prioridadesContainer = document.getElementById('modalPrioridadesPills');
        prioridadesContainer.innerHTML = prioridades.map(p => `
            <span class="pauta-pill apoiada"><span class="pauta-icon">${PAUTA_ICONS[p] || '🔹'}</span>${p}</span>
        `).join('');

        const rejeicoesContainer = document.getElementById('modalRejeicoesPills');
        const todasRejeicoes = [
            ...pautasRej.map(p => ({ texto: p, icon: PAUTA_ICONS[p] || '🚫' })),
            ...ideoRej.map(i => ({ texto: `Ideologia: ${i}`, icon: '⚠️' }))
        ];

        if (todasRejeicoes.length > 0) {
            rejeicoesContainer.innerHTML = todasRejeicoes.map(item => `
                <span class="pauta-pill rejeitada"><span class="pauta-icon">${item.icon}</span>${item.texto}</span>
            `).join('');
        } else {
            rejeicoesContainer.innerHTML = `<span style="font-size: 12px; color: var(--text-secondary-color);">Nenhuma rejeição mapeada</span>`;
        }

        const modal = document.getElementById('stateModal');
        modal.classList.add('show');
    }

    function closeModal() {
        const modal = document.getElementById('stateModal');
        modal.classList.remove('show');
    }

    function initApp() {
        renderCards();
        checkSimulateButton();
        updateManageCandidatesButtonVisibility();
        
        Plotly.react('plotly_map', createMapTraces(null), {
            margin: { t: 0, b: 0, l: 0, r: 0 },
            height: 620,
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            showlegend: false,
            geo: { fitbounds: 'locations', visible: false, bgcolor: 'rgba(0,0,0,0)' },
            hoverlabel: {
                bgcolor: document.documentElement.classList.contains('dark-mode') ? '#121212' : '#ffffff',
                font: { color: document.documentElement.classList.contains('dark-mode') ? '#f5f5f5' : '#1c1c1e', family: 'sans-serif' },
                bordercolor: document.documentElement.classList.contains('dark-mode') ? '#262626' : '#d1d1d6'
            }
        }, { responsive: true, displayModeBar: false }).then(() => {
            Plotly.Plots.resize('plotly_map');
            const mapDiv = document.getElementById('plotly_map');
            if (mapDiv && mapDiv.removeAllListeners) {
                mapDiv.removeAllListeners('plotly_click');
            }
            if (mapDiv && mapDiv.on) {
                mapDiv.on('plotly_click', function(data){
                    if (data && data.points && data.points[0]) {
                        openModal(data.points[0].location);
                    }
                });
            }
        }).catch(err => console.error("Erro Plotly Init:", err));

        window.addEventListener('click', function(event) {
            if (event.target.classList.contains('modal')) {
                closeModal();
                closeNewCandidateModal();
                closeConjunturaModal();
                closeInfoModal();
                closeHistoryModal();
                closeManageCandidatesModal();
            }
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initApp);
    } else {
        initApp();
    }
</script>
</body>
</html>"""

    full_html = html_template.replace("<!-- SCRIPT_DATA_INJECTION -->", json_data)
    return full_html