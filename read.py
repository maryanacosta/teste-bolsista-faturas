# Desenvolva aqui sua atividade
import pdfplumber
import re
import pandas as pd

def extrair_dados(fatura_cpfl):
    texto_extraido = "" # texto que vai ser extraido da fatura completa
    
    # leitura do arquivo e extracao do texto
    with pdfplumber.open(fatura_cpfl) as pdf:
        for pagina in pdf.pages:
            texto = pagina.extract_text()
            if texto:
                texto_extraido += texto

    # analise dos dados (re)

    # extraindo o número da instalação
    instalacao = re.search(r"INSTALAÇÃO.*?(\d{8})", texto_extraido, re.DOTALL)
    num_instalacao = instalacao.group(1) if instalacao else "Não encontrado"

    # extraindo mês de referência
    referencia = re.search(r"([A-Z]{3}/\d{2,4})", texto_extraido)
    mes_ref = referencia.group(1) if referencia else "Não encontrado"

    # extraindo tarifa cheia (soma de TUSD + TE com impostos)
    tarifas = re.findall(r"(\d+,\d{8})", texto_extraido)
    if len(tarifas) >= 2:
        # TUSD + TE
        tarifa_total = float(tarifas[0].replace(',', '.')) + float(tarifas[1].replace(',', '.'))
    else:
        tarifa_total = 0.0

    # extraindo valor da distribuidora
    valor_dist = re.search(r"(?:Total Consolidado|Total Distribuidora)\s+([\d,.]+)", texto_extraido)
    valor_distribuidora = valor_dist.group(1) if valor_dist else "0,00"

    # somatório de energia injetada
    valores_injetados = re.findall(r"Energ Atv Inj.*?(\d+,\d+)-", texto_extraido)

    soma_injetada = 0
    for v in valores_injetados:
        soma_injetada += float(v.replace(',', '.'))

    # organizando os dados
    dados = {
        "Campo": [
            "Instalação", 
            "Referência", 
            "Tarifa cheia (com impostos)", 
            "Valor da distribuidora", 
            "Somatório de energia injetada"
        ],
        "Valor": [
            num_instalacao,
            mes_ref,
            f"R$ {tarifa_total:.6f}",
            f"R$ {valor_distribuidora}",
            f"R$ {soma_injetada:.2f}"
        ]
    }

    df = pd.DataFrame(dados)
    return df

# chamando a funcao
df_fatura = extrair_dados("fatura_cpfl.pdf")

# saída identada
print(f"\n{'Campo':<35} {'Valor':<20}")
for _, linha in df_fatura.iterrows():
    print(f"{linha['Campo']:<35} {linha['Valor']:<20}")

