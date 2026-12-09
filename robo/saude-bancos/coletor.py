"""Acesso à API OData IF.data do Banco Central (só biblioteca padrão)."""
import json
import time
import urllib.parse
import urllib.request

BASE = "https://olinda.bcb.gov.br/olinda/servico/IFDATA/versao/v1/odata"


def _get(caminho: str, tentativas: int = 3) -> list:
    url = f"{BASE}/{caminho}&$format=json"
    url = urllib.parse.quote(url, safe=":/?&=@$'(),")
    erro = None
    for n in range(tentativas):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))["value"]
        except Exception as e:  # rede instável do BC: tenta de novo
            erro = e
            time.sleep(5 * (n + 1))
    raise RuntimeError(f"falha ao baixar {caminho}: {erro}")


def baixar_cadastro(anomes: str) -> list:
    return _get(f"IfDataCadastro(AnoMes=@AnoMes)?@AnoMes={anomes}")


def baixar_valores(anomes: str, relatorio: str) -> list:
    return _get("IfDataValores(AnoMes=@AnoMes,TipoInstituicao=@TipoInstituicao,"
                f"Relatorio=@Relatorio)?@AnoMes={anomes}&@TipoInstituicao=1"
                f"&@Relatorio='{relatorio}'")


def trimestres(ultimo: str, n: int = 8) -> list:
    """Os n trimestres até `ultimo` (AAAAMM), em ordem crescente."""
    ano, mes = int(ultimo[:4]), int(ultimo[4:])
    saida = []
    for _ in range(n):
        saida.append(f"{ano}{mes:02d}")
        mes -= 3
        if mes <= 0:
            mes += 12
            ano -= 1
    return list(reversed(saida))


def candidatos(hoje_ano: int, hoje_mes: int, quantos: int = 4) -> list:
    """Trimestres fechados mais recentes primeiro, a partir da data de hoje."""
    mes = (hoje_mes - 1) // 3 * 3
    ano = hoje_ano
    if mes == 0:
        mes, ano = 12, ano - 1
    return list(reversed(trimestres(f"{ano}{mes:02d}", quantos)))


def ultimo_disponivel(hoje_ano: int, hoje_mes: int, baixar=baixar_valores) -> str:
    for am in candidatos(hoje_ano, hoje_mes):
        if baixar(am, "1"):
            return am
    raise RuntimeError("nenhum trimestre recente disponível no IF.data")
