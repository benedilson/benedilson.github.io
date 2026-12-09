"""Gera saude-bancos/bancos.json. Uso: python gerar.py <arquivo_saida> [--minimo N]

Sai com código 1 (sem gravar nada) se a conferência recusar o arquivo novo."""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import coletor
from conferencia import conferir
from montador import montar

MINIMO_PADRAO = 1280  # ~90% das 1.424 de 2026-06


def gerar(saida: Path, minimo: int, hoje: dt.date, api=coletor) -> int:
    ultimo = api.ultimo_disponivel(hoje.year, hoje.month, api.baixar_valores)
    meses = api.trimestres(ultimo, 8)
    cadastros, valores = {}, {}
    for am in meses:
        cadastros[am] = api.baixar_cadastro(am)
        valores[am] = api.baixar_valores(am, "1") + api.baixar_valores(am, "5")
        print(f"{am}: {len(cadastros[am])} no cadastro, {len(valores[am])} valores")

    agora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    novo = montar(cadastros, valores, gerado_em=agora)

    publicado = None
    if saida.exists():
        try:
            publicado = json.loads(saida.read_text(encoding="utf-8"))
        except ValueError:
            publicado = None

    erros = conferir(novo, publicado, minimo)
    if erros:
        print("RECUSADO, arquivo publicado mantido:", *erros, sep="\n - ")
        return 1
    if publicado and publicado.get("data_base") == novo["data_base"] and \
            publicado.get("instituicoes") == novo["instituicoes"]:
        print("Sem mudança nos dados.")
        return 0
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(json.dumps(novo, ensure_ascii=False, separators=(",", ":")),
                     encoding="utf-8")
    print(f"Gravado {saida} ({saida.stat().st_size} bytes, "
          f"{len(novo['instituicoes'])} instituições, data-base {novo['data_base']})")
    return 0


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("saida", type=Path)
    p.add_argument("--minimo", type=int, default=MINIMO_PADRAO)
    a = p.parse_args()
    sys.exit(gerar(a.saida, a.minimo, dt.date.today()))
