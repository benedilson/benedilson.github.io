"""Monta o bancos.json a partir das respostas do IF.data (função pura, sem rede)."""

ACENTOS = {
    "á": "a", "à": "a", "â": "a", "ã": "a", "ä": "a",
    "é": "e", "ê": "e", "è": "e", "ë": "e",
    "í": "i", "î": "i", "ì": "i", "ï": "i",
    "ó": "o", "ô": "o", "õ": "o", "ò": "o", "ö": "o",
    "ú": "u", "û": "u", "ù": "u", "ü": "u",
    "ç": "c", "ñ": "n",
}

# Mesmas contas que o app usa (IF.data, TipoInstituicao=1).
CONTAS = {
    "79664": "b",    # Índice de Basileia
    "79659": "cp",   # Índice de Capital Principal
    "79661": "ra",   # Razão de Alavancagem
    "141870": "l",   # Lucro Líquido (reais)
    "140220": "a",   # Ativo Total (reais)
}
INDICES = {"b", "cp", "ra"}
DINHEIRO = {"l", "a"}

# Índices vêm em fração; fora desta faixa é erro de informação de instituição minúscula.
FAIXA_INDICE = (-1.0, 5.0)

# Tipos que não captam dinheiro do investidor comum: ficam fora da busca.
TIPOS_EXCLUIDOS = {
    "Sociedade Corretora de TVM",
    "Sociedade Distribuidora de TVM",
    "Sociedade Corretora de Câmbio",
    "Administradora de Consórcio",
    "Confederação de Serviços",
    "Instituição de Pagamento não sujeita a autorização pelo BCB",
}


def normalizar(texto: str) -> str:
    """Mesma regra de lib/dominio/busca.dart."""
    saida = []
    for ch in texto.lower():
        c = ACENTOS.get(ch, ch)
        saida.append(c if ("a" <= c <= "z" or "0" <= c <= "9") else " ")
    return " ".join("".join(saida).split())


def _data(anomes: str) -> str:
    return f"{anomes[:4]}-{anomes[4:]}"


def _indexar(valores):
    """{CodInst: {chave: saldo}}"""
    idx = {}
    for v in valores:
        chave = CONTAS.get(v["Conta"])
        if chave is None:
            continue
        idx.setdefault(v["CodInst"], {})[chave] = v["Saldo"]
    return idx


def _ponto(anomes, dados):
    p = {"d": _data(anomes)}
    for chave in ("b", "cp", "ra", "l", "a"):
        s = dados.get(chave)
        if s is not None and chave in INDICES and not (FAIXA_INDICE[0] <= s <= FAIXA_INDICE[1]):
            s = None
        if s is not None and chave in DINHEIRO:
            s = round(s * 100)
        p[chave] = s
    return p


def montar(cadastros: dict, valores: dict, gerado_em: str) -> dict:
    """cadastros e valores: {"AAAAMM": [registros da API]}. O cadastro do
    trimestre mais recente define quem entra e com qual nome/segmento."""
    meses = sorted(cadastros)
    ultimo = meses[-1]
    idx = {am: _indexar(valores.get(am, [])) for am in meses}
    cad_por_mes = {am: {c["CodInst"]: c for c in cadastros[am]} for am in meses}

    instituicoes = []
    for c in cadastros[ultimo]:
        if c.get("Situacao") != "A" or c.get("SegmentoTb") in TIPOS_EXCLUIDOS:
            continue
        serie = []
        for am in meses:
            c_mes = cad_por_mes[am].get(c["CodInst"], c)
            chave = c_mes.get("CodConglomeradoPrudencial") or c_mes["CodInst"]
            serie.append(_ponto(am, idx[am].get(chave, {})))
        instituicoes.append({
            "c": c["CodInst"],
            "n": c["NomeInstituicao"],
            "nb": normalizar(c["NomeInstituicao"]),
            "cf": c.get("CodConglomeradoFinanceiro"),
            "pr": c.get("CodConglomeradoPrudencial"),
            "s": c.get("Sr"),
            "t": c.get("SegmentoTb") or "",
            "serie": serie,
        })
    instituicoes.sort(key=lambda i: i["c"])
    return {"versao": 1, "data_base": _data(ultimo), "gerado_em": gerado_em,
            "instituicoes": instituicoes}
