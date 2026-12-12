"""H1 das vagas cheias (v049 E1.1562): os briefs já disparados, que o `forge-check` (H1b) tira dos briefs prontos.
Duas fontes, sem gravar nada novo: o registro do hook `agentes` (brief em voo) e o `Cobre:` do selo contra as etapas
fechadas (brief cujo agente terminou). Só leitura, sem rede, sem git, sem subprocesso. Na dúvida, None, nunca lista
parcial: a lista parcial faria o brief em voo parecer pronto e levaria a disparo dobrado. Sem chamador até o H1b.
Só o clone do Forge: em projeto, o `arquivo_de_estado` do hook acha a cópia principal pelo git, e com o git falho
leria a worktree e daria lista vazia; ali a função dá None até o H1b decidir os projetos."""
import sys
from pathlib import Path

TETO_DOS_DISPARADOS = 256


def modulo_agentes():
    """O hook `agentes` (dono do `agentes.json` e da leitura dele), importado de hooks/ como o `forge_estado.vigia()`."""
    pasta = str(Path(__file__).resolve().parent.parent / "hooks")
    sys.path.insert(0, pasta)
    try:
        import agentes
    finally:
        sys.path.remove(pasta)
    return agentes


def em_voo(estado, selados):
    """Os pares de cada registro de `agentes[]` (o vencido também: até o hook o dar como interrompido, a dúvida conta) com a
    forma gravada, mais todo selado do mesmo caminho (o reselo com hash novo enquanto o antigo roda). `interrompidos` fica
    fora: o caído está pronto para relançar."""
    agentes = modulo_agentes()
    pares = []
    for registro in estado.get("agentes", []):
        if not isinstance(registro, dict):
            continue
        for brief in agentes.briefs_validos(registro):
            pares.append({"caminho": brief["caminho"], "sha256": brief["sha256"]})
            pares.extend({"caminho": c, "sha256": h} for c, h, _cobre in selados if c == brief["caminho"])
    return pares


def fechados(selados, etapas_fechadas):
    """Os selados cujo `Cobre:` não é vazio e está todo em `etapas_fechadas` (entregues ou feitas)."""
    return [{"caminho": c, "sha256": h} for c, h, cobre in selados if cobre and set(cobre).issubset(etapas_fechadas)]


def ler_disparados(raiz, selados, etapas_fechadas):
    """`[{"caminho", "sha256"}]` dos briefs disparados, sem repetição e em ordem (caminho, sha256), ou None se o estado é
    ilegível, se a raiz não é clone do Forge, se ela não tem diretório comum ou se a união passa de TETO_DOS_DISPARADOS.
    `selados`: `[(caminho, sha256, cobre)]`; `etapas_fechadas`: conjunto dos ids de etapa entregue ou feita."""
    agentes = modulo_agentes()
    if not agentes.e_clone_do_forge(Path(raiz)):
        return None
    arquivo = agentes.arquivo_de_estado(raiz)
    if arquivo is None:
        return None
    try:
        estado = agentes.ler_estado(arquivo)
    except agentes.EstadoIlegivel:
        return None
    unicos = {(d["caminho"], d["sha256"]) for d in em_voo(estado, selados) + fechados(selados, etapas_fechadas)}
    if len(unicos) > TETO_DOS_DISPARADOS:
        return None
    return [{"caminho": c, "sha256": h} for c, h in sorted(unicos)]
