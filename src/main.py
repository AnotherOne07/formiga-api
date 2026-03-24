import os
import json
from dotenv import load_dotenv
from src.core import (
    fetch_ibge_data, 
    process_data, 
    calculate_statistics, 
    save_csv, 
    submit
)

load_dotenv()

def main():
    INPUT_PATH = os.path.join("data", "input", "input.csv")
    OUTPUT_PATH = os.path.join("data", "output", "output.csv")
    TOKEN = os.getenv("ACCESS_TOKEN")
    URL = os.getenv("EDGE_FUNCTION_URL")

    if not TOKEN or not URL:
        print("Erro: Verifique as variáveis de ambiente.")
        return
    
    print("1. Buscando dados do IBGE (em memória)...")
    ibge_dict, error = fetch_ibge_data()

    if error:
        print(f"Erro ao acessar IBGE: {error}")
        return
    
    print("2. Processando o arquivo de entrada e realizando o matching...")
    results = process_data(INPUT_PATH, ibge_dict)

    print("3. Salvando resultado.csv...")
    # Garante que a pasta output exista
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    save_csv(results, OUTPUT_PATH)

    print("4. Calculando estatísticas...")
    stats = calculate_statistics(results)
    print(json.dumps({"stats": stats}, indent=2, ensure_ascii=False))

    print("5. Enviando estatísticas para a API de correção...")
    try:
        response_data = submit(stats, URL, TOKEN)
        print("\n=== CORRECTION EDGE FUNCTION RESPONSE ===")
        print(f"User: {response_data.get('email')}")
        print(f"Feedback: {response_data.get('feedback')}")
        print(f"SCORE: {response_data.get('score')}")
        print("===================================")
    except Exception as e:
        print(f"Erro ao enviar dados para avaliação: {e}")

if __name__ == "__main__":
    main()