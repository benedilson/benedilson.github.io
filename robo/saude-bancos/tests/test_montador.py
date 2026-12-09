import json
from pathlib import Path

from montador import montar, normalizar

F = Path(__file__).parent / "fixtures"


def carregar(nome):
    return json.loads((F / nome).read_text(encoding="utf-8"))["value"]


def base():
    cadastros = {am: carregar(f"cadastro_{am}.json") for am in ("202503", "202506")}
    valores = {am: carregar(f"valores_{am}.json") for am in ("202503", "202506")}
    return montar(cadastros, valores, gerado_em="2026-12-09T00:00:00Z")


def por_codigo(b):
    return {i["c"]: i for i in b["instituicoes"]}


def test_cabecalho():
    b = base()
    assert b["versao"] == 1
    assert b["data_base"] == "2025-06"
    assert b["gerado_em"] == "2026-12-09T00:00:00Z"


def test_grandes_com_serie_em_ordem():
    i = por_codigo(base())
    for c in ["00000000", "00360305", "60701190", "60746948", "90400888"]:
        assert [p["d"] for p in i[c]["serie"]] == ["2025-03", "2025-06"]
        assert i[c]["s"] == "S1"
    bb = i["00000000"]["serie"][-1]
    assert abs(bb["b"] - 0.141437998015428) < 1e-12
    assert bb["a"] == 243856553479151  # reais -> centavos
    assert bb["l"] == 1003949936624


def test_indicadores_vem_do_conglomerado_prudencial():
    i = por_codigo(base())
    # Itaú Unibanco usa os números de C0080099
    assert i["60701190"]["serie"][-1]["b"] is not None
    assert i["60701190"]["cf"] == "C0010069"
    assert i["60701190"]["pr"] == "C0080099"


def test_instituicao_independente_tem_pr_nulo():
    sem = [i for i in base()["instituicoes"] if i["pr"] is None]
    assert sem, "a fixture deveria ter alguma instituição fora de conglomerado prudencial"


def test_instituicao_inativa_fica_fora():
    assert "01542356" not in por_codigo(base())


def test_master_sem_dados_continua_na_lista():
    m = por_codigo(base())["33923798"]
    assert m["serie"][-1]["b"] is None  # sem dados em 2025-06
    assert m["serie"][0]["b"] is not None  # tinha em 2025-03


def test_nome_busca():
    assert por_codigo(base())["60701190"]["nb"] == "itau unibanco s a"
    assert normalizar("Crédito, Financiamento & Investimento") == "credito financiamento investimento"
    assert normalizar("  Banco  do   Brasil-S/A ") == "banco do brasil s a"
    assert normalizar("1ª Ordem º") == "1 ordem"


def test_indice_absurdo_e_anulado():
    cad = {"202506": [{"CodInst": "11111111", "NomeInstituicao": "X", "Sr": "S5", "SegmentoTb": "Banco Múltiplo",
                       "Situacao": "A", "CodConglomeradoFinanceiro": None, "CodConglomeradoPrudencial": None}]}
    val = {"202506": [{"CodInst": "11111111", "Conta": "79664", "Saldo": 72.7},
                      {"CodInst": "11111111", "Conta": "79659", "Saldo": -30.5},
                      {"CodInst": "11111111", "Conta": "79661", "Saldo": 0.05}]}
    p = montar(cad, val, gerado_em="x")["instituicoes"][0]["serie"][0]
    assert p["b"] is None and p["cp"] is None and p["ra"] == 0.05


def test_tipos_sem_relevancia_para_investidor_ficam_fora():
    cad = {"202506": [{"CodInst": "22222222", "NomeInstituicao": "Y CORRETORA", "Sr": None,
                       "SegmentoTb": "Sociedade Corretora de TVM", "Situacao": "A",
                       "CodConglomeradoFinanceiro": None, "CodConglomeradoPrudencial": None}]}
    assert montar(cad, {"202506": []}, gerado_em="x")["instituicoes"] == []
