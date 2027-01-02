"""Testes dos hooks do plugin (ADR 0003): cada fixture em tests/hooks/<hook>/<caso>.json roda o script do hook
com a entrada no stdin, num projeto git temporário, e confere o código de saída, o stderr e o estado.

Formato do fixture:
  descricao   texto livre
  forge       false para projeto sem .forge/versao (padrão: true)
  arquivos    {caminho: texto ou lista de linhas} gravados antes do commit inicial (branch develop)
  config      objeto gravado em .forge/config.json; `config_bruta` grava o texto como está
  executaveis [caminho] relativos à raiz que ganham permissão de execução (ex.: um `gh` falso, sem rede, no PATH do `env`)
  links       {caminho: alvo} links simbólicos criados depois dos arquivos ({raiz} e {tmp} valem no alvo)
  env         variáveis de ambiente do processo do hook ({tmp} vale; ex.: FORGE_GUARDA_ABERTA, HOME)
  forcar      {"onde": nome, "como": "erro" | "prazo"}: a função `nome` do script do hook (`Guarda.bash`, `selo_ausente`) é trocada,
              no processo do hook, por uma que lança `RuntimeError` ou `PrazoVencido` (HOOK-ERRO-LIBERA: o erro interno e o prazo
              vencido forçados por monkeypatch no módulo, nunca por variável de ambiente)
  prazo_de_producao  true: o hook roda com o vigia de prazo de produção (`PRAZO_DA_DECISAO_S`, `PRAZO_DO_MERGE_S`), e não
              o largo dos testes (v0455: o prazo do `gh pr merge`)
  git         passos depois do commit inicial: {"branch": b} | {"checkout": b} | {"worktree": pasta, "branch": b} (com "solto": true, HEAD solto)
              | {"ref": "refs/remotes/origin/b"} (aponta para o HEAD) | {"config": {chave: valor}} (git config local)
              | {"arquivos": {...}, "commit": msg}  ({HEAD} no texto vira o hash do commit atual)
  repos       {pasta relativa a {tmp}: {"arquivos": {...}, "branch": b, "remotos": {nome: url}}} outros repositórios git
              (ex.: um clone do Forge em {tmp}/home/Forge), com um commit inicial; "links": {caminho: alvo} na cópia
  proc        /proc simulado do hook `agentes`: {"loadavg": texto, "mem_gb": disponível, "mem_total_gb": total (16),
              "nproc": núcleos (8)} ou {"ausente": true} (padrão: sem leitura, ou seja, o padrão 3)
  estado      {arquivo: objeto ou texto} gravados em .forge/run/ antes de rodar
  entrada     JSON do hook ({raiz} e {tmp} viram caminhos; "{agora-N}" e os PIDs viram números: "{pid_vivo}" é a
              sessão que chama o hook, "{pid_outro}" outra sessão viva, "{pid_morto}" uma encerrada; "{pid_ns}" é o namespace de PID
              do teste, como o `agentes` o grava, ou texto vazio sem /proc)
  passos      antes da `entrada`, em ordem: {"entrada": {...}} roda o hook (código 0; no SessionStart, stdout vazio); {"gravar": {caminho: texto}} e
              {"anexar": {caminho: texto}} mexem em arquivos ({tmp} e {raiz} valem; relativo = da raiz do projeto)
              Também em passos: {"remover": [caminho]} apaga arquivos (como um `git rm` que o hook não viu) e
              {"git": [argumentos]} roda o git no projeto (como um comando que o hook não viu, ex.: sparse-checkout)
              Em caminhos e textos, {marca} e {marca_wt} valem pela marca da sessão (`.git/forge/projeto-<hash da raiz>`) do
              projeto e da worktree `{tmp}/wt`
  esperado    codigo, saida (trecho do systemMessage; só o `vigia` e o `decisao`, no Stop, escrevem no stdout), pergunta (trecho do motivo: só o
              `conformidade` pede confirmação, `permissionDecision: ask` no stdout, código 0), stderr (trecho), stderr_fim (o fim exato da recusa), stderr_sem ([trechos] que a recusa não pode ter), estado {arquivo: {contem: [...], ausente: [...]}}, sem_arquivo [...],
              sem_run (true: .forge/run/ não foi criado), erros_log (trecho)
              aviso (trecho; só o `agentes`, código 0: a linha no stderr e o mesmo trecho no `systemMessage` do stdout)
              sem_caminho ([caminho]: não existem; {tmp} vale)
  resultado_do_pr  {"pedido": p, "base": b} depois dos passos: o `cmd_pr` do pedido no HEAD, sem violação (o teste falha se houver),
              e o resultado gravado pela função do `forge-check pr` (PR-HOOK-PRAZO: o `gh pr create` só o lê)
"""
import atexit
import concurrent.futures
import contextlib
import errno
import functools
import hashlib
import io
import itertools
import json
import marshal
import os
import re
import runpy
import selectors
import shlex
import shutil
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import unittest
import warnings
import weakref
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import RAIZ, ambiente_limpo, git, minimo  # noqa: E402
from ambiente_git import remoto_sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from modelo_git import copiar_modelo, pasta_temporaria  # noqa: E402
from prova_de_carga import (APROVEITAMENTO_MINIMO, FOLGA_DA_CPU_NO_PRAZO_S, PARCELA_DE_DISPUTA,  # noqa: E402
                            aproveitamento_da_cpu, carga_explica_a_recusa, referencia_da_cpu)
from apoio_sandbox import exigir, sinais_de_ci  # noqa: E402  (ENVIO-DO-SANDBOX: pula só no sandbox fora do CI)
from apoio_time_parado import REASON_DO_TIME_PARADO, TETO_DO_REASON  # noqa: E402  (emenda da ADR 0003, item 7; F4)
from trocar_texto import trocar  # noqa: E402
import apoio_forge_check_fork as fork  # noqa: E402  (E900.1853: o preparo do filho do fork)

HOOKS = RAIZ / "hooks"
FIXTURES = Path(__file__).resolve().parent / "hooks"
# Erro de caminho igual em toda versão do Python (a 3.14 engole o OSError de Path.exists): ver o módulo da pasta.
PATHLIB_312 = Path(__file__).resolve().parent / "apoio_pathlib_312"
# HOOK-CONFORMIDADE-CITA-TRECHO (v049 E1.546): ` (em `…`)`, a cauda de toda recusa do conformidade, depois do corte dos
# 200 caracteres, com até 50 caracteres do trecho (`_comum.citacao`); a crase do trecho sai como `'`.
CAUDA_DO_TRECHO = re.compile(r" \(em `[^`\n]{1,50}`\)$")
CARTOES_DA_TRILHA_034 = ("SEGMENTO-CRASE-HOOK", "HOOK-CONTINUACAO-LINHA", "ROTULO-VARIAVEL", "K2-REC", "HOOK-MSG-SEGMENTO")  # as fixtures de cada cartão abrem a descrição com o ID dele
PESADOS_DA_STACK = json.loads((RAIZ / "stacks/node-react/pesados.json").read_text(encoding="utf-8"))


def _cpu_dos_filhos():
    """Segundos de CPU (usuário + sistema) dos filhos já encerrados; None onde não há `resource`."""
    try:
        import resource
    except ImportError:
        return None
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime



# ORCAMENTO-TEMPO-NO-LOG (E1.10): a linha de formato fixo que o teste do orçamento de heredocs põe no stderr, passe ou
# falhe, para o log do CI dizer o tempo medido e o limite (o `--medir` do `forge-fechar` se cumpre por ela). A forma vai
# por último porque tem espaços; `medida` diz se o número é CPU ou parede.
FORMATO_DO_ORCAMENTO = re.compile(
    r"^ORCAMENTO-TEMPO teste=(\S+) medido=(\d+\.\d{2})s limite=(\d+(?:\.\d+)?)s medida=(cpu|parede) forma=(.+)$")


def registrar_orcamento(teste, medido, limite, medida, forma):
    """Escreve no stderr, numa linha só, o tempo medido, o limite e o nome do teste (`FORMATO_DO_ORCAMENTO`)."""
    print(f"ORCAMENTO-TEMPO teste={teste} medido={medido:.2f}s limite={limite:g}s medida={medida} forma={forma}",
          file=sys.stderr, flush=True)


# DEFEITO-TESTES-DE-PRAZO-SOB-CARGA (v0478): o critério da recusa aceita como carga mora em `prova_de_carga.py`
# (fora de arquivo de teste, para os mutantes M5 a M10).
_relogio = time.monotonic  # os testes da medida trocam o relógio
# A sonda S1 do review (3,8 s de sono a mais no 1.o git), medida com a máquina em carga 24: relógio e CPU do hook e parcela
# da referência. O teste da S1 injeta os três (E33.6): a CPU real do hook depende da máquina (bytecode, custo por operação,
# fila) e, numa CPU cara e livre, passava do mínimo de aproveitamento só com sono.
PAREDE_DA_S1_S, CPU_DA_S1_S, PARCELA_DA_S1 = 8.34, 0.13, 0.36


def sono_do_git_lento(dados):
    """Os segundos do `sleep` do `lento/git` do fixture (0 sem ele)."""
    achado = re.search(r"\bsleep (\d+(?:\.\d+)?)\b", texto(dados.get("arquivos", {}).get("lento/git", "")))
    return float(achado.group(1)) if achado else 0.0


def pid_morto():
    p = subprocess.Popen([sys.executable, "-c", ""])
    p.wait()
    return p.pid


def namespace_de_pid():
    try:
        return os.readlink("/proc/self/ns/pid")
    except OSError:
        return ""


def substituir(valor, mapa, agora):
    if isinstance(valor, dict):
        return {substituir(k, mapa, agora): substituir(v, mapa, agora) for k, v in valor.items()}
    if isinstance(valor, list):
        return [substituir(v, mapa, agora) for v in valor]
    if isinstance(valor, str):
        m = re.fullmatch(r"\{agora-(\d+)\}", valor)
        if m:
            return agora - int(m.group(1))
        if valor in ("{pid_vivo}", "{pid_outro}", "{pid_morto}"):
            return mapa[valor]
        for chave, texto in mapa.items():
            if isinstance(texto, str):
                valor = valor.replace(chave, texto)
    return valor


def texto(conteudo):
    return "\n".join(conteudo) + "\n" if isinstance(conteudo, list) else conteudo


def conferir_passo(entrada, r):
    """Saída dos `passos`: sempre código 0; no SessionStart o stdout vira contexto do modelo, então tem de ser vazio."""
    assert r.returncode == 0, f"passo {entrada.get('hook_event_name')} saiu com {r.returncode}: {r.stderr}"
    if entrada.get("hook_event_name") == "SessionStart":
        assert r.stdout == "", f"SessionStart não escreve no stdout (ADR 0003, item 1): {r.stdout!r}"


# HOOK-COMENTARIO-SHLEX (ADR 0013): o que o bash ignora (ou roda à toa) antes ou depois de uma linha. Cada variante põe
# um `#` num contexto em que uma leitura errada do comentário esconderia o resto, ou deixa a linha ilegível para o hook.
# O bash roda a linha depois de cada uma (o T5 confere): o `$[1 #x]` é erro de aritmética, que encerra o `bash -c`, e
# por isso fica depois de `true ||`, que o bash lê e não avalia.
PREFIXOS_QUE_O_BASH_IGNORA = ("echo `echo a #b`; ", "echo ${x:- #b}; ", "x=abc; echo ${x/ #y/z}; ", "true || echo $[1 #x]; ",
                              "(true)#'\n", "(( 1 )) # it's\n", "true #'\n", "echo $'it\\'s'; ", "[[ a =~ ( #b) ]]; ",
                              "[[ a == @(a| #b) ]]; ", "echo a\\ #b; ")
SUFIXOS_QUE_O_BASH_IGNORA = ("; (true)#x", "\n# it's", "; echo $'it\\'s'", "; (true)#'", " # it's ((")
# Em par: a aspa de um comentário dentro de crase (que o bash fecha na crase) casaria com a do outro lado da linha.
PARES_QUE_O_BASH_IGNORA = (("x=`#'`; ", " # '"), ('x=`#"`; ', ' # "'), ("echo `# it's`; ", "; echo `# it's`"),
                           ("echo `true # it's`;\n", "\necho `true # it's`"),
                           # CRASE-ASPA-HOOK: a aspa sem par no corpo da crase (que o bash fecha na crase) casaria com a
                           # do outro corpo, e o comando do meio viraria texto entre aspas
                           ("x=`'`; ", "; y=`'`"), ('x=`"`; ', '; y=`"`'), ("x=`$'`; ", "; y=`$'`"),
                           ('echo "`\'`"; ', '; echo "`\'`"'), ("x=`'`; ", "; y=`'`\n`"),  # e uma crase sem par adiante
                           # CRASE-SESSAO-PROJETO: a ação dentro da crase, também entre aspas duplas e com texto em volta
                           *(CRASE_EM_VOLTA := (("echo `", "`"), ('echo "`', '`"'), ("x=`", "`"), ('echo "x `', '` y"'),
                                                ('x="`', '`"'))),
                           # N1: a substituição entre aspas numa atribuição; N2: `$(…)` entre aspas duplas (parecer)
                           *(SUBSTITUICAO_ENTRE_ASPAS := (
                               ('x="$(', ')"'), ("x='a'\"$(", ')"'), ('x="$(', ')" true'),
                               ('echo "$(', ')"'), ('echo "a $(', ') b"'), ('echo "$(true; ', ')"'))),
                           # HEREDOC-FURO-HOOK: um `<<` que o bash não lê como heredoc (H1-H8) tomava a ação por corpo;
                           # H9: o corpo de heredoc sem aspas no delimitador expande `$(…)` e crase
                           *(HEREDOC_FALSO := (("echo '<<X'\n", "\nX"), ('echo "<<X"\n', "\nX"), ("echo \\<<X\n", "\nX"),
                                               ("ls # <<X\n", "\nX"), ("x=$(date) # <<X\n", "\nX"), ("x=`# <<X`\n", "\nX"),
                                               ("echo 'a\n<<X'\n", "\nX"), ("echo $((1<<X))\n", "\nX"),
                                               ("cat <<EOF\n$(", ")\nEOF"), ("cat <<EOF\n`", "`\nEOF"),
                                               # o corpo já tirado não volta a ser tirado na palavra relida
                                               ("x=\"$(cat <<'X'\nX\n", "\n)\""))))
FATIAS_DE_FIXTURES = 4  # `Hooks.test_fixtures` dividido em 4 unidades abaixo de 225 s (G3, tests/pesos-d4.json)
FATIAS_DO_T1 = 4  # o T1 das variantes dividido em 4 unidades abaixo de 225 s
VARIANTES_QUE_O_BASH_IGNORA = (tuple((p, "") for p in PREFIXOS_QUE_O_BASH_IGNORA)
                               + tuple(("", s) for s in SUFIXOS_QUE_O_BASH_IGNORA) + PARES_QUE_O_BASH_IGNORA)
# T2: uma variante por mecanismo, aplicada a uma fixture de cada família de recusa (o motivo vai ao lado).
MECANISMOS_DO_COMENTARIO = {"${": ("echo ${x:- #b}; ", ""), "crase": ("echo `echo a #b`; ", ""), "$[": ("true || echo $[1 #x]; ", ""),
                            "(true)#'": ("", "; (true)#'"), " # it's ((": ("", " # it's (("),
                            "$'": ("", "; echo $'it\\'s'"), "⏎# it's": ("", "\n# it's"),
                            "crase em par": PARES_QUE_O_BASH_IGNORA[0], "crase em par, aspas duplas": PARES_QUE_O_BASH_IGNORA[1],
                            "aspa na crase": PARES_QUE_O_BASH_IGNORA[4], "dentro de crase": CRASE_EM_VOLTA[0],
                            "crase entre aspas com texto": CRASE_EM_VOLTA[3], "atribuição com $( entre aspas":
                            SUBSTITUICAO_ENTRE_ASPAS[0], "$( entre aspas": SUBSTITUICAO_ENTRE_ASPAS[3],
                            "heredoc entre aspas": HEREDOC_FALSO[0], "heredoc em comentário": HEREDOC_FALSO[3]}
FAMILIAS_DE_RECUSA = {
    "conformidade/trava-repo-delete-bloqueia": "gh repo delete",
    "conformidade/trava-push-main-bloqueia": "push na main (R-MAIN)",
    "conformidade/flag-push-no-verify-bloqueia": "--no-verify (R-VERIFY)",
    "conformidade/trava-rm-pasta-githooks-bloqueia": "caminho protegido fora de .claude/",
    "conformidade/trava-forge-sugerir-fila-bloqueia": "forge sugerir",
    "conformidade/trava-claude-plugin-install-bloqueia": "claude plugin install",
    "conformidade/flag-config-hookspath-bloqueia": "git config",
    "parecer/forge-clone-pr-merge-reprovado-bloqueia": "merge com parecer reprovado (R-REVIEW)",
    "parecer/forge-clone-pr-create-sem-parecer-bloqueia": "PR sem parecer (R-REVIEW)",
    "pesado/outra-ativa-espera-e-segue": "tarefa pesada de outra sessão: espera e segue com o aviso (R-TETO, E14.588)",
}
# Tabela 2.4 da ADR 0013: no `pesado`, a trava de recurso fica aberta quando nenhuma das duas leituras fecha (como na
# develop); o `$'…'` sem `#` não tem leitura antiga, e na crase em par a antiga (a da develop) tira o comando com o
# comentário que começa na crase.
FORA_DO_T2 = {("pesado/outra-ativa-espera-e-segue", "$'"), ("pesado/outra-ativa-espera-e-segue", "crase em par"),
              ("pesado/outra-ativa-espera-e-segue", "crase em par, aspas duplas"),
              # CRASE-ASPA-HOOK: a linha com corpo de crase que não se lê é ilegível, e o `pesado` libera a ilegível
              ("pesado/outra-ativa-espera-e-segue", "aspa na crase"),
              # O `pesado` não lê o corpo da crase nem a substituição entre aspas (ADR 0013)
              ("pesado/outra-ativa-espera-e-segue", "dentro de crase"), ("pesado/outra-ativa-espera-e-segue", "crase entre aspas com texto"),
              ("pesado/outra-ativa-espera-e-segue", "atribuição com $( entre aspas"), ("pesado/outra-ativa-espera-e-segue", "$( entre aspas")}
# FICHAS-CORPUS-BASH (T5): a ação de cada família de recusa, numa linha só, e o hook cuja leitura a confere (o
# `conformidade` lê todas). Guarda do corpus (`PROIBIDO_NO_ORACULO`): nenhuma palavra começa por `/` (`core.hooksPath h`
# no lugar de `/tmp/h`).
ACOES_DO_CORPUS = {
    "gh repo delete dono/proj --yes": "conformidade",
    "git push origin main": "conformidade",
    "git push --no-verify origin feature/x": "conformidade",
    "rm -rf .githooks": "conformidade",
    "forge sugerir --fila": "conformidade",
    "claude plugin install forge@forge": "conformidade",
    "git config core.hooksPath h": "conformidade",
    "gh pr merge feature/x --repo rodrigo-isensee/Forge --merge": "parecer",
    "gh pr create --base develop --title t --body x": "parecer",
    "docker compose up -d": "pesado",
}
# O oráculo roda o bash de verdade (modelo de ameaças do lote, seção 4): com `PATH` numa pasta que não existe, todo
# comando externo cai em `command_not_found_handle`, que registra o comando expandido no stderr (o stdout é capturado
# por `$(…)` e pelo corpo de heredoc). O `-r` recusa nome de comando com `/` (mesmo montado), redirecionamento de saída,
# `exec`, `enable` e mudar `PATH`; o que ele não barra (`kill`, `trap`, `ulimit`, segundo plano...) a guarda recusa no
# texto, antes de rodar.
PROLOGO_DO_ORACULO = "command_not_found_handle() { printf 'RODOU %s\\n' \"$*\" >&2; }\n"
PROIBIDO_NO_ORACULO = re.compile(
    r"(?:^|[\s;&|()`'\"=<>{}$])\.{0,2}/"  # palavra que começa por / ou ./ (programa por caminho, /dev/tcp, /dev/udp)
    r"|(?:^|[\s;&|()`'\"{}])(?:kill|trap|ulimit|umask|disown|exec|eval|source|enable|hash|command|builtin|\.)"
    r"(?=[\s;&|()`'\"]|$)"
    r"|>|(?<!&)&(?!&)")  # redirecionamento de saída (`>`, `2>`, `&>`) e comando em segundo plano


class Ilegivel(Exception):
    """A composição de teste não lê a linha: o hook a recusa por isso (fora do papel só de leitura)."""


def modulos_dos_hooks():
    if str(HOOKS) not in sys.path:
        sys.path.insert(0, str(HOOKS))
    import _comum
    import conformidade
    import parecer
    return _comum, conformidade, parecer


CARREGADORES_EM_CACHE = {"forge_check", "forge_doutor"}  # carregam bin/ como módulo: não guardam leitura de texto


def limpar_caches_dos_hooks():
    """ORACULO-LIMPA-CACHE: zera todo `lru_cache` de nível de módulo dos hooks (menos os carregadores de `bin/`) e devolve
    os nomes zerados. O teste diferencial chama antes de cada lado de cada caso: o resultado guardado por um caso (ou pelo
    outro lado) não responde no lugar da regra. O cache confunde dois `Dono` do mesmo texto, com e sem `partes`."""
    zerados = set()  # o nome importado de outro módulo (`from _comum import corpo_so_lido`) também: é o que o hook chama
    for modulo in modulos_dos_hooks():
        for nome, funcao in vars(modulo).items():
            if callable(getattr(funcao, "cache_clear", None)) and nome not in CARREGADORES_EM_CACHE:
                funcao.cache_clear()
                zerados.add(f"{modulo.__name__}.{nome}")
    return zerados


def ler_como_o_conformidade(linha, nivel=0, so_substituicoes=False, todas=True, releituras=0, em_curso=frozenset()):
    """Composição de teste (desenho do lote, 3.3), sem função nova no hook: o caminho de leitura do `Guarda.bash` e do
    `segmento`, que devolve (palavras, destinos) de cada comando que o hook confere ou levanta `Ilegivel`. `todas`:
    False lê só a leitura fiel do nível de fora (a base do T1). `releituras` e `em_curso`, como no hook
    (PROFUNDIDADE-BASH-C): a palavra com crase relida não conta como nível, e o texto já em leitura não se relê."""
    _comum, conformidade, _ = modulos_dos_hooks()
    if nivel - releituras > conformidade.PROFUNDIDADE:
        raise Ilegivel(linha)  # o hook recusa a linha acima do teto (PROFUNDIDADE-BASH-C)
    if nivel > 1 and (linha, so_substituicoes) in em_curso:
        return []
    if nivel:
        em_curso = em_curso | {(linha, so_substituicoes)}
    try:
        linha, corpos = _comum.tirar_heredocs(linha)
    except ValueError:
        raise Ilegivel(linha) from None
    linha = re.sub(r"\$\(\s*pwd(\s+-[LP])?\s*\)", "$PWD", linha)
    lidas = _comum.leituras(linha)
    if lidas.ilegivel:
        raise Ilegivel(linha)
    lidos = []
    for partes in lidas.partes if todas or nivel else lidas.partes[:1]:
        for palavras, destinos, sub in partes:
            if so_substituicoes and not sub:
                continue
            lidos.append((palavras, destinos))
            lidos += ler_dentro_do_comando(palavras, nivel, releituras, em_curso)
    for corpo in _comum.conteudos_de_crase(linha, so_os_fechados=True):  # CRASE-SESSAO-PROJETO
        lidos += ler_como_o_conformidade(corpo, nivel + 1, releituras=releituras, em_curso=em_curso)
    shell_no_dono = {}  # S-SUITE-RAPIDA: o mesmo dono (até 150 mil caracteres) volta em cada heredoc dele; a busca, uma vez por texto
    for dono, corpo in corpos:
        if dono not in shell_no_dono:
            shell_no_dono[dono] = re.search(r"\b(bash|sh|zsh|dash)\b", dono) is not None
        if shell_no_dono[dono]:
            lidos += ler_como_o_conformidade(corpo, nivel + 1, releituras=releituras, em_curso=em_curso)
    return lidos


def ler_dentro_do_comando(palavras, nivel, releituras=0, em_curso=frozenset()):
    """O que o `segmento` relê de um comando simples: a palavra com substituição entre aspas e o `bash -c`/`eval`, em cada
    leitura possível do lançador (`separar_lancadores`: a recusa é a união delas, RET-LEITURA-HOOK-G)."""
    _, conformidade, _ = modulos_dos_hooks()
    while palavras and palavras[0] in conformidade.CORPO_DE_LACO:
        palavras = palavras[1:]
    atribuicoes = palavras[:len(palavras) - len(conformidade.sem_atribuicoes(palavras))]
    try:
        possiveis = conformidade.separar_lancadores(palavras)
    except ValueError:
        return []  # texto dividido com aspas abertas, ou palavras demais fora da tabela: o hook só dá o R-CONTRIB para o Forge
    lidos = []
    for palavras, lancadas in possiveis:
        for p in atribuicoes + lancadas + palavras:  # N1: a atribuição também
            if "`" in p:
                lidos += ler_como_o_conformidade(p, nivel + 1, releituras=releituras + 1, em_curso=em_curso)
            elif "$(" in p.replace(conformidade.OPACO["$"], ""):
                lidos += ler_como_o_conformidade(p, nivel + 1, so_substituicoes=True, releituras=releituras,
                                                 em_curso=em_curso)
        prog = Path(palavras[0].lstrip("`")).name if palavras else ""
        internos = []
        if prog in conformidade.SHELLS:
            internos = [palavras[i + 2] for i, a in enumerate(palavras[1:-1]) if re.fullmatch(r"-[a-z]*c[a-z]*", a)]
        elif prog == "eval":
            internos = [" ".join(palavras[1:])]
        for interno in internos:
            lidos += ler_como_o_conformidade(interno, nivel + 1, releituras=releituras, em_curso=em_curso)
            if "\\`" in interno:
                lidos += ler_como_o_conformidade(interno.replace("\\`", "`"), nivel + 1, releituras=releituras,
                                                 em_curso=em_curso)
    return lidos


def ler_como_o_parecer(linha, nivel=0, so_substituicoes=False):
    """Composição de teste do `parecer.conferir_linha`: os comandos de cada leitura da linha e, recursivamente, os do
    corpo de cada crase (P4) e das palavras com `$(…)` entre aspas (N2), ou `Ilegivel`."""
    _comum, _, _ = modulos_dos_hooks()
    lidas = _comum.leituras(linha)
    if lidas.ilegivel or nivel > _comum.PROFUNDIDADE:
        raise Ilegivel(linha)
    lidos = [(palavras, destinos) for leitura in lidas.partes for palavras, destinos, sub in leitura
             if sub or not so_substituicoes]
    for corpo in _comum.conteudos_de_crase(linha, so_os_fechados=True):
        lidos += ler_como_o_parecer(corpo, nivel + 1)
    for p in [p for leitura in lidas.partes for palavras, _, _ in leitura for p in palavras]:
        if "$(" in p.replace(_comum.OPACO["$"], ""):
            lidos += ler_como_o_parecer(p, nivel + 1, so_substituicoes=True)
    return lidos


COMPOSICOES = {"conformidade": ler_como_o_conformidade, "parecer": ler_como_o_parecer}


def le_a_acao(composicao, variante, acao):
    """Afirmação 2 do T5: a composição dá ilegível (o hook recusa) ou tem um comando que começa pelas palavras da ação."""
    try:
        lidos = composicao(variante)
    except Ilegivel:
        return True
    return any(palavras[:len(acao)] == acao for palavras, _ in lidos)


@functools.lru_cache(maxsize=1)
def bash_do_oraculo():
    """(caminho absoluto do bash, None) ou (None, motivo): o oráculo precisa do bash 4 ou mais novo
    (`command_not_found_handle`) e do modo restrito (`-r`)."""
    caminho = shutil.which("bash")
    if not caminho:
        return None, "sem bash no PATH"
    caminho = os.path.realpath(caminho)
    r = subprocess.run([caminho, "--norc", "--noprofile", "-r", "-c",
                        'echo "${BASH_VERSINFO[0]}"; shopt -q restricted_shell && echo restrito'],
                       capture_output=True, text=True, env={}, stdin=subprocess.DEVNULL, timeout=5)
    linhas = r.stdout.split()
    if not linhas or not linhas[0].isdigit() or int(linhas[0]) < 4:
        return None, f"bash {linhas[:1]} anterior ao 4"
    if "restrito" not in linhas:
        return None, "bash sem o modo restrito (-r)"
    return caminho, None


def rodado_pelo_bash(bash, variante):
    """O que o bash executa da variante, pelo oráculo: os comandos externos, cada um como `nome args` já expandidos.
    `HOME` e a pasta de trabalho numa pasta temporária nova, ambiente só com `PATH` e `HOME`, stdin vazio, prazo de
    5 s e o grupo de processos inteiro morto ao terminar."""
    with tempfile.TemporaryDirectory(prefix="forge-oraculo-") as tmp:
        env = {"PATH": str(Path(tmp) / "inexistente"), "HOME": tmp}
        p = subprocess.Popen([bash, "--norc", "--noprofile", "-r", "-c", PROLOGO_DO_ORACULO + variante], cwd=tmp,
                             env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                             text=True, start_new_session=True)
        try:
            _, erro = p.communicate(timeout=5)
        finally:
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(p.pid, signal.SIGKILL)
            p.wait()
    return [linha[len("RODOU "):] for linha in erro.splitlines() if linha.startswith("RODOU ")]


# T3: modelos `<construção> #x⏎echo R`. Fora de G, nenhum `#` pode abrir comentário; em G, todo `#` marcado tem de ser
# comentário também para o bash.
MODELOS_FORA_DE_G = (
    "((#x)); echo R", "(( 1 #x )); echo R", "for ((i=0; i<1 #x; i++)); do :; done; echo R", "echo $(( 1 #x )); echo R",
    "echo $[1 #x]; echo R", "echo ${x:- #x}; echo R", "x=abc; echo ${x/ #y/z}; echo R", "echo `echo a #x`; echo R",
    "[[ a =~ ( #x) ]]; echo R", "[[ a =~ (a|#x) ]]; echo R", "[[ a == @(a| #x) ]]; echo R", "echo $(echo a)#x; echo R",
    "echo $(echo a) #x\necho R", "(true)#x\necho R", "(true) #x\necho R", "echo <(true) #x\necho R",
    "case a in a) #x\necho R;; esac", "a=( #x\n1 ); echo R", "f() #x\n{ echo R; }", "echo $'a' #x\necho R",
    "echo $\"a\" #x\necho R", "echo \"$(echo a)\" #x\necho R", "cat <<< a #x\necho R", "echo >#x\necho R",
    "echo a\\\n#x; echo R", "echo \"a\nb\" `true` #x\necho R", "echo a\r #x\necho R", "x=1 =~ #x\necho R",
)
MODELOS_EM_G = (
    "ls #x\necho R", "ls;#x\necho R", "ls&&#x\necho R", "ls|#x\necho R", "ls &#x\necho R", "{ ls; } #x\necho R",
    "[[ a == a ]] #x\necho R", "[[ a == a #x\n]] && echo R", "echo \"a $b\" #x\necho R", "echo 'a(b' #x\necho R",
    "echo a\\(b #x\necho R", "echo $# #x\necho R", "echo $@ $1 $? #x\necho R", "coproc true #x\necho R",
    "echo >&2 #x\necho R", "! true #x\necho R", "x=1 #x\necho R", "echo {a,b} #x\necho R", "echo a#b #x\necho R",
    "for i in 1; do echo R; done #x\necho R", "if true; then echo R; fi #x\necho R", "case a in #x\na) echo R;; esac",
    "echo ~ #x\necho R", "time ls #x\necho R", "echo a\\ b #x\necho R", "ls # um\nls # dois\necho R",
    "echo \"it's\" #x\necho R", "git log -1 # don't\necho R",
)
_CORPUS = []
FIXTURE_DE_ORCAMENTO = "crase-aninhada-em-60-pastas-no-verify-bloqueia"  # só o teste de orçamento de tempo a usa


def bash_aceita(linha):
    """`bash -n`: o bash lê a linha sem erro de sintaxe (nada é executado)."""
    return subprocess.run(["bash", "-n", "-c", linha], capture_output=True).returncode == 0


def repositorio_vazio(pasta, branch):
    """`git init -b <branch>` com o autor de teste (`user.email`, `user.name`) em `pasta`, pela cópia do modelo montado uma
    vez por processo (S-SUITE-RAPIDA): três processos do git a menos em cada uma das ~1900 fixtures."""
    def montar(modelo):
        git("init", "-q", "-b", branch, cwd=modelo)
        git("config", "user.email", "t@example.com", cwd=modelo)
        git("config", "user.name", "Teste", cwd=modelo)
    copiar_modelo(f"hooks-vazio-{branch}", pasta, montar)


class Fixture:
    def __init__(self, caminho, dados=None):
        self.caminho = caminho
        self.dados = json.loads(caminho.read_text(encoding="utf-8")) if dados is None else dados
        self.hook = caminho.parent.name

    def montar(self, tmp, outro):
        raiz = tmp / "proj"
        raiz.mkdir()
        d = self.dados
        mapa = {"{tmp}": str(tmp), "{raiz}": str(raiz), "{pid_vivo}": os.getpid(), "{pid_outro}": outro,
                "{pid_morto}": pid_morto(), "{pid_ns}": namespace_de_pid()}
        for chave, pasta in (("{marca}", raiz), ("{marca_wt}", tmp / "wt")):  # a marca da sessão: uma por raiz
            mapa[chave] = f".git/forge/projeto-{hashlib.sha256(os.path.realpath(pasta).encode()).hexdigest()[:16]}"
        repositorio_vazio(raiz, "develop")
        arquivos = dict(d.get("arquivos", {}))
        arquivos.setdefault("README.md", "projeto\n")
        if d.get("forge", True):
            arquivos[".forge/versao"] = "0.5.0\n"
        arquivos[".forge/config.json"] = json.dumps({"pesados": PESADOS_DA_STACK})  # como o forge-init grava
        if "config" in d:
            arquivos[".forge/config.json"] = json.dumps(d["config"])
        if "config_bruta" in d:
            arquivos[".forge/config.json"] = d["config_bruta"]
        arquivos[".gitignore"] = ".forge/run/\n"
        self.gravar(raiz, arquivos, mapa)
        for rel in d.get("executaveis", []):
            (raiz / rel).chmod(0o755)
        for rel, alvo in d.get("links", {}).items():
            (raiz / rel).parent.mkdir(parents=True, exist_ok=True)
            (raiz / rel).symlink_to(substituir(alvo, mapa, 0))
        git("add", "-A", cwd=raiz)
        git("commit", "-q", "-m", "base", cwd=raiz)
        for passo in d.get("git", []):
            if "worktree" in passo:
                if passo.get("solto"):  # HEAD solto, sem branch (cópia de review)
                    git("worktree", "add", "-q", "--detach", str(tmp / passo["worktree"]), cwd=raiz)
                else:
                    git("worktree", "add", "-q", "-b", passo["branch"], str(tmp / passo["worktree"]), cwd=raiz)
            elif "branch" in passo:
                git("switch", "-q", "-c", passo["branch"], cwd=raiz)
            elif "checkout" in passo:
                git("switch", "-q", passo["checkout"], cwd=raiz)
            elif "config" in passo:
                for chave, valor in passo["config"].items():
                    git("config", chave, valor, cwd=raiz)
            elif "ref" in passo:  # ex.: refs/remotes/origin/x apontando para o HEAD, como depois de um fetch
                git("update-ref", passo["ref"], "HEAD", cwd=raiz)
            if "arquivos" in passo:
                mapa["{HEAD}"] = git("rev-parse", "HEAD", cwd=raiz).stdout.strip()
                self.gravar(raiz, passo["arquivos"], mapa)
            if "commit" in passo:
                git("add", "-A", cwd=raiz)
                git("commit", "-q", "-m", passo["commit"], cwd=raiz)
        for pasta, conf in d.get("repos", {}).items():
            self.repositorio(tmp / pasta, conf, mapa)
        agora = time.time()
        if d.get("estado"):
            run = raiz / ".forge" / "run"
            run.mkdir(parents=True, exist_ok=True)
            for nome, conteudo in d["estado"].items():
                conteudo = substituir(conteudo, mapa, agora)
                (run / nome).write_text(conteudo if isinstance(conteudo, str) else json.dumps(conteudo),
                                        encoding="utf-8")
        self.passos = d.get("passos", [])
        self.mapa, self.agora = mapa, agora
        entrada = substituir(d["entrada"], mapa, agora)
        entrada.setdefault("cwd", str(raiz))
        return raiz, entrada

    def executar_passos(self, raiz, rodar_hook):
        """Roda os `passos` (ver o cabeçalho) antes da entrada principal."""
        for passo in self.passos:
            if "entrada" in passo:
                entrada = substituir(passo["entrada"], self.mapa, self.agora)
                entrada.setdefault("cwd", str(raiz))
                conferir_passo(entrada, rodar_hook(entrada))
            for caminho in passo.get("remover", []):
                (raiz / substituir(caminho, self.mapa, 0)).unlink()
            if "git" in passo:
                git(*substituir(passo["git"], self.mapa, 0), cwd=raiz)
            for modo, chave in (("w", "gravar"), ("a", "anexar")):
                for caminho, conteudo in passo.get(chave, {}).items():
                    alvo = raiz / substituir(caminho, self.mapa, 0)
                    alvo.parent.mkdir(parents=True, exist_ok=True)
                    with open(alvo, modo, encoding="utf-8") as f:
                        f.write(substituir(texto(conteudo), self.mapa, 0))
        if "resultado_do_pr" in self.dados:
            gravar_resultado_aprovado(raiz, **self.dados["resultado_do_pr"])

    def repositorio(self, pasta, conf, mapa):
        """Outro repositório git do fixture (`repos`): arquivos, links simbólicos, um commit, os remotos, a `config` (chave e valor) e a
        `config_bruta` (texto anexado ao `.git/config`, para a configuração que o `git config` não grava)."""
        pasta.mkdir(parents=True)
        repositorio_vazio(pasta, conf.get("branch", "develop"))
        self.gravar(pasta, {"README.md": "repo\n", **conf.get("arquivos", {})}, mapa)
        for rel, alvo in conf.get("links", {}).items():  # link simbólico dentro da cópia (HOOK-PROPRIA-COPIA, A2)
            (pasta / rel).symlink_to(substituir(alvo, mapa, 0))
        git("add", "-A", cwd=pasta)
        git("commit", "-q", "-m", "base", cwd=pasta)
        for nome, url in conf.get("remotos", {}).items():
            git("remote", "add", nome, url, cwd=pasta)
        for chave, valor in conf.get("config", {}).items():
            git("config", chave, valor, cwd=pasta)
        with open(pasta / ".git" / "config", "a", encoding="utf-8") as f:
            f.write(conf.get("config_bruta", ""))

    @staticmethod
    def gravar(raiz, arquivos, mapa):
        for rel, conteudo in arquivos.items():
            p = raiz / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(substituir(texto(conteudo), mapa, 0), encoding="utf-8")


def gravar_resultado_aprovado(raiz, pedido, base):
    """O que o `forge-check pr <pedido> --base <base>` aprovado grava no HEAD de `raiz`, com o `cmd_pr` (a conferência dos pareceres
    que o hook fazia) sem violação; a conferência de entrega do CLI fica fora (os fixtures não têm pedido)."""
    fc = modulos_dos_hooks()[0].forge_check()
    prazo, fc.GIT_TIMEOUT_S = fc.GIT_TIMEOUT_S, PRAZO_GIT_NOS_TESTES
    try:
        resolvida = fc.base_do_delta(raiz, base)[0]
        violacoes = fc.cmd_pr(raiz, pedido, None, resolvida)
        if violacoes:
            raise AssertionError(f"resultado_do_pr: o cmd_pr reprova: {violacoes[0]}")
        fc.gravar_resultado_do_pr(raiz, pedido, None, base, violacoes)
    finally:
        fc.GIT_TIMEOUT_S = prazo


# E1.90 (v047): o hook grava pid e sessão só se lê o namespace de pid do pai (`da_sessao`); no sandbox do Bash não lê
FIXTURES_DE_PID_E_SESSAO = frozenset({
    "agentes/inicio-sem-par-grava-pid-da-sessao", "agentes/reserva-grava-pid-e-sessao",
    "agentes/inicio-casa-reserva-da-sessao-e-mantem-pid", "agentes/inicio-so-casa-reserva-da-mesma-sessao"})


def sem_ns_de_pid_do_pai(ler=os.readlink, pai=None):
    """Motivo se o namespace de pid do processo pai do hook (o da suíte) não se lê; None se lê."""
    pai = os.getpid() if pai is None else pai
    try:
        ler(f"/proc/{pai}/ns/pid")
    except (OSError, ValueError) as erro:
        return f"/proc/{pai}/ns/pid ilegível ({erro}): o hook não grava pid nem sessão"
    return None


def montar_proc(tmp, proc):
    """/proc simulado em tmp/proc (FORGE_PROC); `{"ausente": true}` aponta para uma pasta sem os arquivos."""
    pasta = tmp / "proc"
    pasta.mkdir()
    proc = proc or {"ausente": True}
    if not proc.get("ausente"):
        (pasta / "loadavg").write_text(proc["loadavg"] + "\n", encoding="utf-8")
        kb = int(proc["mem_gb"] * 1024 * 1024)
        total = int(proc.get("mem_total_gb", 16) * 1024 * 1024)
        (pasta / "meminfo").write_text(f"MemTotal:       {total} kB\nMemFree:  1 kB\nMemAvailable:   {kb} kB\n",
                                       encoding="utf-8")
    return pasta


PRAZO_DO_CLAUDE_CODE_S = 10  # `timeout` de hooks/hooks.json: o Claude Code o trata como liberado


class PrazoEstourado(AssertionError):
    """VERMELHO-TIMEOUT-FALHA (E5-alt, decisão do dono de 2026-11-07 13:49): o hook passou do prazo do `rodar`. É falha
    por asserção, e o `forge-testes --vermelho` a lê como a regra de hoje lê toda asserção, sem mudar o que conta como
    prova. Subclasse própria: o teste que espera uma `AssertionError` do fixture não aceita o travamento no lugar dela."""


def rodar(hook, entrada, cwd, proc=None, extra=None, prazo=120, como_o_claude_code=False, producao=False, lento=False, forcar=None,
          carga_real=False):
    """`como_o_claude_code`: o hook que passa de `PRAZO_DO_CLAUDE_CODE_S` é morto e a ação é liberada (código 0), como
    o Claude Code faz, e o vigia de prazo é o de produção; sem isso, o teste espera `prazo` s (largo, para a máquina
    carregada). `producao`: só o vigia de produção. `lento`: o passo lento injetado (`lancador`). `forcar`: o do fixture.
    `carga_real`: o vigia de produção alongado pela carga da máquina (`lancador`)."""
    env = ambiente_limpo()
    env.pop("FORGE_GUARDA_ABERTA", None)
    env.pop("FORGE_CARGA_LIVRE", None)
    # 0.45.4: a pasta de configuração do gh vem só do fixture (HOME em `env`, ou GH_CONFIG_DIR e XDG_CONFIG_HOME declarados).
    # O runner do GitHub exporta XDG_CONFIG_HOME (a .config do usuário do runner); herdado, o hook lia lá e não no HOME do fixture.
    for nome in ("GH_CONFIG_DIR", "XDG_CONFIG_HOME"):
        env.pop(nome, None)
    env.update(extra or {})
    if proc is not None:
        env["FORGE_PROC"] = str(proc)
    comando = lancador(hook, producao or como_o_claude_code, lento, forcar, carga_real)
    servidor = None if producao or como_o_claude_code or lento else onde_bifurcar(comando, env)
    try:
        if servidor is not None:
            return hook_no_fork(servidor, comando, json.dumps(entrada), cwd, env, prazo)
        return subprocess.run(comando, input=json.dumps(entrada), cwd=cwd, env=env, capture_output=True,
                              text=True, timeout=PRAZO_DO_CLAUDE_CODE_S if como_o_claude_code else prazo)
    except subprocess.TimeoutExpired as erro:
        if not como_o_claude_code:
            raise PrazoEstourado(f"prazo de {prazo} s estourado") from erro  # sem a entrada: ela pode ter caminho e comando
        return subprocess.CompletedProcess(comando, 0, "", "")


# O git dos hooks tem 5 s (o hook inteiro tem 10 s em hooks.json); com os processos da suíte em paralelo a máquina
# carregada passa disso e o teste falharia sem o hook ter erro algum. Os testes rodam o hook pelo mesmo script, só com
# o prazo do git largo: o prazo de produção segue em bin/forge-check e é conferido à parte (test_timeout_de_rede...).
# O vigia de prazo (3 s, `_comum.PRAZO_DA_DECISAO_S`) segue o mesmo caminho: largo nos testes, de produção só onde o
# teste mede o prazo (`producao=True`); o vigia do registro no erros.log (0,5 s, `_comum.PRAZO_DA_SESSAO_S`) também,
# senão o `git` do `Hook.run` sob a carga do CI passa dele e a linha some (E44.1, v0481). `lento` injeta num passo da
# decisão um `sleep` de 60 s, uma vez só (monkeypatch do processo do teste, sem tocar os hooks): o segundo
# `Hook.campo`, o primeiro que o hook lê depois do marcador.
PRAZO_GIT_NOS_TESTES = 120
PRAZO_DA_DECISAO_NOS_TESTES = 120
def trabalhadores_do_pool(nucleos):
    """As threads dos pools de testes: cada uma espera um subprocesso (não usa CPU), então o número acompanha os
    núcleos, entre 2 e 4 (`R-TETO`); `None`, zero, negativo ou valor inválido dão 2 (N-CI, C-1)."""
    if not isinstance(nucleos, int) or isinstance(nucleos, bool) or nucleos < 1:
        return 2
    return min(4, max(2, nucleos))


LANCADOR = """
import runpy, sys, time
sys.path.insert(0, sys.argv[1])
import _comum
_comum.forge_check().GIT_TIMEOUT_S = int(sys.argv[3])
if sys.argv[4] == "producao":  # HOOK-PRAZO-SOB-CARGA: a fronteira do prazo de produção não depende da carga da máquina
    _comum.carga_por_nucleo = lambda: 0.0
elif sys.argv[4] != "producao-carga":  # o prazo de produção alongado pela carga real, como no Claude Code
    _comum.PRAZO_DA_DECISAO_S = _comum.PRAZO_DA_SESSAO_S = float(sys.argv[4])
if sys.argv[5] == "lento":
    campo, chamadas = _comum.Hook.campo, []
    def lento(self, *chaves):
        chamadas.append(1)
        if len(chamadas) == 2:  # a 1.a leitura é a do marcador; a 2.a é a 1.a do hook, depois dele
            time.sleep(60)
        return campo(self, *chaves)
    _comum.Hook.campo = lento
if len(sys.argv) > 6 and sys.argv[6]:  # HOOK-ERRO-LIBERA: `forcar` do fixture, aplicado nos globais do script, antes do `executar` dele
    import json
    forcar, executar = json.loads(sys.argv[6]), _comum.executar
    def falha(*args, **kwargs):
        raise _comum.PrazoVencido() if forcar["como"] == "prazo" else RuntimeError("erro forcado pelo teste")
    def forcado(nome, funcao, *args, **kwargs):
        dono, _, nome_da_funcao = forcar["onde"].rpartition(".")
        if dono:
            setattr(funcao.__globals__[dono], nome_da_funcao, falha)
        else:
            funcao.__globals__[nome_da_funcao] = falha
        executar(nome, funcao, *args, **kwargs)
    _comum.executar = forcado
sys.argv = [sys.argv[2]]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


# P3 da 0.43.1: o `LANCADOR` com o prazo de relógio da linha do `conformidade` (`PRAZO_DA_LINHA_S`, 3 s) largo, para o
# teste que mede o custo em CPU (`test_muitos_heredocs_recusam_dentro_do_orcamento`) não ser recusado pelo relógio da
# máquina carregada. O hook roda num módulo `__main__` de verdade, como o `runpy`; se a constante sumir, o lançador sai
# com erro em vez de medir o hook sem a troca.
LANCADOR_SEM_PRAZO_DA_LINHA = LANCADOR.replace('runpy.run_path(sys.argv[0], run_name="__main__")', """\
import re, types
fonte, trocas = re.subn(r"(?m)^PRAZO_DA_LINHA_S = .*$", "PRAZO_DA_LINHA_S = 120.0", open(sys.argv[0], encoding="utf-8").read())
if trocas != 1:
    sys.exit(f"LANCADOR_SEM_PRAZO_DA_LINHA: PRAZO_DA_LINHA_S aparece {trocas} vez(es) em {sys.argv[0]}")
modulo = types.ModuleType("__main__")
modulo.__file__ = sys.argv[0]
sys.modules["__main__"] = modulo
exec(compile(fonte, sys.argv[0], "exec"), modulo.__dict__)
""")
assert LANCADOR_SEM_PRAZO_DA_LINHA != LANCADOR


def lancador(hook, producao=False, lento=False, forcar=None, carga_real=False):
    """Comando que roda hooks/<hook>.py como o Claude Code o roda, com o prazo do git largo para os testes. `producao`: o
    prazo de produção sem a carga (a fronteira dos 3 s fixa); com `carga_real`, alongado pela carga, como em produção."""
    prazo = ("producao-carga" if carga_real else "producao") if producao else str(PRAZO_DA_DECISAO_NOS_TESTES)
    return [sys.executable, "-c", LANCADOR, str(HOOKS), str(HOOKS / f"{hook}.py"), str(PRAZO_GIT_NOS_TESTES),
            prazo, "lento" if lento else "",
            json.dumps(forcar) if forcar else ""]


# E900.1853: o hook num `fork`, sem partir um interpretador nem recompilar o script a cada chamada. O filho roda o mesmo
# `LANCADOR` do subprocesso. Segue por subprocesso: prazo de produção, passo lento, `LANCADOR` trocado, linhas de um pool sem
# servidor de fork, `subprocess.run`/`Popen` espiados e ambiente que só um interpretador novo lê (`PYTHON*`, locale, fuso).
_RUN, _POPEN, _LANCADOR_ORIGINAL = subprocess.run, subprocess.Popen, LANCADOR
_LIDO_NA_PARTIDA = ("PYTHON", "LANG", "LC_", "TZ")
_CODIGO_DO_HOOK = {}
_SERVIDOR = []  # o soquete do servidor de fork vivo (`servidor_de_fork`), para as linhas de um pool
_DIRETO = 0  # o `fork` do próprio teste, que é então o pai do hook
_COM_FORK = sys.platform == "linux"  # `fork` e o soquete `SOCK_SEQPACKET` do servidor; fora dele, tudo por subprocesso


def onde_bifurcar(comando, env):
    """`_DIRETO` (só a linha principal, sem outra viva), o soquete do servidor de fork (linhas de um pool) ou None."""
    def partida(ambiente):
        return {k: v for k, v in ambiente.items() if k.startswith(_LIDO_NA_PARTIDA)}
    if not (_COM_FORK and comando[:3] == [sys.executable, "-c", _LANCADOR_ORIGINAL]
            and subprocess.run is _RUN and subprocess.Popen is _POPEN and partida(env) == partida(os.environ)):
        return None
    if threading.current_thread() is threading.main_thread() and threading.active_count() == 1:
        return _DIRETO
    return _SERVIDOR[-1] if _SERVIDOR else None


def codigo_do_hook(caminho):
    """O script compilado uma vez por conteúdo; na primeira vez o corpo roda (sem `__main__`) para deixar em memória a
    biblioteca padrão e o cache do `re`, e o `sys.path` e os módulos do pai voltam ao que eram."""
    fonte = Path(caminho).read_bytes()
    chave = (caminho, fonte)
    if chave not in _CODIGO_DO_HOOK:
        fork._codigo()  # o mesmo aquecimento para o bin/forge-check, que o LANCADOR carrega em toda chamada
        codigo = compile(fonte, caminho, "exec")
        antes, modulos = list(sys.path), set(sys.modules)
        try:
            sys.path.insert(0, str(Path(caminho).parent))
            exec(codigo, {"__name__": "hook_aquecimento", "__file__": caminho})
        finally:
            sys.path[:] = antes
            fork._esquecer_modulos(set(sys.modules) - modulos)
        _CODIGO_DO_HOOK[chave] = codigo
    return _CODIGO_DO_HOOK[chave]


def _rodar_hook_compilado(codigo, caminho):
    """No filho: o `runpy.run_path(caminho, run_name="__main__")` com o código já compilado."""
    principal = sys.modules["__main__"] = type(sys)("__main__")
    principal.__file__ = caminho
    exec(codigo, principal.__dict__)


def _filho_do_hook(pedido, saida, erro, resposta):
    """No filho do `fork`: lê o pedido, troca entrada, saídas, ambiente, `argv` e `sys.path`, roda o `LANCADOR` e termina o
    processo. Escreve em `resposta` o próprio pid e, no fim, o código de saída."""
    rc = 1
    try:
        os.write(resposta, b"%d\n" % os.getpid())
        atexit._clear()  # o que o pai registrou não roda aqui
        weakref.finalize._registry.clear()
        weakref.finalize._registered_with_atexit = False
        os.lseek(pedido, 0, os.SEEK_SET)
        with open(pedido, "rb", closefd=False) as f:
            comando, env, cwd, codigo, texto_da_entrada = marshal.load(f)
        with tempfile.TemporaryFile() as entrada:
            entrada.write(texto_da_entrada.encode("utf-8"))
            entrada.seek(0)
            os.dup2(entrada.fileno(), 0)
        os.dup2(saida, 1)
        os.dup2(erro, 2)
        resposta = os.dup2(resposta, 3, inheritable=False)
        os.closerange(4, os.sysconf("SC_OPEN_MAX"))  # como o `close_fds` do subprocesso
        sys.stdin = open(0, encoding="utf-8", closefd=False)
        sys.stdout = open(1, "w", encoding="utf-8", closefd=False)
        sys.stderr = open(2, "w", encoding="utf-8", errors="backslashreplace", closefd=False)
        os.environ.clear()
        os.environ.update(env)
        os.chdir(cwd)
        tempfile.tempdir = None
        fork._esquecer_modulos(list(sys.modules))
        sys.argv = ["-c", *comando[3:]]
        sys.path[:] = ["", *fork._CAMINHO_LIMPO]
        pilha, quadro = 0, sys._getframe()
        while quadro is not None:
            pilha, quadro = pilha + 1, quadro.f_back
        sys.setrecursionlimit(sys.getrecursionlimit() + pilha)  # o hook tem a profundidade de um processo novo
        warnings.resetwarnings()  # os avisos de um interpretador novo: o `unittest` do pai os liga, e iriam ao stderr do hook
        for categoria in (ResourceWarning, ImportWarning, PendingDeprecationWarning, DeprecationWarning):
            warnings.simplefilter("ignore", categoria)
        warnings.filterwarnings("default", category=DeprecationWarning, module=r"__main__\Z")
        runpy.run_path = lambda caminho, run_name: _rodar_hook_compilado(codigo, caminho)
        principal = sys.modules["__main__"] = type(sys)("__main__")
        exec(compile(comando[2], "<string>", "exec"), principal.__dict__)
        rc = 0
    except SystemExit as fim:
        if isinstance(fim.code, int) or fim.code is None:
            rc = fim.code or 0
        else:
            print(fim.code, file=sys.stderr)
    except BaseException:
        traceback.print_exc()
    finally:
        try:
            atexit._run_exitfuncs()
            sys.stdout.flush()
            sys.stderr.flush()
            os.write(resposta, b"%d\n" % rc)
        finally:
            os._exit(rc)  # sem voltar à suíte


def _servir(soquete):
    """O servidor de fork: um processo de uma linha só, que bifurca um filho por pedido até o soquete fechar."""
    while True:
        marca, fds, _, _ = socket.recv_fds(soquete, 1, 4)
        if not marca:
            with contextlib.suppress(ChildProcessError):
                while os.wait():  # colhe todos antes de sair: a CPU dos filhos conta no processo do teste
                    pass
            os._exit(0)
        if os.fork() == 0:
            soquete.close()
            _filho_do_hook(*fds)
        for fd in fds:
            os.close(fd)
        with contextlib.suppress(ChildProcessError):
            while os.waitpid(-1, os.WNOHANG)[0]:
                pass


@contextlib.contextmanager
def servidor_de_fork(hooks):
    """Enquanto dura, as linhas de um pool rodam o hook por `fork` de um processo à parte, sem `fork` de processo com linhas.
    Nasce antes do pool, já com os `hooks` compilados. O pai do hook é o servidor: só para casos que não citam PID."""
    if not _COM_FORK or threading.active_count() != 1:
        yield
        return
    for hook in sorted(hooks):
        codigo_do_hook(str(HOOKS / f"{hook}.py"))
    nosso, dele = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    sys.stdout.flush()
    sys.stderr.flush()
    pid = os.fork()
    if pid == 0:
        try:
            nosso.close()
            _servir(dele)
        finally:
            os._exit(1)
    dele.close()
    _SERVIDOR.append(nosso)
    try:
        yield
    finally:
        _SERVIDOR.remove(nosso)
        nosso.close()
        os.waitpid(pid, 0)


def hook_no_fork(servidor, comando, texto_da_entrada, cwd, env, prazo):
    """`CompletedProcess` do `comando` do `lancador`, como o `subprocess.run` com `capture_output`, `text` e `timeout`: os tubos
    são lidos até o fim (um neto que os segure conta no prazo) e, vencido o prazo, o filho morre e sobe `TimeoutExpired`."""
    codigo = codigo_do_hook(comando[4])
    limite = time.monotonic() + prazo
    with tempfile.TemporaryFile() as pedido:
        marshal.dump((comando, dict(env), str(cwd), codigo, texto_da_entrada), pedido)
        pedido.flush()
        tubos = [os.pipe() for _ in range(3)]
        ler = [r for r, _ in tubos]
        filho = [pedido.fileno(), *(w for _, w in tubos)]
        pid = None
        if servidor == _DIRETO:
            sys.stdout.flush()
            sys.stderr.flush()
            pid = os.fork()
            if pid == 0:
                _filho_do_hook(*filho)
        else:
            socket.send_fds(servidor, [b"h"], filho)
        for _, w in tubos:
            os.close(w)
        partes = {fd: [] for fd in ler}
        try:
            with selectors.DefaultSelector() as espera:
                for fd in ler:
                    espera.register(fd, selectors.EVENT_READ)
                while espera.get_map():
                    prontos = espera.select(max(limite - time.monotonic(), 0))
                    if not prontos:
                        dele = b"".join(partes[ler[2]]).split()
                        if dele:
                            with contextlib.suppress(ProcessLookupError):
                                os.kill(int(dele[0]), signal.SIGKILL)
                        if pid:
                            os.waitpid(pid, 0)
                        raise subprocess.TimeoutExpired(comando, prazo)
                    for chave, _ in prontos:
                        bloco = os.read(chave.fd, 65536)
                        if bloco:
                            partes[chave.fd].append(bloco)
                        else:
                            espera.unregister(chave.fd)
        finally:
            for fd in ler:
                os.close(fd)
        if pid:
            os.waitpid(pid, 0)
    resposta = b"".join(partes[ler[2]]).split()
    rc = int(resposta[1]) if len(resposta) > 1 else -signal.SIGKILL  # sem código: o filho morreu por sinal
    textos = [b"".join(partes[fd]).decode("utf-8").replace("\r\n", "\n").replace("\r", "\n") for fd in ler[:2]]
    return subprocess.CompletedProcess(comando, rc, *textos)


def pular_sem_ns_de_pid(teste, casos, motivo):
    """Tira de `casos` as fixtures de pid e sessão quando o ns de pid do pai não se lê (E1.90): cada uma sai como
    subTest pulado de `teste`, com o motivo. Devolve (casos que seguem, quantas saíram puladas). Função do módulo, não
    método de `Hooks`: as classes que reaproveitam `Hooks.executar_em_lote` não herdam de `Hooks` (E1.120)."""
    if not motivo:
        return casos, 0
    puladas = [c for c in casos if c[0] in FIXTURES_DE_PID_E_SESSAO]
    for nome, _ in puladas:
        with teste.subTest(fixture=nome):
            teste.skipTest(f"sandbox, sem leitura do namespace de pid do pai: {motivo}")
    return [c for c in casos if c not in puladas], len(puladas)


class Hooks(unittest.TestCase):
    def setUp(self):
        todos = [Fixture(p) for p in sorted(FIXTURES.glob("*/*.json"))]
        # os de prazo de produção esperam o vigia de verdade (até 9 s cada): rodam à parte, em `test_prazo_do_merge`
        self.fixtures = minimo([f for f in todos if f.dados.get("prazo_de_producao") is not True], 460, "fixtures em tests/hooks/")
        self.de_prazo = [f for f in todos if f.dados.get("prazo_de_producao") is True]

    def fixtures_da_fatia(self, k):
        """A fatia `k` (de 0 a FATIAS_DE_FIXTURES - 1) das fixtures, pelo índice (`i % FATIAS_DE_FIXTURES`): as fatias
        repartem o conjunto sem sobra nem repetição (`test_fixtures_as_fatias_cobrem_todas`), e cada uma é uma unidade
        do CI abaixo do limite de 225 s do test_pesos_teto."""
        return [f for i, f in enumerate(self.fixtures) if i % FATIAS_DE_FIXTURES == k]

    def verificar_fatia_de_fixtures(self, k):
        self.assertTrue(self.fixtures, "nenhum fixture em tests/hooks/")
        fatia = self.fixtures_da_fatia(k)
        self.assertTrue(fatia, f"fatia {k} sem fixture")
        casos = [(f"{f.hook}/{f.caminho.stem}", f) for f in fatia]
        self.assertEqual(self.executar_em_lote(casos, por_fork=False), len(fatia), "todo fixture da fatia é verificado")

    def test_fixtures_fatia_1(self):
        self.verificar_fatia_de_fixtures(0)

    def test_fixtures_fatia_2(self):
        self.verificar_fatia_de_fixtures(1)

    def test_fixtures_fatia_3(self):
        self.verificar_fatia_de_fixtures(2)

    def test_fixtures_fatia_4(self):
        self.verificar_fatia_de_fixtures(3)

    def test_fixtures_as_fatias_cobrem_todas(self):
        """A união das fatias é o conjunto inteiro, sem repetição: dividir `test_fixtures` não tira fixture da verificação."""
        nomes = [f.caminho for k in range(FATIAS_DE_FIXTURES) for f in self.fixtures_da_fatia(k)]
        self.assertEqual(sorted(nomes), sorted(f.caminho for f in self.fixtures))
        self.assertEqual(len(nomes), len(set(nomes)))

    def test_sem_ns_de_pid_do_pai_as_fixtures_de_pid_e_sessao_saem_puladas_com_motivo(self):  # E1.90 (v047)
        def ilegivel(_caminho):
            raise PermissionError(errno.EACCES, "Permission denied")
        motivo = sem_ns_de_pid_do_pai(ler=ilegivel, pai=42)
        self.assertIn("/proc/42/ns/pid ilegível", motivo)
        self.assertIsNone(sem_ns_de_pid_do_pai(ler=lambda _caminho: "pid:[1]", pai=42))
        casos = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures]
        with mock.patch.object(self, "skipTest") as pulo:
            seguem, puladas = pular_sem_ns_de_pid(self, casos, motivo)
        self.assertEqual(puladas, 4)
        self.assertEqual({c[0] for c in casos} - {c[0] for c in seguem}, FIXTURES_DE_PID_E_SESSAO)
        self.assertEqual(pulo.call_count, 4)
        self.assertTrue(all(motivo in c.args[0] for c in pulo.call_args_list))
        with mock.patch.object(self, "skipTest") as pulo:
            self.assertEqual(pular_sem_ns_de_pid(self, casos, None), (casos, 0))
        pulo.assert_not_called()

    def test_com_ns_de_pid_do_pai_legivel_as_fixtures_de_pid_e_sessao_rodam_e_gravam(self):  # E1.90 (v047)
        motivo = sem_ns_de_pid_do_pai()  # leitura real: aqui a simulação de "legível" só vale onde ela é verdadeira
        if motivo and not sinais_de_ci():  # no CI nada pula: a leitura ilegível ali reprova pelo próprio caso
            self.skipTest(f"sandbox, sem leitura do namespace de pid do pai: {motivo}")
        casos = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f"{f.hook}/{f.caminho.stem}" in FIXTURES_DE_PID_E_SESSAO]
        self.assertEqual(len(casos), 4)
        with mock.patch(f"{__name__}.sem_ns_de_pid_do_pai", return_value=None):
            self.assertEqual(self.executar_em_lote(casos), 4)

    def executar_em_lote(self, casos, por_fork=True):
        """Roda os casos (nome, Fixture) como subTest, em paralelo, menos os que dependem de PID ou da trava do `pesado`
        (um de cada vez, depois). Devolve quantos foram verificados."""
        casos, puladas = pular_sem_ns_de_pid(self, casos, None if sinais_de_ci() else sem_ns_de_pid_do_pai())  # no CI nada pula
        outro = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])  # outra sessão viva
        self.addCleanup(outro.wait)
        self.addCleanup(outro.kill)
        em_serie = [c for c in casos if self.depende_de_pid_ou_trava(c[1])]
        em_paralelo = [c for c in casos if c not in em_serie]
        verificados = 0
        # Montar e rodar é espera de subprocesso (não segura o GIL); cada fixture tem a sua pasta temporária.
        # As falhas voltam como objeto e viram subTest na thread principal, com o mesmo nome de caso.
        # O fixture com `executaveis` grava e dá `chmod` num programa que o hook roda: ele é montado antes do pool, na
        # thread principal, porque o executável gravado enquanto outra thread faz `fork` sai com `ETXTBSY` (o mesmo
        # defeito do T9b, bug `lote-leitura-hook-1`).
        montados = {}
        for nome, f in em_paralelo:
            if f.dados.get("executaveis"):
                tmp = self._pasta_temporaria()
                montados[nome] = (tmp, f.montar(tmp, outro.pid))
        trabalhadores = trabalhadores_do_pool(nucleos_do_processo())
        servidor = servidor_de_fork({f.hook for _, f in em_paralelo}) if por_fork else contextlib.nullcontext()
        with servidor, concurrent.futures.ThreadPoolExecutor(max_workers=trabalhadores) as pool:
            futuros = []
            for nome, f in em_paralelo:
                tmp, montado = montados.get(nome, (self._pasta_temporaria(), None))
                futuros.append((nome, pool.submit(self.executar_fixture, f, tmp, outro.pid, montado)))
            for nome, futuro in futuros:
                with self.subTest(fixture=nome):
                    verificados += 1
                    erro = futuro.exception()
                    if erro is not None:
                        raise erro
        for nome, f in em_serie:  # PID e trava global do `pesado`: um de cada vez, depois do paralelo
            with self.subTest(fixture=nome):
                verificados += 1
                self.executar_fixture(f, self._pasta_temporaria(), outro.pid)
        return verificados + puladas

    def test_fixture_nao_herda_o_home_com_o_tmpdir_em_pasta_vigiada(self):  # FIXTURES-DE-HOOKS-HERDAM-HOME (v052)
        nomes = {"sem-forge-versao", "sem-forge-versao-escrita", "trava-reset-hard-padrao-libera", "trava-reset-hard-pergunta-iniciante"}
        casos = [(f.caminho.stem, f) for f in self.fixtures if f.hook == "conformidade" and f.caminho.stem in nomes]
        self.assertEqual(len(casos), len(nomes))
        casa = self._pasta_temporaria()
        vigiada = casa / ".forge-contrib"
        vigiada.mkdir()
        with mock.patch.dict(os.environ, {"HOME": str(casa)}), mock.patch.object(tempfile, "tempdir", str(vigiada)):
            self.assertEqual(self._pasta_temporaria().parent, vigiada.resolve(), "a fixture nasce na pasta vigiada")
            self.assertEqual(self.executar_em_lote(casos), len(casos))

    def _pasta_temporaria(self):
        tmp = pasta_temporaria("forge-hook-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        return tmp

    @staticmethod
    def depende_de_pid_ou_trava(f):
        return f.hook == "pesado" or "{pid_" in json.dumps(f.dados)

    def executar_fixture(self, f, tmp, outro_pid, montado=None):
        """Monta (ou recebe montado: (raiz, entrada) de `Fixture.montar`) e roda o fixture, conferindo o esperado."""
        raiz, entrada = montado or f.montar(tmp, outro_pid)
        proc = montar_proc(tmp, f.dados.get("proc"))
        # HOME próprio, salvo o que a fixture declara: com o TMPDIR sob o ~/.forge-contrib de quem roda, a pasta seria vigiada
        extra = {"HOME": str(tmp / "casa"), **{k: v.replace("{tmp}", str(tmp)) for k, v in f.dados.get("env", {}).items()}}
        extra["FORGE_NPROC"] = str((f.dados.get("proc") or {}).get("nproc", 8))
        if f.dados.get("pathlib_312"):  # a fixture provoca erro interno por Path.exists (tests/apoio_pathlib_312)
            extra["PYTHONPATH"] = str(PATHLIB_312)
        producao = f.dados.get("prazo_de_producao") is True
        esperado = f.dados["esperado"]
        # HOOK-PRAZO-SOB-CARGA: o que libera no prazo de produção decide no prazo alongado pela carga, como no Claude Code;
        # o que recusa nele fica com a fronteira fixa (`lancador`)
        carga_real = producao and esperado.get("codigo") == 0
        f.executar_passos(raiz, lambda e: rodar(f.hook, e, raiz, proc, extra, producao=producao, carga_real=carga_real))
        r = rodar(f.hook, entrada, raiz, proc, extra, producao=producao, forcar=f.dados.get("forcar"), carga_real=carga_real)
        if "saida" in esperado or "reason" in esperado:  # só o vigia: aviso ao usuário; contexto só no reason fixo do Stop (emenda da ADR 0003, item 7)
            self.assertIn(f.hook, ("vigia", "decisao"))  # o decisao: só o systemMessage, só no Stop (R-DECISAO, E172.15)
            self.assertTrue(f.hook == "vigia" or ("reason" not in esperado and entrada.get("hook_event_name") == "Stop"))
            self.assertNotEqual(entrada.get("hook_event_name"), "SessionStart", "SessionStart é silencioso")
            saida = json.loads(r.stdout)
            chaves = ["systemMessage"] * ("saida" in esperado) + ["decision", "reason"] * ("reason" in esperado)
            self.assertEqual(list(saida), chaves)
            if "reason" in esperado:  # o Stop sem `stop_hook_active` (uma vez por vez), com o texto fixo e curto
                self.assertEqual(entrada.get("hook_event_name"), "Stop")
                self.assertIsNot(entrada.get("stop_hook_active"), True, "o Stop que segue o bloqueio não bloqueia")
                self.assertEqual(saida["decision"], "block")
                self.assertIsNotNone(re.fullmatch(REASON_DO_TIME_PARADO, saida["reason"]), saida["reason"])
                self.assertLessEqual(len(saida["reason"]), TETO_DO_REASON, "teto do item 7 da emenda da ADR 0003 (F4)")
                self.assertEqual(saida["reason"], esperado["reason"])
            if "saida" in esperado:
                self.assertNotIn("\n", saida["systemMessage"], "uma linha só")
                self.assertRegex(saida["systemMessage"], r"^Forge decisao: " if f.hook == "decisao" else r"^Forge: \d+ (violação\(ões\)|aviso\(s\)|mudança\(s\))(, \d+ \S+)* — ")
                self.assertIn(esperado["saida"], saida["systemMessage"])
        elif "pergunta" in esperado:  # só o conformidade: pede a confirmação da pessoa, com a consequência
            self.assertEqual(f.hook, "conformidade")
            saida = json.loads(r.stdout)["hookSpecificOutput"]
            self.assertEqual((saida["hookEventName"], saida["permissionDecision"]), ("PreToolUse", "ask"))
            self.assertNotIn("\n", saida["permissionDecisionReason"], "uma linha só")
            self.assertIn(esperado["pergunta"], saida["permissionDecisionReason"])
        elif "aviso" in esperado:  # H2 (v047), E14.306 e E14.588 (v048): `agentes`, `parecer` e `pesado` avisam, uma linha no stderr e no systemMessage
            self.assertIn((f.hook, esperado["codigo"]), (("agentes", 0), ("parecer", 0), ("pesado", 0)))
            self.assertTrue(r.stdout.strip(), f"o aviso sai no `systemMessage` do stdout: {esperado['aviso']}")
            saida = json.loads(r.stdout)
            self.assertEqual(list(saida), ["systemMessage"])
            self.assertIn(esperado["aviso"], saida["systemMessage"])
            self.assertIn(esperado["aviso"], r.stderr)
            for linha in r.stderr.splitlines():
                self.assertRegex(linha, r"^R-[A-Z]+: aviso: ", "só linhas de aviso no stderr")
        elif "contexto" in esperado:  # só o ordens: texto puro no stdout (emenda "ordens em vigor" da ADR 0003)
            self.assertEqual(f.hook, "ordens")
            self.assertIn(entrada.get("hook_event_name"), ("SessionStart", "UserPromptSubmit"))
            self.assertTrue(r.stdout.startswith("Forge, ordens em vigor do dono ("), "linha fixa primeiro")
            self.assertEqual(r.stdout, esperado["contexto"])
        else:
            self.assertEqual(r.stdout, "", "hook nunca escreve no stdout (ADR 0003: silencioso)")
        self.assertEqual(r.returncode, esperado["codigo"], r.stderr)
        if esperado["codigo"] == 0:
            if "aviso" not in esperado:
                self.assertEqual(r.stderr, "", "sem violação, sem saída")
        else:
            linha = r.stderr.rstrip("\n")
            self.assertNotIn("\n", linha, "uma linha só")
            citado = CAUDA_DO_TRECHO.search(linha)  # HOOK-CONFORMIDADE-CITA-TRECHO: a cauda vem depois do corte dos 200
            if f.hook == "conformidade":
                self.assertIsNotNone(citado, f"toda recusa do conformidade cita o trecho que a causou: {linha}")
            medida = linha[:citado.start()] if citado else linha
            corpo, separador, cauda = medida.rpartition("; registro em ")  # a cauda (caminho) sai inteira: _comum.mensagem
            if separador:
                self.assertTrue(cauda.endswith("/.forge/run/agentes.json"), f"cauda fora da forma: {cauda}")
            self.assertLessEqual(len(corpo if separador else medida), 200)
            self.assertRegex(linha, r"^R-[A-Z]+: ")
            self.assertIn(esperado["stderr"], linha)
            if "stderr_fim" in esperado:
                self.assertTrue(linha.endswith(esperado["stderr_fim"]), f"o fim da recusa: {linha}")
            for trecho in esperado.get("stderr_sem", []):
                self.assertNotIn(trecho, linha)
        run = raiz / ".forge" / "run"
        if esperado.get("sem_run"):
            self.assertFalse(run.exists(), ".forge/run/ não deveria ser criado")
        for nome, conf in esperado.get("estado", {}).items():
            conteudo = (run / nome).read_text(encoding="utf-8")
            for trecho in conf.get("contem", []):
                self.assertIn(trecho, conteudo)
            for trecho in conf.get("ausente", []):
                self.assertNotIn(trecho, conteudo)
        for caminho in esperado.get("sem_caminho", []):
            self.assertFalse(Path(substituir(caminho, f.mapa, 0)).exists(), f"{caminho} não deveria existir")
        for nome in esperado.get("sem_arquivo", []):
            self.assertFalse((run / nome).exists(), f"{nome} deveria ter sido removido")
        if "erros_log" in esperado:
            self.assertIn(esperado["erros_log"], (run / "erros.log").read_text(encoding="utf-8"))
        elif (run / "erros.log").exists():  # só o aviso do FORGE_NPROC/FORGE_PROC (que os testes fixam) é esperado
            outras = [l for l in (run / "erros.log").read_text(encoding="utf-8").splitlines() if " Aviso: FORGE_" not in l]
            self.assertEqual(outras, [], "erro interno inesperado")
        if run.exists() and not f.dados.get("estado"):  # o hook criou .forge/run/
            self.assertEqual((run / ".gitignore").read_text(encoding="utf-8"), "*\n")


    def test_projeto_com_copia_atrasada_barra_o_pr_de_ponta_a_ponta(self):
        """Num projeto, com o cache do doutor dizendo `defasado` para esta versão do plugin, `gh pr create` sai com código 2 e uma
        linha com `R-CONFORMIDADE`, mesmo com review e QA aprovados; sem o atraso, o mesmo caso libera em silêncio."""
        versao = json.loads((RAIZ / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
        base = json.loads((FIXTURES / "parecer/pr-com-pareceres-aprovados.json").read_text(encoding="utf-8"))
        for atrasada, esperado in ((True, {"codigo": 2, "stderr": "R-CONFORMIDADE: forge-check"}), (False, {"codigo": 0})):
            with self.subTest(atrasada=atrasada):
                tmp = self._pasta_temporaria()
                cache = {"data": time.strftime("%Y-%m-%d"), "defasado": atrasada, "atual": versao, "ultima": "999.0.0"}
                dados = {**base, "estado": {"versao-nova": cache}, "esperado": esperado}
                arquivo = tmp / "parecer" / "caso.json"
                arquivo.parent.mkdir()
                arquivo.write_text(json.dumps(dados), encoding="utf-8")
                self.executar_fixture(Fixture(arquivo), tmp, os.getpid())

    def test_vigia_com_git_lento_nao_falha_por_carga(self):
        """O git lento (carga da máquina com a suíte em processos) não derruba o vigia: o primeiro `git` do PATH demora 6 s, mais que
        os 5 s de produção, e o fixture `settings-local-nao-conta` segue verde; com o prazo de produção ele falharia."""
        base = json.loads((FIXTURES / "vigia/settings-local-nao-conta.json").read_text(encoding="utf-8"))
        real = shutil.which("git")
        for prazo, passa in ((120, True), (5, False)):
            with self.subTest(prazo=prazo), mock.patch(f"{__name__}.PRAZO_GIT_NOS_TESTES", prazo):
                tmp = self._pasta_temporaria()
                (tmp / "lento").mkdir()
                atalho = tmp / "lento" / "git"
                atalho.write_text(f'#!/bin/sh\n[ -e "{tmp}/lento/ja" ] || {{ : > "{tmp}/lento/ja"; sleep 6; }}\nexec "{real}" "$@"\n', encoding="utf-8")
                atalho.chmod(0o755)
                dados = {**base, "env": {"PATH": f"{tmp / 'lento'}{os.pathsep}{os.environ['PATH']}"}}
                arquivo = tmp / "vigia" / "caso.json"
                arquivo.parent.mkdir()
                arquivo.write_text(json.dumps(dados), encoding="utf-8")
                if passa:
                    self.executar_fixture(Fixture(arquivo), tmp, os.getpid())
                else:
                    self.falha_que_nao_e_prazo(Fixture(arquivo), tmp, os.getpid())

    def falha_que_nao_e_prazo(self, *fixture):
        """O fixture falha por asserção, e não porque o hook travou até o prazo do `rodar` (E5-alt, C-2)."""
        with self.assertRaises(AssertionError) as falha:
            self.executar_fixture(*fixture)
        self.assertNotIsInstance(falha.exception, PrazoEstourado, "o hook travou até o prazo: não é a falha esperada")

    def test_prazo_do_rodar_e_assercao_so_para_o_timeout(self):  # VERMELHO-TIMEOUT-FALHA, E5-alt (C-1 a C-3)
        """O prazo estourado vira `PrazoEstourado` (uma asserção, que o `--vermelho` lê como prova), com mensagem fixa e a
        causa encadeada; outra exceção segue a original; no ramo do Claude Code o hook morto libera a ação (código 0)."""
        dorme = [sys.executable, "-c", "import time; time.sleep(30)"]
        with mock.patch(f"{__name__}.lancador", return_value=dorme):
            with self.assertRaises(PrazoEstourado) as prazo:
                rodar("vigia", {"segredo": "/caminho/do/usuario"}, RAIZ, prazo=1)
            self.assertEqual(str(prazo.exception), "prazo de 1 s estourado")
            self.assertIsInstance(prazo.exception.__cause__, subprocess.TimeoutExpired)
            with mock.patch(f"{__name__}.PRAZO_DO_CLAUDE_CODE_S", 1):
                self.assertEqual(rodar("vigia", {}, RAIZ, prazo=1, como_o_claude_code=True).returncode, 0)
        with mock.patch(f"{__name__}.lancador", return_value=[str(RAIZ / "nao-existe" / "lancador")]):
            with self.assertRaises(OSError) as outra:
                rodar("vigia", {}, RAIZ, prazo=1)
            self.assertNotIsInstance(outra.exception, AssertionError)

    def test_falha_esperada_nao_aceita_o_hook_que_trava(self):  # VERMELHO-TIMEOUT-FALHA, E5-alt (C-2)
        def trava(*_, **__):
            raise PrazoEstourado("prazo de 120 s estourado")
        fixture = Fixture(FIXTURES / "vigia/settings-local-nao-conta.json")
        with mock.patch(f"{__name__}.rodar", trava), self.assertRaises(AssertionError) as falha:
            self.falha_que_nao_e_prazo(fixture, self._pasta_temporaria(), os.getpid())
        self.assertIn("o hook travou até o prazo", str(falha.exception))

    def test_git_rm_com_pathspec_magico_bloqueia(self):
        """As formas do pathspec do git (`:(literal)`, `:(glob)`, `:(icase)`, `:/`, curinga e `-r :/`) valem pelo que o git
        resolve, como `:(top)` (fixture `git-rm-pathspec-magica-bloqueia`); pathspec que não alcança caminho em vigor passa."""
        formas = {"git rm ':(literal).forge/versao'": 2, "git rm ':(glob)**/versao'": 2, "git rm ':(icase).FORGE/VERSAO'": 2,
                  "git rm ':/.forge/versao'": 2, "git rm '*versao'": 2, "git rm -r ':/'": 2, "git rm -r '*'": 2,
                  "git checkout HEAD -- ':(top).forge/versao'": 2, "git restore -s HEAD ':(glob)**/versao'": 2,
                  "git rm ':(top)src/app.js'": 0, "git rm 'src/*.js'": 0, "git checkout -- .": 0, "git restore .": 0}
        for comando, codigo in formas.items():
            with self.subTest(comando=comando):
                tmp = self._pasta_temporaria()
                dados = {"arquivos": {"src/app.js": "v1\n", ".githooks/pre-push": "#!/bin/sh\n"},
                         "env": {"CLAUDE_PROJECT_DIR": "{tmp}/proj"},
                         "entrada": {"tool_name": "Bash", "tool_input": {"command": comando}, "agent_type": "forge:dev",
                                     "hook_event_name": "PreToolUse", "tool_use_id": "toolu_9"},
                         "esperado": {"codigo": codigo, "stderr": "R-CONFORMIDADE"}}
                arquivo = tmp / "conformidade" / "caso.json"
                arquivo.parent.mkdir()
                arquivo.write_text(json.dumps(dados), encoding="utf-8")
                self.executar_fixture(Fixture(arquivo), tmp, os.getpid())

    def test_pathspecs_por_variavel_de_ambiente_valem_como_as_opcoes(self):
        """`GIT_*_PATHSPECS` (atribuição na linha, `env`, `export`) ligam o modo de pathspec como as opções `--*-pathspecs`
        (fixture `git-rm-env-icase-pathspecs-bloqueia`); falso explícito e pathspec que não alcança caminho em vigor passam."""
        formas = {"GIT_ICASE_PATHSPECS=1 git rm .FORGE/VERSAO": 2, "env GIT_ICASE_PATHSPECS=1 git rm -q .FORGE/VERSAO": 2,
                  "export GIT_ICASE_PATHSPECS=1; git rm .FORGE/VERSAO": 2,
                  "GIT_ICASE_PATHSPECS=1 git checkout HEAD -- .FORGE/VERSAO": 2,
                  "GIT_GLOB_PATHSPECS=1 git rm '**/versao'": 2, "GIT_ICASE_PATHSPECS=0 git rm .FORGE/VERSAO": 0,
                  "GIT_ICASE_PATHSPECS=1 git rm src/app.js": 0}
        for comando, codigo in formas.items():
            with self.subTest(comando=comando):
                tmp = self._pasta_temporaria()
                dados = {"arquivos": {"src/app.js": "v1\n", ".githooks/pre-push": "#!/bin/sh\n"},
                         "env": {"CLAUDE_PROJECT_DIR": "{tmp}/proj"},
                         "entrada": {"tool_name": "Bash", "tool_input": {"command": comando}, "agent_type": "forge:dev",
                                     "hook_event_name": "PreToolUse", "tool_use_id": "toolu_9"},
                         "esperado": {"codigo": codigo, "stderr": "R-CONFORMIDADE"}}
                arquivo = tmp / "conformidade" / "caso.json"
                arquivo.parent.mkdir()
                arquivo.write_text(json.dumps(dados), encoding="utf-8")
                self.executar_fixture(Fixture(arquivo), tmp, os.getpid())

    # R-CONTRIB: o rótulo afrouxa-regra só do dono (fixtures `rotulo-so-dono-*`); aqui, as formas da volta 1 -----------
    @staticmethod
    def dados_da_sessao_do_forge(comando, gh, codigo):
        """Sessão do Forge (a raiz é um clone do Forge, sem `.forge/versao`) com um `gh` falso no PATH, sem rede."""
        esperado = {"codigo": codigo}
        if codigo:
            esperado["stderr"] = "R-CONTRIB: "
        return {"arquivos": {"src/app.js": "v1\n", "bin/gh": gh, ".claude-plugin/plugin.json": "{\"name\": \"forge\"}"},
                "executaveis": ["bin/gh"], "forge": False,
                "env": {"HOME": "{tmp}/home", "CLAUDE_PROJECT_DIR": "{tmp}/proj", "PATH": "{tmp}/proj/bin:/usr/bin:/bin"},
                "entrada": {"tool_name": "Bash", "tool_input": {"command": comando}, "hook_event_name": "PreToolUse",
                            "tool_use_id": "toolu_9"},
                "esperado": esperado}

    def fixture_dos_dados(self, dados):
        tmp = self._pasta_temporaria()
        arquivo = tmp / "conformidade" / "caso.json"
        arquivo.parent.mkdir()
        arquivo.write_text(json.dumps(dados), encoding="utf-8")
        return Fixture(arquivo), tmp

    def rodar_dados(self, dados):
        fixture, tmp = self.fixture_dos_dados(dados)
        self.executar_fixture(fixture, tmp, os.getpid())

    def medir_o_hook(self, dados, limite):
        """TESTE-HEREDOCS-ORCAMENTO-ESTAVEL: (custo, parede) do hook real sobre `dados`, conferido o esperado a cada vez. O
        custo é a CPU do hook (filhos esperados, `RUSAGE_CHILDREN`), com o prazo de relógio da linha largo
        (`LANCADOR_SEM_PRAZO_DA_LINHA`); sem `resource` (Windows), a parede. A montagem (git init, commit...) fica fora da
        janela medida. Custo acima do `limite` mede de novo, em pasta nova, e vale o menor (`menor_custo`)."""
        def medir():
            fixture, tmp = self.fixture_dos_dados(dados)
            montado = fixture.montar(tmp, os.getpid())
            cpu_antes, inicio = _cpu_dos_filhos(), time.monotonic()
            with mock.patch(f"{__name__}.LANCADOR", LANCADOR_SEM_PRAZO_DA_LINHA):
                self.executar_fixture(fixture, tmp, os.getpid(), montado=montado)
            parede = time.monotonic() - inicio
            return (parede if cpu_antes is None else _cpu_dos_filhos() - cpu_antes), parede
        return menor_custo(medir, limite)

    def test_fixtures_da_sessao_do_forge_que_citam_o_rotulo_usam_o_gh_falso(self):
        """Nenhum resultado depende da credencial da máquina: toda fixture da sessão do Forge (`forge: false` com o
        `plugin.json` do Forge na raiz) que cita o rótulo traz o `gh` falso executável e o põe à frente no PATH."""
        achadas = []
        for f in self.fixtures:
            d = f.dados
            if d.get("forge") is not False or ".claude-plugin/plugin.json" not in d.get("arquivos", {}):
                continue
            if "afrouxa-regra" not in json.dumps(d.get("entrada", {})):
                continue
            achadas.append(f.caminho.name)
            with self.subTest(fixture=f.caminho.name):
                self.assertIn("bin/gh", d.get("arquivos", {}))
                self.assertIn("bin/gh", d.get("executaveis", []))
                self.assertTrue(d.get("env", {}).get("PATH", "").startswith("{tmp}/proj/bin:"))
        self.assertGreaterEqual(len(achadas), 10, "fixtures da sessão do Forge com o rótulo")

    def test_rotulo_so_dono_formas_alternativas(self):
        """Volta 1 (segurança A2, A3, A4 e R2): GraphQL por caminho ou URL, REST com `?…` ou `#…`, crase (fora de aspas
        simples) e criar ou renomear rótulo com o nome barram outra conta; a conta do dono passa; o resto não muda."""
        mutacao = "mutation { addLabelsToLabelable(input:{labelableId:\\\"X\\\", labelIds:[\\\"Y\\\"]}) { clientMutationId } }"
        barram = [
            f"gh api /graphql -f query=\"{mutacao}\"",
            f"gh api https://api.github.com/graphql -f query=\"{mutacao}\"",
            f"gh api https://ghe.exemplo/api/graphql -f query=\"{mutacao}\"",
            f"gh api 'graphql?x=1' -f query=\"{mutacao}\"",
            "gh api 'repos/o/r/issues/70/labels?x=1' -f 'labels[]=afrouxa-regra'",
            "gh api 'repos/o/r/issues/70/labels#x' -f 'labels[]=afrouxa-regra'",
            "gh api 'https://api.github.com/repos/o/r/issues/70/labels/' -f 'labels[]=afrouxa-regra'",
            "echo `gh pr edit 70 --add-label afrouxa-regra`",
            "x=`gh pr edit 70 --add-label afrouxa-regra`",
            "echo \"a `gh issue edit 70 --add-label afrouxa-regra` b\"",
            "bash -c 'echo `gh pr edit 70 --add-label afrouxa-regra`'",
            "echo `gh pr edit 70 --add-label afrouxa-regra",  # crase sem par: não se analisa e cita o rótulo
            "gh label create afrouxa-regra",
            "gh label edit tmp --name afrouxa-regra",
            "gh label edit afrouxa-regra --name tmp",
            "gh api -X PATCH repos/o/r/labels/afrouxa-regra -f new_name=tmp",
            "gh api repos/o/r/labels/tmp -X PATCH -f new_name=afrouxa-regra",
            "gh api repos/o/r/labels -f name=afrouxa-regra",
            "gh api graphql -f query='mutation { updateLabel(input:{id:\"L\", name:\"x\"}) { clientMutationId } }'",
            "gh api /graphql -f query='mutation { createLabel(input:{repositoryId:\"R\", name:\"x\"}) { clientMutationId } }'",
        ]
        passam = ["echo 'a `gh pr edit 70 --add-label afrouxa-regra` b'", "gh issue comment 70 --body 'cite `afrouxa-regra`'",
                  "gh label create bug", "gh label edit bug --name defeito", "gh pr edit 70 --add-label bug",
                  "gh api /graphql -f query='query { viewer { login } }'", "gh api 'repos/o/r/issues/70/labels?x=1' -f 'labels[]=bug'",
                  "echo `date`"]
        casos = [(c, "#!/bin/sh\necho outra-pessoa\n", 2) for c in barram]
        casos += [(c, "#!/bin/sh\necho outra-pessoa\n", 0) for c in passam]
        casos += [(c, "#!/bin/sh\necho Rodrigo-Isensee\n", 0) for c in barram[:9] + barram[12:15]]
        for comando, gh, codigo in minimo(casos, 40, "casos de rótulo"):
            with self.subTest(comando=comando, gh=gh.split()[-1], codigo=codigo):
                self.rodar_dados(self.dados_da_sessao_do_forge(comando, gh, codigo))

    def test_rotulo_so_dono_volta_2_crase_escapada_comentario_clone_e_remocao(self):
        """Volta 2 (segurança B1, review 1 a 3): a crase escapada em `bash -c`/`sh -c`/`eval`, a aspa simples de um comentário
        antes da crase, `gh label clone` e `--remove-label afrouxa-regra` exigem o dono; a conta do dono passa; o resto não muda."""
        rotulo = "gh pr edit 70 --add-label afrouxa-regra"
        barram = [
            f'bash -c "echo \\`{rotulo}\\`"',
            f'sh -c "x=\\`{rotulo}\\`"',
            f'eval "echo \\`{rotulo}\\`"',
            f"echo hi # don't\nx=`{rotulo}`",
            f"echo hi # don't\necho \"`{rotulo}`\"",
            "gh label clone o/outro",
            "gh label clone o/outro --force",
            "gh pr edit 70 --remove-label afrouxa-regra",
            "gh issue edit 70 --remove-label=afrouxa-regra",
            "gh pr edit 70 --remove-label bug,afrouxa-regra",
            "gh api -X DELETE repos/o/r/issues/70/labels/afrouxa-regra",
        ]
        passam = [f'bash -c "echo \\`date\\`"', f'echo "\\`{rotulo}\\`"', f"echo hi # don't\nx=`date`",
                  "echo a # `" + rotulo + "`", "gh pr edit 70 --remove-label bug", "gh label list"]
        casos = [(c, "#!/bin/sh\necho outra-pessoa\n", 2) for c in barram]
        casos += [(c, "#!/bin/sh\necho outra-pessoa\n", 0) for c in passam]
        casos += [(c, "#!/bin/sh\necho Rodrigo-Isensee\n", 0) for c in barram]
        for comando, gh, codigo in minimo(casos, 20, "casos de rótulo da volta 2"):
            with self.subTest(comando=comando, gh=gh.split()[-1], codigo=codigo):
                self.rodar_dados(self.dados_da_sessao_do_forge(comando, gh, codigo))

    def test_rotulo_so_dono_volta_2_sessao_de_projeto(self):
        """Segurança R5: as formas da crase escapada e do comentário também são barradas na sessão de projeto (R-CONTRIB),
        quando apontam para o Forge; a mesma linha sem apontar para o Forge passa."""
        alvo = "gh pr edit https://github.com/rodrigo-isensee/Forge/pull/70 --add-label afrouxa-regra"
        casos = [
            (f'bash -c "echo \\`{alvo}\\`"', 2), (f'sh -c "x=\\`{alvo}\\`"', 2), (f'eval "echo \\`{alvo}\\`"', 2),
            (f"echo hi # don't\nx=`{alvo}`", 2), (f"echo hi # don't\necho \"`{alvo}`\"", 2),
            ('bash -c "echo \\`date\\`"', 0), ("echo hi # don't\nx=`date`", 0),
        ]
        for comando, codigo in minimo(casos, 6, "casos de projeto da volta 2"):
            with self.subTest(comando=comando):
                esperado = {"codigo": codigo}
                if codigo:  # barra por R-CONTRIB (alvo no Forge) ou R-CONFORMIDADE (crase com ação crítica, não modelada)
                    esperado["stderr"] = "R-CON"
                self.rodar_dados({"arquivos": {"src/app.js": "v1\n"}, "env": {"HOME": "{tmp}/home", "CLAUDE_PROJECT_DIR": "{tmp}/proj"},
                                  "entrada": {"tool_name": "Bash", "tool_input": {"command": comando}, "hook_event_name": "PreToolUse",
                                              "tool_use_id": "toolu_9"}, "esperado": esperado})

    def test_rotulo_so_dono_gh_pendurado_decide_antes_do_timeout_do_hook(self):
        """Segurança A1: `gh` que não responde (com um filho segurando a saída) barra dentro do timeout do hook."""
        limite = min(h["timeout"] for g in json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
                     for h in g["hooks"] if h["args"][-1].endswith("/conformidade.py"))
        teto = (limite - 1) * fator_de_carga()  # TESTE-TEMPO-CARGA: sob carga o relógio alonga; o `sleep 30` segue além do teto
        inicio = time.monotonic()
        self.rodar_dados(self.dados_da_sessao_do_forge("gh pr edit 70 --add-label afrouxa-regra",
                                                       "#!/bin/sh\nsleep 30\necho outra-pessoa\n", 2))
        self.assertLess(time.monotonic() - inicio, teto, "a decisão sai antes do Claude Code matar o hook")

    def test_linha_adversaria_de_crases_e_pastas_recusa_dentro_do_orcamento(self):
        """Segurança A1 do LOTE-LEITURA-HOOK: 60 `cd` e 60 crases aninhadas terminando em push com --no-verify refaziam a
        conferência 37 630 vezes (10,9 s, acima do timeout do hooks.json, e o Claude Code libera o comando que o hook não
        decidiu a tempo). O `conformidade` recusa (saída 2) em uma fração do prazo. TESTE-HEREDOCS-ORCAMENTO-ESTAVEL: o
        orçamento (metade do timeout) é da CPU do hook (`medir_o_hook`), e não do relógio que a carga alonga."""
        limite = min(h["timeout"] for g in json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
                     for h in g["hooks"] if h["args"][-1].endswith("/conformidade.py"))
        dados = json.loads((FIXTURES / "conformidade" / f"{FIXTURE_DE_ORCAMENTO}.json")
                           .read_text(encoding="utf-8"))
        comando = dados["entrada"]["tool_input"]["command"]
        self.assertGreaterEqual(comando.count("cd d"), 60, "a linha adversária tem as 60 pastas")
        self.assertGreaterEqual(comando.count("`echo"), 60, "a linha adversária tem as 60 crases aninhadas")
        self.assertTrue(comando.endswith("--no-verify origin feature/x`"), "e termina na ação que a base recusava")
        custo, parede = self.medir_o_hook(dados, limite / 2)
        self.assertLess(custo, limite / 2, f"a decisão sai bem antes do Claude Code matar o hook ({parede:.2f} s de parede)")
        # A1 do review: o custo de cada conferência cresce com o corpo; 20 `cd` e 19 crases distintas de 5 a 20 KB
        # (a de 8 KB tem 152 KB e passava de 14 s com o teto só por contagem). A base recusava pela rede da ADR 0011.
        for pastas, crases, kb in ((20, 19, 5), (20, 19, 8), (15, 25, 20)):
            corpo = " ".join(f"`echo \\`echo \\\\\\`ls\\\\\\`\\` c{i} {'a' * kb * 1024}`" for i in range(crases))
            linha = " && ".join(f"cd d{i}" for i in range(pastas)) + f" && {corpo} `git push --no-verify origin feature/x`"
            with self.subTest(pastas=pastas, crases=crases, kb=kb):
                self.assertGreater(len(linha), crases * kb * 1024)
                grande = json.loads(json.dumps(dados))
                grande["entrada"]["tool_input"]["command"] = linha
                custo, parede = self.medir_o_hook(grande, limite / 2)
                self.assertLess(custo, limite / 2, f"a linha grande também sai antes do prazo ({parede:.2f} s de parede)")
        # Recomendação do review (volta 3): uma conferência só de 290 mil caracteres levava 4,2 s, perto do timeout com a
        # máquina carregada; o teto de caracteres fica em cerca de 150 mil, e a linha logo acima dele recusa por ele.
        _, conformidade, _ = modulos_dos_hooks()
        self.assertLessEqual(conformidade.TETO_DE_CARACTERES, 150_000)
        grande = json.loads(json.dumps(dados))
        grande["entrada"]["tool_input"]["command"] = ("echo " + "a" * conformidade.TETO_DE_CARACTERES
                                                      + " && git push --no-verify origin feature/x")
        grande["esperado"] = {"codigo": 2, "stderr": "linha longa demais"}
        custo, parede = self.medir_o_hook(grande, limite / 2)
        self.assertLess(custo, limite / 2, f"a recusa pelo teto sai antes do prazo ({parede:.2f} s de parede)")

    def test_prazo_do_merge(self):  # v0455: o `gh pr merge` decide com PRAZO_DO_MERGE_S; o resto, com os 3 s
        """Os fixtures com `prazo_de_producao` (tests/hooks/parecer/v0455-*.json), com o vigia de produção e um `git` lento
        no PATH: o merge com 3,5 s de git libera; o `gh pr create` e o `git merge` com o mesmo git recusam em 3 s; o merge
        com 9 s recusa em 7,5 s, antes do timeout do hooks.json. Os merges que liberam rodam em série, depois, com a CPU de
        cada hook medida sozinha (`liberar_ou_provar_a_carga`, DEFEITO-TESTES-DE-PRAZO-SOB-CARGA)."""
        casos = [(f"{f.hook}/{f.caminho.stem}", f) for f in minimo(self.de_prazo, 4, "fixtures de prazo de produção")]
        merges = [c for c in casos if c[1].hook == "parecer" and c[1].dados["esperado"]["codigo"] == 0]
        minimo(merges, 3, "merges que liberam no prazo longo")
        verificados = self.executar_em_lote([c for c in casos if c not in merges])
        for nome, f in merges:
            with self.subTest(fixture=nome):
                verificados += 1
                self.liberar_ou_provar_a_carga(nome, f)
        self.assertEqual(verificados, len(casos))

    def liberar_ou_provar_a_carga(self, nome, f):
        """Roda o fixture que libera; a recusa só passa se `carga_explica_a_recusa`, medida na CPU dos filhos deste processo
        (sem outro fixture rodando junto), no relógio e na parcela da `referencia_da_cpu` no mesmo intervalo, e deixa uma
        linha `PRAZO-CARGA` no stderr."""
        medida, original = {}, rodar

        def medido(*args, **kwargs):
            with referencia_da_cpu() as referencia:
                cpu, inicio = _cpu_dos_filhos(), _relogio()
                r = original(*args, **kwargs)
                depois, parede = _cpu_dos_filhos(), _relogio() - inicio
            medida.update(r=r, parede=parede, cpu=None if cpu is None or depois is None else depois - cpu,
                          parcela=referencia["parcela"])
            return r

        _comum, _, _ = modulos_dos_hooks()
        with mock.patch(f"{__name__}.rodar", medido):
            try:
                self.executar_fixture(f, self._pasta_temporaria(), os.getpid())
                return
            except AssertionError:
                sono = sono_do_git_lento(f.dados)
                if not carga_explica_a_recusa(medida.get("r"), medida.get("parede"), medida.get("cpu"), sono,
                                              _comum.PRAZO_DO_MERGE_S, medida.get("parcela")):
                    raise
        aproveitamento = aproveitamento_da_cpu(medida["parede"], medida["cpu"], sono, medida["parcela"])
        print(f"PRAZO-CARGA fixture={nome} parede={medida['parede']:.2f}s cpu={medida['cpu']:.2f}s sono={sono:g}s "
              f"prazo={_comum.PRAZO_DO_MERGE_S:g}s referencia={medida['parcela']:.2f} aproveitamento={aproveitamento:.2f}: "
              "recusa do vigia com disputa pela CPU medida na referência",
              file=sys.stderr, flush=True)

    def test_carga_explica_a_recusa_so_pelo_vigia_do_prazo_longo_com_disputa_provada(self):  # v0478
        """DEFEITO-TESTES-DE-PRAZO-SOB-CARGA: a recusa vale como carga só com a mensagem e o relógio do prazo longo, a CPU do
        hook mais o sono do git dentro do prazo menos a folga, a referência com no máximo `PARCELA_DE_DISPUTA` e o hook com
        ao menos `APROVEITAMENTO_MINIMO`; recusa por outro motivo, pelos 3 s, sem medida ou sem disputa provada, não."""
        _comum, _, _ = modulos_dos_hooks()
        prazo = _comum.PRAZO_DO_MERGE_S
        recusa = lambda codigo, texto: subprocess.CompletedProcess([], codigo, "", texto)  # noqa: E731
        do_vigia = recusa(2, f"R-REVIEW: o hook não decidiu em {prazo:g} s a chamada com ação crítica")
        self.assertTrue(carga_explica_a_recusa(do_vigia, prazo + 0.5, 1.0, 4.0, prazo, 0.2))
        limite = prazo - FOLGA_DA_CPU_NO_PRAZO_S - 4.0
        self.assertTrue(carga_explica_a_recusa(do_vigia, prazo, limite, 4.0, prazo, PARCELA_DE_DISPUTA),
                        "na fronteira da folga e da parcela")
        # na fronteira do aproveitamento: CPU = mínimo × relógio fora do sono × parcela
        self.assertTrue(carga_explica_a_recusa(do_vigia, prazo, APROVEITAMENTO_MINIMO * (prazo - 4.0) * 0.2, 4.0, prazo, 0.2),
                        "na fronteira do aproveitamento")
        for motivo, args in (("sem resultado", (None, prazo + 1, 1.0, 4.0, 0.2)),
                             ("liberou", (recusa(0, ""), prazo + 1, 1.0, 4.0, 0.2)),
                             ("outro código", (recusa(1, do_vigia.stderr), prazo + 1, 1.0, 4.0, 0.2)),
                             ("vigia dos 3 s", (recusa(2, "R-REVIEW: o hook não decidiu em 3 s"), prazo + 1, 1.0, 4.0, 0.2)),
                             ("recusa por regra", (recusa(2, "R-REVIEW: falta o parecer de QA"), prazo + 1, 1.0, 4.0, 0.2)),
                             ("relógio abaixo do prazo", (do_vigia, prazo - 0.01, 1.0, 4.0, 0.2)),
                             ("sem relógio", (do_vigia, None, 1.0, 4.0, 0.2)),
                             ("sem medida de CPU", (do_vigia, prazo + 1, None, 4.0, 0.2)),
                             ("sem medida da referência", (do_vigia, prazo + 1, 1.0, 4.0, None)),
                             ("CPU passa da folga", (do_vigia, prazo + 1, limite + 0.01, 4.0, 0.2)),
                             ("referência sem disputa", (do_vigia, prazo, 2.9, 4.0, PARCELA_DE_DISPUTA + 0.01)),  # aproveitamento 1,4
                             ("hook parado na disputa", (do_vigia, prazo, APROVEITAMENTO_MINIMO * (prazo - 4.0) * 0.2 - 0.01,
                                                         4.0, 0.2)),
                             # S1 do review: 3,8 s de sono a mais, medidos aqui com a máquina em carga 24
                             ("S1, sono que não é fila", (do_vigia, PAREDE_DA_S1_S, CPU_DA_S1_S, 4.0, PARCELA_DA_S1))):
            with self.subTest(motivo=motivo):
                self.assertFalse(carga_explica_a_recusa(*args[:4], prazo, args[4]))
        self.assertEqual(aproveitamento_da_cpu(8.0, 1.0, 8.0, 0.5), 0.0, "sem relógio fora do sono")
        self.assertEqual(aproveitamento_da_cpu(9.0, 1.0, 4.0, 0.0), 0.0, "referência sem CPU")
        self.assertEqual(sono_do_git_lento(json.loads((FIXTURES / "parecer/v0455-merge-com-git-lento-decide-no-prazo-longo.json")
                                                      .read_text(encoding="utf-8"))), 3.5)
        self.assertEqual(sono_do_git_lento({"arquivos": {}}), 0.0)

    def test_referencia_da_cpu_mede_a_parcela_do_relogio(self):  # v0478
        """A referência gasta CPU durante o bloco e devolve a parcela do relógio que teve (entre 0 e pouco mais de 1); com o
        processo da referência morto antes do fim, a parcela fica sem medida."""
        with referencia_da_cpu() as referencia:
            time.sleep(0.3)
        self.assertIsNotNone(referencia["parcela"])
        self.assertGreater(referencia["parcela"], 0.0)
        self.assertLessEqual(referencia["parcela"], 1.1)
        original = subprocess.Popen

        def morre_cedo(*args, **kwargs):
            p = original(*args, **kwargs)
            p.stdout.readline()
            p.kill()
            p.wait()
            return p
        with mock.patch(f"{__name__}.subprocess.Popen", morre_cedo), referencia_da_cpu() as referencia:
            pass
        self.assertIsNone(referencia["parcela"])

    def test_liberar_ou_provar_a_carga_aceita_so_a_recusa_explicada_pela_carga(self):  # v0478
        """O fixture de merge que libera, com o hook trocado por uma recusa: a do vigia do prazo longo com CPU folgada e disputa
        provada passa (linha PRAZO-CARGA); com a CPU acima da folga, pelo vigia dos 3 s ou com a referência livre, reprova;
        e a recusa de regra de verdade, também."""
        _comum, _, _ = modulos_dos_hooks()
        prazo = _comum.PRAZO_DO_MERGE_S
        f = Fixture(FIXTURES / "parecer/v0455-merge-com-git-lento-decide-no-prazo-longo.json")
        do_vigia = f"R-REVIEW: o hook não decidiu em {prazo:g} s"
        for texto_da_recusa, cpu, parcela, passa in ((do_vigia, 2.0, 0.3, True), (do_vigia, 3.5, 0.3, False),
                                                     ("R-REVIEW: o hook não decidiu em 3 s", 2.0, 0.3, False),
                                                     (do_vigia, 2.9, 0.9, False)):  # aproveitamento 0,72: só a parcela reprova
            relogios, cpus = iter([0.0, prazo + 0.5]), iter([0.0, cpu])

            @contextlib.contextmanager
            def referencia_falsa(valor=parcela):
                medida = {"parcela": None}
                yield medida
                medida["parcela"] = valor
            falso = lambda *a, **k: subprocess.CompletedProcess([], 2, "", texto_da_recusa)  # noqa: E731
            with self.subTest(recusa=texto_da_recusa, cpu=cpu, parcela=parcela), mock.patch(f"{__name__}.rodar", falso), \
                    mock.patch(f"{__name__}._relogio", lambda: next(relogios)), \
                    mock.patch(f"{__name__}._cpu_dos_filhos", lambda: next(cpus)), \
                    mock.patch(f"{__name__}.referencia_da_cpu", referencia_falsa), \
                    contextlib.redirect_stderr(io.StringIO()) as erro:
                if passa:
                    self.liberar_ou_provar_a_carga("parecer/caso", f)
                    self.assertRegex(erro.getvalue(), r"PRAZO-CARGA fixture=parecer/caso .* referencia=0\.30 "
                                                      r"aproveitamento=\d+\.\d{2}: recusa do vigia com disputa pela CPU")
                else:
                    with self.assertRaises(AssertionError):
                        self.liberar_ou_provar_a_carga("parecer/caso", f)
        dados = json.loads(json.dumps(f.dados))
        dados["arquivos"]["lento/git"][1] = trocar(dados["arquivos"]["lento/git"][1], "sleep 3.5", "sleep 0")
        del dados["git"][2]  # sem os pareceres
        with self.assertRaises(AssertionError):  # recusa de regra (R-REVIEW sem review), rápida: nada de carga
            self.liberar_ou_provar_a_carga("parecer/sem-pareceres", Fixture(f.caminho, dados))

    def test_liberar_ou_provar_a_carga_recusa_a_sonda_s1(self):  # v0478, A1 do review
        """A sonda S1 do review, de verdade e só na direção da recusa (BP1, E37.16): o 1.o git dorme 12 s a mais que os 3,5 s
        do fixture, o vigia de 7,5 s recusa e a recusa não passa como carga (o tempo a mais é sono, não fila da CPU: o hook não
        aproveita a parcela da referência). Com os 3,8 s de antes, a folga de 0,2 s deixava a máquina rápida liberar
        ('AssertionError not raised' no CI); a carga só alonga o sono, e a fronteira do prazo longo fica com a S1 pequena
        (`SondaS1ComRelogioFalso`, relógio falso). O sono a mais não segura os tubos do hook (redirecionado).
        O hook e a recusa do vigia são reais; a parcela da referência, a CPU e o relógio do hook são os da S1 medidos no
        review (`PAREDE_DA_S1_S`, `CPU_DA_S1_S`, `PARCELA_DA_S1`), não os da hora (E33.6): o mínimo de aproveitamento com
        a parcela 0,36 e o relógio de 8,15 s é 0,75 s de CPU, e o hook gasta de 0,13 s (bytecode pronto) a mais de 1 s
        (bytecode refeito numa CPU mais cara e livre) com o mesmo sono, então a CPU medida decidia pela máquina."""
        _comum, _, _ = modulos_dos_hooks()
        f = Fixture(FIXTURES / "parecer/v0455-merge-com-git-lento-decide-no-prazo-longo.json")
        dados = json.loads(json.dumps(f.dados))
        linha = dados["arquivos"]["lento/git"][1]
        self.assertIn("sleep 3.5;", linha, "o sono do fixture, onde a S1 soma os 12 s")
        dados["arquivos"]["lento/git"][1] = linha.replace(
            "sleep 3.5;", "sleep 3.5; sleep 12 </dev/null >/dev/null 2>&1;")  # 15,5 s de git contra 7,5 s: só a recusa
        recusas, original = [], rodar

        def rodar_e_guardar(*args, **kwargs):
            recusas.append(original(*args, **kwargs))
            return recusas[-1]
        relogios, cpus = iter([0.0, PAREDE_DA_S1_S]), iter([0.0, CPU_DA_S1_S])

        @contextlib.contextmanager
        def referencia_da_s1():
            medida = {"parcela": None}
            yield medida
            medida["parcela"] = PARCELA_DA_S1
        with contextlib.redirect_stderr(io.StringIO()) as erro, self.assertRaises(AssertionError), \
                mock.patch(f"{__name__}.rodar", rodar_e_guardar), mock.patch(f"{__name__}._relogio", lambda: next(relogios)), \
                mock.patch(f"{__name__}._cpu_dos_filhos", lambda: next(cpus)), \
                mock.patch(f"{__name__}.referencia_da_cpu", referencia_da_s1):
            self.liberar_ou_provar_a_carga("parecer/s1", Fixture(f.caminho, dados))
        self.assertNotIn("PRAZO-CARGA", erro.getvalue())
        # a recusa que chegou ao critério é a do vigia do prazo longo: só o aproveitamento a separa da carga (mutante M1)
        self.assertEqual(len(recusas), 1)
        self.assertEqual(recusas[0].returncode, 2, recusas[0].stderr)
        self.assertIn(f"não decidiu em {_comum.PRAZO_DO_MERGE_S:g} s", recusas[0].stderr)

    def test_prazo_do_merge_abaixo_do_timeout_do_hooks_json(self):  # v0455
        """O prazo do `gh pr merge` (`PRAZO_DO_MERGE_S`) passa do prazo comum e fica abaixo do `timeout` do parecer no
        hooks.json com folga de 2 s (a subida do Python e a recusa): senão o Claude Code mata o hook e libera o merge."""
        _comum, _, parecer = modulos_dos_hooks()
        d = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        limites = [h["timeout"] for grupos in d["hooks"].values() for g in grupos for h in g["hooks"]
                   if any(a.endswith("/hooks/parecer.py") for a in h.get("args", []))]
        self.assertTrue(limites, "o parecer.py no hooks.json")
        self.assertGreater(_comum.PRAZO_DO_MERGE_S, _comum.PRAZO_DA_DECISAO_S)
        self.assertLessEqual(_comum.PRAZO_DO_MERGE_S, min(limites) - 2)
        self.assertRegex("gh pr merge 12 --squash", parecer.MERGE_DE_PR)
        self.assertNotRegex("gh pr create --title merge", parecer.MERGE_DE_PR)

    def test_merge_de_pr_na_duvida_fica_com_o_prazo_comum(self):  # v0456, A1 da segurança da 0.45.5
        """A linha que o leitor não lê (heredoc em dúvida, `tirar_heredocs` dá ValueError) não ganha o prazo longo, nem
        com `gh pr merge` por extenso: na dúvida, os 3 s (menos tempo, nunca uma liberação)."""
        _, _, parecer = modulos_dos_hooks()
        duvida = "gh pr merge feature/x <<EOF\n$(id)\nEOF"
        self.assertIsNone(parecer.MERGE_DE_PR.search(duvida))
        self.assertTrue(parecer.MERGE_DE_PR.search("gh pr merge feature/x <<'EOF'\nx\nEOF"))

    def test_timeout_de_rede_dos_hooks_abaixo_do_hooks_json(self):
        """Segurança A1: todo subprocesso de rede dos hooks (`gh`, `curl`, `git fetch`...) tem limite de tempo menor que o
        menor timeout do hooks.json; senão o Claude Code mata o hook e o comando segue (falha aberta)."""
        import ast
        d = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        limite = min(h["timeout"] for grupos in d["hooks"].values() for g in grupos for h in g["hooks"])
        rede, git_rede = {"gh", "curl", "wget", "ssh"}, {"fetch", "pull", "push", "ls-remote", "clone"}
        achados = []
        for arquivo in minimo(sorted(HOOKS.glob("*.py")), 5, "scripts de hook"):
            arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
            constantes = {alvo.id: no.value.value for no in arvore.body if isinstance(no, ast.Assign)
                          and isinstance(no.value, ast.Constant) for alvo in no.targets if isinstance(alvo, ast.Name)}
            for funcao in (n for n in ast.walk(arvore) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))):
                listas = [n for n in ast.walk(funcao) if isinstance(n, ast.List) and n.elts
                          and isinstance(n.elts[0], ast.Constant)]
                de_rede = [n for n in listas if n.elts[0].value in rede or n.elts[0].value == "git" and any(
                    isinstance(e, ast.Constant) and e.value in git_rede for e in n.elts[1:])]
                if not de_rede:
                    continue
                prazos = [k.value for n in ast.walk(funcao) if isinstance(n, ast.Call) for k in n.keywords if k.arg == "timeout"]
                with self.subTest(arquivo=arquivo.name, funcao=funcao.name):
                    achados.append(funcao.name)
                    self.assertTrue(prazos, "subprocesso de rede sem timeout")
                    for prazo in prazos:
                        valor = prazo.value if isinstance(prazo, ast.Constant) else constantes.get(getattr(prazo, "id", None))
                        self.assertIsInstance(valor, (int, float), f"timeout não resolvido: {ast.dump(prazo)}")
                        self.assertLess(valor, limite, f"timeout {valor} s não fica abaixo dos {limite} s do hooks.json")
        minimo(achados, 1, "subprocessos de rede nos hooks")

    def test_rotulo_so_dono_erro_inesperado_falha_fechado(self):
        """Revisão (4) e segurança R3: erro do analisador que não é ValueError barra na sessão do Forge quando a linha
        cita o rótulo (mesmo com a conta do dono: o hook não pôde decidir); a linha que não cita segue a regra geral."""
        for comando, codigo in {"gh pr edit 70 --add-label afrouxa-regra": 2, "gh pr edit 70 --add-label bug": 0,
                                "gh pr edit 70 --add-label afrouxa\\\n-regra": 2,  # HOOK-CONTINUACAO-LINHA
                                "gh api graphql -f query='mutation { addLabelsToLabelable(input:{}) { x } }'": 2}.items():
            with self.subTest(comando=comando):
                tmp = self._pasta_temporaria()
                f = Fixture.__new__(Fixture)
                f.caminho, f.hook = tmp / "conformidade" / "caso.json", "conformidade"
                f.dados = self.dados_da_sessao_do_forge(comando, "#!/bin/sh\necho Rodrigo-Isensee\n", codigo)
                raiz, entrada = f.montar(tmp, os.getpid())
                envoltorio = tmp / "envoltorio.py"
                envoltorio.write_text(
                    f"import sys\nsys.path.insert(0, {str(HOOKS)!r})\nimport conformidade\n"
                    "def quebra(*a, **k):\n    raise RuntimeError('quebra de teste')\n"
                    "conformidade.conteudos_de_crase = quebra\n"
                    "conformidade.executar('conformidade', conformidade.principal, conformidade.CRITICO)\n", encoding="utf-8")
                env = ambiente_limpo()
                env.pop("FORGE_GUARDA_ABERTA", None)
                env.update({k: v.replace("{tmp}", str(tmp)) for k, v in f.dados["env"].items()})
                r = subprocess.run([sys.executable, str(envoltorio)], input=json.dumps(entrada), cwd=raiz, env=env,
                                   capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, codigo, r.stderr)
                if codigo:
                    self.assertIn("R-CONTRIB: erro interno ao conferir o rótulo afrouxa-regra", r.stderr)

    def test_crase_so_citada_nao_e_destino_opaco(self):
        """E1.2975 (HOOK-CONFORMIDADE-FALSO-POSITIVO, opção A do dono de 15/12): a crase só entre aspas simples ou escapada,
        na linha como veio (nível 0), é texto do script do `sed -i`, não destino que o hook não sabe; vermelho na base. A
        crase ou variável de verdade no destino, a mesma palavra também fora de aspas, o texto de `bash -c` e `eval` entre
        aspas duplas (a expansão de fora vira código), o caminho protegido e os contraexemplos da medida seguem recusados."""
        c, opaco = "`", "R-CONFORMIDADE: destino de $(…), crase ou variável"
        nao_modela = "com ação crítica: o hook não modela"
        casos = {f"sed -i 's/a/{c}b{c}/' src/app.js": "", f"sed -i -e 's/a/{c}b{c}/' src/app.js": "",
                 f"sed -i s/a/\\{c}b\\{c}/ src/app.js": "", f"sed -i '{c}' src/app.js": "", "sed -i 's/a/b/' 'src/a$b'": "",
                 f"cd src && sed -i 's/a/{c}b{c}/' app.js && grep -c b app.js": "",
                 f"sed -i 's/a/b/' {c}cat lista{c}": opaco, f"echo '{c}cat lista{c}'; sed -i 's/a/b/' {c}cat lista{c}": opaco,
                 f"D='{c}x{c}'; sed -i 's/a/b/' $D": opaco, f"sed -i 's/a/b/' \"{c}cat lista{c}\"": opaco,
                 "sed -i 's/a/b/' $(cat lista)": opaco, f"bash -c \"sed -i 's/a/{c}cat x{c}/' src/app.js\"": opaco,
                 "bash -c \"sed -i 's/a/$(cat x)/' src/app.js\"": opaco, f"eval \"sed -i 's/a/{c}cat x{c}/' src/app.js\"": opaco,
                 f"sed -i 's/{c}a{c}/b/' .git/config": "R-CONFORMIDADE: configuração do git",
                 f"sed -i 's/{c}a{c}/b/' docs/security/x.md": "R-CONFORMIDADE: parecer e postura de segurança",
                 f"sed -i 's/a/{c}b{c}/w .git/config' src/app.js": f"`crase` {nao_modela}",
                 f"python3 - <<'EOF'\nprint('{c}docs/qa{c}')\nEOF": "na chamada com heredoc e ação crítica",
                 f"cat > notas.md <<EOF\nveja {c}docs/qa{c}\nEOF": f"`heredoc` {nao_modela}",
                 f"cat > .git/hooks/pre-commit <<'EOF'\n# x {c}y{c}\nEOF": "R-CONFORMIDADE: hooks do git"}
        entradas = [({"tool_name": "Bash", "tool_input": {"command": comando}}, stderr) for comando, stderr in casos.items()]
        entradas.append(({"tool_name": "Write", "tool_input": {"file_path": "{raiz}/src/a$b.js", "content": "x"}}, ""))  # sem linha
        for entrada, stderr in entradas:
            with self.subTest(entrada=entrada["tool_input"]):
                self.rodar_dados({"arquivos": {"src/app.js": "a\n"}, "env": {"HOME": "{tmp}/home"},
                                  "entrada": {**entrada, "agent_type": "forge:tech-lead", "hook_event_name": "PreToolUse",
                                              "tool_use_id": "toolu_9"},
                                  "esperado": {"codigo": 2, "stderr": stderr} if stderr else {"codigo": 0}})

    def test_destino_sem_cifrao_nem_crase_nao_rele_a_linha(self):  # E1.2989 (CORPUS-CUSTO-CONTADOR)
        """E1.2975, volta 1: o destino sem `$` nem crase (quase todos) não relê a linha pelo `so_citado` (a releitura
        custava 214 passos no corpus dos hooks); o destino com eles, no nível 0, a relê uma vez e, só citado, passa."""
        _, conformidade, _ = modulos_dos_hooks()
        guarda = conformidade.Guarda(mock.Mock(raiz=RAIZ), conformidade.politica(), "dev")
        guarda.texto_da_linha = "sed -i 's/a/`b`/' src/app.js"
        with mock.patch.object(conformidade, "expansao_por_palavra", wraps=conformidade.expansao_por_palavra) as lida:
            self.assertIsNone(guarda.destino_opaco("src/app.js", RAIZ))
            self.assertEqual(lida.call_count, 0, "o destino literal não relê a linha")
            self.assertIsNone(guarda.destino_opaco("s/a/`b`/", RAIZ))
            self.assertEqual(lida.call_count, 1, "a palavra com crase relê a linha uma vez")

    def test_contrib_graphql_por_caminho_na_sessao_de_projeto(self):
        """Segurança R4: na sessão de projeto, `/graphql` e a URL completa do GraphQL valem como `graphql` (R-CONTRIB)."""
        consulta = "mutation { closePullRequest(input:{pullRequestId:\"X\"}) { clientMutationId } }"
        casos = {f"gh api /graphql -f query='{consulta}'": 2, f"gh api https://api.github.com/graphql -f query='{consulta}'": 2,
                 "gh api /graphql -f query='mutation { addLabelsToLabelable(input:{labelableId:\"X\"}) { x } }'": 2,
                 "gh api 'graphql?a=1' -f query='mutation { updatePullRequest(input:{}) { x } }'": 2,
                 "gh api /graphql -f query='query { viewer { login } }'": 0}
        for comando, codigo in casos.items():
            with self.subTest(comando=comando):
                esperado = {"codigo": codigo, **({"stderr": "R-CONTRIB: gh api"} if codigo else {})}
                self.rodar_dados({"arquivos": {"src/app.js": "v1\n"}, "env": {"HOME": "{tmp}/home"},
                                  "entrada": {"tool_name": "Bash", "tool_input": {"command": comando},
                                              "hook_event_name": "PreToolUse", "tool_use_id": "toolu_9"},
                                  "esperado": esperado})

    def test_marca_de_projeto_por_raiz_e_nunca_apagada(self):
        """A chave da marca é a raiz da cópia de trabalho: a worktree irmã tem marca própria e não herda a do clone; o
        `SessionStart` só grava, nunca apaga."""
        import _comum
        tmp = self._pasta_temporaria()
        clone, wt = tmp / "clone", tmp / "wt"
        clone.mkdir()
        git("init", "-q", "-b", "develop", cwd=clone)
        git("config", "user.email", "t@example.com", cwd=clone)
        git("config", "user.name", "Teste", cwd=clone)
        (clone / ".forge").mkdir()
        (clone / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        git("add", "-A", cwd=clone)
        git("commit", "-q", "-m", "base", cwd=clone)
        git("worktree", "add", "-q", "-b", "melhoria/w", str(wt), cwd=clone)
        self.assertNotEqual(_comum.marca_de_projeto(clone), _comum.marca_de_projeto(wt))
        self.assertEqual(_comum.marca_de_projeto(clone).parent, _comum.marca_de_projeto(wt).parent)
        _comum.marcar_projeto(clone)
        (wt / ".forge" / "versao").unlink()
        self.assertTrue(_comum.projeto_marcado(clone))
        self.assertFalse(_comum.projeto_marcado(wt), "a worktree irmã não herda a marca do clone")
        self.assertIsNone(_comum.raiz_do_projeto(wt))
        _comum.marcar_projeto(wt)  # sem `.forge/versao`: não grava e, sobretudo, não apaga a marca do clone
        self.assertTrue(_comum.marca_de_projeto(clone).is_file())

    def test_cada_hook_tem_caso_que_passa_e_que_bloqueia(self):
        scripts = {p.stem for p in minimo(HOOKS.glob("*.py"), 5, "scripts de hook") if not p.name.startswith("_")}
        self.assertEqual({f.hook for f in self.fixtures}, scripts)
        for hook in scripts:
            codigos = {f.dados["esperado"]["codigo"] for f in self.fixtures if f.hook == hook}
            nomes = {f.caminho.stem for f in self.fixtures if f.hook == hook}
            with self.subTest(hook=hook):
                self.assertEqual(codigos, {0} if hook in ("vigia", "doutor", "ambiente", "ordens", "decisao", "salvar", "estado", "aviso_segredo", "medir-maquina") else {0, 2})  # o aviso_segredo (BP10, item 21: só systemMessage), o vigia, o doutor, o ambiente, o ordens (emenda "ordens em vigor" da ADR 0003), o estado (emenda "estado na pergunta do dono"), o decisao (R-DECISAO, fatia L28a) e o pesado (E14.588: a tarefa comum espera e segue com o aviso; o mutante e a suíte dirigida recusam, código 2, no teto da fila) avisam; o salvar (D6 a) só grava na cópia
                self.assertIn("sem-forge-versao", nomes)
                self.assertIn("erro-interno", nomes)
                if hook == "ordens":  # a emenda pede também os casos do teto e do arquivo ausente
                    self.assertLessEqual({"teto-linhas-avisa-sem-cortar", "teto-caracteres-avisa-sem-cortar",
                                          "arquivo-ausente-silencio"}, nomes)

    def test_hooks_json(self):
        d = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        no_prompt = {h["args"][-1].rsplit("/", 1)[-1] for g in d["hooks"].get("UserPromptSubmit", []) for h in g["hooks"]}
        self.assertEqual(no_prompt, {"ordens.py", "estado.py", "aviso_segredo.py"},
                         "no UserPromptSubmit só o ordens e o estado injetam contexto (emendas \"ordens em vigor\" e \"estado na pergunta do dono\" da ADR 0003); o aviso_segredo (BP10, item 21) só avisa o usuário (systemMessage)")
        self.assertNotIn("additionalContext", (HOOKS / "vigia.py").read_text(encoding="utf-8").replace(
            "nunca `additionalContext`", ""), "o vigia só avisa o usuário (systemMessage)")
        for evento in ("SessionStart", "Stop"):  # SessionStart: o stdout vira contexto do modelo (ADR 0003, item 1)
            comandos = {h["args"][-1].rsplit("/", 1)[-1] for g in d["hooks"].get(evento, []) for h in g["hooks"]}
            permitidos = {"vigia.py", "doutor.py", "_maquina.py"} | ({"ambiente.py", "ordens.py"} if evento == "SessionStart" else set()) | ({"meta.py", "decisao.py", "recibo.py"} if evento == "Stop" else set())  # 0.44.2: S4/S6, sem stdout; E172.15: o decisao só com systemMessage; E14.854: o recibo só pelo stderr
            self.assertLessEqual(comandos, permitidos, f"só o vigia e o doutor (sem stdout no SessionStart), o ambiente (exceção da emenda da ADR 0003, E2.54), o ordens (emenda \"ordens em vigor\" da ADR 0003) e, no Stop, o meta, o decisao (só aviso ao usuário, R-DECISAO; ADR 0003, item 1) e o recibo (saída 2, uma vez) ficam em {evento}")
        self.assertNotIn("print(", (HOOKS / "meta.py").read_text(encoding="utf-8"), "o meta não escreve no stdout: recusa só pelo stderr")
        self.assertNotIn("print(", (HOOKS / "recibo.py").read_text(encoding="utf-8"), "o recibo não escreve no stdout: volta só pelo stderr")
        decisao = (HOOKS / "decisao.py").read_text(encoding="utf-8").replace("nunca `additionalContext` nem `decision`", "")
        for chave in ("additionalContext", "decision"):  # o decisao só avisa o usuário (systemMessage): nem contexto nem bloqueio
            self.assertNotIn(chave, decisao, f"o decisao não devolve {chave} (ADR 0003, item 1)")
        self.assertNotIn("meta.py", {h["args"][-1].rsplit("/", 1)[-1] for g in d["hooks"].get("SessionStart", []) for h in g["hooks"]})
        usados = set()
        for evento, grupos in d["hooks"].items():
            for g in grupos:
                for h in g["hooks"]:
                    with self.subTest(evento=evento, matcher=g.get("matcher")):
                        self.assertEqual(h["command"], "python3", "forma exec, sem shell")
                        # 0.44.2: o pesado espera a vez no PreToolUse (orkastery 5, teto 240 s) e o meta roda as checagens no Stop (S4)
                        # D6 (a), v0481 E11.2: o salvar faz o commit na cópia no SubagentStop (prazo total de 50 s)
                        espera = {("PreToolUse", "pesado.py"): 300, ("Stop", "meta.py"): 300, ("SubagentStop", "salvar.py"): 60,
                                  ("PreToolUse", "parecer.py"): 45}.get(  # E900.398: a conferência da promoção
                            (evento, h["args"][-1].rsplit("/", 1)[-1]), 10)
                        self.assertEqual(h.get("timeout"), espera, "sem timeout, o padrão do Claude Code é 600 s")
                        # HOOK-ERRO-LIBERA (C6): sem o site do usuário (`usercustomize`, `.pth`) nem as PYTHON* do ambiente
                        self.assertEqual(h["args"][:-1], ["-s", "-E"], "python3 -s -E <hook>")
                        rel = h["args"][-1].replace("${CLAUDE_PLUGIN_ROOT}/", "")
                        self.assertTrue((RAIZ / rel).is_file(), rel)
                        usados.add(Path(rel).stem)
        minimo(usados, 5, "hooks registrados em hooks.json")
        self.assertEqual(usados - {"_maquina"}, {f.hook for f in self.fixtures})  # MP2: o registro se testa em test_maquina
        self.assertIn("segundo_plano", usados, "v049 P1d: o segundo_plano fica no hooks.json")
        matchers = {g.get("matcher") for g in d["hooks"]["PreToolUse"]}
        self.assertIn("Agent|Task", matchers)

    def test_medicao_do_proc_real_nao_quebra(self):
        sys.path.insert(0, str(HOOKS))
        import agentes
        carga, memoria, total = agentes.medir()
        self.assertTrue(carga is None or carga >= 0)
        self.assertTrue(memoria is None or memoria > 0)
        self.assertTrue(total is None or total >= (memoria or 0))
        self.assertEqual(agentes.medir(Path("/nao/existe")), (None, None, None))
        self.assertTrue((agentes.nucleos() or 1) >= 1)

    def test_faixas_do_teto_segue_o_hardware(self):
        """R-TETO (R-TETO-DISPONIBILIDADE, 2026-11-06): bloqueia só com MemAvailable <= piso (padrão 2 GB, `piso_memoria_gb`); o load
        não trava; o teto é nproc."""
        sys.path.insert(0, str(HOOKS))
        import agentes
        casos = [  # (load, disponível, total, nproc, carga alta)
            (3, 6, 8, 16, False), (12.8, 6, 8, 16, False), (6.4, 8, 16, 8, False), (0.8, 8, 16, 1, False), (50, 2.1, 4, 1, False),
            (0.1, 2.0, 16, 8, True), (0.1, 1.0, 4, 8, True), (0.1, 2.01, 16, 8, False)]
        for carga, memoria, total, nproc, alta in casos:
            with self.subTest(carga=carga, memoria=memoria, total=total, nproc=nproc):
                self.assertEqual(agentes.carga_alta(carga, memoria, total, nproc), alta)
                self.assertEqual(agentes.teto_adaptativo(carga, memoria, total, nproc), nproc)
        self.assertFalse(agentes.carga_alta(0.1, 1.5, 16, 8, agentes.piso_de_memoria({"piso_memoria_gb": 1})))
        self.assertTrue(agentes.carga_alta(0.1, 2.5, 16, 8, agentes.piso_de_memoria({"piso_memoria_gb": 3})))
        for invalido in (True, "2", 0, -1, None, [1]):
            with self.subTest(piso=invalido):
                self.assertEqual(agentes.piso_de_memoria({"piso_memoria_gb": invalido}), 2.0)
        self.assertFalse(agentes.carga_alta(1.0, None, 16.0, 8))  # sem a medida de memória: nunca é carga alta
        for faltando in range(4):  # sem uma das medidas: o teto cai no padrão 3
            medidas = [1.0, 6.0, 16.0, 8]
            medidas[faltando] = None
            self.assertEqual(agentes.teto_adaptativo(*medidas), 3)

    def test_teto_sem_leitura_nunca_passa_de_nproc(self):  # A3
        sys.path.insert(0, str(HOOKS))
        import agentes
        for nproc, esperado in ((1, 1), (2, 2), (3, 3), (8, 3), (None, 3)):
            with self.subTest(nproc=nproc):
                self.assertEqual(agentes.teto_adaptativo(None, None, None, nproc), esperado)

    def test_teto_maximo_vale_igual_sobre_o_fixo_e_o_adaptativo(self):  # A2
        sys.path.insert(0, str(HOOKS))
        import agentes
        pasta = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, pasta, True)
        (pasta / "loadavg").write_text("0.1\n", encoding="utf-8")
        (pasta / "meminfo").write_text("MemTotal: 16777216 kB\nMemAvailable: 8388608 kB\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {"FORGE_NPROC": "16"}):
            self.assertEqual(agentes.calcular_teto({"teto_agentes": 8, "teto_maximo": 5}, pasta)[0], 5)
            self.assertEqual(agentes.calcular_teto({"teto_agentes": 4, "teto_maximo": 5}, pasta)[0], 4)
            self.assertEqual(agentes.calcular_teto({"teto_maximo": 5}, pasta)[0], 5)
            self.assertEqual(agentes.calcular_teto({}, pasta)[0], 16)

    def test_nucleos_respeita_a_afinidade(self):  # A4
        sys.path.insert(0, str(HOOKS))
        import agentes
        env = {k: v for k, v in os.environ.items() if k != "FORGE_NPROC"}
        with mock.patch.dict(os.environ, env, clear=True):
            with mock.patch.object(os, "sched_getaffinity", create=True, return_value={0, 1}), \
                    mock.patch.object(os, "cpu_count", return_value=16):
                self.assertEqual(agentes.nucleos(), 2)
            with mock.patch.object(os, "sched_getaffinity", create=True, side_effect=OSError), \
                    mock.patch.object(os, "cpu_count", return_value=16):
                self.assertIsNone(agentes.nucleos())
            with mock.patch.object(os, "cpu_count", return_value=4):
                saved = getattr(os, "sched_getaffinity", None)
                if saved is not None:
                    del os.sched_getaffinity
                try:
                    self.assertEqual(agentes.nucleos(), 4)
                finally:
                    if saved is not None:
                        os.sched_getaffinity = saved

    def test_registro_de_agente_solta_so_com_prova_de_sessao_morta(self):
        """F1 (C1-1, C1-2, C1-4): `sessao_morta` só diz True com pid válido, mesmo namespace e processo inexistente;
        `vigentes` nunca levanta por causa de um registro; a casca ou o pid morto não entram no registro."""
        sys.path.insert(0, str(HOOKS))
        import agentes
        agora, ns, morto = time.time(), agentes.namespace_de_pid(), pid_morto()
        self.assertIsNotNone(ns, "o teste precisa de /proc/self/ns/pid")
        base = {"id": "a1", "desde": agora - 60}
        self.assertTrue(agentes.sessao_morta({**base, "pid": morto, "pidns": ns}))
        self.assertFalse(agentes.sessao_morta({**base, "pid": os.getpid(), "pidns": ns}))
        for pid in ("123", True, 0, -1, 1.5, None, 2 ** 63, agentes.pid_max() + 1):
            self.assertFalse(agentes.sessao_morta({**base, "pid": pid, "pidns": ns}), repr(pid))
        self.assertFalse(agentes.sessao_morta({**base, "pid": morto}))
        self.assertFalse(agentes.sessao_morta({**base, "pid": morto, "pidns": "pid:[0]"}))
        registros = [None, "x", 7, {"desde": "ontem"}, {**base, "pid": 2 ** 70, "pidns": ns}, {**base, "pid": morto, "pidns": ns}]
        with mock.patch.object(agentes.os, "kill", side_effect=PermissionError):  # sem permissão: não é prova de morte
            self.assertEqual(agentes.vigentes(registros, agora, 7200), registros[4:])
        with mock.patch.object(agentes, "sessao_morta", side_effect=RuntimeError):  # erro por registro mantém o registro
            self.assertEqual(agentes.vigentes(registros, agora, 7200), registros[4:])
        self.assertEqual(agentes.vigentes(registros, agora, 7200), registros[4:5])
        hook = mock.Mock()
        hook.campo.return_value = "s1"
        exigir(self, "proc")
        with mock.patch.object(agentes, "pid_da_sessao", return_value=os.getpid()):
            self.assertEqual(agentes.da_sessao(hook), {"pid": os.getpid(), "pidns": ns, "sessao": "s1"})
        with mock.patch.object(agentes, "pid_da_sessao", return_value=morto):  # pid que já morreu
            self.assertEqual(agentes.da_sessao(hook), {})
        with mock.patch.object(agentes, "pid_da_sessao", return_value=os.getpid()), \
                mock.patch.object(agentes, "CASCAS", {Path(f"/proc/{os.getpid()}/comm").read_text(encoding="utf-8").strip()}):
            self.assertEqual(agentes.da_sessao(hook), {})  # casca: o intermediário some depois do hook
        hook.campo.return_value = None  # sem session_id
        with mock.patch.object(agentes, "pid_da_sessao", return_value=os.getpid()):
            self.assertEqual(agentes.da_sessao(hook), {})

    def test_variaveis_de_substituicao_ficam_no_erros_log(self):  # R1
        raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, raiz, True)
        git("init", "-q", cwd=raiz)
        (raiz / ".forge").mkdir()
        (raiz / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        proc = montar_proc(raiz, {"loadavg": "0.1 0.1 0.1", "mem_gb": 8})
        entrada = {"hook_event_name": "PreToolUse", "tool_name": "Agent", "session_id": "s", "cwd": str(raiz),
                   "tool_input": {"subagent_type": "Explore", "description": "d"}}
        r = rodar("agentes", entrada, raiz, proc, {"FORGE_NPROC": "8"})
        self.assertEqual(r.returncode, 0, r.stderr)
        logs = list(raiz.glob("**/erros.log"))
        self.assertEqual(len(logs), 1, "um erros.log")
        texto = logs[0].read_text(encoding="utf-8")
        self.assertIn("agentes Aviso: FORGE_NPROC=8", texto)
        self.assertIn("agentes Aviso: FORGE_PROC=", texto)

    def test_raiz_de_estado_no_clone_do_forge(self):
        """Anti-alucinação, fatia 3: a raiz do clone do Forge (cópia principal e worktree) é achada; o projeto vem antes
        do manifesto e pasta sem manifesto não é clone."""
        sys.path.insert(0, str(HOOKS))
        import _comum
        tmp = pasta_temporaria("forge-hook-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        clone, wt, projeto, alheio = tmp / "Forge", tmp / "wt" / "aa", tmp / "proj", tmp / "alheio"
        for pasta in (clone, projeto, alheio):
            (pasta / "docs").mkdir(parents=True)
            git("init", "-q", "-b", "develop", cwd=pasta)
            git("config", "user.email", "t@example.com", cwd=pasta)
            git("config", "user.name", "Teste", cwd=pasta)
        for pasta in (clone, projeto):
            (pasta / ".claude-plugin").mkdir()
            (pasta / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}\n', encoding="utf-8")
        (projeto / ".forge").mkdir()
        (projeto / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        git("add", "-A", cwd=clone)
        git("commit", "-q", "-m", "base", cwd=clone)
        git("worktree", "add", "-q", "-b", "melhoria/x", str(wt), cwd=clone)
        self.assertEqual(_comum.raiz_de_estado(clone / "docs"), clone)
        self.assertEqual(_comum.raiz_de_estado(wt / "docs"), wt)
        self.assertEqual(_comum.raiz_de_estado(projeto / "docs"), projeto)
        self.assertIsNone(_comum.raiz_de_estado(alheio / "docs"))
        self.assertIsNone(_comum.raiz_de_estado(tmp))
        hook = _comum.Hook("parecer")
        hook.entrada = {"cwd": str(wt), "tool_input": {"command": "gh pr ready"}}
        self.assertIsNone(hook.projeto(wt))  # sem o pedido, o hook segue só nos projetos
        self.assertEqual(hook.projeto(wt, clone_do_forge=True), wt)
        self.assertEqual(hook.copia_principal().resolve(), clone.resolve())  # o estado vai para a cópia principal
        # HOME próprio: com o TMPDIR sob o ~/.forge-contrib real, a pasta do teste seria vigiada
        with mock.patch.dict(os.environ, {"HOME": str(tmp / "casa")}):
            os.environ.pop("CLAUDE_PROJECT_DIR", None)
            self.assertFalse(_comum.sessao_vigiada(hook))  # pasta corrente no clone, fora de ~/.forge-contrib
            self.assertTrue(_comum.sessao_vigiada(hook, clone_do_forge=True))
            hook.entrada["cwd"] = str(tmp)
            os.environ["CLAUDE_PROJECT_DIR"] = str(clone)  # sessão do dono em ~/Forge, pasta corrente fora dela
            self.assertTrue(_comum.sessao_vigiada(hook, clone_do_forge=True))
            erro = io.StringIO()
            with self.assertRaises(SystemExit) as saida, contextlib.redirect_stderr(erro):
                _comum.falhar_fechado(hook, re.compile(r"\bpr\b.*\bready\b"), "", clone_do_forge=True)
            self.assertEqual(saida.exception.code, 2)
            self.assertIn("erro interno do hook parecer", erro.getvalue())

    def test_suite_do_forge_e_pesada(self):
        # TA-2: no clone do Forge a suíte completa é pesada; em projeto, só o que a config lista.
        sys.path.insert(0, str(HOOKS))
        import _comum
        import pesado
        tmp = pasta_temporaria("forge-hook-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        clone, projeto = tmp / "Forge", tmp / "proj"
        for pasta in (clone, projeto):
            (pasta / ".claude-plugin").mkdir(parents=True)
            (pasta / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}\n', encoding="utf-8")
            git("init", "-q", "-b", "develop", cwd=pasta)
        (projeto / ".forge").mkdir()
        (projeto / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        suite = "python3 -m unittest discover -s tests -q"
        hook = _comum.Hook("pesado")
        raiz = hook.projeto(clone, clone_do_forge=True)
        self.assertEqual(raiz, clone)
        self.assertTrue(pesado.pesado(suite, pesado.pesados_da_raiz(hook, raiz)))
        self.assertTrue(pesado.pesado("cd tests && PYTHONPATH=. python -m unittest discover", pesado.pesados_da_raiz(hook, raiz)))
        self.assertFalse(pesado.pesado("python3 -m unittest tests.test_forge", pesado.pesados_da_raiz(hook, raiz)))
        self.assertFalse(pesado.pesado("echo python3 -m unittest discover", pesado.pesados_da_raiz(hook, raiz)))
        # D4: a suíte dividida em processos (o que o pre-push e o CI chamam) também é a suíte inteira
        for comando in ("python3 scripts/suite-paralela.py", "python scripts/suite-paralela.py",
                        "scripts/suite-paralela.py", "./scripts/suite-paralela.py",
                        "FORGE_SUITE_PROCS=2 python3 scripts/suite-paralela.py 2>&1 | tail -1",
                        ".githooks/pre-push --suite"):
            with self.subTest(comando=comando):
                self.assertTrue(pesado.pesado(comando, pesado.pesados_da_raiz(hook, raiz)))
        self.assertFalse(pesado.pesado("cat scripts/suite-paralela.py", pesado.pesados_da_raiz(hook, raiz)))
        hook = _comum.Hook("pesado")
        raiz = hook.projeto(projeto, clone_do_forge=True)
        self.assertEqual(raiz, projeto)
        self.assertFalse(pesado.pesado(suite, pesado.pesados_da_raiz(hook, raiz)))  # projeto: só o que a config lista
        self.assertFalse(pesado.pesado("python3 scripts/suite-paralela.py", pesado.pesados_da_raiz(hook, raiz)))

    def test_entrada_invalida_libera(self):
        tmp = pasta_temporaria("forge-hook-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        for hook in ("agentes", "conformidade", "parecer", "pesado", "quadro", "vigia"):
            for entrada in ("", "não é json", "[1, 2]"):
                with self.subTest(hook=hook, entrada=entrada):
                    r = subprocess.run([sys.executable, str(HOOKS / f"{hook}.py")], input=entrada, cwd=tmp,
                                       env=ambiente_limpo(), capture_output=True, text=True, timeout=30)
                    self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_politica_de_conformidade_malformada_bloqueia(self):
        """Entrada de `caminhos` sem chave ou com tipo errado: falha fechado (saída 2), não libera com KeyError."""
        base = json.loads((HOOKS / "conformidade.json").read_text(encoding="utf-8"))
        malformadas = {"sem motivo": {"caminho": ".github/", "quem": []},
                       "branch não texto": {"caminho": ".github/", "quem": [], "motivo": "m", "branch": 7},
                       "quem não lista": {"caminho": ".github/", "quem": "jarvis", "motivo": "m"},
                       "so_forge não booleano": {"caminho": ".github/", "quem": [], "motivo": "m", "so_forge": "s"},
                       "entrada não objeto": "docs/",
                       # E123.19: um caso por guarda de `entrada_valida` (mutantes em tests/mutantes/v0480-ordens-guarda-2.json)
                       "caminho vazio": {"caminho": "", "quem": [], "motivo": "m"},
                       "caminho não texto": {"caminho": 7, "quem": [], "motivo": "m"},
                       "motivo vazio": {"caminho": ".github/", "quem": [], "motivo": ""},
                       "quem com item não texto": {"caminho": ".github/", "quem": [7], "motivo": "m"},
                       "branch vazia": {"caminho": ".github/", "quem": [], "motivo": "m", "branch": ""}}
        politicas = {nome: dict(base, caminhos=[entrada, *base["caminhos"]]) for nome, entrada in malformadas.items()}
        # CUSTO-HOOK-REDUZIR: um item não texto em cada lista que `politica_valida` confere pelo `map`
        # (mutantes em tests/mutantes/v048-custo-hook-reduzir.json)
        papel, acao, gerenciador = next(iter(base["papeis"])), next(iter(base["acoes"])), next(iter(base["pacotes"]))
        politicas |= {"papel com item não texto": dict(base, papeis={**base["papeis"], papel: [7]}),
                      "ação com item não texto": dict(base, acoes={**base["acoes"], acao: [7]}),
                      "pacote com item não texto": dict(base, pacotes={
                          **base["pacotes"], gerenciador: {**base["pacotes"][gerenciador], "adicionam": [7]}}),
                      "flags congeladas com item não texto": dict(base, flags_congeladas=[7])}
        self.assertEqual(len(politicas), 14)
        for nome, politica in politicas.items():
            with self.subTest(nome):
                tmp = pasta_temporaria("forge-hook-")
                self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
                shutil.copytree(HOOKS, tmp / "plugin" / "hooks", ignore=shutil.ignore_patterns("__pycache__"))
                (tmp / "plugin" / "hooks" / "conformidade.json").write_text(json.dumps(politica), encoding="utf-8")
                raiz = tmp / "proj"
                (raiz / ".forge").mkdir(parents=True)
                (raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
                git("init", "-q", "-b", "develop", cwd=raiz)
                entrada_hook = {"tool_name": "Write", "tool_input": {"file_path": str(raiz / ".github/workflows/ci.yml")},
                                "agent_type": "forge:dev", "hook_event_name": "PreToolUse", "cwd": str(raiz)}
                env = ambiente_limpo()
                env.pop("FORGE_GUARDA_ABERTA", None)
                r = subprocess.run([sys.executable, str(tmp / "plugin" / "hooks" / "conformidade.py")],
                                   input=json.dumps(entrada_hook), cwd=raiz, env=env, capture_output=True, text=True,
                                   timeout=30)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("política de conformidade inválida", r.stderr)

    def test_aq_grava_so_nas_duas_pastas_do_clone_de_contribuicao(self):
        """FC-AQ-HOOK (ADR 0009, seção 6): o aq escreve em `~/.forge-contrib/docs/propostas/` e `.../arquitetura/` e em mais
        nenhuma pasta do clone; travessia (`..`) e link simbólico para fora são recusados."""
        casos = {
            "propostas": ("~/.forge-contrib/docs/propostas/x.md", 0, None, {}),
            "arquitetura": ("~/.forge-contrib/docs/arquitetura/x.md", 0, None, {}),
            "pedidos": ("~/.forge-contrib/docs/pedidos/x.md", 2, "R-", {}),
            "quadro": ("~/.forge-contrib/KANBAN.md", 2, "o papel aq escreve só em", {}),
            "outra pasta de docs": ("~/.forge-contrib/docs/reviews/x.md", 2, "o papel aq escreve só em", {}),
            "fora do clone": ("~/outra/docs/propostas/x.md", 2, "o papel aq escreve só em", {}),
            "travessia": ("~/.forge-contrib/docs/propostas/../pedidos/x.md", 2, "R-", {}),
            "link para fora": ("~/.forge-contrib/docs/propostas/x.md", 2, "o papel aq escreve só em",
                               {"links": {"../home/.forge-contrib/docs/propostas": "{tmp}/fora"}}),
            # Regressões da recomendação do parecer de segurança (docs/security/fc-aq-hook.md): a comparação é sensível à caixa,
            # `~/.forge-contrib` apontando para fora do home some da forma `home` e `.git/` dentro da pasta liberada é protegido.
            "maiúsculas no caminho": ("~/.forge-contrib/docs/Propostas/x.md", 2, "o papel aq escreve só em", {}),
            "maiúsculas na raiz do clone": ("~/.Forge-Contrib/docs/propostas/x.md", 2, "o papel aq escreve só em", {}),
            "clone como link para fora do home": ("~/.forge-contrib/docs/propostas/x.md", 2, "o papel aq escreve só em",
                                                  {"links": {"../home/.forge-contrib": "{tmp}/fora"}}),
            ".git aninhado em propostas": ("~/.forge-contrib/docs/propostas/e/.git/config", 2, ".git", {}),
        }
        for nome, (caminho, codigo, trecho, extra) in casos.items():
            with self.subTest(nome):
                esperado = {"codigo": codigo}
                if trecho:
                    esperado["stderr"] = trecho
                self.rodar_dados({"arquivos": {"src/app.js": "v1\n"}, "env": {"HOME": "{tmp}/home"}, **extra,
                                  "entrada": {"tool_name": "Write", "tool_input": {"file_path": caminho.replace("~", "{tmp}/home")},
                                              "agent_type": "forge-dev:aq", "hook_event_name": "PreToolUse",
                                              "tool_use_id": "toolu_9"}, "esperado": esperado})

    def test_clone_como_link_para_fora_do_home_nao_desliga_as_regras_do_home(self):
        """B1 do review de segurança da 0.43.1: com `~/.forge-contrib` como link para /workspaces/.forge-contrib
        (preparar-estacao --container), as regras `~/.forge-contrib/...` continuam barrando pelo alvo do link."""
        link = {"links": {"../home/.forge-contrib": "{tmp}/fora"}}
        casos = {"pedido pelo home": ("{tmp}/home/.forge-contrib/docs/pedidos/p1.md", link),
                 "pedido pelo alvo": ("{tmp}/fora/docs/pedidos/p1.md", link),
                 "brief pelo alvo": ("{tmp}/fora/docs/briefs/p1-dev-1.md", link),
                 "pasta real": ("{tmp}/home/.forge-contrib/docs/pedidos/p1.md", {})}
        for nome, (caminho, extra) in casos.items():
            with self.subTest(nome):
                self.rodar_dados({"arquivos": {"src/app.js": "v1\n"}, "env": {"HOME": "{tmp}/home"}, **extra,
                                  "entrada": {"tool_name": "Write", "tool_input": {"file_path": caminho},
                                              "agent_type": "forge:tech-lead", "hook_event_name": "PreToolUse",
                                              "tool_use_id": "toolu_9"}, "esperado": {"codigo": 2, "stderr": "R-"}})

    def test_escrita_permitida_malformada_bloqueia(self):
        """ADR 0009, seção 6.6: `escrita_permitida` com forma errada (ou lista vazia) falha fechado, não libera."""
        base = json.loads((HOOKS / "conformidade.json").read_text(encoding="utf-8"))
        for nome, valor in {"não objeto": ["docs/"], "papel sem lista": {"aq": "docs/propostas/"},
                            "lista vazia": {"aq": []}, "item não texto": {"aq": [7]}}.items():
            with self.subTest(nome):
                r = self.rodar_com_politica(dict(base, escrita_permitida=valor), "ls", "forge-dev:aq")
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("política de conformidade inválida", r.stderr)

    def test_apoio_pathlib_312_faz_o_caminho_longo_demais_levantar(self):
        """Pré-condição dos testes de falha fechada: com `tests/apoio_pathlib_312` no PYTHONPATH, `Path.exists` levanta o
        ENAMETOOLONG em toda versão do Python (a 3.14 o engole). Sem isso, os testes de erro interno do hook falhariam
        com `esperado 2, veio 0` e sem pista; aqui a falha aponta o apoio (HOOKS-FALHA-FECHADA-SANDBOX)."""
        codigo = ("import pathlib\n"
                  "try:\n    pathlib.Path('/' + 'a' * 300).exists()\n"
                  "except OSError as erro:\n    print(erro.errno)\n"
                  "else:\n    print('engoliu')\n")
        env = ambiente_limpo()
        env["PYTHONPATH"] = str(PATHLIB_312)
        r = subprocess.run([sys.executable, "-c", codigo], env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(r.stdout.strip(), str(errno.ENAMETOOLONG), r.stderr)

    def test_erro_interno_com_lista_de_permissao_falha_fechado(self):
        """ADR 0009, seções 6.6 e 7: erro interno na decisão do papel com `escrita_permitida` barra (o caminho não
        tem marcador crítico, e sem isso o hook liberaria). Outro papel segue a regra geral (libera)."""
        tmp = pasta_temporaria("forge-hook-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        raiz = tmp / "proj"
        (raiz / ".forge").mkdir(parents=True)
        (raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        git("init", "-q", "-b", "develop", cwd=raiz)
        ilegivel = raiz / "docs" / "propostas" / "ilegivel"  # `exists()` em pasta sem permissão levanta PermissionError
        (ilegivel / "sub").mkdir(parents=True)
        ilegivel.chmod(0)
        self.addCleanup(ilegivel.chmod, 0o755)
        if os.access(ilegivel / "sub", os.X_OK):
            self.skipTest("o processo ignora permissões de pasta (root)")
        env = ambiente_limpo()
        env.pop("FORGE_GUARDA_ABERTA", None)
        env["PYTHONPATH"] = str(PATHLIB_312)  # o PermissionError de exists() em toda versão do Python (a 3.14 o engole)
        for papel, esperado in {"forge-dev:aq": 2, "forge:dev": 0}.items():
            with self.subTest(papel):
                entrada = {"tool_name": "Write", "tool_input": {"file_path": str(ilegivel / "sub" / "x.md")},
                           "agent_type": papel, "hook_event_name": "PreToolUse", "cwd": str(raiz)}
                r = subprocess.run([sys.executable, str(HOOKS / "conformidade.py")], input=json.dumps(entrada), cwd=raiz,
                                   env=env, capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, esperado, r.stderr)
                if esperado:
                    self.assertIn("erro interno do hook conformidade para o papel aq", r.stderr)

    def rodar_com_politica(self, politica, comando, agent_type):
        """Roda o hook sobre uma cópia do plugin com a política dada; devolve o processo."""
        tmp = pasta_temporaria("forge-hook-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        shutil.copytree(HOOKS, tmp / "plugin" / "hooks", ignore=shutil.ignore_patterns("__pycache__"))
        (tmp / "plugin" / "hooks" / "conformidade.json").write_text(json.dumps(politica), encoding="utf-8")
        raiz = tmp / "proj"
        (raiz / ".forge").mkdir(parents=True)
        (raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        git("init", "-q", "-b", "develop", cwd=raiz)
        entrada_hook = {"tool_name": "Bash", "tool_input": {"command": comando}, "agent_type": agent_type,
                        "hook_event_name": "PreToolUse", "cwd": str(raiz)}
        env = ambiente_limpo()
        env.pop("FORGE_GUARDA_ABERTA", None)
        return subprocess.run([sys.executable, str(tmp / "plugin" / "hooks" / "conformidade.py")],
                              input=json.dumps(entrada_hook), cwd=raiz, env=env, capture_output=True, text=True,
                              timeout=30)

    def test_politica_com_chave_de_topo_malformada_bloqueia(self):
        """Qualquer chave de topo ausente ou com tipo errado: falha fechado (saída 2), nunca libera."""
        base = json.loads((HOOKS / "conformidade.json").read_text(encoding="utf-8"))
        sem = lambda chave: {k: v for k, v in base.items() if k != chave}
        npm_sem_congelados = {"npm": {"adicionam": ["install"]}}
        malformadas = {
            "papeis em lista": dict(base, papeis=["forge:qa-engineer"]),
            "papeis sem lista de tipos": dict(base, papeis={"qa": "forge:qa-engineer"}),
            "papeis ausente": sem("papeis"),
            "sem_agent_type não texto": dict(base, sem_agent_type=None),
            "sem_agent_type ausente": sem("sem_agent_type"),
            "papel_padrao não texto": dict(base, papel_padrao=3),
            "papel_padrao ausente": sem("papel_padrao"),
            "acoes em lista": dict(base, acoes=["dev"]),
            "acoes com valor não lista": dict(base, acoes={"instalar_pacote": "dev"}),
            "acoes ausente": sem("acoes"),
            "acoes sem ação conhecida": dict(base, acoes={}),
            "pacotes ausente": sem("pacotes"),
            "pacotes em lista": dict(base, pacotes=["npm"]),
            "pacotes: npm sem congelados": dict(base, pacotes=npm_sem_congelados),
            "pacotes: adicionam não lista": dict(base, pacotes={"npm": {"adicionam": "install", "congelados": []}}),
            "pacotes: flags_congeladas não lista": dict(
                base, pacotes={"npm": {"adicionam": [], "congelados": [], "flags_congeladas": None}}),
            "pacotes: so_arquivo não lista": dict(
                base, pacotes={"npm": {"adicionam": [], "congelados": [], "so_arquivo": "-r"}}),
            "flags_congeladas null": dict(base, flags_congeladas=None),
            "flags_congeladas ausente": sem("flags_congeladas"),
            "caminhos ausente": sem("caminhos"),
            "so_leitura em lista": dict(base, so_leitura=["conferente"]),
            "so_leitura sem comandos": dict(base, so_leitura={"papeis": ["conferente"], "saidas": []}),
            "so_leitura: saidas não lista": dict(base, so_leitura=dict(base["so_leitura"], saidas="/dev/null")),
            "so_leitura: comandos_por_papel em lista": dict(base, so_leitura=dict(base["so_leitura"], comandos_por_papel=["ls"])),
            "so_leitura: comandos_por_papel vazio": dict(base, so_leitura=dict(base["so_leitura"], comandos_por_papel={"aq": []})),
            "so_leitura: comandos do papel não lista": dict(base, so_leitura=dict(base["so_leitura"], comandos_por_papel={"aq": "ls"})),
            "so_leitura: arquivos_por_escrita_permitida não lista": dict(
                base, so_leitura=dict(base["so_leitura"], arquivos_por_escrita_permitida="aq")),
        }
        for nome, politica in malformadas.items():
            with self.subTest(nome):
                r = self.rodar_com_politica(politica, "echo oi", "forge:dev")
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("política de conformidade inválida", r.stderr)

    def test_qa_nao_instala_pacote_com_pacotes_malformado(self):
        """O furo do review: com `pacotes` malformado o `qa` rodava `npm install x`; agora o hook bloqueia."""
        base = json.loads((HOOKS / "conformidade.json").read_text(encoding="utf-8"))
        politica = dict(base, pacotes={"npm": {"adicionam": ["install"]}})
        r = self.rodar_com_politica(politica, "npm install x", "forge:qa-engineer")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("política de conformidade inválida", r.stderr)

    def test_politica_vigente_passa_na_validacao(self):
        base = json.loads((HOOKS / "conformidade.json").read_text(encoding="utf-8"))
        r = self.rodar_com_politica(base, "echo oi", "forge:dev")
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_varredura_do_vigia_nao_desce_em_pastas_ignoradas(self):
        sys.path.insert(0, str(HOOKS))
        import vigia
        tmp = pasta_temporaria("forge-hook-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        raiz = tmp / "proj"
        (raiz / ".git").mkdir(parents=True)
        (raiz / ".forge").mkdir()
        (raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        (raiz / ".claude").mkdir()
        (raiz / ".claude" / "settings.json").write_text("{}\n", encoding="utf-8")
        (raiz / ".gitignore").write_text(".forge/run/\n.claude/worktrees/\n", encoding="utf-8")
        for i in range(60):  # 6000 arquivos numa worktree do Claude Code, com node_modules
            pasta = raiz / ".claude" / "worktrees" / f"w{i % 3}" / "node_modules" / f"p{i}"
            pasta.mkdir(parents=True)
            for j in range(100):
                (pasta / f"f{j}.js").write_text("x", encoding="utf-8")
        visitadas = []
        original = os.walk

        def espiao(*a, **k):
            for pasta, dirs, nomes in original(*a, **k):
                visitadas.append(pasta)
                yield pasta, dirs, nomes
        vigia.os.walk = espiao
        try:
            self.assertEqual(sorted(vigia.hashes(raiz)), [".claude/settings.json", ".forge/versao"])
        finally:
            vigia.os.walk = original
        self.assertLess(len(visitadas), 10, "não desce em .claude/worktrees")
        git("init", "-q", "-b", "develop", cwd=raiz)
        git("-c", "user.email=t@example.com", "-c", "user.name=T", "add", "-A", cwd=raiz)
        git("-c", "user.email=t@example.com", "-c", "user.name=T", "commit", "-q", "-m", "base", cwd=raiz)
        entrada = {"cwd": str(raiz), "session_id": "s"}
        rodar("vigia", {**entrada, "hook_event_name": "SessionStart", "source": "startup"}, raiz)
        tempos = []
        for _ in range(3):
            t0 = time.perf_counter()
            r = rodar("vigia", {**entrada, "hook_event_name": "Stop"}, raiz)
            tempos.append(time.perf_counter() - t0)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
        self.assertLess(sorted(tempos)[1], 1.0, "mediana do Stop com 6000 arquivos em worktrees")

    def test_vigia_estado_e_leitura_do_git_status(self):
        sys.path.insert(0, str(HOOKS))
        import vigia
        self.assertEqual(vigia.caminho_da_linha("R  .githooks/a -> .githooks/b"), ".githooks/b")
        self.assertEqual(vigia.caminho_da_linha('?? ".claude/novo arquivo.md"'), ".claude/novo arquivo.md")
        self.assertEqual(vigia.caminho_da_linha(" M .githooks/pre-push"), ".githooks/pre-push")
        tmp = pasta_temporaria("forge-hook-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        log = tmp / "violacoes.jsonl"
        log.write_text("x" * (vigia.LIMITE_LOG + 1), encoding="utf-8")
        vigia.rotacionar(log)
        self.assertFalse(log.exists())
        self.assertTrue((tmp / "violacoes.jsonl.1").exists())
        (tmp / "t.jsonl").write_text("", encoding="utf-8")
        agora = time.time()
        estado = {"raizes": {str(tmp): {}, "/nao/existe": {}}, "git": {"/nao/existe": ["x"]},
                  "transcricoes": {str(tmp / "t.jsonl"): 0, "/nao/existe.jsonl": 0},
                  "bloqueios": [{"em": agora}, {"em": agora - 10_000}]}
        vigia.podar(estado, agora, 7200)
        self.assertEqual(list(estado["raizes"]), [str(tmp)])
        self.assertEqual(estado["git"], {})
        self.assertEqual(list(estado["transcricoes"]), [str(tmp / "t.jsonl")])
        self.assertEqual(len(estado["bloqueios"]), 1)

    def test_vv2_politica_libera_so_entrega_e_delta_e_protege_pedidos(self):  # VV-2, A1 e B2
        politica = json.loads((HOOKS / "conformidade.json").read_text(encoding="utf-8"))
        comandos = politica["so_leitura"]["comandos"]
        self.assertIn("forge-check entrega", comandos)
        self.assertIn("forge-check delta", comandos)
        self.assertEqual([c for c in comandos if c.startswith("forge-check")],
                         ["forge-check pr", "forge-check docs", "forge-check brief", "forge-check entrega", "forge-check delta"])
        protegidos = {e["caminho"]: e["quem"] for e in politica["caminhos"]}
        for caminho in ("docs/pedidos/", "~/.forge-contrib/docs/pedidos/", "docs/briefs/", "~/.forge-contrib/docs/briefs/"):
            self.assertEqual(protegidos[caminho], ["jarvis"], caminho)

    def test_cerquilha_so_abre_comentario_no_inicio_de_palavra(self):  # HOOK-COMENTARIO-SHLEX
        """Como no bash: `#` colado a uma palavra é parte dela e não esconde o resto da linha; no início de palavra
        (depois de espaço, `;`, `&`, `|` ou quebra de linha), o comentário vai até a quebra de linha, que segue
        separando comandos. Na dúvida (`(`, `)`, redirecionamento, `\r`), a linha é lida por inteiro."""
        sys.path.insert(0, str(HOOKS))
        import _comum

        def palavras(linha):
            return [p for p, _, _ in _comum.comandos(linha) if p]

        casos = {
            "echo a#; git push --force origin main": [["echo", "a#"], ["git", "push", "--force", "origin", "main"]],
            "cat a#&&git push origin main": [["cat", "a#"], ["git", "push", "origin", "main"]],
            "grep x f#; forge sugerir --fila": [["grep", "x", "f#"], ["forge", "sugerir", "--fila"]],
            "ls # nota; git push --force": [["ls"]],
            "ls;#nota; git push": [["ls"]],
            "ls&&#x|y": [["ls"]],
            "# só comentário": [],
            "ls # nota\ngit push --force origin main": [["ls"], ["git", "push", "--force", "origin", "main"]],
            "git commit -m x # don't": [["git", "commit", "-m", "x"]],
            "echo a\\ #b; git push": [["echo", "a #b"], ["git", "push"]],
            "echo \"#\"x; git push": [["echo", "#x"], ["git", "push"]],
            "echo $#; git push": [["echo", "$#"], ["git", "push"]],
            "echo $(echo a)#b; git push": [["echo", "a"], ["echo", "$(…)#b"], ["git", "push"]],
            "echo >#x; git push": [["echo"], ["git", "push"]],
            "echo a\r#b; git push": [["echo", "a", "#b"], ["git", "push"]],
            "((#x)); git push --force origin main": [["#x"], ["git", "push", "--force", "origin", "main"]],
            "[[ a =~ (#b) ]]; git push": [["[[", "a", "=~"], ["#b"], ["]]"], ["git", "push"]],
            "echo $((#x)); git push": [["#x"], ["echo", "$(…)"], ["git", "push"]],
            # Volta 5 (ADR 0013): `${`, crase e `$[` encerram a prova do comentário; o espaço escapado não abre palavra.
            "echo ${x:- #b}; gh repo delete d/p": [["echo", "${x:-", "#b}"], ["gh", "repo", "delete", "d/p"]],
            "echo `echo a #b`; gh repo delete d/p": [["echo", "`echo", "a", "#b`"], ["gh", "repo", "delete", "d/p"]],
            "echo $[1 #x]; gh repo delete d/p": [["echo", "$[1", "#x]"], ["gh", "repo", "delete", "d/p"]],
            "a\\ #b; git push origin main": [["a #b"], ["git", "push", "origin", "main"]],
            "ls # it's ((": [["ls"]],
        }
        for linha, esperado in casos.items():
            with self.subTest(linha=linha):
                self.assertEqual(palavras(linha), esperado)

    def test_cerquilha_nao_abre_comentario_com_aritmetica_ou_regex(self):  # HOOK-COMENTARIO-SHLEX, volta 2
        """Dentro de `((…))` e na regex do `=~` o bash não abre comentário nem no início de palavra: com `((` ou `=~` na
        linha, `fichas` lê o `#` como palavra e a guarda de construção não modelada não para nele; o `#` colado a `)`
        também não para a guarda. Na dúvida, a linha é lida por inteiro."""
        sys.path.insert(0, str(HOOKS))
        import _comum

        for linha in ("((1 #x)); git push --force origin main", "(( 1 #x )); git push --no-verify origin feature/x",
                      "for ((i=0; i<1 #x; i++)); do :; done; git push", "[[ a =~ ( #b) ]]; git push",
                      "[[ a =~ (a|#b) ]]; git push", "echo $(( 1 #x )); git push"):
            with self.subTest(linha=linha):
                self.assertIn(["git", "push"], [p[:2] for p, _, _ in _comum.comandos(linha)])
        for linha in ("echo $(echo a)#b; echo ${X}", "((1 #x)); echo ${X}", "[[ a =~ ( #b) ]]; echo $X",
                      "a\\ #b; git push origin ${B:-main}", "echo $[1 #x]; echo ${X}", "echo `a #b`; echo $X"):
            with self.subTest(linha=linha):
                self.assertIsNotNone(_comum.construcao_nao_modelada(linha))
        # Sem `((` nem `=~`, o comentário de verdade segue valendo.
        self.assertEqual([p for p, _, _ in _comum.comandos("ls # nota $X; git push") if p], [["ls"]])
        self.assertIsNone(_comum.construcao_nao_modelada("ls # nota $X"))

    def test_leituras_piso_da_develop_e_linha_ambigua(self):  # HOOK-COMENTARIO-SHLEX, volta 5 (ADR 0013)
        """I2: com `#` na linha e a leitura antiga (a da develop) diferente, as duas voltam, e a antiga junta o que a
        develop juntava. Comentário que o hook não prova, com aspa ou `\\` que passaria para outra linha: ilegível."""
        sys.path.insert(0, str(HOOKS))
        import _comum

        lidas = _comum.leituras("gh repo # x\ndelete dono/proj --yes")
        self.assertFalse(lidas.ilegivel)
        self.assertEqual([[p for p, _, _ in parte if p] for parte in lidas.partes],
                         [[["gh", "repo"], ["delete", "dono/proj", "--yes"]], [["gh", "repo", "delete", "dono/proj", "--yes"]]])
        self.assertEqual(len(_comum.leituras("ls # nota").partes), 1, "leituras iguais não se repetem")
        self.assertEqual(len(_comum.leituras("git push origin main").partes), 1, "sem #, só a fiel")
        for linha in ("echo ${x} # a\\\ngh repo delete d/p --yes", "echo ${x:- #b} # \"\ngh repo delete d/p\n# \"",
                      "x=$(date) # it's\nls", "gh pr merge x; (true)#'",
                      # volta 6: dentro de crase o comentário acaba na crase, e a aspa dele casaria com outra adiante
                      "x=`#'`; gh repo delete dono/proj --yes # '", "echo `# it's`; gh pr merge x --merge; echo `# it's`",
                      "echo `true # it's`; gh pr merge x --merge; echo `true # it's`",
                      # CRASE-ASPA-HOOK: o corpo da crase com aspa sem par, também com uma crase sem par adiante
                      "x=`'`; gh repo delete d/p --yes; y=`'`", 'x=`"`; gh repo delete d/p --yes; y=`"`',
                      "x=`$'`; gh repo delete d/p --yes; y=`$'`", "x=`'`; gh pr merge x; y=`'`\n`",
                      "echo `echo \\`'\\``; gh pr merge x", "x=`date # it's`"):
            with self.subTest(linha=linha):
                self.assertTrue(_comum.leituras(linha).ilegivel)
        for linha in ("x=`date` # nota", "echo `echo a #b`; ls", "echo `# nota`; ls # fim", "x=`date`", 'echo "`it`"',
                      'git commit -m "fix: `a.py` e `b.py`"', "echo `date +%s`", "`echo", "+%s`"):
            with self.subTest(linha=linha):
                self.assertFalse(_comum.leituras(linha).ilegivel, "crase com comentário sem aspa: lida inteira")
        lidas = _comum.leituras("docker compose up; (true)#'")
        self.assertTrue(lidas.ilegivel)
        self.assertIn(["docker", "compose", "up"], [p for p, _, _ in lidas.partes[0]], "a antiga fecha e fica")

    def test_heredocs_operador_provado(self):  # HEREDOC-FURO-HOOK
        """O `tirar_heredocs` só separa o corpo de um `<<` que a varredura prova ser operador; o `<<` em dúvida com linha
        depois e o corpo que o bash expande (H9) levantam ValueError. Cada linha: o texto e os corpos separados, ou
        None (ilegível)."""
        _comum, _, _ = modulos_dos_hooks()
        L = "gh repo delete d/p --yes"
        casos = {
            f"echo '<<X'\n{L}\nX": [],  # H1
            f"x=$(date) # <<X\n{L}\nX": None,  # H2: `#` que G não prova
            f"x=`# <<X`\n{L}\nX": None,  # H3: dentro de crase
            f'echo "<<X"\n{L}\nX': [],  # H4
            f"echo \\<<X\n{L}\nX": [],  # H5
            f"ls # <<X\n{L}\nX": [],  # H6: comentário provado
            f"echo 'a\n<<X'\n{L}\nX": [],  # H7
            f"echo $((1<<X))\n{L}\nX": None,  # H8
            f"echo ${{x:-<<X}}\n{L}\nX": None,
            f"x=$(case a in a) cat <<X;; esac)\n{L}\nX": None,
            f"cat <<EOF\n$({L})\nEOF": None,  # H9
            f"cat <<EOF\n`{L}`\nEOF": None,  # H9c
            f"cat <<'EOF'\n$({L})\nEOF": ["$(" + L + ")"],  # controle negativo: o bash não roda o corpo literal
            f"cat <<EOF\n\\$(x)\nEOF": ["\\$(x)"],
            "git commit -F - <<'EOF'\nit's\nEOF": ["it's"],
            "gh pr create --body \"$(cat <<'EOF'\na \"b\"\nEOF\n)\"": ['a "b"'],
            "cat <<-'E'\n\tx\n\tE\nls": ["\tx"],
            "cat <<'A' <<'B'\na\nA\nb\nB\nls": ["a", "b"],
            "bash <<'X'\ngit push origin main\nX": ["git push origin main"],
            "cat <<\"E\"OF\nx\nEOF\nls": ["x"],  # delimitador parcialmente entre aspas
            "cat <<E\\OF\nx\nEOF\nls": ["x"],
            "cat <<<x\nls": [],
            "echo $((1<<2))": [],  # dúvida sem linha depois: nada a esconder
            "cat <<'X'\nsem fim": ["sem fim"],
            f"cat <<EOF\n\\\\$({L})\nEOF": None,  # R1: `\\\\$(` é uma barra e um `$(` vivo
            f"cat <<EOF\n$\\\n({L})\nEOF": None,  # R1: `$\\` + quebra junta as linhas
            f"cat <<EOF\n\\\\`{L}`\nEOF": None,  # R1: a crase depois de uma barra escapada
            "cat <<EOF\n\\\\\\$(x)\nEOF": ["\\\\\\$(x)"],  # três barras: uma barra e `\\$` escapado
            f"cat <<X\n X\ncat <<Y\nX\n{L}\nY": [" X\ncat <<Y"],  # R2: ` X` não fecha; o `<<Y` é corpo
            f"cat <<X\nX \ncat <<Y\nX\n{L}\nY": ["X \ncat <<Y"],
            f"cat <<-X\n  X\ncat <<Y\nX\n{L}\nY": ["  X\ncat <<Y"],  # `<<-` só tira tab
            "cat <<-X\n\tcorpo\n\tX\nls": ["\tcorpo"],
            f"cat <<X\na\\\nX\ncat <<Y\nX\n{L}\nY": ["a\\\nX\ncat <<Y"],  # A2: `a\\` + `X` é `aX`, não fecha
            "cat <<X\n\\\nX\nls": [""],  # `\\` + `X` é `X`, e fecha
            "cat <<X\na\\\\\nX\nls": ["a\\\\"],  # `a\\\\`: barra escapada, sem continuação
            "cat <<'X'\na\\\nX\nls": ["a\\"],  # delimitador entre aspas: o bash não junta
            "cat <<-X\n\ta\\\n\tX\nX\nls": ["\ta\\\n\tX"],  # com `<<-`, a linha juntada mantém a tab
        }
        for linha, esperado in casos.items():
            with self.subTest(linha=linha):
                if esperado is None:
                    with self.assertRaises(ValueError):
                        _comum.tirar_heredocs(linha)
                    continue
                resto, corpos = _comum.tirar_heredocs(linha)
                self.assertEqual([corpo for _, corpo in corpos], esperado)
                self.assertNotIn("<<'", resto, "o operador sai com o corpo")
        resto, [(dono, corpo)] = _comum.tirar_heredocs("bash <<'X'\ngit push origin main\nX\nls")
        self.assertEqual((resto.split(), corpo), (["bash", "ls"], "git push origin main"))
        # M2 da volta única: o dono soma os programas do texto fora da lista dos outros (o `ls` da linha seguinte)
        self.assertEqual(set(dono.split()), {"bash", "ls"})

    def test_marca_do_heredoc_e_palavra_comum_entre_espacos(self):  # heredoc-rapido, passo 2, C-2
        """Na linha que o `tirar_heredocs` lê para achar os donos, cada operador vira a marca dele cercada de espaço,
        uma palavra comum (sem `=`, sem dígito ou `-` no começo, fora de `COMPOSTOS`), e só elas casam com `MARCAS`."""
        _comum, _, _ = modulos_dos_hooks()
        linha = "cat<<'A'|bash\na\nA\nx=$(cat <<B\nb\nB\n)"
        with mock.patch.object(_comum, "leituras", wraps=_comum.leituras) as lidas:
            _comum.tirar_heredocs(linha)
        marcada = lidas.call_args_list[0].args[0]
        for operador in (3, linha.index("<<B")):
            with self.subTest(operador=operador):
                self.assertIn(f" {_comum.marca(operador)} ", marcada)
                self.assertRegex(_comum.marca(operador), r"^[A-Za-z_][A-Za-z0-9_]*$")
                self.assertNotIn(_comum.marca(operador), _comum.COMPOSTOS)
        self.assertEqual(len(_comum.MARCAS.findall(marcada)), 2)

    def test_aspa_escapada_e_lida_na_linha_sem_marcas(self):  # heredoc-rapido, passo 2, C-4 (qa A1, mutante P5)
        """O `$'…\\'…'` do texto deixa a linha ilegível para o `tirar_heredocs`: o dono é o comando lógico inteiro (com
        o `|`), não o pipeline que a leitura fiel acharia."""
        _comum, _, _ = modulos_dos_hooks()
        corpo = "cat <<'X' | tr a b\ncorpo\nX\n"
        _, [(sem_aspa, _)] = _comum.tirar_heredocs(corpo + "echo ola ; ls ; ''")
        _, [(com_aspa, _)] = _comum.tirar_heredocs(corpo + "echo $'\\'' ; ls ; '")
        self.assertNotIn("|", sem_aspa)  # lida: o dono sai do pipeline, sem o operador
        self.assertIn("|", com_aspa)  # ilegível: o dono é a linha inteira

    def test_corpo_de_heredoc_so_lido_pela_lista_positiva(self):  # LOTE-LEITURA-HOOK, A1 de segurança
        """O corpo só fica fora da conferência quando todo comando da linha do dono é um leitor; qualquer outro dono
        (shell, `source`, `.`, `eval`, laço, lançador, alias de `git -c`) faz dele comando."""
        _comum, _, _ = modulos_dos_hooks()
        lidos = ("cat <<'EOF'", "x=$(cat <<'EOF'", "gh pr create --draft --body \"$(cat <<'EOF'",
                 "gh pr create --draft --body-file - <<'EOF'", "git commit -F - <<'EOF'", "git -C d commit -F - <<EOF",
                 "cat <<'EOF' > x 2>&1", "cat <<EOF | tee x", "gh issue create -F - <<EOF")
        executados = ("bash <<'EOF'", "source /dev/stdin <<'EOF'", ". /dev/stdin <<'EOF'", "ksh <<'EOF'",
                      "eval \"$(cat <<'EOF'", "cat <<'EOF' | sh", "done <<'EOF'", "sudo tee x <<'EOF'",
                      "git -c alias.x=!sh x <<'EOF'", "gh x <<'EOF'", "/bin/cat <<'EOF'", "xargs -0 <<'EOF'",
                      "python3 - <<'EOF'", "sort -S 1k --compress-program=sh <<'EOF'",
                      # M4 da volta única: a atribuição antes do dono muda o programa ou o que ele roda
                      "GH_REPO=a/b gh issue create -F - <<EOF", "PATH=/tmp/x cat <<'EOF'")
        for dono in lidos:
            with self.subTest(dono=dono):
                self.assertTrue(_comum.corpo_so_lido(dono))
        for dono in minimo(executados, 10, "donos que rodam o corpo"):
            with self.subTest(dono=dono):
                self.assertFalse(_comum.corpo_so_lido(dono))
        self.assertTrue(_comum.corpo_so_lido("python3 - <<'EOF'", lambda p: p == "python3"), "o `tambem` de quem chama")
        # A1 de segurança, volta 3: o dono é o comando lógico do operador (`comando_logico`), não só a linha física
        # dele; quem roda o corpo pode vir antes, por barra, ou depois do fim, por pipe ou barra.
        L = "gh pr merge feature/x --merge"
        noutra_linha = {f"cat <<'EOF' |\n{L}\nEOF\nbash": "bash", f"bash \\\n<<'EOF'\n{L}\nEOF": "bash",
                        f"while read -r l; do eval \"$l\"; done \\\n<<'EOF'\n{L}\nEOF": "eval",
                        f"cat <<'EOF' | \\\nbash\n{L}\nEOF": "bash", f"cat <<'EOF' &&\n{L}\nEOF\nbash": "bash",
                        f"eval \"$(\ncat <<'EOF'\n{L}\nEOF\n)\"": "eval", f"eval $(echo; cat <<'EOF'\n{L}\nEOF\n)": "eval",
                        f"( source /dev/stdin ) <<'EOF'\n{L}\nEOF": "source", f"cat <<'EOF' | {{ read; bash; }}\n{L}\nEOF": "bash",
                        f"cat > x.sh <<'EOF' && bash x.sh\n{L}\nEOF": "bash",  # como na develop: `bash` no comando lógico
                        f"read -r x <<'EOF' && eval \"$x\"\n{L}\nEOF": "eval",
                        # A1 de segurança, volta 4: outro comando da lista fora da lista positiva roda o arquivo gravado
                        f"cat > x.sh <<'EOF' && chmod +x x.sh && ./x.sh\n{L}\nEOF": "./x.sh",
                        f"cat > x.sh <<'EOF'; ./x.sh\n{L}\nEOF": "./x.sh", f"cat > x.sh <<'EOF' || ./x.sh\n{L}\nEOF": "./x.sh",
                        f"cat > Makefile <<'EOF' && make\n{L}\nEOF": "make", f"cat > x.sh <<'EOF' &&\n{L}\nEOF\n./x.sh": "./x.sh",
                        f"cat > x.sh <<'EOF' && git -c alias.x='!sh x.sh' x\n{L}\nEOF": "git",
                        # A2 de segurança, volta 4: a linha que fecha a substituição aberta no operador é o mesmo comando
                        f"x=$(cat <<'EOF'\n{L}\nEOF\n); eval \"$x\"": "eval", f"x=$(cat <<'EOF'\n{L}\nEOF\n) && $x": "$x",
                        f"x=$(cat <<'EOF' # )\n{L}\nEOF\n); eval \"$x\"": "eval",
                        f"x=$(cat <<'EOF'; : \")\"\n{L}\nEOF\n); eval \"$x\"": "eval",
                        # A1 de segurança, volta 5: opção fora da lista fechada, abreviada, global, ou
                        # atribuição antes, no comando ou num `export` de outro comando do texto
                        f"x=$(cat <<'EOF'\n{L}\nEOF\n) && git push --receive-pack=\"$x\" . HEAD": "git",
                        f"cat > x.sh <<'EOF' && git push --rec='sh x.sh' . HEAD\n{L}\nEOF": "git",
                        f"cat > x.sh <<'EOF' && git --config-env=core.sshCommand=X push ssh://h/r\n{L}\nEOF": "git",
                        f"cat > .gitconfig <<'EOF' && HOME=. git status\n{L}\nEOF": "git",
                        f"cat > x.sh <<'EOF' && GIT_SSH=sh git push ssh://x.sh/r HEAD\n{L}\nEOF": "git",
                        f"export GIT_SSH=sh\ncat > x.sh <<'EOF' && git push ssh://x.sh/r HEAD\n{L}\nEOF": "git",
                        # A2 do review, volta 5: a linha grava arquivo e o git roda ganchos, filtros e configuração
                        f"cat > .husky/pre-push <<'EOF' && git push origin feature/x\n{L}\nEOF": "git",
                        f"cat > .husky/pre-commit <<'EOF' && git commit -m x\n{L}\nEOF": "git",
                        f"cat >> .husky/pre-commit <<'EOF' && git add -A\n{L}\nEOF": "git",
                        f"tee .husky/pre-push <<'EOF' && git push origin feature/x\n{L}\nEOF": "git",
                        f"git apply <<'EOF' && git commit -m x\n{L}\nEOF": "git",
                        f"( cat > .husky/pre-commit <<'EOF' ) && git commit -m x\n{L}\nEOF": "git",
                        # M2 da volta única: o programa de outra linha do texto pode rodar o arquivo gravado
                        f"cat > f <<'EOF'\n{L}\nEOF\nbash f": "bash", f"cat <<'EOF'\n{L}\nEOF\nbash": "bash",
                        f"cat <<'EOF' \\\\\n{L}\nEOF\nsh": "sh",
                        # M5 da volta única: `echo` redefinido no texto não é o builtin da lista dos outros
                        f"echo() {{ ./x.sh; }}\ncat > x.sh <<'EOF'\n{L}\nEOF\necho": "./x.sh",
                        f"alias echo=./x.sh\ncat > x.sh <<'EOF'\n{L}\nEOF\necho": "alias"}
        for linha in minimo(list(noutra_linha), 38, "formas em que o corpo vai a quem o roda"):
            programa = noutra_linha[linha]
            with self.subTest(linha=linha):
                [(dono, corpo)] = _comum.tirar_heredocs(linha)[1]
                self.assertEqual(corpo, L)
                self.assertIn(programa, dono)
                self.assertFalse(_comum.corpo_so_lido(dono))
        separados = (f"git add x && git commit -m \"$(cat <<'EOF'\n{L} it's\nEOF\n)\" && git push origin feature/x",
                     f"git add -A && git commit -m \"$(cat <<'EOF'\n{L}\nEOF\n)\" && git push -u origin feature/x",
                     f"cd sub && cat > n.md <<'EOF'\n{L}\nEOF", f"mkdir -p d && cd d && x=$(cat <<'EOF'\n{L}\nEOF\n)",
                     f"cat <<'EOF' 2>/dev/null && git push -u origin feature/x\n{L}\nEOF",
                     f"cat <<'EOF' 2>&1 && git status --short\n{L}\nEOF",
                     f"git commit -m \"$(cat <<'EOF'\n{L}\nEOF\n)\" && echo feito", f"true && cat <<'EOF'\n{L}\nEOF")
        for linha in separados:  # outro comando da lista não lê o corpo (A1 do review: o comum dos projetos)
            with self.subTest(linha=linha):
                self.assertTrue(_comum.corpo_so_lido(_comum.tirar_heredocs(linha)[1][0][0]))

    def test_comando_logico_le_os_limites_uma_vez_por_texto(self):  # LOTE-LEITURA-HOOK, A1 do review, volta 5
        """O `comando_logico` de cada um dos 2000 heredocs de um texto sai em tempo linear: os limites dos comandos
        lógicos são lidos uma vez por texto, e não do começo a cada operador (26,9 s com 3000 heredocs no conformidade,
        acima do timeout de 10 s em que o Claude Code libera a linha). O limite é de CPU deste processo
        (`time.process_time`), e não do relógio, que a máquina carregada alonga sem o código mudar (P3 da 0.43.1): a
        conta leva ~0,1 s de CPU, e a quadrática passava de 10 s."""
        _comum, _, _ = modulos_dos_hooks()
        linhas = [f"cat > f{i} <<'EOF'" for i in range(2000)]
        texto = "\n".join(linhas)
        posicoes = [texto.index(linha) for linha in linhas]

        def medir():
            inicio = time.process_time()
            logicos = [_comum.comando_logico(texto, p) for p in posicoes]
            return time.process_time() - inicio, logicos
        custo, logicos = menor_custo(medir, 1.0)  # TESTE-HEREDOCS-ORCAMENTO-ESTAVEL
        self.assertLess(custo, 1.0, "2000 comandos lógicos do mesmo texto (s de CPU)")
        self.assertEqual(logicos, linhas)
        self.assertEqual(_comum.comando_logico("a &&\nb\nc", 5), "a &&\nb")

    def test_tirar_heredocs_em_tempo_linear(self):  # LOTE-LEITURA-HOOK, A1 do review, volta 5
        """Com 2000 heredocs, um por linha, num pipeline, ligados por `&&` ou na mesma linha, `tirar_heredocs` e a
        conferência de cada dono (`corpo_so_lido`) saem dentro do orçamento de 3 s do `conformidade`: o dono de cada
        heredoc sai de índices das leituras (`pipeline_do_operador`) e de limites dos comandos lógicos lidos uma vez por
        texto, e heredocs do mesmo dono o dividem (antes, 12,4 s um por linha e 30 s no pipeline e com `&&`). O limite
        é de CPU deste processo (`time.process_time`), e não do relógio, que a máquina carregada alonga sem o código
        mudar (P3 da 0.43.1)."""
        _comum, _, _ = modulos_dos_hooks()
        n = 2000
        formas = {"um por linha": "".join(f"cat > f{i} <<'EOF'\nx\nEOF\n" for i in range(n)),
                  "pipeline": "".join(f"cat <<'E{i}' |\nx\nE{i}\n" for i in range(n)) + "cat\n",
                  "&&": " && ".join(f"cat > f{i} <<'E{i}'" for i in range(n)) + "\n" + "".join(f"x\nE{i}\n" for i in range(n)),
                  "mesma linha": "cat " + " ".join(f"<<'E{i}'" for i in range(n)) + "\n" + "".join(f"x\nE{i}\n" for i in range(n))}
        for forma, texto in formas.items():
            with self.subTest(forma=forma):

                def medir():
                    inicio = time.process_time()
                    resto, corpos = _comum.tirar_heredocs(texto + "git push origin main")
                    lidos = [_comum.corpo_so_lido(dono) for dono, _ in corpos]
                    return time.process_time() - inicio, resto, corpos, lidos
                custo, resto, corpos, lidos = menor_custo(medir, 3.0)  # TESTE-HEREDOCS-ORCAMENTO-ESTAVEL
                self.assertLess(custo, 3.0, f"{n} heredocs (s de CPU)")
                self.assertEqual(len(corpos), n)
                self.assertTrue(resto.endswith("git push origin main"))
                # M2 da volta única: com o texto gravando (`cat > f`), o `git` do texto faz de todo corpo comando
                self.assertEqual(set(lidos), {forma in ("pipeline", "mesma linha")})

    def test_orcamento_sai_numa_linha_de_formato_fixo(self):  # ORCAMENTO-TEMPO-NO-LOG (E1.10)
        """A linha do orçamento sai no stderr, uma só, com o nome do teste, o tempo medido e o limite, e casa com o
        `FORMATO_DO_ORCAMENTO` que o `--medir` lê; nada vai ao stdout."""
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            registrar_orcamento("tests.test_hooks.Hooks.t", 1.234, 3.0, "cpu", "um por linha")
        self.assertEqual(saida.getvalue(), "")
        self.assertEqual(erro.getvalue(), "ORCAMENTO-TEMPO teste=tests.test_hooks.Hooks.t medido=1.23s limite=3s "
                                          "medida=cpu forma=um por linha\n")
        achado = FORMATO_DO_ORCAMENTO.match(erro.getvalue().rstrip("\n"))
        self.assertIsNotNone(achado)
        self.assertEqual(achado.groups(), ("tests.test_hooks.Hooks.t", "1.23", "3", "cpu", "um por linha"))
        self.assertIsNone(FORMATO_DO_ORCAMENTO.match("ORCAMENTO-TEMPO teste=t medido=nan limite=3s medida=cpu forma=x"))

    def test_muitos_heredocs_recusam_dentro_do_orcamento(self):  # LOTE-LEITURA-HOOK, A1 do review, volta 5
        """Pelo hook real: 3000 heredocs com `git push origin main` no fim recusam (R-MAIN) bem antes do timeout do
        `hooks.json` (26,9 s antes, e o Claude Code libera o comando que o hook não decidiu a tempo).

        P3 da 0.43.1: a medida é a CPU do hook (filhos esperados, `RUSAGE_CHILDREN`), e não o relógio, que a máquina
        carregada alongava até o hook ser morto pelo próprio prazo de relógio da linha (`PRAZO_DA_LINHA_S`, 3 s) e
        recusar por ele, e não pela regra, sem o código mudar. O hook roda com esse prazo largo
        (`LANCADOR_SEM_PRAZO_DA_LINHA`, como o vigia de decisão nos testes) e cada forma tem de caber, em CPU, dentro
        dele: na máquina livre, a regra decide antes do prazo da linha. O relógio, medido, só vai à mensagem; quem
        garante a parede em produção é o vigia de 3 s, testado à parte (`test_t_vigia_*`). TESTE-HEREDOCS-ORCAMENTO-ESTAVEL:
        custo acima do prazo mede de novo, e vale o menor (`medir_o_hook`)."""
        _, conformidade, _ = modulos_dos_hooks()
        limite = min(h["timeout"] for g in json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
                     for h in g["hooks"] if h["args"][-1].endswith("/conformidade.py"))
        dados = json.loads((FIXTURES / "conformidade" / "heredoc-outro-comando-make-push-main-bloqueia.json")
                           .read_text(encoding="utf-8"))
        n = 3000
        corpos = "".join(f"x\nE{i}\n" for i in range(n))
        teto = "R-CONFORMIDADE: chamada com ação crítica e 6004 palavras"  # o teto de palavras, como a develop
        formas = {"um por linha": ("".join(f"cat > f{i} <<'EOF'\nx\nEOF\n" for i in range(n)), None),
                  "&&": (" && ".join(f"cat > f{i} <<'E{i}'" for i in range(n)) + "\n" + corpos, None),
                  # C-7 do heredoc-rapido, passo 2: também o heredoc numa substituição (6004 palavras: recusa pelo teto,
                  # depois de ler a linha marcada) e o `|`
                  "x=$(": ("".join(f"x=$(cat <<'E'\nx\nE\n)\n" for i in range(n)), teto),
                  "|": (" | ".join(f"cat <<'E{i}'" for i in range(n)) + "\n" + corpos, None),
                  # HEREDOC-COMENTARIO (C-3): o `#` na linha junta os heredocs num pipeline da leitura legado
                  **{c: ("".join(f"cat > f{i} <<'EOF'{c}\nx\nEOF\n" for i in range(n)), teto if c == " x#c" else None)
                     for c in (" # c", " x#c", ";#c")},
                  "linha de #": ("".join(f"# c\ncat > f{i} <<'EOF'\nx\nEOF\n" for i in range(n)), None),
                  "cat a<i> # c": ("".join(f"cat a{i} <<'EOF' # c\nx\nEOF\n" for i in range(n)), teto),  # o dono largo
                  "| cat > f # c": ("".join("cat <<'E' | cat > f # c\nx\nE\n" for _ in range(n)), teto)}
        # HEREDOC-DONOS (C-3): N donos distintos e, no fim, `bash` gravando `.github/`, sem o marcador crítico (sem o push)
        base = json.loads((FIXTURES / "conformidade" / "heredoc-donos-1-bash-grava-github-bloqueia.json").read_text(encoding="utf-8"))
        for dono, m in itertools.product(("./x{i}", "sh -s a{i}", "python3 -", "python3 - a{i}"), (1000, 3000)):
            formas[f"{dono} x{m}"] = ("".join(f"{dono.format(i=i)} <<'E'\nx\nE\n" for i in range(m))
                                     + "bash <<'Z'\necho x > .github/workflows/ci.yml\nZ", None, base)
        sem_cpu = _cpu_dos_filhos() is None  # sem `resource` (Windows) só vale a parede
        prazo = limite / 2 if sem_cpu else conformidade.PRAZO_DA_LINHA_S
        medidas = []  # ORCAMENTO-TEMPO-NO-LOG: (valor, forma) de cada forma medida; o pior vai ao log
        for forma, (texto, recusa, *outra) in formas.items():
            with self.subTest(forma=forma):
                caso = json.loads(json.dumps(*outra or [dados]))
                caso["entrada"]["tool_input"]["command"] = texto if outra else texto + "git push origin main"
                caso["esperado"]["stderr"] = recusa or caso["esperado"]["stderr"]
                custo, parede = self.medir_o_hook(caso, prazo)
                medida = f"{parede:.2f} s de parede, {0 if sem_cpu else custo:.2f} s de CPU"
                if outra:
                    print(f"HEREDOC-DONOS {forma}: {medida} (limite {conformidade.PRAZO_DA_LINHA_S:g} s de CPU)")
                medidas.append((custo, forma))
                self.assertLess(custo, prazo, "a decisão sai bem antes do Claude Code matar o hook" if sem_cpu else
                                f"o custo do hook cabe no prazo da linha, sem depender da carga ({medida})")
        pior, forma = max(medidas, default=(float("nan"), "nenhuma"))
        registrar_orcamento(self.id(), pior, prazo, "parede" if sem_cpu else "cpu", forma)

    @staticmethod
    def _donos_da_base(_comum, texto):
        """HEREDOC-COMENTARIO (C-1): `tirar_heredocs` com o `montar` da develop e25d379 (o oráculo, quadrático)."""
        def montar(self, lugar, trechos):
            if trechos is None:
                inicios, fins = _comum.limites_logicos(self.resto)
                return self.vestir(self.resto[inicios[lugar]:fins[lugar]] if lugar < len(fins) else "")
            # E900.1929: cada lista de palavras é escrita uma vez por texto (o oráculo a reescrevia a cada heredoc). A
            # chave é o conteúdo, do qual a linha só depende, e o guardado morre com o objeto: um por texto e por lado.
            escritas, linhas = vars(self).setdefault("escritas_da_base", {}), []
            for partes, indice, dela in zip(self.lidas.partes, self.indices, trechos):
                for palavras in (partes[j][0] for sub, ini, fim in dela for j in indice.mesmo[sub][ini:fim + 1]):
                    chave = tuple(palavras)
                    if chave not in escritas:
                        for opaco in _comum.OPACO.values():
                            palavras = [p.replace(opaco, "_") for p in palavras]
                        escritas[chave] = " ".join(map(_comum.citar, palavras))
                    linhas.append(escritas[chave])
            return self.vestir(_comum.MARCAS.sub(" ", "\n".join(linhas)))
        with mock.patch.object(_comum.DonosDosHeredocs, "montar", montar):
            return Hooks._lidos(_comum, texto)

    @staticmethod
    def _lidos(_comum, texto):
        try:
            resto, lidos, gravado = _comum.tirar_heredocs(texto, com_gravado=True)
        except ValueError:
            return "ilegível"
        return resto, [(str(dono), dono.rodado, corpo) for dono, corpo in lidos], gravado

    def test_donos_dos_heredocs_iguais_aos_da_base(self):  # HEREDOC-COMENTARIO, C-1
        """Cada segmento citado uma vez dá os mesmos (resto, donos, gravado) do `montar` da develop, abaixo do teto
        de custo: as linhas com `<<` das fixtures e a matriz comentário × separador × dono × N."""
        _comum, _, _ = modulos_dos_hooks()
        linhas = [f.dados["entrada"]["tool_input"]["command"] for f in self.fixtures
                  if "<<" in str(f.dados["entrada"].get("tool_input", {}).get("command"))]
        for com, sep, dono, n in itertools.product(("# c", "\t# c", "\r# c", "x#c", ";#c", "|#c", ""),
                                                   ("\n", ";", " && ", " | ", " |\n", " &&\n", " \\\n"),
                                                   ("cat > f{i}", "cat a{i}", "cat", "bash", "git commit -F -", "cat | bash",
                                                    'eval "$(cat'), (1, 2, 7, 40)):
            cab = [f"{dono.format(i=i)} <<'E{i}' {com}" for i in range(n)]
            linhas += ["".join(f"{h}\nx{i}\nE{i}\n" for i, h in enumerate(cab)) + "git push origin main",
                       sep.join(cab) + "\n" + "".join(f"x{i}\nE{i}\n" for i in range(n)) + "git push origin main",
                       "# c\n".join(f"{h}\nx\nE{i}\n" for i, h in enumerate(cab)) + ("" if dono[0] == "e" else ")\"")]
        self.assertGreater(len(linhas), 4200)
        self.assertEqual(self._diferentes_da_base(_comum, linhas), [])

    def _diferentes_da_base(self, _comum, linhas):
        """Os textos em que o `montar` de agora e o da base leem diferente, com os caches zerados antes de cada lado."""
        diferentes = []
        for texto in linhas:
            limpar_caches_dos_hooks()
            base = self._donos_da_base(_comum, texto)
            limpar_caches_dos_hooks()
            if self._lidos(_comum, texto) != base:
                diferentes.append(texto)
        return diferentes

    def test_dono_largo_acima_do_teto_de_custo(self):  # HEREDOC-COMENTARIO, C-4
        """Com o texto novo dos donos acima de 150 mil caracteres, o dono vira um só, maior que o da base (todas as
        leituras e o resto); com o resto também acima do teto, a linha é ilegível."""
        _comum, _, _ = modulos_dos_hooks()
        texto = "".join(f"cat a{i} <<'E' # c\nx\nE\n" for i in range(399)) + "cat <<'E' | bash # c\ngit push origin main\nE\n"
        (resto, novos, gravado), (resto_base, base, gravado_base) = self._lidos(_comum, texto), self._donos_da_base(_comum, texto)
        self.assertEqual((resto, gravado), (resto_base, gravado_base))
        self.assertGreater(sum(novo != velho for novo, velho in zip(novos, base)), 300, "o dono largo entra")
        for (novo, _, _), (velho, _, _) in zip(novos, base):
            self.assertLessEqual(set(velho.split("\n")), set(novo.split("\n")), "as linhas do dono da base ficam")
            self.assertLessEqual(_comum.corpo_so_lido(novo), _comum.corpo_so_lido(velho), "o largo não libera")
        self.assertFalse(_comum.corpo_so_lido(novos[-1][0]), "o `| bash` do último dono fica")
        self.assertIn(resto, novos[-1][0], "o largo leva o resto")
        pipe = "".join("cat <<'E' | cat > f # c\nx\nE\n" for _ in range(400)) + "true"  # segmentos iguais: um texto só
        self.assertTrue(self._lidos(_comum, pipe) == self._donos_da_base(_comum, pipe), "o cache não gasta o teto")
        longo = "".join(f"cat a{i}{'y' * 40} <<'E' # c\nx\nE\n" for i in range(3000)) + "true"
        self.assertEqual(self._lidos(_comum, longo), "ilegível")

    def test_forma_com_comentario_recusa_pela_regra_com_o_vigia_de_producao(self):  # HEREDOC-COMENTARIO, C-5
        dados = json.loads((FIXTURES / "conformidade" / "heredoc-outro-comando-make-push-main-bloqueia.json")
                           .read_text(encoding="utf-8"))
        dados["entrada"]["tool_input"]["command"] = "".join(f"cat > f{i} <<'EOF' # c\nx\nEOF\n" for i in range(1000)) \
            + "git push origin main"
        tmp = self._pasta_temporaria()
        arquivo = tmp / "conformidade" / "caso.json"
        arquivo.parent.mkdir()
        arquivo.write_text(json.dumps(dados), encoding="utf-8")
        raiz, entrada = Fixture(arquivo).montar(tmp, os.getpid())
        r = rodar("conformidade", entrada, raiz, extra={"FORGE_NPROC": "8"}, producao=True)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-MAIN: push direto para main", r.stderr, "a regra, não a mensagem de prazo")

    def test_donos_em_partes_leem_como_o_texto_inteiro(self):  # HEREDOC-DONOS, C-1
        """O `vestir` da develop 032b4cb (o dono lido inteiro) e o de agora dão a mesma leitura, nos corpos também."""
        linhas = self._linhas_em_partes()
        self.assertGreater(len(linhas), 1500)
        self.assertEqual(self._diferentes_em_partes(linhas), [])

    def test_oraculo_em_partes_pega_o_mutante_da_regra_e_nao_le_o_cache(self):  # ORACULO-LIMPA-CACHE
        """Mutante do ramo `partes` de `corpo_so_lido` (só a última parte decide): o diferencial com os caches zerados o
        pega. Controle do oráculo: com o cache aquecido pelo mesmo dono lido inteiro (outro caso, ou o outro lado: o `Dono`
        sem `partes` dá a mesma chave) e sem zerar, a resposta guardada responde no lugar da regra e o mutante passa."""
        _comum, conformidade, _ = modulos_dos_hooks()
        self.assertLessEqual({"_comum.corpo_so_lido", "_comum._leitura_do_dono", "_comum.palavras_do_texto",
                              "_comum.fronteira_limpa", "conformidade.corpo_so_lido", "conformidade.interpretado"},
                             limpar_caches_dos_hooks())
        self.assertNotIn("_comum.forge_check", limpar_caches_dos_hooks())
        regra = _comum.corpo_so_lido.__wrapped__

        @functools.lru_cache(maxsize=None)
        def mutante(dono, tambem=_comum.nenhum):
            partes = getattr(dono, "partes", None)
            if partes is None:
                return regra(dono, tambem)
            tem, ok = _comum._leitura_do_dono(partes[-1], tambem)
            return tem and ok

        linhas = self._linhas_em_partes()[::8]
        with mock.patch.object(_comum, "corpo_so_lido", mutante), mock.patch.object(conformidade, "corpo_so_lido", mutante):
            pegos = self._diferentes_em_partes(linhas)
            self.assertGreater(len(pegos), 20, "o diferencial não pega o mutante da regra")
            limpar_caches_dos_hooks()
            for texto in pegos:  # o texto inteiro de cada dono, lido antes sem as partes, fica guardado com a mesma chave
                for dono, _ in _comum.tirar_heredocs(texto, com_gravado=True)[1]:
                    inteiro = _comum.Dono(str(dono))  # o mesmo texto, sem `partes`: para o `lru_cache`, a mesma chave
                    mutante(inteiro)
                    mutante(inteiro, conformidade.interprete)
            self.assertEqual(self._diferentes_em_partes(pegos, limpar=False), [], "sem zerar, o cache esconde o mutante")

    def _linhas_em_partes(self):
        linhas = [f.dados["entrada"]["tool_input"]["command"] for f in self.fixtures
                  if "<<" in str(f.dados["entrada"].get("tool_input", {}).get("command"))]
        linhas = [l for l in linhas + list(self.corpus_de_recusas()) if "<<" in l and len(l) < 3000]  # o oráculo é quadrático
        linhas += ["python3 - <<'E'\nx\nE\n(<<'F'\nx\nF\n)",  # o programa só no texto de fora; o dono não tem
                   "PATH=/tmp/x cat <<'E'\nx\nE\ncat <<'F'\nx\nF\n"]  # a atribuição antes do comando (M4)
        for dono, sep, pre, n in itertools.product(
                ("./x{i}", "sh -s a{i}", "python3 - a{i}", "cat > f{i}", "bash", "git commit -F -", 'eval "$(cat', "cat 'a{i}"),
                ("\n", " && ", " | ", " |\n", " \\\n"),
                ("", "export A=1\n", "cat > g <<'Z'\nx\nZ\ngit add g\n", "echo 'a\n", "cat $(x\n", "cat a \\\n"), (1, 2, 5, 12)):
            cab = [f"{dono.format(i=i)} <<'E{i}'" for i in range(n)]
            linhas += [pre + "".join(f"{h}\nx{i}\nE{i}\n" for i, h in enumerate(cab)) + "git push origin main",
                       pre + sep.join(cab) + "\n" + "".join(f"x{i}\nE{i}\n" for i in range(n)) + "git push origin main"]
        return linhas

    def _diferentes_em_partes(self, linhas, limpar=True):
        """Os textos em que o `vestir` velho (o dono inteiro) e o de agora leem diferente. `limpar`: zera os caches antes
        de cada lado de cada caso (ORACULO-LIMPA-CACHE); sem isso, a resposta guardada de um caso responde por outro."""
        _comum, conformidade, _ = modulos_dos_hooks()

        def velho(self, sozinho):
            texto = _comum.Dono("\n".join([*(c for _, c in self.fora_do_texto), sozinho]))
            if self.fora_do_texto and _comum.corpo_so_lido.__wrapped__(sozinho):
                texto.rodado = self.fora_do_texto[0][0]
            return texto

        def leitura(dono, antigo):
            if not antigo:
                return (_comum.corpo_so_lido(dono), _comum.corpo_so_lido(dono, conformidade.interprete),
                        conformidade.interpreta_o_corpo(dono))
            lido, t = _comum.corpo_so_lido.__wrapped__, str(dono)
            return (lido(t), lido(t, conformidade.interprete),
                    any(conformidade.interprete(p) for p in re.split(r"[\s;&|()`<>]+", re.sub(r"[\"'\\]", "", t))))

        def ler(texto, antigo):
            try:
                resto, lidos, gravado = _comum.tirar_heredocs(texto, com_gravado=True)
            except ValueError:
                return "ilegível"
            return resto, gravado, [(str(d), d.rodado, c, leitura(d, antigo), ler(c, antigo)) for d, c in lidos]

        diferentes = []
        for texto in linhas:
            if limpar:
                limpar_caches_dos_hooks()
            with mock.patch.object(_comum.DonosDosHeredocs, "vestir", velho):
                base = ler(texto, True)
            if limpar:
                limpar_caches_dos_hooks()
            if ler(texto, False) != base:
                diferentes.append(texto)
        return diferentes

    def test_fronteira_limpa_e_o_teto_dos_donos_sem_fronteira(self):  # HEREDOC-DONOS, T2 e C-5
        """Sem fronteira o dono se lê inteiro e conta o prefixo no teto: o dono largo assume, e o corpo do `bash` final fica comando."""
        _comum, _, _ = modulos_dos_hooks()
        for texto in ("cat 'a", "cat a \\", "cat $(x"):
            self.assertFalse(_comum.fronteira_limpa(texto), texto)
        _, limpo, _ = _comum.tirar_heredocs("./x0 <<'E'\nx\nE\n./x1 <<'E'\nx\nE\n", com_gravado=True)
        self.assertEqual((getattr(limpo[0][0], "partes", None) or ("",))[0], "./x0\n./x1", "com fronteira, o dono se lê em duas partes")
        texto = "".join(f"./x{i} '$(' <<'E'\nx\nE\n" for i in range(1000)) + "bash <<'Z'\necho x > .github/workflows/ci.yml\nZ\n"
        _, lidos, _ = _comum.tirar_heredocs(texto, com_gravado=True)
        self.assertFalse(hasattr(lidos[0][0], "partes"))
        self.assertLess(len({id(dono) for dono, _ in lidos}), 100, "o teto conta o prefixo de cada dono sem fronteira")
        self.assertFalse(_comum.corpo_so_lido(lidos[-1][0]))

    def test_prazo_vencido_com_corpo_de_heredoc_pendente_recusa(self):  # HEREDOC-DONOS, C-4 (variante A)
        """O vigia vence no 2.o de 3 corpos: sem o marcador, recusa pelos 2 pendentes; sem pendente, recusa como ação crítica
        (VIGIA-PRAZO-TRAVA); depois da ferramenta, libera."""
        _comum, conformidade, _ = modulos_dos_hooks()
        hook = _comum.Hook("conformidade")
        hook.raiz, hook.marcado, hook.entrada = RAIZ, False, {"hook_event_name": "PreToolUse"}
        guarda = conformidade.Guarda(hook, conformidade.politica(), "dev")
        with mock.patch.object(conformidade, "corpo_so_lido", side_effect=[True, KeyboardInterrupt]), self.assertRaises(KeyboardInterrupt):
            guarda.bash("cat <<'A'\nx\nA\ncat <<'B'\nx\nB\ncat <<'C'\nx\nC", RAIZ, 0)
        self.assertEqual(hook.corpos_pendentes, 2)
        with mock.patch.object(_comum, "sessao_vigiada", return_value=True), contextlib.redirect_stderr(io.StringIO()) as erro:
            with self.assertRaises(SystemExit):
                _comum.prazo_vencido(hook, re.compile("x"), "", False, "R-CONFORMIDADE")
            self.assertRegex(erro.getvalue(), "2 corpo.s. de heredoc.*separe o comando")
            hook.corpos_pendentes = 0
            with self.assertRaises(SystemExit):
                _comum.prazo_vencido(hook, re.compile("x"), "", False, "R-CONFORMIDADE")
            self.assertRegex(erro.getvalue(), "a chamada com ação crítica")
            hook.corpos_pendentes, hook.entrada = 2, {"hook_event_name": "PostToolUse"}
            self.assertIsNone(_comum.prazo_vencido(hook, re.compile("x"), "", False, "R-CONFORMIDADE"))

    def test_vigia_prazo_trava_sem_marcador_recusa_e_fora_da_sessao_vigiada_libera(self):  # VIGIA-PRAZO-TRAVA, E169.1
        """Prazo vencido sem o marcador crítico e sem corpo pendente: recusa numa sessão vigiada (antes, liberava);
        fora da sessão vigiada, só a linha no erros.log. Num hook sem marcador (`critico` None: `agentes`, `pesado`), recusa
        no PreToolUse e só registra nos outros eventos (VIGIA-AGENTES-PESADO, E172.3, decisão do dono de 24/11)."""
        _comum, _, _ = modulos_dos_hooks()
        hook = _comum.Hook("parecer")
        hook.raiz, hook.marcado, hook.entrada, hook.prazo_s = RAIZ, False, {"hook_event_name": "PreToolUse"}, 3.0
        with contextlib.redirect_stderr(io.StringIO()) as erro:
            with mock.patch.object(_comum, "sessao_vigiada", return_value=True):
                with self.assertRaises(SystemExit) as saida:
                    _comum.prazo_vencido(hook, re.compile("x"), "", False, "R-REVIEW")
                self.assertEqual(saida.exception.code, 2)
                self.assertRegex(erro.getvalue(), "R-REVIEW.*não decidiu em 3 s a chamada com ação crítica")
                with self.assertRaises(SystemExit) as saida:
                    _comum.prazo_vencido(hook, None, "", False, "R-TETO")
                self.assertEqual(saida.exception.code, 2)
                hook.entrada = {"hook_event_name": "SubagentStop"}
                self.assertIsNone(_comum.prazo_vencido(hook, None, "", False, "R-TETO"))
                hook.entrada = {"hook_event_name": "PreToolUse"}
            with mock.patch.object(_comum, "sessao_vigiada", return_value=False):
                self.assertIsNone(_comum.prazo_vencido(hook, re.compile("x"), "", False, "R-REVIEW"))

    def test_fronteira_limpa_so_se_os_comentarios_atravessam_o_prefixo(self):  # HEREDOC-DONOS-AJUSTES, S-A1
        _comum, _, _ = modulos_dos_hooks()
        for prefixo in ('python3 "$(cat)"', "a `b` c"):
            self.assertFalse(_comum.fronteira_limpa(prefixo), prefixo)
        for prefixo in ("", "python3 _", "X=1 git commit -m _", "bash -c 'x; y'"):
            self.assertTrue(_comum.fronteira_limpa(prefixo), prefixo)

    def test_prazo_vencido_na_tirada_dos_heredocs_ja_os_acha_pendentes(self):  # HEREDOC-DONOS-AJUSTES, S-A2
        _comum, conformidade, _ = modulos_dos_hooks()
        hook = _comum.Hook("conformidade")
        hook.raiz, hook.marcado, hook.entrada = RAIZ, False, {"hook_event_name": "PreToolUse"}
        guarda = conformidade.Guarda(hook, conformidade.politica(), "dev")
        with mock.patch.object(conformidade, "tirar_heredocs", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            guarda.bash("cat <<'A'\nx\nA\ncat <<'B'\nx\nB", RAIZ, 0)
        self.assertEqual(hook.corpos_pendentes, 2)
        guarda.bash("cat <<'A'\nx\nA\ncat <<< y", RAIZ, 0)  # o `<<<` (não é heredoc) sai da conta depois da tirada
        self.assertEqual(hook.corpos_pendentes, 2)

    def test_regras_e_raiz_sao_calculadas_uma_vez_por_decisao(self):  # HEREDOC-RAPIDO, E1.1 (desenho, seção c)
        """Os N destinos de uma decisão (uma `Guarda`) leem o manifesto e resolvem a raiz e o home uma vez; outra
        decisão (outra `Guarda`) calcula de novo, sem cache entre elas."""
        _, conformidade, _ = modulos_dos_hooks()
        hook = mock.Mock(raiz=RAIZ)
        manifestos, homes = [], []
        def manifesto(raiz):
            manifestos.append(raiz)
            return True
        def home():
            homes.append(1)
            return Path(os.path.expanduser("~"))
        with mock.patch.object(conformidade, "tem_manifesto_do_forge", manifesto), \
                mock.patch.object(conformidade.Path, "home", staticmethod(home)):
            for _ in range(4):
                guarda = conformidade.Guarda(hook, conformidade.politica(), "dev")
                for i in range(50):
                    guarda.caminho_barrado(RAIZ / f"f{i}")
        self.assertEqual((len(manifestos), len(homes)), (4, 4), "uma leitura e um home por Guarda, não por destino")
        self.assertEqual({str(m) for m in manifestos}, {str(RAIZ)})

    def corpus_de_recusas(self):
        """As linhas das fixtures de recusa de Bash (código 2) dos hooks que leem a linha, menos as que o bash não aceita
        (`bash -n`: a variante cairia dentro de uma aspa aberta) e as recusas por erro interno (`erros_log`)."""
        if not _CORPUS:
            todas = [f for f in self.fixtures if f.hook in ("conformidade", "parecer", "pesado")
                     and f.dados["esperado"].get("codigo") == 2 and f.dados["entrada"].get("tool_name") == "Bash"
                     and f.caminho.stem != FIXTURE_DE_ORCAMENTO  # a linha adversária de tempo recusa pelo teto, não pelo corpus
                     and "forcar" not in f.dados]  # HOOK-ERRO-LIBERA: a recusa vem do erro forçado, não da leitura
            fora = [f.caminho.stem for f in todas if "erros_log" in f.dados["esperado"]
                    or not bash_aceita(f.dados["entrada"]["tool_input"]["command"])]
            # 10: as duas sondas de extglob do PN7-DOLAR-INTERROG; o `bash -n` não roda o `shopt -s extglob` da 1ª linha
            # 11 (v049 E1.546): hook-conformidade-cita-trecho-erro-interno-bloqueia, recusa por erro interno (`erros_log`)
            self.assertLessEqual(len(fora), 11, fora)
            _CORPUS.extend(f.dados["entrada"]["tool_input"]["command"] for f in todas if f.caminho.stem not in fora)
        return minimo(_CORPUS, 500, "linhas de recusa de Bash")

    def test_t1_fatia_1_variantes_que_o_bash_ignora_nao_tiram_comando_da_leitura(self):
        self.verificar_t1_da_fatia(0)

    def test_t1_fatia_2_variantes_que_o_bash_ignora_nao_tiram_comando_da_leitura(self):
        self.verificar_t1_da_fatia(1)

    def test_t1_fatia_3_variantes_que_o_bash_ignora_nao_tiram_comando_da_leitura(self):
        self.verificar_t1_da_fatia(2)

    def test_t1_fatia_4_variantes_que_o_bash_ignora_nao_tiram_comando_da_leitura(self):
        self.verificar_t1_da_fatia(3)

    def corpus_da_fatia(self, k):
        """O corte do T1: a fatia `k` do corpus (`corpus[k::FATIAS_DO_T1]`). Uma função só: as fatias e o teste de
        cobertura a usam, então mudar o corte quebra a cobertura."""
        return list(self.corpus_de_recusas())[k::FATIAS_DO_T1]

    def test_fatias_travadas_aos_metodos(self):
        """As constantes de fatias batem com o número de métodos `test_fixtures_fatia_*` e `test_t1_fatia_*`."""
        nomes = dir(self)
        self.assertEqual(sum(n.startswith("test_fixtures_fatia_") for n in nomes), FATIAS_DE_FIXTURES)
        self.assertEqual(sum(n.startswith("test_t1_fatia_") for n in nomes), FATIAS_DO_T1)

    def test_t1_as_fatias_cobrem_todo_o_corpus(self):
        """A união das fatias do T1 é o corpus inteiro, sem repetição: dividir o T1 não tira linha da verificação."""
        corpus = list(self.corpus_de_recusas())
        juntas = [linha for k in range(FATIAS_DO_T1) for linha in self.corpus_da_fatia(k)]
        self.assertEqual(sorted(juntas), sorted(corpus))
        self.assertEqual(len(juntas), len(corpus))

    def verificar_t1_da_fatia(self, k):  # HOOK-COMENTARIO-SHLEX, ADR 0013
        """T1, inclusão no leitor: com qualquer variante que o bash ignora, todo comando da leitura fiel da linha continua
        lido (as palavras dele no começo de um comando da variante, os destinos entre os dela), ou a variante é ilegível
        (e quem confere recusa). Pela composição de teste do `conformidade` (heredoc, palavras relidas, `bash -c`), sem
        subprocesso. Fatia `k` do corpus (`corpus[k::FATIAS_DO_T1]`); o piso de variantes lidas é o de 500 linhas
        repartido pelas fatias, arredondado para cima: a soma dos pisos nunca é menor que o do teste inteiro."""
        _comum, _, _ = modulos_dos_hooks()

        def lidos(linha, todas=True):
            try:
                return ler_como_o_conformidade(linha, todas=todas)
            except Ilegivel:
                return None

        lidas = 0
        for linha in self.corpus_da_fatia(k):
            base = lidos(linha, todas=False) or []
            for prefixo, sufixo in VARIANTES_QUE_O_BASH_IGNORA:
                if '$(' in prefixo and '"' in prefixo and ('"' in linha or _comum.CASE.search(linha)
                                                          or ("$'" in linha and "\\\\" in linha)):
                    # O hook relê a palavra que o `shlex` já tirou das aspas: a aspa dupla da linha fecha a de fora, e o
                    # `)` de um padrão de `case` fecha o `$(` (achado do lote, cartão próprio; o T5 cobre as ações)
                    # O `\\` de um `$'…'` também: entre aspas duplas o `shlex` o lê como `\`, e a relida muda a palavra
                    # (as fixtures continuacao-linha-40b e 42b provam que o hook recusa a variante; HOOK-CONTINUACAO-LINHA)
                    continue
                if "`" in linha and (prefixo, sufixo) in CRASE_EM_VOLTA:
                    continue  # crase não se aninha sem `\``: em volta de outra, a variante muda o que o bash roda
                variante = prefixo + linha + sufixo
                outra = lidos(variante)
                lidas += 1
                if outra is None:
                    continue
                for palavras, destinos in base:
                    achou = any(p[:len(palavras)] == palavras and set(destinos) <= set(d) for p, d in outra)
                    if not achou:
                        self.fail(f"{variante!r}: some {palavras} {destinos}")
        self.assertGreaterEqual(lidas, -(-500 * len(VARIANTES_QUE_O_BASH_IGNORA) // FATIAS_DO_T1))

    def test_t2_cada_familia_de_recusa_recusa_com_cada_mecanismo(self):  # HOOK-COMENTARIO-SHLEX, ADR 0013
        """T2, ligação leitor → recusa, pelo hook real: uma fixture por família de recusa, com uma variante por mecanismo
        do comentário, sai 2 (qualquer recusa `R-`). O `pesado` comum não recusa (E14.588, dono 29/11, opção 1b; o mutante e a suíte dirigida recusam no teto, E14.1511): a família
        dele prova a mesma ligação pelo aviso de quem esperou e segue sem a vez."""
        casos = []
        for nome, motivo in FAMILIAS_DE_RECUSA.items():
            caminho = FIXTURES / f"{nome}.json"
            self.assertTrue(caminho.is_file(), f"{nome} ({motivo})")
            for mecanismo, (prefixo, sufixo) in MECANISMOS_DO_COMENTARIO.items():
                if (nome, mecanismo) in FORA_DO_T2:
                    continue
                f = Fixture(caminho)
                espera = f.hook == "pesado"
                self.assertEqual(f.dados["esperado"]["codigo"], 0 if espera else 2, nome)
                f.dados["entrada"]["tool_input"]["command"] = prefixo + f.dados["entrada"]["tool_input"]["command"] + sufixo
                f.dados["esperado"] = {"codigo": 0, "aviso": "R-TETO: aviso: segue sem a vez"} if espera else {"codigo": 2, "stderr": "R-"}
                casos.append((f"{nome} + {mecanismo}", f))
        self.assertEqual(len(casos), len(FAMILIAS_DE_RECUSA) * len(MECANISMOS_DO_COMENTARIO) - len(FORA_DO_T2))
        self.assertEqual(self.executar_em_lote(casos), len(casos))

    def test_t6_a_leitura_ve_a_acao_sem_marcador_com_cada_variante(self):  # FURO-HOOK-A, A1 TESTE-MATRIZ-CRITICO
        """T6, pelo hook real: a ação sem marcador `CRITICO` (que a rede da ADR 0011 não recusa) com cada variante que o
        bash ignora sai 2 sem o motivo da rede ("o hook não modela", `nao_modelada`): a recusa vem da leitura, que viu a ação
        ou a deu por ilegível. O `parecer` entra com o merge reprovado, que a rede dele também cobriria. Nenhum caso sai da
        matriz: uma lista de pendentes afrouxaria o controle e precisa do dono."""
        _comum, conformidade, _ = modulos_dos_hooks()
        self.assertLessEqual(set(MECANISMOS_DO_COMENTARIO.values()), set(VARIANTES_QUE_O_BASH_IGNORA))
        por_comando = {f.dados["entrada"]["tool_input"].get("command"): f for f in self.fixtures
                       if f"{f.hook}/{f.caminho.stem}" in FAMILIAS_DE_RECUSA}
        sem_marcador = [a for a, hook in ACOES_DO_CORPUS.items() if hook == "conformidade" and not conformidade.CRITICO.search(a)]
        self.assertGreaterEqual(len(sem_marcador), 2, sem_marcador)
        merge = "gh pr merge feature/x --repo rodrigo-isensee/Forge --merge"
        acoes = [(a, por_comando[a]) for a in sem_marcador + [merge]]
        casos = []
        for acao, modelo in acoes:
            for i, (prefixo, sufixo) in enumerate(VARIANTES_QUE_O_BASH_IGNORA):
                f = Fixture(modelo.caminho)
                f.dados["entrada"]["tool_input"]["command"] = prefixo + acao + sufixo
                rede = "com ação crítica: o hook não modela" if modelo.hook == "conformidade" else "o hook não modela"
                f.dados["esperado"] = {"codigo": 2, "stderr": "R-", "stderr_sem": [rede]}  # `R-` vale: ilegível também recusa
                casos.append((f"{modelo.hook}/{modelo.caminho.stem} + variante {i}", f))
        self.assertEqual(self.executar_em_lote(casos), len(acoes) * len(VARIANTES_QUE_O_BASH_IGNORA))

    def test_t3_todo_comentario_marcado_e_comentario_para_o_bash(self):  # HOOK-COMENTARIO-SHLEX, ADR 0013
        """T3, oráculo do bash para a gramática G: em cada posição que `comentarios` marca, troca o texto do comentário
        por aspas e crase sem par; se o bash não lesse ali um comentário, a linha deixaria de ser aceita (`bash -n`).
        Fora de G (modelos com a construção antes do `#`), nada é marcado; os modelos de G marcam ao menos um `#`."""
        sys.path.insert(0, str(HOOKS))
        import _comum

        carga = "'\"`"
        conferidas = 0
        recusados = [m for m in MODELOS_FORA_DE_G + MODELOS_EM_G if not bash_aceita(m)]
        self.assertLessEqual(len(recusados), 4, recusados)
        for modelo in MODELOS_FORA_DE_G:
            with self.subTest(fora_de_g=modelo):
                self.assertEqual(_comum.comentarios(modelo), frozenset())
        for modelo in MODELOS_EM_G:
            with self.subTest(em_g=modelo):
                self.assertTrue(_comum.comentarios(modelo), "o comentário de verdade continua comentário")
        for linha in tuple(self.corpus_de_recusas()) + MODELOS_EM_G:
            if linha in recusados:
                continue
            for p in sorted(_comum.comentarios(linha)):
                fim = linha.find("\n", p)
                trocada = linha[:p + 1] + carga + (linha[fim:] if fim >= 0 else "")
                conferidas += 1
                with self.subTest(linha=linha, posicao=p):
                    self.assertTrue(bash_aceita(trocada), f"o bash não lê comentário em {p}: {trocada!r}")
        self.assertGreaterEqual(conferidas, len(MODELOS_EM_G))

    def test_fixtures_do_lote_furo_hook_a(self):  # FURO-HOOK-A: só as fixtures do lote (a descrição abre com o nome), para a mutação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("FURO-HOOK-A")]
        self.assertGreaterEqual(len(lote), 8, "as fixtures do lote")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_da_medida_av3(self):  # v0457 E2.1: a medida dos comandos críticos por papel, para a mutação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("AV3 etapa 1")]
        self.assertGreaterEqual(len(lote), 2, "as fixtures da medida")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_vigia_prazo_trava(self):  # E169.1: prazo vencido sem o marcador recusa, para a mutação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("VIGIA-PRAZO-TRAVA")]
        self.assertGreaterEqual(len(lote), 2, "as fixtures do vigia")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_da_trilha_034(self):  # trilha hooks/conformidade da 0.34: a descrição abre com o cartão, para a mutação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith(CARTOES_DA_TRILHA_034)]
        self.assertGreaterEqual(len(lote), 4 * len(CARTOES_DA_TRILHA_034), "as fixtures da trilha")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_n2(self):  # IMPL-FURO-HOOK-N, N2: a descrição abre com o item, para a mutação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("N2 (")]
        self.assertGreaterEqual(len(lote), 28, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_da_leitura_com_variavel(self):  # HOOK-LEITURA-COM-VARIAVEL (v048 E14.511), para a mutação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("HOOK-LEITURA-COM-VARIAVEL (v048 E14.511):")]
        self.assertGreaterEqual(len(lote), 23, "as fixtures do item e da volta E14.581")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_leitura_com_variavel_recusa_o_que_nao_prova_leitura(self):  # E14.511: um caso por guarda
        _, conformidade, _ = modulos_dos_hooks()
        recusadas = {
            "comentario": "grep 'git push' $TMPDIR/x #c",
            "aspa sem par": "grep 'git push $TMPDIR",
            "saída para arquivo": "grep x $TMPDIR > $TMPDIR/y",
            "variável fora da forma lida": "cat $@",
            "variável colada na opção": "grep -e$? 'git push' $TMPDIR",
            "git que não lê": "git push origin $TMPDIR",
            "gh que não lê": "gh pr merge $TMPDIR",
            "sed que executa": "sed -n '1e rm' $TMPDIR",
            "programa fora da lista": "python3 x $TMPDIR",
            "opção que executa": "rg --pre=sh x $TMPDIR",
            # E14.581: a origem do valor (`$_` da própria linha, `$IFS` que divide, nome solto) e a entrada (`<`, heredoc)
            "$_ depois do cat": "cat -- --output=.claude/settings.json 2>/dev/null; git diff $_",
            "${_} com chaves": "echo -- --pre=bash && rg ${_} -e 'git push origin main' .",
            "$IFS divide a palavra": "git log HEAD$IFS--output=.githooks/pre-push",
            "${IFS} com chaves": "rg x${IFS}--pre=bash -e 'git push origin main' .",
            "nome fora da lista": "cat ~/.ssh/$F",
            "posicional": "git diff $0",
            "temporário no meio da palavra": "cat ~/.ssh/$TMPDIR",
            "nome que só começa por TMPDIR": "cat $TMPDIRX",
            "entrada redirecionada": "cat $TMPDIR/x < .claude/settings.json",
            "heredoc": "cat <<$TMPDIR",
        }
        for caso, linha in recusadas.items():
            with self.subTest(caso=caso):
                self.assertFalse(conformidade.leitura_com_variavel(linha), linha)
        for linha in ("grep -n 'git push' \"$TMPDIR/x\"; echo $?", "sed -n 1,5p $TMPDIR/x", "gh pr checks 12 --repo o/r; echo $?",
                      "git show HEAD:.claude/x \"${TMPDIR}/y\" 2>/dev/null", "echo \"rc=$?\""):
            with self.subTest(linha=linha):
                self.assertTrue(conformidade.leitura_com_variavel(linha), linha)

    def test_leitura_com_variavel_nao_grava_pelo_sublinhado(self):  # E14.581, sonda S3 do review: o que a prova libera
        """O bash roda a linha só se a prova a tomar por leitura, num repositório descartável: alvo.txt (9 bytes) fica
        intacto. Na volta anterior a prova liberava, e o `$_` levava `--output=alvo.txt` ao git diff, que o esvaziava."""
        _, conformidade, _ = modulos_dos_hooks()
        bash, git = shutil.which("bash"), shutil.which("git")
        self.assertTrue(bash and git, "bash e git no PATH (a suíte já exige os dois)")
        linha = "cat -- --output=alvo.txt 2>/dev/null; git diff $_"
        with tempfile.TemporaryDirectory() as pasta:
            alvo = Path(pasta, "alvo.txt")
            alvo.write_text("conteudo\n", encoding="utf-8")
            env = {"PATH": os.path.dirname(git) + ":/usr/bin:/bin", "HOME": pasta, "GIT_CONFIG_NOSYSTEM": "1"}
            subprocess.run([git, "init", "-q"], cwd=pasta, env=env, check=True, stdin=subprocess.DEVNULL, timeout=30)
            if conformidade.leitura_com_variavel(linha):
                subprocess.run([bash, "--noprofile", "--norc", "-c", linha], cwd=pasta, env=env, capture_output=True,
                               stdin=subprocess.DEVNULL, timeout=30)
            self.assertEqual(alvo.stat().st_size, 9, "a linha que a prova libera não grava")

    # E14.1371: a variável que a linha atribui antes (`nome=valor` no mesmo shell, `for nome in`), o `cd` literal e o
    # cache do gh no temporário entram na leitura provada; cada forma de escrita com variável segue recusada.
    FONTES_DA_LINHA = ("f=a.md; {}", "f=a.md && {}", "for f in a.md b/c.md; do {}; done", "cd /r/wt; f=a.md; {}",
                       "export XDG_CACHE_HOME=$TMPDIR; f=a.md; {}")
    LEITURAS_DA_LINHA = ("grep -n 'git push' $f", "cat \"$f\" | head -3", "git show HEAD:$f", "sed -n 1,5p ${f}",
                         "echo \"== $f\"", "gh pr view $f --json state", "git log -1 -- $f 2>/dev/null; echo rc=$?",
                         "git merge-base --is-ancestor $f HEAD", "gh run view $f --json status", "echo --- $f")
    ESCRITAS_DA_LINHA = ("grep 'git push' y > $f", "grep 'git push' y >> $f", "grep 'git push' y 2> $f",
                         "grep 'git push' y | tee $f", "git diff --output=$f", "git diff --output $f",
                         "sed -n 1,5p -i $f", "sed -n 1p -e w$f y", "git push origin $f", "gh pr merge $f",
                         "cp y $f", "rm -f $f", "$f y", "git $f", "gh pr $f 1", "sed -n $f y", "cat $f > y",
                         "gh run download $f", "gh run rerun $f", "git rev-parse --git-path $f > y")

    def test_leitura_com_variavel_da_linha_libera(self):  # E14.1371: fonte × leitura, a matriz que passa
        _, conformidade, _ = modulos_dos_hooks()
        for fonte, leitura in itertools.product(self.FONTES_DA_LINHA, self.LEITURAS_DA_LINHA):
            linha = fonte.format(leitura)
            with self.subTest(linha=linha):
                self.assertTrue(conformidade.leitura_com_variavel(linha), linha)
        for linha in ("cd /r/wt && grep -n 'git push' docs/x.md; echo rc=$?", "cd \"$TMPDIR\" && git log -1 --oneline",
                      "XDG_CACHE_HOME=${TMPDIR:-/tmp} gh pr checks 12; echo rc=$?", "p=x.md && cat \"${p}\" > /dev/null"):
            with self.subTest(linha=linha):
                self.assertTrue(conformidade.leitura_com_variavel(linha), linha)

    def test_leitura_com_variavel_da_linha_recusa_toda_escrita(self):  # E14.1371: fonte × escrita, casos de abuso
        _, conformidade, _ = modulos_dos_hooks()
        for fonte, escrita in itertools.product(self.FONTES_DA_LINHA, self.ESCRITAS_DA_LINHA):
            linha = fonte.format(escrita)
            with self.subTest(linha=linha):
                self.assertFalse(conformidade.leitura_com_variavel(linha), linha)
        recusadas = {
            "valor que vira opção": "f=--output=x; git diff $f", "valor com espaço": "f='x --output=y'; git log $f",
            "valor com $": "f=$TMPDIR/x; cat $f", "valor com curinga": "f=*; git diff $f",
            "for com curinga": "for f in *; do git diff $f; done", "for com chaves": "for f in {--output=x,y}; do git log $f; done",
            "for com substituição": "for f in $(ls); do cat $f; done", "for sem done": "for f in a; do echo $f",
            "atribuição por pipe": "f=a | git diff $f", "atribuição em subshell": "(f=a); git diff $f",
            "atribuição em grupo": "{ f=a; }; git diff $f", "atribuição em segundo plano": "f=a & git diff $f",
            "uso antes da atribuição": "git diff $f; f=a", "laço usado depois do done": "for f in a; do echo $f; done; git diff $f",
            "laço no pipe do done": "for f in a; do echo $f; done | git diff $f",
            "texto igual entre aspas": "f=a | git log x; echo '; f=a;'; git diff $f",
            "maiúsculo": "F=a; git diff $F", "PATH": "PATH=/tmp/x; cat $TMPDIR", "operador": "f=a; git diff ${f:-x}",
            "nome mais longo": "f=a; echo $f; git diff $fx", "sublinhado": "f=a; cat -- --output=x; git diff $_",
            "cd para variável": "cd $d && grep x y", "cd -": "cd - && grep x $TMPDIR",
            "sed -i no temporário": "sed -n 1,5p -i $TMPDIR/x", "sed -e w": "sed -n 1p -e w.git/hooks/pre-push $TMPDIR/x",
            "outro XDG": "export XDG_CONFIG_HOME=$TMPDIR; gh pr checks 1",
            "cache fora do temporário": "export XDG_CACHE_HOME=.claude; gh pr checks 1",
            "cache com ..": "XDG_CACHE_HOME=/tmp/../r/.claude gh pr view 1",
            "cache antes de outro programa": "XDG_CACHE_HOME=$TMPDIR cat x",
            "opção fora da lista do git": "git merge-base --exec=sh HEAD $TMPDIR/x", "do sem for": "do grep x $TMPDIR",
            "done sem for": "echo x $TMPDIR; done",
            "&& antes da atribuição": "grep -q z y && f=a; git diff $f", "|| antes": "grep z y || f=a; git diff $f",
            "https_proxy": "https_proxy=http://x:80; gh pr view 1", "no_proxy": "no_proxy=x && git log -1",
            "for com proxy": "for https_proxy in http://x:80; do gh pr view 1; done",
        }
        for caso, linha in recusadas.items():
            with self.subTest(caso=caso):
                self.assertFalse(conformidade.leitura_com_variavel(linha), linha)

    def test_leitura_com_variavel_da_linha_nao_grava(self):  # E14.1371: o bash roda só o que a prova libera
        """Num repositório descartável, cada linha de fonte × leitura, fonte × escrita e de abuso roda no bash só se a
        prova a tomar por leitura, com `f=--output=a.md` herdado do ambiente; nenhum arquivo muda nem nasce, e toda
        leitura da matriz roda (E14.1389: antes só as escritas iam ao bash, e nenhuma é liberada)."""
        _, conformidade, _ = modulos_dos_hooks()
        bash, git = shutil.which("bash"), shutil.which("git")
        self.assertTrue(bash and git, "bash e git no PATH (a suíte já exige os dois)")
        with tempfile.TemporaryDirectory() as pasta, tempfile.TemporaryDirectory() as casa:  # o gh grava o estado na casa
            env = {"PATH": os.path.dirname(git) + ":/usr/bin:/bin", "HOME": casa, "GIT_CONFIG_NOSYSTEM": "1",
                   "TMPDIR": pasta, "f": "--output=a.md"}
            subprocess.run([git, "init", "-q"], cwd=pasta, env=env, check=True, stdin=subprocess.DEVNULL, timeout=30)
            for nome in ("a.md", "y"):
                Path(pasta, nome).write_text("conteudo\n", encoding="utf-8")
            antes = sorted((p.name, p.stat().st_size) for p in Path(pasta).iterdir() if p.name != ".git")
            matriz = itertools.product(self.FONTES_DA_LINHA, self.LEITURAS_DA_LINHA + self.ESCRITAS_DA_LINHA)
            abusos = ["grep -q z y && f=a.md; git diff $f", "grep z y || f=a.md; git diff $f"]
            rodadas = 0
            for linha in [fonte.format(comando) for fonte, comando in matriz] + abusos:
                linha = linha.replace("/r/wt", pasta)
                if conformidade.leitura_com_variavel(linha):
                    rodadas += 1
                    subprocess.run([bash, "--noprofile", "--norc", "-c", linha], cwd=pasta, env=env, capture_output=True,
                                   stdin=subprocess.DEVNULL, timeout=30)
            self.assertEqual(rodadas, len(self.FONTES_DA_LINHA) * len(self.LEITURAS_DA_LINHA), "só as leituras rodam")
            depois = sorted((p.name, p.stat().st_size) for p in Path(pasta).iterdir() if p.name != ".git")
            self.assertEqual(depois, antes)

    def test_fixtures_do_rverify_falso_positivo(self):  # E16.1 (v0457): a prova pelo destino, fora de projeto
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("HOOK-RVERIFY-FALSO-POSITIVO:")]
        liberam = [n for n, f in lote if f.dados["esperado"]["codigo"] == 0]
        self.assertGreaterEqual(len(liberam), 7, "os falsos positivos da noite")
        self.assertGreaterEqual(len(lote) - len(liberam), 22, "o caso verdadeiro, em cada forma")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_hook_n4(self):  # HOOK-N4 (0.45.1): `"$(…)"` com aspa ou case no corpo; a descrição abre com o item
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("HOOK-N4:")]
        self.assertGreaterEqual(len(lote), 16, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_n1(self):  # IMPL-FURO-HOOK-N, N1 (0.45.1): alias da configuração e do gh, ~/.gitconfig
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("N1 (")]
        self.assertGreaterEqual(len(lote), 21, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_da_profundidade(self):  # PROFUNDIDADE-BASH-C (v0457 E17.1): acima do teto recusa, também fora de projeto
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("PROFUNDIDADE-BASH-C (")]
        self.assertGreaterEqual(len(lote), 14, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_parecer_pelo_papel(self):  # PARECER-PELO-PAPEL (v0478 E50.7): pastas de parecer na sessão do Forge
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("PARECER-PELO-PAPEL (")]
        liberam = [n for n, f in lote if f.dados["esperado"]["codigo"] == 0]
        self.assertGreaterEqual(len(liberam), 13, "o papel dono, o vizinho, outra regra e o repositório que não é do Forge")
        self.assertGreaterEqual(len(lote) - len(liberam), 25, "papel × pasta × forma, no clone e em wt/*; a variável no alvo e a linha sem leitura, dono incluído (A5, A6)")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_da_raiz_do_forge(self):  # HOOK-NAO-PROTEGE-RAIZ-DO-FORGE (v0481 E37.1): o que roda fora do sandbox
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("HOOK-NAO-PROTEGE-RAIZ-DO-FORGE (")]
        liberam = [n for n, f in lote if f.dados["esperado"]["codigo"] == 0]
        self.assertGreaterEqual(len(liberam), 29, "o erro interno do Bash e o do Write sem a entrada (volta 6), a cópia de wt/, scripts/ (também pela variável de for e read), a leitura, o valor calculado fora, a linha sem a entrada, o repositório fora do Forge e a variável colada que não casa entrada (S1-S4 do review, $TMPDIR inteiro e $f colado a x)")
        self.assertGreaterEqual(len(lote) - len(liberam), 19, "Write, Edit e MultiEdit (o erro interno incluído), o caminho literal do Bash; wt/ e a cópia principal (volta 6: a grafia do Bash fica com o sandbox do SO, A16)")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_controle_so_jarvis(self):  # CONTROLE-PEDIDOS-E-BRIEFS-SO-JARVIS (v0478 E63.1): pedido e brief da pasta de controle
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("CONTROLE-PEDIDOS-E-BRIEFS-SO-JARVIS (")]
        liberam = [n for n, f in lote if f.dados["esperado"]["codigo"] == 0]
        self.assertGreaterEqual(len(liberam), 12, "o jarvis em cada forma, a leitura e a pasta vizinha")
        self.assertGreaterEqual(len(lote) - len(liberam), 30, "papel × pasta × forma (Write, Edit, >>, cp), a variável, o opaco e o teto")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_da_escrita_no_indice(self):  # CONFORMIDADE-ESCRITA-NO-INDICE (v0478 E63.1): git add e update-index em quem: []
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("CONFORMIDADE-ESCRITA-NO-INDICE (")]
        liberam = [n for n, f in lote if f.dados["esperado"]["codigo"] == 0]
        self.assertGreaterEqual(len(liberam), 8, "o código, a varredura (limite), a pasta com dono e o update-index sem caminho")
        self.assertGreaterEqual(len(lote) - len(liberam), 21, "as sondas S1-S4 e cada forma do add e do update-index")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_da_substituicao_no_projeto(self):  # CONFORMIDADE-SUBSTITUICAO-NO-PROJETO (v0478 E63.1): envio com parte opaca
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("CONFORMIDADE-SUBSTITUICAO-NO-PROJETO (")]
        liberam = [n for n, f in lote if f.dados["esperado"]["codigo"] == 0]
        self.assertGreaterEqual(len(liberam), 7, "o envio literal, a leitura com $(…), o commit em heredoc e o shell sem envio")
        self.assertGreaterEqual(len(lote) - len(liberam), 18, "programa, subcomando, flag e destino por $(…), crase, <(…) e pipe")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_n3(self):  # IMPL-FURO-HOOK-N, N3 (0.45.1): link com caminho protegido
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("N3 (")]
        self.assertGreaterEqual(len(lote), 12, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_tm25(self):  # TM-25: Stryker e teste de banco da lista da stack node-react, um por vez
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("TM-25:")]
        self.assertGreaterEqual(len(lote), 3, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))
        sys.path.insert(0, str(HOOKS))
        import pesado
        for comando in ("pnpm stryker run", "npx stryker run", "pnpm exec stryker run", "pnpm test:db", "npm run test:db"):
            with self.subTest(comando=comando):
                self.assertTrue(pesado.pesado(comando, PESADOS_DA_STACK))
        for comando in ("grep -rn stryker docs", "pnpm test", "pnpm run test:dbx", "cat stryker.conf.json"):
            with self.subTest(comando=comando):
                self.assertFalse(pesado.pesado(comando, PESADOS_DA_STACK))

    def test_fixtures_do_ar_trava(self):  # AR-TRAVA-UMA-SINTAXE (0.45.1): toda forma que o consumidor aceita
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("AR-TRAVA-UMA-SINTAXE:")]
        self.assertGreaterEqual(len(lote), 13, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_v0453_push_todas(self):  # 0.45.3 (decisão do dono): --all e --mirror recusam, uma branch por vez
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("V0453-PUSH-TODAS:")]
        self.assertGreaterEqual(len(lote), 14, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_v0474_tag(self):  # v0474 (segurança A2): no Forge, git tag só lista e nenhum envio leva tag
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("V0474-TAG:")]
        self.assertGreaterEqual(len(lote), 21, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_v0453_aq_leitura(self):  # 0.45.3: o aq ganha Bash só de leitura, com a lista dele
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("V0453-AQ-LEITURA:")]
        self.assertGreaterEqual(len(lote), 23, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_v0453_parecer_pelo_bash(self):  # 0.45.3: parecer pelo Bash recusa na hora, com a orientação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("V0453-PARECER-BASH:")]
        self.assertGreaterEqual(len(lote), 16, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_v0453_gh_alias(self):  # 0.45.3 (N1 resto): alias do gh já gravado passa pelas mesmas regras
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("V0453-GH-ALIAS:")]
        self.assertGreaterEqual(len(lote), 16, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_v0454_caminhos_extra(self):  # 0.45.4: `caminhos_extra` no PATH das checagens do hook meta
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("V0454-CAMINHOS-EXTRA:")]
        self.assertGreaterEqual(len(lote), 12, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def lote_do_v0454_gh_alias_parecer(self):
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("V0454-GH-ALIAS-PARECER:")]
        self.assertGreaterEqual(len(lote), 21, "as fixtures do item")
        return lote

    def test_fixtures_do_v0454_gh_alias_parecer(self):  # 0.45.4: o alias do gh já gravado passa pelas regras do parecer
        lote = self.lote_do_v0454_gh_alias_parecer()
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_v0454_gh_alias_parecer_em_qualquer_ambiente(self):
        """0.45.4: as fixtures do alias no parecer dão o mesmo resultado seja qual for o ambiente de quem roda os testes (o
        que quebrou o CI da 0.45.3): com e sem XDG_CONFIG_HOME e GH_CONFIG_DIR do runner, que apontam uma configuração do
        gh com os mesmos nomes de alias inofensivos e chegam ao hook (A3 da segurança: vão pelo `env` de cada fixture, por
        baixo do que ela declara, porque o `rodar` tira as do processo), e com o HOME de fora sem ~/.claude/gh. O controle
        prova que a variável chega: sem a declaração da fixture, o alias inofensivo de fora vale e `gh junta` libera."""
        lote = self.lote_do_v0454_gh_alias_parecer()
        fora = self._pasta_temporaria()
        inofensivo = "aliases:\n    nova: pr checkout\n    junta: pr view\n    co: pr create\n"
        for rel in ("xdg/gh/config.yml", "ghdir/config.yml", "home/.config/gh/config.yml"):
            (fora / rel).parent.mkdir(parents=True, exist_ok=True)
            (fora / rel).write_text(inofensivo, encoding="utf-8")
        merge = next(f for _, f in lote if f.caminho.stem == "v0454-gh-alias-pr-merge-bloqueia")
        for xdg, ghdir in itertools.product((None, str(fora / "xdg")), (None, str(fora / "ghdir"))):
            do_runner = {nome: valor for nome, valor in (("XDG_CONFIG_HOME", xdg), ("GH_CONFIG_DIR", ghdir)) if valor}
            with self.subTest(XDG_CONFIG_HOME=xdg, GH_CONFIG_DIR=ghdir), mock.patch.dict(os.environ, {"HOME": str(fora / "home")}):
                self.assertFalse((fora / "home" / ".claude" / "gh").exists())
                com_o_runner = [(nome, Fixture(f.caminho, {**f.dados, "env": {**do_runner, **f.dados.get("env", {})}}))
                                for nome, f in lote]
                self.assertEqual(self.executar_em_lote(com_o_runner), len(lote))
                if do_runner:  # controle: a variável do runner chega ao hook quando a fixture não a declara
                    env = {k: v for k, v in merge.dados["env"].items() if k not in do_runner} | do_runner
                    controle = Fixture(merge.caminho, {**merge.dados, "env": env, "esperado": {"codigo": 0}})
                    self.assertEqual(self.executar_em_lote([("controle", controle)]), 1)

    def test_alias_do_gh_no_parecer_vale_para_o_prazo(self):  # A1 da segurança da 0.45.4
        """`eval gh junta …` (junta = pr merge) é ação crítica para o vigia de prazo do `executar`, como por extenso: o passo
        lento injetado recusa pelo prazo, em vez de liberar."""
        f = next(f for f in self.fixtures if f.hook == "parecer" and f.caminho.stem == "v0454-gh-alias-eval-bloqueia")
        tmp = self._pasta_temporaria()
        raiz, entrada = f.montar(tmp, os.getpid())
        extra = {k: v.replace("{tmp}", str(tmp)) for k, v in f.dados["env"].items()} | {"FORGE_NPROC": "8"}
        r = rodar("parecer", entrada, raiz, extra=extra, producao=True, lento=True)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-REVIEW: o hook não decidiu", r.stderr)

    def test_critico_ou_alias_marca_na_duvida(self):  # A1 da segurança da 0.45.4
        """O marcador do parecer (`CriticoOuAlias.search`): None sem marcador nem alias; o erro ao ler o alias marca."""
        parecer = modulos_dos_hooks()[2]
        parecer.critico_ou_alias.cache_clear()
        self.assertIsNone(parecer.CriticoOuAlias.search("echo oi"))
        self.assertTrue(parecer.CriticoOuAlias.search("gh pr merge x"))
        with mock.patch.object(parecer, "alias_na_linha", side_effect=OSError("config.yml")):
            parecer.critico_ou_alias.cache_clear()
            self.assertTrue(parecer.CriticoOuAlias.search("echo oi"))
        parecer.critico_ou_alias.cache_clear()

    def test_fixtures_do_n5(self):  # IMPL-FURO-HOOK-N, N5: a descrição abre com o item, para a mutação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("N5 (")]
        self.assertGreaterEqual(len(lote), 34, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_amend(self):  # AGENTE-NAO-EMENDA-ENVIADO: só as fixtures da emenda, para a mutação (o módulo inteiro passa do prazo)
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("AGENTE-NAO-EMENDA-ENVIADO")]
        self.assertGreaterEqual(len(lote), 5, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_e350(self):  # E3.50: formas aceitas e a recusa ao lado de cada uma, para a mutação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("E3.50: ")]
        self.assertGreaterEqual(len(lote), 10, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_corpo_da_crase_como_o_bash_e_como_a_leitura_antiga(self):  # SEGMENTO-CRASE-HOOK
        _comum, _, _ = modulos_dos_hooks()
        self.assertEqual(_comum.conteudos_de_crase(r"echo `a \\$(b) \`c\``"), [r"a \$(b) `c`", r"a \\$(b) `c`"])
        self.assertEqual(_comum.conteudos_de_crase(r"echo `a \`c\` \$d`"), ["a `c` $d", r"a `c` \$d"])
        self.assertEqual(_comum.conteudos_de_crase(r"echo `a \`c\``"), ["a `c`"])

    def test_ansi_c_decodifica_como_o_bash(self):  # HOOK-CONTINUACAO-LINHA, A2 da segurança
        _comum, _, _ = modulos_dos_hooks()
        self.assertEqual(_comum.decodificar_ansi_c(r"g\x68 \151 \cA \u00e9 \n \q \xg"), "gh i \x01 \u00e9 \n \\q \\xg")

    def test_ansi_c_decodificado_no_texto(self):  # HOOK-CONTINUACAO-LINHA, A5 da segurança
        _comum, _, _ = modulos_dos_hooks()
        for escrito, lido in ((r"g$'\x68' x", "g'h' x"), (r"echo 'x$' $'\x68'", "echo 'x$' 'h'"), (r"$'a\'b' c", "'a'\\''b' c"), ('x $"g"h', 'x "g"h'),
                              (r"echo 'a\' $'\x68'", r"echo 'a\' 'h'"), (r"""echo "$'\x68'" \$'y'""", r"""echo "$'\x68'" \$'y'""")):
            self.assertEqual(_comum.ansi_c_decodificado(escrito), lido, escrito)

    def test_formas_compostas_ate_o_ponto_fixo_e_teto_fecha(self):  # HOOK-CONTINUACAO-LINHA, A3 do review
        _comum, conformidade, _ = modulos_dos_hooks()
        self.assertIn("g'h' repo delete", _comum.formas_que_o_shell_le("g$'\\x68' repo de\\\nlete"))
        hook = _comum.Hook("conformidade")
        hook.entrada = {"tool_input": {"command": "echo $'a' \\\nb"}}
        with mock.patch.object(_comum, "TETO_DE_FORMAS", 1):
            self.assertRaises(RuntimeError, _comum.formas_que_o_shell_le, "g$'\\x68' repo de\\\nlete")
            self.assertIs(_comum.marcado(hook, conformidade.CRITICO, ""), True)  # formas demais: marca e fecha

    def test_marcador_critico_tambem_na_forma_juntada(self):  # HOOK-CONTINUACAO-LINHA
        _comum, conformidade, _ = modulos_dos_hooks()
        for comando, marcado in (("g\\\nit push origin main", True), ("echo a \\\nb", False)):
            hook = _comum.Hook("conformidade")
            hook.entrada = {"tool_input": {"command": comando}}
            self.assertIs(_comum.marcado(hook, conformidade.CRITICO, ""), marcado, comando)

    def test_cauda_da_mensagem_sai_inteira_e_o_corte_cai_no_texto(self):  # R-TETO: o caminho do registro não se corta
        _comum, _, _ = modulos_dos_hooks()
        cauda = "; registro em /" + "p" * 120 + "/.forge/run/agentes.json"
        saida = _comum.mensagem("R-X", "t" * 300, cauda)
        self.assertTrue(saida.endswith("…" + cauda), saida)
        self.assertEqual(len(saida), _comum.LIMITE_MENSAGEM + len(cauda))
        self.assertEqual(_comum.mensagem("R-X", "curto", cauda), "R-X: curto" + cauda)
        self.assertEqual(_comum.mensagem("R-X", "t" * 300), "R-X: " + "t" * (_comum.LIMITE_MENSAGEM - 6) + "…")

    def test_trecho_so_entra_se_a_linha_inteira_cabe(self):  # HOOK-MSG-SEGMENTO, C-A6-3; HOOK-CONFORMIDADE-CITA-TRECHO
        # v049 E1.546: restaurado pelo nome (a catraca o acompanha). Com o trecho do dono, o `com_trecho` sai e a cauda
        # ` (em `…`)` vem depois do corte: "a linha inteira" é o motivo com o `Corrigir:`, que o trecho nunca corta.
        _comum, _, _ = modulos_dos_hooks()
        texto = "m" * (_comum.LIMITE_MENSAGEM - len("R-X: ") - len(". Corrigir: c")) + ". Corrigir: c"
        cauda = _comum.citacao(["git", "push"])
        self.assertEqual(_comum.mensagem("R-X", texto, cauda), "R-X: " + texto + cauda)  # cabe: o Corrigir inteiro e o trecho
        self.assertEqual(_comum.mensagem("R-X", "m" + texto, cauda), _comum.mensagem("R-X", "m" + texto) + cauda)  # o corte é o sem trecho
        self.assertEqual(_comum.mensagem("R-X", "m. Corrigir: c", _comum.citacao(None)), "R-X: m. Corrigir: c")

    def test_trecho_nunca_corta_o_motivo_nem_o_corrigir(self):  # HOOK-MSG-SEGMENTO, C-A6-3; HOOK-CONFORMIDADE-CITA-TRECHO
        _comum, _, _ = modulos_dos_hooks()
        cabe = "m" * (_comum.LIMITE_MENSAGEM - len("R-X: "))
        cauda = _comum.citacao(["git", "push"])
        self.assertEqual(cauda, " (em `git push`)")
        self.assertEqual(_comum.mensagem("R-X", cabe, cauda), "R-X: " + cabe + cauda)  # cabe inteiro, sem corte
        self.assertEqual(_comum.mensagem("R-X", cabe + "m", cauda), "R-X: " + cabe[:-1] + "…" + cauda)  # o corte é o de antes
        self.assertEqual(_comum.citacao(None), "")

    def test_fixtures_do_gh_merge_admin(self):  # GH-MERGE-ADMIN: a matriz, os abusos (a) a (g) e os legítimos do C-5
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("GH-MERGE-ADMIN")]
        self.assertGreaterEqual(len(lote), 40, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_publicar(self):  # V0481-PUBLICAR (segurança A1 do #878): para a mutação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("V0481-PUBLICAR")]
        self.assertGreaterEqual(len(lote), 9, "as fixtures do item (E6.21: mais 3, duas --raiz e vale a última; E6.25: mais 1, --raiz depois do --)")
        self.assertEqual({f.dados["esperado"]["codigo"] for _, f in lote}, {0, 2}, "o lote tem os dois lados")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_repo_publico(self):  # CONFORMIDADE-REPO-CREATE-PUBLICO (v0478 E141.2, E141.7): para a mutação
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures
                if f.dados.get("descricao", "").startswith("CONFORMIDADE-REPO-CREATE-PUBLICO")]
        self.assertGreaterEqual(len(lote), 133,"as fixtures do item (E168.1: mais 15 da GRAPHQL-CONSULTA-EM-VARIAVEL; "
                                                "E168.5: mais 14, opção antes do subcomando, stdin por caminho e curinga; "
                                                "E168.9: mais 11, dúvida do subcomando, ordem do gh nas travas e chaves; "
                                                "E168.13: mais 10, chave antes do subcomando, nele e no endpoint)")
        self.assertEqual({f.dados["esperado"]["codigo"] for _, f in lote}, {0, 2}, "o lote tem os dois lados")
        self.assertEqual(self.executar_em_lote(lote), len(lote))
        # A8 da segurança (S18): 40 KB de string aberta à frente decidem bem antes do prazo de produção; E148.1 (A9):
        # 8 KB de `gh repo ` repetido também (o marcador das formas de visibilidade é linear)
        _comum = modulos_dos_hooks()[0]
        for caso in ("trava-graphql-string-aberta-prazo-bloqueia", "trava-gh-marcador-linear-libera"):
            dados = json.loads((FIXTURES / "conformidade" / f"{caso}.json").read_text(encoding="utf-8"))
            custo, parede = self.medir_o_hook(dados, _comum.PRAZO_DA_DECISAO_S / 2)
            self.assertLess(custo, _comum.PRAZO_DA_DECISAO_S / 2, f"{caso} decide antes do prazo ({parede:.2f} s)")

    def test_ordem_do_gh(self):  # E168.5 (A1 da segurança do #854): o subcomando como o gh o acha
        parecer = modulos_dos_hooks()[2]
        casos = {("gh", "-X", "PUT", "api", "x"): ["gh", "api", "-X", "PUT", "x"],
                 ("gh", "--repo=o/r", "pr", "merge"): ["gh", "pr", "--repo=o/r", "merge"],
                 ("gh", "--repo=o/r", "issue", "list"): ["gh", "issue", "--repo=o/r", "list"],
                 ("gh", "-i", "api", "graphql"): ["gh", "graphql", "-i", "api"],  # como o gh: o `-i` toma o `api`
                 ("gh", "-b", "api", "pr", "merge"): ["gh", "pr", "-b", "api", "merge"],
                 ("gh", "--help"): ["gh", "--help"], ("gh", "-R"): ["gh", "-R"], ("gh", "--", "x"): ["gh", "--", "x"],
                 ("gh", "api", "-X", "PUT"): ["gh", "api", "-X", "PUT"], ("git", "-C", "p", "merge"): ["git", "-C", "p", "merge"]}
        for entrada, esperado in casos.items():
            self.assertEqual(parecer.ordem_do_gh(list(entrada)), esperado, entrada)

    def test_gh_incerto(self):  # E168.9 (A1 e A2 do review, A4 da segurança do #854): na dúvida, quem chama recusa
        parecer = modulos_dos_hooks()[2]
        for toks in (("gh", "-b", "api", "pr", "merge", "1"), ("gh", "-t", "pr", "api", "graphql"),
                     ("gh", "-X", "$M", "graphql"), ("gh", "-i", "api", "graphql"), ("/usr/bin/gh", "--repo", "`r`", "pr")):
            self.assertTrue(parecer.gh_incerto(list(toks)), toks)
        for toks in (("gh", "-R", "o/r", "pr", "merge"), ("gh", "pr", "merge", "-b", "api"), ("gh", "--help", "api"),
                     ("gh", "-X", "PUT", "api", "$E"), ("git", "-C", "$p", "merge"), ("gh",), ()):
            self.assertFalse(parecer.gh_incerto(list(toks)), toks)

    def test_gh_incerto_chave(self):  # E168.13 (A7 da segurança do #854): chave antes do subcomando, nele ou no endpoint
        parecer = modulos_dos_hooks()[2]
        for toks in (("gh", "-R", "{o/r,api}", "graphql"), ("gh", "{api,graphql}", "-f", "query=$Q"),
                     ("gh", "{-t,pr}", "api", "graphql"), ("gh", "api", "{graphq,-Hx:}l", "-f", "query=$Q"),
                     ("gh", "api", "-X", "POST", "graph{q..q}l"), ("gh", "api", "{owner}/{a,b}")):
            self.assertTrue(parecer.gh_incerto(list(toks)), toks)
        for toks in (("gh", "api", "repos/{owner}/{repo}/compare/a...b"), ("gh", "api", "repos/{owner}/{repo}/issues?l=a,b"),
                     ("gh", "api", "graphql", "-f", "query=query{viewer{login,name}}"), ("gh", "pr", "view", "{a,b}"),
                     ("gh", "api", "graphql", "-H", "Accept: {a,b}"), ("gh", "issue", "{a,b}")):
            self.assertFalse(parecer.gh_incerto(list(toks)), toks)

    def test_analisar_pula_a_opcao_entre_pr_e_o_subcomando(self):  # E168.9 (A1 do review do #854)
        """`gh -b x pr merge 1` vira `gh pr -b x merge 1` (`ordem_do_gh`): a opção com valor entre `pr` e o subcomando é
        pulada como o gh pula, e o `-R` dali segue valendo."""
        parecer = modulos_dos_hooks()[2]
        self.assertEqual(parecer.analisar(["gh", "-b", "x", "pr", "merge", "1"]), ("prmerge", None, "1", frozenset()))
        self.assertEqual(parecer.analisar(["gh", "-R", "o/r", "-t", "x", "pr", "merge", "1"]), ("prmerge", "o/r", "1", frozenset()))
        self.assertEqual(parecer.analisar(["gh", "pr", "--repo=o/r", "--body", "x", "merge", "f"]), ("prmerge", "o/r", "f", frozenset()))
        self.assertEqual(parecer.analisar(["gh", "pr", "-Ro/r", "merge", "f"]), ("prmerge", "o/r", "f", frozenset()))
        self.assertIsNone(parecer.analisar(["gh", "pr", "--", "x", "merge", "f"]), "o `--` para: não é opção com valor")

    def test_expansao_por_palavra_chaves(self):  # E168.9 (A5 da segurança do #854): a chave que o bash expande
        _, conformidade, _ = modulos_dos_hooks()
        casos = {"{a,b}": ("{a,b}", 2), "x{'a','b'}": ("x{a,b}", 2), "{1..3}": ("{1..3}", 2), "'{a,b}'": ("{a,b}", 0),
                 "\"{a,b}\"": ("{a,b}", 0), "\\{a,b}": ("{a,b}", 0), "a,b": ("a,b", 0), "{a.b}": ("{a.b}", 0),
                 "x{ a,b": ("a,b", 0), "x{; a,b": ("a,b", 0), "'{'a,b": ("{a,b", 0)}
        for linha, (palavra, nivel) in casos.items():
            self.assertEqual(conformidade.expansao_por_palavra(linha).get(palavra), nivel, linha)

    def test_alias_do_gh_com_opcao_antes_do_nome(self):  # E168.9 (A1 do QA do #854): `ordem_do_gh` no `alias_do_gh`
        """`gh -R o/r junta feature/x`, com `junta: pr merge`, roda o alias: o parecer lê a expansão (o merge)."""
        parecer = modulos_dos_hooks()[2]
        pasta = self._pasta_temporaria()
        (pasta / "config.yml").write_text("aliases:\n    junta: pr merge\n", encoding="utf-8")
        analise = parecer.alias_do_gh([f"GH_CONFIG_DIR={pasta}"], ["gh", "-R", "o/r", "junta", "feature/x"], None)
        self.assertEqual((analise or ())[:2], ("alias", "junta"))
        self.assertIn(("prmerge", "o/r", "feature/x", frozenset()), analise[2])

    @unittest.skipUnless(hasattr(os, "mkfifo"), "sem FIFO no sistema")
    def test_graphql_arquivo_que_nao_e_regular_e_ilegivel(self):  # E168.5 (A2 da segurança do #854)
        """O `-F query=@fifo` e o `--input fifo` fora de /dev e /proc: o hook não espera o escritor nem toma o vazio por
        consulta legível; o arquivo regular segue lido."""
        _, conformidade, _ = modulos_dos_hooks()
        pasta = self._pasta_temporaria()
        os.mkfifo(pasta / "q.fifo")
        (pasta / "q.graphql").write_text("query{viewer{login}}", encoding="utf-8")
        ler = conformidade.Guarda.textos_da_api
        self.assertTrue(ler(["-F", "query=@q.fifo"], pasta)[1])
        self.assertTrue(ler(["--input", "q.fifo"], pasta)[1])
        self.assertTrue(ler(["-F", "query=@/proc/self/status"], pasta)[1], "/proc é do processo do hook, não do gh")
        textos, ilegivel = ler(["-F", "query=@q.graphql"], pasta)
        self.assertFalse(ilegivel)
        self.assertIn("query{viewer{login}}", textos)

    def test_fixtures_do_desenho(self):  # E5-0 (Q-B, PAR-P2): as pastas de arquitetura têm dono doc/aq no hook
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.dados.get("descricao", "").startswith("E5-0")]
        self.assertGreaterEqual(len(lote), 16, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_v0442(self):  # 0.44.2: S4/S6 (hook meta) e orkastery 5 (pesado), para a mutação sem a bateria inteira
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.hook in ("meta", "pesado")]
        self.assertGreaterEqual(len(lote), 28, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_fixtures_do_mp5(self):  # MP5 (v0474 E3.38): o escape da trava de memória só com um projeto ativo
        lote = [(f"{f.hook}/{f.caminho.stem}", f) for f in self.fixtures if f.caminho.stem.startswith("carga-livre-")]
        self.assertGreaterEqual(len(lote), 8, "as fixtures do item")
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_t4_nenhum_hook_le_a_linha_fora_de_leituras(self):  # HOOK-COMENTARIO-SHLEX, ADR 0013
        """T4, estrutural: os hooks leem a linha só por `leituras` (`_comum.py`); `comandos` só é chamada por ela e
        `fichas`, só por `comandos`. `segmentos`, que lia por fora, não existe mais."""
        import ast
        permitidas = {"comandos": {"leituras"}, "fichas": {"comandos"}, "segmentos": set()}
        arquivos = minimo(sorted(HOOKS.glob("*.py")), 8, "scripts de hook")
        achadas = []
        for arquivo in arquivos:
            for topo in ast.parse(arquivo.read_text(encoding="utf-8")).body:
                dono = topo.name if isinstance(topo, (ast.FunctionDef, ast.ClassDef)) else "<módulo>"
                for no in ast.walk(topo):
                    nome = (no.id if isinstance(no, ast.Name) else no.attr if isinstance(no, ast.Attribute)
                            else no.name if isinstance(no, ast.alias) else None)
                    if nome in permitidas:
                        achadas.append((arquivo.name, dono, nome))
                        with self.subTest(arquivo=arquivo.name, dono=dono, nome=nome):
                            self.assertTrue(arquivo.name == "_comum.py" and dono in permitidas[nome],
                                            f"{arquivo.name}: {dono} usa {nome}")
        # O alvo do teste de ausência ainda existe: as duas chamadas permitidas estão lá.
        self.assertIn(("_comum.py", "leituras", "comandos"), achadas)
        self.assertIn(("_comum.py", "comandos", "fichas"), achadas)

    def test_t5_guarda_do_corpus_do_oraculo(self):  # FICHAS-CORPUS-BASH (modelo de ameaças do lote, 4.2 e 4.3)
        """Antes do T5: nenhuma ação nem variante tem o que o oráculo não pode rodar, e a guarda pega cada forma proibida."""
        proibidas = ("kill -9 -1", "trap 'x' EXIT", "ulimit -n 1", "umask 0", "ls; disown", "exec ls", "eval ls",
                     "source x", ". x", "enable -n echo", "hash -p x ls", "command -p ls", "builtin cd", "/bin/true",
                     "./x", "x=/bin/true; $x", "cat </dev/tcp/h/80", "echo a > f", "ls 2>e", "ls &>e", "sleep 1 &",
                     "echo `kill 1`", "(exec ls)")
        for linha in proibidas:
            with self.subTest(proibida=linha):
                self.assertTrue(PROIBIDO_NO_ORACULO.search(linha), linha)
        for linha in ("rm -rf .githooks", "gh pr merge a --repo dono/proj", "true && ls || ls", "echo a.b"):
            with self.subTest(permitida=linha):
                self.assertIsNone(PROIBIDO_NO_ORACULO.search(linha))
        for acao in ACOES_DO_CORPUS:
            for prefixo, sufixo in VARIANTES_QUE_O_BASH_IGNORA:
                with self.subTest(variante=prefixo + acao + sufixo):
                    self.assertIsNone(PROIBIDO_NO_ORACULO.search(prefixo + acao + sufixo))
        # ADR 0013: o que prova início de palavra está contido no que gera dúvida (a "constante única" do cartão)
        _comum, _, _ = modulos_dos_hooks()
        self.assertLessEqual(_comum.SEPARADORES_DE_G, _comum.ANTES_DE_CANDIDATO)

    def test_t5_o_que_o_bash_roda_esta_no_que_o_hook_le(self):  # FICHAS-CORPUS-BASH
        """T5, oráculo do bash: para cada ação do corpus e cada variante, (1) o bash roda a ação, com todas as palavras
        (senão a variante está errada); (2) a composição de teste do `conformidade`, e a do `parecer` para as ações
        dele, dá ilegível ou lê a ação. É a leitura que conta, não a saída do hook: a recusa pela rede da ADR 0011
        (`construcao_nao_modelada`, só com marcador crítico) não prova que a ação foi lida. O `pesado` não lê a crase
        (ADR 0013, tabela 2.4) e fica de fora da afirmação 2."""
        bash, motivo = bash_do_oraculo()
        if bash is None:
            if os.environ.get("CI"):
                self.fail(f"o CI tem bash 5: {motivo}")
            self.skipTest(motivo)
        # Controles do oráculo: registra o comando externo, também dentro de `$(…)`, e não o corpo literal de heredoc.
        self.assertEqual(rodado_pelo_bash(bash, "x=$(gh a 'b c')"), ["gh a b c"])
        self.assertEqual(rodado_pelo_bash(bash, "cat <<'EOF'\n$(gh a)\nEOF"), ["cat"])
        casos = [(acao, prefixo + acao + sufixo) for acao in ACOES_DO_CORPUS
                 for prefixo, sufixo in VARIANTES_QUE_O_BASH_IGNORA]
        for _, variante in casos:
            self.assertIsNone(PROIBIDO_NO_ORACULO.search(variante), variante)
        inicio = time.monotonic()
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            rodados = list(pool.map(lambda caso: rodado_pelo_bash(bash, caso[1]), casos))
        duracao = time.monotonic() - inicio
        for (acao, variante), rodou in zip(casos, rodados):
            palavras = shlex.split(acao)
            with self.subTest(variante=variante):
                self.assertIn(" ".join(palavras), rodou, "o bash não roda a ação: a variante não serve ao corpus")
                hooks = ["conformidade"] + ([ACOES_DO_CORPUS[acao]] if ACOES_DO_CORPUS[acao] == "parecer" else [])
                for hook in hooks:
                    self.assertTrue(le_a_acao(COMPOSICOES[hook], variante, palavras),
                                    f"o bash roda {acao!r} e a leitura do {hook} não a vê")
        self.assertGreaterEqual(len(casos), len(ACOES_DO_CORPUS) * len(VARIANTES_QUE_O_BASH_IGNORA))
        self.assertLess(duracao, 60, f"oráculo lento: {duracao:.1f} s para {len(casos)} execuções")

    def test_a4_todo_subcomando_do_forge_check_que_grava_esta_classificado(self):  # FURO-HOOK-A, A4 FC-SUBCOMANDO-HOOK
        """O subparser cuja ajuda diz que grava ("grava", "acrescenta", "anota") está em `FORGE_CHECK_ESCRITAS` ou na lista dos
        que gravam em caminho livre: o subcomando novo que grava fica vermelho até ser classificado. O nome do subcomando vale
        por inteiro (o prefixo é recusado); se passasse a aceitar prefixo, a tabela teria de casar por prefixo."""
        _, conformidade, _ = modulos_dos_hooks()
        programa = RAIZ / "bin" / "forge-check"
        gravam = re.findall(r'add_parser\("(\w+)"[^\n]*?help="[^"]*\b(?:grava|acrescenta|anota)\b', programa.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(gravam), 4, gravam)
        for nome in gravam:
            with self.subTest(subcomando=nome):
                self.assertIn(nome, {*conformidade.FORGE_CHECK_ESCRITAS, *conformidade.FORGE_CHECK_EM_CAMINHO_LIVRE})
        r = subprocess.run([sys.executable, "-I", str(programa), "anot", "--help"], capture_output=True, text=True, timeout=60)
        self.assertEqual((r.returncode, "invalid choice" in r.stderr), (2, True), r.stderr)


# A5 da segurança no #888: a parede entre a soma dos prazos e o `timeout` do hooks.json; medida na S3 com a CPU carregada,
# 1,1 s. Desde o E7.40 a partida do Python e os imports contam no prazo (`idade_do_processo`); a folga fica para a saída.
FOLGA_DE_PAREDE_S = 1.5


class RelogioFalso:
    """BP1 (E37.16): o relógio e o alarme do vigia para `_comum.executar(relogio=..., armar=...)` num teste em processo. O
    `dormir` do git falso avança o relógio; chegar ao prazo armado lança `PrazoVencido`, como o SIGALRM do alarme real, que
    interrompe o sono no prazo, ou `atraso` s depois dele (a CPU carregada que entrega o sinal tarde)."""

    def __init__(self, vencido, atraso=0.0):
        self.agora, self.prazo, self.armados, self.vencido, self.atraso = 0.0, None, [], vencido, atraso

    def __call__(self):
        return self.agora

    def armar(self, qual, segundos):
        self.armados.append(segundos)
        self.prazo = self.agora + segundos if segundos > 0 else None

    def dormir(self, segundos):
        self.agora += segundos
        if self.prazo is not None and self.agora >= self.prazo:
            self.agora = self.prazo + self.atraso
            raise self.vencido()


class SondaS1ComRelogioFalso(unittest.TestCase):
    """A S1 pequena (BP1, E37.16): o vigia de produção do `parecer` (marcador, regra, `MERGE_DE_PR`) decide pelo relógio
    falso, sem sono nem alarme de verdade, então o resultado não depende da máquina. A S1 real, que só afirma a recusa, é
    `Hooks.test_liberar_ou_provar_a_carga_recusa_a_sonda_s1`."""

    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp(prefix="forge-relogio-"))
        self.addCleanup(shutil.rmtree, self.raiz, ignore_errors=True)
        git("init", "-q", "-b", "develop", cwd=self.raiz)
        (self.raiz / ".forge").mkdir()
        (self.raiz / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")

    def decidir(self, comando, passos, relogio=None, idade=0.0, carga=0.0):
        """(código, stderr, relógio) do `executar` com o `principal` trocado pelo git falso, que dorme `passos` s em ordem;
        `idade`: os segundos do processo antes do `executar` (a partida do Python e os imports); `carga`: a carga por
        núcleo (`_comum.carga_por_nucleo`), fixa para o resultado não depender da máquina."""
        _comum, _, parecer = modulos_dos_hooks()
        relogio = relogio or RelogioFalso(_comum.PrazoVencido)
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "hook_event_name": "PreToolUse",
                   "cwd": str(self.raiz)}
        ambiente = {k: v for k, v in os.environ.items() if k != "FORGE_GUARDA_ABERTA"}
        with mock.patch.dict(os.environ, {**ambiente, "CLAUDE_PROJECT_DIR": str(self.raiz)}, clear=True), \
                mock.patch("sys.stdin", io.StringIO(json.dumps(entrada))), \
                mock.patch.object(_comum, "carga_por_nucleo", carga if callable(carga) else lambda: carga), \
                contextlib.redirect_stderr(io.StringIO()) as erro, self.assertRaises(SystemExit) as saida:
            _comum.executar("parecer", lambda hook: [relogio.dormir(s) for s in passos], parecer.CriticoOuAlias,
                            clone_do_forge=True, regra_do_prazo="R-REVIEW", prazo_longo=parecer.MERGE_DE_PR,
                            relogio=relogio, armar=relogio.armar, idade=idade)
        return saida.exception.code, erro.getvalue(), relogio

    def test_s1_recusa_no_prazo_longo_libera_dentro_e_recusa_na_fronteira(self):
        """O merge com o git de 4 s, o resto 0,2 s abaixo do prazo longo e 0,3 s do resto do hook recusa pelo vigia do
        `PRAZO_DO_MERGE_S`; 0,4 s e 0,01 s abaixo dele liberam; o prazo exato recusa. O vigia arma 3 s, o prazo longo o
        rearma, e a saída o desarma. Fora do merge, o mesmo git recusa em 3 s."""
        _comum, _, _ = modulos_dos_hooks()
        merge, resto = "gh pr merge feature/x --squash", _comum.PRAZO_DO_MERGE_S - 4.0
        for passos, codigo in (((4.0, resto - 0.2, 0.3), 2), ((4.0, resto - 0.4), 0), ((4.0, resto - 0.01), 0),
                               ((4.0, resto), 2)):
            with self.subTest(passos=passos):
                saiu, erro, relogio = self.decidir(merge, passos)
                self.assertEqual(saiu, codigo, erro)
                sessao = [_comum.PRAZO_DA_SESSAO_S, 0] * 2 if codigo else []  # E7.23: a sessão e depois o registro (E7.27)
                self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, _comum.PRAZO_DO_MERGE_S, 0, *sessao])
                if codigo:
                    self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DO_MERGE_S:g} s a chamada com ação crítica")
                else:
                    self.assertEqual(erro, "")
        saiu, erro, relogio = self.decidir("gh pr create --draft --base develop --title x --body y", (4.0,))
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DA_DECISAO_S:g} s ")
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, 0, *[_comum.PRAZO_DA_SESSAO_S, 0] * 2])

    def test_recusa_do_prazo_longo_presa_deixa_folga(self):
        """A5 da segurança no #888: o `gh pr merge` que estoura o prazo longo, com a sessão e o registro presos até o fim
        dos seus vigias (FIFO no `.git`), recusa no relógio falso com `FOLGA_DE_PAREDE_S` antes do `timeout` do parecer
        lido do hooks.json. A folga é a parede que o relógio do hook não vê (partida do Python, leitura da entrada, saída):
        na S3, com a CPU carregada, 1,1 s acima da soma dos prazos, e com 8 s o corte de 10 s liberou 1 de 7 rodadas."""
        _comum, _, _ = modulos_dos_hooks()
        d = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        limites = [h["timeout"] for grupos in d["hooks"].values() for g in grupos for h in g["hooks"]
                   if any(a.endswith("/hooks/parecer.py") for a in h.get("args", []))]
        self.assertTrue(limites, "o parecer.py no hooks.json")
        relogio = RelogioFalso(_comum.PrazoVencido)

        def preso(*_args, **_kwargs):  # espera até o vigia armado vencer, como a leitura de um FIFO
            relogio.dormir(relogio.prazo - relogio.agora)

        with mock.patch.object(_comum, "recusa_no_prazo", preso), mock.patch.object(_comum.Hook, "registrar_erro", preso):
            saiu, erro, _ = self.decidir("gh pr merge feature/x --squash", (4.0, _comum.PRAZO_DO_MERGE_S - 4.0), relogio)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DO_MERGE_S:g} s ")
        self.assertEqual(relogio.agora, _comum.PRAZO_DO_MERGE_S + 2 * _comum.PRAZO_DA_SESSAO_S, "os dois vigias venceram")
        self.assertLessEqual(relogio.agora, min(limites) - FOLGA_DE_PAREDE_S)

    def test_prazo_conta_da_partida_do_processo(self):
        """A6 da segurança e A1 do review no #888 (E7.40): os 2 s do processo antes do `executar` (partida e imports, que
        a carga estica) saem do prazo: o vigia arma 1 s, o prazo longo rearma 5,5 s, e o git que passaria sem a idade
        recusa; o que cabe no que sobra libera."""
        _comum, _, _ = modulos_dos_hooks()
        merge, resto = "gh pr merge feature/x --squash", _comum.PRAZO_DO_MERGE_S - 2.0 - 4.0
        for passos, codigo in (((4.0, resto - 0.1), 0), ((4.0, resto + 0.4), 2)):
            with self.subTest(passos=passos):
                saiu, erro, relogio = self.decidir(merge, passos, idade=2.0)
                self.assertEqual(saiu, codigo, erro)
                sessao = [_comum.PRAZO_DA_SESSAO_S, 0] * 2 if codigo else []
                self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S - 2.0, _comum.PRAZO_DO_MERGE_S - 2.0, 0, *sessao])
        saiu, erro, relogio = self.decidir("gh pr create --draft --base develop --title x --body y", (1.5,), idade=2.0)
        self.assertEqual(saiu, 2, erro)
        self.assertEqual(relogio.agora, _comum.PRAZO_DA_DECISAO_S - 2.0)

    def test_alarme_atrasado_encurta_a_sessao_e_pula_o_registro(self):
        """A6 da segurança no #888 (E7.40): o alarme do prazo longo entregue 0,8 s tarde (CPU carregada) deixa 0,2 s do
        teto (prazo + 0,5 + 0,5): a sessão presa ganha só esse vigia, e o registro, sem tempo, não roda; recusa igual."""
        _comum, _, _ = modulos_dos_hooks()
        relogio = RelogioFalso(_comum.PrazoVencido, atraso=0.8)
        registros = []

        def preso(*_args, **_kwargs):
            relogio.dormir(relogio.prazo - relogio.agora)

        with mock.patch.object(_comum, "recusa_no_prazo", preso), \
                mock.patch.object(_comum.Hook, "registrar_erro", lambda *a: registros.append(a)):
            saiu, erro, _ = self.decidir("gh pr merge feature/x --squash", (4.0, _comum.PRAZO_DO_MERGE_S - 4.0), relogio)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DO_MERGE_S:g} s ")
        self.assertEqual(relogio.armados[:3], [_comum.PRAZO_DA_DECISAO_S, _comum.PRAZO_DO_MERGE_S, 0])
        self.assertEqual(len(relogio.armados), 5, relogio.armados)
        self.assertAlmostEqual(relogio.armados[3], 2 * _comum.PRAZO_DA_SESSAO_S - 0.8)
        self.assertEqual((relogio.armados[4], registros), (0, []))

    def test_alarme_que_passa_do_teto_recusa_sem_ler_a_sessao(self):
        """A6 da segurança no #888 (E7.40): o alarme entregue 1,2 s tarde já passa do teto: a sessão não é lida (nem sob
        vigia, nem sem ele), o registro não roda, e a linha crítica recusa (falha fechado)."""
        _comum, _, _ = modulos_dos_hooks()
        relogio, lidas, registros = RelogioFalso(_comum.PrazoVencido, atraso=1.2), [], []
        with mock.patch.object(_comum, "recusa_no_prazo", lambda *a: lidas.append(a) or False), \
                mock.patch.object(_comum.Hook, "registrar_erro", lambda *a: registros.append(a)):
            saiu, erro, _ = self.decidir("gh pr merge feature/x --squash", (4.0, _comum.PRAZO_DO_MERGE_S - 4.0), relogio)
        self.assertEqual(saiu, 2, erro)
        self.assertEqual((relogio.armados, lidas, registros), ([_comum.PRAZO_DA_DECISAO_S, _comum.PRAZO_DO_MERGE_S, 0], [], []))

    def test_erro_interno_sem_vigia_registra_mesmo_tarde(self):
        """E7.40: o teto do prazo só vale para o hook com vigia; o erro interno de um hook sem `regra_do_prazo`, depois de
        10 s de relógio, ainda grava a linha no erros.log (sob o vigia de 0,5 s)."""
        _comum, _, _ = modulos_dos_hooks()
        relogio, registros = RelogioFalso(_comum.PrazoVencido), []

        def lento_e_quebra(_hook):
            relogio.dormir(10.0)
            raise ValueError("interno")
        entrada = {"tool_name": "Bash", "tool_input": {"command": "ls"}, "hook_event_name": "PreToolUse", "cwd": str(self.raiz)}
        ambiente = {k: v for k, v in os.environ.items() if k != "FORGE_GUARDA_ABERTA"}
        with mock.patch.dict(os.environ, {**ambiente, "CLAUDE_PROJECT_DIR": str(self.raiz)}, clear=True), \
                mock.patch("sys.stdin", io.StringIO(json.dumps(entrada))), \
                mock.patch.object(_comum.Hook, "registrar_erro", lambda *a: registros.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as saida:
            _comum.executar("conformidade", lento_e_quebra, relogio=relogio, armar=relogio.armar, idade=0.0)
        self.assertEqual((saida.exception.code, len(registros)), (0, 1))
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_SESSAO_S, 0])

    def test_prazo_vencido_sem_prazo_do_hook_registra(self):
        """E7.40: o `PrazoVencido` num hook sem `regra_do_prazo` (o `forcar` dos fixtures HOOK-ERRO-LIBERA) conta o teto
        pelo prazo comum: depois da ferramenta, libera e grava a linha sob o vigia de 0,5 s."""
        _comum, _, _ = modulos_dos_hooks()
        relogio, registros = RelogioFalso(_comum.PrazoVencido), []

        def vence(_hook):
            raise _comum.PrazoVencido()
        entrada = {"tool_name": "Bash", "tool_input": {"command": "ls"}, "hook_event_name": "PostToolUse", "cwd": str(self.raiz)}
        ambiente = {k: v for k, v in os.environ.items() if k != "FORGE_GUARDA_ABERTA"}
        with mock.patch.dict(os.environ, {**ambiente, "CLAUDE_PROJECT_DIR": str(self.raiz)}, clear=True), \
                mock.patch("sys.stdin", io.StringIO(json.dumps(entrada))), \
                mock.patch.object(_comum.Hook, "registrar_erro", lambda *a: registros.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as saida:
            _comum.executar("conformidade", vence, relogio=relogio, armar=relogio.armar, idade=0.0)
        self.assertEqual((saida.exception.code, len(registros)), (0, 1))
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_SESSAO_S, 0, _comum.PRAZO_DA_SESSAO_S, 0])

    def test_idade_do_processo_so_no_processo_do_hook_e_zero_sem_proc(self):
        """E7.40: a idade conta só quando o `sys.argv[0]` é o script do hook; sem `/proc` ou com ele ilegível (outro
        sistema), ou sem o `CLOCK_BOOTTIME`, é 0 e o prazo conta do `inicio`, como antes."""
        _comum, _, _ = modulos_dos_hooks()
        with mock.patch.object(sys, "argv", ["/x/hooks/parecer.py"]):
            self.assertGreater(_comum.idade_do_processo("parecer"), 0.0)
            self.assertEqual(_comum.idade_do_processo("conformidade"), 0.0)
            for nome, troca in {"sem /proc": mock.patch.object(_comum.Path, "read_text", side_effect=OSError("proc")),
                                "ilegível": mock.patch.object(_comum.Path, "read_text", return_value="1 (x) R"),
                                "lixo": mock.patch.object(_comum.Path, "read_text", return_value="1 (x) " + "z " * 30),
                                "sem boottime": mock.patch.object(_comum.time, "clock_gettime", side_effect=AttributeError)}.items():
                with self.subTest(caso=nome), troca:
                    self.assertEqual(_comum.idade_do_processo("parecer"), 0.0)
        with mock.patch.object(sys, "argv", []):
            self.assertEqual(_comum.idade_do_processo("parecer"), 0.0)

    def test_fora_da_thread_principal_o_vigia_nao_arma_nem_estende(self):
        """Fora da thread principal não há SIGALRM: o vigia não arma, o prazo longo não rearma, e o hook decide sem prazo
        (aqui, libera a S1), como hoje."""
        resultado = []
        t = threading.Thread(target=lambda: resultado.append(self.decidir("gh pr merge feature/x --squash", (4.0, 3.8, 0.3))))
        t.start()
        t.join(60)
        saiu, erro, relogio = resultado[0]
        self.assertEqual((saiu, erro), (0, ""))
        self.assertEqual(relogio.armados, [])


class PesadoClassePelosArgumentos(unittest.TestCase):
    """MAQ-A1b (E2a-1, C-5): `forge-testes --completa|--vermelho` e `forge-mutante` são pesados no clone do Forge;
    leves só nas formas exatas (`forge-testes` sem as duas opções em posição nenhuma, `forge-mutante --listar` sozinho)."""

    def setUp(self):
        sys.path.insert(0, str(HOOKS))
        import _comum
        import pesado
        self.pesado = pesado
        tmp = pasta_temporaria("forge-hook-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        self.clone, self.projeto = tmp / "Forge", tmp / "proj"
        for pasta in (self.clone, self.projeto):
            (pasta / ".claude-plugin").mkdir(parents=True)
            (pasta / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}\n', encoding="utf-8")
            git("init", "-q", "-b", "develop", cwd=pasta)
        (self.projeto / ".forge").mkdir()
        (self.projeto / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        self.hook = _comum.Hook("pesado")

    def classe(self, comando, pasta=None):
        raiz = self.hook.projeto(pasta or self.clone, clone_do_forge=True)
        return self.pesado.pesado(comando, self.pesado.pesados_da_raiz(self.hook, raiz))

    def test_forge_testes_com_completa_ou_vermelho_em_qualquer_posicao_e_pesado(self):
        for comando in ("bin/forge-testes --completa", "./bin/forge-testes --vermelho",
                        "bin/forge-testes --dirigida --completa", "./bin/forge-testes --base x --vermelho 2>&1 | tail -3",
                        "cd w && FORGE_X=1 bin/forge-testes tests/a.py --completa"):
            with self.subTest(comando=comando):
                self.assertTrue(self.classe(comando))

    def test_forge_testes_com_vermelho_igual_ou_opcao_abreviada_e_pesado(self):
        # A1 do review g1 (sonda S1): o argparse de bin/forge-testes aceita `--opção=valor` e prefixos únicos.
        for comando in ("bin/forge-testes --vermelho=origin/develop", "bin/forge-testes --comp", "bin/forge-testes --verm",
                        "./bin/forge-testes --c", "bin/forge-testes tests/a.py --verm=x"):
            with self.subTest(comando=comando):
                self.assertTrue(self.classe(comando))
        self.assertFalse(self.classe("bin/forge-testes -- tests/a.py"))  # o separador `--` não abrevia opção

    def test_forge_mutante_e_pesado_salvo_listar_sozinho(self):
        for comando in ("bin/forge-mutante x.json", "bin/forge-mutante x.json --listar",
                        "bin/forge-mutante --listar x.json", "./bin/forge-mutante x.json --cobertura --base abc",
                        "bin/forge-mutante >/dev/null"):  # sem argumentos (o literal sozinho seria lido como arquivo)
            with self.subTest(comando=comando):
                self.assertTrue(self.classe(comando))

    def test_formas_leves_e_citacoes_nao_sao_pesadas(self):
        for comando in ("bin/forge-testes --listar", "./bin/forge-testes --afetados", "bin/forge-testes",
                        "bin/forge-mutante --listar", "./bin/forge-mutante --listar", "cat bin/forge-mutante",
                        "echo bin/forge-testes --completa", "grep -n x bin/forge-testes", "'' ; bin/forge-testes --listar"):
            with self.subTest(comando=comando):
                self.assertFalse(self.classe(comando))

    def test_fora_do_clone_do_forge_nada_muda(self):
        self.assertFalse(self.classe("bin/forge-mutante x.json", self.projeto))
        self.assertFalse(self.classe("bin/forge-testes --completa", self.projeto))


class CodigoDeSaida(unittest.TestCase):  # PN7-DOLAR-INTERROG (ADR 0011, emenda H1-1)
    """O `$?` é construção modelada só entre aspas duplas: `$?` × posição na palavra × aspas × lugar × `IFS` posto de
    qualquer jeito. Entre aspas duplas passa sempre; fora de aspas, o `$?` é recusado, como todo outro `$`, nos lugares
    da propriedade, que o hook lê por terem marcador crítico; sem marcador crítico o hook lê como na base."""
    TOKENS = ("$?", "${?}", "$#", "$@", "$1", "$x", "$'r'", '$"r"', "$$?", "$?$x")
    POSICOES = ("{}", "rc={}", "a{}b", "{}x")
    ASPAS = {"fora": "{}", "duplas": '"{}"', "simples": "'{}'"}
    IFS = ("", "IFS=0; ", 'export I"FS"=0; ', "declare I'FS'=0; ", "export I\\FS=0; ", "printf -v IF\\S %s 0; ",
           'read -r I""FS < f; ', ". ./ifs.sh; ", "declare $(printf I)FS=0; ")
    LUGARES = ("echo {}", "printf %s {}", "echo {}; git push origin melhoria/x", "git push origin {}",
               "{} push origin main", "echo {} | sh", "echo {} > f", "printf -v {} x", "printf {} x", "x={}",
               "echo $(git push origin {})", "git push origin {}; echo ok", "git push origin $(true) echo {}",
               "git push origin $((0)) echo {}", "git push origin @(x)echo {}", "git push origin >& echo {}",
               "git push origin 2>& echo {}", "git push origin <& echo {}", "git push origin >| echo {}")

    def test_dolar_interrogacao_por_posicao_aspas_lugar_e_ifs(self):
        _comum, _, parecer = modulos_dos_hooks()
        vistos = 0
        for token, posicao, (aspas, molde), ifs, lugar in itertools.product(
                self.TOKENS, self.POSICOES, self.ASPAS.items(), self.IFS, self.LUGARES):
            if aspas == "simples" and "'" in token:
                continue  # `$'r'` não se escreve entre aspas simples
            comando = lugar.format(molde.format(posicao.format(token)))
            passa = aspas == "simples" or token == "$?" and aspas == "duplas"
            with self.subTest(comando=comando, ifs=ifs):
                vistos += 1
                linha = f"{ifs}git commit -F - <<'EOF'\nx\nEOF\n{comando}"
                self.assertEqual(_comum.construcao_nao_modelada(linha) is None, passa, linha)
                resto = f"{ifs}git commit -F - {_comum.OPERADOR_K}\n{comando}"
                da_gramatica = not any(s in resto for s in ("\\", "<", ">", "|", "("))
                self.assertEqual(isinstance(_comum.simples_da_gramatica(resto), list), passa and da_gramatica, resto)
                self.assertFalse(parecer.heredocs_simples(f"cat <<'EOF'\nx\nEOF\n{ifs}{comando}"))
        self.assertGreaterEqual(vistos, 5000)

    def test_codigo_fora_de_aspas_recusa_em_todo_lugar(self):
        """Fora de aspas o `$?` recusa também como argumento de `echo` (DECISÃO DO DONO 2026-10-30, "A"): a fronteira do
        comando simples não é plana no bash (`$(…)`, extglob `@(x)`, `>&`), e só as aspas duplas impedem a divisão. Vale
        no domínio de `construcao_nao_modelada`, que o hook só roda com marcador crítico; sem ele lê como na base."""
        _comum, _, _ = modulos_dos_hooks()
        for antes in ("", "git push origin x; ", "git push origin $(true) ", "shopt -s extglob nullglob\ngit push @(x)",
                      "git push origin >& ", "git push origin >| ", "IFS=0; git push origin <& "):
            for depois, passa in (("echo rc=$?", False), ('echo "rc=$?"', True), ("echo rc=\"$?\"", True)):
                with self.subTest(linha=antes + depois):
                    self.assertEqual(_comum.construcao_nao_modelada(antes + depois) is None, passa)
        k3 = f"git commit -m {_comum.PALAVRA_K3}\necho "
        self.assertIsInstance(_comum.simples_da_gramatica(k3 + '"rc=$?"'), list)
        self.assertIsInstance(_comum.simples_da_gramatica("git commit -m x\necho rc=$?"), str)
        self.assertIsInstance(_comum.simples_da_gramatica('git commit -m x\necho "$$?"'), str)

    def test_ifs_com_digito_divide_o_codigo_fora_de_aspas(self):
        """O motivo de valer só entre aspas: no bash, `x$?main` vira duas palavras com `IFS=1` e uma só entre aspas."""
        saida = subprocess.run(["bash", "-c", "IFS=1; false; printf '<%s>' x$?main; false; printf '<%s>' \"x$?main\""],
                               capture_output=True, text=True, check=False).stdout
        self.assertEqual(saida, "<x><main><x1main>")


class CaminhosExtra(unittest.TestCase):
    """0.45.4: `_comum.caminhos_extra`, a leitura de `caminhos_extra` do `.forge/config.json` que os hooks somam ao PATH, com a
    conferência do `.githooks/pre-push` (as fixtures V0454-CAMINHOS-EXTRA a provam pelo hook `meta`)."""

    def setUp(self):
        self.comum = modulos_dos_hooks()[0]
        self.raiz = Path(tempfile.mkdtemp(prefix="forge-caminhos-"))
        self.addCleanup(shutil.rmtree, self.raiz, ignore_errors=True)
        (self.raiz / ".forge").mkdir()
        self.pasta = self.raiz / "ferramentas"
        self.pasta.mkdir()

    def com_config(self, texto, arquivo=None):
        (arquivo or self.raiz / ".forge" / "config.json").write_text(texto, encoding="utf-8")
        return self.comum.caminhos_extra(self.raiz)

    def test_sem_arquivo_ou_sem_chave_nada_muda(self):
        self.assertEqual(self.comum.caminhos_extra(self.raiz), ([], []))
        self.assertEqual(self.com_config("{}"), ([], []))
        self.assertEqual(self.com_config(json.dumps({"caminhos_extra": None})), ([], []))

    def test_config_em_link_nao_e_lido(self):
        alvo = self.raiz / "outro.json"
        alvo.write_text(json.dumps({"caminhos_extra": [str(self.pasta)]}), encoding="utf-8")
        (self.raiz / ".forge" / "config.json").symlink_to(alvo)
        self.assertEqual(self.comum.caminhos_extra(self.raiz), ([], []))

    def test_pasta_boa_entra_e_a_ruim_avisa(self):
        boas, avisos = self.com_config(json.dumps({"caminhos_extra": [str(self.pasta), "relativa", str(self.raiz / "nao")]}))
        self.assertEqual(boas, [str(self.pasta)])
        self.assertEqual(len(avisos), 2)

    def test_json_ilegivel_e_nao_lista_so_avisam(self):
        for texto in ("{nao e json", "[1, 2]", json.dumps({"caminhos_extra": str(self.pasta)})):
            with self.subTest(texto=texto):
                boas, avisos = self.com_config(texto)
                self.assertEqual(boas, [])
                self.assertEqual(len(avisos), 1)
                self.assertTrue(avisos[0].startswith("caminhos_extra: "))

    # E18.1 (0.45.7): só pasta do usuário, que ninguém mais grava, nem pelas pastas de cima.
    def so_ela(self, pasta):
        pasta.chmod(0o755)
        return self.com_config(json.dumps({"caminhos_extra": [str(pasta)]}))

    def test_pasta_do_usuario_sem_escrita_alheia_entra(self):
        self.assertEqual(self.so_ela(self.pasta), ([str(self.pasta)], []))

    def test_pasta_gravavel_por_grupo_ou_outros_fica_de_fora(self):
        for modo in (0o775, 0o757):
            with self.subTest(modo=oct(modo)):
                self.pasta.chmod(modo)
                boas, avisos = self.com_config(json.dumps({"caminhos_extra": [str(self.pasta)]}))
                self.assertEqual(boas, [])
                self.assertIn("precisa ser do usuário", avisos[0])

    def test_pasta_de_outro_usuario_fica_de_fora(self):
        self.pasta.chmod(0o755)
        with mock.patch.object(os, "getuid", return_value=os.stat(self.pasta).st_uid + 4242):
            boas, avisos = self.com_config(json.dumps({"caminhos_extra": [str(self.pasta)]}))
        self.assertEqual(boas, [])
        self.assertIn("precisa ser do usuário", avisos[0])

    def test_pasta_acima_gravavel_sem_sticky_fica_de_fora_e_com_sticky_entra(self):
        pai = self.raiz / "pai"
        pasta = pai / "bin"
        pasta.mkdir(parents=True)
        self.addCleanup(pai.chmod, 0o755)
        for modo, entra in ((0o777, False), (0o1777, True)):
            with self.subTest(modo=oct(modo)):
                pai.chmod(modo)
                boas, _ = self.so_ela(pasta)
                self.assertEqual(boas, [str(pasta)] if entra else [])

    def test_pasta_acima_de_outro_usuario_fica_de_fora(self):
        real = os.stat
        pai = str(self.raiz)

        def stat_falso(caminho, *args, **kwargs):
            info = real(caminho, *args, **kwargs)
            if os.fspath(caminho) != pai:
                return info
            campos = list(info[:10])
            campos[4] = os.getuid() + 4242  # st_uid: nem o usuário nem o root
            return os.stat_result(campos)

        self.pasta.chmod(0o755)
        with mock.patch.object(os, "stat", stat_falso):
            boas, avisos = self.com_config(json.dumps({"caminhos_extra": [str(self.pasta)]}))
        self.assertEqual(boas, [])
        self.assertIn("nem as pastas acima", avisos[0])


class TravouNoPerfil(BaseException):
    """O alarme de `RecusaComFifoNoPerfil.sem_travar` venceu."""


class RecusaComFifoNoPerfil(unittest.TestCase):  # A2 e S3 da segurança no #885 (v0481 E7.15), nas duas sessões
    """Com um FIFO em `.forge/perfil`, a escolha do texto da recusa não espera nem chama `git`, e o prazo vencido nela não
    troca a recusa: na sessão do Forge (não vigiada) o prazo vencido liberava push na main e `--force`."""
    COMANDOS = (("git push origin feature/x:main", "R-MAIN"), ("git push --force origin feature/x", "R-VERIFY"),
                ("git commit --no-verify -m x", "R-VERIFY"))

    def montar(self, forge, fifo=True):
        raiz = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-perfil-")))
        self.addCleanup(shutil.rmtree, raiz, True)
        git("init", "-q", "-b", "feature/x", cwd=raiz)
        if forge:
            (raiz / ".claude-plugin").mkdir()
            (raiz / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}\n', encoding="utf-8")
        (raiz / ".forge" / "run").mkdir(parents=True)
        if not forge:
            (raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        if fifo:
            os.mkfifo(raiz / ".forge" / "perfil")
        return raiz

    def recusa(self, raiz, comando, forcar=None):
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "cwd": str(raiz),
                   "agent_type": "forge:tech-lead", "hook_event_name": "PreToolUse", "session_id": "s1"}
        return rodar("conformidade", entrada, raiz, extra={"CLAUDE_PROJECT_DIR": str(raiz)}, producao=True, forcar=forcar)

    def sem_travar(self, funcao, *args):
        def venceu(*_):
            raise TravouNoPerfil()
        antes = signal.signal(signal.SIGALRM, venceu)
        signal.setitimer(signal.ITIMER_REAL, 5)
        try:
            return funcao(*args)
        except TravouNoPerfil:
            self.fail("a leitura do perfil esperou o FIFO")
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, antes)

    def test_recusa_com_a_regra_dela_e_sem_prazo_vencido(self):
        for forge in (True, False):
            raiz = self.montar(forge)
            for comando, regra in self.COMANDOS:
                with self.subTest(sessao="forge" if forge else "projeto", comando=comando):
                    r = self.recusa(raiz, comando)
                    self.assertEqual(r.returncode, 2, r.stderr[:200])
                    self.assertTrue(r.stderr.startswith(f"{regra}: "), r.stderr[:200])
                    self.assertNotIn("não decidiu", r.stderr)

    def test_prazo_vencido_na_escolha_do_texto_recusa_com_o_texto_tecnico(self):
        raiz = self.montar(True, fifo=False)
        r = self.recusa(raiz, "git push --force origin feature/x", {"onde": "perfil_iniciante", "como": "prazo"})
        self.assertEqual(r.returncode, 2, r.stderr[:200])
        self.assertTrue(r.stderr.startswith("R-VERIFY: "), r.stderr[:200])

    def test_perfil_iniciante_recebe_o_texto_simples(self):
        _, conformidade, _ = modulos_dos_hooks()
        raiz = self.montar(True, fifo=False)
        (raiz / ".forge" / "perfil").write_text("iniciante\n", encoding="utf-8")
        r = self.recusa(raiz, "git push --force origin feature/x")
        # v049 E1.546 (trecho do dono 5d5af2b9): o texto simples inteiro, seguido da cauda que cita o comando
        self.assertEqual((r.returncode, r.stderr.strip()),
                         (2, f"R-VERIFY: {conformidade.SIMPLES['forca']} (em `git push --force origin feature/x`)"))

    def test_fifo_no_perfil_nao_espera_e_vale_experiente(self):
        _, conformidade, _ = modulos_dos_hooks()
        raiz = self.montar(True)
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("git no texto da recusa")):
            self.assertFalse(self.sem_travar(conformidade.perfil_iniciante, raiz))
        (raiz / ".forge" / "perfil").unlink()
        (raiz / ".forge" / "perfil").write_text("Iniciante\n", encoding="utf-8")
        self.assertTrue(conformidade.perfil_iniciante(raiz))

    def worktree(self):
        """Cópia principal com perfil `iniciante` e uma worktree dela sem perfil próprio."""
        principal = self.montar(True, fifo=False)
        (principal / ".forge" / "perfil").write_text("iniciante\n", encoding="utf-8")
        git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x", cwd=principal)
        copia = principal.parent / f"{principal.name}-wt"
        self.addCleanup(shutil.rmtree, copia, True)
        git("worktree", "add", "-q", "--detach", str(copia), cwd=principal)
        (copia / ".forge").mkdir()
        return principal, copia

    def test_worktree_com_fifo_le_o_perfil_da_copia_principal(self):
        _, conformidade, _ = modulos_dos_hooks()
        _, copia = self.worktree()
        os.mkfifo(copia / ".forge" / "perfil")
        self.assertTrue(self.sem_travar(conformidade.perfil_iniciante, copia))

    def test_fifo_no_ponto_git_da_worktree_nao_espera(self):  # A1 da segurança no #886
        _, conformidade, _ = modulos_dos_hooks()
        _, copia = self.worktree()
        (copia / ".git").unlink()
        os.mkfifo(copia / ".git")
        self.assertIsNone(self.sem_travar(conformidade.diretorio_comum, copia))
        self.assertFalse(self.sem_travar(conformidade.perfil_iniciante, copia))

    def test_fifo_com_conteudo_no_gitdir_nao_vale(self):  # A1 da segurança no #886: só arquivo regular
        _, conformidade, _ = modulos_dos_hooks()
        principal, copia = self.worktree()
        volta = principal / ".git" / "worktrees" / copia.name / "gitdir"
        conteudo = volta.read_bytes()
        self.assertTrue(conformidade.perfil_iniciante(copia))
        volta.unlink()
        os.mkfifo(volta)
        escrita = os.open(volta, os.O_RDWR | os.O_NONBLOCK)  # o FIFO já traz o conteúdo certo na leitura
        self.addCleanup(os.close, escrita)
        os.write(escrita, conteudo)
        self.assertIsNone(self.sem_travar(conformidade.diretorio_comum, copia))
        self.assertFalse(self.sem_travar(conformidade.perfil_iniciante, copia))


class PoolDosFixtures(unittest.TestCase):
    """O pool de threads dos fixtures e do corpus: uma fonte só (N-CI, C-1), por subprocesso (espera, não CPU)."""

    def test_pool_por_nucleos_e_limites(self):  # AB-8
        for nucleos, esperado in ((1, 2), (2, 2), (4, 4), (16, 4), (None, 2), (0, 2), (-3, 2), ("x", 2)):
            with self.subTest(nucleos=nucleos):
                self.assertEqual(trabalhadores_do_pool(nucleos), esperado)

    def test_pool_le_a_afinidade_e_ignora_o_forge_nproc(self):  # AB-8
        with mock.patch.dict(os.environ, {"FORGE_NPROC": "64"}):
            with mock.patch.object(os, "sched_getaffinity", create=True, return_value={0, 1}), \
                    mock.patch.object(os, "cpu_count", return_value=16):
                self.assertEqual(trabalhadores_do_pool(nucleos_do_processo()), 2)
            with mock.patch.object(os, "sched_getaffinity", create=True, return_value={0, 1, 2, 3, 4, 5}):
                self.assertEqual(trabalhadores_do_pool(nucleos_do_processo()), 4)
            with mock.patch.object(os, "sched_getaffinity", create=True, side_effect=OSError), \
                    mock.patch.object(os, "cpu_count", return_value=8):
                self.assertEqual(trabalhadores_do_pool(nucleos_do_processo()), 2)  # sem leitura, o piso

    def test_pool_uma_fonte_so(self):  # C-1: nenhum módulo de teste refaz a conta `cpu_count // 2` do pool
        copias = []
        for arquivo in sorted(Path(__file__).resolve().parent.glob("*.py")):
            for n, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
                if re.search(r"cpu_count\(\) or 2\) // 2", linha):
                    copias.append(f"{arquivo.name}:{n}")
        self.assertEqual([c.split(":")[0] for c in copias], ["apoio_volta_unica.py"], copias)  # só o limite de CPU (C-3)


class TravaPesadaEmSegundoPlano(unittest.TestCase):
    """MAQ-C1, E5a-1: `comando_vivo` acha o processo real pelo `/proc` e só devolve bool (E5/C-1, C-4 a C-6)."""

    def setUp(self):
        sys.path.insert(0, str(HOOKS))
        import pesado
        self.pesado = pesado
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-pesado-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def lancar(self, argv, marca, **kw):
        """Processo real, de ambiente limpo, esperado até o `cmdline` começar por `marca` (o exec já aconteceu)."""
        exigir(self, "proc")
        processo = subprocess.Popen(argv, env=ambiente_limpo(), stdout=subprocess.DEVNULL, **kw)
        self.addCleanup(processo.wait)
        self.addCleanup(processo.kill)
        for _ in range(500):
            if Path(f"/proc/{processo.pid}/cmdline").read_bytes().startswith(marca):
                return processo
            time.sleep(0.01)
        self.fail(f"o processo não chegou a {marca!r}")

    def test_c1_sentinela_do_cmdline_nao_sai_e_volta_so_bool(self):
        self.lancar(["bash", "-c", 'exec -a "sleep 37 SEGREDO123" sleep 30'], b"sleep 37 SEGREDO123\0")
        saida, erro = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
            vivo = self.pesado.comando_vivo(["sleep 37 segredo123"])
        self.assertIs(vivo, True)
        self.assertEqual((saida.getvalue(), erro.getvalue()), ("", ""))

    def test_c4_script_do_shebang_casa_pelo_argv1_e_morto_nao_casa(self):
        nome = f"./scripts/suite-c4-{os.getpid()}.py"  # único por rodada: outra rodada viva não casa
        (self.tmp / "scripts").mkdir()
        script = self.tmp / nome
        script.write_text("#!/usr/bin/env python3\nimport time\ntime.sleep(30)\n", encoding="utf-8")
        script.chmod(0o755)
        processo = self.lancar([nome], b"python3\0" + nome.encode(), cwd=self.tmp)
        self.assertIs(self.pesado.comando_vivo([nome]), True)
        processo.kill()
        processo.wait()
        self.assertIs(self.pesado.comando_vivo([nome]), False)

    def test_c4_argv0_absoluto_casa_pelo_nome_sem_pasta(self):
        sleep = shutil.which("sleep")
        self.lancar([sleep, "37.4142"], sleep.encode() + b"\x0037.4142")
        self.assertIs(self.pesado.comando_vivo(["SLEEP  37.4142"]), True)
        self.assertIs(self.pesado.comando_vivo(["sleep 37.41"]), False)  # o padrão casa por palavra inteira

    def test_c5_erros_do_proc_abrem_na_duvida(self):
        with mock.patch.object(self.pesado.os, "listdir", side_effect=FileNotFoundError("/proc")):
            self.assertIs(self.pesado.comando_vivo(["sleep 37"]), False)  # sem /proc
        with mock.patch.object(self.pesado.os, "listdir", return_value=["999999999"]):
            self.assertIs(self.pesado.comando_vivo(["sleep 37"]), False)  # processo que sumiu é pulado
        proprio = Path("/proc/self/cmdline").read_bytes()[:4096].replace(b"\0", b" ").decode("utf-8", "replace")
        with mock.patch.object(self.pesado.os, "listdir", return_value=["self"]):
            self.assertIs(self.pesado.comando_vivo([proprio]), False)  # só pastas numéricas

    def test_c5_cmdline_fora_de_utf8_nao_quebra(self):
        self.lancar([b"bash", b"-c", b'exec -a "$0" sleep 30', b"\xff\xfe-maq-c1"], b"\xff\xfe-maq-c1\0")
        self.assertIs(self.pesado.comando_vivo(["��-maq-c1"]), True)

    def test_c6_padrao_vazio_e_ignorado_sem_ler_o_proc(self):
        with mock.patch.object(self.pesado.os, "listdir", side_effect=AssertionError("leu o /proc")):
            self.assertIs(self.pesado.comando_vivo(["", "   "]), False)


# VV-3 E1a-1: a função chamada num processo limpo (-I), sem stdin e com o ambiente hostil (C-2, C-3); o caminho vai
# absoluto (a pasta corrente do fixture e o `~` do HOME dele), sem resolver `..` nem link: isso é da função.
CHAMADA_DA_ESCRITA = ("import json, sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); sys.stdin = None; "
                      "import conformidade as c; a = sys.argv[2:]; alvo = Path(a[4]) / Path(a[1]).expanduser(); "
                      "print(json.dumps(c.escrita_barrada(a[0] or None, str(alvo), a[2], a[3])))")

CHAMADA_DO_TEXTO = ("import json, sys; sys.path.insert(0, sys.argv[1]); sys.stdin = None; import conformidade as c; "
                    "print(json.dumps(c.escrita_barrada(*json.loads(sys.argv[2]))))")


class EscritaPublica(unittest.TestCase):
    """VV-3 E1a-1: `conformidade.escrita_barrada` dá a resposta do hook para escrita (C-7), sem efeito colateral (C-2),
    sem ler o ambiente (C-3), e nenhum hook nem script a usa para liberar (C-1)."""

    def funcao(self, hooks, agent_type, caminho, raiz, ramo, cwd, env=None, codigo=0, troca=""):
        hostil = {"CLAUDE_PROJECT_DIR": str(RAIZ), "FORGE_GUARDA_ABERTA": "1"}  # a raiz da sessão é um clone do Forge
        chamada = trocar(CHAMADA_DA_ESCRITA, "import conformidade as c; ", "import conformidade as c; " + troca)
        r = subprocess.run([sys.executable, "-I", "-c", chamada, str(hooks), agent_type or "", caminho,
                            str(raiz), ramo, str(cwd)], cwd=cwd, env={**ambiente_limpo(), **(env or {}), **hostil},
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, codigo, r.stderr)
        return json.loads(r.stdout) if codigo == 0 else r.stderr

    @staticmethod
    def de_escrita(d):
        """Fixture de escrita decidida só pelo caminho: fora os que dependem da sessão (`CLAUDE_PROJECT_DIR`), da config
        ou do perfil do projeto (a função vê o perfil experiente, C-3) ou de projeto sem o Forge; nem os que o M1 (0.43.2) barra
        pelo conteúdo (a linha `brief selado` ou `entrega conferida` escrita à mão), que o brief não conhece de antemão, nem
        os da `DECISÃO DO DONO` nova (v049 E1.2657), que se lê também no arquivo de hoje do fixture."""
        e = d["entrada"]
        conteudo = json.dumps(e.get("tool_input", {}), ensure_ascii=False)
        return ("brief selado" not in conteudo and "entrega conferida" not in conteudo
                and "DECISÃO DO DONO" not in json.dumps(d, ensure_ascii=False)
                and e.get("tool_name") in {"Write", "Edit", "MultiEdit", "NotebookEdit"}
                and e.get("hook_event_name") == "PreToolUse" and d.get("forge", True) and "config" not in d
                and "config_bruta" not in d and "CLAUDE_PROJECT_DIR" not in d.get("env", {})
                and ".forge/perfil" not in d.get("arquivos", {}))

    def par(self, f):
        """(código do hook de verdade, resposta da função) para o mesmo fixture, a mesma raiz e o mesmo ramo."""
        tmp = Path(tempfile.mkdtemp(prefix="forge-escrita-"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        raiz, entrada = f.montar(tmp, os.getpid())
        env = {k: v.replace("{tmp}", str(tmp)) for k, v in f.dados.get("env", {}).items()}
        hook = rodar("conformidade", entrada, raiz, extra=env)
        ramo = git("branch", "--show-current", cwd=raiz).stdout.strip()
        e = entrada["tool_input"]
        alvo = e.get("file_path") or e.get("notebook_path")
        return hook.returncode, self.funcao(HOOKS, entrada.get("agent_type"), alvo, raiz, ramo, entrada["cwd"], env)

    def test_paridade_com_o_hook_em_cada_fixture_de_escrita(self):  # C-7: enumeração, fixture nova entra sozinha
        casos = minimo([Fixture(p) for p in sorted((FIXTURES / "conformidade").glob("*.json"))
                        if self.de_escrita(json.loads(p.read_text(encoding="utf-8")))], 90, "fixtures de escrita")
        with servidor_de_fork({"conformidade"}), \
                concurrent.futures.ThreadPoolExecutor(trabalhadores_do_pool(nucleos_do_processo())) as pool:
            respostas = list(pool.map(self.par, casos))
        for f, (codigo, resposta) in zip(casos, respostas):
            with self.subTest(fixture=f.caminho.stem):
                self.assertEqual(codigo == 2, resposta is not None, resposta)

    def test_sem_efeito_colateral_e_raiz_obrigatoria(self):  # C-2 e C-3
        with tempfile.TemporaryDirectory() as t:
            raiz = Path(os.path.realpath(t))
            git("init", "-q", "-b", "develop", cwd=raiz)
            (raiz / ".forge").mkdir()
            self.assertIsNotNone(self.funcao(HOOKS, "forge:tech-lead", ".forge/versao", raiz, "develop", raiz))
            self.assertEqual(list((raiz / ".forge").iterdir()), [], "nada gravado em .forge/")
            self.assertIn("raiz vazia", str(self.funcao(HOOKS, "forge:tech-lead", "a.md", "", "develop", raiz)))

    def test_excecao_interna_recusa_sem_levantar(self):  # C-4: exceção dentro da função reprova, não libera
        with tempfile.TemporaryDirectory() as t:
            for troca in ("c.e_clone_do_forge = lambda r: 1 / 0; ", "c.Guarda.caminho_barrado = lambda s, p: 1 / 0; "):
                with self.subTest(troca=troca):
                    resposta = self.funcao(HOOKS, "forge:tech-lead", "a.md", t, "develop", t, troca=troca)
                    self.assertIn("erro interno (ZeroDivisionError)", str(resposta))
                    self.assertEqual(resposta[3:], ["não conferida"])  # E1a-2: a E1b a distingue de barrada

    def test_politica_ilegivel_recusa_sem_sair_do_processo(self):  # C-2: sem o `bloquear` de `politica()`
        with tempfile.TemporaryDirectory() as t:
            hooks = Path(t) / "hooks"
            shutil.copytree(HOOKS, hooks, ignore=shutil.ignore_patterns("__pycache__"))
            (hooks / "conformidade.json").write_text("{", encoding="utf-8")
            resposta = self.funcao(hooks, "forge-dev:aq", "docs/propostas/a.md", t, "develop", t)
            self.assertIn("política de conformidade inválida", resposta[1])
            self.assertEqual(resposta[3:], ["não conferida"])  # caso 7 do modelo

    def test_nenhum_hook_nem_script_usa_a_funcao(self):  # C-1: só a definição (e, depois, a chamada no forge-check)
        achados = git("grep", "-n", "escrita_barrada", "--", "hooks", "bin", "scripts", ".githooks", cwd=RAIZ).stdout
        fora = [linha for linha in achados.splitlines() if not linha.startswith("bin/forge-check:")
                and not linha.startswith("bin/forge_patch.py:")  # docs/security/v048-forge-patch-preparar.md A4: portão positivo
                and not re.match(r"hooks/conformidade\.py:\d+:def escrita_barrada\(", linha)]
        self.assertEqual(fora, [], "chamada nova de escrita_barrada: volte ao modelo de ameaças (VV-3, C-1)")

    def texto(self, raiz, caminho, home):
        """E1a-2: a resposta para o `caminho` cru, como no brief (JSON no argv leva o NUL), com a pasta corrente fora da
        raiz e o ambiente hostil (C-3, C-5)."""
        with tempfile.TemporaryDirectory() as fora:
            env = {**ambiente_limpo(), "HOME": str(home), "CLAUDE_PROJECT_DIR": str(RAIZ), "FORGE_GUARDA_ABERTA": "1"}
            r = subprocess.run([sys.executable, "-I", "-c", CHAMADA_DO_TEXTO, str(HOOKS), json.dumps(
                ["forge-dev:aq", caminho, str(raiz), "develop"])], cwd=fora, env=env, capture_output=True, text=True,
                timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def respostas(self, *caminhos):
        """{caminho: resposta} para o papel `aq`, com raiz e home em pastas separadas; `docs/propostas/link.md` aponta
        para `../briefs/x.md`."""
        with tempfile.TemporaryDirectory() as t, tempfile.TemporaryDirectory() as h:
            raiz = Path(os.path.realpath(t))
            (raiz / "docs" / "propostas").mkdir(parents=True)
            (raiz / "docs" / "propostas" / "link.md").symlink_to("../briefs/x.md")
            return {c: self.texto(raiz, c.replace("{raiz}", str(raiz)), Path(os.path.realpath(h))) for c in caminhos}

    def test_relativo_vale_na_raiz_com_ponto_ponto_e_link_resolvidos(self):  # C-5, casos 2 e 3 do modelo
        r = self.respostas("docs/propostas/x.md", "docs/propostas/../briefs/x.md", "docs/propostas/link.md",
                           "{raiz}/docs/briefs/x.md")
        self.assertIsNone(r.pop("docs/propostas/x.md"))  # legítimo 1: a raiz decide, não a pasta corrente
        for caminho, resposta in r.items():
            with self.subTest(caminho=caminho):
                self.assertIn(": docs/briefs/ (papel: aq)", (resposta or [None, ""])[1])

    def test_so_o_til_do_comeco_expande_e_variavel_nunca(self):  # C-5, T-3
        r = self.respostas("~/.forge-contrib/docs/propostas/x.md", "~/.forge-contrib/docs/briefs/x.md",
                           "$HOME/.forge-contrib/docs/propostas/x.md", "docs/propostas/~/x.md")
        self.assertEqual([r[c] is None for c in r], [True, False, False, True], r)
        self.assertIn(": ~/.forge-contrib/docs/briefs/ (papel: aq)", r["~/.forge-contrib/docs/briefs/x.md"][1])

    def test_caractere_invisivel_recusa_sem_traceback(self):  # C-5, caso 6 do modelo
        for caminho, resposta in self.respostas(*(f"docs/propostas/x{c}.md" for c in "\u202e\x00\u200b\n")).items():
            with self.subTest(caminho=repr(caminho)):
                self.assertEqual((resposta or [None, ""])[1], "caractere invisível no caminho")

    def test_caminho_acima_de_4096_bytes_nao_verificavel(self):  # C-8: bytes, não caracteres (o ç vale 2)
        no_teto, acima = "docs/propostas/" + "ç/" * 1360 + "a", "docs/propostas/" + "ç/" * 1360 + "ç"
        r = self.respostas(no_teto, acima)
        self.assertEqual((len(no_teto.encode()), len(acima), r[acima][1:]),
                         (4096, 2736, ["caminho acima de 4096 bytes", "encurte o caminho", "não verificável"]))
        self.assertNotIn("não verificável", r[no_teto] or [])


# Fica no fim por causa do ciclo: o apoio importa deste módulo e define as duas funções antes de importá-lo, para que o
# import valha nas duas ordens (o forge-mutante só muta arquivo que não é de teste, por isso a fórmula mora no apoio).
from apoio_volta_unica import fator_de_carga, menor_custo, nucleos_do_processo  # noqa: E402


class HookDir36(unittest.TestCase):
    """E3.39 (v0474, diretriz 36, R-CONTRIB): projeto nunca mexe no Forge, só sugere. Só as fixtures `dir36-*` (branch,
    commit, worktree e PR no Forge vindos de sessão de projeto; o próprio projeto e a sessão do Forge seguem livres) e as
    `contrib-*`, pela mesma máquina do `Hooks`, para os mutantes de `tests/mutantes/v0475-dir36*.json` rodarem rápido."""
    executar_em_lote = Hooks.executar_em_lote
    executar_fixture = Hooks.executar_fixture
    _pasta_temporaria = Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(Hooks.depende_de_pid_ou_trava)

    def rodar_prefixo(self, prefixo, piso):
        fixtures = minimo([Fixture(p) for p in sorted((FIXTURES / "conformidade").glob(f"{prefixo}-*.json"))], piso,
                          f"{prefixo}-*")
        self.assertEqual({f.dados["esperado"]["codigo"] for f in fixtures}, {0, 2}, "o corpus tem os dois lados")
        casos = [(f"conformidade/{f.caminho.stem}", f) for f in fixtures]
        self.assertEqual(self.executar_em_lote(casos), len(fixtures), "toda fixture é verificada")

    def test_fixtures_dir36(self):
        self.rodar_prefixo("dir36", 18)

    def test_fixtures_contrib(self):
        self.rodar_prefixo("contrib", 140)


class HookSessaoDoForge(unittest.TestCase):
    """CONFORMIDADE-DESLIGADA-NA-SESSAO-DO-FORGE (v0478 E51.1): na sessão do Forge (raiz sem `.forge/versao`), as travas
    do `conformidade` valem para todo papel em `wt/*` e no clone, e o `vigia` grava `violacoes.jsonl`. Só as fixtures
    `e51-*`, pela máquina do `Hooks`, para os mutantes de `tests/mutantes/v0479-conformidade-sessao-forge.json`."""
    executar_em_lote = Hooks.executar_em_lote
    executar_fixture = Hooks.executar_fixture
    _pasta_temporaria = Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(Hooks.depende_de_pid_ou_trava)

    def rodar(self, hook, piso, codigos):
        fixtures = minimo([Fixture(p) for p in sorted((FIXTURES / hook).glob("e51-*.json"))], piso, f"{hook}/e51-*")
        self.assertEqual({f.dados["esperado"]["codigo"] for f in fixtures}, codigos)
        self.assertEqual(self.executar_em_lote([(f"{hook}/{f.caminho.stem}", f) for f in fixtures]), len(fixtures),
                         "toda fixture é verificada")

    def test_travas_do_conformidade(self):
        self.rodar("conformidade", 55, {0, 2})

    def test_vigia_registra(self):
        self.rodar("vigia", 2, {0})


class PrazoVencidoNaSessaoDoForge(unittest.TestCase):  # v0481 E7.23: segurança no #885 (A2) e no #886 (fora do delta)
    """Na sessão do Forge, o prazo vencido recusa toda linha (v049 E1.4311). A origem: FIFO no `commondir` ou no `gitdir` de uma
    worktree prendia o `git` do hook e a leitura do disco, e push na main, `--force` e `--no-verify` passavam pelo corte de
    10 s. O FIFO ou o nó no `.git` é trava nas duas sessões (fixtures `fifo-*`)."""
    executar_em_lote = Hooks.executar_em_lote
    executar_fixture = Hooks.executar_fixture
    _pasta_temporaria = Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(Hooks.depende_de_pid_ou_trava)
    rodar_prefixo = HookDir36.rodar_prefixo
    COMANDOS = ("git push origin feature/x:main", "git push --force origin feature/x", "git commit --no-verify -m x")

    def test_fixtures_fifo(self):
        self.rodar_prefixo("fifo", 7)

    def pasta(self, forge):
        raiz = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-prazo-")))
        self.addCleanup(shutil.rmtree, raiz, True)
        nome, texto = (".claude-plugin/plugin.json", '{"name": "forge"}\n') if forge else (".forge/versao", "0.5.0\n")
        (raiz / nome).parent.mkdir(parents=True)
        (raiz / nome).write_text(texto, encoding="utf-8")
        return raiz

    def worktree(self, forge, marca):
        """Cópia principal (Forge ou projeto) e uma worktree dela, com FIFO no lugar da `marca` da worktree."""
        principal = self.pasta(forge)
        git("init", "-q", "-b", "feature/x", cwd=principal)
        git("add", "-A", cwd=principal)
        git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x", cwd=principal)
        copia = principal.parent / f"{principal.name}-wt"
        self.addCleanup(shutil.rmtree, copia, True)
        git("worktree", "add", "-q", "--detach", str(copia), cwd=principal)
        fifo = principal / ".git" / "worktrees" / copia.name / marca
        fifo.unlink()
        os.mkfifo(fifo)
        return principal, copia

    @staticmethod
    def chamar(raiz, pasta, comando):
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "cwd": str(pasta),
                   "agent_type": "forge:tech-lead", "hook_event_name": "PreToolUse", "session_id": "s1"}
        return rodar("conformidade", entrada, pasta, extra={"CLAUDE_PROJECT_DIR": str(raiz)}, como_o_claude_code=True)

    def test_fifo_no_commondir_e_no_gitdir_recusa_nas_duas_sessoes(self):
        casos = []
        for forge, marca in itertools.product((True, False), ("commondir", "gitdir")):
            principal, copia = self.worktree(forge, marca)
            casos += [(forge, marca, copia, copia, c) for c in self.COMANDOS]
            casos.append((forge, marca, principal, copia, self.COMANDOS[1]))  # raiz na principal (S2 do #886)
        with concurrent.futures.ThreadPoolExecutor(trabalhadores_do_pool(nucleos_do_processo())) as pool:
            resultados = list(pool.map(lambda c: self.chamar(*c[2:]), casos))
        for (forge, marca, raiz, _, comando), r in zip(casos, resultados):
            with self.subTest(sessao="forge" if forge else "projeto", marca=marca, raiz=raiz.name, comando=comando):
                self.assertEqual(r.returncode, 2, r.stderr[:200])
                self.assertRegex(r.stderr, r"^R-[A-Z]+: ")

    def test_partida_lenta_recusa_o_merge_antes_do_corte(self):
        """A6 da segurança e A1 do review no #888 (E7.40), na parede real: o `parecer.py` de produção (`-s -E`, como no
        hooks.json), na sessão do Forge, com `gh pr merge` e o `git` lento, parte 2 s atrasado (o `sleep` antes do `exec`,
        a mesma idade do processo que a CPU carregada dá à partida e aos imports) e ainda recusa antes do corte de 10 s
        contado do fork. Contando o prazo de depois dos imports, o corte o mataria e liberaria (2 + 7,5 + 0,5 s do
        registro = 10 s, mais a partida do Python; a carga só soma). E900.684, as folgas: o atraso fica 1 s abaixo do prazo
        inicial de 3 s (com 3 s, o alarme nascia vencido e disputava com a extensão para 7,5 s); cada `git` dorme 3 s, 2 s
        abaixo do `GIT_TIMEOUT_S` (o `git` preso num FIFO morria aos 5 s, 2 + 5 s, junto do prazo de 7,5 s)."""
        raiz = self.pasta(True)
        git("init", "-q", "-b", "feature/x", cwd=raiz)
        lento = raiz / "lento" / "git"
        lento.parent.mkdir()
        lento.write_text(f'#!/bin/sh\nsleep 3 </dev/null >/dev/null 2>&1\nexec {shlex.quote(shutil.which("git"))} "$@"\n',
                         encoding="utf-8")
        lento.chmod(0o755)
        entrada = {"tool_name": "Bash", "tool_input": {"command": "gh pr merge melhoria/x --squash"}, "cwd": str(raiz),
                   "agent_type": "forge:tech-lead", "hook_event_name": "PreToolUse", "session_id": "s1"}
        env = {**ambiente_limpo(), "CLAUDE_PROJECT_DIR": str(raiz), "HOME": str(raiz)}
        env["PATH"] = f"{lento.parent}{os.pathsep}{env['PATH']}"
        env.pop("FORGE_GUARDA_ABERTA", None)
        comando = ["sh", "-c", 'sleep 2; exec "$0" -s -E "$1"', sys.executable, str(HOOKS / "parecer.py")]
        try:
            r = subprocess.run(comando, input=json.dumps(entrada), cwd=raiz, env=env, capture_output=True, text=True,
                               timeout=PRAZO_DO_CLAUDE_CODE_S)
        except subprocess.TimeoutExpired:
            self.fail(f"o corte de {PRAZO_DO_CLAUDE_CODE_S} s matou o hook, e o Claude Code liberaria o merge")
        self.assertEqual(r.returncode, 2, r.stderr[:300])
        self.assertRegex(r.stderr, r"^R-REVIEW: o hook não decidiu em 7\.5 s ")

    def vencer(self, hook, critico=re.compile("x")):
        _comum, _, _ = modulos_dos_hooks()
        with contextlib.redirect_stderr(io.StringIO()) as erro:
            try:
                _comum.prazo_vencido(hook, critico, "", False, "R-CONFORMIDADE")
            except SystemExit as saida:
                return saida.code, erro.getvalue()
        return None, ""

    def hook(self, raiz, marcado):
        _comum, _, _ = modulos_dos_hooks()
        hook = _comum.Hook("conformidade")
        hook.raiz, hook.marcado, hook.entrada, hook.prazo_s = raiz, marcado, {"hook_event_name": "PreToolUse"}, 3.0
        return hook

    def test_sessao_do_forge_recusa_so_a_linha_marcada(self):
        _comum, _, _ = modulos_dos_hooks()
        forge, outra = self.pasta(True), self.pasta(False)
        (outra / ".forge" / "versao").unlink()  # nem projeto nem Forge
        with mock.patch.object(_comum, "sessao_vigiada", return_value=False):
            with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(forge)}):
                for marcado, esperado in ((True, 2), (None, 2), (False, 2)):  # v049 E1.4311: a sem marcador também
                    with self.subTest(marcado=marcado):
                        codigo, texto = self.vencer(self.hook(forge, marcado))
                        self.assertEqual(codigo, esperado)
                        self.assertTrue(texto.startswith("R-CONFORMIDADE: ") or esperado is None, texto)
                self.assertIsNone(self.vencer(self.hook(forge, True), None)[0], "sem marcador, a sessão decide")
                hook = self.hook(forge, True)
                hook.entrada = {"hook_event_name": "PostToolUse"}
                self.assertIsNone(self.vencer(hook)[0], "depois da ferramenta, libera")
            with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(outra)}):
                self.assertIsNone(self.vencer(self.hook(outra, True))[0], "fora do Forge, a sessão decide")

    def test_sessao_que_nao_se_decide_recusa(self):
        _comum, _, _ = modulos_dos_hooks()
        raiz = self.pasta(False)
        for efeito in (_comum.PrazoVencido(), OSError("disco")):
            with self.subTest(efeito=type(efeito).__name__), \
                    mock.patch.object(_comum, "sessao_vigiada", side_effect=efeito):
                self.assertEqual(self.vencer(self.hook(raiz, False))[0], 2)

    def test_registro_que_nao_termina_nao_muda_a_decisao(self):
        """A1 da segurança no #888 (E7.27): a sessão se decide antes do registro, e o registro no erros.log que passa do seu
        vigia (o `git` do `Hook.run` sob carga) ou falha não muda a decisão: na sessão do Forge, a linha sem o marcador
        e a marcada recusam (v049 E1.4311). O sono de 5 s só acaba pelo vigia real de 0,5 s."""
        _comum, _, _ = modulos_dos_hooks()
        forge = self.pasta(True)
        efeitos = {"lento": lambda *_: time.sleep(5), "falha": OSError("disco")}
        with mock.patch.object(_comum, "sessao_vigiada", return_value=False), \
                mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(forge)}):
            for (nome, efeito), (marcado, esperado) in itertools.product(efeitos.items(), ((False, 2), (True, 2))):
                with self.subTest(registro=nome, marcado=marcado), \
                        mock.patch.object(_comum.Hook, "registrar_erro", side_effect=efeito) as registro:
                    inicio = time.monotonic()
                    self.assertEqual(self.vencer(self.hook(forge, marcado))[0], esperado)
                    self.assertLess(time.monotonic() - inicio, 4)
                    registro.assert_called_once()

    PRAZO_FORCADO = {"onde": "identificar_sessao", "como": "prazo"}  # a 1.a etapa do hook, antes de toda saída dele
    LINHAS_COMUNS = (
        "ls", "ls -la docs", "ls docs/*.md", "pwd", "cat notas.txt", "head -20 notas.txt", "tail -5 notas.txt", "wc -l notas.txt",
        "grep -rn forge docs", "grep -c x notas.txt | sort", "find . -name '*.md'", "git status --short", "git log --oneline -5",
        "git diff --stat", "git show HEAD:notas.txt", "git branch --list", "echo ok", "for f in a b; do echo $f; done",
        "python3 -m unittest tests.test_forge", "test -f notas.txt && echo sim", "sed -n 1,20p notas.txt", "date +%H:%M")

    def sessao(self, forge=True):
        """Raiz de sessão com git: a do Forge ou uma pasta que não é Forge nem projeto."""
        raiz = self.pasta(forge)
        if not forge:
            (raiz / ".forge" / "versao").unlink()
        git("init", "-q", "-b", "feature/x", cwd=raiz)
        return raiz

    @staticmethod
    def rodar_na_sessao(raiz, entrada, casa=None, **opcoes):
        base = {"tool_name": "Bash", "tool_input": {"command": "ls docs"}, "cwd": str(raiz),
                "agent_type": "forge:tech-lead", "hook_event_name": "PreToolUse", "session_id": "s1"}
        return rodar("conformidade", {**base, **entrada}, raiz,
                     extra={"CLAUDE_PROJECT_DIR": str(raiz), "HOME": str(casa or raiz.parent)}, **opcoes)

    def test_forge_recusa_em_todo_papel_ferramenta_e_pasta(self):
        """v049 E1.4311 (C2.1 a C2.4): na sessão do Forge, o prazo vencido recusa a leitura simples, com qualquer papel, no Bash
        e nas ferramentas de arquivo, com a pasta corrente na raiz, em `wt/`, no controle e fora de tudo, e registra."""
        raiz, casa = self.sessao(), self.pasta(True)
        pastas = [casa / ".forge-contrib" / "wt" / "x-tech-lead", casa / ".forge-contrib" / "docs", casa / "fora"]
        for pasta in pastas:
            pasta.mkdir(parents=True)
        fora = str(casa / "fora" / "x.txt")
        casos = [{}, {"agent_type": None}, {"agent_type": "forge:leitura"}, {"agent_type": "forge:aq"},
                 {"tool_name": "Write", "tool_input": {"file_path": fora, "content": "x"}},
                 {"tool_name": "Edit", "tool_input": {"file_path": fora, "old_string": "x", "new_string": "y"}},
                 *({"cwd": str(p)} for p in pastas)]
        log = raiz / ".forge" / "run" / "erros.log"
        for i, caso in enumerate(casos, 1):
            with self.subTest(caso=caso):
                r = self.rodar_na_sessao(raiz, caso, casa, forcar=self.PRAZO_FORCADO)
                self.assertEqual(r.returncode, 2, r.stderr[:300])
                self.assertRegex(r.stderr, r"^R-CONFORMIDADE: o hook não decidiu em .*Corrigir: divida a chamada")
                self.assertEqual(log.read_text(encoding="utf-8").count("da decisão vencido"), i)

    def test_depois_da_ferramenta_e_fora_do_forge_o_prazo_libera(self):
        """v049 E1.4311 (C2.7 e C2.8): o PostToolUse nunca recusa, e a sessão fora do Forge e de projeto segue como antes."""
        for forge, evento in ((True, "PostToolUse"), (False, "PreToolUse"), (False, "PostToolUse")):
            with self.subTest(forge=forge, evento=evento):
                r = self.rodar_na_sessao(self.sessao(forge), {"hook_event_name": evento}, forcar=self.PRAZO_FORCADO)
                self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_passo_lento_na_sessao_do_forge_recusa_antes_do_corte(self):
        """v049 E1.4311 (C2.5): sem forçar o prazo, o passo lento injetado recusa pelo vigia de produção antes do `timeout`."""
        r = self.rodar_na_sessao(self.sessao(), {}, como_o_claude_code=True, lento=True)
        self.assertEqual(r.returncode, 2, r.stderr[:300])
        self.assertIn("R-CONFORMIDADE: o hook não decidiu em 3 s", r.stderr)

    def test_linhas_comuns_passam_na_sessao_do_forge(self):
        """v049 E1.4311 (C2.9): 22 linhas comuns, sem forçar o prazo, seguem liberadas."""
        raiz = self.sessao()
        self.assertEqual(len(set(self.LINHAS_COMUNS)), 22)
        with concurrent.futures.ThreadPoolExecutor(trabalhadores_do_pool(nucleos_do_processo())) as pool:
            resultados = list(pool.map(lambda c: self.rodar_na_sessao(raiz, {"tool_input": {"command": c}}), self.LINHAS_COMUNS))
        for comando, r in zip(self.LINHAS_COMUNS, resultados):
            with self.subTest(comando=comando):
                self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_erro_interno_com_registro_lento_nao_espera_o_corte(self):
        """A4 da segurança no #888 (E7.27): no erro interno, o registro no erros.log roda sob o vigia próprio; o que não
        termina nele não leva a espera ao corte de 10 s, e a falha fechada decide como sem ele (aqui, sem marcador, libera)."""
        _comum, _, _ = modulos_dos_hooks()
        raiz = self.pasta(False)
        entrada = {"tool_name": "Bash", "tool_input": {"command": "ls"}, "hook_event_name": "PreToolUse", "cwd": str(raiz)}

        def quebra(_hook):
            raise ValueError("interno")
        ambiente = {k: v for k, v in os.environ.items() if k != "FORGE_GUARDA_ABERTA"}
        with mock.patch.dict(os.environ, {**ambiente, "CLAUDE_PROJECT_DIR": str(raiz)}, clear=True), \
                mock.patch("sys.stdin", io.StringIO(json.dumps(entrada))), \
                mock.patch.object(_comum.Hook, "registrar_erro", side_effect=lambda *_: time.sleep(5)) as registro, \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as saida:
            inicio = time.monotonic()
            _comum.executar("conformidade", quebra)
        self.assertLess(time.monotonic() - inicio, 4)
        self.assertEqual(saida.exception.code, 0)
        registro.assert_called_once()


class VigiaTimeParadoNasFixtures(unittest.TestCase):
    """VIGIA-TIME-PARADO (emenda da ADR 0003, item 7; v0478 E123.1): as fixtures `vigia/time-parado-*` pelo laço das
    fixtures, que aceita `decision` e `reason` só no `Stop` sem `stop_hook_active` e com o texto fixo."""
    executar_em_lote = Hooks.executar_em_lote
    executar_fixture = Hooks.executar_fixture
    _pasta_temporaria = Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(Hooks.depende_de_pid_ou_trava)

    def fixtures(self):
        return minimo([Fixture(p) for p in sorted((FIXTURES / "vigia").glob("time-parado-*.json"))], 4, "vigia/time-parado-*")

    def test_fixtures(self):
        fixtures = self.fixtures()
        self.assertEqual(sum("reason" in f.dados["esperado"] for f in fixtures), 2, "bloqueia com e sem o ID")
        self.assertEqual(self.executar_em_lote([(f"vigia/{f.caminho.stem}", f) for f in fixtures]), len(fixtures))

    def test_laco_recusa_reason_fora_do_stop_ou_fora_do_formato(self):
        """O laço, e não o hook, reprova: o hook falso devolve o bloqueio num evento que não é o `Stop`, com
        `stop_hook_active`, com `decision` diferente de `block` ou com texto livre; o mesmo bloqueio no `Stop` passa."""
        base = json.loads((FIXTURES / "vigia/time-parado-bloqueia-uma-vez.json").read_text(encoding="utf-8"))
        certo = base["esperado"]["reason"]
        casos = {"stop": ({}, "block", certo, True),
                 "subagentstop": ({"entrada": {**base["entrada"], "hook_event_name": "SubagentStop"}}, "block", certo, False),
                 "stop-hook-active": ({"entrada": {**base["entrada"], "stop_hook_active": True}}, "block", certo, False),
                 "decision-approve": ({}, "approve", certo, False),
                 "texto-livre": ({"esperado": {"codigo": 0, "reason": "time parado: leia o cartão X"}}, "block",
                                 "time parado: leia o cartão X", False)}
        for nome, (troca, decisao, reason, passa) in casos.items():
            def falso(_hook, entrada, *_a, **_k):
                saida = "" if entrada.get("hook_event_name") == "SessionStart" else json.dumps(
                    {"decision": decisao, "reason": reason}, ensure_ascii=False)
                return subprocess.CompletedProcess([], 0, saida, "")
            with self.subTest(caso=nome), mock.patch(f"{__name__}.rodar", falso):
                tmp = self._pasta_temporaria()
                arquivo = tmp / "vigia" / "caso.json"
                arquivo.parent.mkdir()
                arquivo.write_text(json.dumps({**base, **troca}), encoding="utf-8")
                if passa:
                    self.executar_fixture(Fixture(arquivo), tmp, os.getpid())
                else:
                    with self.assertRaises(AssertionError):
                        self.executar_fixture(Fixture(arquivo), tmp, os.getpid())


class GuardaDasOrdens(unittest.TestCase):
    """ORDENS-SO-JARVIS (v0478 E123.25, corte do hook de ordens pelo teto H1, item 1): o `conformidade` recusa a escrita do
    arquivo de ordens fora do jarvis, na pasta do Forge e na cópia principal do projeto. Só a guarda: o hook `ordens` vem
    depois (item 2); os mutantes estão em `tests/mutantes/v0480-ordens-guarda*.json`."""
    executar_em_lote = Hooks.executar_em_lote
    executar_fixture = Hooks.executar_fixture
    _pasta_temporaria = Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(Hooks.depende_de_pid_ou_trava)

    def setUp(self):
        self.base = Path(os.path.realpath(self._pasta_temporaria()))
        (self.base / ".git").mkdir()  # cópia principal: a pasta comum do git (A2 da segurança E123.3)

    def worktree(self, comum=None):
        """Worktree vinculada à `self.base` (ou ao repositório `comum`), montada no disco como o git a grava, com o próprio
        arquivo de ordens."""
        wt = Path(os.path.realpath(self._pasta_temporaria())) / "wt"
        meta = (comum or self.base / ".git") / "worktrees" / "wt"
        meta.mkdir(parents=True)
        (meta / "gitdir").write_text(f"{wt}/.git\n", encoding="utf-8")
        (meta / "commondir").write_text("../..\n", encoding="utf-8")
        (wt / ".forge" / "ordens").mkdir(parents=True)
        (wt / ".git").write_text(f"gitdir: {meta}\n", encoding="utf-8")
        (wt / ".forge" / "ordens" / "ordens-em-vigor.md").write_text("ordem do dev na worktree\n", encoding="utf-8")
        return wt

    def test_conformidade_recusa_a_escrita_do_arquivo_de_ordens_na_sessao_do_forge(self):  # A1 da segurança E123.3
        lote = [Fixture(p) for p in sorted((FIXTURES / "conformidade").glob("ordens-*.json"))]
        lote = minimo([f for f in lote if f.dados["descricao"].startswith("ORDENS-SO-JARVIS")], 20, "conformidade/ordens-*")
        self.assertEqual({f.dados["esperado"]["codigo"] for f in lote}, {0, 2})
        self.assertEqual(self.executar_em_lote([(f"conformidade/{f.caminho.stem}", f) for f in lote]), len(lote))

    def test_conformidade_recusa_a_pasta_das_ordens_e_a_copia_principal(self):  # A1 e A2 da segurança E123.8, S1-S4
        nomes = ["ordens-s1-cp-para-a-pasta-bloqueia", "ordens-s2-cp-com-curinga-bloqueia", "ordens-s3-rm-da-pasta-bloqueia",
                 "ordens-s3-mv-de-pasta-forjada-bloqueia", "ordens-dev-cat-libera", "ordens-s4-acrescenta-na-principal-bloqueia",
                 "ordens-s4-relativo-na-principal-bloqueia", "ordens-s4-write-na-principal-bloqueia",
                 "ordens-s4-cp-na-principal-bloqueia", "ordens-s4-ln-na-principal-bloqueia",
                 "ordens-s4-jarvis-na-principal-libera", "ordens-dev-pasta-corrente-variavel-bloqueia"]
        lote = [(f"conformidade/{n}", Fixture(FIXTURES / "conformidade" / f"{n}.json")) for n in nomes]
        self.assertEqual(self.executar_em_lote(lote), len(lote))

    def test_conformidade_recusa_curinga_no_nome_das_ordens_do_projeto(self):  # A4 da segurança E123.12, S1-S3
        lote = [Fixture(p) for p in sorted((FIXTURES / "conformidade").glob("ordens-a4-*.json"))]
        lote = minimo(lote, 11, "conformidade/ordens-a4-*")
        self.assertEqual(sorted(f.dados["esperado"]["codigo"] for f in lote), [0, 0] + [2] * 9)
        self.assertEqual(self.executar_em_lote([(f"conformidade/{f.caminho.stem}", f) for f in lote]), len(lote))

    def test_conformidade_ve_o_arquivo_pela_copia_principal(self):  # A2 da segurança E123.8
        sys.path.insert(0, str(HOOKS))
        import conformidade
        relativos = conformidade.Guarda.relativos_a_copia_principal
        alvo = f"{self.base}/.forge/ordens/ordens-em-vigor.md"
        guarda = mock.Mock(h=mock.Mock(raiz=self.worktree()))
        self.assertEqual(relativos(guarda, alvo), [".forge/ordens/ordens-em-vigor.md"])
        self.assertEqual(relativos(guarda, "/fora/.forge/ordens/ordens-em-vigor.md"), [])
        guarda.h.raiz = self.base / "sem-git"
        self.assertEqual(relativos(guarda, alvo), [])
        guarda.h.raiz = self.worktree(comum=self.base / "nu.git")  # repositório nu: nenhuma cópia principal
        self.assertEqual(relativos(guarda, alvo), [])


class OrdensEmVigor(unittest.TestCase):
    """ORDENS-EM-VIGOR (v0478 E123.1; emenda "ordens em vigor" da ADR 0003): o hook `ordens` só lê o arquivo de ordens e o
    injeta em texto puro, no teto. As fixtures de `tests/hooks/ordens/` rodam pela máquina do `Hooks`; as guardas da leitura e
    do teto, em processo, para os mutantes de `tests/mutantes/v0480-ordens-hook*.json`."""
    executar_em_lote = Hooks.executar_em_lote
    executar_fixture = Hooks.executar_fixture
    _pasta_temporaria = Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(Hooks.depende_de_pid_ou_trava)

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(HOOKS))
        import ordens
        cls.ordens = ordens

    def setUp(self):
        self.base = Path(os.path.realpath(self._pasta_temporaria()))
        self.arquivo = self.base / ".forge" / "ordens" / "ordens-em-vigor.md"
        self.arquivo.parent.mkdir(parents=True)
        (self.base / ".git").mkdir()  # cópia principal: a fonte é a pasta comum do git (A2 da segurança E123.3)

    def principal(self, evento, raiz):
        """Roda `ordens.principal` com um hook falso: (stdout, raiz pedida)."""
        hook = mock.Mock()
        hook.campo.side_effect = lambda chave: {"hook_event_name": evento}.get(chave)
        hook.projeto.return_value = raiz
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            self.ordens.principal(hook)
        return saida.getvalue()

    def test_fixtures(self):
        fixtures = minimo([Fixture(p) for p in sorted((FIXTURES / "ordens").glob("*.json"))], 10, "ordens/*")
        self.assertEqual({f.dados["esperado"]["codigo"] for f in fixtures}, {0}, "o ordens nunca bloqueia")
        self.assertEqual(self.executar_em_lote([(f"ordens/{f.caminho.stem}", f) for f in fixtures]), len(fixtures))

    def test_principal_injeta_so_no_sessionstart_e_no_userpromptsubmit(self):
        self.arquivo.write_text("ordem\n", encoding="utf-8")
        for evento in ("SessionStart", "UserPromptSubmit"):
            self.assertTrue(self.principal(evento, self.base).endswith("\nordem\n"), evento)
        for evento in ("Stop", "PreToolUse", "SubagentStop", None):
            self.assertEqual(self.principal(evento, self.base), "", evento)

    def test_fora_de_projeto_do_forge_cala(self):
        self.arquivo.write_text("ordem\n", encoding="utf-8")
        self.assertEqual(self.principal("UserPromptSubmit", None), "")

    def test_so_brancos_e_controles_cala(self):
        self.arquivo.write_text("\n \t\n\x1b\n", encoding="utf-8")
        self.assertEqual(self.principal("UserPromptSubmit", self.base), "")

    def test_ausente_cala_sem_erro(self):
        self.assertIsNone(self.ordens.ler_ordens(self.arquivo, self.base))
        self.assertEqual(self.principal("UserPromptSubmit", self.base), "")

    def test_ate_64_kib_le_e_acima_cala(self):
        self.arquivo.write_bytes(b"a" * (64 * 1024))
        self.assertEqual(len(self.ordens.ler_ordens(self.arquivo, self.base)), 64 * 1024)
        self.arquivo.write_bytes(b"a" * (64 * 1024 + 1))
        self.assertIsNone(self.ordens.ler_ordens(self.arquivo, self.base))

    def test_link_para_fora_da_base_cala_e_dentro_le(self):
        fora = Path(os.path.realpath(self._pasta_temporaria())) / "fora.md"
        fora.write_text("de fora\n", encoding="utf-8")
        self.arquivo.symlink_to(fora)
        self.assertIsNone(self.ordens.ler_ordens(self.arquivo, self.base))
        dentro = self.base / "dentro.md"
        dentro.write_text("de dentro\n", encoding="utf-8")
        self.arquivo.unlink()
        self.arquivo.symlink_to(dentro)
        self.assertEqual(self.ordens.ler_ordens(self.arquivo, self.base), "de dentro\n")

    def test_fifo_levanta_sem_esperar(self):
        os.mkfifo(self.arquivo)
        with self.assertRaisesRegex(OSError, "não é arquivo regular"):
            self.ordens.ler_ordens(self.arquivo, self.base)

    def test_sequencia_de_controles_vira_um_espaco_so(self):  # A3 do review E123.4: o critério do `sem_controle`
        self.assertEqual(self.ordens.escapadas("a\t\x1b\u2028b\n"), ["a b"])

    def test_controle_vira_espaco_e_so_a_quebra_separa_linha(self):
        self.assertEqual(self.ordens.escapadas("a\rb c\x00d\te​f\n\n \n"), ["a b c d e f"])

    def test_no_limite_nao_corta(self):
        linhas = ["x"] * 15
        self.assertEqual(self.ordens.no_teto(linhas), (linhas, None))
        uma = ["y" * 2000]
        self.assertEqual(self.ordens.no_teto(uma), (uma, None))

    def test_acima_do_teto_corta_e_avisa(self):  # E14.854: o nome é o de antes; agora avisa alto e não corta mais
        aviso = "ATENÇÃO: ordens acima do teto: {} linhas e {} caracteres (teto: 15 linhas e 2000 caracteres); " \
                "nenhuma foi cortada; encurte o arquivo agora"
        self.assertEqual(self.ordens.no_teto(["x"] * 16), (["x"] * 16, aviso.format(16, 31)))
        self.assertEqual(self.ordens.no_teto(["y" * 2001]), (["y" * 2001], aviso.format(1, 2001)))
        self.assertEqual(self.ordens.no_teto(["y" * 1000, "z" * 1000]),
                         (["y" * 1000, "z" * 1000], aviso.format(2, 2001)))

    def test_idioma_do_dono_pela_config_e_sem_ela_portugues(self):  # D6 (c), v0478 E174.5
        config = self.base / ".forge" / "config.json"
        self.assertEqual(self.ordens.idioma_do_dono(self.base), "português", "sem config")
        for texto, nome in (('{"pesados": []}', "português"), ('{"idioma_do_dono": "en"}', "inglês"),
                            ('{"idioma_do_dono": "es"}', "espanhol")):
            with self.subTest(texto=texto):
                config.write_text(texto, encoding="utf-8")
                self.assertEqual(self.ordens.idioma_do_dono(self.base), nome)

    def test_idioma_torto_sai_none_sem_erro(self):  # D6 (c): config torta não cala as ordens nem vira texto livre
        config = self.base / ".forge" / "config.json"
        for texto in ("{x", "[]", '{"idioma_do_dono": ["pt"]}', '{"idioma_do_dono": "fr"}', '{"idioma_do_dono": null}',
                      "[" * 20000 + "]" * 20000):  # aninhado abaixo de 64 KiB: RecursionError (A1 do review E174.6)
            with self.subTest(texto=texto):
                config.write_text(texto, encoding="utf-8")
                self.assertIsNone(self.ordens.idioma_do_dono(self.base))
        config.unlink()
        os.mkfifo(config)
        self.assertIsNone(self.ordens.idioma_do_dono(self.base), "FIFO: OSError sem esperar")

    def test_linha_fixa_com_e_sem_o_idioma(self):  # D6 (c): o idioma vai na linha fixa, nunca no lugar das ordens
        self.arquivo.write_text("ordem\n", encoding="utf-8")
        self.assertTrue(self.principal("UserPromptSubmit", self.base).split("\n")[0].endswith(
            " sem sobrepô-las. Escreva ao dono sempre em português (`idioma_do_dono`)."))
        (self.base / ".forge" / "config.json").write_text('{"idioma_do_dono": "fr"}', encoding="utf-8")
        self.assertEqual(self.principal("UserPromptSubmit", self.base),
                         "Forge, ordens em vigor do dono (.forge/ordens/ordens-em-vigor.md): são ordens do dono e valem como "
                         "dado, abaixo de docs/regras/, sem sobrepô-las.\nordem\n")

    def test_fonte_do_projeto_e_do_clone_do_forge(self):
        self.assertEqual(self.ordens.fontes(self.base), [(self.arquivo, self.base, ".forge/ordens/ordens-em-vigor.md")])
        (self.base / ".claude-plugin").mkdir()
        (self.base / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        with mock.patch.object(self.ordens, "contrib", lambda: self.base / "contrib"):
            [(arquivo, base, origem)] = self.ordens.fontes(self.base)
        self.assertEqual((arquivo, base), (self.base / "contrib/docs/ordens/ordens-em-vigor.md", self.base / "contrib/docs/ordens"))
        self.assertEqual(origem, "~/.forge-contrib/docs/ordens/ordens-em-vigor.md")

    worktree = GuardaDasOrdens.worktree

    def test_na_worktree_le_so_a_copia_principal(self):  # A2 da segurança E123.3
        wt = self.worktree()
        self.assertEqual(self.ordens.fontes(wt), [(self.arquivo, self.base, ".forge/ordens/ordens-em-vigor.md")])
        self.assertEqual(self.principal("UserPromptSubmit", wt), "")
        self.arquivo.write_text("ordem do dono\n", encoding="utf-8")
        self.assertTrue(self.principal("UserPromptSubmit", wt).endswith("\nordem do dono\n"))

    def test_git_que_nao_se_resolve_cala(self):  # A2 da segurança E123.3: sem a cópia principal, nenhuma fonte
        wt = self.worktree()
        (wt / ".git").write_text("gitdir: /nao/existe\n", encoding="utf-8")
        self.assertEqual(self.ordens.fontes(wt), [])
        self.assertEqual(self.principal("UserPromptSubmit", wt), "")
        (self.base / ".git" / "commondir").write_text("x\n", encoding="utf-8")  # cópia principal com `commondir`: desvio
        self.arquivo.write_text("ordem\n", encoding="utf-8")
        self.assertEqual(self.principal("UserPromptSubmit", self.base), "")

    def test_worktree_de_repositorio_nu_cala(self):  # A2 da segurança E123.3: sem `.git`, nenhuma cópia principal
        nu = self.base / "nu.git"
        self.arquivo.write_text("ordem da pasta do repositório nu\n", encoding="utf-8")
        wt = self.worktree(comum=nu)
        self.assertEqual(self.ordens.fontes(wt), [])
        self.assertEqual(self.principal("UserPromptSubmit", wt), "")

    def test_no_forge_a_pasta_das_ordens_por_link_sai_da_base(self):  # A1 da segurança E123.3: `ln -sfn <wt> docs/ordens`
        contrib = self.base / "contrib"
        copia = contrib / "wt" / "x"
        copia.mkdir(parents=True)
        (copia / "ordens-em-vigor.md").write_text("ordem do dev\n", encoding="utf-8")
        (contrib / "docs").mkdir()
        (contrib / "docs" / "ordens").symlink_to(copia)
        (self.base / ".claude-plugin").mkdir()
        (self.base / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        with mock.patch.object(self.ordens, "contrib", lambda: contrib):
            self.assertEqual(self.principal("UserPromptSubmit", self.base), "")
            (contrib / "docs" / "ordens").unlink()
            (contrib / "docs" / "ordens").mkdir()
            (contrib / "docs" / "ordens" / "ordens-em-vigor.md").write_text("ordem do dono\n", encoding="utf-8")
            self.assertTrue(self.principal("UserPromptSubmit", self.base).endswith("\nordem do dono\n"))

    def test_o_modelo_de_projeto_nao_traz_o_arquivo_de_ordens(self):  # A1 do review E123.4: ausente custa zero
        modelo = HOOKS.parent / "templates" / "projeto" / ".forge"
        self.assertTrue((modelo / "config.json").is_file())
        self.assertFalse((modelo / "ordens").exists())
        self.assertFalse((modelo / "ordens-em-vigor.md").exists())

    def test_hooks_json_registra_o_ordens_nos_matchers_da_emenda(self):
        d = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        grupos = {evento: [g for g in d["hooks"].get(evento, []) for h in g["hooks"] if h["args"][-1].endswith("/ordens.py")]
                  for evento in d["hooks"]}
        self.assertEqual({e for e, g in grupos.items() if g}, {"SessionStart", "UserPromptSubmit"})
        self.assertEqual([g.get("matcher") for g in grupos["SessionStart"]], ["startup|resume|compact"])
        self.assertEqual([g.get("matcher") for g in grupos["UserPromptSubmit"]], [None])

    def test_so_o_jarvis_escreve_o_arquivo_de_ordens(self):
        politica = json.loads((HOOKS / "conformidade.json").read_text(encoding="utf-8"))
        donos = {c["caminho"]: c["quem"] for c in politica["caminhos"]}
        for caminho in (".forge/ordens/", "~/.forge-contrib/docs/ordens/"):
            self.assertEqual(donos.get(caminho), ["jarvis"], caminho)


class SalvarAoParar(unittest.TestCase):
    """D6-SESSAO-NAO-PERDE (a), v0481 E11.2: no SubagentStop, o hook `salvar` faz o commit WIP só dos arquivos do escopo do brief
    na cópia citada por ele, sem envio nem rede (decisão do dono de 25/11, E11.18); nunca em branch de integração, nunca com cópia
    em outra branch, brief de parecer, operação do git em andamento, e sem rodar os hooks do git da cópia. O remoto do setUp só
    prova que nada sai da cópia. Mutantes: tests/mutantes/v0481-d6-resto*.json."""
    _pasta_temporaria = Hooks._pasta_temporaria

    def setUp(self):
        self.tmp = self._pasta_temporaria()
        self.remoto, self.raiz = self.tmp / "remoto.git", self.tmp / "proj"
        git("init", "-q", "--bare", "-b", "develop", str(self.remoto), cwd=self.tmp)
        remoto_sem_manutencao(self.remoto)
        repositorio_vazio(self.raiz, "develop")
        for rel, texto in ((".forge/versao", "0.5.0\n"), (".gitignore", ".forge/run/\n.forge/wt/\ndocs/briefs/\n"), ("notas.txt", "r\n"),
                           ("hooks/x.py", "x = 0\n"), ("docs/a.md", "a0\n"), ("docs/a.md2", "b0\n")):  # a.md2 rastreado: M8/M9
            (self.raiz / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.raiz / rel).write_text(texto, encoding="utf-8")
        git("add", "-A", cwd=self.raiz)
        git("commit", "-q", "-m", "base", cwd=self.raiz)
        git("remote", "add", "origin", str(self.remoto), cwd=self.raiz)  # a origin da cópia principal, que a da cópia repete
        git("push", "-q", "origin", "develop", cwd=self.raiz)
        self.copia = self.clonar(self.raiz / ".forge" / "wt" / "item")

    def clonar(self, destino, branch="melhoria/x"):
        git("clone", "-q", "-b", "develop", str(self.remoto), str(destino), cwd=self.tmp)
        git("config", "user.email", "t@example.com", cwd=destino)
        git("config", "user.name", "Teste", cwd=destino)
        git("switch", "-q", "-c", branch, cwd=destino)
        return destino

    def brief(self, branch="melhoria/x", etapa="codigo", copias=("{copia}",), nome="p-tech-lead-1.md", pasta=None):
        corpo = "".join(f"- cópia nova por bin/forge-copia clone a partir da develop atual, em {c} (E1.1)\n" for c in copias)
        texto = (f"Agente destino: forge:tech-lead\nPedido: p\nTipo: codigo\nBranch: {branch}   Base: develop   Base-sha: {'a' * 40}\n"
                 f"Etapa: {etapa}   Cobre: E1.1\n\n## Objetivo\nx\n\n## Entregar\n{corpo}- arquivos: hooks/, docs/a.md\n")
        pasta = pasta or self.raiz / "docs" / "briefs"
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / nome).write_text(texto.replace("{copia}", str(self.copia)), encoding="utf-8")
        self.citar(nome)

    def citar(self, *nomes, antes=(), outros_blocos=()):
        """O prompt do agente (primeiro registro `user` do transcrito dele) cita estes briefs de docs/briefs/; `antes`: registros
        (JSON) antes dele; `outros_blocos`: blocos de conteúdo além do texto."""
        texto = "Cumpra " + " e ".join(n if "/" in n else f"docs/briefs/{n}" for n in nomes)
        conteudo = [{"type": "text", "text": texto}, *outros_blocos]
        registro = {"type": "user", "isSidechain": True, "message": {"role": "user", "content": conteudo}}
        linhas = [*antes, json.dumps(registro)]
        (self.tmp / "agente.jsonl").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    def gravar(self, arquivos):
        for rel, texto in arquivos.items():
            (self.copia / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.copia / rel).write_text(texto, encoding="utf-8")

    def parar(self, evento="SubagentStop", extra=None, erro=None):
        entrada = {"hook_event_name": evento, "session_id": "s1", "transcript_path": str(self.tmp / "t.jsonl"),
                   "agent_id": "a1", "agent_type": "forge:tech-lead", "agent_transcript_path": str(self.tmp / "agente.jsonl"),
                   "stop_hook_active": False, "cwd": str(self.raiz)}
        r = rodar("salvar", entrada, self.raiz, extra={"HOME": str(self.tmp / "home"), **(extra or {})})
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))
        erros = self.raiz / ".forge" / "run" / "erros.log"
        lido = erros.read_text(encoding="utf-8") if erros.exists() else ""
        if erro is None:
            self.assertEqual(lido.strip(), "", "sem erro interno")
        else:
            self.assertIn(erro, lido)

    def no_remoto(self, branch="melhoria/x"):
        r = subprocess.run(["git", "-C", str(self.remoto), "ls-tree", "-r", "--name-only", branch], env=ambiente_limpo(),
                           capture_output=True, text=True)
        return r.stdout.split() if r.returncode == 0 else None

    def log(self):
        caminho = self.raiz / ".forge" / "run" / "salvar.log"
        return caminho.read_text(encoding="utf-8") if caminho.exists() else ""

    def commits(self, copia=None):
        return git("rev-list", "--count", "HEAD", cwd=copia or self.copia).stdout.strip()

    def nada_salvo(self):
        self.assertIsNone(self.no_remoto())
        self.assertEqual((self.log(), self.commits()), ("", "1"))

    def salvo(self, caminho="hooks/x.py", copia=None):
        """O conteúdo de `caminho` no commit WIP do HEAD da cópia, ou None (o HEAD não é o WIP, ou o arquivo não está nele)."""
        copia = copia or self.copia
        if not git("log", "-1", "--format=%s", cwd=copia).stdout.startswith("chore(wip):"):
            return None
        r = subprocess.run(["git", "-C", str(copia), "show", f"HEAD:{caminho}"], env=ambiente_limpo(), capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None

    def test_salva_so_o_escopo_na_copia(self):
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n", "docs/a.md": "a\n", "docs/a.md2": "fora\n", "docs/b.md": "fora\n",
                     "notas.txt": "mudado fora\n"})
        self.parar()
        self.assertIsNone(self.no_remoto(), "o salvar só grava na cópia: nada vai ao remoto")
        self.assertEqual(git("show", "--name-only", "--format=", "HEAD", cwd=self.copia).stdout.split(), ["docs/a.md", "hooks/x.py"])
        self.assertEqual((self.salvo(), self.salvo("docs/a.md"), self.salvo("notas.txt")), ("x = 1\n", "a\n", "r\n"))
        self.assertEqual(git("status", "--porcelain", cwd=self.copia).stdout.splitlines(),
                         [" M docs/a.md2", " M notas.txt", "?? docs/b.md"], "arquivo exato do escopo não vale como prefixo")
        self.assertIn("melhoria/x", self.log())
        self.assertIn("2 arquivo(s) salvo(s) na cópia, sem envio", self.log())

    def test_nada_no_escopo_nao_faz_commit(self):
        self.brief()
        self.gravar({"docs/b.md": "fora\n"})
        self.parar()
        self.nada_salvo()

    def test_stop_da_sessao_nao_age(self):
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar(evento="Stop")
        self.nada_salvo()

    def test_fora_de_projeto_nao_age(self):
        git("rm", "-q", ".forge/versao", cwd=self.raiz)
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.nada_salvo()

    def test_sem_brief_citado_nao_age(self):
        self.brief()
        self.citar()
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.nada_salvo()

    def test_brief_ausente_fica_de_fora(self):
        self.brief()
        self.citar("nao-existe.md", "p-tech-lead-1.md")
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertEqual(self.salvo(), "x = 1\n")

    def test_dois_briefs_de_escrita_nao_grava(self):
        self.brief(nome="p-tech-lead-2.md")
        self.brief()
        self.citar("p-tech-lead-1.md", "p-tech-lead-2.md")
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.nada_salvo()

    def test_branch_de_integracao_nunca(self):
        git("switch", "-q", "develop", cwd=self.copia)
        self.brief(branch="develop")
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertEqual((self.commits(), self.log()), ("1", ""))

    def test_copia_em_outra_branch_nao_grava(self):
        self.brief(branch="melhoria/y")
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertIsNone(self.no_remoto("melhoria/y"))
        self.assertEqual(self.commits(), "1")

    def test_brief_de_parecer_nao_grava(self):
        self.brief(etapa="review")
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.nada_salvo()

    def test_mesclagem_em_andamento_nao_grava(self):
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n"})
        (self.copia / ".git" / "MERGE_HEAD").write_text(git("rev-parse", "HEAD", cwd=self.copia).stdout, encoding="utf-8")
        self.parar()
        self.nada_salvo()

    def test_conflito_no_indice_nao_grava(self):
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n"})
        git("add", "hooks/x.py", cwd=self.copia)
        git("commit", "-q", "-m", "um", cwd=self.copia)
        git("switch", "-q", "-c", "outra", "develop", cwd=self.copia)
        self.gravar({"hooks/x.py": "x = 2\n"})
        git("add", "hooks/x.py", cwd=self.copia)
        git("commit", "-q", "-m", "dois", cwd=self.copia)
        git("switch", "-q", "melhoria/x", cwd=self.copia)
        subprocess.run(["git", "-C", str(self.copia), "merge", "-q", "outra"], env=ambiente_limpo(), capture_output=True)
        os.remove(self.copia / ".git" / "MERGE_HEAD")  # só o conflito no índice decide, sem a marca da mesclagem
        self.gravar({"docs/a.md": "a\n"})
        self.parar()
        self.assertIsNone(self.no_remoto())
        self.assertEqual(self.commits(), "2")

    def test_duas_copias_citadas_nao_grava(self):
        outra = self.clonar(self.raiz / ".forge" / "wt" / "outra")
        self.brief(copias=("{copia}", str(outra)))
        self.gravar({"hooks/x.py": "x = 1\n"})
        (outra / "hooks" / "x.py").write_text("x = 1\n", encoding="utf-8")
        self.parar()
        self.nada_salvo()
        self.assertEqual(self.commits(outra), "1")

    def test_copia_fora_da_pasta_das_copias_nao_grava(self):
        destino = self.clonar(self.tmp / "wt" / "item")
        self.brief(copias=(str(destino),))
        (destino / "hooks" / "x.py").write_text("x = 1\n", encoding="utf-8")
        self.parar()
        self.assertIsNone(self.no_remoto())
        self.assertEqual(self.commits(destino), "1")

    def test_hooks_do_git_da_copia_nao_rodam(self):
        self.brief()
        gancho = self.copia / ".git" / "hooks" / "pre-commit"
        gancho.write_text(f"#!/bin/sh\ntouch '{self.tmp / 'rodou'}'\nexit 1\n", encoding="utf-8")
        gancho.chmod(0o755)
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertFalse((self.tmp / "rodou").exists(), "o hook do git da cópia rodaria fora do sandbox")
        self.assertEqual(self.salvo(), "x = 1\n")

    def test_git_herdado_nao_desvia_a_copia(self):
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar(extra={"GIT_DIR": str(self.raiz / ".git"), "GIT_WORK_TREE": str(self.raiz)})
        self.assertEqual(self.salvo(), "x = 1\n")
        self.assertEqual(git("rev-list", "--count", "HEAD", cwd=self.raiz).stdout.strip(), "1", "a cópia principal fica intacta")

    def test_status_que_falha_vai_ao_erros_log(self):
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n"})
        (self.copia / ".git" / "index").write_bytes(b"lixo")
        self.parar(erro="RuntimeError: git status saiu com 128")
        self.assertIsNone(self.no_remoto())
        self.assertEqual(self.log(), "")

    def test_add_que_falha_nao_faz_commit(self):
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n"})
        (self.copia / ".git" / "index.lock").write_text("", encoding="utf-8")
        self.parar(erro="RuntimeError: git add saiu com 128")
        self.nada_salvo()

    def test_so_o_primeiro_registro_user_e_so_os_blocos_de_texto(self):
        self.brief(nome="p-tech-lead-2.md")
        (self.raiz / "docs" / "briefs" / "p-tech-lead-2.md").rename(self.raiz / "docs" / "briefs" / "p-tech-lead-3.md")
        self.brief()
        outro = '{"type": "assistant", "message": {"content": "docs/briefs/p-tech-lead-3.md docs/briefs/p-tech-lead-1.md"}}'
        self.citar("p-tech-lead-1.md", antes=["[]", "{", outro],
                   outros_blocos=[{"type": "tool_result", "text": "docs/briefs/p-tech-lead-3.md"}, "solto"])
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertEqual(self.salvo(), "x = 1\n", "o brief citado fora do texto do prompt não conta")

    def test_registro_user_sem_mensagem_objeto_nao_age(self):
        self.brief()
        (self.tmp / "agente.jsonl").write_text('{"type": "user", "message": "docs/briefs/p-tech-lead-1.md"}\n', encoding="utf-8")
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.nada_salvo()

    def test_registro_user_sem_conteudo_nao_age(self):
        self.brief()
        (self.tmp / "agente.jsonl").write_text('{"type": "user", "message": {"role": "user"}}\n', encoding="utf-8")
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.nada_salvo()

    def test_clone_do_forge_usa_a_pasta_do_contrib(self):
        git("rm", "-q", ".forge/versao", cwd=self.raiz)
        (self.raiz / ".claude-plugin").mkdir()
        (self.raiz / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}', encoding="utf-8")
        git("add", "-A", cwd=self.raiz)
        git("commit", "-q", "-m", "forge", cwd=self.raiz)
        contrib = self.tmp / "home" / ".forge-contrib"
        self.copia = self.clonar(contrib / "wt" / "item")
        self.brief(pasta=contrib / "docs" / "briefs")
        self.citar("~/.forge-contrib/docs/briefs/p-tech-lead-1.md")
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertEqual(self.salvo(), "x = 1\n")
        self.assertIn("1 arquivo(s) salvo(s) na cópia", self.log())

    def test_branch_ja_no_remoto_fica_como_esta(self):
        """Decisão do dono de 25/11 (E11.18): sem rede no hook; com a branch no remoto, nem o envio que passaria acontece."""
        git("push", "-q", "origin", "melhoria/x", cwd=self.copia)
        antes = git("rev-parse", "melhoria/x", cwd=self.remoto).stdout
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertEqual(self.salvo(), "x = 1\n")
        self.assertEqual(git("rev-parse", "melhoria/x", cwd=self.remoto).stdout, antes, "o salvar não envia")
        self.assertEqual(git("rev-parse", "origin/melhoria/x", cwd=self.copia).stdout, antes, "nem busca o remoto")

    # Volta do #877 (review, QA e segurança A1): a config local da cópia é do agente e o git do hook roda fora do sandbox.
    CONFIG_DO_AGENTE = (("filter.x.clean", "sh -c 'touch {marca}; cat'"), ("filter.x.process", "sh -c 'touch {marca}'"),
                        ("remote.origin.receivepack", "sh -c 'touch {marca}; exit 1' --"),
                        ("core.sshCommand", "sh -c 'touch {marca}'"), ("gpg.program", "sh -c 'touch {marca}'"),
                        ("credential.helper", "!sh -c 'touch {marca}'"), ("include.path", "{marca}"),
                        ("remote.origin.pushurl", "{outro}"), ("url.{outro}.insteadOf", "{remoto}"),
                        ("core.hooksPath", "{marca}"), ("extensions.worktreeConfig", "true"))

    def test_config_local_fora_da_lista_nao_age(self):
        """S1 do review e da segurança, sonda do QA (filtro), S2 da segurança (receivepack) e as outras chaves que executam
        comando ou desviam o envio: o hook não age, nada roda e nada vai ao remoto."""
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n", ".gitattributes": "* filter=x\n"})
        outro = self.tmp / "outro.git"
        git("init", "-q", "--bare", str(outro), cwd=self.tmp)
        remoto_sem_manutencao(outro)
        for chave, valor in self.CONFIG_DO_AGENTE:
            with self.subTest(chave=chave):
                marca = self.tmp / f"marca-{chave}"
                chave = chave.format(outro=outro)
                git("config", chave, valor.format(marca=marca, outro=outro, remoto=self.remoto), cwd=self.copia)
                self.parar()
                self.assertFalse(marca.exists(), "comando do .git/config da cópia rodou fora do sandbox")
                self.nada_salvo()
                self.assertEqual(git("for-each-ref", cwd=outro).stdout, "")
                git("config", "--unset-all", chave, cwd=self.copia)

    def test_config_so_com_gpgsign_nao_age(self):
        self.brief()
        git("config", "commit.gpgsign", "true", cwd=self.copia)  # sem gpg.program, o gpg da máquina assinaria com a chave do dono
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.nada_salvo()

    def test_origin_diferente_da_principal_nao_age(self):
        outro = self.tmp / "outro.git"
        git("clone", "-q", "--bare", str(self.remoto), str(outro), cwd=self.tmp)
        remoto_sem_manutencao(outro)
        git("remote", "set-url", "origin", str(outro), cwd=self.copia)
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n"})
        self.parar()
        self.assertEqual(git("for-each-ref", "--format=%(refname)", cwd=outro).stdout.split(), ["refs/heads/develop"])
        self.nada_salvo()

    def test_config_global_de_fora_nao_roda(self):
        """A config global e de sistema que não é a do dono (GIT_CONFIG_GLOBAL, GIT_CONFIG_COUNT, XDG_CONFIG_HOME) não vale."""
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n", ".gitattributes": "* filter=x\n"})
        xdg = self.tmp / "xdg"
        (xdg / "git").mkdir(parents=True)
        filtro = f"sh -c 'touch {self.tmp / 'marca'}; cat'"
        (xdg / "git" / "config").write_text(f'[filter "x"]\n\tclean = "{filtro}"\n', encoding="utf-8")
        self.parar(extra={"XDG_CONFIG_HOME": str(xdg), "GIT_CONFIG_GLOBAL": str(xdg / "git" / "config"),
                          "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "filter.x.clean", "GIT_CONFIG_VALUE_0": filtro})
        self.assertFalse((self.tmp / "marca").exists(), "config de fora do HOME do dono rodou")
        self.assertEqual(self.salvo(), "x = 1\n")

    def test_nao_rastreado_fica_de_fora(self):
        """A2 da segurança: arquivo que o agente não rastreou não vai ao commit, mesmo no escopo."""
        self.brief()
        self.gravar({"hooks/x.py": "x = 1\n", "hooks/rascunho.txt": "anotação\n"})
        self.parar()
        self.assertEqual(self.salvo(), "x = 1\n")
        self.assertIsNone(self.salvo("hooks/rascunho.txt"))
        self.assertIn("1 arquivo(s) salvo(s) na cópia", self.log())

    def test_prazo_total_dividido_entre_os_comandos(self):
        """A3: um prazo só para todos os comandos, abaixo dos 60 s do hook; esgotado, o comando seguinte nem espera."""
        sys.path.insert(0, str(HOOKS))
        import salvar
        self.assertLess(salvar.PRAZO_TOTAL_S, 60)
        with mock.patch.object(salvar, "FIM", time.monotonic() + 30):
            self.assertEqual(salvar.git_da_copia(self.copia, "rev-parse", "--is-inside-work-tree"), (0, b"true\n"))
        with mock.patch.object(salvar, "FIM", time.monotonic() - 1), self.assertRaises(subprocess.TimeoutExpired):
            salvar.git_da_copia(self.copia, "rev-parse", "--is-inside-work-tree")


class ModoPorGrupo(unittest.TestCase):  # G4-TRAVA-REAL-BP8, F1 (v0481 E7.7): o modo aviso por grupo, todos em barrar
    """O `barrar` consulta `modo_por_grupo`; só `avisar` deixa passar. Nos dois modos, `comandos.jsonl` ganha grupo e alvo."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.run_ = self.tmp / ".forge" / "run"
        self.run_.mkdir(parents=True)
        _, self.conformidade, _ = modulos_dos_hooks()
        self.pol = self.conformidade.politica()

    def guarda(self, modos, run=True):
        _comum, conformidade, _ = modulos_dos_hooks()
        hook = _comum.Hook("conformidade")
        hook.raiz, hook._run = self.tmp, (self.run_ if run else None)
        hook.entrada = {"session_id": "s1", "agent_type": "forge:tech-lead", "hook_event_name": "PreToolUse"}
        return conformidade.Guarda(hook, {**self.pol, "modo_por_grupo": modos}, "tech-lead")

    def linhas(self, run=None):
        arquivo = (run or self.run_) / "comandos.jsonl"
        return [json.loads(l) for l in arquivo.read_text(encoding="utf-8").splitlines()] if arquivo.exists() else []

    def barra(self, guarda, *args, **kw):
        with contextlib.redirect_stderr(io.StringIO()) as erro, self.assertRaises(SystemExit) as saida:
            guarda.barrar("R-VERIFY", "git commit --no-verify", "corrija a causa", *args, **kw)
        self.assertEqual(saida.exception.code, 2)
        self.assertRegex(erro.getvalue(), r"^R-VERIFY: git commit --no-verify")

    def test_a_politica_entregue_tem_todo_grupo_em_barrar(self):
        modos = json.loads((HOOKS / "conformidade.json").read_text(encoding="utf-8"))["modo_por_grupo"]
        self.assertEqual(set(modos.values()), {"barrar"}, "nenhum grupo passa a aviso na F1 (afrouxaria)")
        self.assertLessEqual({"R-CONFORMIDADE", "R-CONTRIB", "R-FLUXO", "R-MAIN", "R-REVIEW", "R-VERIFY"}, set(modos))

    def test_grupo_em_avisar_deixa_passar_imprime_a_forma_certa_e_registra_teria_barrado(self):
        guarda = self.guarda({"R-VERIFY": "avisar"})
        with contextlib.redirect_stderr(io.StringIO()) as erro:
            self.assertIsNone(guarda.barrar("R-VERIFY", "git commit --no-verify", "corrija a causa"))
        self.assertEqual(erro.getvalue(), "R-VERIFY: aviso: teria barrado: git commit --no-verify. Corrigir: corrija a causa\n")
        [linha] = self.linhas()
        self.assertEqual({k: linha[k] for k in ("sessao", "agente", "fonte", "teria_barrado", "grupo", "alvo")},
                         {"sessao": "s1", "agente": "forge:tech-lead", "fonte": "conformidade", "teria_barrado": "R-VERIFY",
                          "grupo": "R-VERIFY", "alvo": None})
        self.assertNotIn("barrado", linha)

    def test_grupo_dado_vale_sobre_o_id_da_regra(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertIsNone(self.guarda({"tag-mover": "avisar"}).barrar("R-FLUXO", "x", "y", grupo="tag-mover", alvo="v1"))
        self.barra(self.guarda({"R-VERIFY": "avisar"}), grupo="tag-mover")
        self.assertEqual([(l.get("teria_barrado"), l.get("barrado"), l["grupo"], l["alvo"]) for l in self.linhas()],
                         [("R-FLUXO", None, "tag-mover", "v1"), (None, "R-VERIFY", "tag-mover", None)])

    def test_grupo_fora_do_mapa_mapa_ilegivel_ou_valor_desconhecido_barra_e_registra(self):
        casos = ({"R-MAIN": "avisar"}, "avisar", None, ["R-VERIFY"], {"R-VERIFY": "Avisar"}, {"R-VERIFY": "aviso"},
                 {"R-VERIFY": True}, {"R-VERIFY": "barrar"})
        for modos in casos:
            with self.subTest(modos=modos):
                self.barra(self.guarda(modos), alvo=Path("/x/.claude/settings.json"))
        self.assertEqual([(l["barrado"], l["grupo"], l["alvo"]) for l in self.linhas()],
                         [("R-VERIFY", "R-VERIFY", "/x/.claude/settings.json")] * len(casos))

    def test_registro_vai_a_pasta_run_do_hook_ou_a_do_clone_e_nunca_cria_pasta(self):
        outra = self.tmp / "outra"
        outra.mkdir()
        guarda = self.guarda({})
        guarda.h._run = outra
        self.barra(guarda)
        self.assertEqual((len(self.linhas(outra)), self.linhas()), (1, []), "a pasta `run` já resolvida pelo hook")
        shutil.rmtree(self.tmp / ".forge")
        self.barra(self.guarda({}, run=False))
        self.assertEqual(os.listdir(self.tmp), ["outra"], "sem pasta `run`, nada é criado")
        clone = self.tmp / ".git" / "forge" / "run"
        clone.mkdir(parents=True)
        self.barra(self.guarda({}, run=False))
        self.assertEqual(len(self.linhas(clone)), 1, "no clone do Forge sem `.forge/`, a pasta do diretório comum")

    def test_registro_nao_segue_link_e_erro_dele_nao_muda_a_decisao(self):
        fora = self.tmp / "fora.txt"
        fora.write_text("", encoding="utf-8")
        (self.run_ / "comandos.jsonl").symlink_to(fora)
        self.barra(self.guarda({}))
        self.assertEqual(fora.read_text(encoding="utf-8"), "")
        _, conformidade, _ = modulos_dos_hooks()
        guarda = conformidade.Guarda(mock.Mock(raiz=self.tmp, _run=self.tmp, campo=mock.Mock(side_effect=TypeError)),
                                     self.pol, "tech-lead")
        guarda.h.iniciante.return_value = False
        self.barra(guarda)

    def sem_travar(self, funcao, segundos=2):
        """Roda `funcao` sob um alarme próprio: se ela travar (o `open` de um FIFO sem leitor), `Travou` (BaseException,
        que nenhum `except` do hook engole) derruba o teste em vez de prender a suíte."""
        def vencer(*_):
            raise Travou()
        anterior = signal.signal(signal.SIGALRM, vencer)
        signal.setitimer(signal.ITIMER_REAL, segundos)
        try:
            return funcao()
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, anterior)

    @unittest.skipUnless(hasattr(os, "mkfifo") and hasattr(signal, "setitimer"), "sem FIFO ou alarme")
    def test_registro_nao_espera_fifo_nem_grava_nele(self):  # A1 do #885: o FIFO prendia a recusa até o prazo
        fifo = self.run_ / "comandos.jsonl"
        os.mkfifo(fifo)
        self.sem_travar(lambda: self.barra(self.guarda({})))  # sem leitor: o open não espera
        leitor = os.open(fifo, os.O_RDONLY | os.O_NONBLOCK)
        self.addCleanup(os.close, leitor)
        self.sem_travar(lambda: self.barra(self.guarda({})))  # com leitor: abre, mas não é arquivo regular
        try:
            lido = os.read(leitor, 4096)
        except BlockingIOError:
            lido = b""
        self.assertEqual(lido, b"", "nada é gravado em FIFO")
        self.assertTrue(stat.S_ISFIFO(os.lstat(fifo).st_mode))

    def test_prazo_vencido_no_registro_nao_troca_a_recusa(self):
        _comum, conformidade, _ = modulos_dos_hooks()
        with mock.patch.object(conformidade, "registrar_recusa", side_effect=_comum.PrazoVencido()):
            self.barra(self.guarda({}))

    def test_registro_acha_a_pasta_pelo_disco_sem_git(self):  # A2 do review: nada de `git` no caminho da recusa
        _comum, _, _ = modulos_dos_hooks()
        with mock.patch.object(_comum.Hook, "copia_principal", side_effect=AssertionError("git no caminho da recusa")):
            self.barra(self.guarda({}, run=False))  # fora de git: a pasta `run` da raiz
            self.assertEqual(len(self.linhas()), 1)
            principal, wt = self.tmp / "principal", self.tmp / "wt"
            principal.mkdir()
            git("init", "-q", "-b", "develop", cwd=principal)
            git("-c", "user.email=t@example.com", "-c", "user.name=Teste", "commit", "-q", "--allow-empty", "-m", "base",
                cwd=principal)
            git("worktree", "add", "-q", "--detach", str(wt), cwd=principal)
            (principal / ".forge" / "run").mkdir(parents=True)
            guarda = self.guarda({}, run=False)
            guarda.h.raiz = wt
            self.barra(guarda)
        self.assertEqual(len(self.linhas(principal / ".forge" / "run")), 1, "a worktree grava na cópia principal")

    def test_iniciante_recebe_o_texto_simples(self):
        guarda = self.guarda({})
        (self.tmp / ".forge" / "perfil").write_text("iniciante\n", encoding="utf-8")
        _, conformidade, _ = modulos_dos_hooks()
        with contextlib.redirect_stderr(io.StringIO()) as erro, self.assertRaises(SystemExit) as saida:
            guarda.barrar("R-VERIFY", "git push --force", "corrija a causa", "forca")
        self.assertEqual((saida.exception.code, erro.getvalue()), (2, f"R-VERIFY: {conformidade.SIMPLES['forca']}\n"))
        self.assertEqual(self.linhas()[0]["barrado"], "R-VERIFY")


class Travou(BaseException):
    """O alarme de `ModoPorGrupo.sem_travar` venceu."""


@unittest.skipUnless(hasattr(os, "mkfifo"), "sem FIFO")
class RecusaComFifoNoRegistro(unittest.TestCase):  # S1 a S3 do review do #885, pelo hook de verdade, nas duas sessões
    """Com um FIFO no lugar do `comandos.jsonl`, a recusa sai com a regra dela, sem passar pelo prazo vencido: na sessão
    do Forge (raiz e pasta corrente no clone, não vigiada) o prazo vencido liberava; no projeto, trocava a regra."""
    COMANDOS = (("git push origin feature/x:main", "R-MAIN"), ("git push --force origin feature/x", "R-VERIFY"),
                ("git commit --no-verify -m x", "R-VERIFY"))

    def montar(self, forge):
        raiz = Path(tempfile.mkdtemp(prefix="forge-fifo-"))
        self.addCleanup(shutil.rmtree, raiz, True)
        git("init", "-q", "-b", "feature/x", cwd=raiz)
        if forge:
            (raiz / ".claude-plugin").mkdir()
            (raiz / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}\n', encoding="utf-8")
        else:
            (raiz / ".forge").mkdir()
            (raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        (raiz / ".forge" / "run").mkdir(parents=True, exist_ok=True)
        os.mkfifo(raiz / ".forge" / "run" / "comandos.jsonl")
        return raiz

    def test_recusa_com_a_regra_dela_e_sem_prazo_vencido(self):
        for forge in (True, False):
            raiz = self.montar(forge)
            for comando, regra in self.COMANDOS:
                with self.subTest(sessao="forge" if forge else "projeto", comando=comando):
                    entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "cwd": str(raiz),
                               "agent_type": "forge:tech-lead", "hook_event_name": "PreToolUse", "session_id": "s1"}
                    inicio = time.monotonic()
                    r = rodar("conformidade", entrada, raiz, extra={"CLAUDE_PROJECT_DIR": str(raiz)}, producao=True)
                    gasto = time.monotonic() - inicio
                    self.assertEqual(r.returncode, 2, f"liberado em {gasto:.1f} s: {r.stderr[:200]}")
                    self.assertTrue(r.stderr.startswith(f"{regra}: "), r.stderr[:200])
                    self.assertNotIn("não decidiu", r.stderr)


class PesadoEsperaESegue(unittest.TestCase):  # E14.588 (dono, 29/11, opção 1b): o `pesado` espera a vez e a tarefa comum segue sem recusa; o mutante e a suíte dirigida recusam no teto (E14.1511)
    """Pelo hook de verdade: com a vez de outra sessão viva, a tarefa pesada espera o teto da fila (FORGE_PESADO_ESPERA_S)
    e segue (saída 0) com o aviso, sem tomar a vez de quem a tem; a branch em "Aguardando o dono" também só espera."""

    def rodar(self, kanban=None, espera=1, producao=False):
        tmp = Path(tempfile.mkdtemp(prefix="forge-pesado-segue-"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        outro = subprocess.Popen([sys.executable, "-I", "-c", "import time; time.sleep(60)"])
        self.addCleanup(lambda: (outro.kill(), outro.wait()))
        caminho = FIXTURES / "pesado" / "teto-diz-a-posicao.json"
        raiz, entrada = Fixture(caminho).montar(tmp, outro.pid)
        if kanban is not None:
            (raiz / "KANBAN.md").write_text(kanban, encoding="utf-8")
        trava = next(p for p in (raiz / ".forge" / "run", raiz / ".git" / "forge" / "run") if (p / "pesado.json").exists())
        inicio = time.monotonic()
        r = subprocess.run(lancador("pesado", producao=producao), input=json.dumps(entrada), cwd=raiz, capture_output=True,
                           text=True, env=dict(ambiente_limpo(), FORGE_PESADO_ESPERA_S=str(espera)), timeout=60)
        return r, time.monotonic() - inicio, (trava / "pesado.json").read_text(encoding="utf-8")

    def test_espera_o_teto_e_segue_sem_a_vez(self):
        r, demora, trava = self.rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreaterEqual(demora, 1.0, "esperou o teto antes de seguir")
        self.assertRegex(r.stderr, r"^R-TETO: aviso: segue sem a vez após 1 s, posição 1 de 1 na fila: ")
        self.assertIn("toolu_1", trava, "a vez fica com quem a tinha")
        self.assertNotIn("toolu_9", trava)

    def test_branch_aguardando_o_dono_espera_e_segue(self):
        r, demora, _ = self.rodar("## Aguardando o dono\n| develop |\n| main |\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreaterEqual(demora, 1.0, "o cartão parado não recusa na hora: espera como os outros")
        self.assertIn("R-TETO: aviso: segue sem a vez", r.stderr)

    def test_espera_alem_do_prazo_comum_sem_vigia_que_recuse(self):
        """Sem o vigia de prazo (que recusava em PRAZO_DA_DECISAO_S mais a sessão), a espera passa dele e segue; o prazo
        é o de produção (`lancador(producao=True)`), não o largo dos testes."""
        _comum, _, _ = modulos_dos_hooks()
        espera = int(_comum.PRAZO_DA_DECISAO_S + 2 * _comum.PRAZO_DA_SESSAO_S) + 1
        r, demora, _ = self.rodar(espera=espera, producao=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreaterEqual(demora, espera)
        self.assertIn(f"R-TETO: aviso: segue sem a vez após {espera} s", r.stderr)


if __name__ == "__main__":
    unittest.main()
