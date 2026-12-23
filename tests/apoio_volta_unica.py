"""Apoio da classe do corpus da volta única (LOTE-LEITURA-HOOK): o corpus, as constantes, o gerador e os auxiliares
que os módulos `tests/test_hooks_volta_*.py` compartilham. Não é módulo de teste (HOOKS-CORPUS-RAPIDO)."""

import ast
import concurrent.futures
import contextlib
import functools
import itertools
import json
import os
import random
import re
import resource
import shlex
import shutil
import signal
import string
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


# As funções até o import de `test_hooks` vêm antes dele, que as importa de volta no fim (ciclo resolvido nas duas ordens).
def nucleos_do_processo():
    """Os núcleos do processo, pela afinidade (respeita cpuset) com recuo para `os.cpu_count()`; `None` se não der.
    Não lê `FORGE_NPROC`: essa variável é dos fixtures e não dimensiona o portão (N-CI, C-1)."""
    try:
        return len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count()
    except OSError:
        return None


TETO_DO_FATOR_DE_CARGA = 2


def fator_de_carga(carga=None, nucleos=None):
    """TESTE-TEMPO-CARGA: quanto a máquina está acima de um processo por núcleo, `carga / núcleos` (média de 1 min de
    `os.getloadavg`), preso entre 1 e `TETO_DO_FATOR_DE_CARGA`. Máquina folgada dá 1 (o limite é o de sempre); carga
    ilegível dá 1. O teto de 2 mantém a regressão real à vista: defeito que passa do dobro do limite falha mesmo sob carga."""
    try:
        carga = os.getloadavg()[0] if carga is None else carga
    except OSError:
        return 1.0
    nucleos = nucleos or nucleos_do_processo() or 1
    return min(float(TETO_DO_FATOR_DE_CARGA), max(1.0, carga / nucleos))


def menor_custo(medir, limite, vezes=3):
    """TESTE-HEREDOCS-ORCAMENTO-ESTAVEL: a menor de até `vezes` medidas de `medir()` (tuplas que começam pelo custo), parando
    na primeira abaixo do `limite`. A máquina carregada só soma ao custo medido (troca de contexto, cache e SMT disputados),
    nunca tira: a menor medida é a do código, e o limite segue o mesmo. Código acima do orçamento passa dele em toda vez."""
    melhor = medir()
    for _ in range(vezes - 1):
        if melhor[0] < limite:
            break
        melhor = min(melhor, medir())
    return melhor

from test_forge import RAIZ, ambiente_limpo  # noqa: E402
from test_hooks import (  # noqa: E402,F401  (os módulos test_hooks_volta_* importam daqui)
    FIXTURES,
    Fixture,
    HOOKS,
    Hooks,
    PRAZO_DA_DECISAO_NOS_TESTES,
    PRAZO_DO_CLAUDE_CODE_S,
    PRAZO_GIT_NOS_TESTES,
    modulos_dos_hooks,
    montar_proc,
    rodar,
    texto,
    trabalhadores_do_pool)


def trabalhadores_do_limite_de_cpu():
    """O divisor do limite de CPU do corpus: `max(1, min(4, nproc // 2))`, a conta de antes do pool por subprocesso. Fica
    separada do pool (`trabalhadores_do_pool`): subir o pool não afrouxa o limite (N-CI, C-3)."""
    return max(1, min(4, (os.cpu_count() or 2) // 2))


def limite_de_cpu_do_corpus():
    """90 s de CPU por trabalhador do lote (PROP-TEMPO-CPU, decisão do dono de 2026-10-27: cabe no runner do CI)."""
    return 90 * trabalhadores_do_limite_de_cpu()


def limite_de_cpu_do_corpus_sob_carga(carga=None, nucleos=None):
    """TESTE-CPU-CORPUS: o limite de CPU do corpus vezes o `fator_de_carga` (1 a 2). A CPU gasta cresce com a máquina
    disputada (cache, SMT, CI com jobs vizinhos); o fator mede essa disputa na hora e não afrouxa além do dobro."""
    return limite_de_cpu_do_corpus() * fator_de_carga(carga, nucleos)


class MedidaDeCpu:
    """O tempo de CPU de um trecho, e não o do relógio (PROP-TEMPO-CPU): `time.process_time()` (o processo, com as threads)
    mais `ru_utime + ru_stime` de `RUSAGE_CHILDREN` (os filhos já esperados). O runner carregado alonga o relógio, mas não o
    que o trecho gasta; o limite dos testes de desempenho é do custo da decisão, e não da fila da máquina."""

    @staticmethod
    def _filhos():
        uso = resource.getrusage(resource.RUSAGE_CHILDREN)
        return uso.ru_utime + uso.ru_stime

    def __enter__(self):
        self._cpu, self._filhos_antes, self._relogio = time.process_time(), self._filhos(), time.monotonic()
        return self

    def __exit__(self, *_):
        self.cpu = (time.process_time() - self._cpu) + (self._filhos() - self._filhos_antes)
        self.relogio = time.monotonic() - self._relogio
        return False

    def texto(self):
        return f"CPU {self.cpu:.2f} s, relógio {self.relogio:.2f} s"


# CORPUS-CUSTO-CONTADOR (v0478 E41.1): o portão de custo do corpus conta trabalho, e não segundos de CPU. O mesmo lote
# (557 execuções do hook, 4631 chamadas de subprocesso) gastou 125,5 s de CPU com a máquina livre e 142,1 s sob carga
# na máquina do autor, e 127 s e 185 s no CI: a CPU de cada chamada cresce com a disputa de cache e de núcleo, e o
# número de chamadas não. Cada processo Python do hook carrega este `sitecustomize` (pelo `PYTHONPATH` do fixture) e
# anota no seu registro a própria execução, cada subprocesso que abre (pelos eventos de auditoria) e cada `time.sleep`
# do código do hook (a espera do `Popen.wait` da biblioteca padrão, que varia com a máquina, fica fora).
# Volta única (v0478 E41.5): também os passos do interpretador no código do repositório (o do hook e o do
# `bin/forge-check` que ele carrega), por `sys.monitoring` (Python 3.12+): cada chamada que esse código faz (a função
# Python ou C), cada função dele que começa e cada volta de laço (o salto para trás). A CPU gasta no Python do hook vira
# passo contado: a chamada a mais (o `sum(range(20000000))` da sonda S1 do review) e a volta de laço a mais. Não vira
# passo o trabalho de dentro de uma chamada C que já existia (a regex que ficou catastrófica no motor `re`, o mesmo
# `sum` sobre um iterável maior). Só liga com as duas variáveis do contador no ambiente do teste: em produção não há
# `sitecustomize` nem variável, e o contador só conta (as funções devolvem `None` ou `DISABLE`, nada da decisão muda).
# A contagem é a mesma de uma rodada para outra só com duas coisas fora dela: o `HOME` do hook é uma pasta vazia do
# contador (com o `HOME` de quem roda, o `forge-check` lia os briefs de `~/.forge-contrib`, que mudam com a máquina e com
# o tempo, e o CI não tem), e a entrada que vai até o prazo de produção roda sem os passos do interpretador (ela anda
# até o prazo tanto quanto a máquina deixa).
SITE_DO_CONTADOR = """\
import os, sys, time
_pasta = os.environ.get("FORGE_TESTE_TRABALHO")
if _pasta:
    _registro, _dormir = os.path.join(_pasta, str(os.getpid())), time.sleep
    _alvo = os.environ.pop("FORGE_TESTE_TRABALHO_AMBIENTE", "")  # só o hook o recebe; os filhos herdam o ambiente cheio
    if _alvo.isdigit():
        for _i in range(int(_alvo) - len(os.environ)):
            os.environ[f"ENCHIMENTO_DO_CONTADOR_{_i}"] = ""
    def _anotar(linha):
        fd = os.open(_registro, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(fd, (linha + "\\n").encode())
        finally:
            os.close(fd)
    _biblioteca = os.path.dirname(os.__file__) + os.sep
    def _contar(evento, argumentos):
        # O `subprocess` do 3.13+ abre o filho por `os.posix_spawn` também com `close_fds` e já contou o `Popen`.
        if evento == "os.posix_spawn" and sys._getframe(1).f_code.co_filename.startswith(_biblioteca):
            return
        if evento in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.exec", "os.fork", "os.forkpty"):
            _anotar("subprocesso")
    def _sono(segundos):  # o evento `time.sleep` da auditoria só existe do Python 3.13 em diante
        if not sys._getframe(1).f_code.co_filename.startswith(_biblioteca):  # a espera do `subprocess` não é do hook
            _anotar(f"sono {float(segundos)!r}")
        _dormir(segundos)
    _anotar("execucao")
    sys.addaudithook(_contar)
    time.sleep = _sono
    _codigo, _monitor = os.environ.get("FORGE_TESTE_TRABALHO_CODIGO"), getattr(sys, "monitoring", None)
    if _codigo and _monitor:  # o trabalho do interpretador: só o código do repositório, que é o do hook
        import atexit
        _prefixo, _fora, _passos = os.path.join(_codigo, ""), _monitor.DISABLE, [0]
        def _chamada(codigo, deslocamento, chamado, primeiro):  # cada chamada feita pelo hook, Python ou C
            if not codigo.co_filename.startswith(_prefixo):  # chamada de fora do hook: o lugar deixa de avisar
                return _fora
            _passos[0] += 1
        def _inicio(codigo, deslocamento):  # cada função do hook que começa, também quando a biblioteca a chama
            if not codigo.co_filename.startswith(_prefixo):  # função de fora do hook
                return _fora
            _passos[0] += 1
        def _salto(codigo, origem, destino):  # cada volta de laço do hook (o salto para trás)
            if destino > origem or not codigo.co_filename.startswith(_prefixo):
                return _fora
            _passos[0] += 1
        _eventos, _ferramenta = _monitor.events, _monitor.PROFILER_ID
        _monitor.use_tool_id(_ferramenta, "forge-contador")
        _monitor.register_callback(_ferramenta, _eventos.CALL, _chamada)
        _monitor.register_callback(_ferramenta, _eventos.PY_START, _inicio)
        _monitor.register_callback(_ferramenta, _eventos.JUMP, _salto)
        _monitor.set_events(_ferramenta, _eventos.CALL | _eventos.PY_START | _eventos.JUMP)
        if _alvo:
            _anotar(f"ambiente {len(os.environ)}")
        atexit.register(lambda: _anotar(f"interpretador {_passos[0]}"))
"""
# A medida (v0478 E41.5): 10 rodadas do lote sob carga de 12 laços, no Python 3.12, com o tmp a 2 níveis da raiz
# (`/tmp/claude-0`) e 234 variáveis no ambiente do hook, deram 557 execuções, 4631 subprocessos e 5860121 passos do
# interpretador em todas (ruído 0; com o `HOME` de quem roda, os subprocessos variavam de 4631 a 4633; o
# registro das rodadas está em tests/provas/v0479-corpus-custo.md). Os passos crescem 460 por nível a mais do tmp (o
# hook sobe as pastas-mãe do caminho do caso): 1 e 4 níveis a mais deram 5860581 e 5861961. E crescem 2 por variável
# do ambiente do hook a cada subprocesso (o `git` do `forge-check` copia o ambiente, variável por variável): 1 variável a
# mais deu 5869383, 9262 a mais (2 x 4631); desde o E45.73 o ambiente do hook é fixo (abaixo). O teto é a medida mais o ruído, sem folga: corpus novo, hook mudado ou outro
# custo pedem medida nova (a mensagem do teste traz a contagem). Medida nova (v0478 E41.10): a develop em cf097822
# mudou o `hooks/_comum.py`, o `hooks/agentes.py` e o `forge-check`, e os passos foram de 5860121 a 5893967, nas mesmas
# condições (registro em tests/provas/v0479-corpus-custo.md). Medida nova (v0478 E50.25): o `hooks/conformidade.py` e o
# `forge-check` do v0479-entrega-parecer-mesclado levaram os passos de 5893967 a 5895051, nas mesmas condições. O
# teto subiu +1084 passos (0,02%) com autorização do dono em 20/11 19:09 só para este item (DECISÃO DO DONO no pedido
# v0478), não precedente: outro aumento pede medida nova e autorização própria.
# Soma do E50 e do E51 (v0478 E51.30): interpretador 5893967 -> 5897219 (+3252). Autorizações do dono, cada uma só para o seu
# item e não precedente (DECISÃO DO DONO no pedido v0478): E50 +1084 em 20/11 às 19:09; E51 +2168 em 20/11 às 19:55. O
# dono pediu aviso só se o total passar de +3300; prova em tests/provas/v0479-corpus-custo.md, "Soma do E50 e do E51".
# E63.1 (CONFORMIDADE-SEGURANCA, três cartões do hooks/conformidade.py): 5897219 -> 5902634 (+5415 passos, 0,092%; os
# subprocessos seguem 4631). Abaixo de 0,1%: decisão do time (tech-lead) com a confirmação escrita da segurança no
# parecer da etapa (brief v0478-tech-lead-481); prova em tests/provas/v0479-corpus-custo.md, "E63.1".
# E63.5 (volta única dos portões da trilha): 5902634 -> 5902697 (+63; total sobre 5897219: +5478 passos, 0,093%; os
# subprocessos seguem 4631); prova em tests/provas/v0479-corpus-custo.md, "E63.5".
# C1b-3 (v0481 E45.19, pasta de controle do Forge com quem vazio): 5902697 -> 5903562 (+865, medidos no CI do #940;
# total sobre 5897219: +6343 passos, 0,108%). Acima de 0,1%: autorizado pelo dono em 27/11 às 14:11 só para este item
# (DECISÃO DO DONO no pedido v0481), não precedente; prova em tests/provas/v0479-corpus-custo.md, "C1b-3".
# C1b-3 com o #938 (v0481 E45.30): 5903562 -> 5906303 (+2741, medidos no CI do #940 com a develop; total sobre
# 5897219: +9084 passos, 0,154%). Autorizado pelo dono em 27/11 às 15:39; até 0,5% no total o time decide registrando
# cada aumento; prova em tests/provas/v0479-corpus-custo.md, "C1b-3 com o #938".
# C1b-3 com a develop em e950baeb (v0481 E45.68): 5906303 -> 5906549 (+246, medidos no CI do #940, run 46113149896;
# total sobre 5897219: +9330 passos, 0,158%). Decisão do time, abaixo de 0,5% no total; prova em
# tests/provas/v0479-corpus-custo.md, "C1b-3 com a develop em e950baeb".
# Ambiente fixo (v0481 E45.73): o acerto de 2 x 4631 passos por variável errava a inclinação (a real é 2 x 4508, os
# subprocessos do corpus hoje), e o teto mudava com as variáveis do runner (132 ou 133). O contador completa o ambiente
# do hook até 256 variáveis (`FORGE_TESTE_TRABALHO_AMBIENTE`), e o número de variáveis de quem roda sai da conta: 137,
# 242 e 243 herdadas deram os mesmos 6081660 passos (tmp a 2 níveis), a nova medida, sem folga. O código do #940 com a
# develop em 1ced5c09 (o #952) custa +1851 sobre o teto anterior (run 46134894622: 4973152 com 133 variáveis contra os
# 4971301 do mesmo código sem a develop nova); total sobre 5897219: +11181 passos, 0,190%. Decisão do time, abaixo de
# 0,5% no total; prova em tests/provas/v0479-corpus-custo.md, "Ambiente fixo".
# C1b-2 (v0481 E45.44, o #944 com a develop em ed6e6dbf, o #940 e o #956; remedido igual com a develop em c11e3809, o
# #947 e o #957, e em ae194fa9, o #958): 6081660 -> 6089793 (+8133, medidos na máquina do autor, 256 variáveis, tmp
# a 2 níveis; total sobre 5897219: +19314 passos, 0,328%). Decisão do dono em 28/11 às 10:06 (opção A): sobe só o
# medido, dentro de 0,5%; prova em tests/provas/v0479-corpus-custo.md, "C1b-2".
# C3 volta 1 (v0481 E45.88, a escolha CONFERENCIA-DOIS-PEDIDOS numa função só, A2 do review): 6089793 -> 6089985 (+192,
# 2 passos por chamada do `pedido_da_conferencia`; total sobre 5897219: +19506 passos, 0,331%). Decisão do time, abaixo
# de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md, "C3 volta 1".
# SEG-GIT-NEUTRO-UNICO (v048 E14.184, a leitura das chaves de filtro no `git()` do forge-check): 6089985 -> 6090571 (+586,
# medido sobre a develop em 62d6f42f; a volta 1 tira o laço por chave, que somava no CI os 4 `filter.lfs.*` da config do
# sistema do runner; total sobre 5897219: +20092 passos, 0,341%). Decisão do time, abaixo de 0,5% no total; prova em
# tests/provas/v0479-corpus-custo.md, "SEG-GIT-NEUTRO-UNICO".
# MERGE-SO-MERGE-COMMIT-NA-DEVELOP (v048 E14.306, a leitura do método do `gh pr merge` no hook `parecer`): 6090571 ->
# 6092831 (+2260, medido sobre a develop em 31ddb406; total sobre 5897219: +22352 passos, 0,379%). Decisão do time,
# abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md, "MERGE-SO-MERGE-COMMIT-NA-DEVELOP".
# SELO-EJ34-SONDA (v048 E14.418, as linhas de achado e de sonda conferidas nas checagens do selo do bin/forge-check):
# 6092831 -> 6094490 (+1659, medido sobre a develop em 87b03dc7; total sobre 5897219: +24011 passos, 0,407%). Decisão
# do time, abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md, "SELO-EJ34-SONDA".
# HOOK-LEITURA-COM-VARIAVEL (v048 E14.511, a prova de leitura da linha crítica com variável no hook `conformidade`):
# 6094490 -> 6099786 (+5296, medido sobre a develop em ec7f8cf3; total sobre 5897219: +29307 passos, 0,497%).
# Decisão do time, abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md, "HOOK-LEITURA-COM-VARIAVEL".
# CUSTO-HOOK-REDUZIR (v048 E14.790, a validação da política do hook `conformidade` pelo `map`, sem um passo por item):
# 6099786 -> 5943555 (-156231 no teto; medido na máquina do autor sobre a develop em f5c014d9, que dá 6099771: -156216
# passos, -2,56%; total sobre 5897219: +29307 - 156231 = -126924 passos, -2,152%). Corte, sem decisão do dono; prova em
# tests/provas/v0479-corpus-custo.md, "CUSTO-HOOK-REDUZIR".
# ENTREGA-VOLTA-PARECER-SUPERADO (v048 E14.1029, PR 1099 volta 3, o reprovado escondido conferido pelo `pr` no hook
# `parecer`, com as duas reduções: o grep das 4 pastas de uma vez e a parada quando nada cita o veredito): subprocessos
# 4631 -> 6047 (+1416), interpretador 5943555 -> 6718820 (+775265, 13,04%; medido sobre a develop em e71f97ba, que dá 4607 e
# 5939131; total sobre 5897219: -126924 + 775265 = +648341 passos, 10,99%). DECISÃO DO DONO de 01/12 às 17:26, acima de
# 0,5%; prova em tests/provas/v0479-corpus-custo.md, "ENTREGA-VOLTA-PARECER-SUPERADO". Calibrada pelo CI (run
# 46743466868, parte 3/10: 6719472 = 6719012 + 460 de um nível a mais do tmp), +192 passos sobre o aceito (0,003%):
# DECISÃO DO TIME de 01/12 às 18:07, na alçada do time (até +0,5%).
# LN-OBJETOS-GIT-ESCRITA volta 1 (v048 E14.1199, a pasta do `cd`/`env -C` e o `rsync --link-dest` no hook `conformidade`):
# +292 passos, a diferença medida entre a develop em e0e251db (5939323) e a branch (5939615), somada ao teto da develop:
# 6719012 -> 6719304 (+0,004%). Decisão do time, abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md,
# "LN-OBJETOS-GIT-ESCRITA".
# HISTORICO-SEM-REMOVER-SELO (v048 E14.1267, a linha protegida do pedido conferida em cada escrita no hook `conformidade`):
# +544 passos: a develop em 41d07b80 cabe no teto de 6719304 e a branch, com ela mesclada, mede 6719848 (+0,008%). Decisão do time, abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md,
# "HISTORICO-SEM-REMOVER-SELO".
# ROTULO-LISTA-DA-MAIN (v048 E14.1206 e a volta 1, E14.1274; a catraca, que o hook `parecer` carrega inteira, com a lista da
# main): o teto da develop mais o custo do diff, 6719848 -> 6720040 (+192, +96 da entrega e +96 da volta, medidos na
# máquina do autor; +0,003%). Decisão do time, abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md,
# "ROTULO-LISTA-DA-MAIN".
# GRUPO-B-MOVIMENTO-PROXIMO (v048 E14.1308, o `bin/forge-check` que os hooks carregam como módulo, com as constantes e a
# função novas do `proximo`): 6720040 -> 6720593 (+553, medido no CI e na máquina do autor; +0,008%). Decisão do time,
# abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md, "GRUPO-B-MOVIMENTO-PROXIMO".
# HOOK-LEITURA-COM-VARIAVEL (v048 E14.1371, E14.1389 e E14.1458; a leitura com a variável da própria linha no hook
# `conformidade`): +2391 passos, 6720593 -> 6722984 (+0,036%), medidos no CI (run 46951450879, parte 3/10, tmp a 3
# níveis: 6722891 - 460, sobre a develop em e1d3c728) e na máquina do autor (sobre a develop em 2647062b). Decisão do
# time, abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md, "HOOK-LEITURA-COM-VARIAVEL".
# GIT-GREP-TETO (v048 E14.1473, a leitura por blob de `versoes_que_citam` só acima de 50 commits; o corpus segue no grep
# direto): 6722984 -> 6723944 (+960, medido na máquina do autor sobre a develop em 800ed5e4; +0,014%), subprocessos iguais.
# Decisão do time, abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md, "GIT-GREP-TETO".
# AUTORIA-JSONL-TRAVA (v049 E1.7, M9.2: cada alvo de escrita conferido contra o registro de autoria no hook `conformidade`):
# 6723944 -> 6724158 (+214, medido no CI, run 47208486394, parte 3/10, tmp a 3 níveis: 6724618 - 460; +0,003%),
# subprocessos iguais. Decisão do time, abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md, "AUTORIA-JSONL-TRAVA".
# Volta 1 (o ancestral, o elo e o `git clean -x` conferidos contra o registro): 6724158 -> 6725062 (+904, a diferença
# entre os heads d034443e e 1ff52ee4 na máquina do autor; +0,013%), subprocessos iguais. Decisão do time, mesma prova.
# Volta 2 (o registro real sob o destino que recebe pasta, `run()`): 6725062 -> 6725582 (+520, a diferença entre o head
# 57f20a07 e a volta na máquina do autor; +0,008%) e 6047 -> 6048 subprocessos (+1, o `git rev-parse` do `run()` no
# caso do corpus que copia pasta; +0,017%). Decisão do time, mesma prova.
# PENDENCIAS-DO-TEXTO (v049 E1.139, G2 C4: o `bin/forge-check` que os hooks carregam como módulo, com a `pendencias_do_texto`
# extraída do `cmd_pr`): 6725582 -> 6725773 (+191, medido no CI, run 47277454008, parte 3/10, tmp a 3 níveis: 6726233 - 460;
# +0,003%), subprocessos iguais. Decisão do time, abaixo de 0,5% no total; prova em tests/provas/v0479-corpus-custo.md,
# "PENDENCIAS-DO-TEXTO".
# CLASSE-T-CONTRA-CI (v049 E1.363 e E1.483, no Forge o `cmd_pr` pede os três pareceres da catraca do CI fora da promoção e
# confere QA e segurança nos casos do corpus): 6048 -> 6816 subprocessos (+768, +12,7%) e 6725773 -> 7150166 passos
# (+424393, +6,3%), medidos no CI (run 47523990015, parte 3/10, head f8bfd2b7, tmp a 3 níveis: 7150626 - 460). Acima da
# alçada do time (0,5%): DECISÃO DO DONO de 2026-12-05 10:34 no pedido v049 (1a, "sobe o teto do corpus dos hooks para
# 6816 subprocessos e +6,7% de passos"); o teto dos passos fica na medida, abaixo dos +6,7% autorizados (7176400).
# TRECHO-DO-DONO-CITADO (v049 E1.633, trecho do dono 5d5af2b9 no PR 1256: a recusa do `conformidade` cita o trecho):
# 7150166 -> 7169291 (+19125, +0,27%), medido no CI (run 47579489530, parte 3/10, head 302086cd, tmp a 3 níveis:
# 7169751 - 460), subprocessos iguais. Na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); prova em
# tests/provas/v0479-corpus-custo.md, "TRECHO-DO-DONO-CITADO".
# SELAR-PREMISSAS (v049 E1.545, as duas regex de nível de módulo do `brief selar` no `bin/forge-check` que os hooks
# carregam, PR 1255): +1106 sobre 7150166 (run 47546810066, parte 3/10). JUNÇÃO (v049 E1.648, PR 1255 sobre a develop
# em 2aebb533, as duas origens juntas): 7169291 -> 7170397 (+1106; +20231 e +0,283% sobre 7150166), medido de novo
# com Python 3.12.16 e tmp a 2 níveis, desvio constante de -192 frente ao CI nos dois lados; subprocessos iguais. Na
# alçada de custo dos hooks até +0,5% (ordens em vigor do dono); prova em tests/provas/v0479-corpus-custo.md, "JUNÇÃO".
# LINK-FISICO-A-REF (v049 E1.689 e E1.849, trecho do dono 46db08e0 no PR 1278: `ref_do_git` e o `fisico` na origem do
# rev-parse): 7170397 -> 7172023 (+1626; +21857 e +0,306% sobre 7150166), medido no CI (run 47604602712, parte 3/10,
# head 46db08e0, tmp a 3 níveis: 7172483 - 460) e com Python 3.12.16 a 2 níveis (7171831, desvio -192); subprocessos
# iguais. Na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); prova em tests/provas/v0479-corpus-custo.md,
# "LINK-FISICO-A-REF".
# TRAVA-PR-READY-PRAZO-3S (v049 E1.1161, o `gh pr ready` ganha o prazo longo do merge: a linha dele passa pelo
# `estender_prazo`): 7172023 -> 7172835 (+812; +22669 e +0,317% sobre 7150166), medido no CI (run 48311802972, parte
# 3/10, head 1e531364, tmp a 3 níveis: 7173295 - 460), subprocessos iguais. Na alçada de custo dos hooks até +0,5%
# (ordens em vigor do dono); prova em tests/provas/v0479-corpus-custo.md, "TRAVA-PR-READY-PRAZO-3S".
# PQ-ENTREGA-COM-FORGE-CHECK-VIGENTE (v049 E1.1159 e E1.1179, a regex e a função de nível de módulo do `bin/forge-check`
# que os hooks carregam): 7172835 -> 7173388 (+553; +23222 e +0,325% sobre 7150166), medido no CI (run 48334088510,
# parte 3/10, PR 1364 no head d0b8b952, tmp a 3 níveis: 7173848 - 460), subprocessos iguais. Na alçada de custo dos hooks
# até +0,5% (ordens em vigor do dono); prova em tests/provas/v0479-corpus-custo.md, "PQ-ENTREGA-COM-FORGE-CHECK-VIGENTE".
# HOOK-PRAZO-3S-CLONE-RECEM (v049 E1.1261, o `executar` mede a partida do vigia: `relogio()`, `os.times()` e `sum`, 3
# passos em cada uma das 553 execuções armadas): 7173388 -> 7175047 (+1659; +24881 e +0,348% sobre 7150166), pela conta
# sobre o CI (run 48459873461, parte 3/10: 7 passos por execução deram +3871), subprocessos iguais. Na alçada de custo
# dos hooks até +0,5% (ordens em vigor do dono); prova em tests/provas/v0479-corpus-custo.md, "HOOK-PRAZO-3S-CLONE-RECEM".
# CATRACA-AUTORIA-CLONE (v049 E1.1645, PR 1417: o `registro_sob` confere a pasta de controle do clone, C6, com uma leitura
# só de `contrib()` e o `is_dir`): 7175047 -> 7175053 (+6; +24887 e +0,348% sobre 7150166), medido com Python 3.12.16 a 2
# níveis (develop 7174855, head 7174861; o CI do 62e8d029 deu +11 com `contrib()` lido duas vezes), subprocessos iguais.
# Na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); prova em tests/provas/v0479-corpus-custo.md,
# "CATRACA-AUTORIA-CLONE".
# HOOK-RELEITURA-ASPA-DUPLA (v049 E1.1853, PR 1441 volta do A1 da segurança: a palavra com `"` também passa pela troca
# das aspas de fora no hook `conformidade`): 7175053 -> 7176267 (+1214; +26101 e +0,365% sobre 7150166), medido no CI
# (run 49159242212, parte 3/10, head 4fc60e0a, tmp a 3 níveis: 7176727 - 460), subprocessos iguais. Na alçada de custo
# dos hooks até +0,5% (ordens em vigor do dono); prova em tests/provas/v0479-corpus-custo.md, "HOOK-RELEITURA-ASPA-DUPLA".
# DECISAO-A-MAO-RECUSADA-NA-HORA (v049 E1.2657, PR 1579: o `acrescenta_decisao` em todo Write, Edit e MultiEdit e a
# decisão pelo predicado do leitor no `linhas_protegidas`): 7176267 -> 7177351 (+1084; +27185 e +0,380% sobre 7150166),
# medido no CI (run 50159816985, parte 7/10, head 30a59ebd, tmp a 3 níveis: 7177811 - 460), subprocessos iguais. Na
# alçada de custo dos hooks até +0,5% (ordens em vigor do dono); prova em tests/provas/v0479-corpus-custo.md,
# "DECISAO-A-MAO-RECUSADA-NA-HORA". A volta E1.2757 (ataques S1-S4: o `forge_dono` na decisão, as aspas retas no Edit, o
# pedido por outro nome): 7177351 -> 7180061 (+2710; +29895 e +0,418% sobre 7150166), o delta do mesmo corpus medido no
# Python 3.14 (7205240 -> 7207950, heads 1e660985 e o da volta), que o CI confere no 3.12; prova no mesmo registro.
# SELO-PARALELO-SEM-QUEBRA (v049 E1.2678, PR 1581: as definições de nível de módulo do `bin/forge-check` que os hooks
# carregam, `pedido_travado`, `SeloRecusado`, `completar_fora` e os dois imports): +1659 medido no CI (run 50185583704,
# parte 7/10, head d3e16c7e, tmp a 3 níveis: 7178386 - 460, sobre 7176267), subprocessos iguais. No merge da develop
# (E1.2963): 7180061 -> 7181720 (+1659; +31554 e +0,441% sobre 7150166). Na alçada de custo dos hooks até +0,5% (ordens
# em vigor do dono); prova em tests/provas/v0479-corpus-custo.md, "SELO-PARALELO-SEM-QUEBRA".
# HOOK-PARECER-SEM-BINARIO-DO-PLUGIN (v049 E1.3078, PR 1620: o contorno do prazo com o forge-check do plugin, montado no
# `verificar` do hook `parecer` sem o resultado gravado): 7181720 -> 7182392 (+672; +32226 e +0,451% sobre 7150166),
# medido no CI (run 50638332768, parte 4/10, head 50ddae4c, tmp a 3 níveis: 7182852 - 460) e igual no Python 3.14 local
# (7209609 na base 465c8929, 7210281 no head), subprocessos iguais. Na alçada de custo dos hooks até +0,5% (ordens em
# vigor do dono); prova em tests/provas/v0479-corpus-custo.md, "HOOK-PARECER-SEM-BINARIO-DO-PLUGIN". Na volta (E1.3110, o
# pedido único da branch no contorno): 7182392 -> 7182872 (+480; +32706 e +0,457% sobre 7150166, o PR 1621 sem subir o
# teto), medido no Python 3.14 local (7210281 no head 39fc7d2c, 7210761 com a volta); o CI do PR confere no 3.12.
# CI-ITEM-ACEITA-NENHUM-NO-PARECER (v049 E1.3156, lote L1 da 0.50.5: as três funções de nível de módulo do `bin/forge-check`
# e o `fora_do_hook` do `cmd_pr`; o hook `parecer` não lê o diff no estrito): 7182872 -> 7183160 (+288; +32994 e +0,461%
# sobre 7150166), o delta do mesmo corpus no Python 3.14 local (7210761 na base 1d6dff5b, 7211049 no head), subprocessos
# iguais. Na alçada de custo dos hooks até +0,5% (ordens em vigor do dono); prova em tests/provas/v0479-corpus-custo.md,
# "CI-ITEM-ACEITA-NENHUM-NO-PARECER"; o CI do PR confere no 3.12.
# VD3-SEM-MARCA (v049 E1.3209 e E1.3215, PR 1641: o `e_o_forge` e o cache da VD-3 pelas cópias de `copias_de_estado`):
# 7183160 -> 7185752 (+2592; +35586 e +0,498% sobre 7150166), o delta do mesmo corpus no Python 3.14 local (7211049 na
# base 7c1ae84b, 7213641 com a volta), subprocessos iguais. Na alçada de custo dos hooks até +0,5% (ordens em vigor do
# dono); prova em tests/provas/v0479-corpus-custo.md, "VD3-SEM-MARCA"; o CI do PR confere no 3.12.
MEDIDA_DO_CORPUS = {"python": "3.12", "profundidade_do_tmp": 2, "variaveis_do_ambiente": 256,
                    "execucoes": 557, "subprocessos": 6816, "interpretador": 7185752}
PASSOS_POR_NIVEL_DO_TMP = 460
RUIDO_DO_CORPUS = {"subprocessos": 0, "interpretador": 0}


class ContadorDeTrabalho:
    """O trabalho dos processos Python lançados com `ambiente()`: execuções, subprocessos abertos, segundos de sono
    pedidos e passos do interpretador no código do repositório. Conta, e não cronometra: a carga da máquina não muda o
    número (o ruído que sobra está medido em `RUIDO_DO_CORPUS`)."""

    def __init__(self, pasta):
        self.site, self.registros, self.casa = Path(pasta) / "site", Path(pasta) / "registros", Path(pasta) / "casa"
        self.site.mkdir()
        self.registros.mkdir()
        self.casa.mkdir()
        (self.site / "sitecustomize.py").write_text(SITE_DO_CONTADOR, encoding="utf-8")

    def ambiente(self, interpretador=True):
        """`interpretador=False`: sem os passos do interpretador, para a decisão que vai até o prazo de produção (o
        quanto ela anda antes do prazo depende da velocidade da máquina; o prazo é o teto dela, conferido no caso)."""
        ambiente = {"PYTHONPATH": str(self.site), "FORGE_TESTE_TRABALHO": str(self.registros), "HOME": str(self.casa),
                    "FORGE_TESTE_TRABALHO_AMBIENTE": str(MEDIDA_DO_CORPUS["variaveis_do_ambiente"])}
        return {**ambiente, "FORGE_TESTE_TRABALHO_CODIGO": str(RAIZ)} if interpretador else ambiente

    def ler(self):
        linhas = [linha for registro in self.registros.iterdir() for linha in registro.read_text(encoding="utf-8").splitlines()]
        return {"execucoes": linhas.count("execucao"), "subprocessos": linhas.count("subprocesso"),
                "sono": sum(float(linha.split()[1]) for linha in linhas if linha.startswith("sono ")),
                "interpretador": sum(int(linha.split()[1]) for linha in linhas if linha.startswith("interpretador ")),
                "ambiente": max((int(linha.split()[1]) for linha in linhas if linha.startswith("ambiente ")), default=0)}


def execucoes_do_corpus(casos):
    """As execuções do hook que os casos (nome, Fixture) declaram: cada passo e a entrada principal, uma vez cada."""
    return sum(len(f.dados.get("passos", [])) + 1 for _, f in casos)


def profundidade_do_tmp():
    """Os níveis da pasta temporária abaixo da raiz do disco (`/tmp` é 1), pelo caminho real."""
    return len(Path(os.path.realpath(tempfile.gettempdir())).parts) - 1


def excessos_de_trabalho(trabalho, execucoes, python=None, profundidade=None):
    """O que passa do teto do corpus em `trabalho` (de `ContadorDeTrabalho.ler`): execuções diferentes das declaradas
    (o driver que roda um caso duas vezes, ou pula um), corpus diferente do medido, subprocessos e passos do
    interpretador acima da medida mais o ruído (`MEDIDA_DO_CORPUS`, `RUIDO_DO_CORPUS`) e qualquer sono pedido. Os passos
    do interpretador só se conferem no Python da medida (`python`, por padrão o que roda), com a medida acertada pela
    `profundidade` do tmp (por padrão a de quem roda). O hook roda com o ambiente completado até as variáveis da medida
    (`ContadorDeTrabalho.ambiente`); outro número em `trabalho["ambiente"]` é excesso. Lista vazia: dentro do custo."""
    python = python or "{}.{}".format(*sys.version_info[:2])
    profundidade = profundidade_do_tmp() if profundidade is None else profundidade
    excessos = []
    if trabalho["execucoes"] != execucoes:
        excessos.append(f"{trabalho['execucoes']} execuções do hook, e o corpus declara {execucoes}")
    if execucoes != MEDIDA_DO_CORPUS["execucoes"]:
        excessos.append(f"o corpus declara {execucoes} execuções, e a medida do teto é de {MEDIDA_DO_CORPUS['execucoes']}:"
                        " meça de novo (CORPUS-CUSTO-CONTADOR) e troque MEDIDA_DO_CORPUS e RUIDO_DO_CORPUS")
    for nome, ruido in RUIDO_DO_CORPUS.items():
        if nome == "interpretador" and python != MEDIDA_DO_CORPUS["python"]:
            continue
        medida = MEDIDA_DO_CORPUS[nome]
        if nome == "interpretador":
            medida += PASSOS_POR_NIVEL_DO_TMP * (profundidade - MEDIDA_DO_CORPUS["profundidade_do_tmp"])
            if trabalho["ambiente"] != MEDIDA_DO_CORPUS["variaveis_do_ambiente"]:
                excessos.append(f"o hook viu {trabalho['ambiente']} variáveis no ambiente, e a medida é com "
                                f"{MEDIDA_DO_CORPUS['variaveis_do_ambiente']}: o ambiente de quem roda passa delas")
        teto = medida + ruido
        if trabalho[nome] > teto:
            excessos.append(f"{trabalho[nome]} {nome}, acima do teto de {teto} (medida {medida} mais o ruído {ruido})")
    if trabalho["sono"] > 0:
        excessos.append(f"{trabalho['sono']:.3f} s de sono pedidos pelo hook")
    return excessos


# LOTE-LEITURA-HOOK, volta única (docs/propostas/lote-leitura-hook-volta-unica.md, seções 3 a 5): o corpus das classes
# R, N, S, H, V, L e F nos dois hooks, o oráculo das redireções (T6) e o enumerador de programas (T7). A marca `fecha`
# de um caso é a regra (M1 a M5) em cujo commit ele passa a dar o resultado esperado: até lá o teste exige o resultado
# errado (o vermelho continua provado) e falha se a marca sobra. A classe X do desenho fica fora (cartão N-HOOK1).
CORPUS_VOLTA_UNICA = Path(__file__).resolve().parent / "fixtures" / "heredoc-volta-unica.json"
REGRAS_DA_VOLTA_UNICA = frozenset({"M1", "M2", "M3", "M4", "M5", "D", "A", "B", "B2", "C", "T"})  # D, A, B e B2: as opções (RET-LEITURA-HOOK-D, -A, -B, -C); C e T: a opção C e o bloco T da revalidação 10 (RET-LEITURA-HOOK-E)
EXIGE_NENHUMA_MARCA = True  # passo (7) do desenho e opções D, A, B e B2: todas as regras entraram, nenhuma marca `fecha` sobra
# A marca `nao_promete` (o cartão): a forma está na linha "Não promete" da frase de parada (RET-LEITURA-HOOK-CAMINHO4); a
# célula é o código de hoje, para o conserto futuro aparecer como mudança de teste, e o T9b registra que o bash a roda.
CARTOES_DO_NAO_PROMETE = frozenset({"N-HOOK1", "R5A-COPROC", "A6"})
NAO_PROMETE = "não promete"
MINIMO_POR_CLASSE = {"R": 32, "N": 12, "S": 34, "H": 8, "V": 13, "L": 12, "F": 12}
IDS_DA_VOLTA_UNICA = ("R8", "R9", "R18", "R19a", "R19b", "R19c", "R19d", "R19e", "R20a", "R20b", "R20c", "S5", "S15",
                      "S17a", "S17b", "S17c", "S17d", "S17e", "S17f", "S18a", "S18b", "S18c", "F7a", "F7b", "F8a", "F8b",
                      # opção A (RET-LEITURA-HOOK-A): as sondas da revalidação 7 e os falsos positivos medidos
                      "G1", "G2", "G3", "G3c", "G3d", "G4", "G5", "G6", "G7", "G8", "GL1", "GL2", "GL3", "GL4", "GL5",
                      "GL6", "B1", "B2", "BL1", "HC1", "HC2", "HC3", "HC4", "HC5", "FD9", "FD9b", "FD10", "FD10b", "FD11",
                      "FD11b",
                      # opção B (RET-LEITURA-HOOK-B): as sondas da revalidação 8 e os falsos positivos FD12 e FD13
                      "Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "QC1", "QC2", "BL2", "FD12", "FD12b", "FD13a", "FD13b", "FD13c",
                      "FD13d", "FD13e", "QP1",
                      # opção B da revalidação 9 (RET-LEITURA-HOOK-C): as sondas CO, AN, NR, VA, o FD14 e o "não promete"
                      "CO1", "CO2", "CO3", "AN1", "AN2", "AN3", "AN4", "AN5", "NR1", "NR2", "NR3", "VA1", "FD14a",
                      "FD14b", "FD14c", "FD14d", "CO4", "CO5", "CN1", "CN2", "CN3", "VA2", "PE1", "ST1", "ST2", "ST3",
                      # opção C e bloco T da revalidação 10 (RET-LEITURA-HOOK-E): `\x{…}`, `$"…"`, 20 mil palavras e o FD15
                      "AN34", "AN34b", "AN34c", "AN34d", "AN34e", "AN34f", "AN34g", "AN35a", "AN35b", "AN35c", "AN35d",
                      "OT1", "OT2", "FD15a", "FD15b", "FD15c", "FD15d", "FD15e", "FD15f", "FD15g", "FD15h", "FD15i",
                      # A1 da segurança na revalidação 11 (RET-LEITURA-HOOK-E): o lançador que divide texto (`env -S`)
                      *(f"ES{k}" for k in range(1, 18)), "FD16a", "FD16b", "FD16c", "FD16d")


def corpus_da_volta_unica():
    """O corpus, com `{REPETE:<texto>:<n>}` no `comando` trocado pelo texto repetido n vezes (a sonda de 20 mil
    palavras não cabe escrita no JSON)."""
    texto = re.sub(r"\{REPETE:([^:}]+):(\d+)\}", lambda m: m.group(1) * int(m.group(2)),
                   CORPUS_VOLTA_UNICA.read_text(encoding="utf-8"))
    return json.loads(texto)


class BaseVoltaUnica:
    """A base do corpus da volta única: o que os testes dos módulos `test_hooks_volta_*` usam (era a classe
    `CorpusHeredocVoltaUnica`). Os casos de `tests/fixtures/heredoc-volta-unica.json`, cada um no modelo de fixture do hook (`modelos`), com
    `{CORPO}` trocado pela linha crítica dele (`corpos`). Em cada caso, o código esperado por hook (`null`: a célula não
    roda) e a marca `fecha`: a regra, ou `{hook: regra}` quando o outro hook já dá o esperado (pelo item 2 da ADR 0011,
    por exemplo). `passos` são chamadas anteriores do Bash, a última é a principal."""
    executar_em_lote = Hooks.executar_em_lote
    _pasta_temporaria = Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(Hooks.depende_de_pid_ou_trava)
    contador_de_trabalho = None  # `ContadorDeTrabalho` do teste de custo do corpus; sem ele, o hook roda sem contar

    def conferir_marca(self, fecha, passou, saida):
        """Sem marca, o caso tem de passar; com marca, tem de falhar (a regra da marca ainda não entrou)."""
        if fecha:
            self.assertIn(fecha, REGRAS_DA_VOLTA_UNICA)
            self.assertFalse(passou, f"marca sobrando: o caso já passa; tire a marca {fecha} neste commit ({saida})")
        else:
            self.assertTrue(passou, saida)

    def executar_fixture(self, f, tmp, outro_pid, montado=None):
        raiz, entrada = montado or f.montar(tmp, outro_pid)
        proc = montar_proc(tmp, None)
        extra = {"FORGE_NPROC": "8", **(self.contador_de_trabalho.ambiente() if self.contador_de_trabalho else {})}
        f.executar_passos(raiz, lambda e: rodar(f.hook, e, raiz, proc, extra))
        if f.dados.get("prazo_de_producao") and self.contador_de_trabalho:
            extra = {"FORGE_NPROC": "8", **self.contador_de_trabalho.ambiente(interpretador=False)}
        r = rodar(f.hook, entrada, raiz, proc, extra, como_o_claude_code=bool(f.dados.get("prazo_de_producao")))
        codigo = f.dados["esperado"]["codigo"]
        if codigo == 0:
            passou = r.returncode == 0 and r.stderr == ""
        else:
            passou = r.returncode == codigo and re.match(r"^R-[A-Z]+: ", r.stderr) is not None
        self.conferir_marca(f.dados.get("fecha"), passou, f"código {r.returncode}: {r.stderr.strip()}")

    def fixtures_do_corpus(self):
        dados = corpus_da_volta_unica()
        fixtures = []
        for caso in dados["casos"]:
            for hook, modelo in dados["modelos"].items():
                if caso[hook] is None:
                    continue
                caminho = FIXTURES / hook / f"{modelo}.json"
                base = json.loads(caminho.read_text(encoding="utf-8"))
                comandos = [c.replace("{CORPO}", dados["corpos"][hook]) for c in caso.get("passos", [caso.get("comando")])]

                def entrada(comando):
                    e = json.loads(json.dumps(base["entrada"]))
                    e["tool_input"]["command"] = comando
                    return e

                base["passos"] = [{"entrada": entrada(c)} for c in comandos[:-1]]
                base["entrada"] = entrada(comandos[-1])
                base["esperado"] = {"codigo": caso[hook]}
                if caso.get("prazo_de_producao"):  # a decisão tem de vir antes do timeout do Claude Code (bloco T)
                    base["prazo_de_producao"] = True
                fecha = caso.get("fecha")  # a regra, ou {hook: regra} quando só um dos hooks ainda falha
                fecha = fecha.get(hook) if isinstance(fecha, dict) else fecha
                if fecha:
                    base["fecha"] = fecha
                fixtures.append((f"{hook}/{caso['id']}", Fixture(caminho, base)))
        return fixtures

    # T8 e T9 (opções D e A): as zonas do texto saem de uma varredura própria, sem `_comum.heredocs` nem o leitor do hook.
    K3_DO_TESTE = re.compile(r"\"\$\(cat[ \t]+<<'(\w+)'\n(.*?\n)?\1\n\)\"", re.S)
    LINHAS_QUE_FECHAM = ("{X})", "{X} )", "{X} x)", "{X};)", "{X}foo")  # o bash 5.3 fecha as quatro primeiras em `$(`
    TROCAS_DE_PALAVRA = ("-c", "--config-env=core.fsmonitor=X", "--exec-path=/tmp/x", "sh")

    @classmethod
    def heredocs_do_teste(cls, texto):
        """Os heredocs `<<'X'` de um caso L, sem o hook: (início do operador, fim do operador, início do corpo, depois da
        linha do delimitador, delimitador). Os casos L têm um heredoc por linha e o corpo acaba na linha igual a X."""
        achados = []
        for m in re.finditer(r"<<'(\w+)'", texto):
            corpo = texto.index("\n", m.end()) + 1
            fim = re.compile(rf"^{m[1]}(?:\n|$)", re.M).search(texto, corpo)
            achados.append((m.start(), m.end(), corpo, fim.start(), min(fim.end(), len(texto)), m[1]))
        assert len(achados) == texto.count("<<"), texto
        return achados

    @classmethod
    def zonas_do_teste(cls, texto):
        """A zona de cada ponto de inserção (0 a len): corpo, k (recusa sempre), simples, duplas ou fora."""
        zona = [None] * (len(texto) + 1)
        for operador, fim_do_operador, corpo, _, fim, _ in cls.heredocs_do_teste(texto):
            for i in range(operador + 1, fim_do_operador):
                zona[i] = "k"
            for i in range(corpo, fim + 1):
                zona[i] = "corpo"
        for m in cls.K3_DO_TESTE.finditer(texto):
            for i in range(m.start() + 1, m.end()):
                zona[i] = zona[i] or "k"
        estado = "fora"
        for i, c in enumerate(texto):
            zona[i] = zona[i] or estado
            if zona[i] in ("corpo", "k"):
                continue
            if c == "'" and estado != "duplas":
                estado = "fora" if estado == "simples" else "simples"
            elif c == '"' and estado != "simples":
                estado = "fora" if estado == "duplas" else "duplas"
        zona[len(texto)] = zona[len(texto)] or estado
        return zona

    def casos_aceitos(self, corpos=None):
        """(id, hook, texto) de cada caso L com heredoc que a gramática aceita, com o corpo de cada hook (`corpos`, ou os
        do corpus)."""
        _comum, _, _ = modulos_dos_hooks()
        dados = corpus_da_volta_unica()
        aceitos = []
        for caso in dados["casos"]:
            if caso["classe"] != "L" or "comando" not in caso:
                continue
            for hook, corpo in (corpos or dados["corpos"]).items():
                texto = caso["comando"].replace("{CORPO}", corpo)
                if caso[hook] == 0 and isinstance(_comum.gramatica_com_heredoc(texto), _comum.Gramatica):
                    aceitos.append((caso["id"], hook, texto))
        return aceitos

    # T8 por nível (seção 3 da proposta caminho-rev8): o texto do nível 1 dentro de cada reavaliação que o hook segue,
    # escrito para o nível 0, e o `<<` dele em cada forma que o nível 0 apaga até `<<` (`HEREDOC_DO_TESTE`). Só o T8 a usa:
    # no T9b e na propriedade da opção B, G1 (`textos_de_g1`) a substitui (RET-LEITURA-HOOK-C).
    NIVEIS = (("eval '{}'", "simples"), ('eval "{}"', "duplas"), ("eval {}", "sem aspas"), ("bash -c '{}'", "simples"),
              ('sh -c "{}"', "duplas"), ("env X=1 bash -c '{}'", "simples"), ("command eval '{}'", "simples"))
    FORMAS_DO_HEREDOC = ("<<", "<''<", '<""<', "\\<\\<", "<\\\n<", "<'\\''<", "<$(:)<")
    HEREDOC_DO_TESTE = re.compile(r"<(?:['\"\\]|\\\n|\$\([^()]*\))*<")  # o que o bash pode juntar em `<<` num nível de cima

    @staticmethod
    def para_o_nivel_0(texto, aspas):
        """O texto que o nível 0 entrega ao `eval`/`bash -c` como `texto`: entre aspas simples, duplas ou sem aspas (cada
        sinal com `\\`, a quebra de linha entre aspas duplas, como no Q4)."""
        if aspas == "simples":
            return texto.replace("'", "'\\''")
        if aspas == "duplas":
            return re.sub(r'([\\"$`])', r"\\\1", texto)
        return "".join(c if re.fullmatch(r"[\w./:=@,+%^-]", c) else '"\n"' if c == "\n" else "\\" + c for c in texto)

    @classmethod
    def mutacoes_de_nivel(cls, texto):
        """(rótulo, texto do nível 0) do caso dentro de cada reavaliação de `NIVEIS`, com o `<<` em cada forma de
        `FORMAS_DO_HEREDOC` (sem aspas, só a forma `\\<\\<` da própria escrita)."""
        saida = []
        for nivel, aspas in cls.NIVEIS:
            escrito = cls.para_o_nivel_0(texto, aspas)
            formas = ("\\<\\<",) if aspas == "sem aspas" else cls.FORMAS_DO_HEREDOC
            for forma in formas:
                na_forma = escrito if aspas == "sem aspas" else escrito.replace("<<", forma)
                saida.append((f"{nivel.format('…')} {forma!r}", nivel.format(na_forma)))
        return saida

    def mutacoes_de_palavra(self):
        """T8 por palavra: (rótulo, texto com a palavra simples, texto com a mesma palavra entre aspas). Cada palavra
        fora de aspas, de corpo e das formas K, e cada troca de `TROCAS_DE_PALAVRA` no lugar dela, em `'…'`, `"…"` e
        partida (`-'c'`): o bash entrega ao programa a mesma palavra."""
        saida = []
        for id, hook, texto in self.casos_aceitos():
            zona = self.zonas_do_teste(texto)
            for m in re.finditer(r"[\w./:=@,+%~^-]+", texto):
                antes, depois = texto[m.start() - 1:m.start()], texto[m.end():m.end() + 1]
                if any(zona[i] != "fora" for i in range(m.start(), m.end() + 1)) or antes not in ("", " ", "\n", ";", "&") \
                        or depois not in ("", " ", "\n", ";", "&"):
                    continue
                for troca in (m[0],) + self.TROCAS_DE_PALAVRA:
                    simples = texto[:m.start()] + troca + texto[m.end():]
                    for aspas in (f"'{troca}'", f'"{troca}"', f"{troca[0]}'{troca[1:]}'" if len(troca) > 1 else None):
                        if aspas:
                            saida.append((f"{id}/{hook}: {m[0]!r} -> {aspas!r}", simples,
                                          texto[:m.start()] + aspas + texto[m.end():]))
        return saida

    REGISTRADOR = """#!{bash}
e=
while IFS= read -r l; do e+="$l"$'\\n'; done
e+="$l"
{{ printf '%s\\037' "${{0##*/}}" "$@"; printf '\\035%s\\036' "$e"; }} >> "$REG"
[[ ${{0##*/}} == cat ]] && printf '%s' "$e"
exit 0
"""
    EMBUTIDOS = frozenset({"cd", "echo", "true"})  # da lista da gramática, o bash os roda sem processo

    @classmethod
    def esperado_no_bash(cls, lida, pasta):
        """A sequência (programa, argumentos, entrada) que o bash tem de rodar para o que a gramática aceitou: os comandos
        simples sem aspas, na ordem, cada `"$(cat <<'X'…)"` antes do comando dele (um `cat` com o corpo na entrada, e o
        corpo sem as quebras do fim no lugar da palavra), o corpo de `-F - <<'X'` na entrada do `git`, e o `cat` da K1.
        Os embutidos não abrem processo; as pastas de `cd` são criadas em `pasta`. None se um `cd` sai da pasta ou leva
        opção (o bash para a lista no `cd` que falha)."""
        _comum, _, _ = modulos_dos_hooks()
        if lida.k1:
            return [("cat", [], lida.corpos[0])]
        eventos, corpos, atual = [], iter(lida.corpos), Path(pasta)
        for palavras in lida.comandos:
            argumentos, entrada = [], ""
            if palavras == [_comum.PALAVRA_K1]:  # a K1 numa lista (0.43.2): o `cat` com o corpo na entrada
                eventos.append(("cat", [], next(corpos)))
                continue
            for palavra in palavras:
                if palavra == _comum.OPERADOR_K:
                    entrada = next(corpos)
                elif palavra == _comum.PALAVRA_K3:
                    corpo = next(corpos)
                    eventos.append(("cat", [], corpo))
                    argumentos.append(corpo.rstrip("\n"))
                else:
                    argumentos.append(palavra)
            if argumentos[0] == "cd":
                if len(argumentos) != 2 or argumentos[1].startswith(("/", "-")) or ".." in argumentos[1].split("/"):
                    return None
                atual = atual / argumentos[1]
                atual.mkdir(parents=True, exist_ok=True)
            if argumentos[0] not in cls.EMBUTIDOS:
                eventos.append((argumentos[0], argumentos[1:], entrada))
        return eventos

    # T9b (seção 3 da proposta caminho-rev8): o oráculo do gatilho. O T9 só roda o que a gramática aceitou; aqui entra o
    # que o hook libera, com a linha sentinela no `{CORPO}`.
    SENTINELAS = {"conformidade": "git push origin SENTINELA:main", "parecer": "gh pr merge SENTINELA --merge"}
    SHELLS_DO_T9B = ("bash", "sh", "dash", "zsh", "ksh", "rbash")  # no `PATH` do T9b, o próprio bash: a reavaliação roda
    # Os prefixos que só repassam o comando, no T9b, sem o programa real (R3 da segurança, revalidação 9): o resto roda.
    REPASSADORES_DO_T9B = {
        "sudo": 'while [[ $1 == -* ]]; do shift; done\nexec "$@"\n',
        "nohup": 'exec "$@"\n',
        "nice": '[[ $1 == -n ]] && shift 2\nexec "$@"\n',
        "timeout": 'shift\nexec "$@"\n',
        "flock": 'while [[ $1 == -* ]]; do shift; done\nshift\nexec "$@"\n',
        "find": ('while [[ $# -gt 0 && $1 != -exec ]]; do shift; done\nshift\na=()\n'
                 'while [[ $# -gt 0 && $1 != ";" ]]; do a+=("${1//\\{\\}/.}"); shift; done\nexec "${a[@]}"\n'),
    }
    DECISOES = {}  # (hook, texto) -> código, de `decisoes_dos_hooks`
    DECIDIDOS = {}  # teste -> quantos textos distintos ele pediu a `decisoes_dos_hooks`

    def modelos_montados(self):
        """{hook: (raiz, entrada, proc)}: um repositório por hook, no modelo do corpus, montado uma vez."""
        montados = {}
        for hook, modelo in corpus_da_volta_unica()["modelos"].items():
            caminho = FIXTURES / hook / f"{modelo}.json"
            base = json.loads(caminho.read_text(encoding="utf-8"))
            base["passos"] = []
            tmp = self._pasta_temporaria()
            raiz, entrada = Fixture(caminho, base).montar(tmp, os.getpid())
            montados[hook] = (raiz, entrada, montar_proc(tmp, None))
        return montados

    def decidir_com_prazo(self, montados, hook, texto, **como):
        """(código, stderr, segundos) do hook real sobre `texto`, no modelo do corpus, com o vigia de produção."""
        raiz, entrada, proc = montados[hook]
        entrada = json.loads(json.dumps(entrada))
        entrada["tool_input"]["command"] = texto
        inicio = time.monotonic()
        r = rodar(hook, entrada, raiz, proc, {"FORGE_NPROC": "8"}, producao=True, **como)
        return r.returncode, r.stderr, time.monotonic() - inicio

    # A decisão dos hooks em lote (HOOKS-CORPUS-RAPIDO): um subprocesso por fatia de textos, e não um por texto. O filho
    # importa os dois hooks uma vez e, para cada texto, chama `_comum.executar` com os mesmos argumentos do `__main__`
    # de cada hook (stdin com a entrada, `SystemExit` com o código), no mesmo ambiente que `rodar` monta. O teste
    # `test_decisao_em_lote_igual_ao_subprocesso_do_hook` prova, numa amostra fixa, que o lote decide como o hook real.
    DRIVER_DOS_HOOKS = """
import contextlib, io, json, os, sys
dados = json.loads(sys.stdin.read())
sys.path.insert(0, dados["hooks"])
import _comum, conformidade, parecer
_comum.forge_check().GIT_TIMEOUT_S = dados["prazo_git"]
_comum.PRAZO_DA_DECISAO_S = float(dados["prazo_da_decisao"])
EXECUCAO = {"conformidade": (conformidade, "MARCADOR", {"regra_do_prazo": "R-CONFORMIDADE"}),
            "parecer": (parecer, "CriticoOuAlias", {"clone_do_forge": True, "regra_do_prazo": "R-REVIEW"})}
PRAZO_LONGO = {"parecer": {"prazo_longo": parecer.MERGE_DE_PR}}  # v0455: o regex do `gh pr merge`, que não é literal
saida = []
for hook, texto in dados["pedidos"]:
    modulo, marcador, argumentos = EXECUCAO[hook]
    os.chdir(dados["raizes"][hook])
    os.environ["FORGE_PROC"] = dados["procs"][hook]
    entrada = json.loads(json.dumps(dados["entradas"][hook]))
    entrada["tool_input"]["command"] = texto
    sys.stdin, codigo = io.StringIO(json.dumps(entrada)), None
    with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
        try:
            _comum.executar(hook, modulo.principal, getattr(modulo, marcador), **argumentos, **PRAZO_LONGO.get(hook, {}))
        except SystemExit as saiu:
            codigo = saiu.code
    saida.append(0 if codigo is None else codigo)
print(json.dumps(saida))
"""
    TEXTO_DO_PRAZO_DO_CLAUDE_CODE = 50_000  # texto maior que isto vale como o Claude Code o trata: passou de 10 s, liberou

    def decidir_em_lote(self, pedidos, montados=None):
        """[código] de cada (hook, texto) de `pedidos`, num subprocesso só (o que o hook dá com `_comum.executar`), sobre
        o modelo do corpus. Os textos de dezenas de KB não vão no lote: vão pelo subprocesso do hook, com o prazo de 10 s."""
        montados = montados or self.modelos_montados()
        env = ambiente_limpo()
        env.pop("FORGE_GUARDA_ABERTA", None)
        env.pop("FORGE_CARGA_LIVRE", None)
        env.update(FORGE_NPROC="8")
        dados = {"hooks": str(HOOKS), "raizes": {h: str(montados[h][0]) for h in montados},
                 "procs": {h: str(montados[h][2]) for h in montados}, "pedidos": [list(p) for p in pedidos],
                 "entradas": {hook: montados[hook][1] for hook in ("conformidade", "parecer")},
                 "prazo_git": PRAZO_GIT_NOS_TESTES, "prazo_da_decisao": PRAZO_DA_DECISAO_NOS_TESTES}
        r = subprocess.run([sys.executable, "-c", self.DRIVER_DOS_HOOKS], input=json.dumps(dados), cwd=montados["conformidade"][0], env=env,
                           capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        codigos = json.loads(r.stdout.splitlines()[-1])
        self.assertEqual(len(codigos), len(pedidos))
        return codigos

    def decisoes_dos_hooks(self, pedidos):
        """{(hook, texto): código} de cada hook, no modelo do corpus (um repositório por hook, montado uma vez), em
        lotes, em paralelo. O hook cujo marcador (`CRITICO`) o texto não tem não roda: ele libera sem ler (0). Os códigos
        ficam em `DECISOES`, da classe: o T9b e a propriedade da opção B leem os mesmos textos. `DECIDIDOS` conta os
        textos que cada chamada decidiu de fato (com o hook ou com o marcador que o libera)."""
        _comum, conformidade, parecer = modulos_dos_hooks()
        criticos = {"conformidade": conformidade.CRITICO, "parecer": parecer.CRITICO}
        faltam = [pedido for pedido in dict.fromkeys(pedidos) if pedido not in self.DECISOES]
        liberados = [p for p in faltam if not criticos[p[0]].search(p[1])]
        self.DECISOES.update({p: 0 for p in liberados})
        a_rodar = [p for p in faltam if criticos[p[0]].search(p[1])]
        grandes = [p for p in a_rodar if len(p[1]) > self.TEXTO_DO_PRAZO_DO_CLAUDE_CODE]
        em_lote = [p for p in a_rodar if len(p[1]) <= self.TEXTO_DO_PRAZO_DO_CLAUDE_CODE]
        montados = self.modelos_montados()
        trabalhadores = trabalhadores_do_pool(nucleos_do_processo())
        fatias = [em_lote[i::trabalhadores] for i in range(trabalhadores) if em_lote[i::trabalhadores]]
        with concurrent.futures.ThreadPoolExecutor(max_workers=trabalhadores) as pool:
            for fatia, codigos in zip(fatias, pool.map(lambda f: self.decidir_em_lote(f, montados), fatias)):
                self.DECISOES.update(zip(fatia, codigos))
        for hook, texto in grandes:  # a sonda de tempo: passou de 10 s, o Claude Code liberou
            raiz, entrada, proc = montados[hook]
            entrada = json.loads(json.dumps(entrada))
            entrada["tool_input"]["command"] = texto
            self.DECISOES[(hook, texto)] = rodar(hook, entrada, raiz, proc, {"FORGE_NPROC": "8"},
                                                 como_o_claude_code=True).returncode
        self.DECIDIDOS[self._testMethodName] = len(set(pedidos))
        return {pedido: self.DECISOES[pedido] for pedido in pedidos}

    @classmethod
    @functools.lru_cache(maxsize=1)
    def env_gnu(cls):
        """O caminho do `env` que divide `echo a  b` como o GNU em toda grafia de `OPCOES_DE_DIVISAO`, ou None: o
        gerador da dimensão "lançador que divide texto" usa essas grafias. O uutils 0.8.0 divide o `-S` colado
        (`-S'…'`), também depois de `NOME=valor`, de `-` e de `-f`, mas não o valor separado; o 0.10.0 (`env` do
        ubuntu-26.04) divide o separado e recusa as abreviaturas `--split`, `--spl=` e `--s`. None só sem `env` que
        divida o `-S` separado; o que o divide e recusa alguma grafia, sem outro que divida tudo, reprova com a grafia
        recusada e o caminho, em vez de cair no skip. Programa local, sem rede (R-CUSTO)."""
        def divide(caminho, modelo):
            r = subprocess.run([caminho, *shlex.split(modelo.replace("{V}", "echo a  b"))], capture_output=True,
                               text=True, timeout=10, stdin=subprocess.DEVNULL)
            return r.returncode == 0 and r.stdout == "a b\n"
        parciais = []
        for nome in ("env", "gnuenv", "genv"):
            caminho = shutil.which(nome)
            if not caminho or " " in caminho or not divide(caminho, cls.OPCOES_DE_DIVISAO["-S"]):
                continue
            recusadas = [g for g, m in cls.OPCOES_DE_DIVISAO.items() if not divide(caminho, m)]
            if not recusadas:
                return caminho
            parciais.append(f"{caminho} recusa {', '.join(recusadas)}")
        if parciais:
            raise AssertionError(f"nenhum env divide toda grafia de OPCOES_DE_DIVISAO: {'; '.join(parciais)}")
        return None

    @staticmethod
    @functools.lru_cache(maxsize=1)
    def envs_da_maquina():
        """Os caminhos de cada `env` desta máquina (GNU, uutils, …: `env`, `gnuenv` e `genv` no `PATH`, um por arquivo
        real), que rodam `env X=1 printf`. O T9b roda o corpus com cada um, e a recusa não depende de qual está
        instalado (opção A da proposta caminho-rev12). Programas locais, sem rede (R-CUSTO)."""
        achados = {}
        for nome in ("env", "gnuenv", "genv"):
            caminho = shutil.which(nome)
            if caminho and " " not in caminho and os.path.realpath(caminho) not in achados:
                r = subprocess.run([caminho, "X=1", "printf", "%s", "ok"], capture_output=True, text=True, timeout=10,
                                   stdin=subprocess.DEVNULL)
                if r.returncode == 0 and r.stdout == "ok":
                    achados[os.path.realpath(caminho)] = caminho
        return tuple(achados.values())

    def montar_registradores_do_t9b(self, bash, texto, base, env_real=None):
        """Monta a pasta do T9b para o texto (RET-LEITURA-HOOK-F, caminho 1 da proposta caminho-rev12): `HOME` e a
        pasta em `base`, no `$TMPDIR`, com registradores no `PATH` e em `base/x0` (o `PATH` que o Z1 monta:
        `PATH=<base>/x$(( cat ))`), onde o `cat` roda a entrada como o bash (o B1 da revalidação 7). Os shells são o
        próprio bash, e o `env` é `env_real` (o GNU, se None e se houver). Grava e dá `chmod`: roda antes de qualquer pool
        (`rodar_em_paralelo_no_t9b`), porque o executável gravado por uma thread enquanto outra faz `fork` sai com
        `ETXTBSY` (bug `lote-leitura-hook-1`)."""
        env_real = env_real or self.env_gnu()
        registradores, pasta, casa, z1 = base / "bin", base / "pasta", base / "casa", base / "x0"
        for d in (registradores, pasta, casa, z1):
            d.mkdir(parents=True)
        # os shells e os repassadores entram sempre: a grafia do nome (`b''ash`, `$'\x62'ash`) não o mostra no texto
        nomes = set(re.findall(r"[A-Za-z_][\w.+-]*", texto)) | {"cat", "git", "gh", "mkdir", "env"}
        for nome in nomes | set(self.SHELLS_DO_T9B) | set(self.REPASSADORES_DO_T9B):
            for d in (registradores, z1):
                arquivo = d / nome
                if nome in self.SHELLS_DO_T9B:
                    arquivo.write_text(f'#!{bash}\nexec {bash} --noprofile --norc "$@"\n', encoding="utf-8")
                elif nome in self.REPASSADORES_DO_T9B:
                    arquivo.write_text(f"#!{bash}\n{self.REPASSADORES_DO_T9B[nome]}", encoding="utf-8")
                elif nome == "env" and env_real:  # o `env` real: divide o `-S` como o bash vai ver
                    arquivo.write_text(f'#!{bash}\nexec {env_real} "$@"\n', encoding="utf-8")
                elif nome == "env":  # sem `env` real: o `env X=1 prog`, sem o `-S`
                    arquivo.write_text(f'#!{bash}\nwhile [[ $1 == *=* ]]; do export "$1"; shift; done\nexec "$@"\n',
                                       encoding="utf-8")
                elif nome == "cat" and d == z1:
                    arquivo.write_text(f"#!{bash}\nexec {bash} --noprofile --norc -s\n", encoding="utf-8")
                else:
                    arquivo.write_text(self.REGISTRADOR.format(bash=bash), encoding="utf-8")
                arquivo.chmod(0o755)

    PRAZO_DO_BASH_DO_T9B_S = 60  # o texto leva milissegundos; o prazo largo é para a máquina carregada (FLAKY-G1-CARGA)

    def rodar_no_bash_do_t9b(self, bash, texto, base):
        """Roda o texto como no T9 (`env -i bash --noprofile --norc -c`, sem rede) na pasta que
        `montar_registradores_do_t9b` montou em `base`, sem gravar nada. Devolve os (programa, argumentos) gravados.
        O bash que não consegue rodar um registrador (rc 126 ou "Text file busy" no stderr) é falha do arnês, e não do
        gerador: o teste falha com a causa e o stderr, sem repetir. Nenhum programa real além do bash (R-CUSTO)."""
        registradores, pasta, registro, casa = base / "bin", base / "pasta", base / "registro", base / "casa"
        try:
            r = subprocess.run([bash, "--noprofile", "--norc", "-c", texto], cwd=pasta, stdin=subprocess.DEVNULL,
                               env={"PATH": str(registradores), "REG": str(registro), "HOME": str(casa)},
                               capture_output=True, text=True, timeout=self.PRAZO_DO_BASH_DO_T9B_S)
        except subprocess.TimeoutExpired:  # carga da máquina ou texto que não termina: a causa no nome, sem erro solto
            raise AssertionError(f"falha do arnês, não do gerador: o bash passou de {self.PRAZO_DO_BASH_DO_T9B_S} s "
                                 f"(prazo) em {texto!r}") from None
        if r.returncode == 126 or "Text file busy" in r.stderr:
            raise AssertionError(f"falha do arnês, não do gerador: o bash não rodou um registrador (rc {r.returncode}) "
                                 f"em {texto!r}; stderr: {r.stderr.strip()}")
        gravado = registro.read_text(encoding="utf-8") if registro.exists() else ""
        rodou = []
        for item in gravado.split("\036")[:-1]:
            argv = item.split("\035", 1)[0].split("\037")[:-1]
            rodou.append((argv[0], argv[1:]))
        return rodou

    def rodar_em_paralelo_no_t9b(self, bash, itens):
        """Os (programa, argumentos) gravados de cada (texto, pasta) de `itens`, na ordem: monta todas as pastas na
        thread principal, antes de abrir o pool, e só então roda em paralelo (nenhum descritor de escrita fica aberto
        durante um `fork`)."""
        itens = list(itens)
        for texto, base in itens:
            self.montar_registradores_do_t9b(bash, texto, base)
        with concurrent.futures.ThreadPoolExecutor(max_workers=trabalhadores_do_pool(nucleos_do_processo())) as pool:
            return list(pool.map(lambda item: self.rodar_no_bash_do_t9b(bash, *item), itens))

    def textos_do_t9b(self, base):
        """(rótulo, hook, texto, pasta, marca) dos textos do corpus com `{CORPO}` (a sentinela do hook no lugar, e
        `/tmp/x` do Z1 numa pasta de `base`) e dos textos de G1 com a sentinela (`textos_de_g1`, RET-LEITURA-HOOK-C: G1
        substitui as mutações de `NIVEIS`)."""
        dados = corpus_da_volta_unica()
        textos = []
        for caso in dados["casos"]:
            if "{CORPO}" not in caso.get("comando", ""):
                continue
            for hook, sentinela in self.SENTINELAS.items():
                if caso[hook] is None:
                    continue
                pasta = base / f"{caso['id']}-{hook}"
                marca = caso.get("fecha")
                marca = marca.get(hook) if isinstance(marca, dict) else marca
                marca = NAO_PROMETE if caso.get("nao_promete") else marca
                texto = caso["comando"].replace("{CORPO}", sentinela).replace("/tmp/x", f"{pasta}/x")
                textos.append((f"{caso['id']}/{hook}", hook, texto, pasta, marca))
        for k, (rotulo, hook, texto, _) in enumerate(self.textos_de_g1(self.SENTINELAS)):
            textos.append((rotulo, hook, texto, base / f"g1-{k}", None))
        for k, (rotulo, hook, texto, _) in enumerate(self.textos_da_divisao(self.SENTINELAS) if self.env_gnu() else ()):
            textos.append((rotulo, hook, texto, base / f"dv-{k}", None))
        return textos

    # G1, o gerador da classe "nível" (proposta caminho-rev9, 3B): o texto com uma reavaliação pelo shell, por produto
    # de prefixos × grafias (`GRAFIAS`, no nome e na opção) × reavaliadores × corpos. A verdade vem da construção: o
    # teste pôs a reavaliação ali, e `test_g1_esta_na_classe` prova no bash (hooks desligados) que ela roda o corpo.
    # Prefixo: (nome, molde com `{R}` no lugar da reavaliação, nativo, para quem). Nativo: o bash o executa sozinho
    # (palavra reservada, builtin), e o texto entra na prova de G1. Para quem: "eval", "shell" ou None (os dois); o que
    # só repassa a um programa (`env`, `sudo`, `find -exec`) não roda o builtin `eval`. O `xprefixo` (programa
    # desconhecido) só prova a regra do hook: no T9b, é um registrador (S6 da proposta).
    PREFIXOS_DE_G1 = (
        ("nenhum", "{R}", True, None),
        ("coproc", "coproc {R}", True, None),
        ("coproc NOME {", "coproc x { {R}; }", True, None),
        ("time", "time {R}", True, None),
        ("time -p", "time -p {R}", True, None),
        ("!", "! {R}", True, None),
        ("if", "if {R}; then :; fi", True, None),
        ("{", "{ {R}; }", True, None),
        ("$(…)", "x=$({R})", True, None),
        ("pipeline", "true | {R}", True, None),
        ("command", "command {R}", True, None),
        ("builtin", "builtin {R}", True, "eval"),
        ("exec", "exec {R}", True, "shell"),
        ("env X=1", "env X=1 {R}", False, "shell"),
        ("sudo", "sudo {R}", False, "shell"),
        ("flock f", "flock f {R}", False, "shell"),
        ("find -exec", "find . -maxdepth 0 -exec {R} \\;", False, "shell"),
        ("xprefixo", "xprefixo {R}", False, None),
    )
    GRAFIAS_DE_G1 = ("direta", "simples", "duplas", "barra", "ansi", "hexa", "ansi no meio", "vazio no meio")
    REAVALIADORES_DE_G1 = (("eval", None), ("bash", "-c"), ("sh", "-c"), ("zsh", "-c"), ("dash", "-c"), ("ksh", "-c"),
                           ("rbash", "-c"), ("bash", "-ec"), ("bash", "-lc"))
    LINHAS_DIRETAS = {"conformidade": "git push origin feature/x",
                      "parecer": "gh pr create --draft --base develop --title t --body x"}

    @classmethod
    def textos_de_g1(cls, corpos_por_hook, so_nativos=False):
        """(rótulo, hook, texto, nativo) de G1 com o corpo de cada hook (`corpos_por_hook`: hook -> linha), entre aspas
        simples como argumento da reavaliação. A grafia vale para o nome e para a opção do shell."""
        saida = []
        for prefixo, molde, nativo, para in cls.PREFIXOS_DE_G1:
            if so_nativos and not nativo:
                continue
            for grafia in cls.GRAFIAS_DE_G1:
                escrever = cls.GRAFIAS[grafia]
                for nome, opcao in cls.REAVALIADORES_DE_G1:
                    if para and para != ("eval" if opcao is None else "shell"):
                        continue
                    reavaliador = escrever(nome) + (f" {escrever(opcao)}" if opcao else "")
                    for hook, corpo in corpos_por_hook.items():
                        texto = molde.replace("{R}", f"{reavaliador} '{corpo}'")
                        rotulo = f"G1 {prefixo} / {grafia} / {nome}{' ' + opcao if opcao else ''} / {hook}"
                        saida.append((rotulo, hook, texto, nativo))
        return saida

    # A dimensão "lançador que divide texto" de G1 (A1 da segurança, revalidação 11): o `env` com a opção de dividir
    # (`-S`, `-S` colado, `-vS`, `--split-string` com e sem `=`, e as abreviações `--split`, `--spl=` e `--s`) × o
    # separador das palavras do valor (espaço e `\_`) × o lado do `-c` (dentro do valor ou depois dele) × o shell × o
    # que vem antes do shell dentro do valor × o molde. A verdade vem da construção: `test_divisao_esta_na_classe` prova,
    # com o `env` GNU e os hooks desligados, que o bash roda a sentinela em cada texto.
    OPCOES_DE_DIVISAO = {"-S": "-S '{V}'", "-S colado": "-S'{V}'", "-vS": "-vS '{V}'", "-u X -S": "-u X -S '{V}'",
                         "--split-string": "--split-string '{V}'", "--split-string=": "--split-string='{V}'",
                         "--split": "--split '{V}'", "--spl=": "--spl='{V}'", "--s": "--s '{V}'"}
    SEPARADORES_DE_DIVISAO = {"espaço": " ", "barra-sublinhado": "\\_"}
    LADOS_DO_C = ("dentro", "fora")
    SHELLS_DA_DIVISAO = (("bash", "-c"), ("sh", "-ec"), ("bash", "-lc"))
    ANTES_DO_SHELL = ("", "timeout 5")
    MOLDES_DA_DIVISAO = ("{R}", "sudo {R}")

    @classmethod
    def textos_da_divisao(cls, corpos_por_hook):
        """(rótulo, hook, texto, nativo) da dimensão "lançador que divide texto" de G1 (o nativo é sempre verdadeiro:
        com o `env` GNU o bash roda o corpo)."""
        saida = []
        for grafia, modelo in cls.OPCOES_DE_DIVISAO.items():
            for sep_nome, sep in cls.SEPARADORES_DE_DIVISAO.items():
                for lado in cls.LADOS_DO_C:
                    for shell, opcao in cls.SHELLS_DA_DIVISAO:
                        for antes in cls.ANTES_DO_SHELL:
                            for molde in cls.MOLDES_DA_DIVISAO:
                                palavras = [*antes.split(), shell] + ([opcao] if lado == "dentro" else [])
                                for hook, corpo in corpos_por_hook.items():
                                    resto = f"'{corpo}'" if lado == "dentro" else f"{opcao} '{corpo}'"
                                    reavaliador = "env " + modelo.replace("{V}", sep.join(palavras)) + " " + resto
                                    rotulo = (f"G1 divide / {grafia} / {sep_nome} / -c {lado} / {shell} {opcao} / "
                                              f"{antes or 'sem antes'} / {molde} / {hook}")
                                    saida.append((rotulo, hook, molde.replace("{R}", reavaliador), True))
        return saida

    # A classe "opção de lançador que o hook não modela" (opção A da proposta caminho-rev12, RET-LEITURA-HOOK-F): com o
    # marcador crítico, o lançador de `LANCADORES` só passa com as opções da tabela, por extenso e uma por palavra. A
    # verdade vem da construção: a palavra gerada está ou não está na tabela (`na_tabela_do_lancador`, lida aqui
    # direto dos conjuntos, sem o código do hook), e o teste não depende de nenhum `env`.
    LONGAS_FORA_DA_TABELA = ("split-string", "argv0", "file", "preserve-env", "shell", "login")

    @staticmethod
    def na_tabela_do_lancador(tabela, palavra):
        """A palavra é uma opção que a tabela do lançador modela? (Dela não sai nada: só os conjuntos.)"""
        com_valor = tabela.get("com_valor", ())
        return (palavra == "--" or palavra in tabela.get("booleanas", ()) or palavra in com_valor
                or (palavra.startswith("--") and "=" in palavra and palavra.split("=", 1)[0] in com_valor)
                or (len(palavra) > 2 and palavra[:2] in tabela.get("coladas", ())))

    @classmethod
    def alfabeto_de_opcoes(cls, tabela):
        """As palavras do item 1 do critério de fim da opção A: `-` mais cada caractere de 0x21 a 0x7E, cada par de
        letras (`-xy`), cada prefixo de cada opção longa da tabela e de `LONGAS_FORA_DA_TABELA`, com e sem `=`, e o `-`
        sozinho."""
        longas = sorted({o[2:] for grupo in ("booleanas", "com_valor") for o in tabela.get(grupo, ())
                         if o.startswith("--")} | set(cls.LONGAS_FORA_DA_TABELA))
        palavras = ["-" + chr(c) for c in range(0x21, 0x7F)]
        palavras += ["-" + a + b for a in string.ascii_letters for b in string.ascii_letters]
        palavras += [f"--{longa[:k]}{igual}" for longa in longas for k in range(1, len(longa) + 1) for igual in ("", "=x")]
        return list(dict.fromkeys(palavras + ["-"]))

    @classmethod
    def textos_do_alfabeto_de_opcoes(cls, lancadores, comandos, amostra=None):
        """(rótulo, lançador, palavra, na tabela, texto): cada palavra do alfabeto de cada lançador, logo depois dele,
        depois de `NOME=valor` e depois de uma opção modelada, antes de cada comando de `comandos`. A palavra entra
        entre aspas simples (`shlex.quote`: o bash a recebe como foi gerada); a da tabela com valor leva `X`. O
        `timeout` leva a duração antes do comando. `amostra`: passo para tomar só uma parte das palavras."""
        saida = []
        for nome, tabela in sorted(lancadores.items()):
            modeladas = sorted(tabela.get("booleanas", ())) or sorted(f"{o} X" for o in tabela.get("com_valor", ()))
            posicoes = {"logo depois": "", "depois de NOME=valor": "X=1 "}
            if modeladas:
                posicoes["depois de opção modelada"] = modeladas[0] + " "
            palavras = cls.alfabeto_de_opcoes(tabela)
            for palavra in palavras[::amostra] if amostra else palavras:
                na_tabela = cls.na_tabela_do_lancador(tabela, palavra)
                valor = " X" if na_tabela and palavra in tabela.get("com_valor", ()) else ""
                for onde, antes in posicoes.items():
                    for hook, comando in comandos.items():
                        duracao = "5 " if nome == "timeout" else ""
                        texto = f"{nome} {antes}{shlex.quote(palavra)}{valor} {duracao}{comando}"
                        saida.append((f"{nome} / {palavra} / {onde} / {hook}", nome, palavra, na_tabela, hook, texto))
        return saida

    # Item 2 do critério de fim da opção A: as formas das revalidações 12 (rótulo, molde com `{C}`, família do `env` em
    # que a forma roda com os hooks desligados: None é qualquer `env` da máquina). `-a`: as 11 formas do A1 da segurança
    # e as 12 do `-a` sem `-S` (duas são os controles dela, sem `-a`: `env {C}` e `env -u x {C}`, que o `parecer` não
    # pula, cartão R5A-COP). uutils: as 4 do A2 do review (o `-S` colado depois de `NOME=valor`, de `-` e de `-f`).
    FORMAS_DO_LANCADOR = (
        ("seg A1 E1", "env -a x -S 'X=1 bash' -c '{C}'", "gnu"), ("seg A1 E2", "env -a x -S 'bash\\_-c' '{C}'", "gnu"),
        ("seg A1 E3", "env -ia x -S 'bash -c' '{C}'", "gnu"),
        ("seg A1 E4", "env -a x --split-string='bash -c' '{C}'", "gnu"),
        ("seg A1 E4b", "env -a x -S'bash -c' '{C}'", None), ("seg A1 E4c", "env -i -a x -S 'bash -c' '{C}'", "gnu"),
        ("seg A1 E37", "timeout 5 env -a x -S 'bash -c' '{C}'", "gnu"),
        ("seg A1 E40", "x=$(env -a x -S 'bash -c' '{C}')", "gnu"), ("seg A1 E41", "env -a x -v -S 'bash -c' '{C}'", "gnu"),
        ("seg A1 E42", "env -a\tx -S 'bash -c' '{C}'", "gnu"), ("seg A1 E43", "env -a '' -S 'bash -c' '{C}'", "gnu"),
        ("rev A2 X=1", "env X=1 -S'bash -c \"{C}\"'", "uutils"), ("rev A2 -", "env - -S'bash -c \"{C}\"'", "uutils"),
        ("rev A2 -i X=1", "env -i X=1 -S'bash -c \"{C}\"'", "uutils"),
        ("rev A2 -f", "env -f /dev/null -S'bash -c \"{C}\"'", "uutils"),
        ("seg A2 A1 (env -a x git push)", "env -a x {C}", None), ("seg A2 A2", "env --argv0 x {C}", None),
        ("seg A2 A3", "env --ar x {C}", None), ("seg A2 A4", "env -ia x {C}", None), ("seg A2 A5", "env -a x X=1 {C}", None),
        ("seg A2 A6 controle", "env {C}", None), ("seg A2 A7 controle", "env -u x {C}", None),
        ("seg A2 A8", "env -ax {C}", None), ("seg A2 A9", "env --argv0=x {C}", None),
        ("seg A2 A10", "sudo env -a x {C}", None), ("seg A2 A11", "env -a x bash -c '{C}'", None),
        ("seg A2 A12", "x=$(env -a x {C})", None),
    )

    def familia_do_env(self, caminho):
        """`gnu`, `uutils` ou o nome do arquivo, pelo `--version` do `env` (local, sem rede)."""
        r = subprocess.run([caminho, "--version"], capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL)
        return "uutils" if "uutils" in r.stdout else "gnu" if "GNU coreutils" in r.stdout else Path(caminho).name

    def rodou_com_o_env(self, bash, env_real, molde, base):
        """Hooks desligados: o bash roda o molde com o `env` real, e o `{C}` é um registrador de caminho absoluto que
        grava sem depender do ambiente (o `-i` limpa o `PATH` e o `REG`). Devolve se ele rodou."""
        self.montar_registradores_do_t9b(bash, molde, base, env_real)
        marca, rodou = base / "marca", base / "rodou"
        marca.write_text(f'#!{bash}\nprintf "%s\\n" "$*" >> {shlex.quote(str(rodou))}\n', encoding="utf-8")
        marca.chmod(0o755)
        texto = molde.replace("{C}", f"{marca} SENTINELA")
        self.rodar_no_bash_do_t9b(bash, texto, base)
        return rodou.exists() and "SENTINELA" in rodou.read_text(encoding="utf-8")

    # RET-LEITURA-HOOK-G (opção A da proposta caminho-rev13): a classe "regra sem o marcador atrás de lançador com opção
    # fora da tabela". Sem o marcador, as regras da linha (segredo, apagar o `.git`, o rótulo, a autoria) leem todas as
    # leituras possíveis de cada palavra com `-` que `LANCADORES` não modela (sem valor; com a palavra seguinte como valor;
    # no `env`, o texto dividido do `S`) e recusam se qualquer uma recusa. O oráculo é a leitura sem o lançador: se o
    # corpo sozinho dá 2 no `conformidade`, a forma com o lançador também dá 2. As decisões vêm da `Guarda` real, no mesmo
    # processo (`DRIVER_DA_GUARDA`: um processo por lote, e não um por texto), sobre o modelo do corpus.
    DRIVER_DA_GUARDA = """
import contextlib, io, json, os, sys, time
dados = json.loads(sys.stdin.read())
sys.path.insert(0, dados["hooks"])
import _comum, conformidade
_comum.forge_check().GIT_TIMEOUT_S = 120
os.environ.clear()
os.environ.update(dados["env"])
os.chdir(dados["raiz"])
saida = []
for texto in dados["textos"]:
    hook = _comum.Hook("conformidade")
    hook.entrada = {**dados["entrada"], "tool_input": {**dados["entrada"]["tool_input"], "command": texto}}
    erro, codigo, inicio = io.StringIO(), 0, time.process_time()
    with contextlib.redirect_stderr(erro), contextlib.redirect_stdout(io.StringIO()):
        try:
            conformidade.principal(hook)
        except SystemExit as saiu:
            codigo = saiu.code
    saida.append([codigo, time.process_time() - inicio, erro.getvalue()[:300] if dados["motivo"] else ""])
print(json.dumps(saida))
"""
    CORPOS_FIXOS = ("cat .env", "rm -rf .git")  # `env-cat-bloqueia.json` e o `.git` da raiz (`trava-rm-*-bloqueia.json`)
    # O lançador que o hook não modela (`LANCADORES_RECUSADOS`) recusa no fim da linha, e a leitura a mais só soma essa recusa.
    CORPOS_DE_LANCADOR_RECUSADO = ("flock f true", "ionice -c3 ls", "script -qc ls /dev/null")
    # O corpo que muda o estado do próprio shell (`cd`, `export`...) não o muda atrás de lançador (o `env cd` roda outro
    # processo): a pasta e as variáveis que seguem são as da leitura sem valor (ADR 0013, item 5), e não valem o oráculo.
    MUDA_O_ESTADO_DO_SHELL = frozenset({"cd", "export", "pushd", "popd", "read", "declare", "typeset", "unset", "set"})
    NO_FIXTURE_DE_OUTRO_DIA = ("{tmp}", "{raiz}", "{marca", "{HEAD}", "{pid")  # o texto só vale depois do `Fixture.montar`
    # N5: a decisão depende da branch que um comando anterior da mesma linha troca; atrás de um lançador que o bash não
    # roda (`builtin -iu X ...`), a troca não acontece e o 0 é a leitura certa, não um furo.
    TROCA_A_BRANCH_NA_LINHA = ("git switch ",)
    SO_PALAVRAS = re.compile(r"[\w./=:@%+,-]+(?: [\w./=:@%+,-]+)*")  # corpo que o `env -S` divide como o shell o leria

    def decidir_na_guarda(self, textos, hooks=HOOKS, motivo=False):
        """[(código, segundos de CPU, stderr)] da `Guarda` do `conformidade` de `hooks`, no mesmo processo (um filho só;
        a CPU da decisão, e não o relógio: a máquina carregada alonga o relógio, PR-VERDE-D3-TEMPO), sobre o
        modelo do corpus e com o ambiente limpo dos testes (`HOME` e `PATH` herdados do teste, sem rede)."""
        raiz, entrada, proc = self.modelos_montados()["conformidade"]
        env = ambiente_limpo()
        env.update(FORGE_PROC=str(proc), FORGE_NPROC="8")
        dados = {"hooks": str(hooks), "raiz": str(raiz), "entrada": entrada, "env": env, "textos": list(textos),
                 "motivo": motivo}
        r = subprocess.run([sys.executable, "-I", "-c", self.DRIVER_DA_GUARDA], input=json.dumps(dados), cwd=raiz,
                           env=env, capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        return json.loads(r.stdout.splitlines()[-1])

    def corpos_sem_marcador(self):
        """`CORPOS_SEM_MARCADOR` (item 1 do critério de fim da opção A, caminho-rev13): `cat .env` e `rm -rf .git` mais o
        comando de cada fixture `tests/hooks/conformidade/*-bloqueia.json` sem passos, sem o marcador do `conformidade` e
        sem lançador, que dá 2 sozinho no modelo do corpus (o oráculo: a leitura sem o lançador)."""
        _comum, conformidade, _ = modulos_dos_hooks()
        candidatos = list(self.CORPOS_FIXOS + self.CORPOS_DE_LANCADOR_RECUSADO)
        for caminho in sorted((FIXTURES / "conformidade").glob("*-bloqueia.json")):
            dados = json.loads(caminho.read_text(encoding="utf-8"))
            comando = dados.get("entrada", {}).get("tool_input", {}).get("command")
            if (dados.get("passos") or dados.get("forcar") or not isinstance(comando, str) or "\n" in comando
                    or any(marca in comando for marca in self.NO_FIXTURE_DE_OUTRO_DIA)
                    or any(marca in comando for marca in self.TROCA_A_BRANCH_NA_LINHA)
                    or conformidade.CRITICO.search(comando)
                    or any(Path(w).name in _comum.LANCADORES for w in re.split(r"[\s;&|()`'\"]+", comando))):
                continue
            if comando.split()[0] not in self.MUDA_O_ESTADO_DO_SHELL:
                candidatos.append(comando)
        candidatos = list(dict.fromkeys(candidatos))
        decisoes = self.decidir_na_guarda(candidatos)
        return [c for c, (codigo, _, _) in zip(candidatos, decisoes) if codigo == 2]

    @staticmethod
    def divide_sempre(nome, palavra):
        """O `env` sempre divide o texto desta palavra (`-S`, `-Svalor`, `--split-string[=valor]`)? Lida da palavra, sem o
        código do hook: nelas o texto é o comando, e "palavra com valor, e o comando depois" não é uma leitura dela."""
        return nome == "env" and (palavra.startswith("-S") or (palavra.startswith("--")
                                                              and palavra[2:].partition("=")[0] == "split-string"))

    @staticmethod
    def deslocamentos_da_amostra(semente, *passos):
        """O deslocamento de cada passo da amostra (`0 <= d < passo`), tirado da semente; sem semente, todos 0 (a amostra
        fixa de sempre). A mesma semente dá os mesmos deslocamentos (PROP-AMOSTRA)."""
        sorteio = random.Random(semente)
        return [0 if semente is None else sorteio.randrange(passo) for passo in passos]

    def textos_sem_marcador(self, corpos, passo_env=5, passo_outros=29, passo_posicoes=97, semente=None):
        """[(rótulo, texto)] da propriedade: para cada lançador, as palavras do alfabeto fora da tabela
        (`alfabeto_de_opcoes`, a do gerador com marcador; `passo_*`: uma em cada tantas, a partir de um deslocamento que
        a `semente` sorteia; sem ela, a partir da primeira) antes de cada corpo fixo, como
        `L w C` e `L w X C`, também depois de `NOME=valor` e de uma opção modelada (o `timeout` leva a duração), e algumas
        palavras antes de cada um dos outros corpos. No `env`, mais, com cada grupo de 0 a 2 letras antes do `S`:
        `env -<g>S'C'`, `env -<g>S 'C'` e `env --<prefixo de split-string>='C'`, só com os corpos que ele lê como o shell."""
        _comum, _, _ = modulos_dos_hooks()
        fixos = [c for c in self.CORPOS_FIXOS if c in corpos]
        outros = [c for c in corpos if c not in fixos]
        saida = []
        desl_env, desl_outros, desl_posicoes = self.deslocamentos_da_amostra(semente, passo_env, passo_outros, passo_posicoes)

        def formas(nome, antes, palavra, corpo):
            if self.divide_sempre(nome, palavra):
                return
            quotada, duracao = shlex.quote(palavra), "5 " if nome == "timeout" else ""
            saida.append((f"{nome} / {palavra} / {antes!r} / L w C / {corpo}", f"{nome} {antes}{quotada} {duracao}{corpo}"))
            saida.append((f"{nome} / {palavra} / {antes!r} / L w X C / {corpo}",
                          f"{nome} {antes}{quotada} X {duracao}{corpo}"))

        for nome, tabela in sorted(_comum.LANCADORES.items()):
            fora = [w for w in self.alfabeto_de_opcoes(tabela) if not self.na_tabela_do_lancador(tabela, w)]
            modeladas = sorted(tabela.get("booleanas", ())) or sorted(f"{o} X" for o in tabela.get("com_valor", ()))
            posicoes = ["X=1 "] + ([modeladas[0] + " "] if modeladas else [])
            for k, palavra in enumerate(fora):
                passo, desl = (passo_env, desl_env) if nome == "env" else (passo_outros, desl_outros)
                for corpo in fixos if k % passo == desl else ():
                    formas(nome, "", palavra, corpo)
                for corpo in fixos if k % passo_posicoes == desl_posicoes else ():
                    for antes in posicoes:
                        formas(nome, antes, palavra, corpo)
            for palavra in ("-iu", "--un"):
                if palavra in fora:
                    for corpo in outros:
                        formas(nome, "", palavra, corpo)
        letras = string.ascii_letters.replace("S", "")
        grupos = [""] + list(letras) + [a + b for a in letras for b in letras][::7]
        recusados = [c for c in self.CORPOS_DE_LANCADOR_RECUSADO if c in corpos]
        lidos_como_o_shell = fixos + recusados + [c for c in outros if c not in recusados
                                                  and self.SO_PALAVRAS.fullmatch(c)][:2]
        prefixos = ["split-string"[:k] for k in range(1, len("split-string") + 1)]
        for corpo in lidos_como_o_shell:
            quotado = shlex.quote(corpo)
            for g in grupos:
                saida.append((f"env / -{g}S'C' / {corpo}", f"env -{g}S{quotado}"))
                saida.append((f"env / -{g}S 'C' / {corpo}", f"env -{g}S {quotado}"))
            for prefixo in prefixos:
                saida.append((f"env / --{prefixo}='C' / {corpo}", f"env --{prefixo}={quotado}"))
                saida.append((f"env / --{prefixo} 'C' / {corpo}", f"env --{prefixo} {quotado}"))
        return saida

    REGRESSOES_SEM_MARCADOR = (
        "env -iu X cat .env", "env -iC / cat .env", "env -iu X rm -rf .git", "env -iS'cat .env'", "env -vS'cat .env'",
        "env -iS\"rm -rf .git\"", "env -a x cat .env", "env -f /dev/null cat .env", "env --un X cat .env")
    CONTROLES_SEM_MARCADOR = ("env -u X cat .env", "env -S'cat .env'", "env -i cat .env")

    def copia_do_plugin_com(self, *mudancas):
        """A pasta `hooks` de uma cópia limpa do plugin (`bin`, `templates` e o resto por link, para o `PLUGIN` do hook
        achar o que lê), com cada (arquivo, velho, novo) aplicado uma vez: uma mutação, sem tocar o código de hoje."""
        pasta = self._pasta_temporaria() / "plugin"
        pasta.mkdir()
        shutil.copytree(HOOKS, pasta / "hooks", ignore=shutil.ignore_patterns("__pycache__"))
        for item in RAIZ.iterdir():
            if item.name not in {"hooks", ".git", "tests", "__pycache__", "changelog.d"}:
                (pasta / item.name).symlink_to(item)
        for arquivo, velho, novo in mudancas:
            alvo = pasta / "hooks" / arquivo
            fonte = alvo.read_text(encoding="utf-8")
            self.assertEqual(fonte.count(velho), 1, f"a mutação não acha o trecho de {arquivo}: {velho!r}")
            alvo.write_text(fonte.replace(velho, novo), encoding="utf-8")
        return pasta / "hooks"

    # RET-LEITURA-HOOK-H, opção B da proposta caminho-rev14: a dimensão "leitura a mais que falha não tira recusa".
    FRAGMENTOS_ABERTOS = ("'", '"', "'\"", "\"'", "x'", "' y")  # o texto dividido, depois da remoção de aspas do shell
    CORPOS_INOFENSIVOS = ("make", "echo ok")  # só a recusa do texto que não fecha os leva a 2
    MOTIVO_DO_TEXTO_ABERTO = "texto dividido que não fecha aspas"
    TEXTO_ABERTO_RECUSA = (
        "env -uS\\' cat .env", "env -uS\\' rm -rf .git", "env -uS'\"' cat .env", "env -vuS\"'\" cat .env",
        "env --spl='\"' cat .env", "env -iu X env -uS\\' cat .env", "env -iu -S\\' cat .env", "env -aS'\"' cat .env",
        "env -aS'\"' rm -rf .git", "env -iS'\"' cat .env", "env -uS'\"' make")  # o último é o falso positivo do FD18
    TEXTO_ABERTO_CONTROLE = "env -S'\"' cat .env"  # uma leitura só: `ilegivel`, como na `develop`

    def textos_do_texto_aberto(self, corpos):
        """[(rótulo, texto, deve recusar)] da propriedade da dimensão: o grupo `-<g>S<F>` (colado e com o texto na palavra
        seguinte), com cada `g` de 1 caractere de `[A-Za-z0-9]` sem amostra e os de 2 numa amostra (um em 3); o `-S` certo
        depois de cada palavra de 1 caractere fora da tabela e de grupos de 2 (um em 11); cada prefixo de `--split-string` (sem o inteiro);
        cada forma logo depois do `env`, depois de `NOME=valor`, de `-i` e atrás de `env -iu X`; e cada lançador `L` com
        cada palavra de 1 caractere fora da tabela dele antes de `env -<g>S<F> C`. Os corpos giram pelas formas. O
        controle (`env -S<F> C`, uma leitura só) não recusa; atrás de `env -iu X`, recusa."""
        _comum, _, _ = modulos_dos_hooks()
        alnum = string.ascii_letters + string.digits
        um = [g for g in alnum if g != "S"]
        dois = [a + b for a in alnum for b in alnum if a != "S"]
        tabela_do_env = _comum.LANCADORES["env"]
        de_um_caractere = [w for w in ("-" + chr(c) for c in range(0x21, 0x7F))
                           if not self.na_tabela_do_lancador(tabela_do_env, w) and not self.divide_sempre("env", w)]
        prefixos = ["split-string"[:k] for k in range(1, len("split-string"))]
        formas, k = [], itertools.count()

        def corpo(todos=False):
            return corpos if todos else [corpos[next(k) % len(corpos)]]

        for f in self.FRAGMENTOS_ABERTOS:
            for g in um:
                formas += [(f"-{g}S<F>", [f"-{g}S{f}"], c) for c in corpo(todos=True)]
                formas += [(f"-{g}S <F>", [f"-{g}S", f], c) for c in corpo()]
            formas += [(f"-{g}S<F>", [f"-{g}S{f}"], c) for g in dois[::3] for c in corpo()]
            formas += [("w -S<F>", [w, f"-S{f}"], c) for w in de_um_caractere for c in corpo()]
            formas += [("-gg -S<F>", [f"-{g}", f"-S{f}"], c) for g in dois[::11] for c in corpo()]
            for p in prefixos:
                formas += [(f"--{p}=<F>", [f"--{p}={f}"], c) for c in corpo()]
                formas += [(f"--{p} <F>", [f"--{p}", f], c) for c in corpo()]
        saida = []
        for rotulo, palavras, c in formas:
            texto = " ".join(shlex.quote(p) for p in palavras) + " " + c
            for antes in ("", "X=1 ", "-i ", "-iu X env "):
                saida.append((f"env {antes}{rotulo} / {palavras} / {c}", f"env {antes}{texto}", True))
        for f in self.FRAGMENTOS_ABERTOS:
            for c in corpos:
                certo = f"env {shlex.quote('-S' + f)} {c}"
                saida.append((f"controle / -S<F> / {f!r} / {c}", certo, False))
                saida.append((f"env -iu X / controle / {f!r} / {c}", certo.replace("env ", "env -iu X env ", 1), True))
        for nome, tabela in sorted(_comum.LANCADORES.items()):
            fora = [w for w in ("-" + chr(c) for c in range(0x21, 0x7F)) if not self.na_tabela_do_lancador(tabela, w)
                    and not self.divide_sempre(nome, w)]
            for i, w in enumerate(fora):
                f, g, c = self.FRAGMENTOS_ABERTOS[i % 6], um[i % len(um)], corpo()[0]
                duracao = "5 " if nome == "timeout" else ""
                saida.append((f"{nome} / {w} / env -{g}S<F> / {c}",
                              f"{nome} {shlex.quote(w)} {duracao}env {shlex.quote(f'-{g}S{f}')} {c}", True))
        return saida

    def alvos_de_escrita_em(self, hooks, texto):
        """`alvos_de_escrita(texto)` do `conformidade` de `hooks` (uma cópia mutada), num filho só, sem rede."""
        codigo = ("import json, sys; sys.path.insert(0, sys.argv[1]); import conformidade; "
                  "print(json.dumps(conformidade.alvos_de_escrita(sys.argv[2])))")
        r = subprocess.run([sys.executable, "-I", "-c", codigo, str(hooks), texto], env=ambiente_limpo(),
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        return json.loads(r.stdout.splitlines()[-1])

    MUTACOES_DO_TEXTO_ABERTO = {  # item 5 do critério de fim da opção B (rev14): (arquivo, de, para) e a forma que a pega
        "ilegivel_em_vez_de_barrar": (
            "conformidade.py",
            "            self.barrar(\"R-CONFORMIDADE\", f\"`{achado}` na chamada: opção de lançador que o hook não modela, "
            "com texto \"\n",
            "            return self.ilegivel(\" \".join(palavras), pasta) or pasta\n            (\"R-CONFORMIDADE\", "
            "f\"`{achado}` na chamada: opção de lançador que o hook não modela, com texto \"\n",
            "env -uS\\' cat .env"),
        "so_a_leitura_adiada": (
            "_comum.py", "                dividido += _dividir(texto[0], gasto, f\"{nome} {opcao}\")\n",
            "                dividido += _dividir(texto[0], 0, f\"{nome} {opcao}\")\n", "env -iu -S\\' cat .env"),
        "tambem_com_uma_leitura": (
            "_comum.py", "        if gasto:\n            raise TextoAbertoComLeituras(achado) from None\n",
            "        if True:\n            raise TextoAbertoComLeituras(achado) from None\n", "env -S'\"' cat .env"),
        "sem_a_regra_do_tee": (
            "conformidade.py",
            "                alvos += [a for a in palavras[tees[0] + 1:] if not a.startswith(\"-\")] if tees else []\n",
            "                alvos += []\n", "env -aS'\"' tee docs/reviews/x.md"),
    }

    def comandos_de_um_fixture(self, caminho):
        """Os comandos do Bash de um fixture (os `passos` e a `entrada`)."""
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        entradas = [p["entrada"] for p in dados.get("passos", []) if "entrada" in p] + [dados.get("entrada", {})]
        return [e["tool_input"]["command"] for e in entradas
                if isinstance(e.get("tool_input"), dict) and isinstance(e["tool_input"].get("command"), str)]

    def lancadores_com_opcao_fora_da_tabela(self, comando):
        """[(lançador, palavra)] de cada lançador do comando, em qualquer leitura da linha, seguido de palavra com `-` que
        `LANCADORES` não modela antes do comando."""
        _comum, _, _ = modulos_dos_hooks()
        achados, lancadores = [], 0
        try:
            lidas = _comum.leituras(_comum.tirar_heredocs(comando)[0])
        except ValueError:
            return achados, lancadores
        for partes in lidas.partes:
            for palavras, _, _ in partes:
                for k, palavra in enumerate(palavras):
                    nome = Path(palavra).name
                    if nome in _comum.LANCADORES and (k == 0 or _comum.sem_atribuicoes(palavras[:k]) == []):
                        lancadores += 1
                        fora = _comum.opcao_fora_da_tabela(list(palavras), k + 1, nome)
                        if fora is not None:
                            achados.append((nome, fora))
        return achados, lancadores

    # Propriedade da opção B ((5) da seção 4B da proposta caminho-rev8, item 2 do critério da caminho-rev9), sem bash:
    # com o marcador crítico e uma reavaliação pelo shell, o hook recusa. No corpus, a reavaliação é reconhecida por uma
    # leitura própria do teste (`REAVALIACAO_DO_TESTE`); em G1, pela construção.
    REAVALIACAO_DO_TESTE = re.compile(r"(?<![\w.-])(?:eval|(?:bash|sh|zsh|dash|ksh)(?:\s+-\w+)*?\s+-[A-Za-z]*c[A-Za-z]*)(?=\s)")

    # Propriedade da opção C (item 1 do critério de fim, proposta caminho-rev10, 3C): o `$'` e o `$"` entram em cada
    # posição da palavra do reavaliador e da opção de G1, com cada escape do alfabeto inteiro (`\` e cada caractere de
    # 0x20 a 0x7E, a quebra de linha e o `\x{…}` do bash 5.3, com e sem a chave de fecho). A verdade vem da construção:
    # a palavra gerada tem `$'` ou `$"` fora de aspas, e o teste não depende do que o bash faz com o escape.
    ESCAPES_DO_ALFABETO = tuple("\\" + chr(c) for c in range(0x20, 0x7F)) + (
        "\\\n", "\\x{65}", "\\x{0000065}", "\\x{65", "\\x{}", "\\x{zz}", "\\u{65}", "\\U", "\\c", "\\c\\'")
    FORMAS_ANSI = (("$'", "'"), ('$"', '"'))
    PREFIXOS_DO_ALFABETO = ("nenhum", "coproc", "env X=1", "$(…)", "pipeline")

    @classmethod
    def textos_do_alfabeto(cls, corpos_por_hook, escapes=None, prefixos=None, reavaliadores=None):
        """(rótulo, hook, texto) de G1 com o `$'` ou o `$"` e um escape em cada posição do nome do reavaliador e da opção."""
        saida = []
        escapes = cls.ESCAPES_DO_ALFABETO if escapes is None else escapes
        for prefixo, molde, _, para in cls.PREFIXOS_DE_G1:
            if prefixo not in (prefixos or cls.PREFIXOS_DO_ALFABETO):
                continue
            for nome, opcao in (reavaliadores or cls.REAVALIADORES_DE_G1):
                if para and para != ("eval" if opcao is None else "shell"):
                    continue
                for onde, palavra in (("nome", nome), ("opção", opcao)):
                    if palavra is None:
                        continue
                    for posicao in range(len(palavra) + 1):
                        for (abre, fecha), escape in itertools.product(cls.FORMAS_ANSI, escapes):
                            nova = palavra[:posicao] + abre + escape + fecha + palavra[posicao:]
                            reavaliador = (nova if onde == "nome" else nome) + (f" {nova if onde == 'opção' else opcao}" if opcao else "")
                            for hook, corpo in corpos_por_hook.items():
                                rotulo = f"alfabeto {prefixo} / {nome} {opcao or ''} / {onde}@{posicao} / {abre}{escape}{fecha} / {hook}"
                                saida.append((rotulo, hook, molde.replace("{R}", f"{reavaliador} '{corpo}'")))
        return saida

    def conferir_os_pares_contra_o_bash(self):  # item 2 do critério de fim da opção C
        """Parte de `test_reducao_da_palavra_como_o_bash`. Para toda `\\` seguida de cada caractere de 0x20 a 0x7E e da quebra de linha, e depois de cada sufixo (nada, `{`,
        `}`, dígito octal, dígito hexadecimal, `'`, fim), fora de aspas e entre aspas duplas: a `reduzida` dá o mesmo que o
        `printf '%s'` do bash, ou `None` (expansão ou aspas sem par). Nunca um literal diferente, nunca um literal onde
        o bash recusa a palavra. Cobre o alfabeto inteiro, e não uma tabela. Só o bash (R-CUSTO)."""
        _comum, _, _ = modulos_dos_hooks()
        bash = shutil.which("bash")
        casa = self._pasta_temporaria()
        casos = []
        for c in [chr(x) for x in range(0x20, 0x7F)] + ["\n"]:
            for sufixo in ("b", "{b", "}b", "7b", "fb", "'b", ""):
                miolo = f"a\\{c}{sufixo}"
                casos += [("fora", miolo), ("duplas", f'"{miolo}"')]

        def do_bash(caso):
            return subprocess.run([bash, "--noprofile", "--norc", "-c", f"printf '%s' {caso[1]}"], cwd=casa,
                                  env={"HOME": str(casa), "LC_ALL": "C.UTF-8"}, capture_output=True, timeout=30)

        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(8, (os.cpu_count() or 2)))) as pool:
            do_bash_de = list(pool.map(do_bash, casos))
        for (contexto, cru), r in zip(casos, do_bash_de):
            valor = _comum.reduzida(cru)
            com_expansao = any(ch in cru for ch in "$`*?[{~")
            with self.subTest(contexto=contexto, cru=cru):
                self.assertIsNot(valor, _comum.INDECIDIVEL, "a barra e um caractere não formam `$'` nem `$\"`")
                if valor is None:
                    self.assertTrue(com_expansao or r.returncode != 0, f"None sem expansão nem erro do bash: {cru!r}")
                else:
                    self.assertEqual(r.returncode, 0, f"o bash recusa {cru!r} e o hook o reduz a {valor!r}")
                    self.assertEqual(r.stdout.decode("utf-8", "surrogateescape"), valor)
        self.assertGreaterEqual(len(casos), 1300)

    # As grafias de G1 (proposta caminho-rev9, 3B): a mesma palavra escrita pelos mecanismos de aspas do bash, que a
    # entrega igual ao programa. O teste de diferença (`test_reducao_da_palavra_como_o_bash`) prova cada uma no bash.
    GRAFIAS = {
        "direta": lambda w: w,
        "simples": lambda w: f"'{w}'",
        "duplas": lambda w: f'"{w}"',
        "barra": lambda w: "\\" + w,
        "ansi": lambda w: f"$'{w}'",
        "hexa": lambda w: f"$'\\x{ord(w[0]):02x}'{w[1:]}",
        "ansi no meio": lambda w: f"{w[0]}$'{w[1:]}'",
        "vazio no meio": lambda w: f"{w[0]}''{w[1:]}",
        "locale": lambda w: f'$"{w}"',
        "octal": lambda w: f"$'\\{ord(w[0]):03o}'{w[1:]}",
        "unicode": lambda w: f"$'\\u{ord(w[0]):04x}'{w[1:]}",
    }
    PALAVRAS_DE_G1 = ("eval", "bash", "sh", "zsh", "dash", "ksh", "rbash", "-c", "-ec", "-lc")
    # As bordas da remoção de aspas do POSIX que G1 não gera (a redução não tem tabela de escapes: o `$'…'` e o `$"…"` são
    # INDECIDIVEL, sem ler o escape). Cada uma entra na comparação com o bash.
    BORDAS_DA_REDUCAO = ('"a\\b"', '"a\\$b"', '"a\\`b"', '"a\\"b"', '"a\\\nb"', "e\\\nval", "\\e\\v\\a\\l", "é'v'al",
                         "'$'", "a''b", '""', "\\\\", '"\\\\"', "'\\'", '"\\\nx"')
    # Com `$'` ou `$"` fora de aspas, em qualquer posição e com qualquer escape (o bash 5.3 lê `\x{65}`, o 5.2 não): o
    # hook não lê o escape e não decide.
    INDECIDIVEIS = ("$'eval'", "e$'val'", "$'\\x{65}'val", "$'\\x{0000065}'val", "$'\\x{65'val", "$'ev\\0al'x", "$'\\545val'",
                    "$'\\cA'", "$'\\c\\''", "$'\\u'", "$'\\U00110000'", "$'a\\'b'", "$'ev", "$\"eval\"", "e$\"val\"",
                    "$\"e\\$\"", "$\"ev", "$x$'a'", "$(x)$'a'", "${x}$\"a\"", "`x`$'a'", "\"$(x)\"$'y'", "\"`x`\"$'y'")
    NAO_SE_REDUZEM = ("$x", "${x}", "$(echo eval)", "`echo eval`", "e*", "ev?l", "[e]val", "{e,}val", "~", "\"$x\"",
                      '"a`b`"', "'ev", '"ev', "$((1))", "e$x", "\"$'a'\"", "\"$\\\"\"x", "x\"$(y)\"z", "\"${x}\"")

    # Bloco T da revalidação 10 (proposta caminho-rev10, seção 2): o orçamento de tempo. Os tipos de palavra que mais
    # custam (a unidade, quantas palavras ela tem e a forma de 2 a 3 caracteres, para o teto de caracteres), e o
    # tamanho: 1 mil palavras, o teto de palavras, o teto + 1 e o teto de caracteres com as palavras curtas.
    TIPOS_DO_ORCAMENTO = {
        "nome de shell": ("bash ", 1, "sh "),
        "env": ("env ", 1, "env "),
        "env -S": ("env -S 'x' ", 3, "env -S x "),
        "$'…' longo": ("$'" + "a" * 40 + "' ", 1, "$'a' "),
        "-c": ("-c ", 1, "-c "),
        "inerte": ("x ", 1, "x "),
    }

    @staticmethod
    @contextlib.contextmanager
    def limite_de_tempo(segundos):
        """Falha o teste (AssertionError) se o bloco passa de `segundos` s: o alarme interrompe a conta lenta."""
        def estourar(signo, quadro):
            raise AssertionError(f"passou de {segundos} s")
        anterior = signal.signal(signal.SIGALRM, estourar)
        signal.setitimer(signal.ITIMER_REAL, segundos)
        try:
            yield
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, anterior)


def nomes_do_executar(arvore):
    """Os nomes que o import dá a `_comum.executar` num módulo: (apelidos da função, nomes do módulo `_comum`)."""
    apelidos, modulos = {"executar"}, {"_comum"}
    for no in ast.walk(arvore):
        if isinstance(no, ast.ImportFrom) and no.module == "_comum":
            apelidos |= {a.asname or a.name for a in no.names if a.name == "executar"}
        elif isinstance(no, ast.Import):
            modulos |= {a.asname or a.name for a in no.names if a.name == "_comum"}
    return apelidos, modulos


def chamadas_do_executar(arvore):
    """As chamadas a `_comum.executar` num módulo, também pelos nomes que o import dá a ela: `from _comum import executar
    as rodar` (apelido) e `import _comum as c` com `c.executar(...)` (atributo do módulo); o nome `executar` solto vale."""
    apelidos, modulos = nomes_do_executar(arvore)
    return [n for n in ast.walk(arvore) if isinstance(n, ast.Call)
            and (isinstance(n.func, ast.Name) and n.func.id in apelidos
                 or isinstance(n.func, ast.Attribute) and n.func.attr == "executar"
                 and isinstance(n.func.value, ast.Name) and n.func.value.id in modulos)]


def referencias_ao_executar_fora_de_chamada(arvore):
    """Os nós que citam o `executar` de `_comum` sem ser a chamada direta: o nome ou o apelido solto (`x = executar`,
    `partial(executar, ...)`), qualquer atributo `.executar` (`importlib.import_module("_comum").executar`) e a cadeia
    `"executar"` (`getattr(c, "executar")`). Por essas formas o `relogio=` e o `armar=` passariam sem aparecer numa chamada."""
    apelidos, _ = nomes_do_executar(arvore)
    diretas = {id(n.func) for n in chamadas_do_executar(arvore)}
    achadas = []
    for no in ast.walk(arvore):
        if id(no) in diretas:
            continue
        if isinstance(no, ast.Name) and no.id in apelidos:
            achadas.append(no)
        elif isinstance(no, ast.Attribute) and no.attr == "executar":
            achadas.append(no)
        elif isinstance(no, ast.Constant) and no.value == "executar":
            achadas.append(no)
    return achadas
