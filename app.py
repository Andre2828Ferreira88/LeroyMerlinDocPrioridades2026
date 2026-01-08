import re
from flask import Flask, render_template, request, jsonify
import gspread
from google.oauth2.service_account import Credentials

# ===============================
# CONFIGURAÇÕES
# ===============================
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
SHEET_ID = "13a2-u3eW73NtRa5lYg_Kq5H37rYYjO1MIRcefuYSb4k"
WORKSHEET_NAME = "Respostas ao formulário 1"  # ajuste se o nome da aba for diferente
CREDS_FILE = "credentials.json"

COL_CNPJ = "Informe o CNPJ do prestador / empresa que deseja priorizar"
COL_STATUS_PREST = "STATUS (ACEITO/PENDENTE)"
COL_STATUS_INST = "STATUS (ACEITO/PENDENTE)2"
COL_PROBLEMA_CPF = "Problema CPF"
COL_PROBLEMAS = "PROBLEMAS / DESCRIÇÃO"
COL_STATUS_COMPLETO = "STATUS COMPLETO"
COL_OBS = "observação"
COL_DATA_VERIF = "data de verificação dos documentos"
COL_RESP = "responsavel pela verificação"
COL_CARIMBO = "Carimbo de data/hora"
COL_EMAIL = "Endereço de e-mail"
COL_VAGAS = "Você já verificou na planilha de vagas se há necessidade para este CNPJ?"

app = Flask(__name__)

# ===============================
# FUNÇÕES
# ===============================
def limpar_cnpj(valor):
    if not valor:
        return ""
    return "".join(re.findall(r"\d", str(valor)))


def get_sheet():
    creds = Credentials.from_service_account_file(CREDS_FILE, scopes=SCOPES)
    gc = gspread.authorize(creds)
    sh = gc.open_by_key(SHEET_ID)
    return sh.worksheet(WORKSHEET_NAME)

def buscar_cnpjs(cnpj_input):
    # separa por vírgula ou quebra de linha
    entradas = re.split(r"[,\n]", cnpj_input)

    cnpjs_limpos = []
    for e in entradas:
        numeros = limpar_cnpj(e)
        if len(numeros) >= 14:
            cnpjs_limpos.append(numeros[-14:])

    if not cnpjs_limpos:
        return None, "Nenhum CNPJ válido informado"

    ws = get_sheet()
    dados = ws.get_all_records()

    resultados = []

    for cnpj in cnpjs_limpos:
        encontrados = []

        for r in dados:
            linha = " ".join(str(v) for v in r.values() if v)
            numeros_linha = limpar_cnpj(linha)

            if len(numeros_linha) >= 14 and cnpj in numeros_linha:
                encontrados.append(r)

        if encontrados:
            r = encontrados[-1]

            status_prest = (r.get(COL_STATUS_PREST) or "").upper()
            status_inst = (r.get(COL_STATUS_INST) or "").upper()
            problema_cpf = (r.get(COL_PROBLEMA_CPF) or "").upper()

            status_completo = (r.get(COL_STATUS_COMPLETO) or "").upper()
            if not status_completo:
                if status_prest == "ACEITO" and status_inst == "ACEITO" and problema_cpf != "SIM":
                    status_completo = "COMPLETO"
                else:
                    status_completo = "PENDENTE"

            resultados.append({
                "cnpj": cnpj,
                "status_completo": status_completo,
                "status_prestador": status_prest,
                "status_instalador": status_inst,
                "problema_cpf": problema_cpf or "NÃO",
                "data_verificacao": r.get(COL_DATA_VERIF, ""),
                "responsavel": r.get(COL_RESP, ""),
                "observacao": r.get(COL_OBS, "")
            })
        else:
            resultados.append({
                "cnpj": cnpj,
                "erro": "Não encontrado"
            })

    return resultados, None





# ===============================
# ROTAS
# ===============================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/buscar")
def api_buscar():
    cnpj = request.args.get("cnpj", "")
    dados, erro = buscar_cnpjs(cnpj)
    if erro:
        return jsonify({"ok": False, "erro": erro}), 404
    return jsonify({"ok": True, "dados": dados})

# ===============================
# START
# ===============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)


