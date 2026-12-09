import copy

from conferencia import GRANDES, conferir


def ponto(b=0.15):
    return {"d": "2025-06", "b": b, "cp": 0.1, "ra": 0.05, "l": 1, "a": 1}


def novo(n=100, data="2025-06"):
    inst = [{"c": c, "n": c, "nb": c, "cf": None, "s": "S1", "t": "Banco", "serie": [ponto()]} for c in GRANDES]
    inst += [{"c": f"{k:08d}", "n": "x", "nb": "x", "cf": None, "s": None, "t": "t", "serie": []}
             for k in range(10, 10 + n - len(GRANDES))]
    return {"versao": 1, "data_base": data, "gerado_em": "x", "instituicoes": inst}


def test_ok():
    assert conferir(novo(), None, minimo=100) == []


def test_poucas_instituicoes():
    assert any("instituições" in m for m in conferir(novo(n=50), None, minimo=100))


def test_falta_grande():
    b = novo()
    b["instituicoes"] = [i for i in b["instituicoes"] if i["c"] != "00360305"]
    assert any("00360305" in m for m in conferir(b, None, minimo=50))


def test_grande_sem_basileia():
    b = novo()
    b["instituicoes"][0]["serie"] = [ponto(None)]
    assert any("Basileia" in m for m in conferir(b, None, minimo=50))


def test_data_base_anterior_a_publicada():
    assert any("data-base" in m for m in conferir(novo(data="2025-03"), novo(), minimo=50))


def test_mesma_data_publicada_e_aceita():
    assert conferir(novo(), novo(), minimo=50) == []


def test_publicado_ilegivel_nao_bloqueia():
    assert conferir(novo(), {"lixo": 1}, minimo=50) == []
