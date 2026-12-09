#!/usr/bin/env python3
"""Abre o pedido release-X.Y.Z.md na pasta de pedidos, com o corte do pedido da release anterior; nunca sobrescreve.

Uso: scripts/abrir-pedido-release.py --versao X.Y.Z --pedidos <pasta docs/pedidos> [--depende-de <pedido>]
O `Depende de:` vem de --depende-de ou do maior release-*.md da pasta (só arquivo comum, sem link). Só grava o
arquivo: não commita nem envia. X, Y e Z: dígitos ASCII, sem zero à esquerda, até 6 cada.
A linha E2.5 traz a janela da retro dos erros: do fim da retro anterior (docs/retrospectivas/erros-<anterior>.md na
pasta acima de docs/pedidos, lida por bin/forge_erros.py) até a marca; retro ilegível ou ausente não impede o pedido.
A linha E3.1 lista os pré-requisitos que o 1c do bin/forge-fechar confere na release (scripts/promover-homolog.py
--conferir-ref): a retro dos erros, os fragmentos juntados no CHANGELOG.md e a versão nova no plugin.json.
Saída: 0 gravado; 1 o pedido já existe (fica como está); 2 versão fora da forma X.Y.Z, pasta inexistente ou link
simbólico, `Depende de:` fora da forma ou sem origem, origem ilegível ou erro ao gravar. Só biblioteca padrão.
"""
import argparse
import datetime
import importlib.util
import os
import re
import sys
from pathlib import Path

PARTE = r"(0|[1-9][0-9]{0,5})"  # só ASCII: \d aceitaria homóglifos (٠, ０, 𝟎) e duplicaria o pedido da versão
VERSAO = re.compile(rf"{PARTE}\.{PARTE}\.{PARTE}")
PEDIDO = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
RELEASE = re.compile(rf"release-{PARTE}\.{PARTE}\.{PARTE}\.md")
DEPENDE = re.compile(r"(?m)^- \*\*Depende de:\*\* (\S+)\s*$")

MODELO = """---
id: release-{v}
---
# Pedido release-{v}: versão {v} com PR homolog → main pronto para o dono

- **Modo:** implementar
- **Objetivo:** com a marca da {v} já na develop, dar os pareceres da leva contra a main, gravar a retro dos erros, \
promover develop → homolog e abrir o PR homolog → main, que o dono mescla.
- **Clareza:** confirmado; merge só com todos os checks verdes, nunca automático nem --admin; a main é do dono.
- **Depende de:** {dep}

## Escopo
- E2. Os pareceres da leva da {v} contra a main, aprovados: review, QA, devops e segurança, e a retro dos erros da {v} \
· `confirmado`
- E3. Promoção develop → homolog e PR homolog → main verde, com a tabela das regras afrouxadas · `confirmado`

## Fora do escopo
- Itens novos na leva depois da marca · `confirmado`

## Etapas
- E2.1 (tech-lead): [branch melhoria/release-{v}] review da leva da {v} inteira contra a main \
(origin/main..origin/develop no commit da marca), num parecer só em docs/reviews/release-{v}.md, com a tabela das \
regras afrouxadas
- E2.2 (qa-engineer): [branch melhoria/release-{v}] QA da leva da {v} contra a main, num parecer só em \
docs/qa/release-{v}.md
- E2.3 (devops-engineer): [branch melhoria/release-{v}] devops da leva da {v} contra a main, num parecer só em \
docs/devops/release-{v}.md
- E2.4 (security-engineer): [branch melhoria/release-{v}] segurança da leva da {v} contra a main, num parecer só em \
docs/security/release-{v}.md
- E2.5 (agile-coach): retro dos erros da {v} em docs/retrospectivas/erros-{v}.md (repositório de controle), exigida \
pelo forge-fechar antes da promoção; janela: {janela}
- E3.1 (tech-lead): [branch melhoria/release-{v}] com os quatro pareceres e o CI verdes, abrir o PR dos pareceres \
para a develop; depois do merge, promover develop → homolog (forge-fechar) e abrir o PR homolog → main com a tabela \
das regras afrouxadas, sem mesclar a main; o 1c do forge-fechar (scripts/promover-homolog.py --conferir-ref) só \
promove com: \
a retro dos erros da {v} em docs/retrospectivas/erros-{v}.md (repositório de controle), com todo erro da janela \
classificado; \
os fragmentos juntados no CHANGELOG.md pelo bin/forge-changelog release (`## [{v}]` presente, `## [Não publicado]` \
vazio e nenhum fragmento em changelog.d/); \
a versão {v} no .claude-plugin/plugin.json do commit promovido, maior que a da homolog

## Decisões

## Decisões do usuário (registro literal)

## Histórico
- {agora}: pedido aberto pela ferramenta (scripts/abrir-pedido-release.py), Depende de: {dep}.
"""


class Recusa(Exception):
    """Entrada recusada: sai 2 sem gravar."""


def depende_do_anterior(pasta):
    """`Depende de:` do maior release-*.md da pasta (ordem numérica da versão), ou None sem origem."""
    achados = [(tuple(map(int, m.groups())), p) for p in pasta.iterdir()
               if (m := RELEASE.fullmatch(p.name)) and p.is_file() and not p.is_symlink()]
    if not achados:
        return None
    origem = max(achados)[1]
    try:
        texto = origem.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as erro:
        raise Recusa(f"origem {origem.name} ilegível: {erro}") from None
    linha = DEPENDE.search(texto)
    return linha.group(1) if linha else None


def janela_da_retro(raiz, versao):
    """Texto da janela da retro da `versao` (já validada), do fim da retro anterior; nunca levanta Recusa."""
    spec = importlib.util.spec_from_file_location(
        "forge_erros", Path(__file__).resolve().parent.parent / "bin" / "forge_erros.py")
    forge_erros = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(forge_erros)
    anterior = forge_erros.anterior(raiz, versao)
    if anterior is None:
        return "sem retro anterior: informe o início"
    retro = forge_erros.retro(raiz, anterior)
    if isinstance(retro, str):  # o motivo de a retro não valer
        return f"janela não lida: {retro}"
    return f"desde {retro['fim']:%Y-%m-%d %H:%M} (fim de docs/retrospectivas/erros-{anterior}.md) até a marca"


def texto_do_pedido(versao, depende, agora, janela):
    return MODELO.format(v=versao, dep=depende, agora=agora, janela=janela)


def abrir(versao, pasta, depende=None):
    """Grava release-<versao>.md em pasta; devolve o caminho, ou None se o pedido já existe. Recusa levanta Recusa."""
    if not VERSAO.fullmatch(versao):
        raise Recusa(f"--versao {versao!r} fora da forma X.Y.Z")
    if pasta.is_symlink() or not pasta.is_dir():
        raise Recusa(f"--pedidos {pasta}: não é pasta (inexistente ou link simbólico)")
    if depende is None:
        depende = depende_do_anterior(pasta)
        if depende is None:
            raise Recusa("nenhum release-*.md com `Depende de:` na pasta: informe --depende-de <pedido>")
    if not PEDIDO.fullmatch(depende):
        raise Recusa(f"--depende-de {depende!r} fora da forma de um id de pedido")
    janela = janela_da_retro(pasta.parent.parent, versao)
    alvo = pasta / f"release-{versao}.md"
    try:
        fd = os.open(alvo, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
    except FileExistsError:
        return None
    except OSError as erro:
        raise Recusa(f"{alvo}: não gravou: {erro}") from None
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(texto_do_pedido(versao, depende, datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), janela))
    return alvo


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--versao", required=True)
    ap.add_argument("--pedidos", required=True, type=Path)
    ap.add_argument("--depende-de")
    args = ap.parse_args(argv)
    try:
        alvo = abrir(args.versao, args.pedidos, args.depende_de)
    except Recusa as erro:
        print(f"abrir-pedido-release: {erro}", file=sys.stderr)
        return 2
    if alvo is None:
        print(f"abrir-pedido-release: {args.pedidos}/release-{args.versao}.md já existe; nada gravado", file=sys.stderr)
        return 1
    print(f"abrir-pedido-release: gravado {alvo} (sem commit nem envio)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
