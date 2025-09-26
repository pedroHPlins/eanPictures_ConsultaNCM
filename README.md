# eanPictures_ConsultaNCM

Este repositório contém um script Python desenvolvido para consultar informações de NCM (Nomenclatura Comum do Mercosul) e descrição de produtos com base em códigos EAN (European Article Number). O script lê uma planilha Excel de entrada, realiza consultas a uma API externa e gera uma nova planilha Excel com os dados enriquecidos.

## Funcionalidades

*   **Consulta de NCM e Descrição:** Utiliza uma API (`http://www.eanpictures.com.br:9000/api/desc/{ean_code}`) para obter o NCM e a descrição de um produto a partir do seu código EAN.
*   **Processamento de Planilhas Excel:** Lê dados de uma planilha Excel (`COD_Consulta.xlsx` por padrão), processa cada linha e salva os resultados em uma nova planilha (`COD_Consulta_NCM_Atualizado.xlsx` por padrão).
*   **Cache Local:** Implementa um sistema de cache (`shelve`) para armazenar resultados de consultas EAN já realizadas, evitando chamadas repetitivas à API e otimizando o desempenho.
*   **Tratamento de Erros:** Inclui tratamento de erros para arquivos não encontrados, problemas de leitura de Excel, falhas na API e erros de decodificação JSON.
*   **Validação de EAN:** Verifica se o código EAN é válido (não vazio e com comprimento mínimo de 8 caracteres).

## Como Usar

### Pré-requisitos

Certifique-se de ter o Python instalado (versão 3.x recomendada) e as seguintes bibliotecas Python:

*   `pandas`
*   `requests`
*   `json` (geralmente já incluído no Python)
*   `shelve` (geralmente já incluído no Python)

Você pode instalar as bibliotecas necessárias usando `pip`:

```bash
pip install pandas requests
```

### Estrutura de Arquivos

O script espera uma planilha Excel de entrada com uma coluna chamada `Codigo` que contenha os códigos EAN. As colunas `NCM_API` e `DESC_API` serão criadas ou atualizadas com os resultados da consulta.

*   `COD_Consulta.xlsx`: Planilha de entrada com os códigos EAN.
*   `COD_Consulta_NCM_Atualizado.xlsx`: Planilha de saída com os NCMs e descrições consultados.
*   `eanPicturesNCM.py`: O script Python principal.
*   `cache/ean_ncm.dat`: Arquivo de cache gerado pelo script para armazenar resultados de consultas.

### Execução

1.  **Clone o repositório** (ou baixe os arquivos):

    ```bash
    git clone https://github.com/pedroHPlins/eanPictures_ConsultaNCM.git
    cd eanPictures_ConsultaNCM
    ```

2.  **Prepare sua planilha de entrada:** Certifique-se de que `COD_Consulta.xlsx` esteja no mesmo diretório do script ou atualize a variável `input_excel_path` no script com o caminho correto.

3.  **Execute o script:**

    ```bash
    python eanPicturesNCM.py
    ```

    O script irá processar a planilha, exibir o progresso no console e salvar a planilha de saída em `COD_Consulta_NCM_Atualizado.xlsx`.

## Estrutura do Código

*   `get_ncm_from_ean(ean_code)`:
    *   Função responsável por consultar a API `eanpictures.com.br` para obter o NCM e a descrição de um EAN.
    *   Verifica o cache antes de fazer a requisição HTTP.
    *   Retorna o NCM, a descrição e um booleano indicando se a informação veio do cache (`onshelf`).
    *   Lida com diferentes status de resposta da API (200, 404) e erros de conexão/JSON.

*   `process_excel_file(input_file, output_file)`:
    *   Função principal que orquestra a leitura e escrita das planilhas Excel.
    *   Lê a planilha de entrada usando `pandas`.
    *   Garante que a coluna `Codigo` exista e seja do tipo string.
    *   Itera sobre cada linha da planilha, chamando `get_ncm_from_ean` para cada EAN.
    *   Atualiza as colunas `NCM_API` e `DESC_API` com os resultados.
    *   Salva a planilha processada no arquivo de saída.

*   `if __name__ == "__main__"`:
    *   Bloco de execução principal que inicializa o cache (`shelve`), define os caminhos dos arquivos de entrada e saída e chama `process_excel_file`.

## API Utilizada

O script utiliza a API `http://www.eanpictures.com.br:9000/api/desc/{ean_code}` para realizar as consultas. Esta API retorna um JSON contendo o NCM e a descrição do produto associado ao EAN fornecido.

## Cache

Um sistema de cache local é implementado usando a biblioteca `shelve` do Python. Isso significa que, uma vez que um EAN é consultado com sucesso, seu NCM e descrição são armazenados localmente. Consultas subsequentes para o mesmo EAN serão atendidas pelo cache, reduzindo a carga na API externa e acelerando o processamento.

O arquivo de cache é salvo em `.cache/ean_ncm.dat`.

## Tratamento de Erros

O script inclui mecanismos para lidar com as seguintes situações:

*   **`FileNotFoundError`:** Se a planilha de entrada não for encontrada.
*   **`Exception` (leitura de Excel):** Erros gerais durante a leitura do arquivo Excel.
*   **Coluna `Codigo` ausente:** Se a coluna `Codigo` não for encontrada na planilha de entrada.
*   **EAN Inválido/Vazio:** EANs vazios ou com menos de 8 dígitos são marcados como `EAN_VAZIO` ou `EAN_INVALIDO`.
*   **`requests.exceptions.RequestException`:** Erros de conexão ou HTTP ao consultar a API.
*   **`json.JSONDecodeError`:** Erros ao decodificar a resposta JSON da API.
*   **Status `404` da API:** Indica que o NCM não foi encontrado para o EAN.

## Contribuição

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues para relatar bugs ou sugerir melhorias, ou enviar pull requests com novas funcionalidades ou correções.

## Licença

Este projeto está licenciado sob a [Licença MIT](LICENSE).
