"""Confere o arquivo novo antes de publicar. Lista vazia = pode publicar."""

# Banco do Brasil, Caixa, Itaú Unibanco, Bradesco, Santander.
GRANDES = ["00000000", "00360305", "60701190", "60746948", "90400888"]


def conferir(novo: dict, publicado, minimo: int) -> list:
    erros = []
    insts = novo.get("instituicoes") or []
    if len(insts) < minimo:
        erros.append(f"só {len(insts)} instituições (mínimo {minimo})")
    por_codigo = {i["c"]: i for i in insts}
    for c in GRANDES:
        i = por_codigo.get(c)
        if i is None:
            erros.append(f"falta a instituição {c}")
        elif not i["serie"] or i["serie"][-1].get("b") is None:
            erros.append(f"{c} sem índice de Basileia no último trimestre")
    if isinstance(publicado, dict) and isinstance(publicado.get("data_base"), str):
        if novo.get("data_base", "") < publicado["data_base"]:
            erros.append(f"data-base {novo.get('data_base')} anterior à publicada "
                         f"{publicado['data_base']}")
    return erros
