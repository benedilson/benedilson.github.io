import datetime as dt
import json
from pathlib import Path

import coletor
import gerar

F = Path(__file__).parent / "fixtures"


def carregar(nome):
    return json.loads((F / nome).read_text(encoding="utf-8"))["value"]


class ApiFalsa:
    """Responde 202503 e 202506 com as fixtures; o resto vem vazio."""
    trimestres = staticmethod(coletor.trimestres)

    def ultimo_disponivel(self, ano, mes, baixar):
        return coletor.ultimo_disponivel(ano, mes, baixar)

    def baixar_cadastro(self, am):
        p = F / f"cadastro_{am}.json"
        return carregar(p.name) if p.exists() else []

    def baixar_valores(self, am, rel):
        p = F / f"valores_{am}.json"
        return carregar(p.name) if (p.exists() and rel == "1") else []


def test_trimestres():
    assert coletor.trimestres("202506", 4) == ["202409", "202412", "202503", "202506"]


def test_candidatos_a_partir_de_hoje():
    assert coletor.candidatos(2026, 12)[:2] == ["202609", "202606"]
    assert coletor.candidatos(2026, 1)[:1] == ["202512"]
    assert coletor.candidatos(2026, 3)[:1] == ["202512"]


def test_ultimo_disponivel_pula_trimestre_vazio():
    vazios = {"202509"}
    assert coletor.ultimo_disponivel(2025, 12, lambda am, r: [] if am in vazios else [1]) == "202506"


def test_gera_arquivo(tmp_path):
    saida = tmp_path / "bancos.json"
    assert gerar.gerar(saida, 5, dt.date(2025, 8, 1), ApiFalsa()) == 0
    b = json.loads(saida.read_text(encoding="utf-8"))
    assert b["data_base"] == "2025-06"
    assert len(b["instituicoes"]) >= 5


def test_recusa_mantem_publicado(tmp_path):
    saida = tmp_path / "bancos.json"
    saida.write_text('{"data_base": "2030-01", "instituicoes": []}', encoding="utf-8")
    assert gerar.gerar(saida, 5, dt.date(2025, 8, 1), ApiFalsa()) == 1
    assert json.loads(saida.read_text(encoding="utf-8"))["data_base"] == "2030-01"


def test_minimo_alto_recusa(tmp_path):
    saida = tmp_path / "bancos.json"
    assert gerar.gerar(saida, 10_000, dt.date(2025, 8, 1), ApiFalsa()) == 1
    assert not saida.exists()
