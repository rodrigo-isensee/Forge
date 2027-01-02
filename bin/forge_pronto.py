"""Forge: `forge-check pronto`, o portão de entrega do autor (D2-PORTAO-ENTREGA-AUTOR, v0481 E11.1; estudo determinístico de 24/11).

O autor roda na raiz da cópia antes de entregar; as revisões só começam depois que passa. Reúne num comando as checagens que já
existem soltas, sem regra nova: os registros (`forge-testes --registros`: índice do Forge, fragmento de changelog, specs de mutante,
pesos), a neutralidade com os dois detectores (as classes Neutralidade e NeutralidadeDoNucleo de tests/test_forge.py), os tetos de
texto (`forge-testes --texto`), os testes afetados (`forge-testes --afetados`), o teto H1 (forge_tamanho) e as seções do corpo do PR
(o passo pr-texto da catraca, o mesmo do CI). Saída 0: tudo passou; 1: alguma checagem reprovou; 2: nenhuma reprovou, mas alguma
ficou não verificável (o passo que saiu 2 ou o corpo que o gh não leu), nunca passa; 3: o resto passou e o passo `testes` só espera o
rótulo do dono (CI-PRONTO-ESPERA-ROTULO), nunca passa. Só biblioteca padrão; do forge-check, só o
git da busca da base, pelo forge_apoio_testes (quem chama passa a base comum, o tamanho e o corpo).
"""
import os
import re
import subprocess
import sys

import forge_tamanho
from forge_apoio_testes import git_lido

LINHAS_DA_SAIDA = 40  # o fim da saída da checagem reprovada, no stderr
# PR-TITULO-DO-BRIEF (v0481 E14.51): a linha da etapa do brief (`E<n>.<m> (papel): [branch ...] ...`) não é título de PR
TITULO_DO_BRIEF = re.compile(r"^\s*E\d+(?:\.\d+)*\s*\([^)]*\)\s*:|\[branch\s")
VERSAO = re.compile(r'"version"\s*:\s*"([^"]+)"')
RAMO_BUSCAVEL = re.compile(r"[A-Za-z0-9._/-]+")  # o ramo da `origin/<ramo>` que vai ao `git fetch` (como o forge-testes --registros)
# CI-PRONTO-ESPERA-ROTULO (v049 E1.3026): o `forge-testes --afetados` sai 3 com os testes verdes e a catraca só pedindo o rótulo
# `afrouxa-regra` do dono (`desfecho` em bin/forge-testes); o pronto mostra a espera e sai 3, como o pre-push, em vez de "reprovado"
ESPERA_DO_ROTULO = 3
PASSO_DOS_TESTES = "testes"
# PRONTO-TESTES-SAIDA-3 (v052 E900.1740): a linha de violação da catraca (a VIOLACAO do bin/forge-testes); sem ela, a saída 3 é dos testes
VIOLACAO = re.compile(r"^R-[A-Z0-9-]+: ", re.M)


def passos(base):
    """[(nome, argv)] das checagens externas, da mais barata à mais cara; rodam na raiz da cópia."""
    py = sys.executable
    return [("registros", [py, "bin/forge-testes", "--registros", "--base", base]),
            ("neutralidade", [py, "-m", "unittest", "-q", "tests.test_forge.Neutralidade", "tests.test_forge.NeutralidadeDoNucleo"]),
            ("texto", [py, "bin/forge-testes", "--texto"]),
            ("testes", [py, "bin/forge-testes", "--afetados", "--base", base])]


def rodar(raiz, argv, env=None):
    """(código, stdout e stderr juntos) do `argv` na `raiz`, sem stdin; o comando que não abre sai com código 2."""
    try:
        r = subprocess.run(argv, cwd=raiz, capture_output=True, text=True, stdin=subprocess.DEVNULL, env=env)
    except OSError as erro:
        return 2, f"{type(erro).__name__}: {erro}"
    return r.returncode, r.stdout + r.stderr


def versao_em(raiz, ref):
    """A `version` do .claude-plugin/plugin.json em `ref`, ou None (sem o arquivo, fora do Forge, ou ref que o git não lê)."""
    rc, saida = rodar(raiz, ["git", "show", f"{ref}:.claude-plugin/plugin.json"])
    return None if rc else next(iter(VERSAO.findall(saida)), None)


def base_velha(raiz, base, ancora):
    """PRONTO-BASE-VELHA (v0481 E14.51): o texto que manda trazer a base quando ela ganhou uma marca de versão depois que a branch
    nasceu (a versão na `base` difere da do ponto comum `ancora`); senão None. Busca a `origin/<ramo>` antes; sem rede, a base local."""
    remoto, _, ramo = base.partition("/")
    if remoto == "origin" and RAMO_BUSCAVEL.fullmatch(ramo) and not ramo.startswith("-") and ".." not in ramo:
        try:
            git_lido("fetch", "-q", "--no-recurse-submodules", "--end-of-options", "origin", ramo, raiz=raiz)
        except RuntimeError:
            pass  # sem rede: compara com a base local, como o --registros
    agora, nascimento = versao_em(raiz, base), versao_em(raiz, ancora)
    if agora and nascimento and agora != nascimento:
        return (f"base velha: a {base} tem a marca da {agora} e a branch nasceu na {nascimento}; traga a base (git merge {base}) "
                "e rode o pronto de novo")
    return None


def tamanho_e_corpo(raiz, ancora, total, corpo, titulo=None):
    """Falhas do teto H1, do título (PR-TITULO-DO-BRIEF) e do pr-texto da catraca sobre o `corpo` do PR; `corpo` None (sem --corpo
    e sem PR aberto) reprova."""
    if corpo is None:
        return ["corpo do PR não conferido: passe --corpo <o arquivo do --body-file> ou abra o PR em rascunho antes"]
    falhas = []
    if titulo and TITULO_DO_BRIEF.search(titulo):
        falhas.append(f"título do PR é a linha da etapa do brief ({titulo.strip()[:80]}); use o título do Entregar, em Conventional "
                      "Commits (PR-TITULO-DO-BRIEF)")
    if not forge_tamanho.tem_motivo(corpo, total) and (aviso := forge_tamanho.aviso_de_linhas(total)):
        falhas.append(aviso)
    rc, saida = rodar(raiz, [sys.executable, "-I", "tests/catraca.py", "--modo", "pr-texto", "--base", ancora],
                      dict(os.environ, PR_BODY=corpo))
    if rc:
        falhas.append(f"pr-texto da catraca reprovou o corpo (saída {rc}; o CI reprova igual):\n{saida.rstrip()}")
    return falhas


def conferir(raiz, base, ancora, total, corpo, lista=None, sem_corpo=None, titulo=None):
    """Roda os `passos` (ou a `lista` dada) e o teto com o corpo; uma linha `pronto:` por checagem. Devolve 0, 1, 2 ou 3: o passo que sai 2
    e o corpo ausente com `sem_corpo` (o motivo do gh em erro) ficam não verificáveis; o `testes` que sai 3 com violação da catraca
    espera o rótulo do dono, e sem ela reprova; reprovada vence, depois a não verificável, depois a espera, e nenhuma delas vira 0."""
    reprovadas, nao_verificaveis, esperas = [], [], []
    for nome, argv in passos(base) if lista is None else lista:
        rc, saida = rodar(raiz, argv)
        espera = rc == ESPERA_DO_ROTULO and nome == PASSO_DOS_TESTES and VIOLACAO.search(saida)
        estado = ("ok" if rc == 0 else "não verificável (saída 2)" if rc == 2
                  else "espera: falta o rótulo afrouxa-regra do dono" if espera else f"reprovado (saída {rc})")
        print(f"pronto: {nome}: {estado}", flush=True)
        if rc:  # na espera, o fim da saída traz as violações da catraca, com o arquivo protegido do diff (I-158)
            print("\n".join(saida.rstrip().splitlines()[-LINHAS_DA_SAIDA:]), file=sys.stderr)
            (esperas if espera else nao_verificaveis if rc == 2 else reprovadas).append(nome)
    falhas = None if corpo is None and sem_corpo else tamanho_e_corpo(raiz, ancora, total, corpo, titulo)
    if falhas is None:  # o gh em erro sem --corpo: o corpo fica não verificável, nunca passa
        print(f"pronto: tamanho e corpo do PR: não verificável ({sem_corpo}); passe --corpo <o arquivo do --body-file>")
        nao_verificaveis.append("tamanho e corpo do PR")
    else:
        print(f"pronto: tamanho e corpo do PR ({total} linhas de código): {'reprovado' if falhas else 'ok'}")
        for falha in falhas:
            print(f"pronto: {falha}", file=sys.stderr)
    if falhas:
        reprovadas.append("tamanho e corpo do PR")
    print(f"pronto: reprovado em {', '.join(reprovadas)}; corrija antes de pedir as revisões" if reprovadas
          else f"pronto: não verificável em {', '.join(nao_verificaveis)}; nada passou por isso" if nao_verificaveis
          else f"pronto: espera em {', '.join(esperas)}: o resto passou e falta o rótulo afrouxa-regra do dono no PR; não é verde"
          if esperas else "pronto: tudo passou; a entrega pode ir às revisões")
    return 1 if reprovadas else 2 if nao_verificaveis else ESPERA_DO_ROTULO if esperas else 0
