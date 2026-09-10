import os
import webbrowser
from builder import build_simulator_html

import os
import webbrowser
from builder import build_simulator_html

def main():
    print("Iniciando compilação do Simulador Eleitoral...")
    
    # Compila a interface completa
    html_content = build_simulator_html()
    
    # Cria um diretório 'dist' para os arquivos de saída, se não existir
    output_dir = "dist"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Salva o arquivo dentro do diretório 'dist'
    output_filepath = os.path.join(output_dir, "index.html")
    
    # Salva o arquivo HTML limpo
    with open(output_filepath, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"Sucesso! Arquivo '{output_filepath}' gerado com todas as correções.")
    
    # Abre no navegador automaticamente
    file_path = 'file://' + os.path.realpath(output_filepath)
    webbrowser.open(file_path)

if __name__ == "__main__":
    main()