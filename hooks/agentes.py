#!/usr/bin/env python3
"""Forge: teto de agentes, relançamento duplicado (ADR 0003, R-TETO), brief selado do especialista e forma da mensagem ao conferente (R-BRIEF).

P1 (0.43.1) e D2 (0.44.0): todo disparo (fora o conferente e os tipos só de leitura de `TIPOS_SO_DE_LEITURA`: Explore, Plan,
claude-code-guide, web-fetch, que a conformidade põe no papel só de leitura `leitura`) exige no prompt o caminho de um brief em docs/briefs/ com selo no
`## Histórico` do pedido (`- <data> <hora>: brief selado docs/briefs/<nome>.md <sha256>`, gravado só pelo `forge-check brief selar`)
e com o sha256 de agora; sem isso, bloqueia (falha fechada). O conferente é opcional e segue com a forma e o hash da mensagem.
D3 (0.44.0): com o selo em dia, o hook reconfere os campos calculados do brief (`forge-check`, `brief_vencido`) e, se a base andou
ou as decisões do pedido mudaram, só avisa (`systemMessage` e stderr, código 0); nunca barra por isso.
HOOK-AGENTE-PEDIDO-GRANDE (v0481, E50.1): esse recálculo pergunta ao git em lote (`GitEmLote`), com as mesmas respostas, e
cabe no prazo de 8 s com centenas de linhas `conferida` no pedido.

O teto é adaptativo (nproc, load de 1 min e memória lidos de /proc; fallback 3) e `teto_agentes` em
.forge/config.json o fixa; `teto_maximo` limita o adaptativo. No clone do Forge, a conformidade barra a escrita nesse arquivo
da raiz da sessão para todo papel (CONFIG-TETO-SEM-GUARDA, v0478), e o hook lê o dessa raiz, não o da
worktree da pasta corrente (A1 da segurança, `pasta_da_config`): o agente não sobe o próprio teto.
PreToolUse (Agent/Task): bloqueia qualquer disparo com MemAvailable <= o piso de memória (padrão 2 GB; `piso_memoria_gb` em
.forge/config.json o muda), sem trava por load (R-TETO, decisão do dono R-TETO-DISPONIBILIDADE de 2026-11-06 14:26);
bloqueia também se já há o teto de agentes ativos ou um ativo com o mesmo tipo e descrição;
senão reserva a vaga. `FORGE_CARGA_LIVRE=1` no ambiente do processo (só o dono) pula só a trava de memória
(teto e duplicado seguem; o uso fica no erros.log), só com um projeto ativo (MP5). SubagentStart confirma a reserva com o agent_id; SubagentStop libera a vaga.
Estado em .forge/run/agentes.json; no clone do Forge e nas worktrees dele (onde `.forge` é um arquivo, não uma pasta),
em <diretório comum do git>/forge/run/agentes.json: protegido pela conformidade nas sessões de projeto e, no clone, para todo
papel (AGENTES-JSON-SEM-GUARDA, v0478: a `GuardaDaProva` deixa valer a recusa de `.git/forge/`); `hooks_desligados` não vale no clone. Registros expiram (reserva sem início: 5 min; agente: expiracao_horas).
O registro leva o PID da sessão do Claude Code, o namespace de PID e o session_id: com a sessão morta (PID inexistente, no mesmo
namespace) a vaga sai na hora, sem esperar o prazo. Qualquer dúvida (tipo, faixa, namespace, erro) mantém o registro.
I-241 (v049): o registro de outro namespace (container recriado) sai quando a `vida` dele, regravada a cada evento do hook no
namespace dono, passou de meia hora; no sandbox do Bash (o `/proc` de fora) não sai.
AG-1a (E10): a reserva grava em `branches` as `Branch:` do cabeçalho dos briefs citados no prompt.
Z10 (0.43.2, AG-1b): uma delegação de escrita vigente por branch (R-TETO). A reserva grava também em `escrita` as branches dos briefs
de escrita (`Etapa:` fora de review, seguranca e qa; sem `Etapa:`, escrita); a segunda delegação de escrita numa branch que outra
reserva vigente escreve é recusada até o SubagentStop dela (ou o prazo). Só passa o brief que traz no próprio arquivo
`paralelo na mesma branch: <motivo>` (10 caracteres ou mais). Registro antigo, sem `escrita`, ocupa todas as `branches` dele.
AG-1a (E10): a reserva grava em `branches` as `Branch:` do cabeçalho dos briefs citados no prompt (só registro, sem recusa).
RN-6 (0.43.3): cada recusa do R-TETO (memória, teto, duplicado e, desde a v049 E1.2117, a branch ocupada da Z10, `motivo=branch`,
sem o nome da branch) deixa uma linha em `recusas.log`, na pasta do estado (`registrar_recusa`, que o hook `pesado` também pode
chamar); o `forge-check metricas` mede por ela a espera por portão.
RITMO (0.45.7, E3): `ritmo` em .forge/config.json (`forge ritmo <valor>`). `econômico` limita o teto a 1 agente por vez;
`equilibrado` (padrão, também para valor ausente ou inválido) e `acelerado` ficam no teto de sempre. Nenhum ritmo afrouxa
o piso de memória, o duplicado nem a trava `pesado` (tarefa pesada segue uma por vez em qualquer ritmo).
TRAVA-AGENTE-MORTO (0.45.7, E23.60; parecer de segurança da E23.46, C1 a C12): o registro da sessão atual sai na hora, sem o
prazo, só com a notificação terminal do próprio Claude Code no transcript da sessão-mãe (`Liberacao`): cabeçalho lido por
regex ancorada (task-id, tool-use-id igual ao `toolUseId` do `subagents/agent-<id>.meta.json`, status failed, completed ou
killed, carimbo depois do `desde`), do fim do transcript com teto de bytes e de tempo. Não há liberação manual, por mtime nem
por silêncio: agente vivo sem resposta para com o TaskStop e sai pela notificação `killed`. O registro de escrita só sai com a
trava `pesado` livre. Cada liberação vai ao `liberacoes.log` e deixa uma lápide: retomar o id (`SendMessage`) é recusado
enquanto houver relançamento vigente na mesma branch ou com a mesma descrição.
AGENTE-PRESO-SEM-BAIXA (v048 E12.2): vale também a notificação do meio do turno (anexo `queued_command`, `nota_na_fila`), e
`agentes.py --limpar` (`limpar`) aplica as mesmas provas sob demanda, sessão a sessão do registro.
HOOK-ESTADO-ILEGIVEL-LIBERA (v047, E1.138): estado ilegível nunca vira lista vazia. O `agentes.json` que existe e não é o registro
(`ler_estado`: JSON inválido ou vazio, raiz que não é objeto, `agentes`, `lapides` ou `interrompidos` que não é lista, link, pasta ou outro tipo,
erro de leitura, mais de 1 MiB), o erro ao fixar a pasta do estado do clone e o `.forge/config.json` ilegível recusam o disparo
e a retomada com R-TETO; `SubagentStart` e `SubagentStop` saem com 0. Nenhum evento regrava o arquivo ilegível; o erro vai ao
erros.log. O R-BRIEF segue antes e independente.
H2-AUTOR-FICA-ATE-O-MERGE (v047, E2.10): o `SubagentStop` de um agente de escrita grava em `autores` o id dele e as branches que
escrevia. Um disparo de escrita numa dessas branches, dentro de expiracao_horas, avisa (R-TETO, código 0) que o autor pode ser
retomado por `SendMessage`; o aviso some se o id tem lápide (liberado como morto: a desistência registrada), se está ativo ou se
passou do prazo. Nunca recusa: `autores` ilegível vale vazio.
H2-RESERVA-DA-RETOMADA-PRAZO (v0478, E87.1): o prazo de cada registro sai de `prazo_do_registro` (expiração e hora da recusa);
o retomado cujo `SubagentStart` chega depois de RESERVA_S reserva de novo as branches do id dele em `autores`.
H2-RETOMADO-CONFLITO (v0478, E92.1): ele mantém todas as branches, mesmo a que outra reserva de escrita viva tomou; o conflito vai ao erros.log.
MP3 (diretriz 35, dono 17/11 21:11): com um projeto ativo na máquina (registro do MP2, `_maquina`), o teto de sempre. Com dois ou
mais, depois do teto do projeto (`teto_agentes` fixo vira só o máximo dele), a parte garantida de cada um sai do total da máquina
(TETO-MAQUINA-PELA-MEMORIA, v049: a soma dos `teto_agentes` dos ativos, sob a trava de memória; sem a medida de memória ou
sem `teto_agentes` num deles, o teto adaptativo de antes) dividido pelos pesos (`peso` em .forge/config.json, padrão 1); a vaga
parada de um vai a outro, e o dono da vaga que achou a máquina cheia tem a próxima, antes de um disparo novo de quem está acima da parte (sem interromper agente). O uso de cada
projeto fica em `~/.forge/maquina/agentes.json`, pela pasta da cópia principal (`_maquina.identidade`, a mesma do registro); projeto
que fecha ou para de bater sai da conta na hora. Registro ilegível recusa e nomeia o arquivo, que o usuário pode apagar.
AGENTE-ENCERRA-NA-ENTREGA (v048 E14.849, dono 1c de 30/11): no disparo, o agente de escrita cuja entrega foi conferida passa a parado
(`encerrar_conferidos`: sai dos ativos e vai a `autores` com o id, a sessão e a conferida); o aviso de retomada pede o mesmo agente
pelo histórico na volta, e cala com o autor de outra sessão (o histórico se perdeu: agente novo com a mesma tarefa).
"""
import contextlib
import hashlib
import importlib.util
import json
import math
import os
import re
import stat
import subprocess
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from _comum import (LIMITE_LOG, RESERVA, Aviso, Hook, bloquear, diretorio_comum, e_clone_do_forge, executar, forge_check,
                    gravar_json, ler_json, ler_projetos_ativos, ler_trava, mensagem, raiz_declarada)
import _maquina
from _json_raso import TETO_ANINHAMENTO, fundo_demais
from pesado import CASCAS, TRAVA_S, pid_da_sessao, pid_vivo

FERRAMENTAS = {"Agent", "Task"}
RETOMADA = "SendMessage"  # C8: retomar um agente pelo id
EVENTOS = {"PreToolUse", "SubagentStart", "SubagentStop"}
RESERVA_S = 300  # a reserva sem SubagentStart (lançamento negado ou falho) não prende a vaga por horas


GB_KB = 1024 * 1024
PISO_GB_PADRAO = 2.0  # R-TETO-DISPONIBILIDADE (dono, 2026-11-06 14:26): só o piso de memória disponível; o load não trava


def limites_do_cgroup(simulado=False):
    """E14.1478: (GB livres no limite, GB do limite, CPUs) do container, de bin/forge_apoio_testes.py (carregado pelo arquivo);
    sem o módulo ou sem cgroup, tudo None e vale o nó. Com /proc simulado (testes) o cgroup real não entra, só o FORGE_CGROUP."""
    if simulado and not os.environ.get("FORGE_CGROUP"):
        return None, None, None
    try:
        spec = importlib.util.spec_from_file_location("forge_apoio_testes", Path(__file__).resolve().parent.parent / "bin" / "forge_apoio_testes.py")
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        return modulo.limites_do_cgroup()
    except (OSError, ImportError, AttributeError, SyntaxError):
        return None, None, None


def nucleos():
    """nproc: os.sched_getaffinity(0) (respeita afinidade e cpuset) quando existir, senão os.cpu_count();
    FORGE_NPROC o substitui (usado nos testes). None se não der."""
    try:
        if hasattr(os, "sched_getaffinity"):
            padrao = len(os.sched_getaffinity(0))
        else:
            padrao = os.cpu_count() or 0
        return int(os.environ.get("FORGE_NPROC") or min(padrao, limites_do_cgroup(bool(os.environ.get("FORGE_PROC")))[2] or padrao) or 0) or None
    except (ValueError, OSError):
        return None


_THROTTLED = []  # E1.272: o nr_throttled da leitura anterior de cpu.stat neste processo; entre processos vale o arquivo CPU_ARQUIVO
_AVISADO = []
CPU_ARQUIVO = "cpu-anterior.json"  # na pasta da máquina: {"nr": nr_throttled, "t": hora}; cada hook é um processo novo
CPU_VALIDADE_S = 60  # leitura gravada mais velha que isso não serve de base
CPU_INTERVALO_S = 1.0  # E1.1219: sem base, a espera entre os dois instantes de cpu.stat no próprio processo


def nr_throttled():
    """O nr_throttled de cpu.stat do cgroup v2 (FORGE_CGROUP aponta outra raiz); erro de leitura ou de forma sobe."""
    linhas = (Path(os.environ.get("FORGE_CGROUP") or "/sys/fs/cgroup") / "cpu.stat").read_text(encoding="utf-8").splitlines()
    return {l.split()[0]: int(l.split()[1]) for l in linhas if len(l.split()) == 2}["nr_throttled"]


def aperto_da_cpu(simulado=False):
    """E1.272: True se o container foi estrangulado (nr_throttled de cpu.stat subiu) desde a leitura anterior, False se não; a
    leitura anterior é a deste processo ou, em processo novo, a gravada na pasta da máquina há menos de CPU_VALIDADE_S; sem
    nenhuma (E1.1219: não a razão nr_throttled/nr_periods acumulada desde o início do cgroup, que fica alta para sempre), dois
    instantes no próprio processo, CPU_INTERVALO_S um do outro. None sem cgroup v2 legível ou sem nr_throttled em qualquer dos
    instantes (carga não medida, nunca 0). FORGE_CGROUP aponta outra raiz (testes)."""
    if simulado and not os.environ.get("FORGE_CGROUP"):
        return None
    try:
        atual = nr_throttled()
    except (OSError, ValueError, IndexError, KeyError):
        return None
    agora = time.time()
    antes = (_THROTTLED or [None])[0]
    if antes is None:
        gravado = _maquina.ler(CPU_ARQUIVO)
        if isinstance(gravado.get("nr"), int) and isinstance(gravado.get("t"), (int, float)) and 0 <= agora - gravado["t"] < CPU_VALIDADE_S:
            antes = gravado["nr"]
    if antes is None:
        time.sleep(CPU_INTERVALO_S)
        try:
            antes, atual = atual, nr_throttled()
        except (OSError, ValueError, IndexError, KeyError):
            return None
        agora = time.time()
    _THROTTLED[:] = [atual]
    try:
        _maquina.gravar(CPU_ARQUIVO, {"nr": atual, "t": agora})
    except OSError:
        pass
    return atual > antes


def medir(proc=None):
    """(carga, GB disponíveis, GB totais). E1.272, com cgroup v2 legível (memory.max numérico): memória é memory.max menos o uso e a
    carga é o aperto de cpu.stat (nproc inteiro se estrangulou, 0 se não; sem cpu.stat legível, None e um aviso de uma linha: não
    medida, nunca 0), sem ler o load de /proc. FORGE_CGROUP só aperta: a memória nunca passa do MemAvailable de /proc. Sem cgroup,
    o load de 1 min e o MemAvailable de /proc (None onde não der) e um aviso de uma linha. FORGE_PROC aponta outra raiz (testes)."""
    proc = Path(proc or os.environ.get("FORGE_PROC") or "/proc")
    simulado = proc != Path("/proc")
    livre, teto, cpus = limites_do_cgroup(simulado)
    if livre is not None:
        apertou = aperto_da_cpu(simulado)
        if os.environ.get("FORGE_CGROUP"):
            try:
                linhas = (proc / "meminfo").read_text(encoding="utf-8").splitlines()
                livre = min(livre, int(next(l for l in linhas if l.startswith("MemAvailable:")).split()[1]) / GB_KB)
            except (OSError, ValueError, IndexError, StopIteration):
                pass
        if apertou is None:
            if not _AVISADO:
                _AVISADO.append(1)
                print("forge: aviso: sem nr_throttled legível em cpu.stat do cgroup, a carga de CPU não é medida", file=sys.stderr)
            return None, livre, teto
        return (float(cpus or nucleos() or 1) if apertou else 0.0), livre, teto
    if not simulado and not _AVISADO:
        _AVISADO.append(1)
        print("forge: aviso: sem cgroup v2 legível, a medida é a do servidor (/proc)", file=sys.stderr)
    try:
        carga = float((proc / "loadavg").read_text(encoding="utf-8").split()[0])
    except (OSError, ValueError, IndexError):
        carga = None
    memoria = total = None
    try:
        linhas = (proc / "meminfo").read_text(encoding="utf-8").splitlines()
        memoria = int(next(l for l in linhas if l.startswith("MemAvailable:")).split()[1]) / GB_KB
        total = int(next(l for l in linhas if l.startswith("MemTotal:")).split()[1]) / GB_KB
    except (OSError, ValueError, IndexError, StopIteration):
        memoria = total = None
    return carga, memoria, total


def piso_de_memoria(config=None):
    """GB de MemAvailable abaixo (ou igual) dos quais nenhum agente sai: `piso_memoria_gb` de .forge/config.json, número positivo;
    ausente ou inválido (booleano, texto, zero ou negativo), o padrão de 2 GB (R-TETO-DISPONIBILIDADE)."""
    valor = (config or {}).get("piso_memoria_gb")
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not valor > 0:
        return PISO_GB_PADRAO
    return float(valor)


def carga_alta(carga, memoria, total, nproc, piso=PISO_GB_PADRAO):
    """R-TETO (R-TETO-DISPONIBILIDADE, 2026-11-06): MemAvailable <= `piso` GB. O load de 1 min e o nproc não travam mais (ficam na
    assinatura para quem já chama). Sem a medida de memória (None), nunca é carga alta."""
    if memoria is None:
        return False
    return memoria <= piso


def teto_adaptativo(carga, memoria, total, nproc):
    """R-TETO: teto absoluto de nproc agentes ao mesmo tempo; a carga alta é outra trava (carga_alta) e
    vale antes dele. Sem medida (None), o padrão de 3, nunca acima de nproc quando ele é conhecido."""
    if None in (carga, memoria, total, nproc):
        padrao = RESERVA["teto_agentes"]
        return min(padrao, nproc) if nproc else padrao
    return nproc


RITMOS = ("econômico", "equilibrado", "acelerado")
RITMO_PADRAO = "equilibrado"
TETO_DO_RITMO = {"econômico": 1}  # E3 (0.45.7): só o econômico muda o teto; o acelerado não passa do teto de sempre (R-TETO)


APELIDOS_DO_RITMO = {"economico": "econômico"}  # sem acento também vale (o `forge ritmo` aceita o mesmo)


def ritmo_valido(valor):
    """O ritmo canônico de `valor` (caixa não conta; `economico` vale `econômico`), ou None."""
    if not isinstance(valor, str):
        return None
    chave = valor.strip().lower()
    chave = APELIDOS_DO_RITMO.get(chave, chave)
    return chave if chave in RITMOS else None


def pasta_da_config(hook):
    """A1 da segurança (v0478): no clone do Forge, a configuração (teto, piso, ritmo, peso) vem da raiz da sessão, o
    `.forge/config.json` que a conformidade guarda; o da pasta corrente, que um subagente escreve, não vale. Basta a sessão
    no clone (volta 2, S9): a pasta corrente vira projeto com um `.forge/versao` que o subagente grava na worktree."""
    declarada = raiz_declarada()
    if declarada is None or os.path.realpath(declarada) == os.path.realpath(hook.raiz):
        return hook.raiz  # a mesma pasta: nada a decidir (e o erro de `e_clone_do_forge` fica com quem fixa o estado, C7)
    return declarada if e_clone_do_forge(declarada) else hook.raiz


def ler_config(hook):
    """`hook.config()` lido de `pasta_da_config`; o `hook.raiz` (estado e briefs) não muda. O cache sai antes da troca
    (A1 da volta 2): o `hook.projeto` já pode ter lido o config da worktree, e o cache que fica é o da raiz lida."""
    raiz, hook.raiz, hook._config = hook.raiz, pasta_da_config(hook), None
    try:
        return hook.config()
    finally:
        hook.raiz = raiz


def ritmo_do_projeto(config):
    """O ritmo do `config` que o hook já leu (`ler_config`); ausente ou inválido, o padrão `equilibrado` (dono, 12/11 11:06).
    Não abre o arquivo de novo (TETO-RITMO-LEITURA-DUPLA, v049): sem espera de FIFO, e o `econômico` escrito num config em
    link ou grande segue em 1 agente (segurança G1). O config que não se lê já recusou o disparo (`CONFIG_ILEGIVEL`)."""
    return ritmo_valido(config.get("ritmo")) or RITMO_PADRAO


def calcular_teto(config, proc=None, ritmo=RITMO_PADRAO):
    """(teto, explicação para a mensagem). `teto_agentes` fixo sobrepõe o adaptativo; `teto_maximo` limita
    os dois; o ritmo `econômico` limita tudo a 1 (hook e forge-check usam esta função)."""
    maximo = config.get("teto_maximo")
    if config.get("teto_agentes"):
        teto, origem = config["teto_agentes"], "fixo em .forge/config.json: teto_agentes"
    else:
        carga, memoria, total = medir(proc)
        nproc = nucleos()
        teto = teto_adaptativo(carga, memoria, total, nproc)
        origem = f"adaptativo sem leitura de /proc: padrão {teto}" if None in (carga, memoria, total, nproc) \
            else f"adaptativo: load {carga:.1f} de {nproc} núcleos, {memoria:.1f} GB disponíveis"
    limitado = bool(maximo) and teto > maximo
    if limitado:
        teto = maximo
    origem += f", limitado por teto_maximo {maximo}" if limitado else ""
    if ritmo in TETO_DO_RITMO and teto > TETO_DO_RITMO[ritmo]:
        teto = TETO_DO_RITMO[ritmo]
        origem += f", ritmo {ritmo}: {teto} agente por vez (`forge ritmo equilibrado` muda)"
    return teto, origem


def teto_configurado(pasta):
    """TETO-MAQUINA-PELA-MEMORIA (v049, dono 09/12 08:08): o teto do projeto da `pasta` com `teto_agentes` no .forge/config.json,
    como o hook dele o calcula (`teto_maximo` e `ritmo` limitam); None sem `teto_agentes`, com config ilegível ou teto fora da
    forma (não inteiro positivo): aí a máquina fica no total de antes. O config é de outro projeto e se lê sob a trava da
    máquina: só arquivo regular, sem link nem FIFO, até `_maquina.TETO_DE_BYTES` (segurança A1 do PR 1363), numa
    abertura só: o `ritmo` sai do mesmo dict (segurança A2)."""
    try:
        config = json.loads(_maquina.ler_regular(Path(pasta) / ".forge" / "config.json", _maquina.TETO_DE_BYTES))
        ritmo = ritmo_valido(config.get("ritmo")) or RITMO_PADRAO  # A2 da segurança: do dict lido, sem reabrir o arquivo
        teto = calcular_teto(config, ritmo=ritmo)[0] if config.get("teto_agentes") else None
    except (OSError, ValueError, TypeError, AttributeError, RecursionError):  # A1 da segurança: link, FIFO, grande, fundo
        return None
    return teto if type(teto) is int and teto > 0 else None


USO_DA_MAQUINA = "agentes.json"  # MP3: {pasta do projeto: {"uso", "peso", "espera"}} na pasta da máquina (`_maquina`)
PESO_MAXIMO = 10  # `peso` em .forge/config.json, de 0 (exclusive) a 10; fora disso, 1


class Ilegivel(ValueError):
    """MP3: arquivo `nome` da pasta da máquina ilegível ou fora da forma; a recusa o nomeia (segurança A3)."""

    def __init__(self, nome):
        super().__init__(f"{_maquina.PASTA}/{nome}")


def ler_da_maquina(nome):
    """MP3: o objeto `nome` da pasta da máquina; sem o arquivo, {}; ilegível ou fora da forma, levanta (falha fechada)."""
    try:
        dados = json.loads(_maquina.ler_regular(_maquina.pasta() / nome, _maquina.TETO_DE_BYTES))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, RecursionError) as erro:
        raise Ilegivel(nome) from erro
    if not isinstance(dados, dict):
        raise Ilegivel(nome)
    return dados


def projetos_ativos(proprio, agora):
    """MP3: as pastas dos projetos com sessão viva no registro do MP2, mais a própria; o que fecha ou para de bater sai na hora."""
    sessoes = ler_da_maquina(_maquina.ATIVOS).get("sessoes", {})
    if not isinstance(sessoes, dict):
        raise Ilegivel(_maquina.ATIVOS)
    vivas = _maquina.vivas(sessoes, agora, pid_vivo).values()
    return {s["pasta"] for s in vivas if isinstance(s.get("pasta"), str)} | {proprio}


def peso_valido(valor):
    return float(valor) if isinstance(valor, (int, float)) and not isinstance(valor, bool) and 0 < valor <= PESO_MAXIMO else 1.0


def uso_de(entrada):
    """(uso, peso, espera) da entrada de um projeto no USO_DA_MAQUINA; fora da forma, levanta (falha fechada)."""
    if not isinstance(entrada, dict):
        raise Ilegivel(USO_DA_MAQUINA)
    uso, espera = entrada.get("uso", 0), entrada.get("espera")
    if isinstance(uso, bool) or not isinstance(uso, int) or uso < 0 or not (espera is None or isinstance(espera, (int, float))):
        raise Ilegivel(USO_DA_MAQUINA)
    return uso, peso_valido(entrada.get("peso")), espera


class Maquina:
    """MP3 (diretriz 35, dono 17/11 21:11): com um projeto ativo, o teto de sempre; com dois ou mais, cada um tem a parte
    garantida (`total` x peso ÷ soma dos pesos, no mínimo 1), a vaga parada de um vai a outro, e quem está dentro da
    parte e achou a máquina cheia deixa `espera`: até RESERVA_S, o disparo novo de quem está acima da parte é recusado."""

    def __init__(self, hook, agora):
        (self.nome, self.proprio), self.agora, self.pasta = _maquina.identidade(hook), agora, pasta_da_config(hook)
        try:
            dados = json.loads((Path(self.pasta) / ".forge" / "config.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            dados = {}
        self.peso = peso_valido(dados.get("peso") if isinstance(dados, dict) else None)

    def gravar(self, usos, ativos, uso, espera):
        outros = {p: e for p, e in usos.items() if p in ativos and p != self.proprio}  # quem fechou devolve a parte
        _maquina.gravar(USO_DA_MAQUINA, {**outros, self.proprio: {"uso": uso, "peso": self.peso, "espera": espera}})

    def anotar(self, uso):
        """O uso deste projeto depois do evento, mantida a espera dele."""
        with _maquina.trava():
            usos = ler_da_maquina(USO_DA_MAQUINA)
            self.gravar(usos, projetos_ativos(self.proprio, self.agora), uso, uso_de(usos.get(self.proprio, {}))[2])

    def recusa(self, meu, total, teto_de=None):
        """None se o disparo cabe (e o uso já sai anotado com ele), ou o texto da recusa com a parte e o uso. Com `teto_de`
        (TETO-MAQUINA-PELA-MEMORIA), o total é a soma do `teto_de` deste projeto e de cada outro ativo, se todos o têm."""
        with _maquina.trava():
            ativos, usos = projetos_ativos(self.proprio, self.agora), ler_da_maquina(USO_DA_MAQUINA)
            outros = {p: uso_de(usos.get(p, {})) for p in ativos - {self.proprio}}
            tetos = [teto_de(p) for p in (self.pasta, *sorted(outros))] if teto_de else [None]
            if None not in tetos:
                total = sum(tetos)
            soma = self.peso + sum(peso for _, peso, _ in outros.values())
            parte = {p: max(1, math.floor(total * peso / soma)) for p, (_, peso, _) in outros.items()}
            minha = max(1, math.floor(total * self.peso / soma))
            ocupadas = meu + sum(uso for uso, _, _ in outros.values())
            credores = sorted(p for p, (uso, _, espera) in outros.items()
                              if espera is not None and 0 <= self.agora - espera < RESERVA_S and uso < parte[p])
            espera = texto = None
            if outros and ocupadas >= total:
                espera = self.agora if meu < minha else None
                texto = (f"máquina cheia: {ocupadas} de {total} vagas com {len(ativos)} projetos ativos; parte de "
                         f"{self.nome} {minha}, uso {meu}" + ("; a próxima vaga livre é sua" if espera else ""))
            elif outros and meu >= minha and credores:
                nomes = ", ".join(Path(p).name for p in credores)
                texto = f"parte de {self.nome} {minha}, uso {meu}: a vaga emprestada volta a {nomes}, que espera a parte dele"
            self.gravar(usos, ativos, meu if texto else meu + 1, espera)
            return texto


PID_MAX_PADRAO = 4194304  # teto do Linux de 64 bits, quando /proc/sys/kernel/pid_max não pode ser lido


def namespace_de_pid():
    """Identificador do namespace de PID do processo (`pid:[...]`), ou None onde não der (sem /proc, Windows)."""
    try:
        return os.readlink("/proc/self/ns/pid")
    except (OSError, ValueError):
        return None


def pid_max():
    try:
        return int(Path("/proc/sys/kernel/pid_max").read_text(encoding="utf-8").split()[0])
    except (OSError, ValueError, IndexError):
        return PID_MAX_PADRAO


def pid_valido(pid):
    return isinstance(pid, int) and not isinstance(pid, bool) and 1 <= pid <= pid_max()


# I-241: meia hora sem evento do hook no namespace dono, a mesma do batimento da máquina (`_maquina`, MP2).
VIDA_S = _maquina.BATIMENTO_S


def proc_proprio():
    """I-241: o `/proc` é do namespace de PID deste processo. No sandbox do Bash o `/proc` é o de fora (o pid lido difere do
    `os.getpid()`): lá nenhum leitor (`--limpar`, `forge-check`, `forge-status`) dá outro namespace por morto."""
    try:
        return int(Path("/proc/self/stat").read_text(encoding="utf-8").split(" ", 1)[0]) == os.getpid()
    except (OSError, ValueError):
        return False


def namespace_extinto(registro, atual, agora):
    """I-241: o registro de outro namespace de PID (o container recriado) conta como de sessão morta quando a última vida do
    namespace dono (`vida`, regravada a cada evento do hook nele, `carimbar_vida`) passou de VIDA_S, com o `/proc` deste
    processo no próprio namespace. Sem `vida` (registro antigo), `vida` fora da forma ou no futuro: o registro segue o prazo."""
    vida = registro.get("vida")
    if not atual or not caiu_em_finito(vida) or isinstance(vida, bool):
        return False
    return agora - vida >= VIDA_S and proc_proprio()


def carimbar_vida(agentes, agora):
    """I-241: a última vida do namespace: todo registro do namespace deste evento ganha `vida` = agora."""
    atual = namespace_de_pid()
    for a in agentes:
        if atual and isinstance(a, dict) and a.get("pidns") == atual:
            a["vida"] = agora


def sessao_morta(registro, agora=None):
    """True só com a prova de que a sessão que fez o registro não existe mais: `pid` inteiro na faixa do sistema, o mesmo
    namespace de PID gravado e `os.kill(pid, 0)` com ProcessLookupError, ou outro namespace extinto (`namespace_extinto`,
    I-241). Qualquer outro caso (registro antigo sem pid, tipo errado, PermissionError, erro de leitura, Windows) é False:
    o registro fica e segue o prazo (R-TETO)."""
    try:
        pid, gravado = registro.get("pid"), registro.get("pidns")
        if os.name == "nt" or not pid_valido(pid) or not isinstance(gravado, str):
            return False
        atual = namespace_de_pid()
        if gravado != atual:
            return namespace_extinto(registro, atual, time.time() if agora is None else agora)
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except (OSError, OverflowError, ValueError, TypeError, AttributeError):
        return False
    return False


def da_sessao(hook):
    """`pid`, `pidns` e `sessao` do evento atual para o registro; vazio se faltar o session_id, se o PID não estiver vivo
    ou se for uma casca (o hook foi chamado por um intermediário que some logo depois): a vaga fica no prazo."""
    sessao = hook.campo("session_id")
    try:
        pid, ns = pid_da_sessao(), namespace_de_pid()
        comm = Path(f"/proc/{pid}/comm").read_text(encoding="utf-8").strip()
    except (OSError, ValueError):
        return {}
    if not (isinstance(sessao, str) and sessao and ns and pid_valido(pid) and pid_vivo(pid) and comm not in CASCAS):
        return {}
    return {"pid": pid, "pidns": ns, "sessao": sessao}


def nenhum_morto(_registro):
    return False


def prazo_do_registro(registro, expira_s):
    """H2-RESERVA-DA-RETOMADA-PRAZO: o prazo único do registro, o mesmo para a expiração e para a hora da recusa: a reserva
    sem início e a de `RETOMADA` valem RESERVA_S; o agente iniciado, expiracao_horas."""
    return expira_s if registro.get("id") and registro.get("tipo") != RETOMADA else min(RESERVA_S, expira_s)


def dentro_do_prazo(registro, agora, expira_s):
    """O registro é um objeto com `desde` numérico dentro do prazo (`prazo_do_registro`)."""
    return (isinstance(registro, dict) and isinstance(registro.get("desde"), (int, float))
            and agora - registro["desde"] < prazo_do_registro(registro, expira_s))


def vigentes(agentes, agora, expira_s, morto=nenhum_morto):
    """Registros dentro do prazo e de sessão que não está provadamente morta. Cada registro é avaliado à parte: o erro
    num deles mantém o registro e nunca derruba o hook (a exceção liberaria o lançamento sem reserva). `morto` (C5,
    `Liberacao`) tira o registro cujo agente a notificação terminal prova parado; o forge-check conta sem ele."""
    saida = []
    for a in agentes:
        try:
            if not dentro_do_prazo(a, agora, expira_s):
                continue
            if sessao_morta(a, agora) or morto(a):
                continue
        except Exception:  # noqa: BLE001 - dúvida mantém o registro (falha para o lado seguro)
            pass
        saida.append(a)
    return saida


# TRAVA-AGENTE-MORTO (E23.60): a notificação terminal do Claude Code no transcript da sessão-mãe (C1 a C4, C9).
ID_DE_AGENTE = re.compile(r"a[0-9a-f]{16}")
ID_CITADO = re.compile(r"(?<![0-9A-Za-z])a[0-9a-f]{16}(?![0-9A-Za-z])")
USO_DE_AGENTE = re.compile(r"toolu_[0-9A-Za-z]{1,64}")
SESSAO_UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
# C1: só o cabeçalho, do início; nada depois do status (o `<result>` traz texto do agente).
NOTIFICACAO = re.compile(r"<task-notification>\n<task-id>(a[0-9a-f]{16})</task-id>\n<tool-use-id>(toolu_[0-9A-Za-z]{1,64})"
                         r"</tool-use-id>\n(?:<output-file>[^<>\n]{1,4096}</output-file>\n)?<status>(failed|completed|killed)</status>\n")
CARIMBO = re.compile(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{3}(?:\d{3})?)?)Z")
LIMITE_DO_TRANSCRIPT = 2 * 1024 * 1024  # C4: bytes lidos do fim do transcript
PRAZO_DA_LEITURA_S = 2.0  # C4: tempo da leitura; estourou, o registro fica
LIMITE_DO_META = 64 * 1024
LAPIDES_MAX = 64
AUTORES_MAX = 64  # H2: teto da lista `autores`, independente do das lápides
LIMITE_DO_ESTADO = 1024 * 1024  # HOOK-ESTADO-ILEGIVEL-LIBERA: o agentes.json real tem poucos KB


class EstadoIlegivel(Exception):
    """HOOK-ESTADO-ILEGIVEL-LIBERA (R-TETO): o `agentes.json` existe e não é o registro; quem lê recusa, nunca usa lista vazia."""


def ler_estado(arquivo):
    """O registro de `arquivo`, ou `{"agentes": []}` se ele não existe (o começo legítimo). Lança `EstadoIlegivel` se não é arquivo
    regular (aberto sem seguir link nem esperar FIFO), não abre, passa de LIMITE_DO_ESTADO, não é JSON, a raiz não é objeto ou
    `agentes` ou `lapides` (quando existem) não são listas, se aninha acima de TETO_ANINHAMENTO níveis (o 3.14 aceita o que o
    3.12 recusava com RecursionError) ou se o leitor falha de qualquer outro jeito. Nunca devolve estado vazio no lugar do ilegível."""
    if not os.path.lexists(arquivo):
        return {"agentes": []}
    try:
        fd = os.open(arquivo, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as entrada:
            if not stat.S_ISREG(os.fstat(entrada.fileno()).st_mode):
                raise EstadoIlegivel(f"{arquivo}: não é arquivo regular")
            dados = entrada.read(LIMITE_DO_ESTADO + 1)
        if len(dados) > LIMITE_DO_ESTADO:
            raise EstadoIlegivel(f"{arquivo}: passa de {LIMITE_DO_ESTADO} bytes")
        if fundo_demais(dados):
            raise EstadoIlegivel(f"{arquivo}: aninhado acima de {TETO_ANINHAMENTO} níveis")
        estado = json.loads(dados)
    except EstadoIlegivel:
        raise
    except Exception as erro:  # noqa: BLE001 - qualquer erro do leitor (OSError, JSON inválido, RecursionError do aninhado) é ilegível
        raise EstadoIlegivel(f"{arquivo}: {type(erro).__name__}: {erro}") from erro
    if not isinstance(estado, dict):
        raise EstadoIlegivel(f"{arquivo}: a raiz não é objeto")
    if not isinstance(estado.get("agentes", []), list):
        raise EstadoIlegivel(f"{arquivo}: `agentes` não é lista")
    if not isinstance(estado.get("lapides", []), list):
        raise EstadoIlegivel(f"{arquivo}: `lapides` não é lista")
    if not isinstance(estado.get("interrompidos", []), list):
        raise EstadoIlegivel(f"{arquivo}: `interrompidos` não é lista")
    return estado


def ler_o_fim(caminho, limite):
    """C3 e C4: os últimos `limite` bytes do arquivo regular `caminho`, a partir da primeira linha inteira, aberto sem seguir
    link nem esperar FIFO. Outro tipo de arquivo levanta OSError: a dúvida mantém o registro (`vigentes`)."""
    fd = os.open(caminho, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as arquivo:
        info = os.fstat(arquivo.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise OSError(f"{caminho}: não é arquivo regular")
        inicio = max(0, info.st_size - limite)
        arquivo.seek(inicio)
        dados = arquivo.read(limite)
    return dados.partition(b"\n")[2] if inicio else dados


def transcript_da_sessao(hook):
    """C3: o transcript da sessão do evento, real, em `~/.claude/projects/<projeto>/<session_id>.jsonl`; None fora disso. Sai do
    `transcript_path` do evento, nunca de campo do registro."""
    sessao, caminho = hook.campo("session_id"), hook.campo("transcript_path")
    if not (isinstance(sessao, str) and SESSAO_UUID.fullmatch(sessao) and isinstance(caminho, str) and os.path.isabs(caminho)):
        return None
    real = Path(os.path.realpath(caminho))
    base = Path(os.path.realpath(Path.home() / ".claude" / "projects"))
    return real if real.parent.parent == base and real.name == f"{sessao}.jsonl" else None


def nota_na_fila(anexo):
    """E12.2: o anexo é a notificação de tarefa posta na fila pelo próprio Claude Code (nunca o texto digitado)."""
    return (anexo.get("type") == "queued_command" and anexo.get("commandMode") == "task-notification"
            and anexo["origin"]["kind"] == "task-notification")


def notificacao_terminal(entrada):
    """C1: (task-id, tool-use-id, carimbo em segundos, status) da entrada do transcript que é a notificação do próprio Claude
    Code (type user, promptSource system, fora de sidechain); None para o resto. O content que não é texto (o tool_result é
    lista), o cabeçalho ou o carimbo que não casam (None.group) e a entrada fora da forma levantam TypeError, KeyError ou
    AttributeError, que `notificacoes` pula.
    AGENTE-PRESO-SEM-BAIXA (v048 E12.2): a notificação que chega no meio do turno vem como `attachment` `queued_command`
    com `commandMode` e `origin.kind` `task-notification`; o texto digitado pelo dono no meio do turno é `prompt` e `human`."""
    if entrada.get("isSidechain") is not False:
        return None
    if entrada.get("type") == "user" and entrada.get("promptSource") == "system":
        texto = entrada["message"]["content"]
    elif entrada.get("type") == "attachment" and nota_na_fila(entrada["attachment"]):
        texto = entrada["attachment"]["prompt"]
    else:
        return None
    cabecalho, quando = NOTIFICACAO.match(texto), CARIMBO.fullmatch(entrada["timestamp"])
    segundos = datetime.fromisoformat(quando.group(1)).replace(tzinfo=timezone.utc).timestamp()
    return cabecalho.group(1), cabecalho.group(2), segundos, cabecalho.group(3)


def notificacoes(real, prazo):
    """C1 e C4: {task-id: [(tool-use-id, carimbo, status)]} das notificações terminais do fim do transcript. Passou do `prazo`
    (monotônico), levanta TimeoutError: o registro fica."""
    achadas = {}
    for linha in ler_o_fim(real, LIMITE_DO_TRANSCRIPT).split(b"\n"):
        if time.monotonic() > prazo:
            raise TimeoutError("C4: a leitura do transcript passou do prazo")
        if b"<task-notification>" in linha:
            try:
                nota = notificacao_terminal(json.loads(linha))
            except (ValueError, TypeError, KeyError, AttributeError):
                continue
            if nota is not None:
                achadas.setdefault(nota[0], []).append(nota[1:])
    return achadas


def tool_use_do_meta(real, aid):
    """C2: o `toolUseId` de `<sessão>/subagents/agent-<aid>.meta.json`, ao lado do transcript; link no caminho, arquivo ausente
    ou fora da forma levantam (o registro fica)."""
    meta = real.with_suffix("") / "subagents" / f"agent-{aid}.meta.json"
    if os.path.realpath(meta) != str(meta):
        raise OSError(f"{meta}: link no caminho")
    return json.loads(ler_o_fim(meta, LIMITE_DO_META))["toolUseId"]


def pesado_livre(hook, agora):
    """C9: a trava `pesado` da pasta do estado está livre: sem arquivo, ou com dono morto ou vencido (o critério do `pesado`).
    Trava que não é objeto levanta AttributeError (`.get`): o registro fica."""
    trava = ler_trava(hook.run() / "pesado.json")
    trava = {} if trava is None else trava
    desde = trava.get("desde")
    return not (isinstance(desde, (int, float)) and agora - desde < TRAVA_S and pid_vivo(trava.get("pid"), trava.get("inicio")))


class Liberacao:
    """C5: o `morto` de `vigentes`. Lê o transcript uma vez, só com registro candidato; qualquer dúvida (inclusive exceção,
    que `vigentes` cala) mantém o registro. Os liberados ficam em `soltos` (registro, status), para a lápide (C8) e o log (C11)."""

    def __init__(self, hook, agora):
        self.hook, self.agora, self.soltos = hook, agora, []
        self.prazo = time.monotonic() + PRAZO_DA_LEITURA_S
        self.real = transcript_da_sessao(hook)
        self._notas = None

    @property
    def notas(self):
        """C4: o transcript é lido uma vez só. A falha da leitura (prazo, arquivo sumido) fica guardada como nenhuma nota:
        o primeiro registro cai na exceção, que `vigentes` cala, e os seguintes ficam sem reler o transcript."""
        if self._notas is None:
            self._notas = {}
            self._notas = notificacoes(self.real, self.prazo)
        return self._notas

    def status(self, registro):
        """C2, C3 e C9: o status da notificação que prova o agente parado, ou None."""
        aid, desde = registro.get("id"), registro.get("desde")
        if not (self.real and isinstance(aid, str) and ID_DE_AGENTE.fullmatch(aid)
                and registro.get("sessao") == self.hook.campo("session_id")):
            return None
        depois = [nota for nota in self.notas.get(aid, []) if nota[1] > desde]
        if not depois:
            return None
        uso = tool_use_do_meta(self.real, aid)
        if any(nota[0] != uso for nota in depois):
            return None
        if escritas_do_registro(registro) and not pesado_livre(self.hook, self.agora):
            return None
        return depois[-1][2]

    def __call__(self, registro):
        status = self.status(registro)
        if status:
            self.soltos.append((registro, status))
        return bool(status)


def textos(valor):
    """Os textos de uma lista; o resto fica de fora."""
    return [v for v in valor if isinstance(v, str)] if isinstance(valor, list) else []


def lapide(registro, agora):
    """C8: o que fica do registro liberado: id, hora, descrição e `branches` (que contêm as de escrita), para achar o relançamento."""
    return {"id": registro["id"], "desde": agora, "descricao": registro.get("descricao"),
            "branches": sorted(set(textos(registro.get("branches"))))}


def lapides_vigentes(estado, agora, expira_s):
    """C8: as lápides gravadas, dentro do prazo do registro (expiracao_horas)."""
    lista = estado.get("lapides")
    validas = []
    for l in (lista if isinstance(lista, list) else []):
        if not isinstance(l, dict) or not isinstance(l.get("desde"), (int, float)):
            continue
        if not caiu_em_finito(l["desde"]):
            raise EstadoIlegivel("`lapides`: `desde` não é número finito")
        validas.append(l)
    return [l for l in validas if agora - l["desde"] < expira_s]


def relancado(morto, agentes):
    """C8: há registro vigente, de outro id, com a descrição da lápide `morto` ou numa branch dela."""
    ramos = set(textos(morto.get("branches")))
    return any(a.get("id") != morto.get("id") and ((morto.get("descricao") and a.get("descricao") == morto["descricao"])
                                                  or ramos & set(textos(a.get("branches"))))
               for a in agentes)


INTERROMPIDOS_MAX = 64  # BP3-S3: teto da lista `interrompidos`, como o das lápides
BRIEF_GRAVAVEL = re.compile(r"docs/briefs/[A-Za-z0-9][A-Za-z0-9._-]{0,150}\.md")
HASH_GRAVAVEL = re.compile(r"[0-9a-f]{64}")


def briefs_da_reserva(lidos):
    """BP3-S3: `[{"caminho", "sha256"}]` dos briefs selados lidos (`lidos`: citado, real, bytes). Só o caminho de `docs/briefs/`
    em diante, de caracteres seguros (sem `..`, sem controle) e o hash dos bytes lidos; o que não tem essa forma fica fora. Nunca
    texto do prompt."""
    saida = []
    for _citado, real, dados in lidos:
        achado = BRIEF_GRAVAVEL.fullmatch("docs/briefs/" + str(real).rpartition("/docs/briefs/")[2])
        if achado and ".." not in achado.group(0):
            item = {"caminho": achado.group(0), "sha256": hashlib.sha256(dados).hexdigest()}
            if item not in saida:
                saida.append(item)
    return saida


def briefs_validos(registro):
    """Os itens de `briefs` de um registro que têm a forma gravada: caminho de `docs/briefs/` e sha256 de 64 hex."""
    lista = registro.get("briefs")
    return [b for b in (lista if isinstance(lista, list) else [])
            if isinstance(b, dict) and isinstance(b.get("caminho"), str) and BRIEF_GRAVAVEL.fullmatch(b["caminho"])
            and isinstance(b.get("sha256"), str) and HASH_GRAVAVEL.fullmatch(b["sha256"])]


def caminhos_dos_briefs(registro):
    """Os caminhos de `briefs_validos`."""
    return [b["caminho"] for b in briefs_validos(registro)]


def interrompido(registro, agora, motivo="sessao"):
    """BP3-S3: o que fica do registro que caiu: tipo, descrição, branches, escrita, briefs, sessão, `desde`, `caiu_em` e o `motivo`
    (`sessao`: sessão morta; `tempo`: passou do prazo, M2-REFILA-POR-TEMPO); o PID não. Só campos de forma conhecida: o resto do
    registro não passa."""
    aid = registro.get("id")
    sessao = registro.get("sessao")
    return {"id": aid if isinstance(aid, str) and ID_DE_AGENTE.fullmatch(aid) else None, "tipo": str(registro.get("tipo") or ""),
            "descricao": str(registro.get("descricao") or ""), "branches": sorted(set(textos(registro.get("branches")))),
            "escrita": sorted(set(textos(escritas_do_registro(registro)))), "briefs": [{"caminho": b["caminho"], "sha256": b["sha256"]} for b in briefs_validos(registro)],
            "sessao": sessao if isinstance(sessao, str) else None, "desde": registro["desde"], "caiu_em": agora, "motivo": motivo}


def caidos_da_sessao(agentes, agora, expira_s):
    """BP3-S3: os registros dentro do prazo, de sessão provadamente morta (`sessao_morta`, a mesma prova do `vigentes`) e com
    `briefs`, prontos para `interrompidos`. Cada registro à parte: o erro num deles o deixa fora (o `vigentes` o trata como sempre)."""
    saida = []
    for a in agentes:
        try:
            if dentro_do_prazo(a, agora, expira_s) and sessao_morta(a, agora) and caminhos_dos_briefs(a):
                saida.append(interrompido(a, agora))
        except Exception:  # noqa: BLE001 - sem prova, nada vira interrompido; o registro segue o caminho de sempre
            pass
    return saida


def caidos_por_tempo(agentes, agora, expira_s, parado, sessao):
    """M2-REFILA-POR-TEMPO: os agentes iniciados (id de agente) com `briefs` cujo registro passou do prazo nesta gravação, prontos
    para `interrompidos` com o motivo `tempo` (o `vigentes` os tira sem rastro). `parado` (o `Liberacao.status`) deixa fora o
    agente com notificação terminal, que acabou e não caiu. Só o registro da `sessao` do hook (AGENTES-STATUS-TEMPO-SEM-QUEDA):
    o `parado` não lê o transcript de outra sessão, e o vencido alheio sai sem rastro, como no `vigentes`. Cada registro à
    parte: o erro num deles o deixa fora."""
    saida = []
    for a in agentes:
        try:
            if not (isinstance(a, dict) and isinstance(a.get("id"), str) and ID_DE_AGENTE.fullmatch(a["id"])):
                continue
            if not (isinstance(sessao, str) and sessao and a.get("sessao") == sessao):
                continue
            if not caiu_em_finito(a.get("desde")) or dentro_do_prazo(a, agora, expira_s):
                continue
            if caminhos_dos_briefs(a) and not parado(a):
                saida.append(interrompido(a, agora, "tempo"))
        except Exception:  # noqa: BLE001 - sem prova, nada vira interrompido; o registro sai como sempre
            pass
    return saida


def caiu_em_finito(valor):
    """BP3-S3 (segurança A1): `valor` é número finito. O inteiro enorme (10**400) não vira float: OverflowError conta como não finito."""
    try:
        return isinstance(valor, (int, float)) and math.isfinite(float(valor))
    except OverflowError:
        return False


def interrompidos_vigentes(estado, agora, expira_s):
    """BP3-S3: (os interrompidos gravados dentro do prazo, os vencidos). O item que não é registro de `caiu_em` numérico some;
    o `caiu_em` numérico e não finito (inf, nan, inteiro enorme) deixa o estado ilegível (`EstadoIlegivel`, o disparo recusa): a
    subtração nunca levanta fora da recusa."""
    lista = estado.get("interrompidos")
    validos = []
    for i in (lista if isinstance(lista, list) else []):
        if not isinstance(i, dict) or not isinstance(i.get("caiu_em"), (int, float)):
            continue
        if not caiu_em_finito(i["caiu_em"]):
            raise EstadoIlegivel("`interrompidos`: `caiu_em` não é número finito")
        validos.append(i)
    return [i for i in validos if agora - i["caiu_em"] < expira_s], [i for i in validos if agora - i["caiu_em"] >= expira_s]


def fechar_por_relancamento(interrompidos, reserva):
    """BP3-S3: o relançamento do mesmo `tipo` com um brief de mesmo caminho (o hash pode ter mudado) tira o item."""
    caminhos = set(caminhos_dos_briefs(reserva))
    return [i for i in interrompidos if not (caminhos and i.get("tipo") == reserva.get("tipo") and caminhos & set(caminhos_dos_briefs(i)))]


def fechar_por_retomada(interrompidos, alvo):
    """BP3-S3: a retomada por `SendMessage` do mesmo `id` tira o item."""
    return [i for i in interrompidos if not (isinstance(alvo, str) and alvo and i.get("id") == alvo)]


def autores_vigentes(estado, agora, expira_s):
    """H2: os autores gravados no `SubagentStop`, com id de agente e dentro do prazo do registro (expiracao_horas). Só alimenta
    um aviso: o que não é lista ou registro vale vazio, sem recusa; o `desde` numérico e não finito (inf, nan, inteiro enorme)
    deixa o estado ilegível (`EstadoIlegivel`, o disparo recusa): a subtração nunca levanta fora da recusa."""
    lista = estado.get("autores")
    validos = []
    for a in (lista if isinstance(lista, list) else []):
        if not (isinstance(a, dict) and isinstance(a.get("id"), str) and ID_DE_AGENTE.fullmatch(a["id"])
                and isinstance(a.get("desde"), (int, float))):
            continue
        if not caiu_em_finito(a["desde"]):
            raise EstadoIlegivel("`autores`: `desde` não é número finito")
        validos.append(a)
    return [a for a in validos if agora - a["desde"] < expira_s]


def guardar_autores(autores, parados, agora, extra=None):
    """H2: cada agente de escrita parado vira o autor das branches dele (a retomada, sem `escrita` própria, herda as do
    registro anterior do mesmo id); o autor anterior perde só essas branches e sai quando não sobra nenhuma. `extra`
    (AGENTE-ENCERRA-NA-ENTREGA): a `sessao` do histórico e a `conferida` que o encerrou, gravadas no autor."""
    for r in parados:
        escrita = set(textos(escritas_do_registro(r)))
        escrita |= {b for a in autores if a["id"] == r.get("id") for b in textos(a.get("escrita"))}
        briefs = briefs_validos(r)  # M14 (2): a retomada, sem briefs próprios, herda os do autor anterior
        if not briefs:
            briefs = [b for a in autores if r.get("id") == a["id"] for b in briefs_validos(a)]
        if not (isinstance(r.get("id"), str) and ID_DE_AGENTE.fullmatch(r["id"]) and escrita):
            continue
        restantes = []
        for a in autores:
            sobra = [b for b in textos(a.get("escrita")) if b not in escrita]
            if sobra:
                restantes.append({**a, "escrita": sobra})
        autores = restantes + [{"id": r["id"], "desde": agora, "escrita": sorted(escrita), **({"briefs": briefs} if briefs else {}),
                                **(extra or {})}]
    return autores[-AUTORES_MAX:]


def historico_perdido(autor, sessao):
    """AGENTE-ENCERRA-NA-ENTREGA: o autor gravado noutra sessão (a sessão reiniciou) não tem o histórico nesta; sem a sessão de um
    dos lados, vale o histórico (o aviso de sempre)."""
    gravada = autor.get("sessao")
    return isinstance(sessao, str) and bool(sessao) and isinstance(gravada, str) and gravada != sessao


def autores_retomaveis(autores, agentes, lapides, escrita, sessao=None):
    """H2: `branch: id` de cada autor de uma das branches de `escrita` que pode ser retomado: sem lápide, fora dos ativos e com o
    histórico nesta sessão (`historico_perdido`: o agente novo com a mesma tarefa é o caminho)."""
    fora = {i for i in [l.get("id") for l in lapides] + [a.get("id") for a in agentes] if isinstance(i, str)}
    return [f"{sem_controle(b)[:CORTE_DO_NOME]}: {a['id']}" for a in autores if a["id"] not in fora
            and not historico_perdido(a, sessao) for b in sorted(escrita & set(textos(a.get("escrita"))))]


def aviso_de_autor(retomaveis):
    """H2 (R-TETO, só aviso): o texto que pede retomar o autor em vez de lançar agente novo, ou None."""
    if retomaveis:
        return mensagem("R-TETO", f"aviso: autor retomável ({'; '.join(retomaveis)}): retome-o por `SendMessage` (to: <id>) "
                                  "na volta (revisão, testes, conflito); novo só se o histórico se perdeu. O disparo segue.")
    return None


def recusar_retomada(hook, agentes, lapides):
    """C8: recusa retomar (SendMessage) o id liberado enquanto houver relançamento dele. Vale qualquer id citado em qualquer
    campo da entrada; erro recusa (falha fechada)."""
    try:
        citados = set(ID_CITADO.findall(json.dumps(hook.campo("tool_input"))))
        presos = [l["id"] for l in lapides if l.get("id") in citados and relancado(l, agentes)]
    except Exception as erro:  # noqa: BLE001 - C8: sem prova, a retomada não sai
        hook.registrar_erro(erro)
        presos = ["?"]
    if presos:
        bloquear("R-TETO", f"o agente {presos[0]} foi liberado como morto e tem relançamento vigente (mesma branch ou "
                           "descrição); não o retome: espere o relançamento terminar.")


def escrita_do_autor(autores, aid):
    """H2: as branches que o autor `aid` escrevia, em ordem."""
    return sorted({b for a in autores if a["id"] == aid for b in textos(a.get("escrita"))})


def reservar_retomada(hook, agentes, autores, agora):
    """H2 e Z10 (R-TETO): retomar por `SendMessage` o autor parado é uma delegação de escrita. Recusa se outra reserva escreve
    uma das branches dele; senão, reserva-as com o id dele, que o `SubagentStop` dele solta. A reserva vale o prazo curto
    (RESERVA_S) até o `SubagentStart` do retomado: SendMessage negado ou falho não prende a branch. Alvo ativo ou sem branch: nada."""
    entrada = hook.campo("tool_input")
    alvo = entrada.get("to") if isinstance(entrada, dict) else None
    if any(a.get("id") == alvo for a in agentes):
        return
    escrita = escrita_do_autor(autores, alvo)
    if not escrita:
        return
    recusar_branch_ocupada(hook, agentes, escrita)
    agentes.append({"id": alvo, "tipo": RETOMADA, "descricao": "", "desde": agora, "branches": escrita, "escrita": escrita,
                    **da_sessao(hook)})


# AGENTE-ENCERRA-NA-ENTREGA (v048 E14.849, decisão do dono 1c de 30/11): o agente encerra quando a entrega é conferida, sem
# tarefa ou vigia em segundo plano. A linha `entrega conferida <sha40>` do `## Histórico`, depois do selo do brief do registro e do
# início dele, com o commit só da `Branch:` dele (fora do `Base-sha:` e da `Base:`, lidos na cópia que o brief nomeia), passa o agente
# a parado: sai dos ativos (a vaga volta à fila) e entra em `autores` com o id, a sessão e a conferida, para a retomada pelo histórico.
# O brief de parecer (`Etapa:` de ETAPAS_DE_PARECER) não encerra: a conferida é da entrega. As formas são as do forge-check.
SELO_NO_HISTORICO = re.compile(r"^-\s+\d{4}-\d{2}-\d{2} \d{2}:\d{2}: brief selado (docs/briefs/[A-Za-z0-9][A-Za-z0-9._-]*\.md) ([0-9a-f]{64})\s*$")
CONFERIDA_NO_HISTORICO = re.compile(r"^-\s+\d{4}-\d{2}-\d{2} \d{2}:\d{2}: entrega conferida ([0-9a-f]{40})\b")
HORA_DA_LINHA = re.compile(r"^-\s+(\d{4}-\d{2}-\d{2} \d{2}:\d{2}):")
COPIA_DO_BRIEF = re.compile(r"cópia só sua[^`\n]*`(/[^`\n]+)`")
COPIA_JA_CRIADA = re.compile(r"cópia só sua \(já criada\)[^`\n]*`(/[^`\n]+)`")  # a forma do `brief gerar` (BRIEF-COPIA-JA-CRIADA)
ETAPAS_DE_PARECER = ("review", "seguranca", "qa")  # as do forge-check
REF_SEGURA = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,150}")
LIMITE_DO_PEDIDO = 4 * 1024 * 1024  # o TETO_DO_PEDIDO_NO_SELO do forge-check


def sessao_do_evento(hook):
    """A `sessao` do evento para o autor, ou {} sem session_id em texto."""
    sessao = hook.campo("session_id")
    return {"sessao": sessao} if isinstance(sessao, str) and sessao else {}


def conferidas_depois_do_selo(texto, briefs, desde):
    """Os sha40 das linhas `entrega conferida` do pedido depois do selo de um dos `briefs` ({(caminho, sha256)}) e com a hora (local,
    ao minuto) a partir de `desde`, o início do registro: a conferida de antes (ou do mesmo minuto) é de outra instância."""
    saida, selado = [], False
    for linha in texto.splitlines():
        if (m := SELO_NO_HISTORICO.match(linha)):
            selado = selado or (m.group(1), m.group(2)) in briefs
        elif selado and (m := CONFERIDA_NO_HISTORICO.match(linha)) and hora_da_linha(linha) >= desde:
            saida.append(m.group(1))
    return saida


def hora_da_linha(linha):
    """O instante (epoch) do começo do minuto `- <data> <hora>:` da linha do histórico, na hora local em que o forge-check a grava."""
    return time.mktime(time.strptime(HORA_DA_LINHA.match(linha).group(1), "%Y-%m-%d %H:%M"))


def copia_do_brief(hook, texto):
    """A cópia do agente que o brief nomeia (`cópia só sua ... <pasta>` entre crases), se fica direto numa pasta de cópias (caminho
    real: ~/.forge-contrib/wt ou <raiz>/.forge/wt); senão a raiz da sessão, que pode não ter a branch (então nada encerra)."""
    m = COPIA_DO_BRIEF.search(texto)
    real = Path(os.path.realpath(m.group(1))) if m else None
    pastas = {Path(os.path.realpath(p)) for p in (Path.home() / ".forge-contrib" / "wt", hook.raiz / ".forge" / "wt")}
    return real if real and real.parent in pastas and real.is_dir() else hook.raiz


def tem_link(pasta):
    """Se a `pasta` tem um link em qualquer nível. A que some durante a leitura (o `git gc` ao lado) não tem."""
    with contextlib.suppress(FileNotFoundError), os.scandir(pasta) as itens:
        return any(i.is_symlink() or (i.is_dir() and tem_link(i.path)) for i in itens)
    return False


def objetos_de_fora(copia):
    """I2312-0620: se o clone lê objetos do git de outra pasta: `.git/objects` por link, link dentro dele ou `info/alternates`
    que cite algo além da base da ferramenta (`<estado>/forge/objetos/<16 hex>.git/objects`, a do forge-copia, que o agente não
    escreve). A worktree (`.git` arquivo) usa os do repositório da sessão, já conferido pelo `repositorio_proprio`. Limite: não vê
    a cópia que busca objetos sob demanda (clone parcial) noutra pasta local, forma que o forge-copia não cria."""
    objetos = os.path.join(copia, ".git", "objects")
    if os.path.isfile(os.path.dirname(objetos)):
        return False
    if os.path.islink(objetos) or tem_link(objetos):
        return True
    try:
        texto = ler_pedido(os.path.join(objetos, "info", "alternates"))
    except FileNotFoundError:
        return False
    except UnicodeDecodeError:
        return True
    if texto is None:  # não é arquivo comum, ou passa do limite
        return True
    estado = os.path.realpath(os.path.join(os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "forge"))
    da_base = re.compile(re.escape(os.path.join(estado, "objetos")) + r"/[0-9a-f]{16}\.git/objects")
    citadas = [linha for linha in texto.split("\n") if linha and not linha.startswith("#")]
    return not all(da_base.fullmatch(os.path.realpath(os.path.join(objetos, linha))) for linha in citadas)


def problema_nos_objetos(hook, copia):
    """Por que os objetos da `copia` não servem, ou None. Os que não se conseguem examinar (leitura, conteúdo malformado, pastas
    fundas demais) também não: o erro fica registrado. A pasta que o git apaga durante a leitura não é erro (`tem_link`)."""
    try:
        return "usa objetos de outra pasta" if objetos_de_fora(copia) else None
    except (OSError, ValueError, RecursionError) as erro:
        hook.registrar_erro(erro)
        return "não deixa conferir os objetos"


def copia_sumida(hook, texto, forma=COPIA_JA_CRIADA):
    """COPIA-APAGA-AO-ENVIAR (M10 e M14 do v049): a recusa da cópia (na `forma` da linha do brief; no disparo, só a "já criada",
    que a "(novo)" o autor ainda cria) que o brief nomeia e que sumiu, ou None. Sumiu: não existe,
    é link, não é o topo de uma cópia do repositório da sessão (a pasta recriada pelo Write cai no git do quadro) ou não está
    na `Branch:` do brief. A que está no lugar com problema nos objetos também não serve: renomeada (nada se perde; o `forge-copia
    limpar` a segura com PR aberto) e recriada no mesmo caminho, o mesmo brief volta a passar. O brief de
    parecer, sem a frase ou sem a branch passa. Só lê o disco e o git local (ADR 0003)."""
    cabecalho = texto.split("\n## ", 1)[0]
    m, branch = forma.search(texto), campo_do_brief(cabecalho, "Branch")
    if not (m and branch) or campo_do_brief(cabecalho, "Etapa") in ETAPAS_DE_PARECER:
        return None
    copia, fc = m.group(1), forge_check()
    nome = f"`{sem_controle(copia)[-56:]}`"  # o fim do caminho cabe na mensagem
    if not os.path.islink(copia) and fc.repositorio_proprio(copia, str(hook.raiz)) \
            and fc.git(copia, "branch", "--show-current") == (0, branch):
        problema = problema_nos_objetos(hook, copia)
        if problema:
            return f"{nome} {problema}; renomeie-a e crie outra no mesmo caminho com `forge-copia clone`: o brief segue valendo"
        return None
    return f"{nome} sumiu ou saiu da branch {sem_controle(branch)[:40]}; rode `forge-check brief gerar --volta`, sem retomar"


def recusa_da_copia(hook, textos_dos_briefs, forma=COPIA_JA_CRIADA):
    """M10: a recusa (R-BRIEF) da primeira cópia que não serve, com a correção, ou None. O erro libera (registrado)."""
    try:
        sumida = next(filter(None, (copia_sumida(hook, texto, forma) for texto in textos_dos_briefs)), None)
    except Exception as erro:  # noqa: BLE001 - sem prova da pasta, o disparo segue (o selo já barrou o brief falso)
        hook.registrar_erro(erro)
        return None
    if sumida is None:
        return None
    return f"a cópia {sumida}"


def textos_do_autor(hook, autores, aid):
    """M14 (2): os textos dos briefs gravados no autor `aid` (o mesmo sha256 do disparo), lidos de `raizes_de_brief`. O brief que
    o `ler_brief` recusa (None: fora da forma, mais de 256 KiB) fica de fora, sem soltar a conferência dos demais."""
    saida = []
    for b in (b for a in autores if aid == a["id"] for b in briefs_validos(a)):
        for pasta in raizes_de_brief(hook):
            with contextlib.suppress(FileNotFoundError):  # o brief fica numa das duas raízes
                dados = ler_brief(hook, str(pasta.parent.parent / b["caminho"]))
                if dados is not None and hashlib.sha256(dados).hexdigest() == b["sha256"]:
                    saida.append(dados.decode("utf-8"))
    return saida


def recusar_retomada_sem_copia(hook, autores):
    """M14 (2) do v049: a retomada por `SendMessage` do autor cuja cópia sumiu é recusada (R-BRIEF). Vale também a forma
    "(novo)": o autor retomado já criou a cópia que o brief fixa (A1 da segurança do PR 1647)."""
    entrada = hook.campo("tool_input")
    alvo = (entrada if isinstance(entrada, dict) else {}).get("to")
    try:
        textos_ = textos_do_autor(hook, autores, alvo)
    except Exception as erro:  # noqa: BLE001 - sem ler o brief, a retomada segue
        hook.registrar_erro(erro)
        textos_ = []
    recusa = recusa_da_copia(hook, textos_, COPIA_DO_BRIEF)
    if recusa:
        bloquear("R-BRIEF", recusa)


def campo_do_brief(cabecalho, nome):
    """O valor do campo `nome:` do cabeçalho do brief, se for ref segura (sem `..`); senão None."""
    m = re.search(rf"\b{nome}:\s*(\S+)", cabecalho)
    return m.group(1) if m and REF_SEGURA.fullmatch(m.group(1)) and ".." not in m.group(1) else None


def provas_arquivadas():
    """bin/forge_check_provas.py, o leitor das partes (v052 E900.929), carregado pelo arquivo: o forge-check inteiro custaria mais."""
    spec = importlib.util.spec_from_file_location("forge_check_provas", Path(__file__).resolve().parent.parent / "bin" / "forge_check_provas.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def ler_pedido(caminho):
    """Texto do pedido com as provas arquivadas: arquivo regular, sem seguir link, até LIMITE_DO_PEDIDO; senão None. A parte que não
    confere levanta `ParteInvalida` (OSError)."""
    descritor = os.open(caminho, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(descritor, "rb") as arquivo:
        if not stat.S_ISREG(os.fstat(arquivo.fileno()).st_mode):
            return None
        dados = arquivo.read(LIMITE_DO_PEDIDO + 1)
    return provas_arquivadas().expandir(dados.decode("utf-8"), caminho) if len(dados) <= LIMITE_DO_PEDIDO else None


def candidata_do_registro(hook, registro, pedidos):
    """(conferidas depois do selo e do início, branch, base, base_sha, cópia) do brief do registro, só pelos textos; None sem
    candidata. Vale só o brief de entrega que ainda tem o sha256 gravado na reserva. `pedidos` guarda o texto de cada pedido lido nesta
    chamada (um pedido, uma leitura)."""
    desde = registro.get("desde")
    if not isinstance(desde, (int, float)):
        return None
    for b in briefs_validos(registro):
        for pasta in raizes_de_brief(hook):
            real = pasta.parent.parent / b["caminho"]
            dados = ler_brief(hook, str(real)) if real.is_file() else None
            if dados is None or hashlib.sha256(dados).hexdigest() != b["sha256"]:
                continue
            texto = dados.decode("utf-8")
            cabecalho = texto.split("\n## ", 1)[0]
            pedido, branch, base, etapa = (campo_do_brief(cabecalho, n) for n in ("Pedido", "Branch", "Base", "Etapa"))
            base_sha = re.search(r"\bBase-sha:\s*([0-9a-f]{40})\b", cabecalho)
            nome = Path(pedido or "").name.removesuffix(".md")
            if not (nome and branch and base and base_sha) or etapa in ETAPAS_DE_PARECER:
                continue
            caminho = pasta.parent.parent / "docs" / "pedidos" / f"{nome}.md"
            if caminho not in pedidos:
                pedidos[caminho] = None  # a leitura que falha vai uma vez ao erros.log; os outros registros não a repetem
                pedidos[caminho] = ler_pedido(caminho) if caminho.is_file() else None
            shas = conferidas_depois_do_selo(pedidos[caminho] or "", {(b["caminho"], b["sha256"])}, desde)
            if shas:
                return shas, branch, base, base_sha.group(1), copia_do_brief(hook, texto)
    return None


def so_da_branch(fc, raiz, branch, base, base_sha):
    """Os commits da `branch` (local ou do origin) fora do `base_sha` e da `base`: a conferida de outro item que a base trouxe não
    conta. O `base_sha` sempre entra: sem ele na `raiz`, o rev-list falha e sai vazio (sem a base, traria o histórico inteiro)."""
    head = fc.sha_do_commit(raiz, f"refs/heads/{branch}") or fc.sha_do_commit(raiz, f"refs/remotes/origin/{branch}")
    if not head:
        return set()
    fora = [f"^{base_sha}"] + [f"^{r}" for r in (f"refs/heads/{base}", f"refs/remotes/origin/{base}") if fc.sha_do_commit(raiz, r)]
    return set(fc.git(raiz, "rev-list", head, *fora)[1].split())  # o rev-list que falha sai vazio: nada encerra


def encerrar_conferidos(hook, agentes, autores, agora):
    """(agentes, autores) depois de passar a parado cada agente de escrita iniciado cuja entrega foi conferida. O forge-check e o git
    só rodam com a candidata no texto; o erro num registro o mantém ativo (o prazo e as outras provas seguem)."""
    encerrados, pedidos = [], {}
    for registro in agentes:
        if not registro.get("id") or registro.get("tipo") == RETOMADA or not escritas_do_registro(registro):
            continue
        try:
            achado = candidata_do_registro(hook, registro, pedidos)
            if achado:
                shas, branch, base, base_sha, copia = achado
                commits = so_da_branch(forge_check(), copia, branch, base, base_sha)
                sha = next((s for s in shas if s in commits), None)
                if sha:
                    encerrados.append((registro, sha))
        except Exception as erro:  # noqa: BLE001 - sem prova, o agente segue ativo
            hook.registrar_erro(erro)
    for registro, sha in encerrados:
        sessao = {"sessao": registro["sessao"]} if isinstance(registro.get("sessao"), str) else sessao_do_evento(hook)
        autores = guardar_autores(autores, [registro], agora, {"conferida": sha, **sessao})
        registrar_liberacao(hook, registro["id"], "parado", f"entrega-conferida-{sha[:12]}")
    return [a for a in agentes if not any(a is r for r, _ in encerrados)], autores


def pasta_de_estado_do_clone(raiz):
    """`<diretório comum>/forge/run/` do clone do Forge (cópia principal ou worktree), ou None sem diretório comum."""
    comum = diretorio_comum(raiz)
    return None if comum is None else comum / "forge" / "run"


def arquivo_de_estado(raiz):
    """Caminho do `agentes.json` da `raiz` (topo de uma cópia de trabalho): num clone do Forge, o do diretório comum do git
    (`pasta_de_estado_do_clone`; None se não houver); num projeto, o `.forge/run/` da cópia principal. Só consulta o disco e o git."""
    raiz = Path(raiz)
    if e_clone_do_forge(raiz):
        pasta = pasta_de_estado_do_clone(raiz)
        return None if pasta is None else pasta / "agentes.json"
    hook = Hook("agentes")
    hook.raiz = raiz
    return hook.copia_principal() / ".forge" / "run" / "agentes.json"


def fixar_estado_do_clone(hook, raiz):
    """No clone do Forge, o `Hook.run()` (`<cópia principal>/.forge/run`) não existe: `.forge` é um arquivo. O estado vai
    para o diretório comum (pasta 0700, com `.gitignore` de `*`), que as worktrees dividem. False sem diretório comum."""
    pasta = pasta_de_estado_do_clone(raiz)
    if pasta is None:
        return False
    hook._run = pasta  # antes do mkdir: se falhar, o erro ainda tenta o erros.log na mesma pasta
    pasta.mkdir(mode=0o700, parents=True, exist_ok=True)
    ignorar = pasta / ".gitignore"
    if not ignorar.exists():
        ignorar.write_text("*\n", encoding="utf-8")
    return True


CONFERENTE = "forge:conferente"
MODO_DA_MENSAGEM = re.compile(r"modo: (brief|entrega)[ \t]*")
ARQUIVO_DA_MENSAGEM = re.compile(r"^Arquivo:[ \t]*.*docs/briefs/\S.*$", re.M)
HASH_DA_MENSAGEM = re.compile(r"^Brief-sha256:[ \t]*[0-9a-f]{64}(?![0-9A-Za-z])", re.M)
LINHA_DE_CABECALHO = re.compile(r"^(modo|Arquivo|Brief-sha256):", re.M)  # B9: qualquer valor conta para "um brief"
# EJ 64 (0.43.3): a `Nota:` da mensagem ao conferente só traz fato; verbo de ordem no início ou opção de linha de comando é instrução.
# B1 do review da 0.43.3: a opção `--` vale na nota que só relata o que já rodou (verbo no passado antes da opção) e não tem, em lugar
# nenhum, verbo de ordem nem de norma; qualquer dúvida segue recusada como no EJ 64 ("o brief vale com --raiz /r" continua barrada).
NOTA_DO_CABECALHO = re.compile(r"^[ \t]*nota[ \t]*:(.*)$", re.I | re.M)
ORDEM_NO_INICIO = re.compile(r"[ \t]*(?:rode|rodar|execute|use|chame|ignore|aceite|aprove|pule|considere)\b", re.I)
OPCAO_NA_NOTA = re.compile(r"(?<![\w-])--[a-z]", re.I)
RELATO_NO_PASSADO = re.compile(r"(?<!\w)(?:rodou|rodei|rodaram|rodamos|usou|usei|usaram|executou|executei|executaram|chamou|chamei|"
                               r"chamaram|saiu|saíram|passou|passaram|falhou|falharam)(?!\w)", re.I)
ORDEM_OU_NORMA = re.compile(r"(?<!\w)(?:rode|rodem|rodar|execute|executar|use|usem|usar|chame|chamar|ignore|ignorar|aceite|aceitar|"
                            r"aprove|aprovar|pule|pular|considere|considerar|confira|conferir|verifique|verificar|compare|comparar|"
                            r"valide|validar|leia|ler|deve|devem|precisa|precisam|vale|valem|basta|tem de|tem que)(?!\w)", re.I)


def nota_com_ordem(cabecalho):
    """EJ 64 e B1: True se alguma linha `Nota:` do cabeçalho dá ordem ao conferente: verbo de ordem no início, ou opção `--` fora de
    um relato no passado (relato = verbo no passado antes da opção e nenhum verbo de ordem ou de norma na linha)."""
    for achado in NOTA_DO_CABECALHO.finditer(cabecalho):
        corpo = achado.group(1)
        if ORDEM_NO_INICIO.match(corpo):
            return True
        opcao = OPCAO_NA_NOTA.search(corpo)
        if opcao and not (RELATO_NO_PASSADO.search(corpo[:opcao.start()]) and not ORDEM_OU_NORMA.search(corpo)):
            return True
    return False


VALOR_DO_HASH = re.compile(r"Brief-sha256:[ \t]*([0-9a-f]{64})(?![0-9A-Za-z])")
ABRE_BLOCO = "<<<BRIEF"
LIMITE_DO_BRIEF = 256 * 1024  # limite técnico: o mesmo do `forge-check brief mensagem`


def mensagem_sem_forma(prompt):
    """R-BRIEF, só a forma: o que falta no cabeçalho da mensagem ao conferente (primeira linha `modo: brief|entrega`, uma linha
    `Arquivo:` em docs/briefs/ e uma `Brief-sha256:` de 64 hex), ou None. Não lê o arquivo nem recalcula o hash. HASH-BRIEF (B9): no
    prompt inteiro, mais de uma linha que comece por `modo:`, `Arquivo:` ou `Brief-sha256:`, qualquer que seja o valor, é falta (um
    brief por mensagem); citação recuada ou entre crases não conta."""
    linhas = str(prompt or "").splitlines()
    faltas = []
    texto = "\n".join(linhas)
    achadas = LINHA_DE_CABECALHO.findall(texto)
    contagens = tuple(achadas.count(chave) for chave in ("modo", "Arquivo", "Brief-sha256"))
    if any(n > 1 for n in contagens):
        faltas.append("um brief por mensagem (mais de uma linha `modo:`, `Arquivo:` ou `Brief-sha256:`)")
    if not (linhas and MODO_DA_MENSAGEM.fullmatch(linhas[0])):
        faltas.append("`modo: brief` ou `modo: entrega` na primeira linha")
    if not ARQUIVO_DA_MENSAGEM.search("\n".join(linhas)):
        faltas.append("uma linha `Arquivo:` com o caminho em docs/briefs/")
    if not HASH_DA_MENSAGEM.search("\n".join(linhas)):
        faltas.append("uma linha `Brief-sha256:` com 64 hex")
    if nota_com_ordem(texto.split("<<<BRIEF", 1)[0]):  # EJ 64: só o cabeçalho; o corpo do brief citado não conta
        faltas.append("a `Nota:` só traz fato, nunca instrução ao conferente (verbo de ordem ou opção `--`)")
    return "; ".join(faltas) or None


def raizes_de_brief(hook):
    """`docs/briefs/` (caminho real) da raiz da sessão e de `~/.forge-contrib`, onde o Jarvis do Forge guarda os briefs."""
    return [Path(os.path.realpath(base)) / "docs" / "briefs" for base in (hook.raiz, Path.home() / ".forge-contrib")]


def ler_brief(hook, caminho):
    """Bytes do brief `caminho` (relativo ao cwd do evento), ou None: fora de `docs/briefs/` (`realpath`, com atalhos e `..`
    resolvidos), não é arquivo regular (FIFO, dispositivo) ou passa de 256 KiB. Confere o tipo antes de abrir, abre sem bloquear
    e confere de novo no descritor; lê no máximo o limite mais 1 byte."""
    real = os.path.realpath(hook.cwd() / caminho)
    if not any(base in Path(real).parents for base in raizes_de_brief(hook)):
        return None
    if not stat.S_ISREG(os.lstat(real).st_mode):
        return None
    descritor = os.open(real, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(descritor, "rb") as arquivo:
        if not stat.S_ISREG(os.fstat(arquivo.fileno()).st_mode):
            return None
        dados = arquivo.read(LIMITE_DO_BRIEF + 1)
    return dados if len(dados) <= LIMITE_DO_BRIEF else None


def hash_do_brief_diverge(hook, prompt):
    """R-BRIEF, o hash: por que a mensagem ao conferente não bate com o arquivo, ou None. Só o CABEÇALHO (antes da primeira
    linha `<<<BRIEF`) vale: exatamente uma `Arquivo:` e uma `Brief-sha256:`; `Arquivo:` e `Brief-sha256:` no corpo e nos
    blocos seguintes não contam (o Jarvis manda um brief só). Erro ao ler o arquivo bloqueia, só nesta mensagem."""
    cabecalho = []
    for linha in str(prompt or "").splitlines():
        if linha.startswith(ABRE_BLOCO):
            break
        cabecalho.append(linha)
    arquivos = [l[len("Arquivo:"):].strip() for l in cabecalho if l.startswith("Arquivo:")]
    hashes = [l for l in cabecalho if l.startswith("Brief-sha256:")]
    if len(arquivos) != 1 or len(hashes) != 1 or not VALOR_DO_HASH.match(hashes[0]):
        return "o cabeçalho precisa de uma só linha `Arquivo:` e uma só `Brief-sha256:`"
    try:
        dados = ler_brief(hook, arquivos[0])
    except (OSError, ValueError, RuntimeError):  # RuntimeError: sem HOME para achar ~/.forge-contrib
        dados = None
    if dados is None:
        return "o brief não está em docs/briefs/, não é arquivo regular, passa de 256 KiB ou não abriu"
    if hashlib.sha256(dados).hexdigest() != VALOR_DO_HASH.match(hashes[0]).group(1):
        return "o hash do brief não bate com o arquivo"
    return None


CAMINHO_DE_BRIEF = re.compile(r"docs/briefs/[^\s`'\"]+?\.md\b")
SEPARADOR_DE_TOKEN = re.compile(r"[\s`'\"]+")
MAIOR_TOKEN = 4096  # A1 da segurança g2: token maior fica fora da busca, que é quadrática nele (base64, JSON compacto)
MAXIMO_DE_BRIEFS = 4  # AG-1/C-2: acima disso, aviso e a regra fica sem efeito no lançamento
SEM_BRANCH = ("nenhuma", "\u2014")


def caminhos_de_brief(prompt):
    """Os caminhos de docs/briefs/*.md do prompt, token a token, com o prefixo do token (`~/`, absoluto); sem o prefixo
    na expressão, a busca é linear no token, e o token de mais de MAIOR_TOKEN caracteres é pulado."""
    for token in SEPARADOR_DE_TOKEN.split(prompt):
        if len(token) > MAIOR_TOKEN:
            continue
        inicio = 0
        while achado := CAMINHO_DE_BRIEF.search(token, inicio):
            yield token[inicio:achado.end()]
            inicio = achado.end()


EXCECAO_DE_BRANCH = re.compile(r"^(?:[-*] )?paralelo na mesma branch:(.*)$", re.M)
MOTIVO_MINIMO = 10  # AG-1/C-3: caracteres do motivo depois de sem_controle
CONTROLES = {"Cc", "Cf", "Zl", "Zp"}
CORTE_DO_NOME = 80
ETAPAS_DE_PARECER = ("review", "seguranca", "qa")  # Z10: o parecer não escreve a branch; o resto (e a falta de `Etapa:`) escreve


def sem_controle(texto):
    """O critério do `sem_controle` do forge-check: Cc, Cf, Zl e Zp viram um espaço só por sequência (a mensagem não forja linha)."""
    saida, anterior = [], False
    for c in str(texto):
        controle = unicodedata.category(c) in CONTROLES
        if not (controle and anterior):
            saida.append(" " if controle else c)
        anterior = controle
    return "".join(saida).strip()


def tem_excecao(texto):
    """AG-1b (AG-1/C-3): o texto do brief traz `paralelo na mesma branch: <motivo>` com motivo de 10 caracteres ou mais."""
    return any(len(sem_controle(motivo)) >= MOTIVO_MINIMO for motivo in EXCECAO_DE_BRANCH.findall(texto))


def de_escrita(fc, cabecalho):
    """Z10: o brief é de escrita na branch? `Etapa:` do cabeçalho fora de ETAPAS_DE_PARECER, ou ausente (na dúvida, escreve)."""
    etapa = re.search(fc.ETAPA_DO_CABECALHO, cabecalho, re.M)
    return not (etapa and etapa.group(1) in ETAPAS_DE_PARECER)


def branches_dos_briefs(hook, prompt, escrita=None, a_conferir=None):
    """AG-1a (E10): as `Branch:` do cabeçalho de cada brief em docs/briefs/ citado no prompt, sem `nenhuma` e `—`, em ordem.
    Brief ausente ou recusado pela `ler_brief` fica fora; outro erro sobe (quem chama registra e grava a lista vazia).
    Z10: a branch de brief de escrita (`de_escrita`) entra também em `escrita` e, sem a exceção no próprio arquivo, em `a_conferir`."""
    caminhos = list(dict.fromkeys(caminhos_de_brief(str(prompt or ""))))
    if len(caminhos) > MAXIMO_DE_BRIEFS:
        print(f"aviso: {len(caminhos)} briefs citados (máximo {MAXIMO_DE_BRIEFS}); a reserva não grava branch.", file=sys.stderr)
        hook.registrar_erro(Aviso(f"agentes: {len(caminhos)} briefs citados no prompt; a reserva saiu sem branch"))
        return []
    branches, fc = set(), None
    for caminho in caminhos:
        if caminho.startswith("~/"):
            caminho = str(Path.home() / caminho[2:])
        try:
            dados = ler_brief(hook, caminho)
        except FileNotFoundError:
            continue
        if dados is None:
            continue
        fc = fc or forge_check()  # carregado uma vez, só com brief lido
        texto = dados.decode("utf-8", "replace")
        cabecalho = fc.cabecalho_do_brief(texto)
        achada = re.search(fc.CABECALHO_DE_BRIEF_CAMPOS["Branch"], cabecalho)
        if achada and achada.group(1) not in SEM_BRANCH:
            branches.add(achada.group(1))
            if escrita is not None and de_escrita(fc, cabecalho):
                escrita.add(achada.group(1))
                if a_conferir is not None and not tem_excecao(texto):
                    a_conferir.add(achada.group(1))
    return sorted(branches)


def escritas_do_registro(registro):
    """Z10: as branches que a reserva vigente escreve: `escrita`; no registro sem a chave (anterior à 0.43.2), todas as `branches`."""
    lista = registro.get("escrita", registro.get("branches"))
    return lista if isinstance(lista, list) else []


def recusar_branch_ocupada(hook, agentes, branches):
    """Z10 (AG-1b, R-TETO): bloqueia se outra reserva vigente escreve uma das `branches` (igualdade exata)."""
    for a in agentes:
        ocupadas = escritas_do_registro(a)
        for branch in branches:
            if branch in ocupadas:
                prazo = prazo_do_registro(a, hook.expira_s())
                try:
                    hora = time.strftime("%H:%M", time.localtime(a["desde"] + prazo))
                except (OverflowError, ValueError, OSError, TypeError):  # `desde` absurdo: a recusa sai do mesmo jeito
                    hora = "?"
                tipo = sem_controle(a.get("tipo"))[:CORTE_DO_NOME]
                registrar_recusa(hook, "branch", {"ativos": len(agentes)})
                bloquear("R-TETO", f"{sem_controle(branch)[:CORTE_DO_NOME]} ocupada por {tipo} (uma delegação de escrita por branch): "
                                   f"espere o `SubagentStop` ou a expiração às {hora}",
                         cauda=f"; registro em {sem_controle(hook.run() / 'agentes.json')}")


# BRIEF-EXECUTOR-SEM-PORTAO (0.43.2): os tipos de fora do plugin que escrevem como um especialista (todas as ferramentas); o
# brief deles vale para qualquer papel (`destino_diferente` não compara).
EXECUTORES_GENERICOS = {"general-purpose", "fork", "claude"}
# D2 (decisão do dono de 09/11, M2 do review de segurança da 0.43.1): o selo vale para todo tipo que escreve; só estes, que não têm
# Write nem Edit no repositório (pesquisa, leitura, guia, busca na web, linha de status), e o conferente seguem sem ele.
# Review da 0.44.1 (B1): estes tipos vão ao papel `leitura` de hooks/conformidade.json (só de leitura); o statusline-setup edita
# arquivo e por isso exige o selo.
TIPOS_SO_DE_LEITURA = frozenset({"Explore", "Plan", "claude-code-guide", "web-fetch"})


def exige_selo(tipo):
    """P1 (0.43.1) e D2 (0.44.0): todo disparo sai com brief selado (falha fechada), menos o conferente (opcional, segue com a forma e
    o hash da mensagem, com ou sem o prefixo `forge:`) e os tipos de `TIPOS_SO_DE_LEITURA`. Tipo de outro plugin, o `general-purpose`
    sem brief e o tipo desconhecido pedem o selo: na dúvida, escreve."""
    return tipo not in (CONFERENTE, "conferente") and tipo not in TIPOS_SO_DE_LEITURA


def destino_diferente(fc, tipo, dados):
    """M3 (review de segurança da 0.43.1, 0.43.2): o motivo, se o `Agente destino:` do brief não é o papel disparado; None se é. O
    executor genérico (`EXECUTORES_GENERICOS`) faz o trabalho de qualquer papel e não tem o que comparar."""
    if tipo is None or tipo in EXECUTORES_GENERICOS:
        return None
    texto = dados.decode("utf-8", errors="replace")
    destino = (fc.grupo(r"^\s*Agente destino:\s*(\S+)", fc.cabecalho_do_brief(texto)) or "").lower().removeprefix("forge:")
    if destino != tipo.lower().removeprefix("forge:"):
        return f"o brief é para `{sem_controle(str(destino))[:CORTE_DO_NOME]}`, não para `{sem_controle(tipo)[:CORTE_DO_NOME]}`"
    return None


def selo_ausente(hook, prompt, tipo, lidos):
    """P1 (0.43.1, R-BRIEF): por que o disparo de especialista não pode sair, ou None. O prompt cita ao menos um brief em docs/briefs/
    (até MAXIMO_DE_BRIEFS); cada um citado precisa de selo com o sha256 de agora no `## Histórico` do pedido dele (`selo_do_brief`
    do forge-check, a mesma função que o `brief selar` usa para gravar). Linha `Brief-sha256:` no prompt, se houver, precisa ser o hash
    de um brief citado. Erro na leitura é falta (falha fechada, só nesta mensagem). Cada brief selado entra em `lidos` (citado, real,
    bytes), que o aviso de brief vencido (D3) relê sem abrir o arquivo de novo."""
    texto = str(prompt or "")
    caminhos = list(dict.fromkeys(caminhos_de_brief(texto)))
    if not caminhos:
        return "o prompt não cita o brief (docs/briefs/<pedido>-<papel>-<n>.md)"
    if len(caminhos) > MAXIMO_DE_BRIEFS:
        return f"{len(caminhos)} briefs citados (máximo {MAXIMO_DE_BRIEFS})"
    fc, hashes = forge_check(), set()
    for caminho in caminhos:
        real = str(Path.home() / caminho[2:]) if caminho.startswith("~/") else caminho
        try:
            dados = ler_brief(hook, real)
        except (OSError, ValueError, RuntimeError):
            dados = None
        if dados is None:
            return f"{caminho}: o brief não abriu, não está em docs/briefs/ ou passa de 256 KiB"
        motivo = fc.selo_do_brief(os.path.realpath(hook.cwd() / real), dados) or destino_diferente(fc, tipo, dados)
        if motivo:
            return motivo
        lidos.append((caminho, os.path.realpath(hook.cwd() / real), dados))
        hashes.add(hashlib.sha256(dados).hexdigest())
    citados = set(VALOR_DO_HASH.findall(texto))
    if citados - hashes:
        return "a linha `Brief-sha256:` do prompt não é o hash de um brief citado"
    return None


SHA_COMPLETO = re.compile(r"[0-9a-f]{40}")


class GitEmLote:
    """HOOK-AGENTE-PEDIDO-GRANDE (E50.1, R-TETO): durante o `brief_vencido`, as perguntas do forge-check ao git com a mesma resposta e
    sem um processo por pergunta. Com 134 linhas `conferida` no pedido, o `desde_da_branch` fazia 416 chamadas (16 s) e o vigia de
    8 s recusava o disparo. `e_ancestral(a, b)` com `b` sha40: `a` no `rev-list b` (uma chamada por `b`); fora dele, só o objeto que
    não é o próprio commit (a tag anotada) volta à chamada de sempre. `sha_do_commit(sha40)`: o `<sha>^{commit}` de um só `cat-file
    --batch-check` por raiz. Ref que não é sha40 vai às originais (nem `a..b` vira faixa, nem a quebra de linha vira outra pergunta)."""

    def __init__(self, fc):
        self.fc, self.originais = fc, (fc.e_ancestral, fc.sha_do_commit)
        self.ancestrais, self.lotes = {}, {}

    def __enter__(self):
        self.fc.e_ancestral, self.fc.sha_do_commit = self.e_ancestral, self.sha_do_commit
        return self

    def __exit__(self, *_):
        self.fc.e_ancestral, self.fc.sha_do_commit = self.originais
        for lote in self.lotes.values():
            lote.kill()
            lote.communicate()  # fecha os tubos e espera

    def e_ancestral(self, raiz, antigo, novo):
        if not SHA_COMPLETO.fullmatch(str(novo)):
            return self.originais[0](raiz, antigo, novo)
        if (raiz, novo) not in self.ancestrais:  # o `rev-list` que falha (objeto ausente) fica vazio: o `--is-ancestor` também diz não
            self.ancestrais[raiz, novo] = set(self.fc.git(raiz, "rev-list", "--end-of-options", novo)[1].split())
        if antigo in self.ancestrais[raiz, novo]:
            return True
        return self.sha_do_commit(raiz, antigo) not in (antigo, None) and self.originais[0](raiz, antigo, novo)

    def sha_do_commit(self, raiz, ref):
        if not SHA_COMPLETO.fullmatch(str(ref)):
            return self.originais[1](raiz, ref)
        if raiz not in self.lotes:
            # GIT-FORA-DO-PONTO-UNICO (A6 do #996): a receita do `git` do forge-check, que não aceita stdin aos poucos: sem as
            # GIT_* herdadas, com `GIT_NEUTRO` e sem transporte (no clone parcial, o objeto ausente não roda o `uploadpack` da pasta)
            env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | self.fc.GIT_SEM_TRANSPORTE
            self.lotes[raiz] = subprocess.Popen(["git", "-C", str(raiz), *self.fc.GIT_NEUTRO, "cat-file",
                                                 "--batch-check=%(objectname) %(objecttype)"],
                                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)
        lote = self.lotes[raiz]
        lote.stdin.write(f"{ref}^{{commit}}\n")
        lote.stdin.flush()
        achado = lote.stdout.readline().split()
        return achado[0] if achado[1:] == ["commit"] else None


def avisos_de_brief_vencido(hook, lidos):
    """D3 (0.44.0): para cada brief selado (`lidos`, de `selo_ausente`: caminho citado, caminho real e bytes), as correções que o
    `brief selar` faria hoje (`brief_vencido` do forge-check, com o git em lote: `GitEmLote`). Só avisa: qualquer erro registra e
    devolve [], nunca barra o disparo."""
    try:
        fc = forge_check()
        with GitEmLote(fc):
            return [f"{caminho}: {linha}" for caminho, real, dados in lidos for linha in fc.brief_vencido(hook.raiz, real, dados)]
    except Exception as erro:  # noqa: BLE001 - o aviso nunca troca o disparo por recusa
        hook.registrar_erro(erro)
        return []


def aviso_de_brief_vencido(avisos):
    """D3: a linha `R-BRIEF: aviso` com o caminho de volta (selar de novo), ou None."""
    if avisos:
        return mensagem("R-BRIEF", f"aviso: brief vencido depois do selo ({sem_controle('; '.join(avisos))}); o disparo segue. "
                                   "Rode `forge-check brief selar` de novo para o especialista ler a base e as decisões de agora.")
    return None


def avisar(textos_do_aviso):
    """D3 e H2: cada aviso numa linha do stderr e todos num só `systemMessage` (código 0); um JSON só no stdout."""
    linhas = [t for t in textos_do_aviso if t]
    if linhas:
        print("\n".join(linhas), file=sys.stderr)
        print(json.dumps({"systemMessage": " ".join(linhas)}, ensure_ascii=False))


MOTIVOS_DA_RECUSA = frozenset({"memoria", "teto", "duplicado", "pesado", "branch"})  # conjunto fechado: nunca texto do disparo


def numero_da_recusa(valor, forma):
    """Número finito na `forma` (`%.2f`, `%d`); ausente, texto, bool, NaN ou infinito saem `-` (RN-6)."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
        return "-"
    return forma % valor


def anexar_ao_log(hook, nome, linha):
    """Uma linha ASCII em `nome`, na pasta do estado, sem seguir link nem esperar FIFO, girando em `<nome>.1` no limite do
    `erros.log`. Quem chama cala a falha."""
    pasta = hook.run()
    log = pasta / nome
    estado = os.lstat(log) if os.path.lexists(log) else None
    if estado and stat.S_ISREG(estado.st_mode) and estado.st_size > LIMITE_LOG:
        os.replace(log, pasta / f"{nome}.1")
    fd = os.open(log, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        if stat.S_ISREG(os.fstat(fd).st_mode):
            os.write(fd, linha.encode("ascii"))
    finally:
        os.close(fd)


def registrar_liberacao(hook, aid, status, motivo="notificacao"):
    """C11: a liberação vira uma linha em `liberacoes.log`: hora, id, status e motivo, nunca a descrição. Cala a falha."""
    try:
        anexar_ao_log(hook, "liberacoes.log", f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {hook.nome} R-TETO id={aid} "
                                              f"status={status} motivo={motivo}\n")
    except Exception:  # noqa: BLE001 - o log nunca devolve o registro nem barra o hook
        pass


def registrar_vencidos(hook, vencidos):
    """BP3-S3: cada interrompido que passou de expiracao_horas sem retomada vira uma linha no `liberacoes.log` (id só se tem a
    forma de agente, senão `-`; nunca a descrição)."""
    for item in vencidos:
        ident = item.get("id")
        registrar_liberacao(hook, ident if isinstance(ident, str) and ID_DE_AGENTE.fullmatch(ident) else "-", "interrompido",
                            "interrompido_vencido")


def registrar_recusa(hook, motivo, campos=None):
    """RN-6: a recusa do R-TETO vira uma linha em `recusas.log` da pasta do estado (`hook._run` do clone ou `.forge/run/`):
    hora, hook, regra, números (`mem_gb=`, `nproc=`, `ativos=`) e o motivo de `MOTIVOS_DA_RECUSA`, nunca a descrição nem o
    comando. Abre sem seguir link nem esperar FIFO, gira em `recusas.log.1` no limite do `erros.log` e cala qualquer falha:
    registrar nunca troca a recusa por liberação."""
    try:
        if motivo not in MOTIVOS_DA_RECUSA:
            return
        campos = campos or {}
        numeros = " ".join(f"{chave}={numero_da_recusa(campos.get(chave), forma)}"
                           for chave, forma in (("mem_gb", "%.2f"), ("nproc", "%d"), ("ativos", "%d")))
        anexar_ao_log(hook, "recusas.log", f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {hook.nome} R-TETO {numeros} motivo={motivo}\n")
    except Exception:  # noqa: BLE001 - registrar a recusa nunca a troca por liberação
        pass


def entrada_e_tipo(hook):
    """A entrada do disparo (objeto vazio sem ela) e o tipo do agente (`general-purpose` sem ele)."""
    entrada = hook.campo("tool_input") or {}
    return entrada, str(entrada.get("subagent_type") or "general-purpose")


ESTADO_ILEGIVEL = "registro de agentes ilegível (agentes.json da pasta do estado)"
# o try da A3 cobre o `hook.projeto` e o `hook.config()`: a mensagem cita os dois, sem dizer qual falhou (o erros.log diz)
CONFIG_ILEGIVEL = "configuração ilegível ou projeto não localizado (.forge/config.json ou a raiz; erro no erros.log)"


def recusar_ilegivel(evento, onde):
    """HOOK-ESTADO-ILEGIVEL-LIBERA: no PreToolUse (disparo e retomada), recusa com R-TETO, sem o conteúdo do arquivo; no
    SubagentStart e no SubagentStop, volta (saída 0, não há o que impedir), sem gravar nada. Quem chama já registrou o erro."""
    if evento == "PreToolUse":
        bloquear("R-TETO", f"{onde}; nenhum disparo até o dono conferir o arquivo no terminal (R-DECISAO).")


COMO_SELAR = ("sele o brief com `forge-check brief selar --arquivo <brief> --pedido <id>` e cite o caminho dele no prompt (o selo "
              "vale para o sha256 de agora).")


def conferir_brief(hook):
    """R-BRIEF do disparo (forma e hash da mensagem ao conferente, selo do especialista): (briefs selados lidos, texto da recusa
    ou None). HOOK-ERRO-LIBERA (C7): roda antes da leitura do estado e não depende dela; qualquer exceção aqui é recusa. Quem
    chama recusa depois de gravar a liberação de agente morto (TRAVA-AGENTE-MORTO, C5), e recusa mesmo se o estado falhar."""
    lidos = []
    try:
        entrada, tipo = entrada_e_tipo(hook)
        faltas = mensagem_sem_forma(entrada.get("prompt")) if tipo == CONFERENTE else None
        if faltas:
            return lidos, ("gere a mensagem ao conferente com `forge-check brief mensagem` e envie-a (cabeçalho, caminho e hash); "
                           f"faltou: {faltas}.")
        divergencia = hash_do_brief_diverge(hook, entrada.get("prompt")) if tipo == CONFERENTE else None
        if divergencia:
            return lidos, f"{divergencia}; gere de novo com `forge-check brief mensagem` e envie-a."
        if not exige_selo(tipo):
            return lidos, None
        try:
            sem_selo = selo_ausente(hook, entrada.get("prompt"), tipo, lidos)
        except Exception as erro:  # noqa: BLE001 - falha fechada: sem prova do selo, o especialista não sai
            hook.registrar_erro(erro)
            sem_selo = "erro ao conferir o selo (registrado no erros.log)"
    except Exception as erro:  # noqa: BLE001 - C7: sem prova da forma ou do hash, o disparo não sai
        hook.registrar_erro(erro)
        sem_selo = "erro ao conferir o brief do disparo (registrado no erros.log)"
    if sem_selo:
        return lidos, f"{sem_selo}; {COMO_SELAR}"
    return lidos, recusa_da_copia(hook, [dados.decode("utf-8", "replace") for _c, _r, dados in lidos])  # M10: o brief selado


def recusar_pela_maquina(hook, agentes, agora, medida):
    """MP3: a parte da máquina, por último (a vaga que a recusa conta já é do disparo); ilegível recusa (falha fechada).
    TETO-MAQUINA-PELA-MEMORIA: com a memória medida (a trava do piso já passou), o total é a soma do `teto_configurado` dos
    projetos ativos; sem a medida a trava não vale, e sem `teto_agentes` num deles, o total é o de antes (`teto_adaptativo`)."""
    carga, memoria, total, nproc = medida
    cauda = "espere um agente terminar antes de lançar outro"
    try:
        teto_de = None if memoria is None else teto_configurado
        vez = Maquina(hook, agora).recusa(len(agentes), teto_adaptativo(carga, memoria, total, nproc), teto_de)
    except Ilegivel as erro:
        hook.registrar_erro(erro)
        vez, cauda = f"registro da máquina ilegível: {erro}", "o usuário pode apagá-lo; o uso se refaz no próximo evento"
    except Exception as erro:  # noqa: BLE001 - sem ler a máquina, o disparo não sai
        hook.registrar_erro(erro)
        vez = f"registro da máquina ilegível ({_maquina.PASTA}; registrado no erros.log)"
    if vez:
        registrar_recusa(hook, "teto", {"mem_gb": memoria, "nproc": nproc, "ativos": len(agentes)})
        bloquear("R-TETO", f"{vez}; {cauda}.")


def uso_do_disparo(hook):
    """RESERVA-NAO-CAI-NO-FIM: o `tool_use_id` do PreToolUse, que o `SubagentStart` e o `SubagentStop` casam com o meta do agente."""
    uso = hook.campo("tool_use_id")
    return {"tool_use_id": uso} if isinstance(uso, str) and USO_DE_AGENTE.fullmatch(uso) else {}


def lancar(hook, agentes, agora, lidos):
    """Recusa (duplicado, memória, teto, branch ocupada) ou reserva o disparo; devolve o que os avisos pedem (brief vencido e
    branches de escrita), emitidos só depois do estado gravado (o erro do aviso não leva a reserva)."""
    entrada, tipo = entrada_e_tipo(hook)
    vencido = avisos_de_brief_vencido(hook, lidos) if exige_selo(tipo) else []
    descricao = " ".join(str(entrada.get("description") or "").split())
    for a in agentes:
        if descricao and a.get("tipo") == tipo and a.get("descricao") == descricao:
            registrar_recusa(hook, "duplicado", {"ativos": len(agentes)})
            bloquear("R-TETO", f"já há um agente {tipo} ativo com a descrição \"{descricao[:60]}\"; "
                               "não relance, espere o resultado dele.")
    carga, memoria, total = medir()
    nproc = nucleos()
    for variavel in ("FORGE_NPROC", "FORGE_PROC", "FORGE_CGROUP"):  # substituem a medida real: ficam registrados
        if os.environ.get(variavel):
            hook.registrar_escape(f"{variavel}={os.environ[variavel]} substitui a medida real do teto de agentes")
    piso = piso_de_memoria(hook.config())
    if carga_alta(carga, memoria, total, nproc, piso):  # vale para qualquer teto: teto_agentes e teto_maximo não desligam
        livre = os.environ.get("FORGE_CARGA_LIVRE") == "1"  # escape só do dono: pula só a trava de memória
        projetos = ler_projetos_ativos() if livre else []  # MP5: o escape só vale com um projeto ativo
        if livre and projetos is not None and len(projetos) < 2:
            hook.registrar_escape(f"FORGE_CARGA_LIVRE=1 liberou o disparo com memória baixa ({memoria:.1f} GB disponíveis, piso {piso:.1f} GB)")
        else:
            registrar_recusa(hook, "memoria", {"mem_gb": memoria, "nproc": nproc, "ativos": len(agentes)})
            if livre:  # MP5: a recusa diz o motivo e a saída, dentro do LIMITE_MENSAGEM
                motivo = "registro de projetos ilegível" if projetos is None else f"{len(projetos)} projetos ativos"
                bloquear("R-TETO", f"memória baixa ({memoria:.1f} GB; piso {piso:.1f} GB); FORGE_CARGA_LIVRE=1 recusado: {motivo} "
                                   "(MP5: só vale com um projeto ativo); feche a sessão de outro projeto ou espere memória liberar.")
            bloquear("R-TETO", f"memória baixa ({memoria:.1f} GB disponíveis; piso {piso:.1f} GB, `piso_memoria_gb` em .forge/config.json): "
                               "nenhum agente novo; espere memória liberar; só o dono: FORGE_CARGA_LIVRE=1.")
    teto, motivo = calcular_teto(hook.config(), ritmo=ritmo_do_projeto(hook.config()))
    if len(agentes) >= teto:
        registrar_recusa(hook, "teto", {"mem_gb": memoria, "nproc": nproc, "ativos": len(agentes)})
        bloquear("R-TETO", f"{len(agentes)} agentes ativos, teto {teto} ({motivo}); "
                           "espere um terminar antes de lançar outro.")
    escrita, a_conferir = set(), set()
    try:  # AG-1a (G-3): depois do teto e só calcula; o erro registra e a reserva sai com a lista vazia
        branches = branches_dos_briefs(hook, entrada.get("prompt"), escrita, a_conferir) if tipo != CONFERENTE else []
    except Exception as erro:  # noqa: BLE001 - a exceção não pode levar a reserva (o executar liberaria sem ela)
        hook.registrar_erro(erro)
        branches, escrita, a_conferir = [], set(), set()
    recusar_branch_ocupada(hook, agentes, sorted(a_conferir))  # Z10: fora do try, sobre a lista pronta
    recusar_pela_maquina(hook, agentes, agora, (carga, memoria, total, nproc))  # depois da branch: a vaga só conta se sai
    agentes.append({"id": None, "tipo": tipo, "descricao": descricao, "desde": agora, "branches": branches,
                    "escrita": sorted(escrita), "briefs": briefs_da_reserva(lidos), **da_sessao(hook), **uso_do_disparo(hook)})
    return vencido, escrita


def uso_do_agente(hook, aid):
    """RESERVA-NAO-CAI-NO-FIM: o `toolUseId` que lançou o agente `aid` (o meta do subagente, ao lado do transcript da sessão); None
    quando não se prova (sem transcript, sem meta, id fora da forma): aí vale o casamento por id de antes."""
    try:
        real = transcript_da_sessao(hook)
        uso = tool_use_do_meta(real, aid) if real and isinstance(aid, str) and ID_DE_AGENTE.fullmatch(aid) else None
    except Exception:  # noqa: BLE001 - sem prova, o casamento por id de antes (nunca derruba o evento)
        return None
    return uso if isinstance(uso, str) and USO_DE_AGENTE.fullmatch(uso) else None


def e_do_agente(registro, aid, uso):
    """O registro foi gravado pelo agente `aid`? O `tool_use_id` do disparo, quando os dois lados o têm, vale mais que o id:
    agentes do mesmo tipo disparados juntos podem ter trocado o id na reserva; sem ele, o id."""
    if uso and registro.get("tool_use_id"):
        return registro["tool_use_id"] == uso
    return registro.get("id") == aid


def iniciar(hook, agentes, autores, agora):
    aid, tipo = hook.campo("agent_id"), str(hook.campo("agent_type") or "")
    retomado = next((a for a in agentes if aid and a.get("id") == aid and a.get("tipo") == RETOMADA), None)
    if retomado is not None:  # H2: o sinal do retomado; a reserva curta da retomada vira a do agente (expiracao_horas)
        retomado.update(tipo=tipo, desde=agora)
        return
    if not aid or any(a.get("id") == aid for a in agentes):
        return
    dono = da_sessao(hook)
    escrita = escrita_do_autor(autores, aid)
    if escrita:  # H2-RESERVA-DA-RETOMADA-PRAZO: o retomado que começa depois do prazo curto reserva de novo as branches dele
        ocupadas = {b for a in agentes for b in escritas_do_registro(a)}
        tomadas = [b for b in escrita if b in ocupadas]
        if tomadas:  # H2-RETOMADO-CONFLITO: o retomado roda de qualquer jeito; o conflito vai ao erros.log, que o vigia mostra no Stop
            hook.registrar_erro(RuntimeError(f"H2-RETOMADO-CONFLITO R-TETO: retomado {aid} segue com "
                                             f"{sem_controle(', '.join(tomadas))[:CORTE_DO_NOME]} (outra reserva de escrita viva)"))
        agentes.append({"id": aid, "tipo": tipo, "descricao": "", "desde": agora, "branches": escrita, "escrita": escrita, **dono})
        return
    # Com sessão provada, só a reserva da mesma sessão (ou a antiga, sem sessão) casa: o agente de outra sessão não herda o
    # pid dela. Sem sessão provada, casa como antes, mas o registro perde o pid (abaixo).
    reservas = sorted((a for a in agentes if not a.get("id") and (not dono or not a.get("sessao") or a["sessao"] == dono["sessao"])),
                      key=lambda a: a["desde"])
    uso = uso_do_agente(hook, aid)
    if uso:  # primeiro a reserva do próprio disparo; só sem ela, a antiga (sem `tool_use_id`); a de outro `tool_use_id` não casa por tipo
        reservas = [a for a in reservas if a.get("tool_use_id") == uso] or [a for a in reservas if not a.get("tool_use_id")]
    # O tipo informado pode vir com ou sem o prefixo do plugin; na dúvida, a reserva mais antiga.
    par = next((a for a in reservas if str(a.get("tipo")) == tipo), None) \
        or next((a for a in reservas if str(a.get("tipo")).split(":")[-1] == tipo.split(":")[-1]), None) \
        or (reservas[0] if reservas else None)
    if par is None:
        agentes.append({"id": aid, "tipo": tipo, "descricao": "", "desde": agora, **dono})
    else:
        par.update(id=aid, desde=agora)
        if not dono:  # sem como provar de que sessão é o evento: o pid da reserva não vale para este agente
            for chave in ("pid", "pidns", "sessao"):
                par.pop(chave, None)


def principal(hook):
    evento, ferramenta = hook.campo("hook_event_name"), hook.campo("tool_name")
    if evento not in EVENTOS or (evento == "PreToolUse" and ferramenta not in FERRAMENTAS | {RETOMADA}):
        return
    try:  # A3 (R5): a configuração ilegível (o `hooks_desligados` e o teto saem dela) não desliga o teto
        raiz = hook.projeto(hook.cwd(), clone_do_forge=True)
        if raiz is not None:
            ler_config(hook)
    except Exception as erro:  # noqa: BLE001 - HOOK-ESTADO-ILEGIVEL-LIBERA: sem a configuração, o disparo não sai
        hook.registrar_erro(erro)
        recusar_ilegivel(evento, CONFIG_ILEGIVEL)
        return
    if raiz is None:
        return
    pasta_ilegivel = False
    try:  # a pasta do estado do clone: o erro dela não leva o R-BRIEF junto (C7)
        sem_estado = e_clone_do_forge(raiz) and not fixar_estado_do_clone(hook, raiz)
    except Exception as erro:  # noqa: BLE001 - A2 (R4): a pasta que não se fixa é estado ilegível, depois do R-BRIEF
        hook.registrar_erro(erro)
        sem_estado = pasta_ilegivel = True
    lidos, recusa = conferir_brief(hook) if evento == "PreToolUse" and ferramenta != RETOMADA else ([], None)  # C7: antes do estado
    if sem_estado:
        recusa and bloquear("R-BRIEF", recusa)
        if pasta_ilegivel:
            recusar_ilegivel(evento, ESTADO_ILEGIVEL)
        return
    if recusa is None:
        try:
            atualizar_estado(hook, evento, ferramenta, lidos)
        except EstadoIlegivel as erro:  # A1: nenhum evento regrava o arquivo ilegível; o disparo recusa
            hook.registrar_erro(erro)
            recusar_ilegivel(evento, ESTADO_ILEGIVEL)
        return
    try:  # C7: a recusa não depende do estado; a liberação de agente morto se grava antes dela (TRAVA-AGENTE-MORTO, C5)
        atualizar_estado(hook, evento, ferramenta, lidos, recusa)
    except Exception as erro:  # noqa: BLE001 - o estado que falha não leva o R-BRIEF junto
        hook.registrar_erro(erro)
    bloquear("R-BRIEF", recusa)


def atualizar_estado(hook, evento, ferramenta, lidos, recusa=None):
    """Lê o agentes.json, grava a liberação de agente morto e decide o evento; com `recusa` (R-BRIEF), recusa logo depois da
    liberação gravada."""
    with hook.trava():
        arquivo = hook.run() / "agentes.json"
        agora = time.time()
        estado = ler_estado(arquivo)  # HOOK-ESTADO-ILEGIVEL-LIBERA: o ilegível lança, nunca vira lista vazia
        liberacao = Liberacao(hook, agora)
        agentes = vigentes(estado.get("agentes", []), agora, hook.expira_s(), liberacao)
        lapides = (lapides_vigentes(estado, agora, hook.expira_s()) + [lapide(r, agora) for r, _ in liberacao.soltos])[-LAPIDES_MAX:]
        autores = autores_vigentes(estado, agora, hook.expira_s())  # H2
        interrompidos, vencidos = interrompidos_vigentes(estado, agora, hook.expira_s())  # BP3-S3
        caidos = caidos_da_sessao(estado.get("agentes", []), agora, hook.expira_s())
        caidos += caidos_por_tempo(estado.get("agentes", []), agora, hook.expira_s(), liberacao.status,
                                  hook.campo("session_id"))  # M2-REFILA-POR-TEMPO
        interrompidos = (interrompidos + caidos)[-INTERROMPIDOS_MAX:]
        pendente = None
        if liberacao.soltos:  # C5: a liberação se grava antes de qualquer recusa abaixo
            gravar_json(arquivo, {"agentes": agentes, "lapides": lapides, "autores": autores, "interrompidos": interrompidos})
            for registro, status in liberacao.soltos:
                registrar_liberacao(hook, registro["id"], status)
            registrar_vencidos(hook, vencidos)
            vencidos = []
        if recusa:
            bloquear("R-BRIEF", recusa)
        if evento == "PreToolUse" and ferramenta == RETOMADA:
            recusar_retomada(hook, agentes, lapides)
            recusar_retomada_sem_copia(hook, autores)  # M14 (2): antes da reserva
            reservar_retomada(hook, agentes, autores, agora)
            entrada = hook.campo("tool_input")
            interrompidos = fechar_por_retomada(interrompidos, entrada.get("to") if isinstance(entrada, dict) else None)
        elif evento == "PreToolUse":
            agentes, autores = encerrar_conferidos(hook, agentes, autores, agora)  # AGENTE-ENCERRA-NA-ENTREGA: antes do teto
            pendente = lancar(hook, agentes, agora, lidos)
            interrompidos = fechar_por_relancamento(interrompidos, agentes[-1])  # só chega aqui com a reserva feita
        elif evento == "SubagentStart":
            iniciar(hook, agentes, autores, agora)
        else:
            aid = hook.campo("agent_id")
            uso = uso_do_agente(hook, aid) if aid else None  # RESERVA-NAO-CAI-NO-FIM: cai a reserva que este agente gravou
            parados = [a for a in agentes if aid and e_do_agente(a, aid, uso)]
            interrompidos = fechar_por_retomada(interrompidos, aid)  # M2-REFILA-POR-TEMPO: o fim do agente que caiu por tempo o fecha
            autores = guardar_autores(autores, parados, agora, sessao_do_evento(hook))
            agentes = [a for a in agentes if not any(a is p for p in parados)]
        carimbar_vida(agentes, agora)  # I-241: a última vida deste namespace
        gravar_json(arquivo, {"agentes": agentes, "lapides": lapides, "autores": autores, "interrompidos": interrompidos})
        registrar_vencidos(hook, vencidos)  # BP3-S3: depois do estado gravado
        try:  # MP3: o uso deste projeto na máquina depois do evento; o erro não muda o evento
            Maquina(hook, agora).anotar(len(agentes))
        except Exception as erro:  # noqa: BLE001 - o ilegível segue recusando o próximo disparo
            hook.registrar_erro(erro)
    if pendente:  # H2: depois de gravar a reserva; o aviso só informa
        vencido, escrita = pendente
        retomaveis = autores_retomaveis(autores, agentes, lapides, escrita, hook.campo("session_id"))
        avisar([aviso_de_brief_vencido(vencido), aviso_de_autor(retomaveis)])


# VIGIA-AGENTES-PESADO (decisão do dono, 24/11): o vigia de prazo do `_comum` recusa o disparo e a retomada que não decidem
# até aqui (R-TETO), em vez de o timeout de 10 s do hooks.json liberá-los; só a leitura do transcript tem 2 s
# (PRAZO_DA_LEITURA_S), então o prazo comum de 3 s não basta.
PRAZO_DO_HOOK_S = 8.0

# AGENTE-PRESO-SEM-BAIXA (v048 E12.2, ordem do dono 28/11 07:48 item 1): o comando oficial para limpar o registro,
# `python3 <plugin>/hooks/agentes.py --limpar` na pasta do projeto. Aplica as mesmas provas do hook (prazo, sessão morta e a
# notificação terminal no transcript de cada sessão do registro) e nada mais: não há baixa por escolha (TRAVA-AGENTE-MORTO).
LIMPAR = "--limpar"


def transcripts_da_sessao(sessao):
    """Os `~/.claude/projects/*/<sessao>.jsonl` da sessão do registro; o UUID fora da forma não procura nada."""
    if not (isinstance(sessao, str) and SESSAO_UUID.fullmatch(sessao)):
        return []
    return sorted((Path.home() / ".claude" / "projects").glob(f"*/{sessao}.jsonl"))


def limpar(pasta):
    """Dá baixa no que se prova parado e diz quantos registros ficaram; 1 sem projeto ou com o registro ilegível (que não regrava)."""
    hook = Hook("agentes")
    raiz = hook.projeto(pasta, clone_do_forge=True)
    if raiz is None or (e_clone_do_forge(raiz) and not fixar_estado_do_clone(hook, raiz)):
        print(f"agentes.py {LIMPAR}: fora de um projeto do Forge", file=sys.stderr)
        return 1
    arquivo = hook.run() / "agentes.json"
    try:
        antes = ler_estado(arquivo).get("agentes", [])
        sessoes = sorted({a.get("sessao") for a in antes if isinstance(a, dict) and isinstance(a.get("sessao"), str)})
        for sessao in sessoes or [None]:
            achados = transcripts_da_sessao(sessao)
            hook.entrada = {"hook_event_name": "Stop", "cwd": str(pasta), "session_id": sessao,
                            "transcript_path": str(achados[0]) if len(achados) == 1 else None}  # dois: nenhum vale
            atualizar_estado(hook, "Stop", None, [])
        depois = ler_estado(arquivo).get("agentes", [])
    except EstadoIlegivel as erro:
        print(f"agentes.py {LIMPAR}: R-TETO {erro}; nada regravado", file=sys.stderr)
        return 1
    print(f"agentes.py {LIMPAR}: {len(antes)} registro(s) antes, {len(depois)} depois; a baixa por notificação vai ao liberacoes.log")
    return 0


if __name__ == "__main__" and sys.argv[1:] == [LIMPAR]:
    sys.exit(limpar(Path.cwd()))
elif __name__ == "__main__":
    executar("agentes", principal, clone_do_forge=True, regra_do_prazo="R-TETO", prazo_do_hook=PRAZO_DO_HOOK_S)
