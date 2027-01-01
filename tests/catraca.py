#!/usr/bin/env python3
"""Catraca anti-piora do Forge (ADR 0008, seção 3): barra, para todos inclusive o dono, a mudança que piora a fábrica.

Só biblioteca padrão. Lê a base com `git show <base>:<arquivo>` (a base efetiva é o merge-base com o HEAD).
Exceção estreita: PR de `dependabot[bot]` que só troca SHA de `uses:` em workflows passa sem rótulo (os pareceres, não: E14.727).
Modos (`--modo`): `regras` (padrão), `pr-texto` (corpo do PR em $PR_BODY, com o T1: código sem teste, e o `Rótulo: sem afrouxamento` contra os protegidos), `pareceres` e `degrau` (o "Nada pula degrau" do CI).
Exceção única das regras (menos `R-CUSTO`, que só tem `custo_permitido`): rótulo `afrouxa-regra` aplicado pelo `dono` (de tests/config.json da base) depois do
último push, ou cujos arquivos protegidos (VIGIADOS_DO_ROTULO e forma compilada: mesmo blob e modo) e a piora dos testes não
mudaram desde o rótulo (P9), ou cujo diff efetivo (merge-base, fora dos pareceres dos pedidos desta branch) não mudou desde ele, e
cujas violações já existiam no head rotulado. Título mudado depois do rótulo pede o rótulo de novo. Na promoção (PROMOCOES), também vale o rótulo do dono já posto num PR mesclado
em base..head, só para as violações "mudança em <arquivo>" cujo arquivo tem o mesmo blob e modo do head rotulado (S-16). Com squash
(develop → homolog) o head rotulado vem de `refs/pull/<n>/head`, buscado num namespace próprio (`refs/catraca/pull/<n>`), e vale
o mesmo arquivo no merge e no head rotulado no lugar da ancestralidade (S-16-PROMOCAO-DEVELOP); qualquer falha vale como sem rótulo.
Eventos e execuções vêm da API do GitHub com $GITHUB_TOKEN (somente leitura); sem token, sem $HEAD_SHA ou sem execução
do head no servidor, vale como sem rótulo. Cada violação: `<R-ID>: <o quê>. Por quê: <motivo>. Corrigir: <ação> (<doc>)`.
"""
import argparse
import ast
from collections import Counter
import functools
import hashlib
import http.client
import importlib.util
import itertools
import json
import math
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime
from importlib.machinery import SourceFileLoader
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from neutralidade import normalizar  # noqa: E402

ROTULO = "afrouxa-regra"
ADR = "docs/adr/0008-governanca-de-contribuicoes.md"
PARECERES = ("docs/reviews/", "docs/qa/", "docs/security/")  # mudar só o parecer do pedido não muda o conteúdo que o dono viu (o modo `pareceres` o confere)
ACEITES = ("docs/security/aceites/",)  # o aceite do usuário (ACEITES_DO_USUARIO do forge-check) nunca é parecer livre (v0481 E17.1)
CURINGA = re.compile(r"[*?\[\]\\]")  # pathspec do git casa curinga: caminho com eles nunca é ignorado
REESCRITA = ("head_ref_force_pushed", "head_ref_deleted", "head_ref_restored")
PROTEGIDOS = (".github/workflows/", ".github/rulesets/", ".github/CODEOWNERS", ".github/dependabot.yml", ".githooks/", "tests/catraca.py",
              "tests/neutralidade.py", "hooks/conformidade.py", "hooks/parecer.py", "hooks/_comum.py", "bin/forge-check",
              "hooks/_autoria.py", "hooks/_maquina.py",  # o registro que fica na pasta da máquina (v052 E900.523)
              "bin/forge_pareceres.py", "bin/forge_autorizacao.py", "bin/forge_tamanho.py", "bin/forge_check_",
              # os que decidem um veredito ou rodam na catraca (v052 E900.623): o nome do módulo vale para arquivo, pasta e link
              "hooks/_gh_api.py", "hooks/_gh_api", "hooks/parecer", "hooks/_comum", "hooks/_autoria", "hooks/_maquina",
              "hooks/conformidade/",  # com a barra: hooks/conformidade.json tem regra própria (POLITICA)
              "bin/forge_tamanho", "bin/forge_pareceres", "bin/forge_autorizacao",
              "bin/forge-mutante", "bin/forge_apoio_testes", "bin/forge_semaforo", "bin/forge_erros", "bin/forge_pronto", "bin/forge_run",
              "bin/forge_dono", "bin/forge_decisor", "bin/forge_controle", "bin/forge_repo_codigo", "bin/forge_git", "bin/forge_comparar",
              ".github/pareceres-lista-fechada.json",  # a lista fechada (G2 R10): só por prefixo, que pega a pasta e o link no caminho
              "scripts/arvore-testada.py", "scripts/conferir-release.py")
SENSIVEIS = ("hooks/", "bin/", "scripts/", "migrations/", ".github/workflows/", "tests/catraca.py")
PASTAS_CUSTO = ("hooks/", "bin/", "scripts/", ".github/")
CUSTO = {
    "chave-de-api": r"ANTHROPIC_API_KEY",
    "claude-plugin-eval": r"claude\s+plugin\s+eval",
    "claude-print": r"\bclaude\s+(?:-p|--print)\b",
    "url-de-api-paga": r"api\.anthropic\.com|api\.openai\.com",
    "segredo-do-workflow": r"\bsecrets\b(?!\.GITHUB_TOKEN\b)",  # cobre secrets.X, secrets[..], tojson(secrets), secrets: inherit
}


def msg(rid, oque, porque, corrigir, doc):
    return f"{rid}: {oque}. Por quê: {porque}. Corrigir: {corrigir} ({doc})"


def git(raiz, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    r = subprocess.run(["git", "-C", str(raiz), *args], capture_output=True, text=True, env=env, timeout=60)
    return r.returncode, r.stdout


def ler(raiz, ref, caminho):
    try:
        cod, saida = git(raiz, "show", f"{ref}:{caminho}")
    except UnicodeDecodeError as e:
        e.arquivo = caminho  # a mesma exceção segue; só ganha o nome que a mensagem diz (`linha_de_comando`)
        raise
    return None if cod else saida


def listar(raiz, ref, prefixo):
    """Arquivos de `prefixo` em `ref`. Falha fechada: o git que falha levanta `ErroDeGit`, nunca devolve lista vazia."""
    cod, saida = git(raiz, "ls-tree", "-r", "--name-only", ref, prefixo)
    if cod:
        raise ErroDeGit(msg_falha_git(f"o `git ls-tree` de {prefixo} em {ref} falhou"))
    return saida.splitlines()


def existe(raiz, ref, caminho):
    """True se `caminho` existe em `ref`. O `ls-tree` sai 0 sem linha para caminho ausente num commit válido; código diferente
    de 0 é erro do git (levanta `ErroDeGit`), e não "ausente" como no `ler`."""
    cod, saida = git(raiz, "--literal-pathspecs", "ls-tree", "--name-only", ref, "--", caminho)
    if cod:
        raise ErroDeGit(msg_falha_git(f"o `git ls-tree` de {caminho} em {ref} falhou"))
    return bool(saida.strip())


# --- Teto de aninhamento dos JSON que a catraca lê (JSON-PROFUNDO-PY314) ----------------------------------------------
# O `json` do 3.12 recusava o aninhamento fundo com RecursionError (contador fixo em C) e o 3.14 o aceita: a catraca não
# conta mais com essa recusa. Cópia de hooks/_json_raso.py (a fonte do teto) e não carga dele: as funções do I7 não
# importam nem executam nada (TestesNoCi); tests/test_json_raso.py prova as cópias iguais, caractere a caractere.
# Ficam fora as chaves que a própria catraca serializou com `json.dumps` (fundo já conferido) e a resposta da API do GitHub.
TETO_ANINHAMENTO = 64  # níveis de [ e { aceitos; os JSON do Forge usam até 8 (hooks/hooks.json)


def fundo_demais(texto, teto=TETO_ANINHAMENTO):
    """Aninhamento de [ e { acima do teto, fora das strings. Um passe só sobre os caracteres, sem recursão: custo linear."""
    nivel = 0
    em_string = escapado = False
    for c in texto:
        if em_string:
            if escapado:
                escapado = False
            elif c == "\\":
                escapado = True
            elif c == '"':
                em_string = False
        elif c == '"':
            em_string = True
        elif c in "[{":
            nivel += 1
            if nivel > teto:
                return True
        elif c in "]}":
            nivel -= 1
    return False


def json_raso(texto, **extras):
    """`json.loads` com teto de aninhamento: acima do teto, `ValueError`, como todo JSON ilegível (quem chama já o trata).

    Mensagem fixa, sem eco da entrada, igual em toda versão do python."""
    if fundo_demais(texto):
        raise ValueError(f"aninhado acima de {TETO_ANINHAMENTO} níveis")
    return json.loads(texto, **extras)


def json_de(raiz, ref, caminho):
    texto = ler(raiz, ref, caminho)
    try:
        return None if texto is None else json_raso(texto)
    except ValueError:
        return {}


class ErroDeGit(Exception):
    """Uma leitura do git de que a decisão depende falhou: erro do git não é "ausente" nem "nada mudou". O texto já é a violação."""


class ErroDeDiff(ErroDeGit):
    """O `git diff` que lista os arquivos alterados falhou: sem a lista, a catraca não pode dizer que nada mudou."""


SEM_LISTA = "não consegui listar os arquivos alterados"
NAO_LIBERAVEL = "o rótulo não libera esta violação"  # marca comum das violações de falha do git (a guarda do rótulo a procura)
# F1-ESPERA-NAO-E-VERMELHO (v0481 E47.1): rc 3 = só falta parecer ou rótulo; o workflow deixa o check exigido pendente
# (amarelo, ainda barrando a junção). Defeito (teste, conflito, regra quebrada, parecer que reprova) segue no rc 1.
# O1-ESPERA-PENDENTE (v048 E14.161): só mudança em arquivo protegido é espera do rótulo, com ou sem a marca no título.
# I-230 (v049 E1.223): a marca põe em espera e o rótulo libera só as regras cujo ID o `[afrouxa-regra: ...]` do título declara;
# a marca sem ID (ou sem marca) declara só R-CONFORMIDADE, e a violação de regra não declarada segue no rc 1.
ESPERA = 3
SO_ESPERA_PARECER = "espera: só falta o parecer"  # texto para quem lê; a decisão é o booleano de pareceres_e_espera (E47.6)
LINHA_DE_ESPERA = re.compile(r"^(?:(docs/[a-z]+): [a-z-]+: sem parecer (?:para o pedido|da branch) |(docs/[a-z]+/[^:\s]+\.md): commit: desatualizado)")
TITULO_AFROUXA = re.compile(r"\[afrouxa-regra\b")


def msg_falha_git(detalhe):
    return msg("R-CONFORMIDADE", f"falha do git ao ler o repositório ({detalhe})",
               "sem a leitura a catraca não sabe o que mudou, e tratar o erro como arquivo ausente ou lista vazia deixaria passar a mudança",
               f"confira se a base e o head existem no clone (`git fetch`) e rode de novo; {NAO_LIBERAVEL}", ADR)


def msg_diff(base, head):
    return msg("R-CONFORMIDADE", f"{SEM_LISTA} entre {base} e {head} (o `git diff` falhou)",
               "sem a lista a catraca não sabe o que mudou, e lista vazia deixaria passar mudança em arquivo protegido",
               f"confira se a base e o head existem no clone (`git fetch`) e rode de novo; {NAO_LIBERAVEL}", ADR)


def msg_fora_do_utf8(arquivo):
    """O texto que não se decodifica, sem mostrar o conteúdo; sem o nome (`None`), o que falhou foi outra leitura do git."""
    oque = f"o arquivo {neutralizar(arquivo)} não está em UTF-8" if arquivo else "um nome ou conteúdo lido do git não está em UTF-8"
    return msg("R-CONFORMIDADE", f"{oque} (na base ou no head)", "a catraca lê os arquivos como UTF-8 e, sem a leitura, não confere as regras",
               f"salve o arquivo em UTF-8 e envie de novo; {NAO_LIBERAVEL}", ADR)


def msg_nao_declarada(faltam, todas):
    """O rótulo só libera a regra declarada no título (I-230). Sugere `todas`: a marca só com as que faltam deixaria de declarar as outras."""
    return msg("R-CONFORMIDADE", f"o título do PR não declara {', '.join(sorted(faltam))}, e o rótulo `{ROTULO}` só libera regra declarada",
               "o título diz ao dono, antes do rótulo, quais regras ele libera",
               f"corrija a violação ou ponha no título `[{ROTULO}: {' '.join(sorted(todas))}]` e peça o rótulo ao dono", ADR)


def violacao_de_git(e):
    """A violação de uma falha do git: o texto de `ErroDeGit`, ou o estouro de prazo ou a falta do próprio `git`."""
    if isinstance(e, ErroDeGit):
        return str(e)
    return msg_falha_git(f"o git não terminou: {type(e).__name__}")


FALHAS_DO_GIT = (ErroDeGit, subprocess.TimeoutExpired, OSError)


def toca_aceite(caminho):
    """O caminho está na pasta dos aceites ou toma o lugar dela ou de uma pasta acima (link, submódulo, arquivo)."""
    return caminho.startswith(ACEITES) or any(a.startswith(f"{caminho}/") for a in ACEITES)


def alterados(raiz, base, head):
    """Caminhos tocados entre base e head. `--no-renames`: mover ou apagar conta como mudança do caminho antigo também.
    Falha fechada: se o `git diff` falha, levanta `ErroDeDiff` em vez de devolver lista vazia."""
    cod, saida = git(raiz, "diff", "--no-renames", "--name-only", "-z", base, head)
    if cod:
        raise ErroDeDiff(msg_diff(base, head))
    return [a for a in saida.split("\0") if a]


def base_efetiva(raiz, base, head):
    cod, saida = git(raiz, "merge-base", base, head)
    return saida.strip() if not cod and saida.strip() else base


# --- Regras de configuração ------------------------------------------------------------------------------
def _prefixo(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:8]


def _chave(e):
    return (e.get("tipo"), json.dumps(e.get("n")), e.get("sha256"))


def entradas_da_regex(regex):
    """Entradas de `termos_proibidos_hash` que cobrem uma regex em claro da base, ou None se a regex não é simples.

    Só entende o que a lista antiga usava: literal, `\\bliteral\\b`, classes `[abc]` e `parte1 ?parte2`. Em memória; nada é impresso.
    """
    forma = normalizar(regex)
    if re.search(r"[().*+|{}^$]", forma.replace("\\b", "")) or "\\" in forma.replace("\\b", ""):
        return None
    sha = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()
    if " ?" in forma:
        p1, _, p2 = forma.partition(" ?")
        if any(c in x for x in (p1, p2) for c in "[]? \\") or not p1 or not p2:
            return None
        return [{"tipo": "par", "n": [len(p1), len(p2)], "sha256": sha(p1 + p2)},
                {"tipo": "trecho", "n": len(p1 + p2), "sha256": sha(p1 + p2)}]
    palavra = forma.startswith("\\b") and forma.endswith("\\b") and len(forma) > 4
    corpo = forma[2:-2] if palavra else forma
    if "\\b" in corpo or "?" in corpo or " " in corpo or not corpo:
        return None
    partes = re.split(r"\[([^\]]+)\]", corpo)  # texto, classe, texto, classe, ...
    if any("[" in x or "]" in x for x in partes[::2]):
        return None
    formas = ["".join(c) for c in itertools.product(*[[x] if i % 2 == 0 else list(x) for i, x in enumerate(partes)])]
    return [{"tipo": "palavra" if palavra else "trecho", "n": len(f), "sha256": sha(f)} for f in formas]


def regra_termos_proibidos(b, h):
    """Nada de nome em claro nas mensagens: só índice e prefixo do hash. Transição claro -> hash só se a nova lista cobrir tudo."""
    v, ids = [], {_chave(e) for e in h.get("termos_proibidos_hash", [])}
    por = "a lista impede que dados de projeto vazem para a fábrica"
    for i, e in enumerate(b.get("termos_proibidos_hash", []), 1):
        if _chave(e) not in ids:
            v.append(msg("R-NEUTRO", f"termo nº {i} (sha256 {str(e.get('sha256'))[:8]}…) removido ou alterado em termos_proibidos_hash",
                         por, "restaure a entrada", "docs/regras/R-NEUTRO.md"))
    claros = h.get("termos_proibidos", [])
    for i, p in enumerate(b.get("termos_proibidos", []), 1):
        if p in claros:
            continue
        cobertura = entradas_da_regex(p)
        if cobertura is None or any(_chave(e) not in ids for e in cobertura):
            v.append(msg("R-NEUTRO", f"termo nº {i} (sha256 {_prefixo(p)}…) removido ou alterado sem cobertura em termos_proibidos_hash",
                         por, "restaure o termo ou inclua as entradas de hash que o cobrem", "docs/regras/R-NEUTRO.md"))
    return v


def regras_de_config(b, h):
    if b is None:
        return []
    v = []
    inv_h = h.get("invariantes", {})
    for arq, pads in b.get("invariantes", {}).items():
        for p in sorted(set(pads) - set(inv_h.get(arq, []))):
            v.append(msg("R-CONFORMIDADE", f"invariante removido de {arq}: {p}",
                         "os trechos de `invariantes` protegem as regras da fábrica",
                         f"restaure o padrão ou peça o rótulo `{ROTULO}` ao dono", "docs/regras/R-CONFORMIDADE.md"))
    v += regra_termos_proibidos(b, h)
    nb, nh = b.get("neutralidade_nucleo", {}), h.get("neutralidade_nucleo", {})
    for p in sorted(set(nb.get("termos", [])) - set(nh.get("termos", []))):
        v.append(msg("R-NEUTRO", f"termo de neutralidade removido ou alterado: {p}", "o núcleo não pode citar stack ou projeto",
                     "restaure o termo", "docs/regras/R-NEUTRO.md"))
    for p in sorted(set(nb.get("pastas", [])) - set(nh.get("pastas", []))):
        v.append(msg("R-NEUTRO", f"pasta saiu da checagem de neutralidade: {p}", "pasta fora da lista não é verificada",
                     "restaure a pasta", "docs/regras/R-NEUTRO.md"))
    for p in sorted(set(nh.get("ignorar", [])) - set(nb.get("ignorar", []))):
        v.append(msg("R-NEUTRO", f"nova pasta ignorada pela neutralidade: {p}", "ignorar uma pasta afrouxa a regra",
                     "remova o item", "docs/regras/R-NEUTRO.md"))
    exc_b = {(a, p) for a, ps in nb.get("excecoes", {}).items() for p in ps}
    for a, p in sorted({(a, p) for a, ps in nh.get("excecoes", {}).items() for p in ps} - exc_b):
        v.append(msg("R-NEUTRO", f"exceção nova de neutralidade em {a}: {p}", "exceção afrouxa a regra",
                     "remova a exceção ou peça o rótulo ao dono", "docs/regras/R-NEUTRO.md"))
    ab, ah = b.get("anti_duplicacao", {}), h.get("anti_duplicacao", {})
    for e in sorted(set(map(str, ah.get("excecoes", []))) - set(map(str, ab.get("excecoes", [])))):
        v.append(msg("R-CONFORMIDADE", f"exceção nova de anti-duplicação: {e[:60]}", "exceção permite regra repetida fora do texto único",
                     "remova a exceção ou peça o rótulo ao dono", "docs/regras/R-CONFORMIDADE.md"))
    if "palavras" in ab and "palavras" not in ah:
        v.append(msg("R-CONFORMIDADE", "anti_duplicacao.palavras removido", "sem a chave a detecção deixa de valer",
                     "restaure a chave", "docs/regras/R-CONFORMIDADE.md"))
    elif ah.get("palavras", 0) > ab.get("palavras", 0):
        v.append(msg("R-CONFORMIDADE", "anti-duplicação exige mais palavras iguais", "trecho menor passa a não ser detectado",
                     "volte ao valor anterior", "docs/regras/R-CONFORMIDADE.md"))
    for p in sorted(set(ab.get("pastas", [])) - set(ah.get("pastas", []))):
        v.append(msg("R-CONFORMIDADE", f"pasta saiu da anti-duplicação: {p}", "pasta fora da lista não é verificada",
                     "restaure a pasta", "docs/regras/R-CONFORMIDADE.md"))
    lh = h.get("limite_linhas", {})
    for k, n in b.get("limite_linhas", {}).items():
        if k not in lh:
            v.append(msg("R-CONFORMIDADE", f"limite_linhas.{k} removido", "sem a chave o limite deixa de valer",
                         "restaure a chave", "docs/engineering/praticas.md"))
        elif lh[k] > n:
            v.append(msg("R-CONFORMIDADE", f"limite_linhas.{k} subiu de {n} para {lh[k]}", "o limite mantém agentes e skills curtos",
                         "reduza o arquivo em vez de subir o limite", "docs/engineering/praticas.md"))
    if "dono" in b and b["dono"] != h.get("dono"):
        v.append(msg("R-CONTRIB", "a chave `dono` mudou", "o dono é quem libera exceções e mescla na main",
                     f"restaure `dono` ou peça o rótulo `{ROTULO}` ao dono", ADR))
    perm_b = {(a, p) for a, ps in b.get("custo_permitido", {}).items() for p in ps}
    for a, p in sorted({(a, p) for a, ps in h.get("custo_permitido", {}).items() for p in ps} - perm_b):
        v.append(msg("R-CUSTO", f"permissão nova de custo em {a}: {p}", "a lista de permissão abre brecha para gasto",
                     "remova o item ou peça o rótulo ao dono", "docs/regras/R-LIMITES.md"))
    return v


SUFIXOS_DE_SCRIPT = (".py", ".sh", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl")
OPCOES_INOCUAS_DO_PYTHON = set("BdEOqsSuv")  # não rodam outro código, não mudam o sys.path nem a saída (`-c`, `-I`, `-bb` mudam)
VALORES_INOCUOS_DE_X = {"utf8", "utf8=0", "utf8=1"}  # outro `-X` (pycache_prefix) e `-W` mudam o que o hook importa ou como sai
ENV_NA_FRENTE = {"env", "/usr/bin/env", "/bin/env"}  # um `env` do repositório (`./env`) é outro interpretador
CONTROLE_DO_SHELL = re.compile(r"[;&|<>`]|\$\(")  # depois do script, `|| true` ou `; exit 0` trocam a saída do hook
SO_ASCII_IMPRIMIVEL = re.compile(r"[ -~]*")  # sem `args`, só aí o shell e o `split` cortam o `command` nos mesmos lugares
CAMPOS_INOCUOS_DO_HOOK = {"type", "command", "args", "timeout", "statusMessage", "once"}  # `if`, `async`, campo novo: na chave


def _ultimo_trecho(termo):
    return termo.rsplit("/", 1)[-1]


def _sem_aspas(termo):
    """O termo do `command` sem o par de aspas em volta, como o shell o lê; aspas sem par ficam (falha fechada)."""
    return termo[1:-1] if termo[0] == termo[-1] and termo[0] in "\"'" else termo


def _termos_da_opcao_inocua(interp, op, seguinte):
    """Quantos termos ocupa a opção do Python que deixa o script no lugar e não roda outro código (`-X utf8` ocupa 2); 0 se não
    é inócua ou o interpretador não é Python (falha fechada)."""
    if not _ultimo_trecho(interp).startswith("python") or len(op) < 2:
        return 0
    if op == "-X":
        return 2 if seguinte in VALORES_INOCUOS_DE_X else 0
    if op.startswith("-X"):
        return 1 if op[2:] in VALORES_INOCUOS_DE_X else 0
    return 1 if set(op[1:]) <= OPCOES_INOCUAS_DO_PYTHON else 0


def termos_do_hook(hk):
    """Os termos como o Claude Code roda o hook. Com `args` (forma exec, mesmo vazio) o `command` é o executável inteiro, sem
    shell. Sem `args` o `command` vai ao `sh -c`: dividido em espaço só se for ASCII imprimível; senão `None` (falha fechada)."""
    comando = str(hk.get("command", ""))
    if "args" in hk:
        return [comando] + [str(a) for a in hk["args"]] if isinstance(hk["args"], list) else None
    return [_sem_aspas(t) for t in comando.split()] if SO_ASCII_IMPRIMIVEL.fullmatch(comando) else None


def campos_extras_do_hook(hk):
    """Os campos fora da lista fechada de inócuos, em JSON canônico: `if` e `async` mudam quando e como o hook roda (A9)."""
    extras = {k: v for k, v in hk.items() if k not in CAMPOS_INOCUOS_DO_HOOK}
    return json.dumps(extras, sort_keys=True, ensure_ascii=False) if extras else ""


def script_do_hook(hk):
    """O hook como (tipo, interpretador, script, timeout, campos extras). Interpretador: o 1º termo como escrito, pulando um `env`
    do sistema. Script: o 1º termo depois dele que não é opção e tem sufixo de script; só opções inócuas do Python ficam fora
    (PR 565). Qualquer outra coisa antes do script (`-c`, `-I`, `/dev/null`), sem script ou termos ilegíveis: a linha inteira,
    sem interpretador (falha fechada)."""
    tipo, prazo, extras = str(hk.get("type", "command")), str(hk.get("timeout", "padrão")), campos_extras_do_hook(hk)
    termos = termos_do_hook(hk)
    if termos is None:
        return tipo, "", json.dumps([hk.get("command"), hk.get("args")], ensure_ascii=False), prazo, extras
    resto = termos[1:] if termos and termos[0] in ENV_NA_FRENTE else termos
    interp, *depois = resto or [""]
    j = 0
    while j < len(depois) and depois[j].startswith("-"):
        passo = _termos_da_opcao_inocua(interp, depois[j], "".join(depois[j + 1:j + 2]))
        if not passo:
            return tipo, "", " ".join(termos), prazo, extras
        j += passo
    if j < len(depois) and depois[j].endswith(SUFIXOS_DE_SCRIPT) and not CONTROLE_DO_SHELL.search(" ".join(depois[j + 1:])):
        return tipo, interp, depois[j], prazo, extras
    return tipo, "", " ".join(termos), prazo, extras


def hooks_contados(texto):
    """Cada hook como (evento, matcher, tipo, interpretador, script, timeout, campos extras), contado: dois hooks com a mesma chave são dois."""
    try:
        dados = json_raso(texto) if texto else {}
    except ValueError:
        return Counter()
    return Counter((evento, g.get("matcher", ""), *script_do_hook(hk))
                   for evento, grupos in (dados.get("hooks") or {}).items() for g in grupos for hk in g.get("hooks", []))


def chaves_de_hooks(texto):
    """As chaves de `hooks_contados`: mudar só opções inócuas ou argumentos não remove o hook."""
    return set(hooks_contados(texto))


EVENTOS_DO_HOOK = frozenset((
    "PreToolUse", "PostToolUse", "PostToolUseFailure", "PostToolBatch", "PermissionDenied", "Notification", "UserPromptSubmit",
    "UserPromptExpansion", "SessionStart", "SessionEnd", "Stop", "StopFailure", "SubagentStart", "SubagentStop", "PreCompact",
    "PostCompact", "PermissionRequest", "Setup", "TeammateIdle", "TaskCreated", "TaskCompleted", "Elicitation", "ElicitationResult",
    "ConfigChange", "WorktreeCreate", "WorktreeRemove", "InstructionsLoaded", "CwdChanged", "FileChanged", "DirectoryAdded",
    "MessageDisplay"))  # A10, A6 do review: os 31 eventos do binário do Claude Code 2.1.224 (sem PreModelSwitch nem PostModelSwitch)
TIPOS_DOS_CAMPOS_DO_HOOK = {"command": str, "if": str, "statusMessage": str, "async": bool, "asyncRewake": bool, "once": bool}
VALORES_DOS_CAMPOS_DO_HOOK = {"shell": ("bash", "powershell"), "onFailure": ("continue", "block")}


def _constante_fora_do_json(nome):
    raise ValueError(f"{nome} não é JSON")  # o `json` do Python aceita NaN e Infinity; a carga do Claude Code, não


def erros_do_hook(onde, hk):
    """A forma de um hook pelo esquema da carga; o Forge só aceita `type` "command" (outro tipo pede o rótulo do dono)."""
    if not isinstance(hk, dict):
        return [f"{onde}: hook não é objeto"]
    erros = [] if hk.get("type") == "command" else [f"{onde}.type: {json.dumps(hk.get('type'))} no lugar de \"command\""]
    for campo, tipo in TIPOS_DOS_CAMPOS_DO_HOOK.items():
        if (campo in hk or campo == "command") and not isinstance(hk.get(campo), tipo):
            erros.append(f"{onde}.{campo}: {type(hk.get(campo)).__name__} no lugar de {tipo.__name__}")
    if "args" in hk and not (isinstance(hk["args"], list) and all(isinstance(a, str) for a in hk["args"])):
        erros.append(f"{onde}.args: não é lista de textos")
    if "timeout" in hk and (isinstance(hk["timeout"], bool) or not isinstance(hk["timeout"], (int, float))):
        erros.append(f"{onde}.timeout: {type(hk['timeout']).__name__} no lugar de número")
    elif "timeout" in hk and not (math.isfinite(hk["timeout"]) and hk["timeout"] > 0):  # A12: a carga exige >0 e finito
        erros.append(f"{onde}.timeout: {hk['timeout']!r} no lugar de número finito maior que 0")
    for campo, valores in VALORES_DOS_CAMPOS_DO_HOOK.items():
        if campo in hk and not any(hk[campo] == v for v in valores):
            erros.append(f"{onde}.{campo}: {json.dumps(hk[campo])} fora de {', '.join(valores)}")
    return erros


def erros_de_forma(texto):
    """A10 da segurança: a carga do plugin valida o hooks.json inteiro, e uma entrada fora do esquema descarta todos os hooks.
    Lista fechada de eventos e dos tipos de cada campo; o que não reconheço é erro (falha fechada)."""
    try:
        dados = json_raso(texto, parse_constant=_constante_fora_do_json)
    except ValueError as e:
        return [f"JSON ilegível ({e})"]
    if not isinstance(dados, dict) or not isinstance(dados.get("hooks"), dict):
        return ["`hooks` não é objeto"]
    eventos = dados["hooks"]
    erros = []
    for evento, grupos in eventos.items():
        if evento not in EVENTOS_DO_HOOK:
            erros.append(f"evento {evento} fora da lista do Claude Code")
        if not isinstance(grupos, list):
            erros.append(f"{evento}: não é lista")
            continue
        for i, g in enumerate(grupos):
            if not isinstance(g, dict) or not isinstance(g.get("hooks"), list):
                erros.append(f"{evento}.{i}: grupo sem `hooks` em lista")
                continue
            if "matcher" in g and not isinstance(g["matcher"], str):
                erros.append(f"{evento}.{i}.matcher: {type(g['matcher']).__name__} no lugar de str")
            for j, hk in enumerate(g["hooks"]):
                erros += erros_do_hook(f"{evento}.{i}.hooks.{j}", hk)
    return erros


def regra_hooks(raiz, b, h):
    antes = ler(raiz, b, "hooks/hooks.json")
    if antes is None:
        return []
    depois = ler(raiz, h, "hooks/hooks.json") or ""
    erros = erros_de_forma(depois) if depois else []
    if erros:
        return [msg("R-CONFORMIDADE", f"hooks.json fora do esquema: a carga descarta todos os hooks ({'; '.join(erros[:5])})",
                    "uma entrada fora do esquema faz o Claude Code não registrar nenhum hook do plugin",
                    "corrija a forma do hooks/hooks.json ou peça o rótulo ao dono", "docs/regras/R-CONFORMIDADE.md")]
    return [msg("R-CONFORMIDADE", f"hook removido de hooks/hooks.json: {ev} {mt or '*'} {tp} "
                f"{' '.join(filter(None, (ip, sc, f'(timeout {tm})', ex)))}",
                "hook é o que faz a regra valer sem depender de memória", "restaure o hook ou peça o rótulo ao dono",
                "docs/regras/R-CONFORMIDADE.md")
            for ev, mt, tp, ip, sc, tm, ex in sorted((hooks_contados(antes) - hooks_contados(depois)).elements())]

POLITICA = "hooks/conformidade.json"


def _chave(entrada):
    return json.dumps(entrada, sort_keys=True)


def _rotulo(entrada):
    return entrada.get("caminho") if isinstance(entrada, dict) else repr(entrada)


def _entrada_nova_invalida(entrada, base, papeis):
    """Por que uma entrada acrescentada em `caminhos` não é aceita sem o rótulo; `None` se é aceitável."""
    if not isinstance(entrada, dict) or not isinstance(entrada.get("caminho"), str) or not entrada["caminho"]:
        return "entrada sem `caminho` textual"
    quem = entrada.get("quem")
    if not isinstance(quem, list) or not all(isinstance(q, str) for q in quem):
        return "`quem` ausente ou fora da forma (lista de papéis)"
    if not isinstance(entrada.get("motivo"), str) or not entrada["motivo"]:
        return "`motivo` ausente ou fora da forma (texto não vazio)"
    if not isinstance(entrada.get("so_forge", False), bool):
        return "`so_forge` fora da forma (booleano)"
    if "branch" in entrada and (not isinstance(entrada["branch"], str) or not entrada["branch"]):
        return "`branch` fora da forma (texto não vazio)"
    fora = sorted(set(entrada) - {"caminho", "quem", "motivo", "so_forge", "branch"})
    if fora:
        return f"chave desconhecida: {', '.join(fora)}"
    if "dev" in quem:
        return "`quem` contém `dev`"
    if [q for q in quem if q not in papeis]:
        return f"`quem` com papel inexistente: {', '.join(q for q in quem if q not in papeis)}"
    if any(isinstance(c, dict) and str(c.get("caminho", "")).startswith(entrada["caminho"]) for c in base):
        return "caminho igual ou prefixo de um caminho já protegido (muda o casamento com o que existe)"
    return None


def mudancas_da_politica(b, h):
    """Lista branca: a única mudança aceita em `hooks/conformidade.json` é acrescentar entradas válidas em `caminhos`.
    Devolve o motivo de cada diferença fora disso (lista vazia se a política é a mesma ou só ganhou entradas aceitáveis)."""
    if not isinstance(h, dict):
        return ["o arquivo deixou de ser um objeto JSON ou foi removido"]
    motivos = [f"`{k}` mudou ou foi removido" for k in sorted(b) if k != "caminhos" and b[k] != h.get(k)]
    motivos += [f"chave nova `{k}`" for k in sorted(h) if k != "caminhos" and k not in b]
    base, atual = b.get("caminhos"), h.get("caminhos")
    if not isinstance(base, list) or not isinstance(atual, list):
        return motivos + ["`caminhos` ausente ou fora da forma (lista)"]
    ck_base, ck_atual = Counter(_chave(c) for c in base), Counter(_chave(c) for c in atual)
    novas = [json.loads(k) for k in (ck_atual - ck_base).elements()]
    for k in (ck_base - ck_atual).elements():
        motivos.append(f"entrada de `caminhos` removida ou alterada: {_rotulo(json.loads(k))}")
    papeis = set(h.get("papeis") or {}) if isinstance(h.get("papeis"), dict) else set()
    for c in novas:
        porque = _entrada_nova_invalida(c, base, papeis)
        if porque:
            motivos.append(f"entrada nova {_rotulo(c)}: {porque}")
    return motivos


def regra_politica(raiz, b, h):
    antes = json_de(raiz, b, POLITICA)
    if antes is None:
        return []
    motivos = mudancas_da_politica(antes, json_de(raiz, h, POLITICA))
    if not motivos:
        return []
    return [msg("R-CONFORMIDADE", f"{POLITICA} mudou além de acrescentar caminhos protegidos: {'; '.join(motivos)}",
                "a política só cresce por entrada nova válida; o resto pode dar mais poder ou desligar um bloqueio",
                f"restaure o trecho ou peça o rótulo `{ROTULO}` ao dono", "docs/regras/R-CONFORMIDADE.md")]


def contar_testes(raiz, ref):
    testes = fixtures = 0
    for arq in listar(raiz, ref, "tests"):
        if arq.startswith("tests/hooks/"):
            fixtures += 1
        if arq.endswith(".py"):
            try:
                arvore = ast.parse(ler(raiz, ref, arq) or "")
            except SyntaxError:
                continue
            testes += sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")
                          for n in ast.walk(arvore))
    return testes, fixtures


def regra_testes(raiz, b, h):
    (tb, fb), (th, fh) = contar_testes(raiz, b), contar_testes(raiz, h)
    v = []
    if th < tb:
        v.append(msg("R-CONFORMIDADE", f"testes `test_*` caíram de {tb} para {th}", "teste que some deixa a regra sem proteção",
                     "restaure os testes ou peça o rótulo ao dono", "docs/regras/R-CONFORMIDADE.md"))
    if fh < fb:
        v.append(msg("R-CONFORMIDADE", f"fixtures de tests/hooks caíram de {fb} para {fh}", "fixture que some deixa o hook sem caso de teste",
                     "restaure as fixtures ou peça o rótulo ao dono", "docs/regras/R-CONFORMIDADE.md"))
    return v


PULOS = {"skip", "skipIf", "skipUnless", "expectedFailure", "skipTest"}


def _nome(no):
    return no.attr if isinstance(no, ast.Attribute) else getattr(no, "id", "")


def forca_dos_testes(raiz, ref):
    """(asserções, pulos, testes vazios) somados em tests/**/*.py, exceto a própria catraca (AST, sem executar nada)."""
    return _forca_das_arvores(_arvores_dos_testes(raiz, ref))


def _arvores_dos_testes(raiz, ref):
    for arq in listar(raiz, ref, "tests"):
        if not arq.endswith(".py") or arq == "tests/catraca.py":
            continue
        try:
            yield ast.parse(ler(raiz, ref, arq) or "")
        except SyntaxError:
            continue


def _forca_das_arvores(arvores):
    asserts = pulos = vazios = 0
    for arvore in arvores:
        for n in ast.walk(arvore):
            if isinstance(n, ast.Assert):
                asserts += 1
            elif isinstance(n, ast.Call):
                nome = _nome(n.func)
                asserts += nome.startswith("assert") and nome != "assert"
                pulos += nome in PULOS
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                pulos += sum(_nome(d.func if isinstance(d, ast.Call) else d) in PULOS for d in n.decorator_list)
                corpo = [c for c in n.body if not (isinstance(c, ast.Expr) and isinstance(c.value, ast.Constant))]
                vazios += n.name.startswith("test_") and all(isinstance(c, ast.Pass) for c in corpo)
    return asserts, pulos, vazios


def regra_testes_enfraquecidos(raiz, b, h):
    """Teste existente que perde asserção, ganha skip/expectedFailure ou vira `pass` continua contando em `def test_*`."""
    (ab, pb, vb), (ah, ph, vh) = forca_dos_testes(raiz, b), forca_dos_testes(raiz, h)
    v = []
    for cond, oque in ((ah < ab, f"asserções em tests/ caíram de {ab} para {ah}"),
                       (ph > pb, f"skip/skipIf/skipUnless/expectedFailure em tests/ subiram de {pb} para {ph}"),
                       (vh > vb, f"testes vazios (só `pass`) em tests/ subiram de {vb} para {vh}")):
        if cond:
            v.append(msg("R-CONFORMIDADE", oque, "teste esvaziado ou pulado deixa a regra sem proteção mantendo a contagem de testes",
                         f"restaure as asserções ou peça o rótulo `{ROTULO}` ao dono", "docs/regras/R-CONFORMIDADE.md"))
    return v


# --- Nenhum teste some em silêncio com a suíte só no CI (0.43.2: MAQ-I7a, I7b com T4, T3, MUTANTES-SPEC-HOOKS) ------------
# Tudo pela árvore do git e por `ast.parse`: nada do head é importado nem executado.
PREFIXOS_DE_CONTROLE = ("tests/test_hooks", "tests/test_pre_push", "tests/test_suite_", "tests/test_testes_tocados",
                        "tests/test_catraca")  # MAQ-I7a: os módulos que provam hooks, trava, suíte e a catraca
TETO_DO_MODULO = 2 * 1024 * 1024  # bytes; módulo de controle maior não é lido e conta zero (orçamento do modelo de ameaças do I7)
ILEGIVEL = (SyntaxError, ValueError, RecursionError, MemoryError)  # ValueError cobre o UTF-8 inválido do `git show`
POR_QUE_DO_CI = "com a suíte inteira só no CI, o teste que sai do alcance dele some sem ninguém ver"


def eh_controle(arq):
    """Módulo de controle: `tests/test_hooks*.py`, `test_pre_push*`, `test_suite_*`, `test_testes_tocados*` ou `test_catraca*`
    na raiz de tests/. Vale a lista da base: o módulo renomeado para fora do prefixo conta zero no head."""
    return arq.startswith(PREFIXOS_DE_CONTROLE) and arq.endswith(".py") and arq.count("/") == 1


def _arvore_do_modulo(raiz, ref, arq, presentes):
    """A AST de `arq` em `ref`, ou None se ausente, ilegível ou de controle acima do teto (conta zero, nunca é pulado).
    O `git show` que falha num arquivo presente levanta `ErroDeGit` (falha fechada)."""
    if arq not in presentes:
        return None
    try:
        texto = ler(raiz, ref, arq)
        if texto is None:
            raise ErroDeGit(msg_falha_git(f"o `git show` de {arq} em {ref} falhou"))
        return None if eh_controle(arq) and len(texto.encode()) > TETO_DO_MODULO else ast.parse(texto)
    except ILEGIVEL:
        return None


def forca_por_modulo(raiz, ref, modulos):
    """{módulo: (asserções, pulos, vazios)} em `ref`; ausente, acima do teto ou ilegível conta (0, 0, 0)."""
    presentes = set(listar(raiz, ref, "tests"))
    forca = {}
    for arq in modulos:
        arvore = _arvore_do_modulo(raiz, ref, arq, presentes)
        forca[arq] = (0, 0, 0) if arvore is None else _forca_das_arvores([arvore])
    return forca


def _piora(antes, depois):
    """(asserções a menos, pulos a mais, vazios a mais), cada um 0 se não piora."""
    return tuple(max(d, 0) for d in (antes[0] - depois[0], depois[1] - antes[1], depois[2] - antes[2]))


def regra_controles_enfraquecidos(raiz, b, h):
    """MAQ-I7a: asserção que cai num módulo de controle barra mesmo que outro módulo compense no total."""
    modulos = [a for a in listar(raiz, b, "tests") if eh_controle(a)]
    fb, fh = forca_por_modulo(raiz, b, modulos), forca_por_modulo(raiz, h, modulos)
    return [msg("R-CONFORMIDADE", f"o módulo de controle {arq} enfraqueceu: (asserções, pulos, vazios) de {fb[arq]} para {fh[arq]}",
                "o teste que prova hook, trava, suíte ou a catraca não se compensa em outro módulo",
                f"restaure as asserções no próprio módulo ou peça o rótulo `{ROTULO}` ao dono", "docs/regras/R-CONFORMIDADE.md")
            for arq in modulos if any(_piora(fb[arq], fh[arq]))]


# --- D3 do estudo determinístico (decisão do dono de 24/11): teste existente afrouxado, por função -------------------------
# As somas de cima se compensam entre testes (asserção tirada de um e posta em outro) e não veem o valor esperado trocado.
# Aqui cada `def test_*` da base nos módulos que o PR toca é comparado com ele mesmo no head; só o rótulo do dono libera.
def _pulos_dos_decoradores(no):
    return sum(_nome(d.func if isinstance(d, ast.Call) else d) in PULOS for d in no.decorator_list)


def _constantes(*nos):
    return Counter(repr(c.value) for no in nos for c in ast.walk(no) if isinstance(c, ast.Constant))


def _so_constantes(*nos):
    return bool(nos) and not any(isinstance(x, ast.Name) for no in nos for x in ast.walk(no))


def _vacua(n):
    """Asserção só sobre constantes (`assert True`, `assertEqual(1 + 2, 3)`) não prova nada: não conta nem tem valor esperado."""
    if isinstance(n, ast.Assert):
        return _so_constantes(n.test)
    return isinstance(n, ast.Call) and _nome(n.func).startswith("assert") and _so_constantes(*n.args, *(k.value for k in n.keywords))


FUNCOES = (ast.FunctionDef, ast.AsyncFunctionDef)
FUNDO_DOS_AJUDANTES = 8  # ajudante que chama ajudante: além disso não segue (a recursão conta até aqui, sempre igual)
TETO_DAS_EXPANSOES = 2_000_000  # nós lidos e chaves somadas por módulo; acima, o módulo conta só as asserções diretas


class AjudantesDemais(Exception):
    """O módulo estourou `TETO_DAS_EXPANSOES` (ajudantes que se chamam em leque crescem perto do quadrado do tamanho)."""


def _metodos(classe, classes, vistas=frozenset()):
    """{nome: def} da classe e das bases dela no mesmo módulo; o da derivada prevalece, como na resolução do Python."""
    metodos, vistas = {}, vistas | {classe.name}
    for base in reversed(classe.bases):
        if (b := classes.get(_nome(base))) is not None and b.name not in vistas:
            metodos.update(_metodos(b, classes, vistas))
    metodos.update({f.name: f for f in classe.body if isinstance(f, FUNCOES)})
    return metodos


def _alvo(func, ajudantes):
    """O `def` chamado: `self.x()` ou `cls.x()` entre os métodos da classe, `x()` entre as funções do módulo."""
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) and func.value.id in ("self", "cls"):
        return ajudantes["self"].get(func.attr)
    return ajudantes["modulo"].get(func.id) if isinstance(func, ast.Name) else None


def _ajudantes(metodos, funcoes, orcamento):
    """Onde `_assercoes` acha os ajudantes, com o corpo de cada um contado uma vez por fundo (a classe tem o seu: `self.x` muda).
    `orcamento` é `[resta]`, um só para o módulo inteiro."""
    ajudantes = {"self": metodos, "modulo": funcoes, "orcamento": orcamento}
    ajudantes["corpo"] = functools.cache(lambda alvo, fundo: _assercoes(alvo.body, ajudantes, fundo))
    return ajudantes


def _gasta(ajudantes, n):
    ajudantes["orcamento"][0] -= n
    if ajudantes["orcamento"][0] < 0:
        raise AjudantesDemais


def _assercoes(corpo, ajudantes, fundo):
    """(asserções, pulos, valores esperados) do corpo. A chamada a ajudante da classe ou do módulo que faz asserção soma as
    dele, e o nome e os argumentos constantes dela viram valor esperado (trocar `self.fica` por `self.sai` aparece)."""
    asserts, pulos, esperados = 0, 0, Counter()
    nos = [n for c in corpo for n in ast.walk(c) if not _vacua(n)]
    _gasta(ajudantes, len(nos))
    for n in nos:
        if isinstance(n, ast.Assert):
            asserts += 1
            esperados += _constantes(n.test)
        elif isinstance(n, ast.Call):
            nome = _nome(n.func)
            if nome.startswith("assert") and nome != "assert":
                asserts += 1
                esperados += _constantes(*n.args, *(k.value for k in n.keywords if k.arg != "msg"))
            elif fundo and (alvo := _alvo(n.func, ajudantes)) is not None:
                a, _, e = ajudantes["corpo"](alvo, fundo - 1)
                if a:
                    _gasta(ajudantes, len(e))
                    asserts += a
                    esperados += e + _constantes(*n.args, *(k.value for k in n.keywords))
                    esperados[f"ajudante {nome}"] += 1
            pulos += nome in PULOS
    return asserts, pulos, esperados


def _perfil_do_teste(fn, pulos_da_classe, ajudantes=None, fundo=FUNDO_DOS_AJUDANTES):
    """(asserções, pulos, vazio, valores esperados) de um `def test_*`; o `msg=` da asserção não é valor esperado."""
    asserts, pulos, esperados = _assercoes(fn.body, ajudantes or _ajudantes({}, {}, [math.inf]), fundo)
    corpo = [c for c in fn.body if not (isinstance(c, ast.Expr) and isinstance(c.value, ast.Constant))]
    return asserts, pulos_da_classe + _pulos_dos_decoradores(fn) + pulos, all(isinstance(c, ast.Pass) for c in corpo), esperados


def testes_da_arvore(arvore, fundo=FUNDO_DOS_AJUDANTES, teto=TETO_DAS_EXPANSOES, onde="o módulo"):
    """{`Classe.test_x` ou `test_x`: perfil + (classe, def)} dos testes no corpo do módulo e das classes (aninhadas inclusive). O módulo que
    estoura o teto conta só as asserções diretas, como antes dos ajudantes: nada do que barrava deixa de barrar, e o lado que
    perde as dos ajudantes barra como "perdeu asserção" (falha fechada; tratá-lo como ilegível soltaria os testes da base)."""
    testes, orcamento = {}, [teto]
    classes = {c.name: c for c in ast.walk(arvore) if isinstance(c, ast.ClassDef)}
    funcoes = {f.name: f for f in arvore.body if isinstance(f, FUNCOES)}

    def visita(no, prefixo, pulos_da_classe, metodos):
        ajudantes = _ajudantes(metodos, funcoes, orcamento)
        for filho in ast.iter_child_nodes(no):
            if isinstance(filho, ast.ClassDef):
                visita(filho, prefixo + filho.name + ".", pulos_da_classe + _pulos_dos_decoradores(filho), _metodos(filho, classes))
            elif isinstance(filho, FUNCOES) and filho.name.startswith("test_"):
                testes[prefixo + filho.name] = (*_perfil_do_teste(filho, pulos_da_classe, ajudantes, fundo), (prefixo, filho))
    try:
        visita(arvore, "", 0, {})
    except AjudantesDemais:
        print(f"catraca: {onde} estourou o teto de {teto} expansões dos ajudantes; contou só as asserções diretas.")
        return testes_da_arvore(arvore, 0, math.inf)
    return testes


VALOR_TROCADO = "trocou ou tirou valor esperado"


def afrouxamentos(antes, depois):
    """O que o teste perdeu de `antes` para `depois` (perfis); vazio se não afrouxou."""
    perdas = []
    if depois[0] < antes[0]:
        sumiu = sorted(k.removeprefix("ajudante ") for k in antes[3] - depois[3] if k.startswith("ajudante "))
        perdas.append("perdeu asserção" + (f" (estava no ajudante {', '.join(sumiu)})" if sumiu else ""))
    if depois[1] > antes[1]:
        perdas.append("ganhou skip/skipIf/skipUnless/expectedFailure/skipTest")
    if depois[2] and not antes[2]:
        perdas.append("ficou vazio")
    if antes[3] - depois[3]:
        perdas.append(VALOR_TROCADO)
    return perdas


def _duras(perdas):
    """As perdas que barram sempre (decisão do dono de 24/11): todas menos o valor esperado trocado."""
    return [p for p in perdas if p != VALOR_TROCADO]


def mesmas_assercoes(antes, depois):
    """Teste renomeado não conta quando o novo tem as mesmas asserções: a mesma quantidade e os mesmos valores esperados.
    Sem asserção não há o que parear: qualquer teste novo sem asserção casaria, e o apagado sumiria sem o rótulo."""
    return antes[0] > 0 and depois[0] == antes[0] and depois[3] == antes[3] and not afrouxamentos(antes, depois)


def _sem_o_nome(teste):
    prefixo, fn = teste[4]
    return prefixo, ast.dump(type(fn)(**{**dict(ast.iter_fields(fn)), "name": ""}))


def so_renomeado(antes, depois):
    """O mesmo `def` (corpo, argumentos e decoradores) na mesma classe, só com outro nome, e sem perda (classe pulada, ajudante
    afrouxado). Vale também sem asserção à vista: a que está no ajudante de outro módulo conta zero em `mesmas_assercoes`."""
    try:
        return not afrouxamentos(antes, depois) and _sem_o_nome(antes) == _sem_o_nome(depois)
    except RecursionError:  # fundo demais para comparar: segue apagado (falha fechada)
        return False


def _testes_por_modulo(raiz, ref, modulos):
    presentes = set(listar(raiz, ref, "tests"))
    return {arq: testes_da_arvore(a, onde=f"{arq} em {ref}") for arq in modulos
            if (a := _arvore_do_modulo(raiz, ref, arq, presentes)) is not None}


def perdas_dos_testes(raiz, b, h):
    """[(módulo, teste, perdas)] de cada `def test_*` de `b` num módulo tocado que afrouxou em `h`. Movido de módulo vale pela
    cópia menos afrouxada; sem cópia, o teste novo de `h` com as mesmas asserções, ou só renomeado no mesmo módulo, é o
    renomeado (cada novo serve a um só)."""
    modulos = [a for a in alterados(raiz, b, h) if a.endswith(".py") and a != "tests/catraca.py"]  # fora de tests/: não lido
    tb, th = _testes_por_modulo(raiz, b, modulos), _testes_por_modulo(raiz, h, modulos)
    nomes_da_base = {nome for testes in tb.values() for nome in testes}
    novos = [t for testes in th.values() for nome, t in sorted(testes.items()) if nome not in nomes_da_base]
    achados = []
    for arq, testes in sorted(tb.items()):
        for nome, antes in sorted(testes.items()):
            junto = th.get(arq, {}).get(nome)
            copias = [junto] if junto else [t[nome] for t in th.values() if nome in t]
            if copias:
                perdas = min((afrouxamentos(antes, c) for c in copias), key=lambda p: (len(_duras(p)), len(p)))
            else:
                gemeo = next((i for i, n in enumerate(novos) if mesmas_assercoes(antes, n)), None)
                if gemeo is None:
                    daqui = th.get(arq, {}).values()
                    gemeo = next((i for i, n in enumerate(novos) if any(n is t for t in daqui) and so_renomeado(antes, n)), None)
                perdas = ["foi apagado ou renomeado"] if gemeo is None else []
                if gemeo is not None:
                    del novos[gemeo]
            if perdas:
                achados.append((arq, nome, perdas))
    return achados


def _msg_afrouxado(arq, nome, perdas):
    return msg("R-CONFORMIDADE", f"o teste {arq}::{nome} {', '.join(perdas)}",
               "teste existente afrouxado deixa a regra sem proteção com o CI verde, e as somas se compensam entre testes",
               f"restaure o teste como na base ou peça o rótulo `{ROTULO}` ao dono", "docs/regras/R-CONFORMIDADE.md")


def regra_testes_afrouxados(raiz, b, h, aprovado=None):
    """Contra a base, barra o teste apagado (sem renomeado de mesmas asserções ou corpo), pulado, esvaziado ou com asserção a menos. O valor
    esperado trocado só barra na volta, contra o commit `aprovado` pelos revisores; na primeira entrega, `valores_para_conferir`."""
    contra_a_base = perdas_dos_testes(raiz, b, h)
    v = [_msg_afrouxado(arq, nome, _duras(perdas)) for arq, nome, perdas in contra_a_base if _duras(perdas)]
    if aprovado:  # só o que a branch trocou: o valor que a base mudou e entrou por merge depois da aprovação não conta
        da_branch = {(arq, nome) for arq, nome, perdas in contra_a_base if VALOR_TROCADO in perdas}
        v += [_msg_afrouxado(arq, nome, [f"{VALOR_TROCADO} depois da versão aprovada {aprovado[:12]}"])
              for arq, nome, perdas in perdas_dos_testes(raiz, aprovado_com_a_base(raiz, aprovado, b), h)
              if VALOR_TROCADO in perdas and (arq, nome) in da_branch]
    return v


# --- Item tirado de lista que alimenta teste (v052 E900.1525) ---------------------------------------------------------------
# O teste que percorre uma lista perde cobertura quando um item dela sai, com as asserções e os valores esperados iguais.
def _itens_da_lista(no):
    """Os itens dos contêineres literais em `no`, cada um como (texto inteiro, nome, se o nome é único na lista dele). O nome do caso em
    tupla é a 1.ª constante; o do resto, o próprio texto. A lista dentro do caso ou do valor do dicionário também dá os itens dela."""
    if isinstance(no, ast.Dict):
        trios = [(item, item, [valor]) for chave, valor in zip(no.keys, no.values) for item in [chave or valor]]
    elif isinstance(no, (ast.List, ast.Tuple, ast.Set)):
        trios = [(e, e.elts[0], [c for c in e.elts if isinstance(c, (ast.List, ast.Tuple, ast.Set, ast.Dict))])
                 if isinstance(e, ast.Tuple) and e.elts and isinstance(e.elts[0], ast.Constant) else (e, e, []) for e in no.elts]
    else:
        return [i for filho in ast.iter_child_nodes(no) for i in _itens_da_lista(filho)]
    vezes = Counter(ast.unparse(nome) for _, nome, _ in trios)
    itens = []
    for inteiro, nome, dentro in trios:
        itens.append((ast.unparse(inteiro), ast.unparse(nome), vezes[ast.unparse(nome)] == 1))
        itens += [i for lista in dentro for i in _itens_da_lista(lista)]
    return itens


def _afirma(no):
    return isinstance(no, ast.Assert) or _nome(getattr(no, "func", None)).startswith("assert")


def _iteraveis_afirmados(dono):
    """O que percorrem, em `dono`, o `for` com asserção no corpo e a compreensão dentro de uma asserção."""
    achados = []
    for no in ast.walk(dono):
        if isinstance(no, (ast.For, ast.AsyncFor)) and any(map(_afirma, ast.walk(no))):
            achados.append(no.iter)
        elif _afirma(no):
            achados += [c.iter for c in ast.walk(no) if isinstance(c, ast.comprehension)]
    return achados


def _valores_citados(fila, nos):
    """Os valores que `nos` atribuem aos nomes citados nas expressões de `fila`, direto ou por outro nome."""
    valores, achados = {}, []
    for no in nos:
        if isinstance(no, (ast.Assign, ast.AnnAssign, ast.AugAssign)) and no.value:
            for alvo in no.targets if isinstance(no, ast.Assign) else [no.target]:
                valores.setdefault(_nome(alvo), []).append(no.value)
    while fila:
        for nome in {_nome(x) for x in ast.walk(fila.pop())} & valores.keys() - {""}:
            citados = valores.pop(nome)
            fila += citados
            achados += citados
    return achados


def itens_percorridos(arvore):
    """Os itens das listas que alimentam teste no módulo: a escrita no próprio laço com asserção (`_iteraveis_afirmados`), a variável
    local que um laço assim percorre na mesma função, e a constante do módulo ou da classe que qualquer laço percorre."""
    nos, listas = list(ast.walk(arvore)), _iteraveis_afirmados(arvore)
    for funcao in (no for no in nos if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef))):
        listas += _valores_citados(_iteraveis_afirmados(funcao), ast.walk(funcao))
    lacos = [no.iter for no in nos if isinstance(no, (ast.For, ast.AsyncFor, ast.comprehension))]
    listas += _valores_citados(lacos + listas, (f for dono in nos if isinstance(dono, (ast.Module, ast.ClassDef)) for f in dono.body))
    return [i for lista in {id(no): no for no in listas}.values() for i in _itens_da_lista(lista)]


def _itens_que_faltam(antes, livres):
    """Os itens de `antes` sem par em `livres`, que perde os pares usados. O par é o item inteiro ou, se o nome era único na lista, o nome."""
    resto, faltam = [], []
    for item in antes:
        if livres[item[:2]]:
            livres[item[:2]] -= 1
        else:
            resto.append(item)
    for inteiro, nome, unico in resto:
        par = next((p for p, sobra in livres.items() if sobra and p[1] == nome), None) if unico else None
        if par:
            livres[par] -= 1
        else:
            faltam.append(nome if unico else inteiro)
    return sorted(faltam)


def regra_itens_de_lista(raiz, b, h):
    """Barra o item que saiu das listas que alimentam teste num módulo tocado, mesmo com item novo no lugar. Movido no mesmo módulo
    passa; os módulos que saíram valem pelos novos, e cada item de um novo cobre um só."""
    modulos = [a for a in alterados(raiz, b, h) if a != "tests/catraca.py" and a.endswith(".py")]  # fora de tests/: não lido
    lados = []
    for ref in (b, h):
        presentes, lado = set(listar(raiz, ref, "tests")), {}
        for arq in modulos:
            try:
                if (arvore := _arvore_do_modulo(raiz, ref, arq, presentes)) is not None:
                    lado[arq] = itens_percorridos(arvore)
            except ILEGIVEL:  # fundo demais: conta como ilegível, igual ao módulo que o `ast.parse` recusa
                continue
        lados.append(lado)
    antes, depois = lados
    livres = {arq: Counter(i[:2] for i in itens) for arq, itens in depois.items()}
    novos = sum((livres[arq] for arq in depois if arq not in antes), Counter())
    return [msg("R-CONFORMIDADE", f"o item {hashlib.sha256(item.encode('utf-8', 'replace')).hexdigest()[:8]} ({' '.join(item.split())[:80]}) "
                f"saiu da lista que alimenta teste em {arq}, ou a lista deixou de ser percorrida à vista",
                "o teste que percorre a lista deixa de conferir o item com o CI verde, e item novo no lugar não o confere",
                f"devolva o item à lista e a lista ao laço com asserção, ou peça o rótulo `{ROTULO}` ao dono", "docs/regras/R-CONFORMIDADE.md")
            for arq, itens in sorted(antes.items()) for item in _itens_que_faltam(itens, livres.get(arq, novos))]


ARVORE_VAZIA = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"  # sem .gitattributes; git sem `--attr-source` dá erro e recua


def aprovado_com_a_base(raiz, aprovado, b):
    """A árvore da versão `aprovado` com a base `b` mesclada (`git merge-tree`): a troca que a base fez no mesmo teste depois da
    aprovação não é da branch (I-007). Com conflito ou erro do git, a própria versão aprovada (a medida de antes, mais estrita).
    Os atributos vêm da árvore vazia: o `.gitattributes` da árvore de trabalho (o head) não escolhe o driver de merge (S1)."""
    cod, saida = git(raiz, f"--attr-source={ARVORE_VAZIA}", "merge-tree", "--write-tree", aprovado, b)
    return saida.split("\n", 1)[0].strip() if cod == 0 else aprovado


def valores_para_conferir(raiz, base, head="HEAD"):
    """Os testes da base cuja única perda é o valor esperado trocado: na primeira entrega não barram, e o revisor os confere."""
    return [f"{arq}::{nome}" for arq, nome, perdas in perdas_dos_testes(raiz, base_efetiva(raiz, base, head), head)
            if perdas == [VALOR_TROCADO]]


def listar_valores_para_conferir(raiz, base, head):
    """Imprime (e põe no resumo) os valores esperados trocados que não barram, para o revisor conferir no parecer."""
    try:
        casos = valores_para_conferir(raiz, base, head)
    except FALHAS_DO_GIT:  # a falha do git já é violação das regras (falha fechada lá)
        return
    for caso in casos:
        print(f"catraca: confira no parecer (valor esperado trocado; não barra na primeira entrega): {caso}")
    if casos:
        resumo("valores esperados trocados (confira no parecer)", casos)


SHA = re.compile(r"[0-9a-f]{7,40}")


def commit_aprovado(raiz, b, h):
    """O commit mais novo de `b..h` citado em `commit:` por um parecer aprovado que a branch toca (pastas do `PASTA_E_REGRA`
    do forge-check); None sem ele (primeira entrega). Parecer de tipo trocado ou SHA fora de `b..h` não vale."""
    pastas, candidatos = None, []
    for rel in alterados(raiz, b, h):
        if not (rel.startswith("docs/") and rel.endswith(".md")):
            continue
        if pastas is None:
            fc = forge_check()
            pastas = {p: t for t, (p, _) in fc.PASTA_E_REGRA.items()}
        texto = ler(raiz, h, rel)
        campos = fc.ler_frontmatter(texto)[0] if texto else None
        if not campos or campos.get("tipo") != pastas.get(rel.rsplit("/", 1)[0]) or campos.get("parecer") != "aprovado":
            continue
        if not SHA.fullmatch(campos.get("commit", "")):
            continue
        cod, sha = git(raiz, "rev-parse", "--verify", "--quiet", campos["commit"] + "^{commit}")
        sha = sha.strip()
        if cod or git(raiz, "merge-base", "--is-ancestor", sha, h)[0] or not git(raiz, "merge-base", "--is-ancestor", sha, b)[0]:
            continue
        candidatos.append((int(git(raiz, "rev-list", "--count", sha)[1]), sha))
    return max(candidatos)[1] if candidatos else None


def modulos_descobriveis(raiz, ref, arquivos=None):
    """Módulos que o `discover -s tests` carrega em `ref` (o que `scripts/suite-partes.py` divide no CI): `test*.py` de nome
    importável na raiz de tests/ ou em pacote com `__init__.py` em cada pasta, pela árvore do git."""
    arquivos = listar(raiz, ref, "tests") if arquivos is None else arquivos
    pacotes = {a.rsplit("/", 1)[0] for a in arquivos if a.endswith("/__init__.py")}

    def descobrivel(arq):
        pastas, nome = arq.split("/")[1:-1], arq.rsplit("/", 1)[-1]
        dentro = all(p.isidentifier() and "/".join(["tests", *pastas[:i + 1]]) in pacotes for i, p in enumerate(pastas))
        return nome.startswith("test") and nome.endswith(".py") and nome[:-3].isidentifier() and dentro
    return [a for a in arquivos if descobrivel(a)]


def _testes_dos_modulos(raiz, ref, modulos, presentes):
    testes = 0
    for arq in modulos:
        arvore = _arvore_do_modulo(raiz, ref, arq, presentes)
        testes += 0 if arvore is None else sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_")
                                               for n in ast.walk(arvore))
    return testes


def forca_do_discover(raiz, ref):
    """(módulos descobríveis, `def test_*` neles, `def test_*` nos `tests/**/*.py` fora do discover) em `ref`; fora de conta
    ficam tests/catraca.py e tests/hooks/ (corpus)."""
    arquivos = listar(raiz, ref, "tests")
    presentes, modulos = set(arquivos), modulos_descobriveis(raiz, ref, arquivos)
    fora = [a for a in arquivos if a.endswith(".py") and a not in modulos and a != "tests/catraca.py" and not a.startswith("tests/hooks/")]
    return len(modulos), _testes_dos_modulos(raiz, ref, modulos, presentes), _testes_dos_modulos(raiz, ref, fora, presentes)


# T4: todo arquivo de teste de tests/ roda no CI, pelo discover, por um `run:` dos workflows com o caminho inteiro (fora de
# comentário de shell) ou pela exceção com motivo em `testes_fora_do_ci` de tests/config.json, lida só da base.
ARQUIVO_DE_TESTE = re.compile(r"tests/(?:[^/]+/)*(?:test[^/]*\.py|[^/]+_test\.py|[^/]+\.sh|[^/]+\.(?:test|spec)\.[^/]+)")
COMENTARIO_DE_SHELL = re.compile(r"(?:^|(?<=\s))#.*", re.M)
CLASSE_CITADA = re.compile(r"(?<![\w./-])tests\.((?:\w+\.)*test\w*)\.(\w+)")
MINIMO_DO_MOTIVO = 20  # caracteres visíveis


def textos_de_run(texto):
    """O texto de cada `run:` de um workflow, em linha ou em bloco (`|`, `>`), lido como texto e sem comentário de shell."""
    linhas, runs = texto.splitlines(), []
    for i, linha in enumerate(linhas):
        m = re.match(r"\s*(?:- )?run:\s*(.*)$", linha)
        if not m:
            continue
        if not m.group(1).startswith(("|", ">")):
            runs.append(m.group(1))
            continue
        coluna, bloco = linha.index("run:"), []
        for seguinte in linhas[i + 1:]:
            if seguinte.strip() and len(seguinte) - len(seguinte.lstrip()) <= coluna:
                break
            bloco.append(seguinte)
        runs.append("\n".join(bloco))
    return [COMENTARIO_DE_SHELL.sub("", r) for r in runs]


def runs_dos_workflows(raiz, ref):
    return [r for w in listar(raiz, ref, ".github/workflows") if w.endswith((".yml", ".yaml"))
            for r in textos_de_run(ler(raiz, ref, w) or "")]


def motivo_valido(motivo):
    return isinstance(motivo, str) and sum(not c.isspace() and unicodedata.category(c) not in CATEGORIAS_FORA
                                           for c in motivo) >= MINIMO_DO_MOTIVO


def testes_fora_do_ci(raiz, ref, excecoes):
    """Arquivos de teste de tests/ em `ref` que nem o discover, nem um `run:` dos workflows, nem a exceção com motivo rodam."""
    arquivos = listar(raiz, ref, "tests")
    descobertos, runs = set(modulos_descobriveis(raiz, ref, arquivos)), runs_dos_workflows(raiz, ref)
    return sorted(a for a in arquivos if ARQUIVO_DE_TESTE.fullmatch(a) and a not in descobertos
                  and not any(re.search(rf"(?<![\w./-]){re.escape(a)}(?![\w./-])", r) for r in runs)
                  and not motivo_valido(excecoes.get(a)))


def classes_citadas_ausentes(raiz, ref):
    """Cada `tests.<módulo>.<Classe>` citado num `run:` dos workflows de `ref` cuja classe não está no módulo (por AST)."""
    presentes, ausentes = set(listar(raiz, ref, "tests")), set()
    for modulo, classe in {c for r in runs_dos_workflows(raiz, ref) for c in CLASSE_CITADA.findall(r)}:
        arvore = _arvore_do_modulo(raiz, ref, f"tests/{modulo.replace('.', '/')}.py", presentes)
        if arvore is None or classe not in {n.name for n in arvore.body if isinstance(n, ast.ClassDef)}:
            ausentes.add(f"tests.{modulo}.{classe}")
    return ausentes


def _excecoes_do_ci(cfg):
    excecoes = (cfg or {}).get("testes_fora_do_ci") if isinstance(cfg, dict) else None
    return excecoes if isinstance(excecoes, dict) else {}


def regra_testes_no_ci(raiz, b, h, cfg_base, cfg_head=None):
    """I7b com T4, uma regra só: o teste que sai do alcance do CI barra. (1) Módulos e `def test_*` que o discover vê não caem
    e `def test_*` fora dele não sobem (rename para `tests/x.py`, pasta sem `__init__.py`, módulo ilegível); (2) arquivo de
    teste que nenhum caminho do CI roda e rodava (ou é novo); (3) classe citada num `run:` que deixou de existir; (4) exceção
    nova ou alterada em `testes_fora_do_ci` (vale a lista da base: a exceção nova só vale depois de mesclada com o rótulo)."""
    corrigir = (f"volte o teste ao padrão `tests/test*.py` (ou ao pacote com `__init__.py`), cite o caminho num `run:` do CI ou peça "
                f"o rótulo `{ROTULO}` ao dono")
    (mb, tb, fb), (mh, th, fh) = forca_do_discover(raiz, b), forca_do_discover(raiz, h)
    v = [msg("R-CONFORMIDADE", f"{oque} que o `discover` da suíte vê caíram de {antes} para {depois}", POR_QUE_DO_CI, corrigir,
             "docs/regras/R-CONFORMIDADE.md")
         for oque, antes, depois in (("módulos de teste", mb, mh), ("testes `test_*`", tb, th)) if depois < antes]
    if fh > fb:
        v.append(msg("R-CONFORMIDADE", f"testes `test_*` em tests/ fora do alcance do `discover` subiram de {fb} para {fh}",
                     POR_QUE_DO_CI, corrigir, "docs/regras/R-CONFORMIDADE.md"))
    excecoes = _excecoes_do_ci(cfg_base)
    for a, motivo in sorted(_excecoes_do_ci(cfg_head).items()):
        if excecoes.get(a) != motivo:
            v.append(msg("R-CONFORMIDADE", f"exceção nova em `testes_fora_do_ci`: {neutralizar(a)[:CORTE_DA_DECISAO]}",
                         "a exceção tira o arquivo de teste do CI", f"rode o teste no CI ou peça o rótulo `{ROTULO}` ao dono",
                         "docs/regras/R-CONFORMIDADE.md"))
    for a in sorted(set(testes_fora_do_ci(raiz, h, excecoes)) - set(testes_fora_do_ci(raiz, b, excecoes))):
        v.append(msg("R-CONFORMIDADE", f"arquivo de teste que nenhum comando do CI roda: {a}", POR_QUE_DO_CI,
                     f"{corrigir}; a exceção com motivo vai em `testes_fora_do_ci` de tests/config.json", "docs/regras/R-CONFORMIDADE.md"))
    for c in sorted(classes_citadas_ausentes(raiz, h) - classes_citadas_ausentes(raiz, b)):
        v.append(msg("R-CONFORMIDADE", f"classe citada num `run:` do CI não existe: {c}", "o passo que a cita não roda o teste que diz rodar",
                     f"restaure a classe ou atualize o `run:`, ou peça o rótulo `{ROTULO}` ao dono", "docs/regras/R-CONFORMIDADE.md"))
    return v


def _teto_valido(teto):
    return type(teto) is int and teto >= 0


def regra_teto_pulados(cb, ch):
    """T3: `teto_pulados` de tests/config.json (o máximo de testes pulados na suíte do CI) só cai; sair ou virar outro tipo barra."""
    if not isinstance(cb, dict) or "teto_pulados" not in cb:
        return []
    tb, th = cb["teto_pulados"], (ch if isinstance(ch, dict) else {}).get("teto_pulados")
    if not _teto_valido(th):
        oque = "`teto_pulados` saiu de tests/config.json ou não é inteiro >= 0"
    elif _teto_valido(tb) and th > tb:
        oque = f"`teto_pulados` subiu de {tb} para {th}"
    else:
        return []
    return [msg("R-CONFORMIDADE", oque, "teste pulado não prova nada, e o teto que sobe deixa o pulo se acumular",
                f"desfaça o pulo novo em vez de subir o teto, ou peça o rótulo `{ROTULO}` ao dono", "docs/regras/R-CONFORMIDADE.md")]


# MUTANTES-SPEC-HOOKS: diff que muda linha de guarda em código Python de controle (a classe C do `forge-check classe`, pela
# mesma lista: `motivo_de_controle`; hooks/, bin/, scripts/, templates/projeto/...; fora os testes, salvo os PROTEGIDOS de tests/) pede mutante declarado
# numa spec de tests/mutantes/ do próprio diff. A análise é a do `bin/forge-mutante --cobertura` (uma fonte só), carregado ao lado
# deste script (no CI, o da base), sobre o diff merge-base..head; Python é `*.py` ou o script com shebang de python.
SPEC_DE_MUTANTES = re.compile(r"tests/mutantes/[^/]+\.json")
FALTAS_DE_MUTANTE = ("sem mutante", "só equivalente", "apagada")
MOSTRADAS_POR_ARQUIVO = 5


def forge_mutante():
    """O `bin/forge-mutante` ao lado deste script (no CI, o da base), como módulo."""
    caminho = Path(__file__).resolve().parent.parent / "bin" / "forge-mutante"
    loader = SourceFileLoader("forge_mutante", str(caminho))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_mutante", loader))
    loader.exec_module(modulo)
    return modulo


def msg_guarda(oque):
    return msg("R-QA", oque, "mudar a guarda de um hook sem mutante declarado deixa o ramo de falha sem prova (2 dos 4 escapes do P7)",
               "declare um mutante por condição mudada em tests/mutantes/<pedido>.json (`bin/forge-mutante --cobertura --base <base>` "
               f"lista as que faltam), ou a isenta com motivo, ou declare `R-QA` no `[{ROTULO}: ...]` do título e peça o rótulo ao dono", "docs/regras/R-QA.md")


def _texto_no(raiz, ref, arq):
    """Texto de `arq` em `ref`, "" se ausente; o git que falha num presente levanta (falha fechada)."""
    if not existe(raiz, ref, arq):
        return ""
    texto = ler(raiz, ref, arq)
    if texto is None:
        raise ErroDeGit(msg_falha_git(f"o `git show` de {arq} em {ref} falhou"))
    return texto


def _specs_do_diff(raiz, ref, fm, mudados, acusar=lambda spec, motivo: msg_guarda(f"spec de mutantes inválida: {spec} ({motivo})")):
    """(mutantes, isentas, violações) das specs de tests/mutantes/ entre os `mudados`, lidas em `ref`; a ausente é pulada."""
    mutantes, isentas, v = [], [], []
    for spec in filter(SPEC_DE_MUTANTES.fullmatch, mudados):
        if not existe(raiz, ref, spec):
            continue
        try:
            dados = json_raso(_texto_no(raiz, ref, spec))
            problemas = fm.validar_spec(dados)
        except (ValueError, TypeError, AttributeError, KeyError) as e:
            problemas = [type(e).__name__]
        if problemas:
            v.append(acusar(spec, neutralizar("; ".join(map(str, problemas)))))
            continue
        mutantes += [(spec, m) for m in dados["mutantes"]]
        isentas += list(dados.get("isentas", []))
    return mutantes, isentas, v


def _hunks(raiz, b, h, arq, fm):
    cod, corpo = git(raiz, "--literal-pathspecs", "diff", "-U0", "--no-renames", "--no-color", "--no-ext-diff", "--text",
                     "--no-textconv", b, h, "--", arq)
    if cod:
        raise ErroDeGit(msg_falha_git(f"o `git diff` de {arq} falhou"))
    return [(range(int(a), int(a) + int(n or 1)), range(int(c), int(c) + int(m or 1))) for a, n, c, m in fm.HUNK.findall(corpo)]


def e_python(raiz, b, h, arq):
    """True se `arq` é `*.py` ou, sem extensão, começa por shebang de python no head (ou na base, se saiu)."""
    if arq.endswith(".py"):
        return True
    if "." in arq.rsplit("/", 1)[-1]:
        return False
    texto = ler(raiz, h, arq) if existe(raiz, h, arq) else ler(raiz, b, arq)
    primeira = (texto or "").split("\n", 1)[0]
    return primeira.startswith("#!") and "python" in primeira


def guardas_do_diff(raiz, b, h, mudados):
    """(arquivos Python de controle do diff, violação): a classe C do `forge-check classe` (`motivo_de_controle`, com os
    PROTEGIDOS e SENSIVEIS daqui), fora os testes (`TESTE`); o PROTEGIDO de tests/ (esta catraca, a neutralidade) é controle e
    entra (E1.567). Sem o forge-check, falha fechada."""
    try:
        fc = forge_check()
    except (OSError, SyntaxError, ImportError) as e:
        return [], [msg_guarda(f"não consegui carregar bin/forge-check para achar o código de controle do diff ({type(e).__name__})")]
    listas = argparse.Namespace(PROTEGIDOS=PROTEGIDOS, SENSIVEIS=SENSIVEIS, FORMA_COMPILADA=FORMA_COMPILADA)
    return [a for a in mudados if fc.motivo_de_controle(a, listas) and (a.startswith(PROTEGIDOS) or not fc.TESTE.search(a))
            and e_python(raiz, b, h, a)], []


def regra_guardas_dos_hooks(raiz, b, h):
    """MUTANTES-SPEC-HOOKS: condição mudada ou apagada em código Python de controle (classe C) sem mutante (ou isenta) numa
    spec do diff barra."""
    mudados = alterados(raiz, b, h)
    candidatos = [a for a in mudados if not a.endswith((".md", ".json", ".yml", ".yaml", ".txt", ".sh", ".toml", ".cfg"))]
    if not candidatos:
        return []
    hooks, v = guardas_do_diff(raiz, b, h, candidatos)
    if v or not hooks:
        return v
    try:
        fm = forge_mutante()
    except (OSError, SyntaxError, ImportError) as e:
        return [msg_guarda(f"não consegui carregar bin/forge-mutante para conferir as guardas de {', '.join(hooks)} ({type(e).__name__})")]
    mutantes, isentas, v = _specs_do_diff(raiz, h, fm, mudados)
    lidos, por_arquivo = [], []
    for arq in hooks:
        try:
            por_arquivo.append(fm.analisar_com_textos(arq, _hunks(raiz, b, h, arq, fm), _texto_no(raiz, b, arq),
                                                      _texto_no(raiz, h, arq), mutantes, isentas, set()))
        except ILEGIVEL as e:
            v.append(msg_guarda(f"não consegui analisar as guardas de {arq} ({neutralizar(str(e))[:CORTE_DA_DECISAO]})"))
            continue
        lidos.append(arq)
    linhas = iter(fm.movidas(por_arquivo))  # como o `forge-mutante --cobertura`: a apagada coberta noutro arquivo é movida
    for arq, (saida, _textos) in zip(lidos, por_arquivo):
        saida = [next(linhas) for _ in saida]
        faltas = [neutralizar(x) for x in saida if x.startswith(FALTAS_DE_MUTANTE)]
        if faltas:
            mais = f" e mais {len(faltas) - MOSTRADAS_POR_ARQUIVO}" if len(faltas) > MOSTRADAS_POR_ARQUIVO else ""
            v.append(msg_guarda(f"guarda de {arq} mudada sem mutante declarado: {'; '.join(faltas[:MOSTRADAS_POR_ARQUIVO])}{mais}"))
    return v


def msg_prova(oque, corrigir):
    return msg("R-QA", oque, "o mutante que sai com a guarda ainda no código leva junto a prova dela, e a mutação do CI segue verde",
               f"{corrigir}, ou declare `R-QA` no `[{ROTULO}: ...]` do título e peça o rótulo ao dono", "docs/regras/R-QA.md")


def _faixas_da_troca(texto, de, para):
    """As faixas (início, fim) de `texto` que a troca muda, uma por ocorrência do `de`: ele sem o começo e o fim comuns ao `para`
    (o alinhamento de `por_que_a_troca_nao_cobre` do forge-mutante)."""
    prefixo, sufixo = len(os.path.commonprefix([de, para])), len(os.path.commonprefix([de[::-1], para[::-1]]))
    comum = min(prefixo + sufixo, len(de), len(para))
    return [(m.start() + comum - sufixo, m.start() + len(de) - comum + prefixo) for m in re.finditer(f"(?={re.escape(de)})", texto)]


def _mesmo_ponto(a, b, c, d):
    """As faixas (a, b) e (c, d) se sobrepõem; só encostadas são guardas vizinhas, salvo quando uma é vazia (inserção)."""
    vazia = a == b or c == d
    return a < d + vazia and c < b + vazia


def _coberta(texto, troca, trocas_do_head, trocas_da_base):
    """A `troca` retirada segue provada: uma do head muda o mesmo ponto do `texto` (trecho realinhado) ou é substituta, com o mesmo
    trecho e ausente da base. A que já estava na base, com o mesmo trecho e outro ponto, prova outra guarda."""
    faixas = _faixas_da_troca(texto, *troca)
    return any(de == troca[0] and (de, para) not in trocas_da_base
               or any(_mesmo_ponto(*x, *y) for x in faixas for y in _faixas_da_troca(texto, de, para)) for de, para in trocas_do_head)


def _outras_specs(raiz, h, arq, mudadas):
    """As specs do head fora do diff que citam `arq`."""
    cod, saida = git(raiz, "grep", "-l", "-z", "-F", "-e", arq, h, "--", "tests/mutantes")
    if cod > 1:  # 1 é "nenhuma"
        raise ErroDeGit(msg_falha_git(f"o `git grep` das specs que citam {arq} falhou"))
    return sorted({n.split(":", 1)[1] for n in saida.split("\0") if n} - set(mudadas))


def regra_mutante_removido(raiz, b, h):
    """CATRACA-DEFEITOS-TRIADOS: mutante que some de uma spec editada ou apagada, com o trecho dele ainda no arquivo do head e
    sem outro mutante do head no mesmo ponto, barra. A spec ilegível na base também: não se sabe o que ela provava. Limite: o trecho
    que muda no arquivo, mesmo só num espaço ou comentário, conta como guarda mudada."""
    specs = [a for a in alterados(raiz, b, h) if SPEC_DE_MUTANTES.fullmatch(a)]
    if not specs:
        return []
    try:
        fm = forge_mutante()
    except (OSError, SyntaxError, ImportError) as e:
        return [msg_prova(f"não consegui carregar bin/forge-mutante para comparar as specs ({type(e).__name__})", "conserte o arquivo")]
    antes, _, v = _specs_do_diff(raiz, b, fm, specs, lambda spec, motivo: msg_prova(
        f"spec de mutantes ilegível na base: {spec} ({motivo})", "deixe a spec como está"))
    textos, do_head, retirados = {}, _specs_do_diff(raiz, h, fm, specs)[0], []

    @functools.cache
    def fora(arq):  # as specs fora do diff são iguais na base e no head
        return _specs_do_diff(raiz, h, fm, _outras_specs(raiz, h, arq, specs))[0]

    def descoberto(m, iguais):
        no_head, na_base = ([t for _, n in ms + iguais if n["arquivo"] == m["arquivo"] for t in fm.trocas(n)]
                            for ms in (do_head, antes))
        return not all(_coberta(textos[m["arquivo"]], t, no_head, na_base) for t in fm.trocas(m))

    for spec, m in antes:
        arq = m["arquivo"]
        if arq not in textos:
            dados = ler_bytes(raiz, h, arq) if existe(raiz, h, arq) else b""  # bytes: o modo texto do `git` trocaria o CRLF
            if dados is None:
                raise ErroDeGit(msg_falha_git(f"o `git show` de {arq} em {h} falhou"))
            textos[arq] = dados.decode("utf-8", "replace")
        if all(de in textos[arq] for de, _ in fm.trocas(m)) and descoberto(m, []) and descoberto(m, fora(arq)):
            retirados.append(neutralizar(f"{spec} {m['id']} ({arq})"))
    if retirados:
        mais = f" e mais {len(retirados) - MOSTRADAS_POR_ARQUIVO}" if len(retirados) > MOSTRADAS_POR_ARQUIVO else ""
        v.append(msg_prova(f"mutante retirado com o trecho ainda no código: {'; '.join(retirados[:MOSTRADAS_POR_ARQUIVO])}{mais}",
                           "devolva o mutante ou declare outro no mesmo ponto do arquivo"))
    return v


def deficits_do_ci(raiz, b, h):
    """O quanto o head piora o que as regras desta seção medem (para o rótulo preso ao conteúdo, P9): piora somada dos módulos
    de controle, módulos e testes que saem do discover, testes fora dele e arquivos de teste novos fora do CI."""
    modulos = [a for a in listar(raiz, b, "tests") if eh_controle(a)]
    fb, fh = forca_por_modulo(raiz, b, modulos), forca_por_modulo(raiz, h, modulos)
    controle = tuple(sum(p) for p in zip((0, 0, 0), *(_piora(fb[a], fh[a]) for a in modulos)))
    (mb, tb, ob), (mh, th, oh) = forca_do_discover(raiz, b), forca_do_discover(raiz, h)
    excecoes = _excecoes_do_ci(json_de(raiz, b, "tests/config.json"))
    fora = len(set(testes_fora_do_ci(raiz, h, excecoes)) - set(testes_fora_do_ci(raiz, b, excecoes)))
    return controle + tuple(max(d, 0) for d in (mb - mh, tb - th, oh - ob)) + (fora,)


def regra_custo(raiz, ref, permitido):
    v = []
    for arq in sorted(a for p in PASTAS_CUSTO for a in listar(raiz, ref, p)):
        texto = ler(raiz, ref, arq)
        if texto is None:
            continue
        for nome, padrao in CUSTO.items():
            if nome == "segredo-do-workflow" and not arq.startswith(".github/workflows/"):
                continue
            if nome in permitido.get(arq, []):
                continue
            m = re.search(padrao, texto, re.I)
            if m:
                linha = texto.count("\n", 0, m.start()) + 1
                v.append(msg("R-CUSTO", f"{nome} em {arq}:{linha}", "nada no Forge pode consumir API paga ou segredo",
                             f"remova o uso, ou inclua `{nome}` para o arquivo em `custo_permitido` com autorização do usuário",
                             "docs/regras/R-LIMITES.md"))
    return v


def msg_protegido(a):
    return msg("R-CONFORMIDADE", f"mudança em {a}", "workflows, rulesets, CODEOWNERS, hooks do git, dependabot, a catraca, os hooks que decidem o bloqueio, o forge-check e o aceite de risco são os próprios controles",
               f"só passa com o rótulo `{ROTULO}` do dono, aplicado depois do último push", ADR)


def arquivo_da_violacao(v):
    """O caminho de uma violação "mudança em <arquivo>" de `regra_protegidos`; None para qualquer outra violação."""
    prefixo, sufixo = msg_protegido("\0").split("\0")
    if not (v.startswith(prefixo) and v.endswith(sufixo)) or len(v) <= len(prefixo) + len(sufixo):
        return None
    a = v[len(prefixo):-len(sufixo)]
    return a if msg_protegido(a) == v else None


def regra_protegidos(raiz, b, h):
    if not existe(raiz, b, "tests/catraca.py"):  # introdução da própria catraca; erro do git levanta (não é "ausente")
        return []
    return [msg_protegido(a) for a in alterados(raiz, b, h) if (a.startswith(PROTEGIDOS) or toca_aceite(a)) and not acrescimo_inerte(raiz, b, h, a)]


PRAGMA_DE_FERRAMENTA = re.compile(rb"noqa|type:\s*ignore|pragma|nosec|pylint|shellcheck|fmt:|flake8", re.I)  # comentário que desliga uma checagem
MONOTONICAS = ("PROTEGIDOS", "SENSIVEIS", "PASTAS_CUSTO", "CUSTO")  # S2: constantes em que mais itens é mais estrito; vale a lista da base


def ler_bytes(raiz, ref, caminho):
    r = subprocess.run(["git", "-C", str(raiz), "show", f"{ref}:{caminho}"], capture_output=True, timeout=60,
                       env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
    return None if r.returncode else r.stdout


def mesmo_arquivo_e_modo(raiz, base, head, caminho):
    """True só se `caminho` existe nos dois lados como arquivo comum, alterado (`M`) e com o mesmo modo."""
    cod, bruto = git(raiz, "diff", "--no-renames", "--raw", "-z", base, head, "--", caminho)
    campos = bruto.split("\0")[0].split()
    return not cod and len(campos) == 5 and campos[4] == "M" and campos[0] == ":" + campos[1] and campos[1] in ("100644", "100755")


def _nome_atribuido(no):
    """Nome da atribuição `NOME = ...` de um alvo só; None para qualquer outro nó."""
    if isinstance(no, ast.Assign) and len(no.targets) == 1 and isinstance(no.targets[0], ast.Name):
        return no.targets[0].id
    return None


def _itens(no):
    """Itens de uma tupla, lista ou dicionário literal (par chave/valor no dicionário); None para outro valor."""
    v = no.value
    if isinstance(v, ast.Dict):
        return list(zip(v.keys, v.values))
    if isinstance(v, (ast.Tuple, ast.List)):
        return [(x,) for x in v.elts]
    return None


def _so_acrescimo_de_itens(antes, depois):
    """Mesma constante, mesmo tipo de contêiner, itens da base na mesma ordem no head e só literais de texto novos."""
    a, d = _itens(antes), _itens(depois)
    if a is None or d is None or type(antes.value) is not type(depois.value):
        return False
    marca = lambda par: tuple(ast.dump(x) for x in par)
    faltam = [marca(p) for p in a]
    novos = []
    for par in d:
        if faltam and marca(par) == faltam[0]:
            faltam.pop(0)
        else:
            novos.append(par)
    chaves_novas = [ast.dump(par[0]) for par in novos if len(par) == 2]
    repete_chave = bool(set(chaves_novas) & {ast.dump(p[0]) for p in a if len(p) == 2}) or len(set(chaves_novas)) != len(chaves_novas)  # chave repetida troca o valor
    return not faltam and not repete_chave and all(isinstance(x, ast.Constant) and isinstance(x.value, str) for par in novos for x in par)


def _monotonicas_da_base(arvore):
    """Nomes da lista `MONOTONICAS` declarada na base (tupla de textos); vazio se não houver, e a S2 não vale."""
    for no in arvore.body:
        if _nome_atribuido(no) == "MONOTONICAS" and isinstance(no.value, ast.Tuple):
            return {e.value for e in no.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)}
    return set()


def acrescimo_inerte(raiz, base, head, caminho):
    """M9, alcance S1 + S2 (decisão do dono, modelo de ameaças do L3). Passa sem o rótulo só em Python que mantém o modo e:
    S1: a árvore de sintaxe é igual na base e no head (`ast.parse` sobre os bytes; só comentário, espaço ou quebra de linha; docstring conta como código;
        a linha `#!` não é comentário: com `#!` na base ou no head, a primeira linha tem de ser igual byte a byte);
    S2: a diferença são só itens literais acrescentados a uma constante da lista `MONOTONICAS` da base, sem reatribuição nova nem outro nó mudado.
    Todo o resto (função nova, arquivo novo ou apagado, binário, outra linguagem, AST diferente) pede o rótulo: falha fechada.
    Comentário que desliga uma checagem de ferramenta (`PRAGMA_DE_FERRAMENTA`) também pede o rótulo."""
    antes, depois = ler_bytes(raiz, base, caminho), ler_bytes(raiz, head, caminho)
    if antes is None or depois is None or not mesmo_arquivo_e_modo(raiz, base, head, caminho):
        return False
    if not all(caminho.endswith(".py") or re.match(rb"#!.*python", lado) for lado in (antes, depois)):  # Python nos dois lados
        return False
    if (antes.startswith(b"#!") or depois.startswith(b"#!")) and antes.split(b"\n", 1)[0] != depois.split(b"\n", 1)[0]:
        return False  # a linha `#!` escolhe o interpretador e as opções: tem efeito que a árvore não compara
    try:
        arv_antes, arv_depois = ast.parse(antes), ast.parse(depois)
    except (SyntaxError, ValueError):
        return False
    if any(PRAGMA_DE_FERRAMENTA.search(linha) for linha in (Counter(depois.splitlines()) - Counter(antes.splitlines()))):
        return False
    if ast.dump(arv_antes) == ast.dump(arv_depois):
        return True
    if caminho != "tests/catraca.py" or len(arv_antes.body) != len(arv_depois.body):
        return False
    monotonicas = _monotonicas_da_base(arv_antes)
    mudados = [(a, d) for a, d in zip(arv_antes.body, arv_depois.body) if ast.dump(a) != ast.dump(d)]
    return all(_nome_atribuido(a) in monotonicas and _nome_atribuido(d) == _nome_atribuido(a) and _so_acrescimo_de_itens(a, d) for a, d in mudados)


FORMA_COMPILADA = re.compile(r"(^|/)__pycache__/|\.(pyc|pyo|pyd|so)$")  # lista fixa: o que o interpretador carrega no lugar do fonte (K10-CAT)


def regra_compilados(raiz, b, h):
    """A forma compilada (bytecode, extensão nativa) é carregada no lugar do fonte: mudá-la troca o controle sem mudar o fonte.
    Em qualquer pasta, pede o rótulo como um protegido; o que `regra_protegidos` já pede (prefixo de `hooks/_comum.py`) não conta duas vezes."""
    return [msg_protegido(a) for a in alterados(raiz, b, h) if FORMA_COMPILADA.search(a) and not a.startswith(PROTEGIDOS)]


def regra_arquivos_de_regras(raiz, b, h, cfg_base):
    """Apagar ou mover arquivo com `invariantes` ou de `docs/regras/` tira a regra do alcance dos testes."""
    v = []
    for a in alterados(raiz, b, h):
        if ler(raiz, h, a) is None and ler(raiz, b, a) is not None and (a in cfg_base.get("invariantes", {}) or a.startswith("docs/regras/")):
            v.append(msg("R-CONFORMIDADE", f"arquivo de regra apagado ou movido: {a}", "as regras da fábrica vivem nestes arquivos e os testes os procuram pelo caminho",
                         f"restaure o arquivo ou peça o rótulo `{ROTULO}` ao dono", "docs/regras/R-CONFORMIDADE.md"))
    return v


# --- A lista fechada dos pareceres só diminui (G2 R11, E3 da ADR 0019; ataques L1 a L11 em docs/security/ameacas/v049-g2-parecer-status-v0.md)
LISTA_FECHADA = ".github/pareceres-lista-fechada.json"  # o mesmo caminho do leitor (bin/forge_pareceres.py) e de PROTEGIDOS


def lista_fechada_em(raiz, ref):
    """O conjunto da lista fechada em `ref`, lido pelo blob da árvore (`ls-tree` e `cat-file`, sem seguir link: L5); None se
    ausente. Fora de arquivo comum 100644 (link, submódulo, pasta, executável) ou fora da forma (lista JSON de inteiros, sem BOM,
    NaN nem texto depois): `ValueError`. Falha do git: `ErroDeGit` (falha fechada)."""
    entrada = blob_e_modo(raiz, ref, LISTA_FECHADA)
    if entrada is None:
        return None
    if entrada[0] != "100644":
        raise ValueError(f"modo {entrada[0]}")
    cod, texto = git(raiz, "cat-file", "blob", entrada[1])  # UnicodeDecodeError é ValueError: fora da forma
    if cod:
        raise ErroDeGit(msg_falha_git(f"`git cat-file blob` de {LISTA_FECHADA} em {ref} falhou"))
    numeros = json_raso(texto)  # NaN e Infinity viram float, que a forma recusa abaixo
    if not isinstance(numeros, list) or not all(type(n) is int for n in numeros):
        raise ValueError("não é lista de inteiros")
    return frozenset(numeros)


def regra_lista_so_diminui(raiz, b, h):
    """R11, em lista positiva (AR-3, AR-15): passa com a lista ausente na base `b`, ou com a da base, a de `h` (L_m, a árvore
    que entra) e a do head do PR (L_h, `ponta_promovida`) presentes e na forma, L_m e L_h contidas na da base. Qualquer outra
    combinação reprova, e nem o rótulo do dono nem a dispensa do dia a dia a calam (NAO_LIBERAVEL)."""
    try:
        base = lista_fechada_em(raiz, b)
        if base is None:
            return []
        lm, lh = lista_fechada_em(raiz, h), lista_fechada_em(raiz, ponta_promovida(raiz, b, h))
        if lm is not None and lh is not None and lm <= base and lh <= base:
            return []
        oque = "acrescenta número, apaga ou renomeia"
    except ValueError:
        oque = "fora da forma (lista JSON de inteiros num arquivo comum 100644)"
    return [msg("R-CONFORMIDADE", f"a lista fechada dos pareceres {LISTA_FECHADA} {oque}",
                "depois de criada, a lista só diminui: número novo ou lista apagada devolve PR ao caminho do parecer em arquivo (E3)",
                f"deixe a lista com os mesmos números ou menos, no mesmo caminho e forma; {NAO_LIBERAVEL}", "docs/adr/0019-parecer-como-status.md")]


def violacoes_das_regras(raiz, base, head="HEAD"):
    try:
        return _violacoes_das_regras(raiz, base, head)
    except FALHAS_DO_GIT as e:
        return [violacao_de_git(e)]


def _violacoes_das_regras(raiz, base, head):
    b = base_efetiva(raiz, base, head)
    cb, ch = json_de(raiz, b, "tests/config.json"), json_de(raiz, head, "tests/config.json")
    permitido = (ch or {}).get("custo_permitido", {})
    return (regras_de_config(cb, ch or {}) + regra_arquivos_de_regras(raiz, b, head, cb or {}) + regra_hooks(raiz, b, head) + regra_testes(raiz, b, head)
            + regra_testes_enfraquecidos(raiz, b, head) + regra_controles_enfraquecidos(raiz, b, head)
            + regra_testes_afrouxados(raiz, b, head, commit_aprovado(raiz, b, head)) + regra_itens_de_lista(raiz, b, head)
            + regra_testes_no_ci(raiz, b, head, cb, ch) + regra_teto_pulados(cb, ch) + regra_guardas_dos_hooks(raiz, b, head)
            + regra_mutante_removido(raiz, b, head) + regra_politica(raiz, b, head)
            + regra_custo(raiz, head, permitido) + regra_protegidos(raiz, b, head) + regra_compilados(raiz, b, head)
            + regra_lista_so_diminui(raiz, b, head))


# --- Dispensa do dia a dia (CATRACA-ROTULO-SO-AFROUXA, v048 E14.1051; desenho em docs/security/catraca-rotulo-so-afrouxa.md) --
# Só a violação "mudança em <arquivo>" destes arquivos sai, e só com C6, C7, C8 e as cercas abaixo; qualquer erro pede o rótulo.
# Lista fechada e fora de MONOTONICAS: item novo afrouxa e passa pelo rótulo (este arquivo é núcleo, e o CI roda o da base).
DIA_A_DIA = ("hooks/conformidade.py", "bin/forge_tamanho.py")
FIXTURES_DO_DIA = {"hooks/conformidade.py": "tests/hooks/conformidade/"}
ACOMPANHANTES = ("tests/", "docs/", "changelog.d/")  # o que muda junto sem tirar a dispensa; os PROTEGIDOS pedem o rótulo por si
DINAMICOS = frozenset({"exec", "eval", "compile", "__import__", "__builtins__", "import_module", "SourceFileLoader",
                       "spec_from_file_location", "run_path", "run_module"}  # carregam código sem `import` novo (A9)
                      | {"open", "read_text", "read_bytes", "read", "loads", "load"}  # leem arquivo (A9: a guarda em docs/, tests/)
                      | {"Popen", "run", "call", "check_call", "check_output", "getoutput", "getstatusoutput", "system", "popen",
                         "execv", "execve", "execl", "execle", "execlp", "execlpe", "execvp", "execvpe", "spawnv", "spawnve", "spawnl",
                         "spawnle", "spawnlp", "spawnlpe", "spawnvp", "spawnvpe", "_execvpe", "_spawnvef",
                         "_fork_exec", "fork_exec"}  # criam processo (A9: a guarda rodada de fora)
                      | {"getattr", "globals", "vars", "locals", "__dict__", "__getattribute__"}  # reflexão: chegam a exec sem o nome
                      | {"posix_spawn", "posix_spawnp", "fork", "forkpty", "startfile", "create_subprocess_exec",
                         "create_subprocess_shell", "exec_module", "load_module", "__globals__", "__subclasses__", "f_globals",
                         "f_locals", "f_builtins", "attrgetter", "methodcaller"})  # os mesmos três fins, por outro nome (v052 E900.947)
LINHA_AFROUXA = re.compile(r"^\s*afrouxa\s*:", re.M | re.I)


def forge_pareceres():
    """O `bin/forge_pareceres.py` ao lado deste script (no CI, o da base), como o `forge_check`."""
    caminho = Path(__file__).resolve().parent.parent / "bin" / "forge_pareceres.py"
    spec = importlib.util.spec_from_file_location("forge_pareceres", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def _usos(arvore):
    """Módulos importados (uma vez cada) e nomes que carregam código (DINAMICOS, contados) de uma árvore de sintaxe. O nome conta
    como nome ou atributo e, em chave própria (`indireto`: trocar um pelo outro também é uso a mais), como item de `import`, texto
    entre colchetes e atributo de `case`; o texto solto, que o hook usa como dado, não."""
    usos = Counter()
    for no in ast.walk(arvore):
        if isinstance(no, (ast.Import, ast.ImportFrom)):
            modulos = [no.module] if isinstance(no, ast.ImportFrom) else [a.name for a in no.names]
            usos.update({f"import {'.' * getattr(no, 'level', 0)}{m}": 1 for m in modulos})
        usos.update(n for n in (getattr(no, "id", None), getattr(no, "attr", None)) if n in DINAMICOS)
        indiretos = [*getattr(no, "kwd_attrs", ())]
        if isinstance(no, ast.alias):
            indiretos.append(no.name)
        if isinstance(no, ast.Subscript) and isinstance(no.slice, ast.Constant):
            indiretos.append(no.slice.value)
        usos.update(f"indireto {n}" for n in indiretos if n in DINAMICOS)
    return usos


def _canonica(d):
    """A fixture sem a `descricao`, em texto estável (C6: o par é pelo conteúdo, não pelo nome)."""
    return json.dumps({k: v for k, v in d.items() if k != "descricao"}, sort_keys=True)


def dia_a_dia_sem_afrouxar(raiz, b, h, sha, dia):
    """True só se: cada arquivo de `dia` é `M` comum de mesmo modo, com o blob do head do PR (`sha`) e sem import, nem uso a
    mais de um nome de DINAMICOS (carga de código, leitura de arquivo, processo, reflexão), novos (A7, A9); o resto do diff é PROTEGIDO ou ACOMPANHANTE comum (A9); e, onde há corpus, (C6) o conteúdo de toda
    fixture da base que sai ou muda volta numa do head, fora a `descricao`, e (C7, sem rodar o hook) nenhuma fixture nova ou
    mudada espera `codigo` 0: liberação nova vale como afrouxar. Erro do git ou fixture fora da forma levanta (quem chama: rótulo)."""
    cod, bruto = git(raiz, "diff", "--no-renames", "--raw", "-z", b, h)
    if cod:
        raise ErroDeDiff(msg_diff(b, h))
    partes = bruto.split("\0")
    entradas = [(cab.split()[1], cab.split()[4], p) for cab, p in zip(partes[0::2], partes[1::2])]
    for modo, _, p in entradas:
        if p in dia:
            vale = mesmo_arquivo_e_modo(raiz, b, h, p) and blob_e_modo(raiz, h, p) == blob_e_modo(raiz, sha, p)
        else:
            vale = p.startswith(PROTEGIDOS) or (modo in ("000000",) + MODOS_COMUNS and p.startswith(ACOMPANHANTES))
        if not vale:
            return False
    if any(not _usos(ast.parse(ler_bytes(raiz, h, p))) <= _usos(ast.parse(ler_bytes(raiz, b, p))) for p in dia):
        return False
    for pasta in (FIXTURES_DO_DIA[p] for p in dia if p in FIXTURES_DO_DIA):
        saem = {_canonica(json_raso(ler(raiz, b, p))) for _, s, p in entradas if p.startswith(pasta) and s in ("D", "M")}
        chegam = [json_raso(ler(raiz, h, p)) for _, s, p in entradas if p.startswith(pasta) and s in ("A", "M")]
        if not saem <= {_canonica(d) for d in chegam}:
            return False
        if any(d["esperado"]["codigo"] == 0 for d in chegam):
            return False
    return True


def origem_do_parecer(raiz, fp, repo, contas, sha, contexto):
    """(origem, status): o status `contexto` mais novo das `contas` entre o head do PR (`sha`) e os ancestrais de 1.º pai dos
    quais o diff até `sha` fica só em PARECERES (os portões commitam o parecer depois do Revisar-sha, como a herança do
    `vigentes`); o 1.º commit com outro arquivo encerra a busca, e o status dele e dos anteriores não vale. Do status achado
    até `sha`, o arquivo também tem de ser parecer para as outras ferramentas (`e_parecer` e `so_pareceres_a_frente`, com as pastas
    recusadas do forge-check); conferido depois da busca, para o reprovado mais novo de um commit anterior não sumir (v052 E900.947).
    Sem status, com arquivo recusado ou com o comentário apontado por mais de um status (`repetido`): levanta."""
    achados = []
    for c in git(raiz, "rev-list", "--first-parent", "--max-count=50", sha)[1].split():
        cod, nomes = git(raiz, "diff", "--no-renames", "--name-only", "-z", c, sha)
        if cod or not all(p.startswith(PARECERES) for p in nomes.split("\0") if p):
            break
        achados += [(fp.quando(s), c, s) for s in fp.statuses_de(raiz, repo, c)
                    if s.get("context") == contexto and fp.login(s.get("creator")) in contas]
    _, origem, status = max(achados, key=lambda a: a[0])
    nomes = git(raiz, "diff", "--no-renames", "--name-only", "-z", origem, sha)[1]
    if not all(fp.e_parecer(p) for p in nomes.split("\0") if p):
        raise fp.Recusa("depois do status há arquivo que não é parecer")
    if forge_check().so_pareceres_a_frente(raiz, origem, sha)[0] is not None:
        raise fp.Recusa("depois do status há arquivo que o forge-check não aceita como parecer")
    if fp.repetido(status, achados):
        raise fp.Recusa("comentário apontado por mais de um status do contexto")
    return origem, status


def parecer_publicado_nao_afrouxa(raiz, ramo, sha, fp):
    """C8: o status `parecer-seguranca` mais novo da conta aceita na origem (`origem_do_parecer`) do head do PR aberto da `ramo`,
    conferido pelo `conferir` da base (comentário íntegro do PR, `aprovado`, `commit:` igual à origem), com o mesmo texto que
    esta leitura viu, `pedido`, `afrouxa: não` no frontmatter e nenhuma outra linha `afrouxa:`. O arquivo do head não vale. Sem
    status, ou resposta fora da forma, levanta (quem chama: rótulo). No CI não há a pasta de controle (M4.1): o registro é o
    do próprio status."""
    contexto, repo, contas = fp.CONTEXTOS["revisao-seguranca"], fp.repositorio_do_remoto(raiz), fp.contas_aceitas(raiz)
    pr = fp.pr_aberto(raiz, ramo, sha)
    origem, status = origem_do_parecer(raiz, fp, repo, contas, sha, contexto)
    d, u = fp.DESCRICAO.fullmatch(status["description"]), fp.URL_DO_COMENTARIO.fullmatch(status["target_url"])
    corpo = fp.normalizar(str(fp.gh(raiz, ["api", "--hostname", repo[0], f"repos/{repo[1]}/{repo[2]}/issues/comments/{u[5]}"])["body"]))
    f, registro = fp.frontmatter(corpo), {(origem, contexto, d[2], int(u[5]))}
    return (hashlib.sha256(corpo.encode()).hexdigest() == d[2] and f.get("afrouxa") == "não"
            and len(LINHA_AFROUXA.findall(corpo)) == 1 and bool(f.get("pedido"))
            and fp.conferir(raiz, repo, pr | {"headRefOid": origem}, f.get("pedido"), "revisao-seguranca", status, contas, registro)[0] == "aprovado")


def sem_os_dispensados(raiz, base, head, ramo, sha, viol):
    """`viol` sem a "mudança em <arquivo>" de DIA_A_DIA quando o head do PR (`sha`: o `head` ou o 2.º pai dele) não afrouxa
    (`dia_a_dia_sem_afrouxar`) e a segurança o diz (`parecer_publicado_nao_afrouxa`); senão, `viol` como veio."""
    if not ramo:
        return viol
    try:
        heads = {git(raiz, "rev-parse", "--verify", "--quiet", f"{head}{pai}^{{commit}}")[1].strip() for pai in ("", "^2")} - {""}
        ok = (sha in heads and dia_a_dia_sem_afrouxar(raiz, base_efetiva(raiz, base, head), head, sha, DIA_A_DIA)
              and parecer_publicado_nao_afrouxa(raiz, ramo, sha, forge_pareceres()))
    except Exception as e:  # qualquer uma (git, JSON, sintaxe, `gh`, tempo, status ausente): falha fechada, o rótulo segue pedido
        aviso(f"a dispensa do dia a dia não se conferiu ({type(e).__name__})")
        return viol
    if not ok:
        return viol
    resto = [v for v in viol if v not in {msg_protegido(p) for p in DIA_A_DIA}]
    print(f"catraca: {len(viol) - len(resto)} mudança(s) do dia a dia dispensada(s) pelo parecer de segurança `afrouxa: não`")
    return resto


# --- Rótulo do dono ----------------------------------------------------------------------------------------
def instante(texto):
    return datetime.fromisoformat(texto.replace("Z", "+00:00"))


def rotulo_do_dono(eventos, dono):
    """O último evento do rótulo, se for `labeled` pelo dono; senão None."""
    ultimo = None
    for e in sorted((e for e in eventos if (e.get("label") or {}).get("name") == ROTULO
                     and e.get("event") in ("labeled", "unlabeled")), key=lambda e: e["created_at"]):
        ultimo = e
    if not ultimo or ultimo["event"] != "labeled" or not dono or (ultimo.get("actor") or {}).get("login") != dono:
        return None
    return ultimo


def rotulo_liberado(eventos, dono, ultimo_push):
    """True se o último evento do rótulo é `labeled` pelo dono e posterior ao último push."""
    ultimo = rotulo_do_dono(eventos, dono)
    return bool(ultimo) and instante(ultimo["created_at"]) > instante(ultimo_push)


def titulo_mudou_depois_do_rotulo(eventos, dono):
    """True se há troca de título (`renamed`, de qualquer conta) no instante do rótulo vigente do dono ou depois dele: o título diz
    quais regras o rótulo libera (I2312-0237 e I2312-0258). Título devolvido também conta, e a hora igual não prova a ordem."""
    if eventos is None:
        return False
    rotulo = rotulo_do_dono(eventos, dono)
    if not rotulo:
        return False
    return any(e.get("event") == "renamed" and instante(e["created_at"]) >= instante(rotulo["created_at"]) for e in eventos)


def commit_do_rotulo(eventos, execucoes, numero, dono):
    """SHA do head do PR no instante em que o dono aplicou o rótulo; None se não der para saber com segurança.

    Instantes só do servidor: o head vigente é o da última execução `pull_request` deste PR criada antes do rótulo.
    Falha fechada se o mesmo head não tem execução depois do rótulo (a do próprio `labeled`; sem ela, o head do
    instante do rótulo pode não ter execução, como com `[skip ci]`) ou se a branch foi reescrita depois dele.
    """
    rotulo = rotulo_do_dono(eventos, dono)
    if not rotulo:
        return None
    t = instante(rotulo["created_at"])
    do_pr = [e for e in execucoes if e.get("event") == "pull_request" and e.get("head_sha") and e.get("created_at")
             and any(str(p.get("number")) == str(numero) for p in e.get("pull_requests") or [])]
    antes = [e for e in do_pr if instante(e["created_at"]) < t]
    if not antes:
        return None
    vigente = max(antes, key=lambda e: instante(e["created_at"]))
    sha, desde = vigente["head_sha"], instante(vigente["created_at"])
    if not any(e["head_sha"] == sha and instante(e["created_at"]) >= t for e in do_pr):
        return None
    if any(e.get("event") in REESCRITA and instante(e["created_at"]) > desde for e in eventos):
        return None
    return sha


def pareceres_do_pedido(raiz, base, rotulado, head, ramo):
    """Pareceres que podem mudar depois do rótulo: os que o PR já tocava no head rotulado e os de nome igual ao último
    segmento da branch (`melhoria/x` -> `docs/reviews/x.md`, `docs/qa/x.md`, `docs/security/x.md`; v0481 E17.1: o de segurança,
    commitado depois do rótulo, derrubava o rótulo no merge da base do passo 2b do forge-fechar). O aceite do usuário
    (`docs/security/aceites/`) nunca. Caminho com curinga fica de fora (falha fechada)."""
    def tocados(ref):
        return {a for a in alterados(raiz, base_efetiva(raiz, base, ref), ref) if a.startswith(PARECERES) and not toca_aceite(a)}
    nome = ramo.rsplit("/", 1)[-1]
    antes = tocados(rotulado)
    livres = antes | {a for a in tocados(head) if nome and Path(a).stem == nome and Path(a).parent.as_posix() + "/" in PARECERES}
    return sorted(a for a in livres if not CURINGA.search(a))


def chave_da_violacao(v):
    """Regra e o que foi violado (com o caminho), sem os números: contagens e linhas mudam com a base, a violação não."""
    return re.sub(r"\b\d+\b", "N", v.split(". Por quê:", 1)[0])


def violacoes_novas(atuais, rotuladas):
    """Violações atuais que não estavam no head rotulado (multiconjunto pela chave normalizada)."""
    sobra = Counter(map(chave_da_violacao, atuais)) - Counter(map(chave_da_violacao, rotuladas))
    return [v for v in atuais if sobra.get(chave_da_violacao(v))]


# PARECER-CONTEUDO (0.43.1, P9, decisão do dono de 08/11): o rótulo fica preso aos arquivos que o fazem ser exigido. Além dos
# PROTEGIDOS, do aceite de risco (`toca_aceite`) e da forma compilada, os arquivos de configuração que as regras leem (a contagem e
# a força dos testes vão por número).
VIGIADOS_DO_ROTULO = PROTEGIDOS + ("tests/config.json", POLITICA, "hooks/hooks.json")


def blob_e_modo(raiz, ref, caminho):
    """(modo, blob) de `caminho` em `ref`; None se ele não existe lá. Falha do git levanta `ErroDeGit` (falha fechada)."""
    cod, saida = git(raiz, "--literal-pathspecs", "ls-tree", "-z", ref, "--", caminho)
    if cod:
        raise ErroDeGit(msg_falha_git(f"`git ls-tree {ref} -- {caminho}` falhou"))
    for registro in saida.split("\0"):
        cabeca, _, nome = registro.partition("\t")
        if nome == caminho:
            modo, _, blob = cabeca.split(" ")
            return modo, blob
    return None


def deficits_dos_testes(raiz, base, head):
    """Quanto o head piora os testes sobre o merge-base (o que `regra_testes` e `regra_testes_enfraquecidos` medem), 0 se não piora:
    testes e fixtures a menos, asserções a menos, pulos e testes vazios a mais, e os `deficits_do_ci` (0.43.2)."""
    b = base_efetiva(raiz, base, head)
    (tb, fb), (th, fh) = contar_testes(raiz, b), contar_testes(raiz, head)
    (ab, pb, vb), (ah, ph, vh) = forca_dos_testes(raiz, b), forca_dos_testes(raiz, head)
    return tuple(max(d, 0) for d in (tb - th, fb - fh, ab - ah, ph - pb, vh - vb)) + deficits_do_ci(raiz, b, head)


def protegidos_como_no_rotulo(raiz, base, rotulado, head):
    """True se cada arquivo vigiado (VIGIADOS_DO_ROTULO, aceite de risco ou forma compilada) que o PR muda, no head ou no head rotulado, tem no head o
    mesmo modo e blob do head rotulado (ou já não difere da base), e os testes não pioram mais do que pioravam no head rotulado.
    Push que não muda arquivo vigiado não derruba o rótulo (P9). Falha do git levanta (falha fechada)."""
    bh, br = base_efetiva(raiz, base, head), base_efetiva(raiz, base, rotulado)
    nomes = {a for a in alterados(raiz, bh, head) + alterados(raiz, br, rotulado)
             if a.startswith(VIGIADOS_DO_ROTULO) or toca_aceite(a) or FORMA_COMPILADA.search(a)}
    for a in sorted(nomes):
        atual = blob_e_modo(raiz, head, a)
        if atual != blob_e_modo(raiz, rotulado, a) and atual != blob_e_modo(raiz, bh, a):
            return False
    return all(h <= r for h, r in zip(deficits_dos_testes(raiz, base, head), deficits_dos_testes(raiz, base, rotulado)))


def rotulo_vale_pelo_conteudo(raiz, base, head, eventos, execucoes, numero, dono, ramo="", atuais=None):
    """True se os arquivos vigiados são os do head no instante do rótulo (`protegidos_como_no_rotulo`, P9) ou o diff efetivo do head
    (merge-base com a base, fora dos pareceres do pedido) é o do head rotulado, e, nos dois casos, nenhuma violação atual é nova em
    relação às do head rotulado sobre o merge-base dele (ex.: vinda da base)."""
    sha = commit_do_rotulo(eventos, execucoes, numero, dono)
    if not sha:
        return False
    if not protegidos_como_no_rotulo(raiz, base, sha, head) and not forge_check().mesmo_diff(
            raiz, base, sha, head, pareceres_do_pedido(raiz, base, sha, head, ramo)):
        return False
    atuais = violacoes_das_regras(raiz, base, head) if atuais is None else atuais
    return not violacoes_novas(atuais, violacoes_das_regras(raiz, base, sha))


PRAZO_TOTAL_DA_API = 240  # segundos para todas as chamadas à API: no máximo metade do `timeout-minutes: 10` do job (medido: p95 do job 20 s)
PRAZO_POR_CHAMADA = 30  # segundos por operação de rede, limitado pelo que resta do prazo total


class PrazoDaApiEsgotado(OSError):
    """O prazo total da API acabou. É `OSError` para que as capturas que já existem a tratem como "sem rótulo"."""


def relogio():
    return time.monotonic()


class PrazoDaApi:
    """Prazo total das chamadas à API, contado num relógio monotônico desde a primeira chamada."""

    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self.inicio, self.avisou = None, False

    def por_chamada(self):
        """Prazo da próxima chamada: o menor entre PRAZO_POR_CHAMADA e o que resta; levanta `PrazoDaApiEsgotado` se acabou."""
        if self.inicio is None:
            self.inicio = relogio()
        restante = PRAZO_TOTAL_DA_API - (relogio() - self.inicio)
        if restante <= 0:
            if not self.avisou:
                self.avisou = True
                aviso("prazo da API esgotado")
            raise PrazoDaApiEsgotado("prazo total da API esgotado")
        return min(PRAZO_POR_CHAMADA, restante)


PRAZO = PrazoDaApi()


def requisicao(caminho, token):
    prazo = PRAZO.por_chamada()
    req = urllib.request.Request(f"https://api.github.com{caminho}",
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=prazo) as r:
        return json.load(r)


def api_objeto(caminho, token):
    """GET de um recurso único (ex.: o PR)."""
    return requisicao(caminho, token)


ERROS_DA_API = (OSError, ValueError, KeyError, TypeError, http.client.HTTPException)  # HTTPException inclui `IncompleteRead` (resposta cortada)


def api(caminho, token, chave=None):
    """GET paginado; `chave` extrai a lista de uma resposta em objeto (ex.: `workflow_runs`). None se a lista passa de
    TETO_PAGINAS páginas ou não é lista (`api_com_teto`): lista incompleta não decide nada."""
    return api_com_teto(caminho, token, chave)


def eventos_do_github():
    """(eventos, ultimo_push) via API; (None, None) sem token, repositório, número do PR ou HEAD_SHA.

    O "último push" é o instante do servidor em que o head atual apareceu: o `created_at` mais antigo das execuções
    do Actions com `head_sha` igual ao do PR. A data do commit nunca vale (vem do cliente e pode ser forjada).
    Sem execução registrada, `ultimo_push` é None e o rótulo não vale.
    """
    token, repo, numero, head = (os.environ.get(k) for k in ("GITHUB_TOKEN", "GITHUB_REPOSITORY", "PR_NUMBER", "HEAD_SHA"))
    if not (token and repo and numero and head):
        return None, None
    try:
        eventos = api(f"/repos/{repo}/issues/{numero}/events", token)
        execucoes = api(f"/repos/{repo}/actions/runs?head_sha={head}", token, "workflow_runs")
    except ERROS_DA_API as e:
        aviso(f"a API do GitHub não respondeu por inteiro ({type(e).__name__})")
        return None, None
    if eventos is None or execucoes is None:
        aviso(f"a resposta da API é incompleta ou passa de {TETO_PAGINAS} páginas")
        return None, None
    datas = [e["created_at"] for e in execucoes if e.get("head_sha", head) == head and e.get("created_at")]
    return eventos, (min(datas, key=instante) if datas else None)


def ramo_do_pr():
    """Branch do PR (`head.ref`) via API; "" sem token, repositório ou número, ou se a API falhar (só os pareceres que
    o PR já tocava ficam fora da comparação: mais estrito)."""
    token, repo, numero = (os.environ.get(k) for k in ("GITHUB_TOKEN", "GITHUB_REPOSITORY", "PR_NUMBER"))
    if not (token and repo and numero):
        return ""
    try:
        ramo = api_objeto(f"/repos/{repo}/pulls/{numero}", token)["head"]["ref"]
    except ERROS_DA_API as e:
        aviso(f"a API do GitHub não respondeu por inteiro ({type(e).__name__})")
        return ""
    return ramo if isinstance(ramo, str) else ""


def execucoes_do_pr():
    """Execuções `pull_request` da branch do PR via API; None sem token, repositório, número ou branch, ou se a API falhar."""
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    ramo = ramo_do_pr()
    if not ramo:
        return None
    try:
        execucoes = api(f"/repos/{repo}/actions/runs?event=pull_request&branch={urllib.parse.quote(ramo, safe='')}", token, "workflow_runs")
    except ERROS_DA_API as e:
        aviso(f"a API do GitHub não respondeu por inteiro ({type(e).__name__})")
        return None
    if execucoes is None:
        aviso(f"a resposta da API é incompleta ou passa de {TETO_PAGINAS} páginas")
    return execucoes


# --- Rótulo já posto num PR mesclado (S-16) ----------------------------------------------------------------
LIMITE_CANDIDATOS = 20  # PRs consultados por execução: tempo dentro do timeout de 10 min da catraca
LIMITE_DA_LEVA = 100  # PRs citados lidos na lista dos rotulados e na da main (a 0.48.6 citou 22); acima, incompleta
TETO_PAGINAS = 3  # páginas de 100 por consulta; além disso, falha fechada
MODOS_COMUNS = ("100644", "100755")  # arquivo comum; link simbólico (120000) e submódulo (160000) nunca contam como o mesmo conteúdo
NUMERO_DE_PR = re.compile(r"#(\d+)\b")


def api_com_teto(caminho, token, chave=None, teto=TETO_PAGINAS):
    """GET paginado como `api`, mas None se a resposta passa de `teto` páginas (lista incompleta não decide nada)."""
    itens = []
    for pagina in range(1, teto + 1):
        lote = requisicao(f"{caminho}{'&' if '?' in caminho else '?'}per_page=100&page={pagina}", token)
        lote = lote[chave] if chave else lote
        if not isinstance(lote, list):
            return None
        itens += lote
        if len(lote) < 100:
            return itens
    return None


class FonteGithub:
    """PR atual e PRs mesclados pela API do GitHub com o $GITHUB_TOKEN de leitura; cada falha vira None (falha fechada)."""

    def __init__(self, token, repo, numero):
        self.token, self.repo, self.numero = token, repo, numero

    def _ou_none(self, f):
        try:
            return f()
        except ERROS_DA_API:
            return None

    def pr_atual(self):
        return self.pull(self.numero)

    def pull(self, n):
        return self._ou_none(lambda: api_objeto(f"/repos/{self.repo}/pulls/{n}", self.token))

    def eventos(self, n):
        return self._ou_none(lambda: api_com_teto(f"/repos/{self.repo}/issues/{n}/events", self.token))

    def rotulados(self, desde):
        """Números dos PRs fechados com o rótulo e atualizados desde `desde`; None se a API falha ou passa de TETO_PAGINAS páginas."""
        caminho = f"/repos/{self.repo}/issues?state=closed&labels={urllib.parse.quote(ROTULO)}&since={urllib.parse.quote(desde)}"
        return self._ou_none(lambda: [str(i["number"]) for i in api_com_teto(caminho, self.token) if "pull_request" in i])

    def eh_issue(self, n):
        """True se `n` é issue, não PR (o `#n` de um assunto que a API de PRs não acha); None se a API falha."""
        return self._ou_none(lambda: "pull_request" not in api_objeto(f"/repos/{self.repo}/issues/{n}", self.token))

    def execucoes(self, n, pull):
        """Execuções `pull_request` da branch do PR criadas entre a abertura e o merge (filtro do servidor; reconferido)."""
        janela = urllib.parse.quote(f"{pull['created_at']}..{pull['merged_at']}", safe="")
        ramo = urllib.parse.quote(pull["head"]["ref"], safe="")
        return self._ou_none(lambda: api_com_teto(f"/repos/{self.repo}/actions/runs?event=pull_request&branch={ramo}&created={janela}",
                                                  self.token, "workflow_runs"))


class FonteJson:
    """O mesmo que `FonteGithub`, lido de um JSON (testes, `--mesclados`): {"repo", "pr", "pulls": {n}, "eventos": {n}, "execucoes": {n},
    "rotulados", "issues"}."""

    def __init__(self, dados):
        self.dados = dados if isinstance(dados, dict) else {}
        self.repo = self.dados.get("repo")

    def _de(self, chave, n):
        return (self.dados.get(chave) or {}).get(str(n))

    def pr_atual(self):
        return self.dados.get("pr")

    def pull(self, n):
        return self._de("pulls", n)

    def eventos(self, n):
        return self._de("eventos", n)

    def execucoes(self, n, pull):
        return self._de("execucoes", n)

    def rotulados(self, desde):
        """A lista `rotulados` do JSON ou, sem ela, os `pulls` com o rótulo."""
        if "rotulados" in self.dados:
            return self.dados["rotulados"]
        return [n for n, p in (self.dados.get("pulls") or {}).items() if any((r or {}).get("name") == ROTULO for r in p.get("labels") or [])]

    def eh_issue(self, n):
        return str(n) in (self.dados.get("issues") or [])


def fonte_do_github():
    """`FonteGithub` do PR atual; None sem token, repositório ou número do PR (falha fechada)."""
    token, repo, numero = (os.environ.get(k) for k in ("GITHUB_TOKEN", "GITHUB_REPOSITORY", "PR_NUMBER"))
    return FonteGithub(token, repo, numero) if token and repo and numero else None


def _repo_de(lado):
    return ((lado or {}).get("repo") or {}).get("full_name")


def eh_promocao(pr, repo, raiz="."):
    """PR de promoção (`promocao_aceita`) com as duas pontas no próprio repositório (branch `develop` de um fork não conta)."""
    if not isinstance(pr, dict) or not repo:
        return False
    head, base = pr.get("head") or {}, pr.get("base") or {}
    return _repo_de(head) == repo and _repo_de(base) == repo and promocao_aceita(raiz, head.get("ref"), base.get("ref"), head.get("sha"))


def entrada_da_arvore(raiz, ref, caminho):
    """(modo, objeto) do arquivo comum em `ref`; None se ausente, pasta, link simbólico, submódulo ou erro do git."""
    cod, saida = git(raiz, "--literal-pathspecs", "ls-tree", "-z", "--full-tree", ref, "--", caminho)
    entradas = [e for e in saida.split("\0") if e] if not cod else []
    if len(entradas) != 1:
        return None
    meta, _, nome = entradas[0].partition("\t")
    modo, tipo, objeto = (meta.split(" ") + ["", "", ""])[:3]
    return (modo, objeto) if nome == caminho and tipo == "blob" and modo in MODOS_COMUNS else None


def mesmo_arquivo(raiz, a, b, caminho):
    """True se o caminho tem o mesmo blob e o mesmo modo (arquivo comum) nos dois commits."""
    x = entrada_da_arvore(raiz, a, caminho)
    return x is not None and x == entrada_da_arvore(raiz, b, caminho)


def candidatos_mesclados(raiz, base, head, arquivos):
    """(commits de base..head, números de PR candidatos): os citados (`#n`) no assunto dos commits do intervalo que tocam um
    dos arquivos, do mais novo ao mais antigo, até LIMITE_CANDIDATOS. O assunto só sugere: a API confirma o merge."""
    cod, saida = git(raiz, "-c", "core.quotePath=false", "log", "--no-renames", "--diff-merges=first-parent", "--name-only",
                     "--format=%x1e%H%x1f%s", f"{base}..{head}")
    if cod:
        return set(), []
    intervalo, numeros = set(), []
    for bloco in saida.split("\x1e")[1:]:
        cabeca, _, nomes = bloco.partition("\n")
        sha, _, assunto = cabeca.partition("\x1f")
        intervalo.add(sha)
        if set(nomes.splitlines()) & arquivos:
            numeros += [n for n in NUMERO_DE_PR.findall(assunto) if n not in numeros]
    return intervalo, numeros[:LIMITE_CANDIDATOS]


# --- PRs rotulados da leva (ACELERA-P3 (c)): só informa; nunca muda o rc nem a liberação ---------------------
LINHA_DE_DECISAO = "Rótulo: DECISÃO DO DONO"
CORTE_DA_DECISAO = 200  # caracteres mostrados da linha de decisão
MOSTRADOS_SEM_NUMERO = 10  # sha7 listados dos commits de primeiro pai sem `#n`
CATEGORIAS_FORA = ("Cc", "Cf", "Co", "Cs")  # controle (\n, \r), formato (U+200B, U+202A a U+202E), uso privado, substituto


def neutralizar(texto):
    """Texto do autor para o resumo (em código inline) e o stdout (C-3): NFKC, sem CATEGORIAS_FORA, `|`, crase nem `::`, cortado."""
    texto = "".join(c for c in unicodedata.normalize("NFKC", texto) if unicodedata.category(c) not in CATEGORIAS_FORA)
    return re.sub(r":{2,}", ":", re.sub(r"[|`]", "", texto))[:CORTE_DA_DECISAO]


def fim_do_comentario(texto, a, vazia, coluna_0, estrito):
    """Onde acaba o comentário HTML aberto em `a`, ou None na dúvida. Na coluna 0 ele vai até o fecho, ou até o fim do corpo; no meio
    da linha não passa da linha em branco (`vazia`) e, no `estrito`, só vale o de uma linha e sem marcação dentro."""
    if estrito and not coluna_0:
        m = re.compile(r"<!--(?!-?>)(?:[^<`\n-]|-(?!-))*-->").match(texto, a)
        return m.end() if m else None
    limite = len(texto) if coluna_0 else vazia
    p = texto.find("-->", a + 2, limite)
    outro = texto.find("--!>", a + 2, limite if p < 0 else p)  # só até o primeiro fecho: a busca não relê o parágrafo
    if p < 0 and outro < 0:
        return len(texto) if coluna_0 else None
    if estrito and (outro >= 0 or p < a + 4):  # `<!-->` e `--!>`: cada leitor de HTML fecha num ponto
        return None
    return outro + 4 if outro >= 0 else p + 3


def fim_da_cerca(texto, m):
    """Onde acaba o bloco de código que a cerca `m` abre, ou None na dúvida: a recuada só vale fechada no mesmo recuo, com todo o
    conteúdo recuado (dentro ou fora de uma lista, a página mostra o mesmo)."""
    recuo, cerca = m["recuo"], m["cerca"]
    if not recuo:
        fim = re.compile(rf"^ {{0,3}}{cerca[0]}{{{len(cerca)},}}[ \t]*$|\Z", re.M).search(texto, m.end())  # sem fecho, até o fim
        return fim.end()
    if set(recuo) != {" "}:
        return None
    linha = rf"(?![ \t]*{cerca}){recuo}.*\n|(?!{recuo})[ \t]*\n"
    fim = re.compile(rf".*\n(?:{linha})*{recuo}{cerca}[ \t]*$", re.M).match(texto, m.end())
    return fim.end() if fim else None


def fim_da_etiqueta(texto, a, em_bloco, estrito):
    """(fim, o que fica no texto) da etiqueta HTML aberta em `a`; fim None na dúvida. No `estrito`, a etiqueta de uma linha fica como
    está escrita, e é dúvida a que tira do conteúdo a forma de lista ou o esconde (`<style>`), a de várias linhas e a malformada no
    bloco HTML (`em_bloco`). Sem ele, a etiqueta sai, e a que muda de linha na página vira quebra."""
    e = re.compile(r"</?[A-Za-z][\w-]*(?:\s+[A-Za-z_:][\w.:-]*(?:\s*=\s*(?:[^\s\"'=<>`]+|'[^']*'|\"[^\"]*\"))?)*\s*/?>"
                   r"|<[A-Za-z][\w+.-]*[:@][^\s<>]*>").match(texto, a)
    if estrito:
        engole = re.compile(r"<(?:style|script|textarea|title|iframe|noscript|noembed|noframes|xmp|plaintext|template|pre|select|datalist"
                            r"|object|audio|video|canvas|svg|math|rp)\b", re.I).match(texto, a)
        duvida = engole or texto[a + 1] in "!?" or ("\n" in e[0] if e else em_bloco)
        fim = e.end() if e else a + 1
        return (None if duvida else fim), texto[a:fim]
    muda = re.compile(r"</?(?:br|p|div|li|ul|ol|h[1-6]|hr|tr|td|th|table|details|summary|blockquote)\b", re.I).match(texto, a)
    return e.end() if e else None, "\n" if muda else ""


def corpo_na_tela(corpo, estrito=True):
    """O corpo do PR como ele aparece na página, para toda conferência de texto da catraca (I-232, I2312-0535 e I2312-0542): sem os
    comentários HTML, e com o código (inline e em bloco) valendo como texto. O que esconde o resto de um jeito que daqui não se prova
    é dúvida. `estrito` (a linha que libera: item da lista, seção, decisão): na dúvida, o corpo acaba ali. Sem ele (a linha que
    barra: `Rótulo: sem afrouxamento`): na dúvida, o texto fica, e a etiqueta HTML sai. Uma passada só, sem voltar no texto."""
    texto = re.sub(r"\r\n?", "\n", corpo if isinstance(corpo, str) else "")
    # As expressões ficam nas funções, e não no módulo: o hook `parecer` carrega a catraca e o corpus conta os passos da carga.
    margem = r"^(?:[ \t>*+-]|\d{1,9}[.)])*"
    abre = re.compile(rf"(?P<margem>{margem})?(?P<menor><)(?=[A-Za-z/!?])|(?P<recuo>{margem})(?P<cerca>`{{3,}}(?=[^`\n]*$)|~{{3,}})"
                      r"|`+|\\[^\w\s]", re.M)
    codigo, branco = re.compile(r"(`+)(?!`)[^\n]+?(?<!`)\1(?!`)"), re.compile(r"\n[ \t]*(?=\n)")
    partes, visto, i = [], 0, 0  # `visto`: até onde o texto já foi para `partes`
    bloco = solta = aberto = vazia = -1  # até onde vão o bloco HTML, a crase sem par e o `<!--` sem fecho; a próxima linha em branco
    while m := abre.search(texto, i):
        inicio_da_linha, a, i, fica = m["margem"] is not None, m.start(), m.end(), None
        if vazia < a:
            vazia = v.start() if (v := branco.search(texto, a)) else len(texto)
        if m["menor"]:
            a = m.start("menor")
            coluna_0 = a >= bloco and texto[a - 1:a] in ("", "\n")
            if texto.startswith("<!--", a):
                fim = fim_do_comentario(texto, a, vazia, coluna_0, estrito) if coluna_0 or a >= aberto else None
                fica = ""
                if fim is None:  # sem fecho no parágrafo: os outros `<!--` do meio dele também não têm
                    aberto = vazia
                elif coluna_0:  # o resto da linha do fecho ainda é HTML
                    bloco = len(texto) if (p := texto.find("\n", fim)) < 0 else p
            else:
                fim, fica = fim_da_etiqueta(texto, a, inicio_da_linha or a < bloco, estrito)
                bloco = max(bloco, vazia) if inicio_da_linha else bloco
        elif m["cerca"]:
            fim = fim_da_cerca(texto, m) if a >= bloco else None
        elif m[0][0] == "`":
            c = codigo.match(texto, a) if a >= max(bloco, solta) else None
            fim = c.end() if c else i
            solta = solta if c else max(solta, vazia)  # a crase sem par casa com outra linha do parágrafo: ali, `código` é dúvida
        else:
            fim = a + 1 if a < bloco else i  # no bloco HTML a barra não escapa
        if fim is None and estrito:
            return "".join(partes) + texto[visto:a]
        i = fim if fim else i
        if fim and fica is not None:
            partes += [texto[visto:a], fica]
            visto = fim
    return "".join(partes) + texto[visto:]


def decisao_declarada(corpo):
    """A primeira linha do corpo do PR, como ele aparece na página, que começa por LINHA_DE_DECISAO, neutralizada; None sem ela."""
    linhas = corpo_na_tela(corpo).splitlines()
    return next((neutralizar(l.strip()) for l in linhas if l.strip().startswith(LINHA_DE_DECISAO)), None)


def da_leva(pull, intervalo, ramo, repo):
    """C-6, como `sha_rotulado_do_mesclado`: mesclado em base..head, para o ramo promovido, base e head no próprio repositório."""
    return (bool(pull.get("merged_at")) and pull.get("merge_commit_sha") in intervalo and (pull.get("base") or {}).get("ref") == ramo
            and _repo_de(pull.get("base")) == repo and _repo_de(pull.get("head")) == repo)


def linha_do_rotulado(n, do_pr, eventos_do_pr, dono):
    """A linha do PR `n` da leva, nenhuma sem o rótulo; de outro ator, de app ou retirado: `rótulo não é do dono` (C-4, C-6)."""
    if not isinstance(eventos_do_pr, list):
        return [f"rotulados: incompleta (a API não devolveu os eventos do #{n})"]
    if not any((e.get("label") or {}).get("name") == ROTULO for e in eventos_do_pr):
        return []
    do_dono = rotulo_do_dono(eventos_do_pr, dono)
    if not do_dono or do_dono.get("performed_via_github_app"):
        return [f"rotulados: #{n} · rótulo não é do dono"]
    decisao = decisao_declarada(do_pr.get("body"))
    return [f"rotulados: #{n} · rótulo do dono · " + (f"decisão declarada no corpo: `{decisao}`" if decisao else "sem linha de decisão no corpo")]


def rotulados_da_leva(raiz, base, head, fonte, dono):
    """Linhas `rotulados: ...` dos PRs da leva com o rótulo `afrouxa-regra` (C-4 a C-6). Candidatos: os `#n` dos assuntos de todos
    os commits de primeiro pai de base..ponta (`ponta_promovida`), sem filtro por arquivo (T-3), do mais novo ao mais antigo, até
    LIMITE_DA_LEVA. A lista que não pôde ser completa diz `incompleta (<motivo>)`: nunca some calada (C-5)."""
    linhas = ["rotulados: a catraca confere só o rótulo do dono; a decisão é a que o autor declarou no corpo do PR"]
    cod, saida = git(raiz, "log", "--first-parent", "--format=%H%x1f%s", f"{base}..{ponta_promovida(raiz, base, head)}")
    pr = getattr(fonte, "pr_atual", lambda: None)()  # sem fonte (None), sem PR atual
    if cod:
        return linhas + ["rotulados: incompleta (git)"]
    if not isinstance(pr, dict) or not dono:
        return linhas + ["rotulados: incompleta (sem o PR atual ou o dono)"]
    commits = [linha.partition("\x1f")[::2] for linha in saida.splitlines()]
    numeros = list(dict.fromkeys(n for _, assunto in commits for n in NUMERO_DE_PR.findall(assunto)))
    sem_numero = [sha[:7] for sha, assunto in commits if not NUMERO_DE_PR.search(assunto)]
    linhas.append(f"rotulados: commits de primeiro pai sem #n em base..head: {len(sem_numero)} {' '.join(sem_numero[:MOSTRADOS_SEM_NUMERO])}".rstrip())
    if len(numeros) > LIMITE_DA_LEVA:
        linhas.append(f"rotulados: incompleta (limite): {len(numeros)} PRs citados, consultados os {LIMITE_DA_LEVA} mais novos")
    intervalo, ramo = {sha for sha, _ in commits}, (pr.get("head") or {}).get("ref")
    for n in numeros[:LIMITE_DA_LEVA]:
        do_pr = fonte.pull(n)
        if not isinstance(do_pr, dict):
            linhas.append(f"rotulados: incompleta (a API não devolveu o #{n})")
        elif da_leva(do_pr, intervalo, ramo, fonte.repo):
            linhas += linha_do_rotulado(n, do_pr, fonte.eventos(n), dono)
    return linhas


# --- Lista da main (FORGE-ROTULO-PELO-TIME R3, ADR 0018): muda o rc, falha fechada ----------------------------------------
ITEM_DA_LISTA = re.compile(r"^- #(\d+) · motivo: \S.* · pedido: \S+[ \t\r]*$", re.M)  # a linha de `item_da_lista` (bin/forge-fechar)


def da_versao(pull, intervalo, repo):
    """Item da versão: mesclado na develop do próprio repositório, com o merge commit em base..head."""
    return (bool(pull.get("merged_at")) and (pull.get("base") or {}).get("ref") == "develop" and pull.get("merge_commit_sha") in intervalo
            and repo == _repo_de(pull.get("base")))


def rotulado_no_merge(pull, eventos):
    """O rótulo no PR no instante do merge (o último `labeled`/`unlabeled` até `merged_at`) ou agora; None sem os eventos."""
    if not isinstance(eventos, list):
        return None
    ate_o_merge = sorted((e for e in eventos if (e.get("label") or {}).get("name") == ROTULO and e.get("event") in ("labeled", "unlabeled")
                          and instante(e["created_at"]) <= instante(pull["merged_at"])), key=lambda e: instante(e["created_at"]))
    return ((bool(ate_o_merge) and ate_o_merge[-1]["event"] == "labeled")
            or any((r or {}).get("name") == ROTULO for r in pull.get("labels") or []))


def falta_na_lista(texto):
    return msg("R-CONTRIB", f"lista da main: {texto}", "o PR da main lista toda regra afrouxada da versão, com o motivo e o pedido de origem",
               "refaça a lista no corpo (`bin/forge-fechar --corte`) ou escreva a linha `- #<n> · motivo: <motivo> · pedido: <pedido>`",
               "docs/adr/0018-autorizacao-do-dono-gravada.md, Emenda ROTULO-PELO-TIME")


def faltas_da_lista_da_main(raiz, base, head, pr, fonte):
    """Violações do PR para a main cujo corpo, como a página o mostra, não traz numa linha ITEM_DA_LISTA cada PR `da_versao` que
    `rotulado_no_merge`. Candidatos: os `#n` dos assuntos de base..head (todos os commits) e os PRs com o rótulo que a API devolve
    (o assunto sem `#n` não esconde o item). A leitura que falha (git, API, mais de LIMITE_DA_LEVA candidatos) é violação."""
    cod, saida = git(raiz, "log", "--format=%H%x1f%ct%x1f%s", f"{base}..{head}")
    if cod or not isinstance(pr, dict) or not fonte.repo:
        return [falta_na_lista("incompleta (não li o git, o PR atual ou o repositório)")]
    commits = [linha.split("\x1f", 2) for linha in saida.splitlines()]
    if not commits:
        return []
    desde = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(min(int(c[1]) for c in commits)))
    rotulados = fonte.rotulados(desde)  # o merge commit é posterior ao commit mais antigo da versão: o PR foi atualizado depois
    if not isinstance(rotulados, list):
        return [falta_na_lista(f"incompleta (a API não devolveu os PRs com o rótulo `{ROTULO}`)")]
    candidatos = list(dict.fromkeys([n for *_, assunto in commits for n in NUMERO_DE_PR.findall(assunto)] + [str(n) for n in rotulados]))
    if len(candidatos) > LIMITE_DA_LEVA:
        return [falta_na_lista(f"incompleta (limite): {len(candidatos)} PRs candidatos em base..head, acima de {LIMITE_DA_LEVA}")]
    intervalo, listados = {c[0] for c in commits}, set(ITEM_DA_LISTA.findall(corpo_na_tela(pr.get("body"))))
    faltas = []
    for n in candidatos:
        do_pr = fonte.pull(n)
        if not isinstance(do_pr, dict) and fonte.eh_issue(n) is True:
            print(f"lista da main: #{n} é issue, não PR; fica fora da lista")
        elif not isinstance(do_pr, dict):
            faltas.append(falta_na_lista(f"incompleta (a API não devolveu o #{n}; rode de novo ou confira se o número é de PR)"))
        elif da_versao(do_pr, intervalo, fonte.repo) and n not in listados:
            no_merge = rotulado_no_merge(do_pr, fonte.eventos(n))
            if no_merge is None:
                faltas.append(falta_na_lista(f"incompleta (a API não devolveu os eventos do #{n})"))
            elif no_merge:
                faltas.append(falta_na_lista(f"#{n} tem o rótulo `{ROTULO}` e falta na lista do corpo"))
    return faltas


def conferir_lista_da_main(a, rc):
    """No PR para a main (a base do PR da fonte ou, com a API sem resposta, o GITHUB_BASE_REF do Actions), as faltas da lista viram
    rc 1. Sem a fonte (sem token: local e testes), sem base e nada a conferir; a exceção na conferência é falta (falha fechada)."""
    fonte = pr = None
    try:
        fonte = fonte_json(a) if a.mesclados else fonte_do_github() if not a.eventos else None
        pr = fonte.pr_atual() if fonte is not None else None
        base_ref = pr["base"]["ref"]
    except Exception:  # sem o PR atual ou a base dele (a lista dos rotulados já o diz): a do Actions, só com a fonte da API
        base_ref = os.environ.get("GITHUB_BASE_REF") if isinstance(fonte, FonteGithub) else None
    if base_ref != "main":
        return rc
    try:
        faltas = faltas_da_lista_da_main(Path(a.raiz).resolve(), a.base, a.head, pr, fonte)
    except Exception as e:  # qualquer uma: a lista da main não fica sem conferir
        faltas = [falta_na_lista(f"incompleta ({type(e).__name__})")]
    if not faltas:
        return rc
    for f in faltas:
        print(f)
    resumo("lista da main", faltas)
    return 1


REF_BUSCADA = "refs/catraca/pull/{}"  # namespace só da catraca: o fetch nunca escreve em branch, remoto ou tag (M1)
SHA_COMPLETO = re.compile(r"[0-9a-f]{40}")


def aviso(texto):
    print(f"catraca: {texto}; vale como sem rótulo.")


def buscar_cabeca_do_pr(raiz, n):
    """Traz `refs/pull/<n>/head` do `origin` para `refs/catraca/pull/<n>` (só objetos, sem checkout, sem FETCH_HEAD, sem tags).
    True se o git terminou bem; `TimeoutExpired` sobe para quem chama (falha fechada em `liberado_por_pr_mesclado_ou_none`)."""
    n = int(n)
    cod, _ = git(raiz, "-c", "maintenance.auto=false", "-c", "gc.auto=0", "fetch", "--no-tags", "--no-recurse-submodules", "--no-write-fetch-head", "origin",
                 f"refs/pull/{n}/head:{REF_BUSCADA.format(n)}")
    if cod:
        aviso(f"não consegui buscar refs/pull/{n}/head")
    return not cod


def tem_commit(raiz, sha):
    return not git(raiz, "cat-file", "-e", f"{sha}^{{commit}}")[0]


def ponta_promovida(raiz, base, head):
    """A ponta da branch promovida. No CI o head é o merge de teste do PR (`refs/pull/<n>/merge`), cujo primeiro pai é a base:
    a cadeia de primeiro pai dele seria só ele mesmo, e a branch promovida é o segundo pai. Fora disso, o próprio head."""
    cod, linha = git(raiz, "rev-list", "--parents", "-n", "1", head)
    pais = linha.split()[1:] if not cod else []
    cod_b, b = git(raiz, "rev-parse", "--verify", "-q", f"{base}^{{commit}}")
    return pais[1] if len(pais) == 2 and not cod_b and pais[0] == b.strip() else head


def sem(motivos, texto, valor=None):
    """Anota em `motivos` (se houver) por que a conferência do PR mesclado não liberou e devolve `valor`."""
    if motivos is not None:
        motivos.append(texto)
    return valor


def prova_do_squash(raiz, pull, n, s, m, base, head, motivos=None):
    """Substituto da ancestralidade quando o merge M é squash (S nunca é ancestral dele): M tem um pai só e está na cadeia de
    primeiro pai de base..ponta da branch promovida (`ponta_promovida`); S, o head rotulado, é ancestral do `head.sha` da API,
    que é o que `refs/pull/<n>/head` traz."""
    cod, pais = git(raiz, "rev-list", "--parents", "-n", "1", m)
    ponta = ponta_promovida(raiz, base, head)
    if cod or len(pais.split()) != 2 or m not in git(raiz, "rev-list", "--first-parent", f"{base}..{ponta}")[1].split():
        return sem(motivos, f"o merge {m[:12]} não é squash na cadeia de primeiro pai de {base}..{ponta[:12]}", False)
    final = (pull.get("head") or {}).get("sha")
    if not isinstance(final, str) or not SHA_COMPLETO.fullmatch(final):
        return sem(motivos, "a API não deu o `head.sha` do PR", False)
    if not (tem_commit(raiz, s) and tem_commit(raiz, final)):
        if not buscar_cabeca_do_pr(raiz, n):
            return sem(motivos, f"não consegui buscar refs/pull/{n}/head", False)
        cod, trazido = git(raiz, "rev-parse", "--verify", "-q", f"{REF_BUSCADA.format(int(n))}^{{commit}}")
        if cod or trazido.strip() != final or not tem_commit(raiz, s):
            return sem(motivos, f"refs/pull/{n}/head não é o head da API ou não traz o head rotulado {s[:12]}", False)
    if git(raiz, "merge-base", "--is-ancestor", s, final)[0]:
        return sem(motivos, f"o head rotulado {s[:12]} não é ancestral do head final do PR", False)
    return True


def falha_da_api(motivos, falhas, texto, consulta):
    """A API que não respondeu não é "sem rótulo": a consulta vai para `falhas` (vermelho, não espera; E14.752) e o texto para `motivos`."""
    sem(falhas, consulta)
    return sem(motivos, texto)


def sha_rotulado_do_mesclado(raiz, fonte, n, ramo, dono, intervalo, base=None, head=None, motivos=None, falhas=None):
    """(S, M, squash) do PR `n`: mesclado no `ramo` do próprio repositório (base e head), com `merge_commit_sha` M em base..head,
    último evento do rótulo `labeled` pelo dono (sem app) e S, o head no instante do rótulo (`commit_do_rotulo`), presente
    no git local e ancestral de M. Sem isso, e só se M for squash (`prova_do_squash`), S pode vir de `refs/pull/<n>/head`.
    Qualquer dúvida devolve None (sem rótulo); o motivo vai para `motivos`."""
    try:
        pull = fonte.pull(n)
        if not isinstance(pull, dict):
            return falha_da_api(motivos, falhas, "a API não devolveu o PR", f"o PR candidato #{n}")
        if not pull.get("merged_at") or pull.get("merge_commit_sha") not in intervalo:
            return sem(motivos, "não foi mesclado ou o merge não está em base..head")
        if (pull.get("base") or {}).get("ref") != ramo or _repo_de(pull.get("base")) != fonte.repo or _repo_de(pull.get("head")) != fonte.repo:
            return sem(motivos, f"não é PR do próprio repositório para a `{ramo}`")
        eventos = fonte.eventos(n)
        if not isinstance(eventos, list):
            return falha_da_api(motivos, falhas, "a API não devolveu os eventos do PR", f"os eventos do #{n}")
        ultimo = rotulo_do_dono(eventos, dono)
        if not ultimo or ultimo.get("performed_via_github_app"):
            return sem(motivos, f"o último evento do rótulo `{ROTULO}` não é `labeled` pelo dono")
        execucoes = fonte.execucoes(n, pull)
        if not isinstance(execucoes, list):
            return falha_da_api(motivos, falhas, "a API não devolveu as execuções do Actions do PR", f"as execuções do #{n}")
        inicio, fim, ramo_pr = instante(pull["created_at"]), instante(pull["merged_at"]), pull["head"]["ref"]
        # O `pull_requests` das execuções de PR fechado vem vazio: valem as da branch dele, do próprio repositório, na vida do PR.
        do_pr = [{**e, "pull_requests": [{"number": n}]} for e in execucoes
                 if e.get("event") == "pull_request" and e.get("head_branch") == ramo_pr and e.get("created_at")
                 and ((e.get("head_repository") or {}).get("full_name")) == fonte.repo and inicio <= instante(e["created_at"]) <= fim]
        # Apagar ou restaurar a branch depois do merge não muda o que foi mesclado; antes dele, reescrita segue falhando fechado.
        antes_do_merge = [e for e in eventos if not (e.get("event") in REESCRITA and instante(e["created_at"]) > fim)]
        s, m = commit_do_rotulo(antes_do_merge, do_pr, n, dono), pull["merge_commit_sha"]
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        return sem(motivos, f"resposta da API fora do formato ({type(e).__name__})")
    if not s:
        return sem(motivos, "sem o head do instante do rótulo (execução do Actions antes e depois dele, sem reescrita da branch)")
    if tem_commit(raiz, s) and not git(raiz, "merge-base", "--is-ancestor", s, m)[0]:
        return s, m, False
    if base is None or head is None:
        return sem(motivos, f"o head rotulado {s[:12]} não é ancestral do merge {m[:12]}")
    if not prova_do_squash(raiz, pull, n, s, m, base, head, motivos):
        return None
    return s, m, True


def liberado_por_pr_mesclado(raiz, base, head, viol, fonte, dono, motivos=None, falhas=None):
    """Números dos PRs mesclados que cobrem todas as violações, ou None. Só em promoção e só violações "mudança em <arquivo>":
    cada uma fica coberta se o arquivo tem em `head` o mesmo blob e modo que no head rotulado S de um PR candidato e a mesma
    violação existia em S sobre o merge-base dele com o primeiro pai do merge (o rótulo cobriu aquele arquivo). Sem
    transitividade: o PR candidato precisa do próprio rótulo do dono. Na promoção, o motivo de não liberar vai para `motivos`
    e a consulta da API que não respondeu, para `falhas` (E14.752)."""
    if fonte is None or not dono:
        return None
    arquivos = [arquivo_da_violacao(v) for v in viol]
    if not arquivos:
        return None
    pr = fonte.pr_atual()
    if not eh_promocao(pr, fonte.repo, raiz):  # sem o PR não se sabe se é promoção: a falha da API já tem o seu aviso
        return None
    if None in arquivos:
        return sem(motivos, "há violação que não é \"mudança em <arquivo>\" (só essa o PR mesclado cobre)")
    intervalo, numeros = candidatos_mesclados(raiz, base, head, set(arquivos))
    pendentes, usados = set(arquivos), []
    if not numeros:
        sem(motivos, "nenhum commit de base..head que toca esses arquivos cita um PR (#n)")
    for n in numeros:
        do_pr = []
        sm = sha_rotulado_do_mesclado(raiz, fonte, n, pr["head"]["ref"], dono, intervalo, base, head, do_pr, falhas)
        if not sm:
            sem(motivos, f"#{n}: {'; '.join(do_pr)}")
            continue
        s, m, squash = sm
        de_s = set(regra_protegidos(raiz, base_efetiva(raiz, f"{m}^1", s), s))  # a mesma violação, texto exato (sem normalizar números)
        # No squash o que vale é o arquivo que o merge gravou: igual ao rotulado, byte a byte e no modo (M3)
        cobertos = {a for a in pendentes if msg_protegido(a) in de_s and mesmo_arquivo(raiz, head, s, a)
                    and (not squash or mesmo_arquivo(raiz, m, s, a))}
        if cobertos:
            pendentes -= cobertos
            usados.append(n)
        else:
            sem(motivos, f"#{n}: nenhum arquivo pendente igual ao do head rotulado {s[:12]} (blob e modo) com a mesma violação nele")
        if not pendentes:
            return usados
    return sem(motivos, f"sem PR rotulado com o mesmo arquivo (blob e modo) e a mesma violação para: {', '.join(sorted(pendentes))}")


def liberado_por_pr_mesclado_ou_none(raiz, base, head, viol, fonte, dono, falhas=None):
    """`liberado_por_pr_mesclado`, mas git que estoura o prazo ou não executa vale como sem rótulo (M5), com mensagem; na promoção
    que não libera, imprime o motivo de cada PR candidato (antes a conferência voltava calada)."""
    motivos = []
    try:
        prs = liberado_por_pr_mesclado(raiz, base, head, viol, fonte, dono, motivos, falhas)
    except FALHAS_DO_GIT as e:
        aviso(f"o git não terminou ({type(e).__name__})")
        if falhas is not None:  # E47.6: o git que não terminou não vale como "falta o rótulo"
            falhas.append("o git")
        return None
    if not prs and motivos:
        aviso(f"a conferência do PR mesclado não liberou ({' | '.join(motivos)})")
    return prs


# --- Outros modos -----------------------------------------------------------------------------------------
def secao(corpo, titulo):
    m = re.search(rf"^##\s+{re.escape(titulo)}\s*$(.*?)(?=^##\s|\Z)", corpo_na_tela(corpo), re.M | re.S)
    return (m.group(1) if m else "").strip()


MINIMO_SECAO = 20  # caracteres, sem contar comentários HTML (QA BUG-03: "ok" não descreve origem nem medida)


def violacoes_do_texto(corpo):
    return [msg("R-CONTRIB", f"PR sem a seção '{t}' preenchida (mínimo de {MINIMO_SECAO} caracteres fora de comentários)",
                "a origem e a medida da melhoria decidem se ela entra",
                f"preencha '## {t}' no corpo do PR (modelo em .github/pull_request_template.md)", "docs/melhoria-continua.md")
            for t in ("Projeto de origem", "Como medir") if len(secao(corpo, t)) < MINIMO_SECAO]


SEM_TESTE = "Sem teste"  # a seção do modelo do PR (.github/pull_request_template.md) que justifica o código sem teste (T1)


def citado(caminho, texto):
    """O caminho inteiro no texto, sem ser pedaço de outro (`bin/app` não vale por `bin/app2` nem por `x/bin/app`)."""
    return re.search(rf"(?<![\w./-]){re.escape(caminho)}(?!\.?[\w/-])", texto) is not None


def violacoes_do_t1(raiz, base, head, corpo):
    """T1 (COBERTURA-ESTUDO C1): código mudado sem teste mudado nem novo barra o PR, salvo a seção `## Sem teste` que cita cada
    arquivo com o motivo dele na mesma linha (regra em docs/engineering/praticas.md). A regra de código, teste e classe é a do `forge-check` (T1 da 0.43.3: a classe T fica isenta); a
    catraca só a torna portão. O git que falha barra (falha fechada)."""
    fc = forge_check()
    b = base_efetiva(raiz, base, head)
    nomes = alterados(raiz, b, head)
    if fc.classe_para_o_t1(raiz, head, b) == "T":
        return []
    achados = fc.codigo_sem_teste(raiz, f"{b}...{head}", nomes)
    if achados == []:
        return []
    if achados is None:
        raise ErroDeGit(msg_falha_git("o `git diff` dos testes falhou (T1)"))
    texto = secao(corpo, SEM_TESTE)
    faltam = [n for n in achados if not citado(n, texto)]
    curtos = [n for n in achados if n not in faltam and not com_motivo(n, achados, texto)]
    if not faltam and not curtos:
        return []
    lista = faltam or curtos
    nomes = ", ".join(lista[:5]) + (f" e mais {len(lista) - 5}" if len(lista) > 5 else "")
    oque = (f"sem citar {nomes}" if faltam
            else f"com motivo de menos de {MINIMO_SECAO} caracteres por arquivo, além dos caminhos, para {nomes}")
    return [msg("R-QA", f"código mudado sem teste mudado ou novo e '## {SEM_TESTE}' {oque} (T1)",
                "código sem teste entra sem prova do comportamento; a exceção só vale escrita, arquivo por arquivo, para o review conferir",
                f"acrescente o teste ou, em '## {SEM_TESTE}' do corpo do PR, cite cada arquivo e o motivo dele na mesma linha",
                "docs/engineering/praticas.md")]


def violacoes_do_tamanho(raiz, base, head, corpo):
    """F5-TAMANHO-PELA-FERRAMENTA (DECISÃO DO DONO 30/11 08:13, o limite só no teste do GitHub): o PR acima do teto do H1 sem
    `teto: excedido, <n> linhas, <motivo>` válida no corpo barra o `pr-texto`, pela conta da abertura (`tamanho_na_abertura` do
    forge-check, com o corte sugerido); com a linha, passa e a imprime. O git que falha barra (falha fechada)."""
    corpo = corpo_na_tela(corpo)
    fc = forge_check()
    b = base_efetiva(raiz, base, head)
    numstat = fc.contagens_do_intervalo(raiz, b, head, tres_pontos=True, estrito=True, modos=True)
    if numstat is None:
        raise ErroDeGit(msg_falha_git(f"o `git diff --numstat` de {b}...{head} falhou (H1)"))
    tamanho = fc.modulo_do_bin("forge_tamanho")
    total = tamanho.linhas_de_codigo(numstat, fc.e_codigo)
    if total <= tamanho.TETO_DE_LINHAS_DE_CODIGO:
        return []
    recusa = fc.tamanho_na_abertura(raiz, b, head, corpo)
    if recusa:
        return [recusa]
    print(f"pr-texto: exceção do H1 usada ({total} linhas de código): {tamanho.linha_de_motivo(corpo, total)}")
    return []


def rotulos_do_evento():
    """Nomes dos rótulos do PR no evento do Actions ($GITHUB_EVENT_PATH); None fora do Actions; evento ilegível ou sem o PR:
    nenhum rótulo (falha fechada)."""
    caminho = os.environ.get("GITHUB_EVENT_PATH")
    if not caminho:
        return None
    try:
        return {r["name"] for r in json_raso(Path(caminho).read_text(encoding="utf-8"))["pull_request"]["labels"]}
    except (OSError, ValueError, KeyError, TypeError):
        return set()


def sem_marcacao(tela, largo=False):
    """O texto de `tela` (`corpo_na_tela`) sem o que a página não mostra como letra: a caixa de tarefa, o link (também por
    referência, com parêntese ou quebra de linha no endereço e colchete no texto), a ênfase no meio da palavra e todo caractere que
    o Unicode manda ignorar; o que aparece em branco vira espaço (I2312-0535 e I2312-0542, v052 E900.1633 e E900.1664). O alvo do
    link fica numa linha só (`par`) ou quebrado e sem espaço no endereço (`quebrado`): nenhuma linha de texto sai junto com ele. Com
    `largo`, saem também a imagem, com o texto alternativo dela, e a referência em mais de uma linha: essa leitura pode levar uma
    linha de texto, e por isso só se soma à outra (E900.1675)."""
    import html  # como em `violacoes_do_rotulo_declarado`
    sinais, marcas = "[]()", "\ue000\ue001\ue002\ue003"  # o sinal escapado não abre nem fecha link: vira marca e volta no fim
    texto = re.sub(r"\[[ xX]\]", "", re.sub(f"[{marcas}]", "\ufffd", tela))
    texto = re.sub(r"\\([!-/:-@\[-`{-~])", lambda m: m[1].translate(str.maketrans(sinais, marcas)), texto)
    par = r"\([^()\n]*\)"
    for _ in range(3):
        par = rf"\((?:[^()\n]|{par})*\)"
    quebrado = rf"""\(\s*(?:[^()\s]|{par})+(?:\s+(?:"[^"\n]*"|'[^'\n]*'))?\s*\)"""
    for _ in range(4):  # de dentro para fora: colchete ou imagem no texto do link
        if largo:
            texto = re.sub(rf"!\[[^\[\]]*\](?:{quebrado}|{par})?|(?<=\])\[[^\[\]]*\]", "", texto)
        texto = re.sub(rf"!?\[([^\[\]]*)\](?:{quebrado}|{par}|\[[^\[\]\n]*\])?", r"\1", texto)
    texto = re.sub(r"[*~]", "", html.unescape(texto.translate(str.maketrans(marcas, sinais))))
    texto = re.sub("[\u115f\u2800\u3164\uffa0]", " ", texto)
    ignorados = "[\u034f\u1160\u17b4\u17b5\u180b-\u180f\u2065\ufe00-\ufe0f\ufff0-\ufff8\U000e0000-\U000e0fff]"
    texto = "".join(c for c in re.sub(ignorados, "", texto) if unicodedata.category(c) != "Cf")
    return unicodedata.normalize("NFKC", texto)  # por último: o caractere ignorado separa a letra do acento dela


def violacoes_do_rotulo_declarado(raiz, base, head, corpo):
    """CATRACA-PR-TEXTO-ROTULO-VS-ARQUIVOS (v049 E1.589): `Rótulo: sem afrouxamento` sem o qualificador `real (catraca)` do modelo
    do PR não basta quando o diff muda arquivo protegido (`regra_protegidos`, fora do DIA_A_DIA, que segue o parecer de
    segurança) e o rótulo do dono falta no evento do PR: o corpo contradiz o check (defeito de texto, vermelho). A linha do
    modelo, com o qualificador, pede o rótulo ao dono e fica com a espera do passo de regras (amarelo; vermelho só por defeito,
    ordem do dono de 27/11). Quem pôs o rótulo, o passo de regras confere; fora do Actions (abrir o PR, `forge_pronto`), só o
    aviso. O corpo entra em quatro leituras, e a linha em qualquer uma delas barra: `antes`, só sem os comentários fechados, `texto`,
    como a página o mostra (`corpo_na_tela`), com a entidade, o escape e o texto do link lidos, e as duas da `sem_marcacao`, que só
    acrescentam recusa; todas em NFKC e sem caractere invisível. A linha aceita marcação (lista, também numerada, citação,
    título, negrito, código).
    A linha fica sem constante no módulo: o hook `parecer` carrega a catraca e o corpus conta os passos da carga."""
    import html  # aqui, e não no módulo, pela mesma conta da carga
    k = corpo.rfind("-->") + 3  # depois do último fecho não há comentário fechado: sem o corte, a busca relê o corpo a cada `<!--`
    antes = unicodedata.normalize("NFKC", re.sub(r"<!--.*?-->", "", corpo[:k], flags=re.S) + corpo[k:])
    antes = re.sub(r"[\u200b-\u200d\u2060\ufeff]", "", antes)
    tela = corpo_na_tela(corpo, estrito=False)
    texto = re.sub(r"!?\[([^\[\]\n]*)\]\([^()\n]*\)", r"\1", tela)
    texto = unicodedata.normalize("NFKC", html.unescape(re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", texto)))
    texto = "".join(c for c in texto if unicodedata.category(c) != "Cf" and c not in "\u034f\u115f\u1160")
    linha = r"^(?:[^\S\n]|[>*_+~`#|-]|\d{1,9}[.)])*R[óo]tulo[*_~`]*\s*:[*_~`\s]*sem[*_~`\s]+afrouxamento(?![*_\s]+real\s*\(catraca\))"
    if not any(re.search(linha, t, re.M | re.I) for t in (antes, texto)) \
            and not any(re.search(linha, sem_marcacao(tela, largo), re.M | re.I) for largo in (False, True)):
        return []
    arquivos = [a for a in map(arquivo_da_violacao, regra_protegidos(raiz, base_efetiva(raiz, base, head), head)) if a not in DIA_A_DIA]
    if not arquivos:
        return []
    rotulos = rotulos_do_evento()
    if rotulos is None:
        print(f"pr-texto: sem $GITHUB_EVENT_PATH, não conferi o rótulo `{ROTULO}` de {', '.join(arquivos)}; o CI confere")
        return []
    if ROTULO in rotulos:
        return []
    return [msg("R-CONFORMIDADE", "o corpo declara `Rótulo: sem afrouxamento` sem o `real (catraca)` do modelo e o diff muda "
                f"{', '.join(arquivos)} sem o rótulo `{ROTULO}`",
                "a catraca trata esses arquivos como afrouxamento, e o corpo chegaria ao dono contradizendo o check",
                f"escreva a linha do modelo `Rótulo: sem afrouxamento real (catraca)` (a espera do rótulo `{ROTULO}` fica com o passo "
                "de regras), peça o rótulo ao dono ou tire o arquivo do PR", ADR)]


def com_motivo(caminho, achados, texto):
    """True se uma linha do texto cita `caminho` e traz MINIMO_SECAO caracteres além dos caminhos por arquivo que cita: o motivo
    vale por arquivo, e um texto genérico não cobre N arquivos (segurança A2 da cobertura C1)."""
    for linha in texto.splitlines():
        nela = [n for n in achados if citado(n, linha)]
        resto = re.sub(r"\s", "", functools.reduce(lambda t, n: t.replace(n, ""), achados, linha))
        if caminho in nela and len(resto) >= MINIMO_SECAO * len(nela):
            return True
    return False


def forge_check():
    """O `bin/forge-check` ao lado deste script (uma fonte só, ADR 0002): no CI, a versão da base, nos passos de regras e de texto do PR."""
    caminho = Path(__file__).resolve().parent.parent / "bin" / "forge-check"
    loader = SourceFileLoader("forge_check", str(caminho))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_check", loader))
    loader.exec_module(modulo)
    return modulo


# R-FLUXO: a tabela única dos pares de promoção (head, base, head na develop do servidor), lida aqui, pelo passo "Nada pula degrau"
# do CI (o modo `degrau`, da cópia da develop), pelo scripts/arvore-testada.py e pelo bin/forge-fechar. O head casa por inteiro.
# Nela o parecer não é exigido: ele já foi na entrada de cada PR na develop. promocao/X.Y.Z é o ramo do `forge-fechar --promover`.
PROMOCOES = (("develop", "homolog", False),
             (r"promocao/[0-9]{1,4}\.[0-9]{1,4}\.[0-9]{1,4}", "homolog", True),
             ("homolog", "main", False))
DEVELOP_DO_SERVIDOR = "refs/remotes/origin/develop"


def linha_de_promocao(head_ref, base_ref):
    """A linha de PROMOCOES do par (head, base), ou None; só `str` exata."""
    if type(head_ref) is not str or type(base_ref) is not str:
        return None
    return next((linha for linha in PROMOCOES if linha[1] == base_ref and re.fullmatch(linha[0], head_ref)), None)


def promocao_aceita(raiz, head_ref, base_ref, head_sha):
    """True se (head, base) está em PROMOCOES e, na linha que o pede, `head_sha` é ancestral da develop do servidor
    (DEVELOP_DO_SERVIDOR). Erro do git ou sha que não é texto é False (falha fechada: não é promoção)."""
    linha = linha_de_promocao(head_ref, base_ref)
    if linha is None:
        return False
    if not linha[2]:
        return True
    if type(head_sha) is not str:
        return False
    try:
        return git(raiz, "merge-base", "--is-ancestor", "--end-of-options", head_sha, DEVELOP_DO_SERVIDOR)[0] == 0
    except (subprocess.TimeoutExpired, OSError):
        return False


def violacoes_do_degrau(raiz, ramo, base_ref, head, repo_head, repo_base):
    """"Nada pula degrau" (R-FLUXO): PR para uma base de PROMOCOES (homolog, main) só de um par dela, com o head do próprio
    repositório; as outras bases não são degrau. O CI roda este modo da develop do servidor, nunca do PR."""
    if base_ref not in {linha[1] for linha in PROMOCOES}:
        return []
    if repo_base and repo_head == repo_base and promocao_aceita(raiz, ramo, base_ref, head):
        return []
    return [msg("R-FLUXO", f"PR para {base_ref} de `{ramo}` ({repo_head or 'repositório desconhecido'}) fora da tabela de promoções",
                "nada pula degrau: a homolog recebe só a develop ou o ramo promocao/X.Y.Z num commit da develop, e a main só a homolog",
                "abra o PR a partir do degrau anterior, do próprio repositório (PROMOCOES em tests/catraca.py)",
                "docs/regras/R-FLUXO.md")]
DEPENDABOT = "dependabot[bot]"
USO_DE_ACAO = re.compile(r"^(\s*(?:-\s*)?uses:\s*[\w./-]+@)[0-9a-f]{40}(\s+#.*)?$")


def so_troca_sha_de_acoes(raiz, b, h):
    """True se o diff só troca o SHA (e o comentário de versão) de linhas `uses:` em workflows."""
    arquivos = alterados(raiz, b, h)
    if not arquivos:
        return False
    for a in arquivos:
        antes, depois = ler(raiz, b, a), ler(raiz, h, a)
        if not a.startswith(".github/workflows/") or antes is None or depois is None or len(antes.splitlines()) != len(depois.splitlines()):
            return False
        for x, y in zip(antes.splitlines(), depois.splitlines()):
            if x != y:
                mx, my = USO_DE_ACAO.match(x), USO_DE_ACAO.match(y)
                if not (mx and my and mx.group(1) == my.group(1)):
                    return False
    return True


def violacao_de_fork(repo_head, repo_base):
    """PR de outro repositório (fork) herdaria os pareceres da branch homônima já mesclada: recusa (falha fechada).
    `head.repo` nulo (fork apagado) chega vazio e também recusa. Os dois vazios só liberam fora do CI (execução local): com GITHUB_ACTIONS e sem `BASE_REPO`, o passo
    perdeu a configuração e também recusa."""
    if repo_head == repo_base and (repo_base or not os.environ.get("GITHUB_ACTIONS")):
        return []
    return [msg("R-REVIEW", f"o head do PR vem de `{repo_head or 'repositório desconhecido'}`, não de `{repo_base or 'repositório desconhecido'}`",
                "o nome da branch é do autor: num fork ele herdaria os pareceres de uma branch homônima já mesclada",
                "reabra o PR a partir de uma branch do próprio repositório",
                "docs/regras/R-REVIEW.md")]


def violacoes_de_pareceres(raiz, base, head, ramo, base_ref, repo_head="", repo_base=""):
    return pareceres_e_espera(raiz, base, head, ramo, base_ref, repo_head, repo_base)[0]


def pareceres_e_espera(raiz, base, head, ramo, base_ref, repo_head="", repo_base="", conferencia=None):
    """(violações, só espera): o booleano é True só com cada linha do `cmd_pr` de parecer ausente ou desatualizado (E47.6).
    Com a `conferencia` (o CLI sempre a passa), o parecer que aprova exige a publicação da dona, a conta do `repo_base` (PR-4)."""
    if violacao_de_fork(repo_head, repo_base):
        return violacao_de_fork(repo_head, repo_base), False
    try:
        return _pareceres_e_espera(raiz, base, head, ramo, base_ref, conferencia, repo_base.split("/")[0])
    except FALHAS_DO_GIT as e:
        return [violacao_de_git(e)], False


def linha_de_espera(linha, caminhos, velhos=()):
    """A linha do `cmd_pr` é só espera: o padrão ancorado no início casa e o caminho que ele separa é o mais longo dos `caminhos`
    conhecidos (pastas e pareceres) que abre a linha. Um nome de arquivo com `: commit: desatualizado` dentro não forja a espera."""
    m = LINHA_DE_ESPERA.match(linha)
    dono = max((c for c in caminhos if linha.startswith(c + ": ")), key=len, default=None)
    if dono in velhos and linha.startswith(dono + ": parecer: o último parecer não é aprovado"):
        return True  # E14.2: reprovado de commit que o código já passou espera o parecer novo
    return bool(m) and dono == (m.group(1) or m.group(2))


def caminhos_de_pareceres(fc, raiz, head):
    pastas = {pasta for pasta, _ in fc.PASTA_E_REGRA.values()}
    return pastas | {fc.caminho_impresso(rel) for tipo in fc.PASTA_E_REGRA for rel, _ in fc.documentos(Path(raiz), tipo, head)}


def pareceres_que_nao_aprovam(raiz, fc, pedidos, head, ramo=None, velhos=None, base=None, aprovam=None):
    """Violações do último parecer de cada tipo (review, qa, revisao-devops, revisao-seguranca) dos `pedidos` da branch, quando
    ele não aprova. O "último" usa a chave do `cmd_pr` (data, caminho); o critério é o dele: `aprovado`, ou `riscos-aceitos` com
    o aceite do usuário. Não depende de arquivo sensível, do tipo ser exigido nem da base (QA na `develop` inclusive). Com `ramo`,
    só contam os pareceres com `branch: <ramo>`, como no `cmd_pr` (E11). BATERIA-PARECERES-ESPERA-AMARELA (E14.2): com o conjunto
    `velhos`, entram nele os caminhos dos `reprovado` de commit já respondido por commit do autor (`volta_do_autor`, E14.491):
    o autor corrigiu e falta o parecer novo, que é espera; o reprovado sobre o código de agora segue defeito. Com a lista `aprovam`,
    entra nela (tipo, caminho, texto) de cada último parecer que aprova (PR-4 do CATRACA-APROVADO-FORJADO)."""
    achadas = []
    for ped in pedidos:
        for tipo, (_, rid) in fc.PASTA_E_REGRA.items():
            candidatos = []
            for rel, texto in fc.documentos(Path(raiz), tipo, head):
                campos, _ = fc.validar_documento(rel, texto)
                if campos is not None and campos.get("pedido") == ped and (ramo is None or campos.get("branch") == ramo):
                    candidatos.append((campos.get("data", ""), rel, campos, texto))
            if not candidatos:
                continue
            _, rel, campos, texto = sorted(candidatos, key=lambda c: c[:2])[-1]
            valor = campos.get("parecer")
            if valor == "aprovado" or (valor == "riscos-aceitos" and fc.aceite_do_usuario(Path(raiz), ped, campos.get("commit"), head)):
                if aprovam is not None:
                    aprovam.append((tipo, fc.caminho_impresso(rel), texto))
                continue
            if velhos is not None and valor == "reprovado" and volta_do_autor(raiz, fc, ped, campos.get("commit") or "", head, base):
                velhos.add(fc.caminho_impresso(rel))
            achadas.append(msg(rid, f"parecer que não aprova: {fc.caminho_impresso(rel)} (parecer: {valor})",
                               "o último parecer do tipo não aprova (ou `riscos-aceitos` sem o aceite do usuário), e a mudança entraria mesmo assim",
                               f"corrija e peça novo parecer, e confira com `bin/forge-check pr {ped}`", f"docs/regras/{rid}.md"))
    return achadas


def conferir_publicacao(fp, tipo, texto, pr, ramo, dona, publicacoes):
    """CA1 e CA2 da ADR 0019 (Emenda CA; v049 E1.1045, PR-1 do desenho CATRACA-APROVADO-FORJADO-SEM-AUTORIA), pura e ainda sem
    chamador: o parecer `texto` que aprova, da pasta do `tipo`, contra as `publicacoes` já lidas do PR `pr` (`commits`,
    `statuses` por commit e `comentarios`). Vale o status mais novo do contexto do `tipo` entre os da `dona` (o filtro pela conta
    vem antes de escolher, M1.2): `falta` sem nenhum; `diverge` com o `commit:` fora do PR ou o status mais novo em `failure`,
    noutro commit, apontando comentário de outro PR, de outra conta ou o de outro status do contexto (A1, v049 E1.2682), com
    sha256 diferente do comentário ou do texto (`fp.normalizar`), ou com `branch:`, `tipo:` ou veredito diferentes; senão `vale`. Autor e committer não entram (A4).
    Publicações fora da forma: ValueError (falha fechada, nunca `falta` nem `vale`)."""
    def sha256(corpo):
        return hashlib.sha256(fp.normalizar(corpo).encode()).hexdigest()
    try:
        contexto, campos, commits, conta = fp.CONTEXTOS[tipo], fp.frontmatter(texto), publicacoes["commits"], dona.lower()
        if not isinstance(commits, list):
            raise TypeError("commits fora da forma")
        dela = sorted(((fp.quando(s), c, s) for c in commits for s in publicacoes["statuses"].get(c, [])
                       if s["context"] == contexto and fp.login(s["creator"]) == conta), key=lambda x: x[0])
        if campos.get("commit") not in commits:
            return "diverge"
        if not dela:
            return "falta"
        _, origem, s = dela[-1]
        d, u = fp.DESCRICAO.fullmatch(s["description"] or ""), fp.URL_DO_COMENTARIO.fullmatch(s["target_url"] or "")
        if not d or s["state"] != "success" or fp.ESTADOS[d[1]] != "success" or not u or int(u[4]) != pr:
            return "diverge"
        # A1 (v049 E1.2682): cada comentário vale para um status só (pelo id: o commit repetido em `commits` não o duplica)
        alvos = {t["id"]: int(v[5]) for _, _, t in dela if (v := fp.URL_DO_COMENTARIO.fullmatch(str(t.get("target_url"))))}
        if list(alvos.values()).count(int(u[5])) > 1:
            return "diverge"
        c = next((c for c in publicacoes["comentarios"] if c["id"] == int(u[5])), None)
        if c is None or c["html_url"] != u[0] or fp.login(c["user"]) != conta:
            return "diverge"
        if not sha256(str(c["body"])) == d[2] == sha256(texto):
            return "diverge"
        if (campos.get("commit"), campos.get("branch"), campos.get("tipo"), campos.get("parecer")) != (origem, ramo, tipo, d[1]):
            return "diverge"
        return "vale"
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"publicações fora da forma ({type(e).__name__})") from None


def volta_do_autor(raiz, fc, ped, commit, head, base):
    """PARECERES-ESPERA-AMARELA (v048 E14.491): o reprovado é de um commit já respondido pelo autor, decidido só pelo `commit:` e
    pelo git: o commit existe, é ancestral do head e diferente dele, e um commit do autor depois dele (sem merge e fora da `base`)
    muda arquivo fora dos livres do pedido (pareceres, quadro, anexos) que segue mudado no delta líquido (`diff`) até o head.
    Reprovado do head, só parecer depois, commit desfeito pelo revert ou git falho: False."""
    if not fc.COMMIT.match(commit):
        return False
    cod, sha = git(raiz, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}")
    cod_h, topo = git(raiz, "rev-parse", "--verify", "--quiet", f"{head}^{{commit}}")
    sha, topo = sha.strip(), topo.strip()
    if cod or cod_h:  # o `commit:` igual ao head não tem commit depois: o `log` vazio o recusa
        return False
    if git(raiz, "merge-base", "--is-ancestor", sha, topo)[0]:
        return False
    cod, saida = git(raiz, "log", "--no-merges", "--format=", "--name-only", "-z", f"{sha}..{topo}", f"^{base}")
    if cod:  # o log que falha não prova a volta
        return False
    cod, liquido = git(raiz, "diff", "--name-only", "-z", sha, topo)  # o commit desfeito pelo revert deixa a árvore revisada
    if cod:  # o diff que falha não prova a volta
        return False
    livres, mudados = fc.livres_do_pedido(ped), set(liquido.split("\0"))
    return any(fc.desatualiza(n, livres) and n in mudados for n in (x.strip("\n") for x in saida.split("\0")) if n)


def so_velhos(nao_aprovam, velhos):
    """E14.2: todo parecer que não aprova é reprovado velho (o autor corrigiu e falta o parecer novo); um atual é defeito."""
    return bool(nao_aprovam) and all(any(c in v for c in velhos) for v in nao_aprovam)


def _violacoes_de_pareceres(raiz, base, head, ramo, base_ref):
    return _pareceres_e_espera(raiz, base, head, ramo, base_ref)[0]


TRES_PARECERES = ("review", "qa", "revisao-seguranca")  # E14.727 (decisão do dono, #1046): todo PR para a develop, sem exceção
# A1 da segurança do #1057: o check `bateria` vale pelo sha, e o mesmo head num PR para outra base (ou com a base editada depois)
# o deixaria verde sem os três; por isso a regra vale em toda base que não recebe promoção, não só na develop.
BASES_DE_PROMOCAO = ("homolog", "main")  # as bases de PROMOCOES (literal: sem passo a mais no corpus dos hooks, que carrega este módulo)
GATILHO_DA_DEVELOP = "todo PR fora da promoção exige os três pareceres (E14.727)"


def exigir_os_tres(fc):
    """E14.727: nesta instância do `forge_check()` (cada chamada carrega a sua), o `cmd_pr` exige review, QA e segurança além do que
    a classe e os gatilhos pedem; as linhas de ausente, desatualizado e reprovado são as dele. O bin/forge-check fica como está."""
    da_classe = fc.exigidos_do_pr

    def exigidos(*args, **kwargs):
        tipos, gatilhos = da_classe(*args, **kwargs)
        return [t for t in fc.ORDEM_DOS_PARECERES if t in {*tipos, *TRES_PARECERES}], gatilhos or [GATILHO_DA_DEVELOP]
    fc.exigidos_do_pr = exigidos
    return fc


def publicacoes_do_cli(caminho, pr):
    """PR-4: (as publicações lidas do `--publicacoes`, o número do PR) ou (a exceção, None). Sem o arquivo, ilegível, acima do teto
    de aninhamento ou com o PR fora da forma é falha fechada, que só pesa quando há parecer que aprova (rc 1, nunca espera)."""
    try:
        if not caminho:
            raise ValueError("sem --publicacoes")
        if not re.fullmatch(r"[0-9]+", pr or ""):
            raise ValueError("número do PR fora da forma")
        return json_raso(Path(caminho).read_text(encoding="utf-8")), int(pr)
    except (OSError, ValueError) as e:
        return e, None


def publicacao_dos_aprovados(conferencia, aprovam, ramo, dona):
    """(defeitos, faltas) da `conferir_publicacao` de cada parecer que aprova: `falta` é espera; `diverge` e leitura falha, defeito."""
    fp, (publicacoes, pr) = forge_pareceres(), conferencia
    defeitos, faltas = [], []
    for tipo, caminho, texto in aprovam:
        try:
            if isinstance(publicacoes, Exception):
                raise ValueError(f"publicações ilegíveis ({type(publicacoes).__name__})")
            veredito = conferir_publicacao(fp, tipo, texto, pr, ramo, dona, publicacoes)
        except ValueError as e:
            veredito = str(e)
        if veredito == "falta":
            faltas.append(msg("R-REVIEW", f"{caminho}: sem publicação do parecer pela dona `{dona}` ({fp.CONTEXTOS[tipo]})",
                              "o arquivo na árvore é escrito por quem faz push; a autoria do parecer que aprova é o status publicado",
                              "o portão publica o parecer no head com `bin/forge-check parecer publicar`", "docs/regras/R-REVIEW.md"))
        elif veredito != "vale":
            defeitos.append(msg("R-REVIEW", f"{caminho}: publicação do parecer não confere ({veredito})",
                                "status, comentário ou frontmatter diferente do arquivo que aprova é parecer forjado ou mexido depois",
                                "o portão publica de novo o parecer do head; leitura falha: rode o job de novo", "docs/regras/R-REVIEW.md"))
    return defeitos, faltas


def _pareceres_e_espera(raiz, base, head, ramo, base_ref, conferencia=None, dona=""):
    """O do arquivo e, com a `conferencia`, a publicação de cada parecer que aprova; o defeito prevalece sobre toda espera."""
    aprovam = []
    viol, so_espera = _pareceres_do_arquivo(raiz, base, head, ramo, base_ref, aprovam)
    if conferencia is None:
        return viol, so_espera
    defeitos, faltas = publicacao_dos_aprovados(conferencia, aprovam, ramo, dona)
    return viol + defeitos + faltas, (so_espera or not viol) and not defeitos


def _pareceres_do_arquivo(raiz, base, head, ramo, base_ref, aprovam):
    if promocao_aceita(raiz, ramo, base_ref, head):
        return [], False
    b = base_efetiva(raiz, base, head)
    exige_tres = base_ref not in BASES_DE_PROMOCAO  # E14.727: fora da homolog e da main todo arquivo do diff conta, sensível ou não
    tocados = [a for a in alterados(raiz, b, head) if exige_tres or a.startswith(SENSIVEIS)]
    fc = exigir_os_tres(forge_check()) if exige_tres else forge_check()
    pedidos = fc.pedidos_da_branch(Path(raiz), ramo, head)
    velhos = set()
    nao_aprovam = pareceres_que_nao_aprovam(raiz, fc, pedidos, head, ramo, velhos, b, aprovam)
    if not tocados:
        return nao_aprovam, so_velhos(nao_aprovam, velhos)
    achados = []
    for ped in pedidos:  # todos os pedidos da branch passam: um aprovado não cobre o reprovado de outro
        linhas = [l for l in fc.cmd_pr(Path(raiz), ped, head, base, ramo) if l.strip()]  # E11: o parecer é o da branch do PR
        if base_ref == "main":  # o QA é exigido na entrada da homolog e em todo PR fora da promoção (E14.727)
            linhas = [l for l in linhas if not l.startswith("docs/qa") and "(R-QA)" not in l]
        achados += linhas
    if pedidos and not achados:
        return nao_aprovam, so_velhos(nao_aprovam, velhos)
    exige = "review, QA e segurança" if exige_tres else "review e QA" if base_ref == "homolog" else "review"
    detalhe = f" ({'; '.join(achados[:2])})" if achados else ""
    caminhos = caminhos_de_pareceres(fc, raiz, head) if achados else set()
    so_espera = all(linha_de_espera(l, caminhos, velhos) for l in achados)  # ausente ou de commit anterior; o resto é defeito
    if so_espera:
        detalhe += f" ({SO_ESPERA_PARECER})"
    sem_parecer = [msg("R-REVIEW", f"PR toca {tocados[0]} (e outros {len(tocados) - 1}) sem parecer aprovado de {exige}{detalhe}",
                       "todo PR fora da promoção entra com review, QA e segurança aprovados no head (E14.727)" if exige_tres
                       else "código que muda o comportamento dos agentes precisa de revisão antes de entrar",
                       f"peça o parecer e confira com `bin/forge-check pr <pedido>` (parecer com `branch: {ramo}`)",
                       "docs/regras/R-REVIEW.md")]
    # o parecer de tipo exigido que não aprova já está dito no `detalhe`: só entra o que o `cmd_pr` não lê (tipo não exigido, QA na develop)
    ja_ditos = [l.split(": parecer:", 1)[0] for l in achados if ": parecer:" in l]  # A2 do review: o `riscos-aceitos` também
    outros = [v for v in nao_aprovam if not any(caminho in v for caminho in ja_ditos)]
    defeitos = [v for v in outros if not any(c in v for c in velhos)]
    return sem_parecer + outros, so_espera and not defeitos


def resumo(titulo, linhas):
    saida = os.environ.get("GITHUB_STEP_SUMMARY")
    texto = f"### {titulo}\n" + ("\n".join(f"- {l}" for l in linhas) if linhas else "Sem violações.") + "\n"
    if saida:
        with open(saida, "a", encoding="utf-8") as f:
            f.write(texto)


def lista_de_rotulados(a, fonte):
    """As linhas `rotulados:` do PR de promoção (ACELERA-P3 (c)), nenhuma fora dela; PRAZO esgotado, sem reiniciar: `incompleta (prazo)` (C-2)."""
    raiz = Path(a.raiz).resolve()
    if not eh_promocao(fonte.pr_atual() if fonte else None, getattr(fonte, "repo", None), raiz):
        return ["rotulados: incompleta (prazo)"] if PRAZO.avisou else []
    cfg = json_de(raiz, base_efetiva(raiz, a.base, a.head), "tests/config.json")  # o dono da base: o head é do autor
    linhas = rotulados_da_leva(raiz, a.base, a.head, fonte, cfg.get("dono") if isinstance(cfg, dict) else None)
    return linhas + (["rotulados: incompleta (prazo)"] if PRAZO.avisou else [])


def mostrar_rotulados(a, fonte_de):
    """Só informa (C-1): roda depois do rc e qualquer falha vira `incompleta (<tipo>)`, sem o texto da exceção (C-7)."""
    try:
        linhas = lista_de_rotulados(a, fonte_de())
    except Exception as e:  # qualquer uma: a lista nunca muda o rc nem a liberação
        linhas = [f"rotulados: incompleta ({type(e).__name__})"]
    for linha in linhas:
        print(linha)
    if linhas:
        resumo("rotulados", linhas)
    return linhas


REPOSITORIO = re.compile(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+")


def modo_rotulados(a):
    """`--modo rotulados` (C-7), para o corpo do PR de release: só leitura (sem fetch nem ref), só GET, token de GITHUB_TOKEN nunca impresso."""
    PRAZO.reiniciar()
    token, repo = os.environ.get("GITHUB_TOKEN", ""), os.environ.get("GITHUB_REPOSITORY", "")
    if not a.mesclados and not (token and REPOSITORIO.fullmatch(repo) and re.fullmatch(r"[0-9]+", a.pr)):
        print("rotulados: o modo local pede GITHUB_TOKEN, GITHUB_REPOSITORY=<dono>/<repositório> e --pr <número>")
        return 2
    if not mostrar_rotulados(a, lambda: fonte_json(a) if a.mesclados else FonteGithub(token, repo, a.pr)):
        print("rotulados: o PR não é promoção (PROMOCOES: develop ou promocao/X.Y.Z -> homolog, homolog -> main) no próprio repositório")
    return 0


def fonte_json(a):
    return FonteJson(json_raso(Path(a.mesclados).read_text(encoding="utf-8")))


def main(argv=None):
    a = argumentos(argv)
    if a.modo == "rotulados":
        return modo_rotulados(a)
    try:
        rc = _main(a)
    except ErroDeGit as e:  # um diff que falha fora das regras (ex.: conferir o rótulo) também deixa a catraca vermelha
        print(e)
        resumo("catraca", [str(e)])
        rc = 1
    if a.modo == "regras":  # depois do rc, em todos os caminhos (C-1)
        mostrar_rotulados(a, lambda: fonte_json(a) if a.mesclados else (None if a.eventos else fonte_do_github()))
        rc = conferir_lista_da_main(a, rc)
    return rc


# HEAD_REPO e BASE_REPO vêm por env e não por opção: a catraca roda da base, que ainda não conhece opção nova (opção desconhecida daria rc=2).

def argumentos(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--modo", choices=("regras", "pr-texto", "pareceres", "rotulados", "degrau"), default="regras")
    ap.add_argument("--base", default=os.environ.get("BASE", "origin/develop"))
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--raiz", default=".")
    ap.add_argument("--ramo", default=os.environ.get("HEAD_REF", ""), help="branch do PR (modo pareceres; no modo regras, pareceres do pedido, e sem ela vem da API)")
    ap.add_argument("--base-ref", default=os.environ.get("BASE_REF", ""), help="branch de destino (modo pareceres)")
    ap.add_argument("--autor", default=os.environ.get("PR_AUTOR", ""), help="login do autor do PR")
    ap.add_argument("--eventos", help="JSON com os eventos da issue (testes); ignora a API")
    ap.add_argument("--ultimo-push", help="instante ISO do último push (com --eventos)")
    ap.add_argument("--execucoes", help="JSON com as execuções do Actions do PR (testes, com --eventos); ignora a API")
    ap.add_argument("--pr", default=os.environ.get("PR_NUMBER", ""), help="número do PR")
    ap.add_argument("--publicacoes", help="JSON das publicações do PR (modo pareceres; o passo do ci.yml o grava): sem ele, o parecer que aprova reprova")
    ap.add_argument("--mesclados", help="JSON com o PR atual e os PRs mesclados (testes; formato em FonteJson); ignora a API")
    return ap.parse_args(argv)


def _main(a):
    PRAZO.reiniciar()  # o prazo da API vale por execução
    raiz, avisos = Path(a.raiz).resolve(), []  # avisos: a causa da recusa, sem contar como violação
    if a.modo == "regras" and a.autor == DEPENDABOT and so_troca_sha_de_acoes(raiz, base_efetiva(raiz, a.base, a.head), a.head):
        resumo(a.modo, ["PR do dependabot que só troca SHA de ações em workflows: passa sem rótulo (ADR 0008); os pareceres, não (E14.727)"])
        return 0
    if a.modo == "pr-texto":
        corpo = os.environ.get("PR_BODY", "")
        viol = violacoes_do_texto(corpo) + violacoes_do_t1(raiz, a.base, a.head, corpo) + violacoes_do_rotulo_declarado(raiz, a.base, a.head, corpo)
        viol, titulo = viol + violacoes_do_tamanho(raiz, a.base, a.head, corpo), "pr-texto"
    elif a.modo == "degrau":
        viol, titulo = violacoes_do_degrau(raiz, a.ramo, a.base_ref, a.head, os.environ.get("HEAD_REPO", ""), os.environ.get("BASE_REPO", "")), "degrau"
    elif a.modo == "pareceres":
        (viol, so_espera), titulo = pareceres_e_espera(raiz, a.base, a.head, a.ramo, a.base_ref,
                                                       os.environ.get("HEAD_REPO", ""), os.environ.get("BASE_REPO", ""),
                                                       publicacoes_do_cli(a.publicacoes, a.pr)), "pareceres"
    else:
        viol, titulo = violacoes_das_regras(raiz, a.base, a.head), "catraca"
        if any(msg_protegido(p) in viol for p in DIA_A_DIA):  # a API da branch só com o dia a dia mudado
            viol = sem_os_dispensados(raiz, a.base, a.head, a.ramo or ("" if a.eventos else ramo_do_pr()), os.environ.get("HEAD_SHA", ""), viol)
        listar_valores_para_conferir(raiz, a.base, a.head)
        if viol:
            if a.eventos:
                eventos, push = json_raso(Path(a.eventos).read_text(encoding="utf-8")), a.ultimo_push
            else:
                eventos, push = eventos_do_github()
            cfg = json_de(raiz, base_efetiva(raiz, a.base, a.head), "tests/config.json")  # só a base: o head é do autor
            cfg = cfg if isinstance(cfg, dict) else {}
            custo = [x for x in viol if x.startswith("R-CUSTO:") or NAO_LIBERAVEL in x]  # só `custo_permitido` abre exceção de custo; o rótulo não vale nem com o git falho
            # I-230: os IDs dentro do `[afrouxa-regra: ...]` do título, sem constante no módulo (o hook `parecer` carrega a catraca
            # inteira e o corpus conta os passos da carga); a marca sem ID, ou sem marca, declara só R-CONFORMIDADE
            declaradas = {i for m in re.finditer(r"\[afrouxa-regra\b([^\]]*)", os.environ.get("PR_TITULO", ""))
                          for i in re.findall(r"\bR-[A-Z]+(?:-[A-Z]+)*\b", m.group(1))}
            declaradas = declaradas or {"R-CONFORMIDADE"}
            liberaveis = {x.split(":", 1)[0] for x in viol if x not in custo}
            if liberaveis - declaradas:  # só diz a causa: quem recusa é a linha de baixo
                avisos.append(msg_nao_declarada(liberaveis - declaradas, liberaveis))
            custo += [x for x in viol if x.split(":", 1)[0] not in declaradas]  # regra não declarada no título
            dono, liberado, falhas = cfg.get("dono"), None, []  # E47.6: consulta sem resposta tira a espera do rótulo
            renomeado = titulo_mudou_depois_do_rotulo(eventos, dono)
            if renomeado:
                avisos.append(msg("R-CONFORMIDADE", f"o título do PR mudou depois do rótulo `{ROTULO}`, que deixou de valer", "o título diz ao dono "
                                  "quais regras o rótulo libera", "confira o título e peça ao dono para tirar o rótulo e pôr de novo", ADR))
            if not custo and eventos is not None and not renomeado:
                if push and rotulo_liberado(eventos, dono, push):
                    liberado = "aplicado depois do último push"
                else:
                    execucoes = json_raso(Path(a.execucoes).read_text(encoding="utf-8")) if a.execucoes else ([] if a.eventos else execucoes_do_pr())
                    ramo = a.ramo or ("" if a.eventos else ramo_do_pr())
                    if execucoes is None:
                        falhas.append("as execuções do PR")
                    elif rotulo_vale_pelo_conteudo(raiz, a.base, a.head, eventos, execucoes, a.pr, dono, ramo, viol):
                        liberado = "arquivos protegidos ou diff efetivo iguais aos do instante do rótulo"
            if not custo and not liberado:
                fonte = FonteJson(json_raso(Path(a.mesclados).read_text(encoding="utf-8"))) if a.mesclados else (
                    None if a.eventos else fonte_do_github())
                prs = liberado_por_pr_mesclado_ou_none(raiz, a.base, a.head, viol, fonte, dono, falhas)
                if prs:
                    liberado = f"mesmo conteúdo já rotulado no PR mesclado {', '.join('#' + n for n in prs)}"
            # O1-ESPERA-PENDENTE (v048 E14.161): só arquivo protegido espera o rótulo mesmo sem a marca no título
            so_protegido = all(map(arquivo_da_violacao, viol))
            if not custo and not liberado and eventos is not None and (TITULO_AFROUXA.search(os.environ.get("PR_TITULO", "")) or so_protegido):
                motivo = "só há mudança em arquivo protegido" if so_protegido else f"o título declara `[{ROTULO}`"
                if fonte is None or fonte.pr_atual() is None:
                    falhas.append("o PR")
                if not falhas and renomeado:
                    return espera(f"{motivo} e o título do PR mudou depois do rótulo do dono: acerte o título antes e peça ao dono "
                                  "que tire o rótulo e o ponha de novo", viol)
                if not falhas:
                    cedo = rotulo_do_dono(eventos, dono)  # I-261: o rótulo do dono anterior ao head nunca vale; a espera diz por quê
                    return espera(f"{motivo} e o rótulo do dono, posto em {cedo['created_at']}, é anterior ao último push ou à primeira "
                                  "execução do head: tire e ponha de novo" if cedo else f"{motivo} e falta o rótulo do dono", viol)
                print(f"catraca: {motivo}, mas {', '.join(falhas)} não respondeu: vermelho, não espera")
            if liberado:
                resumo(titulo, [f"liberado pelo rótulo `{ROTULO}` do dono ({liberado}): {len(viol)} violação(ões) aceita(s)"] + viol)
                print(f"catraca: {len(viol)} violação(ões) liberada(s) pelo rótulo `{ROTULO}` do dono ({liberado}).")
                for v in viol:
                    print(f"catraca: liberada: {v}")
                return 0
    if a.modo == "pareceres" and viol and so_espera:
        return espera("falta o parecer aprovado", viol)
    for v in viol + avisos:
        print(v)
    resumo(titulo, viol + avisos)
    return 1 if viol else 0


def espera(motivo, viol):
    """Só espera (parecer ou rótulo), sem defeito: rc ESPERA, que o workflow mostra pendente, nunca verde."""
    print(f"catraca: espera ({motivo}); o check exigido fica pendente, sem vermelho")
    for v in viol:
        print(v)
    resumo(f"espera: {motivo}", viol)
    return ESPERA


def linha_de_comando():
    """O `main` com o arquivo fora do UTF-8 dito como violação, no rc 1 que a exceção já dava. Quem importa o `main` (forge-abrir-pr)
    segue recebendo a exceção."""
    try:
        return main()
    except UnicodeDecodeError as e:
        texto = msg_fora_do_utf8(getattr(e, "arquivo", None))
        print(texto)
        resumo("catraca", [texto])
        return 1


if __name__ == "__main__":
    sys.exit(linha_de_comando())
