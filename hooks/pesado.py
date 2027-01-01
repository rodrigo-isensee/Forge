#!/usr/bin/env python3
"""Forge: tarefa pesada uma de cada vez (ADR 0003, R-TETO).

PreToolUse (Bash): se um comando simples da linha começa com um item de `pesados` (.forge/config.json) e outra
sessão ou agente tem tarefa pesada ativa (trava com PID vivo, com menos de TRAVA_S), espera; senão pega a trava.
Vivo não é o zumbi nem o pid reaproveitado (o início do processo vai na trava); o hook que fica órfão na fila sai dela
(PROCESSO-ORFAO). O comando se lê atrás dos lançadores do `_comum` e por caminho (`/x/bin/forge-mutante`; B4).
PostToolUse, PostToolUseFailure e PermissionDenied (Bash) do mesmo comando soltam a trava.
No clone do Forge (cópia principal e worktrees), que não tem `.forge/config.json`, valem também os PESADOS_DO_FORGE
abaixo: duas suítes completas ao mesmo tempo esgotam a memória (R-TETO); os scripts de PELOS_ARGUMENTOS são
pesados salvo nas formas leves exatas (MAQ-A1b).
Estado em .forge/run/pesado.json.
Com `--rodada` (a rodada pesada de agente ou de portão), a vez se pede pela pasta do `cwd`, num projeto ou no clone, sem o
filtro dos `pesados` (E1.1286).
MP4 (diretriz 35): a fila é uma só para a máquina (`_maquina`: `pesado.fila/` e, em `pesado.json`, a vez de cada projeto
pela pasta do estado dele), com tarefas pesadas ao mesmo tempo só enquanto `livre` (carga e memória) admite, com intervalo de INTERVALO_S entre admissões. A senha
leva a chave do projeto: a de projeto cuja vez já está tomada não anda agora e não segura quem vem atrás com vaga livre.
Orkastery 5 (0.44.2): ocupado, o PreToolUse ESPERA a vez numa fila flock (a mesma ideia do .githooks/pre-push: senha presa
por flock em .forge/run/pesado.fila/, a de processo morto se descarta) até ESPERA_S; a fila anda pela versão da branch (a
versão em curso, a menor, primeiro) e depois pela chegada.
REMOVER-TRAVA-PESADO (decisão do dono, 29/11, opção 1b): passado o teto, a tarefa pesada comum segue sem pegar a vez, com
um aviso que diz o motivo e a posição na fila; a sessão que acabou só sai da fila.
FILA-DE-VERDADE (E14.1511, ordem do dono 03/12: um por vez, os outros em fila): para o mutante e a suíte dirigida
(PELOS_ARGUMENTOS) o teto vencido recusa (exit 2, posição na fila, "tente de novo"), não libera; a espera continua pela vez.
E1.12 (v049): o prazo da espera se mede pelo relógio (`time.monotonic`), com MARGEM_S abaixo do timeout do hooks.json: a
recusa sai pelo hook, nunca pelo runtime que o mata e deixa o comando rodar sem a vez.
E900.1364 (v052, decisão do dono): as travas internas (as de `hook.trava` e `_maquina.trava`) se pegam aqui com prazo
(`as_travas`), o mesmo da fila; presas além dele por outro processo, a tarefa pesada é recusada, a comum também.
"""
import contextlib
import fcntl
import importlib.util
import io
import json
import os
import re
import signal
import stat
import sys
import time
from pathlib import Path

import _maquina
from _comum import (bloquear, controle, e_clone_do_forge, executar, git, gravar_json, ler_json, ler_trava, leituras, mensagem, registrar_sob_vigia,
                    sem_atribuicoes, separar_lancadores)

CASCAS = {"sh", "bash", "dash", "zsh"}
EVENTOS = {"PreToolUse", "PostToolUse", "PostToolUseFailure", "PermissionDenied"}
# Sem o par Post (permissão negada, outro hook bloqueou), a trava não prende as outras sessões por horas. Com o PID
# vivo ela vale até 1.200 s, acima da suíte em série (até 693 s, MAQ-I9); com o PID morto solta na hora. A espera na
# fila (ESPERA_S) não muda: o teto dela fica abaixo do timeout do PreToolUse, e quem passa dele segue com o aviso.
TRAVA_S = 1200
# Palavras que só lançam a ferramenta: `sudo`, `npx playwright`, `pnpm exec playwright`...
LANCADORES = {"sudo", "env", "time", "nice", "nohup", "exec", "command", "npx", "pnpx", "bunx", "uvx"}
GERENCIADORES = {"npm", "pnpm", "yarn", "bun", "uv", "poetry"}
SUBCOMANDOS_DE_LANCE = {"exec", "run", "dlx", "x"}
# E1.12 (A2 da segurança): opções que levam um argumento separado e não podem ser lidas como o script
OPCOES_COM_ARGUMENTO_DO_PYTHON = {"-W", "-X", "-Q", "--check-hash-based-pycs"}
OPCOES_LONGAS_COM_ARGUMENTO_DA_CASCA = {"--rcfile", "--init-file"}  # as curtas `o`/`O` são lidas em `texto_do_c`
# A suíte completa do Forge é tarefa pesada (R-TETO): o `.forge/` do clone é protegido e não traz esta lista.
# scripts/suite-paralela.py é a mesma suíte dividida em processos (D4), que o pre-push e o CI chamam.
# MAQ-A1b (C-5): a classe de PELOS_ARGUMENTOS depende dos argumentos; leves só nas formas de `leve_pelos_argumentos`.
PELOS_ARGUMENTOS = ("bin/forge-testes", "./bin/forge-testes", "bin/forge-mutante", "./bin/forge-mutante")
PESADOS_DO_FORGE = ["python3 -m unittest discover", "python -m unittest discover",
                    "python3 scripts/suite-paralela.py", "python scripts/suite-paralela.py",
                    "scripts/suite-paralela.py", "./scripts/suite-paralela.py", ".githooks/pre-push --suite",
                    *PELOS_ARGUMENTOS]


# Orkastery 5: espera na fila; vencido o teto, segue (REMOVER-TRAVA-PESADO). O timeout do PreToolUse do pesado em
# hooks.json fica acima deste teto.
ESPERA_S = 240
TIMEOUT_DO_HOOK_S = 300  # o `timeout` do PreToolUse do pesado em hooks.json (um teste amarra os dois)
MARGEM_S = 30  # o que sobra para a última volta e a saída do processo antes de o runtime matar o hook
NUCLEOS_POR_VAGA = 6  # só o `forge-status` mostra as vagas; a admissão é por `livre`
INTERVALO_S = 15  # O7: a admissão seguinte espera a carga assentar depois da anterior
PASSO_S = 0.5
FOLGA_DA_TRAVA_S = 5  # além do prazo da fila: a trava ocupada só por um instante na última volta não vira recusa
PRAZO_DO_POST_S = 7  # soltar a vez: abaixo do `timeout` de 10 s do Post e do PermissionDenied em hooks.json (há teste)
PASSO_DA_TRAVA_S = 0.05
SEM_VERSAO = 999999
VERSAO_DA_BRANCH = re.compile(r"(?:^|/)v(\d)(\d{2})(\d{1,2})?(?:\b|-)")


def espera_s():
    """O teto da espera: ESPERA_S, ou FORGE_PESADO_ESPERA_S (0 a ESPERA_S) para os testes."""
    try:
        return max(0, min(ESPERA_S, int(os.environ.get("FORGE_PESADO_ESPERA_S", ESPERA_S))))
    except ValueError:
        return ESPERA_S


def prazo_s():
    """O prazo da espera pelo relógio: `espera_s()`, nunca acima de TIMEOUT_DO_HOOK_S - MARGEM_S."""
    return min(espera_s(), TIMEOUT_DO_HOOK_S - MARGEM_S)


def fim_da_espera(hook):
    """O fim do prazo pelo relógio, contado uma vez por hook: as travas e a fila dividem o mesmo, não somam."""
    if not hasattr(hook, "fim_da_espera"):
        hook.fim_da_espera = time.monotonic() + prazo_s()
    return hook.fim_da_espera


def prender(f, fim):
    """Pega o flock de `f` até `fim` (relógio), com uma última tentativa nele; False se outro processo o segura."""
    while True:
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            if time.monotonic() >= fim:
                return False
        time.sleep(PASSO_DA_TRAVA_S)


@contextlib.contextmanager
def as_travas(hook, soltar=False):
    """E900.1364: os arquivos de `hook.trava` e `_maquina.trava`, nessa ordem, com prazo; presos além dele, `sem_a_trava`."""
    fim = time.monotonic() + PRAZO_DO_POST_S if soltar else fim_da_espera(hook) + FOLGA_DA_TRAVA_S
    with open(hook.run() / ".trava", "a", encoding="utf-8") as projeto, \
            open(_maquina.pasta() / ".trava", "a", encoding="utf-8") as maquina:
        for f in (projeto, maquina):
            if not prender(f, fim):
                sem_a_trava(hook, f.name, soltar)
        yield


def sem_a_trava(hook, caminho, soltar):
    """A trava não saiu no prazo: recusa (exit 2; no `--rodada`, SAIDA_SEM_VEZ). Ao soltar a vez o comando já rodou e não há
    o que recusar: avisa, registra e sai 0; a vez cai com o fim da sessão ou em TRAVA_S."""
    causa, onde = "trava interna da fila presa por outro processo", f" ({''.join(c for c in caminho if not controle(c))})"
    if soltar:
        registrar_sob_vigia(hook, TimeoutError(causa + onde), signal.setitimer)
        aviso = mensagem("R-TETO", f"aviso: a vez não foi solta e cai com o fim da sessão ou em {TRAVA_S // 60} min: {causa}", onde)
        print(json.dumps({"systemMessage": aviso}, ensure_ascii=False))
        sys.exit(0)
    if RODADA:
        print(mensagem("R-TETO", f"sem a vez: {causa}. Saída {CONTRATO.SAIDA_SEM_VEZ}: a rodada decide.", onde), file=sys.stderr)
        sys.exit(CONTRATO.SAIDA_SEM_VEZ)
    bloquear("R-TETO", f"sem a vez, a tarefa pesada não roda: {causa}; tente de novo.", onde)


def branch_de(pasta):
    """A branch da pasta pelo ponto único do git (`_comum.git`: sem GIT_* herdadas, com limite de tempo); falha, vazio."""
    codigo, saida = git(pasta, "rev-parse", "--abbrev-ref", "HEAD")
    return saida if codigo == 0 else ""


def prioridade(branch):
    """A versão da branch (`melhoria/v0442` -> 4402, `v0431` -> 4301): a menor é a versão em curso e passa na frente."""
    m = VERSAO_DA_BRANCH.search(branch)
    return int(m.group(1)) * 10000 + int(m.group(2)) * 100 + int(m.group(3) or 0) if m else SEM_VERSAO


def pasta_da_fila():
    """`pesado.fila/` na pasta da máquina; em link, levanta (segurança A4: a poda não apaga senha fora da pasta)."""
    pasta = _maquina.pasta() / "pesado.fila"
    if pasta.is_symlink():
        raise OSError(f"{pasta} é link")
    return pasta


def entrar_na_fila(pasta, prio, chave=""):
    """Cria e prende (flock) a senha `<prioridade>-<ns>-<pid>` com a `chave` do projeto dentro; devolve (caminho, arquivo aberto)."""
    pasta.mkdir(mode=0o700, exist_ok=True)
    caminho = pasta / f"{prio:06d}-{time.time_ns()}-{os.getpid()}"
    fd = os.open(caminho, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    f = os.fdopen(fd, "w", encoding="utf-8")  # noqa: SIM115 - fica aberto (e preso) enquanto espera
    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    f.write(chave)
    f.flush()
    return caminho, f


def abrir_senha(c):
    """O descritor da senha `c` só se ela é arquivo regular, sem seguir link nem esperar FIFO (segurança A4); senão None."""
    try:
        fd = os.open(c, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        return None
    return fd


def fila_viva(pasta):
    """As senhas vivas, em ordem (prioridade, chegada); a de processo morto (flock livre) sai."""
    vivas = []
    for c in sorted(pasta.glob("[0-9]*")):
        fd = abrir_senha(c)
        if fd is None:
            continue
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            c.unlink(missing_ok=True)
        except BlockingIOError:
            vivas.append(c)
        except OSError:
            continue
        finally:
            os.close(fd)
    return vivas


def chave_da_senha(c):
    """A chave do projeto gravada na senha; vazia se não se lê."""
    fd = abrir_senha(c)
    if fd is None:
        return ""
    with os.fdopen(fd, "rb") as f:
        return f.read(4096).decode("utf-8", "replace")


def frente_parada(vivas, agora, vez_na_fila=None):
    """Review A1 e A2: nenhuma senha à frente de `vez_na_fila` (sem ela, a fila toda) anda agora; anda a que é de projeto sem
    vez viva na máquina. A senha presa pela vez do próprio projeto não segura os outros projetos quando há vaga livre."""
    frente = vivas[:vivas.index(vez_na_fila)] if vez_na_fila in vivas else vivas
    vezes = _maquina.ler("pesado.json")
    return all(vez_viva(vezes.get(chave_da_senha(c)), agora) for c in frente)


def vagas():
    """Vagas que o `forge-status` mostra: 1 por NUCLEOS_POR_VAGA núcleos, no mínimo 1 (a admissão não usa mais)."""
    return max(1, (os.cpu_count() or 1) // NUCLEOS_POR_VAGA)


CARGA_MAXIMA = 0.75  # O7: load de 1 min por núcleo abaixo do qual a máquina está livre
FOLGA_GB = 4.0  # O7 (E1.590, decisão do dono 05/12 18:26, opção 1c): GB livres no total (memory.max menos memory.current) para admitir; o piso do projeto maior que isso vale


def livre(proc=None, vivas=0, nproc=None, piso=None):
    """O7-SEMAFORO-PESADO: a máquina admite uma tarefa pesada agora? Sim quando não há vez viva (`vivas` == 0: nunca morre
    de fome) ou quando load1/nproc < CARGA_MAXIMA e a memória livre >= max(piso, FOLGA_GB) (`piso`: o `piso_memoria_gb` do projeto, padrão 2 GB; a folga de 4 GB é no total, não somada ao piso). Medida que não dá (sem /proc, sem
    nproc) não admite com vez viva: espera, nunca falha. `proc` aponta para outra raiz de /proc (teste); lê por agentes.medir."""
    if vivas <= 0:
        return True
    import agentes  # tardio: agentes importa pesado (ciclo)
    carga, memoria, _ = agentes.medir(proc)
    nproc = agentes.nucleos() if nproc is None else nproc
    if carga is None or memoria is None or not nproc:
        return False
    return carga / nproc < CARGA_MAXIMA and memoria >= max(agentes.PISO_GB_PADRAO if piso is None else piso, FOLGA_GB)


def outras_vezes(hook, uso, agora, vezes=None):
    """MP4: as chaves das vezes vivas dos outros projetos na máquina (o critério de `ocupada`); `vezes`: o `pesado.json` já lido."""
    vezes = _maquina.ler("pesado.json") if vezes is None else vezes
    return [chave for chave, t in vezes.items() if chave != str(hook.run()) and ocupada(hook, t, uso, agora)]


def intervalo_s():
    """O intervalo entre admissões: INTERVALO_S, ou FORGE_PESADO_INTERVALO_S (>= 0) para os testes."""
    try:
        return max(0, int(os.environ.get("FORGE_PESADO_INTERVALO_S", INTERVALO_S)))
    except ValueError:
        return INTERVALO_S


def tem_folga(hook, uso, agora):
    """O7: a máquina admite outra tarefa pesada? Sem vez viva de outro projeto, sim; com vez, só se nenhuma foi admitida há menos de
    `intervalo_s` e `livre` (carga e memória, com o `piso_memoria_gb` do projeto) diz que sim."""
    vezes = _maquina.ler("pesado.json")  # uma leitura só: a vez solta entre duas leituras dava KeyError (QA e segurança A1)
    outras = outras_vezes(hook, uso, agora, vezes)
    if not outras:
        return True
    if any(0 <= agora - vezes[c].get("desde", -1e9) < intervalo_s() for c in outras):
        return False
    import agentes  # tardio: agentes importa pesado (ciclo)
    return livre(vivas=len(outras), piso=agentes.piso_de_memoria(hook.config()))


def marcar_na_maquina(hook, trava):
    """MP4: grava (`trava`) ou solta (None) a vez deste projeto no `pesado.json` da máquina; a de dono morto sai."""
    chave = str(hook.run())
    vezes = {c: t for c, t in _maquina.ler("pesado.json").items()
             if c != chave and isinstance(t, dict) and pid_vivo(t.get("pid"), t.get("inicio"))}
    _maquina.gravar("pesado.json", {**vezes, chave: trava} if trava else vezes)


def solta(trava, uso):
    """O Post deste uso solta a trava (e a sem `tool_use_id`)."""
    return isinstance(trava, dict) and (not uso or trava.get("tool_use_id") in (uso, None))


def ocupada(hook, trava, uso, agora):
    return isinstance(trava, dict) and trava.get("tool_use_id") != uso and not mesma_sessao(hook, trava) \
        and vez_viva(trava, agora, min(hook.expira_s(), TRAVA_S))


def vez_viva(trava, agora, teto=TRAVA_S):
    """Dono vivo e `desde` há menos de `teto`; `desde` no futuro não vale (segurança A2: a vez nunca venceria)."""
    return isinstance(trava, dict) and pid_vivo(trava.get("pid"), trava.get("inicio")) \
        and isinstance(trava.get("desde"), (int, float)) and 0 <= agora - trava["desde"] < teto


def pesados_da_raiz(hook, raiz):
    """`pesados` da config do projeto; no clone do Forge, mais os PESADOS_DO_FORGE."""
    lista = list(hook.config()["pesados"])
    return lista + PESADOS_DO_FORGE if e_clone_do_forge(raiz) else lista


def normalizar(texto):
    return " ".join(texto.split()).lower()


def pid_da_sessao():
    """PID do Claude Code que chamou o hook (pula uma casca intermediária, se houver)."""
    pid = os.getppid()
    try:
        if Path(f"/proc/{pid}/comm").read_text(encoding="utf-8").strip() in CASCAS:
            pid = int(Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()[1])
    except (OSError, ValueError, IndexError):
        pass
    return pid


def e_ancestral(pid):
    """O `pid` é ancestral deste processo (a sessão que lançou o comando); sem `/proc` legível, não."""
    atual = os.getpid()
    for _ in range(64):
        try:
            atual = int(Path(f"/proc/{atual}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            return False
        if atual == pid:
            return True
        if atual <= 1:
            return False
    return False


def processo(pid):
    """(estado, início em tiques desde o boot) do `/proc/<pid>/stat`, ou None se ele não se lê ou se o `/proc` é de outro
    namespace de pid (o do sandbox do Bash: lá o `/proc/<pid>` é de outro processo)."""
    try:
        if int(Path("/proc/self/stat").read_text(encoding="utf-8").split(" ", 1)[0]) != os.getpid():
            return None
        campos = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()
        return campos[0], int(campos[19])
    except (OSError, ValueError, IndexError):
        return None


def inicio_de(pid):
    return (processo(pid) or (None, None))[1]


def gravar_a_vez(hook, arquivo, dono, inicio, comando, agora, uso):
    trava = {"pid": dono, "inicio": inicio, "agente": hook.campo("agent_id"),
             "comando": " ".join(comando.split())[:120], "desde": agora, "tool_use_id": uso}
    gravar_json(arquivo, trava)
    marcar_na_maquina(hook, trava)


def pid_vivo(pid, inicio=None):
    """PROCESSO-ORFAO (v046): morto também o zumbi (`Z`, `X`, que o `kill -0` ainda acha) e o pid reaproveitado por outro
    processo depois que a sessão dona acabou (o início gravado na trava difere do atual). Sem `/proc`, como antes."""
    if not isinstance(pid, int) or pid <= 0:
        return False
    if os.name == "nt":
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        pass
    lido = processo(pid)
    if lido and lido[0] in ("Z", "X"):
        return False
    return not (lido and isinstance(inicio, int) and lido[1] != inicio)


def inicios(palavras):
    """Textos normalizados do comando simples a partir de cada ponto onde a ferramenta pode começar. B4 (v046): antes,
    os lançadores da tabela do `_comum` com as opções deles (`timeout -s KILL 60`, `nice -n 10`, `env -i -u X`), em cada
    leitura possível, somadas à leitura antiga (o padrão do projeto que começa por lançador, `nice make test`, segue
    pesado); a leitura que o `_comum` recusa (`LancadorDemais`, texto do `env -S` aberto) fica só com a antiga."""
    try:
        simples = [palavras] + [comando for comando, _ in separar_lancadores(palavras)]
    except ValueError:
        simples = [palavras]
    return [texto for comando in simples for texto in inicios_sem_lancador(comando)]


def texto_do_c(palavras, j):
    """O índice do texto de `bash -c "…"` a partir de `palavras[j]` (na caixa original: `-C` não é `-c`); None se a casca
    não roda texto. Lê as opções `-` e `+`, a curta junta (`-euc`; cada `o`/`O` leva um argumento: `-eo pipefail`, `+o
    posix`) e as longas com argumento; o texto é a primeira palavra que não é opção (ou a depois do `--`) já com o `c`."""
    c = False
    while j < len(palavras):
        p = palavras[j]
        if p == "--":
            return j + 1 if c and j + 1 < len(palavras) else None
        if len(p) < 2 or p[0] not in "-+":
            return j if c else None
        j += 1
        if p.startswith("--"):
            j += p in OPCOES_LONGAS_COM_ARGUMENTO_DA_CASCA
        else:
            c = c or (p[0] == "-" and "c" in p[1:])
            j += sum(letra in "oO" for letra in p[1:])
    return None


def inicios_sem_lancador(palavras):
    originais = sem_atribuicoes(list(palavras))  # a caixa original, do mesmo tamanho (mesma regex de atribuição): `-W` leva argumento e `-w` não existe (E1.12)
    palavras, saida, i = sem_atribuicoes([p.lower() for p in palavras]), [], 0
    while i < len(palavras):
        saida.append(" ".join(palavras[i:]))
        if palavras[i] in LANCADORES or re.match(r"^[a-z_][a-z0-9_]*=", palavras[i]):
            i += 1
        elif re.fullmatch(r"(?:.*/)?python[\d.]*", palavras[i]):  # E14.1511 C4: `python3 -I bin/forge-mutante x.json`
            j = i + 1
            while j < len(palavras) and palavras[j].startswith("-") and palavras[j] not in ("-c", "-m"):
                j += 2 if originais[j] in OPCOES_COM_ARGUMENTO_DO_PYTHON else 1  # `-W ignore`, `-X dev`
            saida.append(" ".join(palavras[j:]))
            break
        elif palavras[i] in CASCAS and (j := texto_do_c(originais, i + 1)) is not None:
            saida += [t for leitura in leituras(palavras[j]).partes for ps, _, _ in leitura for t in inicios(ps)]  # `bash -c "…"`
            break
        elif palavras[i] in GERENCIADORES and palavras[i + 1: i + 2] and palavras[i + 1] in SUBCOMANDOS_DE_LANCE:
            i += 2
        else:
            break
    return saida


def pede_opcao(argumento, opcao):
    """O argparse lê `argumento` como `opcao`: inteira, um prefixo dela (`--comp`) ou na forma `=` (`--verm=x`)."""
    nome = argumento.split("=", 1)[0]
    return len(nome) > 2 and opcao.startswith(nome)


# PESADO-VERSOES-FORA-DA-FILA (v0478 E64.1): lista fechada das opções do teste dirigido; qualquer outra (`--completa`,
# `--vermelho`, `--versoes`, a desconhecida e a interna `--executar`) pesa. Nenhuma começa por `--c` nem `--v`.
LEVES_DO_FORGE_TESTES = ("--base", "--listar", "--afetados", "--texto", "--registros", "--regerar")


def opcao_leve(argumento):
    """O separador `--`, o `-k` (inteiro ou `-k=x`) ou uma opção de LEVES_DO_FORGE_TESTES, inteira, prefixo ou `=`."""
    if argumento.split("=", 1)[0] in ("--", "-k"):
        return True
    return any(pede_opcao(argumento, o) for o in LEVES_DO_FORGE_TESTES)


def leve_pelos_argumentos(inicio, padrao):
    """O teste dirigido (os dois primeiros de PELOS_ARGUMENTOS) só com opções leves em qualquer posição (o que vem
    depois do `--` também é lido, para só apertar); o mutante só com `--listar` sozinho."""
    _, *argumentos = inicio.split()
    if padrao in PELOS_ARGUMENTOS[:2]:
        return all(opcao_leve(a) for a in argumentos if a.startswith("-"))
    return argumentos == ["--listar"]


def palavra_casa(palavra, molde):
    """B4 (v046): a palavra é a do padrão ou termina nela depois de uma pasta (`/x/bin/forge-mutante`, `./.githooks/…`)."""
    molde = molde.removeprefix("./")
    return palavra == molde or palavra.endswith("/" + molde)


def comeca_com(inicio, padrao):
    palavras, moldes = inicio.split(), padrao.split()
    return len(palavras) >= len(moldes) and all(map(palavra_casa, palavras, moldes))


def casa(inicio, padrao):
    if padrao in PELOS_ARGUMENTOS:
        pelo_path = padrao.removeprefix("./").removeprefix("bin/")  # E14.1511 C4: `forge-mutante x.json`, a forma do PATH
        return (comeca_com(inicio, padrao) or inicio.split()[:1] == [pelo_path]) and not leve_pelos_argumentos(inicio, padrao)
    return comeca_com(inicio, padrao)


def pesado(comando, padroes):
    """O comando tem um comando simples que começa com um dos padrões (citar a ferramenta não conta)."""
    texto = normalizar(comando)
    padroes = [normalizar(p) for p in padroes]
    if not any(all(m.rsplit("/", 1)[-1] in texto for m in p.split()) for p in padroes):
        return False  # pré-filtro barato: a maioria dos comandos para aqui
    # ADR 0013, tabela 2.4: pesado se qualquer leitura (a fiel e, se diferir, a da develop) for; se nenhuma fecha,
    # libera, como na develop (a trava de recurso fica aberta na dúvida).
    partes = [inicios(palavras) for leitura in leituras(comando).partes for palavras, _, _ in leitura]
    return any(casa(t, p) for inicio in partes for t in inicio for p in padroes)


def comando_vivo(padroes):
    """Algum processo da máquina roda um dos `padroes` (MAQ-C1). Só compara e devolve bool: o `cmdline` lido nunca é
    gravado, impresso nem posto em mensagem. Compara a partir do argv[0], do argv[0] sem pasta (`/usr/bin/python3`) e do
    argv[1] (o script do shebang: `python3 ./scripts/suite-paralela.py`). Limites aceitos, que abrem na dúvida como
    hoje: processo de outro namespace de pid, `/proc` ausente ou ilegível e script chamado por caminho absoluto no
    argv[1]. Padrão vazio é ignorado; lê até 4096 bytes por processo e para no primeiro casamento."""
    padroes = [p for p in map(normalizar, padroes) if p]
    if not padroes:
        return False
    try:
        pids = [d for d in os.listdir("/proc") if d.isdigit()]
    except OSError:
        return False
    for pid in pids:
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as arquivo:
                argv = arquivo.read(4096).decode("utf-8", errors="replace").split("\0")
        except OSError:
            continue
        for inicio in (argv, [os.path.basename(argv[0])] + argv[1:], argv[1:]):
            texto = normalizar(" ".join(inicio)) + " "
            if any(texto.startswith(p + " ") for p in padroes):
                return True
    return False


def mesma_sessao(hook, trava):
    """A trava é desta sessão e deste agente: a guarda serve entre sessões, worktrees e agentes."""
    return trava.get("pid") == pid_da_sessao() and trava.get("agente") == hook.campo("agent_id")


def principal(hook):
    if hook.campo("tool_name") != "Bash":
        return
    comando = hook.campo("tool_input", "command")
    evento = hook.campo("hook_event_name")
    if not isinstance(comando, str) or evento not in EVENTOS:
        return
    raiz = hook.projeto(hook.cwd(), clone_do_forge=True)
    # E1.1286: a rodada é pesada por declaração de quem chama (`--rodada`), também num projeto, cujos `pesados` não listam
    # o comando sintético; o PreToolUse/Post de verdade segue filtrado pelos `pesados`
    if not raiz or not (RODADA or pesado(comando, pesados_da_raiz(hook, raiz))):
        return
    uso = hook.campo("tool_use_id")
    with as_travas(hook, soltar=evento != "PreToolUse"):
        arquivo = hook.run() / "pesado.json"
        trava = ler_trava(arquivo)
        if RODADA and isinstance(trava, dict) and e_ancestral(trava.get("pid")) and vez_viva(trava, time.time()):
            return  # a vez é da sessão que lançou a rodada (o PreToolUse do mesmo comando a pegou): não espera por si mesma
        if evento != "PreToolUse":
            if solta(trava, uso):
                gravar_json(arquivo, None)  # `null`, não apaga: o arquivo negado ao Bash precisa existir (o runtime o criaria vazio)
            if solta(_maquina.ler("pesado.json").get(str(hook.run())), uso):
                marcar_na_maquina(hook, None)
            return
        agora = time.time()
        if not ocupada(hook, trava, uso, agora) and tem_folga(hook, uso, agora) \
                and frente_parada(fila_viva(pasta_da_fila()), agora):
            dono = pid_da_sessao()
            gravar_a_vez(hook, arquivo, dono, inicio_de(dono), comando, agora, uso)
            return
    esperar_na_fila(hook, arquivo, comando, uso)


def motivo(hook, trava, uso, agora):
    """Review A3: qual trava segura a vez; só a do projeto se apaga em `.forge/run/pesado.json`."""
    if ocupada(hook, trava, uso, agora):
        return f"tarefa pesada de outra sessão ou agente{descricao(trava, agora)}; se travou, apague .forge/run/pesado.json"
    if not tem_folga(hook, uso, agora):
        nomes = ", ".join(sorted(Path(c).parent.parent.name for c in outras_vezes(hook, uso, agora)))
        return f"máquina sem folga: carga ou memória no limite, ou admissão há menos de {intervalo_s()} s, com {nomes} (~/.forge/maquina/pesado.json)"
    return "senha à frente na fila da máquina que pode andar (~/.forge/maquina/pesado.fila/)"


def descricao(trava, agora):
    """` há N min (`comando`)` da trava de outra sessão; vazio se ela já não está lá."""
    try:
        return f" há {int((agora - trava['desde']) // 60)} min (`{str(trava.get('comando'))[:40]}`)"
    except (TypeError, KeyError, AttributeError):
        return ""


def esperar_na_fila(hook, arquivo, comando, uso):
    """Orkastery 5: ocupado, espera na fila até o prazo (relógio, `prazo_s`); vencido, o mutante e a suíte dirigida recusam
    (FILA-DE-VERDADE), o `--rodada` sai SAIDA_SEM_VEZ (E1.3299) e o resto segue sem a vez e avisa (REMOVER-TRAVA-PESADO,
    opção 1b). Trava interna presa: `as_travas` recusa."""
    branch = branch_de(hook.cwd())
    pasta = pasta_da_fila()
    senha, preso = entrar_na_fila(pasta, prioridade(branch), str(hook.run()))
    dono = pid_da_sessao()
    inicio = inicio_de(dono)  # lidos uma vez: a vez grava o dono já checado, não um pid relido depois da checagem
    try:
        fim = fim_da_espera(hook)  # E1.12: o relógio, não a conta de voltas (o flock e a carga alongam cada uma)
        while True:
            if pid_da_sessao() != dono:  # PROCESSO-ORFAO (v046): a sessão acabou; a senha sai da fila e a vez não é pega
                return
            with as_travas(hook):
                trava, agora = ler_trava(arquivo), time.time()
                vivas = fila_viva(pasta)
                if not ocupada(hook, trava, uso, agora) and tem_folga(hook, uso, agora) \
                        and frente_parada(vivas, agora, senha):
                    gravar_a_vez(hook, arquivo, dono, inicio, comando, agora, uso)
                    return
            restante = fim - time.monotonic()
            if restante <= 0:
                break
            time.sleep(min(PASSO_S, restante))
        if pesado(comando, PELOS_ARGUMENTOS):  # FILA-DE-VERDADE: o mutante e a suíte dirigida não passam sem a vez
            bloquear("R-TETO", f"na fila, posição {vivas.index(senha) + 1} de {len(vivas)} após {prazo_s()} s: "
                               f"{motivo(hook, trava, uso, agora)}; tente de novo.")
        fila = f"após {prazo_s()} s, posição {vivas.index(senha) + 1} de {len(vivas)} na fila: {motivo(hook, trava, uso, agora)}."
        if RODADA:  # E1.3299: a rodada sabe que ficou sem a vez (não o 0 da vez pega); quem a pediu decide (E1.358)
            print(mensagem("R-TETO", f"sem a vez {fila} Saída {CONTRATO.SAIDA_SEM_VEZ}: a rodada decide."), file=sys.stderr)
            sys.exit(CONTRATO.SAIDA_SEM_VEZ)
        aviso = mensagem("R-TETO", f"aviso: segue sem a vez {fila}")
        print(aviso, file=sys.stderr)
        print(json.dumps({"systemMessage": aviso}, ensure_ascii=False))  # o aviso ao usuário, como o do `agentes`
    finally:
        preso.close()
        senha.unlink(missing_ok=True)


def evento_da_rodada(cwd):
    """O7-SEMAFORO-PESADO (E14.1425): o PreToolUse que a rodada pesada de agente ou de portão (a suíte dirigida,
    forge-mutante) pede com `--rodada`; a vez fica com o processo que chamou. Vale num projeto e no clone do Forge, pela pasta
    do `cwd`: o comando sintético não passa pelo filtro dos `pesados` (E1.1286). None (não pede) com a pasta da máquina não gravável (sandbox do Bash, ADR 0009)."""
    maq = Path(os.environ.get("FORGE_MAQUINA") or Path.home() / ".forge" / "maquina")
    try:
        maq.mkdir(mode=0o700, parents=True, exist_ok=True)
        gravavel = os.access(maq, os.W_OK)
    except OSError:
        gravavel = False
    if not gravavel:
        return None
    return json.dumps({"tool_name": "Bash", "hook_event_name": "PreToolUse", "tool_use_id": f"rodada-{os.getppid()}",
                       "tool_input": {"command": ".githooks/pre-push --suite"}, "cwd": cwd})


def contrato_da_rodada():
    """E1.3299: as saídas do `--rodada` vêm de `bin/forge_semaforo.py`, o módulo que o cliente lê; o hook e o cliente são do
    mesmo plugin (R1 do desenho). Sem o módulo ou sem uma das saídas nele (E1.3553), o `--rodada` falha antes de pedir a vez
    (rc 1: o cliente lê "sem_vez")."""
    spec = importlib.util.spec_from_file_location("forge_semaforo", Path(__file__).resolve().parent.parent / "bin" / "forge_semaforo.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    faltam = [nome for nome in ("SAIDA_VEZ", "SAIDA_SANDBOX", "SAIDA_SEM_VEZ") if not hasattr(modulo, nome)]
    if faltam:
        sys.exit(f"pesado: contrato do --rodada sem {', '.join(faltam)} em bin/forge_semaforo.py")
    return modulo


def principal_da_rodada(hook):
    """E1.3553: no `--rodada`, o erro interno sai SAIDA_SEM_VEZ; o `executar` o liberaria com o 0 da vez pega (ADR 0003, que
    segue valendo no hook comum)."""
    try:
        principal(hook)
    except Exception as erro:  # noqa: BLE001 - qualquer falha é "sem a vez"; a causa fica no erros.log
        registrar_sob_vigia(hook, erro, signal.setitimer)  # como no `executar`: o registro que não termina não segura a rodada
        try:
            print(mensagem("R-TETO", f"sem a vez: erro interno ({type(erro).__name__}), veja .forge/run/erros.log. "
                                     f"Saída {CONTRATO.SAIDA_SEM_VEZ}: a rodada decide."), file=sys.stderr)
        except Exception:  # noqa: BLE001 - o aviso que não grava não volta ao `executar`, que liberaria
            pass
        sys.exit(CONTRATO.SAIDA_SEM_VEZ)


RODADA = sys.argv[1:] == ["--rodada"]
CONTRATO = contrato_da_rodada() if RODADA else None  # o `forge_semaforo` só no `--rodada`; sem ele, rc 1 antes da vez

if __name__ == "__main__":
    if RODADA:
        if (evento := evento_da_rodada(os.getcwd())) is None:  # E14.1511 C3: rc 3 e a causa, não 0 mudo
            print("pesado: semáforo indisponível no sandbox (pasta da máquina não grava): a vez é do PreToolUse da chamada externa; "
                  "confira `forge-pesado status` antes de rodar", file=sys.stderr)
            sys.exit(CONTRATO.SAIDA_SANDBOX)
        sys.stdin = io.StringIO(evento)
    executar("pesado", principal_da_rodada if RODADA else principal, clone_do_forge=True)  # sem vigia de prazo: a espera se mede pelo relógio (prazo_s) e recusa ou segue antes do timeout
