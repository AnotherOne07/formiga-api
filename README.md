# formiga-api - PROCESSAMENTO DE DADOS IBGE

- Adotei o carregamento dos dados do IBGE em memória e estruturá-los em um Dict
evitando que o programa se tornasse refém da disponibilidade e política de
acesso da API do IBGE
- Em relação ao tratamento de dados, adotei por normalizar os nomes dos municípios, removendo caracteres especiais e 
transformar tudo em minúsculo para evitar problemas com case sensitive e minúcias de escrita.
- Sobre a classificação dos STATUS, decidi por agrupar os municípios por nome
e classificar como AMBÍGUO para quando houver repetição em UFs diferentes
- Para tratar erros de digitação optei por utilizar a biblioteca nativa do python, 
que honestamente não conhecia mas serviu perfeitamente para esse projeto, visto que
precisava de uma opção leve de comparar similaridade entre sequencias

## Objetivos principais (Mínimo)
- [x] Implementação básica da API
- [x] Integração com API de correção

## Objetivos específicos adicionais
- [ ] Deploy API
- [ ] Implementar testes unitários
- [ ] Dockerizar aplicação
- [x] Documentação
- [ ] Logs automáticos

## GUIA DE EXECUÇÃO

### Requisitos & Execução
- Ter o Python 3.12.x instalado na máquina
- Ter o pip (Gerenciador de pacotes instalado)
- Caso opte por rodar em um ambiente virtual será necessário ter o pacote venv instalado no python do SO.
- Na raíz do projeto, instale as depedências utilizando "pip install -r requirements.txt"
- Para executar utilize o comando "python -m src.core" (Na raiz do projeto) (WINDOWS)
- "python3 -m src.core" (LINUX)