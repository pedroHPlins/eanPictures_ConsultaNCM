import pandas as pd
import requests
import json
import shelve

#Função que retorna Código NCM e Descrição do Produto com base no EAN
def get_ncm_from_ean(ean_code):
    url = f"http://www.eanpictures.com.br:9000/api/desc/{ean_code}"

    # Verifica se código de barras existe no cache
    if ean_code in db:
        prod = db[ean_code]
        ncm = prod.get("NCM")
        desc = prod.get("DESC")
        cest = prod.get("CEST")
        onshelf = True # Variavel que valida se informação já está em cache
        return ncm, desc, cest, onshelf

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)
        data = response.json()
        onshelf = False
        if data.get("Status") == "200" and "Ncm" in data:
            return data["Ncm"], data["Nome"], data["Cest_Codigo"], onshelf
        elif data.get("Status") == "404":
            return "NCM_NAO_ENCONTRADO", "DESCRICAO_NAO_ENCONTRADA", "CEST_NAO_ENCONTRADO", onshelf
        else:
            return "ERRO_API", "ERRO_API", "ERRO_API", onshelf
    except requests.exceptions.RequestException as e:
        print(f"Erro ao consultar EAN {ean_code}: {e}")
        return "ERRO_CONEXAO", "ERRO_CONEXAO", "ERRO_API", onshelf
    except json.JSONDecodeError:
        print(f"Erro ao decodificar JSON para EAN {ean_code}: {response.text}")
        return "ERRO_JSON", "ERRO_JSON", "ERRO_JSON", onshelf
    
#Função que lê o arquivo excel e gera outro arquivo com as consultas realizadas
def process_excel_file(input_file, output_file):
    try:
        df = pd.read_excel(input_file)
    except FileNotFoundError:
        print(f"Erro: Arquivo {input_file} não encontrado.")
        return
    except Exception as e:
        print(f"Erro ao ler o arquivo Excel: {e}")
        return

    if 'Codigo' not in df.columns:
        print("Erro: Coluna 'Codigo' não encontrada no arquivo Excel.")
        return

    # Certifica-se de que a coluna 'Codigo' é do tipo string para evitar problemas com EANs que podem ser lidos como números
    df['Codigo'] = df['Codigo'].astype(str)

    # Inicializa a coluna NCM_API se não existir
    if 'NCM_API' not in df.columns:
        df['NCM_API'] = None
        df['NCM_API'] = df['NCM_API'].astype(str)
    
    # Inicializa a coluna DESC_API se não existir
    if 'DESC_API' not in df.columns:
        df['DESC_API'] = None
        df['DESC_API'] = df['DESC_API'].astype(str)

    # Inicializa a coluna CEST_API se não existir
    if 'CEST_API' not in df.columns:
        df['CEST_API'] = None
        df['CEST_API'] = df['CEST_API'].astype(str)

    for index, row in df.iterrows():
        ean_code = row['Codigo']
        if pd.isna(ean_code) or ean_code.strip() == '':
            df.at[index, 'NCM_API'] = 'EAN_VAZIO'
            df.at[index, 'DESC_API'] = 'EAN_VAZIO'
            df.at[index, 'CEST_API'] = 'EAN_VAZIO'
            continue
        
        # Verifica se o NCM_API é valido
        if len(ean_code) < 8 :
            df.at[index, 'NCM_API'] = 'EAN_INVALIDO'
            df.at[index, 'DESC_API'] = 'EAN_INVALIDO'
            df.at[index, 'CEST_API'] = 'EAN_INVALIDO'
            continue

        # Verifica se o NCM_API já foi preenchido para evitar consultas repetidas
        if pd.isna(row['NCM_API']) or row['NCM_API'] == 'None':
            ncm, desc, cest, onshelf = get_ncm_from_ean(ean_code)

            if onshelf == False and ncm != "NCM_NAO_ENCONTRADO":
                db[ean_code] = {'NCM': ncm, 'DESC':desc, 'CEST':cest}
            
            df.at[index, 'NCM_API'] = ncm
            df.at[index, 'DESC_API'] = desc
            df.at[index, 'CEST_API'] = cest
            print(f"{index + 1} - EAN: {ean_code}, NCM_API: {ncm}, DESC: {desc}, CEST: {cest}")
        else:
            print(f"EAN: {ean_code}, NCM_API já preenchido: {row['NCM_API']}")

    try:
        df['NCM_API'] = df['NCM_API'].str.zfill(8) 
        df['CEST_API'] = df['CEST_API'].str.zfill(7) 
        df.to_excel(output_file, index=False)
        print(f"Arquivo processado salvo como {output_file}")
    except Exception as e:
        print(f"Erro ao salvar o arquivo Excel: {e}")

if __name__ == "__main__":
    db = shelve.open("ean_ncm")
    if db == '':
        db = {[{}]}

    input_excel_path = "COD_Consulta.xlsx" #CAMINHO DA PLANILHA DE ENTRADA
    output_excel_path = "COD_Consulta_NCM_Atualizado.xlsx" #CAMINHO DA PLANILHA DE SAIDA
    process_excel_file(input_excel_path, output_excel_path)

    print(len(db),"Produto(s) registrado(s) em cache") 

    db.close()

