import pandas as pd
import requests
import unicodedata # Biblioteca nativa do python para caracteres unicode
from difflib import get_close_matches # Função que será utilizada para tratar erros da entrada
from typing import Dict, Tuple, List

"""
Decisões sobre padrão de código adotado para esse projeto:
- Tipagem na entrada e saída das funções para melhor entendimento do propósito e uso das funções
- Uso da biblioteca pandas para facilitar a leitura e transformação dos dados
- padrão snake_case para definir nomes de funções
"""

def normalize_text(text: str) -> str:
    text = str(text)
    
    """ 
        a func normalize() faz uma transformação de um caracter especial como 'ã' para dois caracteres
        'a' e '~', o método encode(ascii, ignore) diz ao programa para ignorar caracteres nao reconhecidos
        pelo ascii e por fim o decode utf-8 converte novamente para uma string padrão no python

    """
    text = unicodedata.normalize('NFD', text).encode('ascii', 'ignore').decode('utf-8')
    
    # Garante que todos os textos serão tratados como minusculos e sem espaços em branco no início e fim da string
    return text.lower().strip()

def fetch_ibge_data() -> Tuple[Dict[str, List[Dict]], str]:
    """
    Realiza a requisição no IBGE e retorna um dicionário agrupado por nome do municipio
    """
    url = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        ibge_dict = {}

        for city in data:
            nome = city['nome']
            id_ibge = city['id']
            
            if city.get('microrregiao'):
                uf = city['microrregiao']['mesorregiao']['UF']['sigla']
                regiao = city['microrregiao']['mesorregiao']['UF']['regiao']['nome']
            elif city.get('regiao-imediata'): # Caso do Distrito Federal
                uf = city['regiao-imediata']['regiao-intermediaria']['UF']['sigla']
                regiao = city['regiao-imediata']['regiao-intermediaria']['UF']['regiao']['nome']
            else:
                uf = 'ND'
                regiao = 'ND'

            normalized_name = normalize_text(nome)
            if normalized_name not in ibge_dict:
                ibge_dict[normalized_name] = []

            ibge_dict[normalized_name].append({
                'municipio_ibge': nome,
                'uf': uf,
                'regiao': regiao,
                'id_ibge': id_ibge
            })
        return ibge_dict, None
    except requests.RequestException as e:
        return {}, f"ERRO_API: {str(e)}"
    
def _match_row(row: pd.Series, ibge_dict: Dict) -> pd.Series:
    """
    Função auxiliar verificar se há correspondências entre o input.csv e o resultado do ibge
    """
    normalized_input = normalize_text(row['municipio_input'])
    # print(f"{normalized_input}\n")

    """
    O seguinte trecho define uma busca heurística para tratar possíveis
    entradas inválidas, primeiro verifica se há uma correspondência exata,
    caso falhe o programa tenta encontrar a palavra mais parecida dentro
    do conjunto de resposta da api do IBGE ao invés de retornar um ambíguo
    NÃO ENCONTRADO ao nao encontrar a correspondencia exata
    """
    if normalized_input in ibge_dict:
        matches = ibge_dict[normalized_input]
    else:
        # A função retorna o resultado "mais parecido" com a palavra do input.csv,
        # o cutoff define o "quão parecida" são as palavras
        ibge_keys = list(ibge_dict.keys())
        close_matches = get_close_matches(normalized_input, ibge_keys, n=1, cutoff=0.7)
        matches = ibge_dict[close_matches[0]] if close_matches else []

    if not matches:
        return pd.Series(['NAO_ENCONTRADO', '', '', '', ''])
    elif len(matches) > 1:
        return pd.Series(['AMBIGUO', '', '', '', ''])
    else:
        match = matches[0]
        return pd.Series(['OK', match['municipio_ibge'], match['uf'], match['regiao'], match['id_ibge']])
    
def process_data(input_file: str, ibge_dict: Dict) -> pd.DataFrame:
    """
    Carregamento de dados(input.csv), transformação e enriquecimento utilizando dados do IBGE
    """
    # EXTRAÇÃO
    df = pd.read_csv(input_file, encoding='utf-8')

    # TRANSFORMAÇÃO
    df.rename(columns={'municipio': 'municipio_input', 'populacao': 'populacao_input'}, inplace=True)
    new_columns = ['status', 'municipio_ibge', 'uf', 'regiao', 'id_ibge']
    
    # Executa a função _match_row para cada linha do dataframe
    df[new_columns] = df.apply(_match_row, axis=1, args=(ibge_dict, ))

    column_order = ['municipio_input', 'populacao_input', 'municipio_ibge', 'uf', 'regiao', 'id_ibge', 'status']

    return df[column_order]

def calculate_statistics(df: pd.DataFrame) -> Dict:
    df_ok = df[df['status'] == 'OK']
    df_not_find = df[df['status'] == 'NAO_ENCONTRADO']
    df_error_api = df[df['status'] == 'ERRO_API']

    stats = {
        "total_municipios": int(len(df)),
        "total_ok": int(len(df_ok)),
        "total_nao_encontrado": int(len(df_not_find)),
        "total_erro_api": int(len(df_error_api)),
        "pop_total_ok": int(df_ok['populacao_input'].sum()),
        # Agrupa os resultados por regiao, obtendo a média da população se o municipio estiver
        # com status OK
        "medias_por_regiao": df_ok.groupby('regiao')['populacao_input'].mean().round(2).to_dict() if not df_ok.empty else {}
    }

    return stats

def save_csv(df: pd.DataFrame, output_file: str):
    df.to_csv(output_file, index=False, encoding='utf-8')

def submit(stats: Dict, url: str, token: str) -> Dict:
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json" 
    }
    response = requests.post(url, json={"stats": stats}, headers=headers)
    response.raise_for_status()
    return response.json()