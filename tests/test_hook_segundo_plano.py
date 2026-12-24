"""AGENTE-PRESO-ESPERANDO-SHELL (v049 E1.1491, P1a do desenho 79): o hook `segundo_plano` no PreToolUse do `SubagentHandback`
recusa (saída 2, `R-TETO: segundo plano vivo (`) o subagente que tem no próprio transcript um `backgroundTaskId` de shell
lançado e sem notificação de término no transcript (P1b, E1.2491, classe `Terminado`), até a válvula (P1c, classe `Valvula`). Obrigações
(desenho 79, linha P1a e tabelas A5, A6, A16 e D2): o caminho do transcript (as duas formas, `fullmatch` do `agent_id`, sem
link, só arquivo regular), a leitura inteira até o teto com prazo, a dúvida que libera e grava `segundo_plano: duvida <motivo>`
(motivo do conjunto fechado) e o "lançado" lido só do campo do Claude Code.

O hook roda em subprocesso (`python3 -s -E`, como o hooks.json o fará), com `HOME` temporário e ambiente sem `FORGE_*` (AR-4).
Fixtures só sob tempfile e sintéticas: nenhum transcript real no repositório (o repositório é público). A saída 2 também é a do
Python que não acha o script: toda recusa confere o texto `R-TETO` no stderr, para a ausência do módulo nunca passar por recusa."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MODULO = RAIZ / "hooks" / "segundo_plano.py"
AGENTE = "a0123456789abcdef"
OUTRO = "afedcba9876543210"
SESSAO = "0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d"
SHELL = "bq1w2e3r4"
TETO = 16 * 1024 * 1024  # TETO_DO_TRANSCRIPT do desenho 79 (A5): acima dele é dúvida `tamanho`, sem ler
MOTIVOS = {"caminho", "leitura", "tamanho", "prazo", "forma", "sem-agente", "interno"}  # conjunto fechado (D2)
RODAR = ["-s", "-E"]  # a forma de chamada do hooks.json
# Prelúdios: o subprocesso troca uma peça do Python antes de rodar o hook (relógio que corre; abertura que explode).
LANCADOR = "import runpy, sys; sys.path.insert(0, sys.argv[1]); runpy.run_path(sys.argv[2], run_name='__main__')"
RELOGIO_QUE_CORRE = ("import time\n_r, _n = time.monotonic, [0]\n"
                     "def _m():\n    _n[0] += 1\n    return _r() + _n[0] * 10.0\n"
                     "time.monotonic = _m\n")
ABERTURA_QUE_EXPLODE = ("import os\n_o = os.open\n"
                        "def _f(p, *a, **k):\n    if 'agent-' in str(p) and str(p).endswith('.jsonl'):\n        raise RuntimeError('boom')\n"
                        "    return _o(p, *a, **k)\nos.open = _f\n")


def lancado(id_=SHELL, **mudar):
    """A linha do Bash que o Claude Code grava no subagente quando o shell vai ao segundo plano: o id vem no
    `toolUseResult.backgroundTaskId` (campo de metadado, nunca texto de saída)."""
    linha = {"type": "user", "isSidechain": True,
             "toolUseResult": {"stdout": "", "stderr": "", "interrupted": False, "isImage": False, "noOutputExpected": False,
                               "backgroundTaskId": id_},
             "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_01abc",
                                                      "content": f"Command running in background with ID: {id_}"}]}}
    linha.update(mudar)
    return linha


def bloco(id_=SHELL, status="completed"):
    """Um bloco `<task-notification>` como o Claude Code o escreve no fim do shell (o `<summary>` vem com `<` escapado)."""
    return (f"<task-notification>\n<task-id>{id_}</task-id>\n<tool-use-id>toolu_01abc</tool-use-id>\n"
            f"<output-file>/tmp/x/tasks/{id_}.output</output-file>\n<status>{status}</status>\n"
            f"<summary>Background command \"a &amp;&amp; b\" {status} (exit code 0)</summary>\n</task-notification>")


def terminado(id_=SHELL, status="completed", **mudar):
    """P1b, forma 1: a linha `user` de sidechain com `origin.kind == task-notification` e o bloco no `message.content`."""
    linha = {"type": "user", "isSidechain": True, "isMeta": True, "origin": {"kind": "task-notification", "producer": "session-task"},
             "message": {"role": "user", "content": "[SYSTEM NOTIFICATION - NOT USER INPUT]\n\n" + bloco(id_, status)}}
    linha.update(mudar)
    return linha


def terminado_anexo(id_=SHELL, status="completed", **mudar):
    """P1b, forma 2: a linha `attachment` de sidechain, `queued_command` com `commandMode == task-notification`."""
    anexo = {"type": "queued_command", "prompt": bloco(id_, status), "commandMode": "task-notification",
             "origin": {"kind": "task-notification", "producer": "session-task"}}
    anexo.update(mudar)
    return {"type": "attachment", "isSidechain": True, "attachment": anexo}


def fala(texto="ok", tipo="assistant"):
    return {"type": tipo, "isSidechain": True, "message": {"role": tipo, "content": [{"type": "text", "text": texto}]}}


RECUSADA = (f"PreToolUse:SubagentHandback hook error: [command hook 4]: R-TETO: segundo plano vivo ({SHELL}). Não encerre o turno "
            "sem entregar.\n\nThis hook comes from the plugin forge")
ACEITA = '{"success":true,"message":"Report delivered to your caller."}'


def entrega(uid, papel="assistant", nome="SubagentHandback"):
    """P1c: a chamada do `SubagentHandback` como o Claude Code a grava (bloco `tool_use` na linha `assistant` de sidechain)."""
    return {"type": papel, "isSidechain": True,
            "message": {"role": papel, "content": [{"type": "tool_use", "id": uid, "name": nome, "input": {"message": "pronto"}}]}}


def resultado(uid, erro=True, papel="user", tipo="tool_result", texto=RECUSADA, **mudar):
    """P1c: o resultado da chamada (bloco `tool_result` na linha `user` de sidechain); `erro=None` é a entrega aceita, sem
    `is_error`, como o Claude Code a grava."""
    bloco_ = {"type": tipo, "tool_use_id": uid, "content": texto}
    if erro is not None:
        bloco_["is_error"] = erro
    linha = {"type": papel, "isSidechain": True, "message": {"role": papel, "content": [bloco_]}}
    linha.update(mudar)
    return linha


def recusas(n, inicio=0, de=None, res=None):
    """`n` entregas recusadas seguidas (chamada e resultado com `is_error`); `de` e `res` mudam a chamada e o resultado."""
    return [linha for i in range(inicio, inicio + n)
            for linha in (entrega(f"toolu_entrega{i}", **(de or {})), resultado(f"toolu_entrega{i}", **(res or {})))]


class Base(unittest.TestCase):
    def setUp(self):
        self.assertTrue(MODULO.is_file(), f"{MODULO.relative_to(RAIZ)} não existe: o P1a ainda não foi escrito")
        self.tmp = Path(os.path.realpath(tempfile.mkdtemp()))  # realpath: o hook recusa link no caminho, o /tmp não pode ser um
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home, self.proj = self.tmp / "home", self.tmp / "proj"
        (self.proj / ".git").mkdir(parents=True)
        (self.proj / ".forge").mkdir()
        (self.proj / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        self.base = self.home / ".claude" / "projects"
        self.pasta = self.base / "-proj"
        self.subagents = self.pasta / SESSAO / "subagents"
        self.subagents.mkdir(parents=True)
        self.sessao = self.pasta / f"{SESSAO}.jsonl"
        self.sessao.write_text("{}\n", encoding="utf-8")

    def transcript(self, linhas, id_=AGENTE, pasta=None):
        """O `agent-<id>.jsonl` com as linhas (objetos JSON, ou bytes/str já prontos), um por linha."""
        arq = (pasta or self.subagents) / f"agent-{id_}.jsonl"
        arq.write_bytes(b"".join((l if isinstance(l, bytes) else (l if isinstance(l, str) else json.dumps(l)).encode()) + b"\n"
                                 for l in linhas))
        return arq

    def rodar(self, caminho, agent_id=AGENTE, session_id=SESSAO, preludio=None, config=None, **entrada):
        evento = {"hook_event_name": "PreToolUse", "tool_name": "SubagentHandback", "tool_input": {"message": "pronto"},
                  "agent_id": agent_id, "session_id": session_id, "transcript_path": str(caminho), "cwd": str(self.proj)}
        evento.update(entrada)
        evento = {k: v for k, v in evento.items() if v is not None}
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.home), "LANG": "C.UTF-8"}
        if config is not None:
            env["CLAUDE_CONFIG_DIR"] = str(config)
        cmd = [sys.executable, *RODAR, str(MODULO)] if preludio is None else \
            [sys.executable, *RODAR, "-c", preludio + LANCADOR, str(MODULO.parent), str(MODULO)]
        return subprocess.run(cmd, input=json.dumps(evento), capture_output=True, text=True, env=env, timeout=60, cwd=self.tmp)

    def log(self):
        arq = self.proj / ".forge" / "run" / "erros.log"
        return arq.read_text(encoding="utf-8") if arq.exists() else ""

    def motivos(self):
        return re.findall(r"segundo_plano: duvida ([a-z-]+)", self.log())

    def recusa(self, r):
        self.assertEqual((r.returncode, "R-TETO" in r.stderr, "segundo plano vivo" in r.stderr), (2, True, True),
                         f"esperava a recusa do hook (saída 2, R-TETO), veio rc={r.returncode} stderr={r.stderr[-300:]!r}")
        self.assertEqual(self.motivos(), [], "a recusa não é dúvida")

    def duvida(self, r, motivo, ctx=""):
        self.assertEqual(r.returncode, 0, f"{ctx}: dúvida libera (saída 0); stderr={r.stderr[-300:]!r}")
        self.assertEqual(self.motivos(), [motivo], f"{ctx}: o erros.log deveria ter `segundo_plano: duvida {motivo}`: {self.log()!r}")
        self.assertLessEqual(set(self.motivos()), MOTIVOS)

    def limpar_log(self):
        shutil.rmtree(self.proj / ".forge" / "run", ignore_errors=True)


class Recusa(Base):
    """O shell lançado e sem terminado recusa a entrega (CA do P1a: a recusa é o centro do hook)."""

    def test_movido_aos_180s_vivo(self):
        r = self.rodar(self.transcript([fala("rodando", "user"), lancado(), fala("espero")]))
        self.recusa(r)

    def test_id_no_comeco_de_arquivo_grande(self):
        """A5: a leitura é do começo; ler só a cauda perde o id da 1ª linha. 3 MiB, id na linha 1, sem notificação."""
        enchimento = json.dumps(fala("x" * 10000))
        arq = self.transcript([lancado()] + [enchimento] * 330)
        self.assertGreater(arq.stat().st_size, 3 * 1024 * 1024)
        self.recusa(self.rodar(arq))

    def test_linha_aninhada_pulada(self):
        """A16: a linha com 200.000 níveis (RecursionError no JSON) é pulada, e o shell lançado depois dela ainda recusa
        (a dúvida `interno` liberaria: sairia 0). Na desenho 79 o teste se chama `Passa.test_linha_aninhada_pulada`; no P1a,
        sem o "terminado", o resultado normal da decisão é a recusa."""
        fundo = "[" * 200000 + "]" * 200000
        self.recusa(self.rodar(self.transcript([fala("a", "user"), fundo, lancado()])))

    def test_linha_fora_da_forma_pulada(self):
        """Linha que não é JSON, não é objeto ou é texto solto não derruba a leitura: o shell depois dela recusa."""
        self.recusa(self.rodar(self.transcript(["isto não é json", "[1, 2]", '"texto"', "42", b"\xff\xfe", lancado()])))

    def test_dois_shells(self):
        self.recusa(self.rodar(self.transcript([lancado("bq1w2e3r4"), lancado("bz9y8x7w6")])))


class Passa(Base):
    """D2: a entrega normal sai 0 e calada; só o campo do Claude Code conta como "lançado" (A1 do desenho 78, no P1a)."""

    def test_entrega_normal_sem_log(self):
        r = self.rodar(self.transcript([fala("oi", "user"), fala("pronto"), fala("ok")]))
        self.assertEqual((r.returncode, r.stderr, self.log()), (0, "", ""))

    def test_fora_de_projeto_calado(self):
        """Passo 1 do desenho 78: fora de projeto do Forge (nem clone do Forge), o hook sai 0 calado, mesmo com shell vivo."""
        alheio = self.tmp / "alheio"
        alheio.mkdir()
        r = self.rodar(self.transcript([lancado()]), cwd=str(alheio))
        self.assertEqual((r.returncode, r.stderr, self.log()), (0, "", ""))

    def test_so_o_campo_do_claude_code_conta(self):
        """O `backgroundTaskId` fora da linha `user` de sidechain com `toolUseResult` objeto de id str não é lançado."""
        copia = lancado()
        casos = {
            "assistant": lancado(type="assistant"),
            "fora de sidechain": lancado(isSidechain=False),
            "sem isSidechain": {k: v for k, v in copia.items() if k != "isSidechain"},
            "toolUseResult texto": lancado(toolUseResult=f"backgroundTaskId {SHELL}"),
            "toolUseResult lista": lancado(toolUseResult=[{"backgroundTaskId": SHELL}]),
            "id que não é texto": lancado(SHELL, toolUseResult={"backgroundTaskId": 123456789}),
            "id no texto do resultado": fala(f'{{"backgroundTaskId": "{SHELL}"}}', "user"),
            "attachment": {"type": "attachment", "isSidechain": True, "attachment": {"backgroundTaskId": SHELL}},
        }
        for nome, linha in casos.items():
            with self.subTest(nome):
                self.limpar_log()
                r = self.rodar(self.transcript([linha]))
                self.assertEqual((r.returncode, r.stderr, self.log()), (0, "", ""), nome)


class Terminado(Base):
    """P1b (E1.2491): o shell cuja notificação de término já está no transcript não conta. Ataques: a notificação só vale
    nos dois campos do Claude Code (nunca texto de saída nem fala do agente), só com status de fim e só para o próprio id."""

    def test_lancado_e_terminado_rc0_passa(self):
        """A sonda da E1.2487: shell lançado e depois a notificação de término com rc=0 dava ['b1a2b3c4d']; agora libera calado."""
        for nome, fim in {"user": terminado("b1a2b3c4d"), "attachment": terminado_anexo("b1a2b3c4d")}.items():
            with self.subTest(nome):
                self.limpar_log()
                r = self.rodar(self.transcript([lancado("b1a2b3c4d"), fala("espero"), fim]))
                self.assertEqual((r.returncode, r.stderr, self.log()), (0, "", ""), nome)

    def test_cada_status_de_fim(self):
        for status in ("completed", "failed", "killed", "stopped"):
            with self.subTest(status):
                r = self.rodar(self.transcript([lancado(), terminado(status=status)]))
                self.assertEqual((r.returncode, r.stderr), (0, ""), status)

    def test_status_que_nao_e_fim_recusa(self):
        self.recusa(self.rodar(self.transcript([lancado(), terminado(status="running")])))

    def test_so_o_proprio_id(self):
        """Dois lançados, um terminado: recusa citando só o vivo; notificação de outro id não libera."""
        r = self.rodar(self.transcript([lancado("bq1w2e3r4"), lancado("bz9y8x7w6"), terminado("bq1w2e3r4")]))
        self.recusa(r)
        self.assertIn("(bz9y8x7w6)", r.stderr)
        self.recusa(self.rodar(self.transcript([lancado(), terminado("bz9y8x7w6")])))

    def test_notificacao_juntada(self):
        """O Claude Code junta notificações numa linha só: cada bloco vale."""
        dois = terminado(message={"role": "user", "content": bloco("bq1w2e3r4") + "\n\n" + bloco("bz9y8x7w6")})
        r = self.rodar(self.transcript([lancado("bq1w2e3r4"), lancado("bz9y8x7w6"), dois]))
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_so_o_campo_do_claude_code_termina(self):
        """O bloco fora dos dois campos (texto de saída, fala, outra origem, fora de sidechain) não termina o shell."""
        casos = {
            "texto de saída do Bash": lancado("bz9y8x7w6", message={"role": "user", "content": [{"type": "tool_result",
                                                                                                  "content": bloco()}]}),
            "fala do agente": fala(bloco()),
            "user sem origin": terminado(origin=None),
            "origin de outro tipo": terminado(origin={"kind": "coordinator"}),
            "origin texto": terminado(origin="task-notification"),
            "user fora de sidechain": terminado(isSidechain=False),
            "assistant com origin": terminado(type="assistant"),
            "conteúdo lista": terminado(message={"role": "user", "content": [{"type": "text", "text": bloco()}]}),
            "message texto": terminado(message=bloco()),
            "attachment em linha de outro tipo": dict(terminado_anexo(), type="system"),
            "attachment texto": {"type": "attachment", "isSidechain": True, "attachment": bloco()},
            "attachment de outro modo": terminado_anexo(commandMode="prompt"),
            "attachment fora de sidechain": dict(terminado_anexo(), isSidechain=False),
            "attachment com prompt lista": terminado_anexo(prompt=[bloco()]),
            "bloco sem quebra de linha": terminado(message={"role": "user", "content": bloco().replace("\n", " ")}),
        }
        for nome, linha in casos.items():
            with self.subTest(nome):
                self.limpar_log()
                self.recusa(self.rodar(self.transcript([lancado(), linha])))


class Valvula(Base):
    """P1c (A3, A4, A13, A14 dos desenhos 78 e 79): com o shell vivo, a entrega recusada VALVULA (3) vezes na rodada passa na
    seguinte chamada e grava `segundo_plano: valvula <n> <ids>` no erros.log. Conta só o erro do resultado de uma chamada
    `SubagentHandback` do próprio agente (campos do Claude Code, nunca texto); a entrega aceita zera a rodada. O envoltório
    do erro não importa: o shell sem notificação de término, ou de pid que o agente não tem, não prende o agente para sempre."""

    def valvula(self, r, n=3):
        self.assertEqual(r.returncode, 0, f"a válvula libera (saída 0); stderr={r.stderr[-300:]!r}")
        self.assertRegex(self.log(), rf"segundo_plano: valvula {n} {SHELL}\b")
        self.assertEqual(self.motivos(), [], "a válvula não é dúvida")

    def test_tres_recusas_passam_e_marcam(self):
        self.valvula(self.rodar(self.transcript([lancado()] + recusas(3))))

    def test_duas_recusas_ainda_recusam(self):
        """Duas recusas não abrem; linha sem bloco (`message` texto, `content` texto ou ausente, item da lista que não é objeto)
        ou chamada de id que não é texto não derruba a leitura (a exceção viraria dúvida `interno`, que libera)."""
        estranhas = [{"type": "user", "isSidechain": True, "message": "texto"},
                     {"type": "assistant", "isSidechain": True, "message": {"content": "SubagentHandback"}},
                     {"type": "assistant", "isSidechain": True, "message": {}},
                     {"type": "user", "isSidechain": True, "message": {"content": ["texto solto"]}},
                     entrega(["toolu_lista"])]
        self.recusa(self.rodar(self.transcript([lancado()] + estranhas + recusas(2))))

    def test_envoltorio_qualquer(self):
        """A13: o texto do erro não decide; outro envoltório (ou outro hook que recusou) conta igual."""
        self.valvula(self.rodar(self.transcript([lancado()] + recusas(3, res={"texto": "Error: outro formato"}))))

    def test_rodada_zera_na_entrega_aceita(self):
        """A14: a entrega aceita (resultado sem `is_error`, ou falso) zera a rodada; as recusas antes dela não contam."""
        for erro in (None, False):
            with self.subTest(is_error=erro):
                self.limpar_log()
                aceita = [entrega("toolu_aceita"), resultado("toolu_aceita", erro=erro, texto=ACEITA)]
                self.recusa(self.rodar(self.transcript([lancado()] + recusas(3) + aceita + recusas(2, inicio=3))))

    def test_so_o_erro_da_entrega_conta(self):
        """A3: lista positiva sobre campos. Erro de outra ferramenta, chamada fora da linha `assistant`, resultado fora da
        linha `user` ou de outro tipo de bloco, `is_error` que não é `true`, fora de sidechain: nada disso conta."""
        casos = {
            "erro do Bash": {"de": {"nome": "Bash"}},
            "chamada na linha user": {"de": {"papel": "user"}},
            "resultado na linha assistant": {"res": {"papel": "assistant"}},
            "bloco que não é tool_result": {"res": {"tipo": "text"}},
            "is_error texto": {"res": {"erro": "true"}},
            "resultado fora de sidechain": {"res": {"isSidechain": False}},
        }
        for nome, mudar in casos.items():
            with self.subTest(nome):
                self.limpar_log()
                self.recusa(self.rodar(self.transcript([lancado()] + recusas(3, **mudar))))

    def test_sem_shell_vivo_nao_marca(self):
        """A válvula só age sobre o shell vivo: com o shell terminado, a entrega passa calada, sem a marca."""
        r = self.rodar(self.transcript([lancado(), terminado()] + recusas(3)))
        self.assertEqual((r.returncode, r.stderr, self.log()), (0, "", ""))


class Caminho(Base):
    """A6: o `transcript_path` vale em duas formas (a da sessão e a do próprio agente); o resto é dúvida `caminho`.
    Todo caso de dúvida deixa um shell lançado no arquivo certo: se a guarda cair, o hook recusa em vez de liberar."""

    def test_forma_sessao(self):
        self.transcript([lancado()])
        self.recusa(self.rodar(self.sessao))

    def test_forma_agente(self):
        self.recusa(self.rodar(self.transcript([lancado()])))

    def test_agente_de_outro_id(self):
        """O `transcript_path` é o `agent-<outro>.jsonl` (de outro agente): nunca se lê o arquivo alheio."""
        alheio = self.transcript([lancado()], id_=OUTRO)
        self.duvida(self.rodar(alheio, agent_id=AGENTE), "caminho")

    def test_forma_agente_fora_do_lugar(self):
        """Forma (ii) exige `.../<projeto>/<sessão>/subagents/agent-<id>.jsonl` sob `~/.claude/projects`."""
        fora = self.tmp / "fora"
        sessao_errada = self.pasta / "11111111-2222-4333-8444-555555555555" / "subagents"
        sem_subagents = self.pasta / SESSAO / "outra"
        profundo = self.pasta / "x" / SESSAO / "subagents"
        for nome, pasta in {"fora de ~/.claude/projects": fora, "sessão diferente da do evento": sessao_errada,
                            "pasta que não é subagents": sem_subagents, "um nível a mais": profundo}.items():
            with self.subTest(nome):
                self.limpar_log()
                pasta.mkdir(parents=True, exist_ok=True)
                self.duvida(self.rodar(self.transcript([lancado()], pasta=pasta)), "caminho", nome)

    def test_forma_sessao_fora_do_lugar(self):
        """Forma (i) exige `~/.claude/projects/<projeto>/<session_id>.jsonl`: outro nome ou outro lugar é dúvida."""
        self.transcript([lancado()])
        fora = self.tmp / "fora"
        fora.mkdir()
        (fora / f"{SESSAO}.jsonl").write_text("{}\n", encoding="utf-8")
        (self.pasta / "outra.jsonl").write_text("{}\n", encoding="utf-8")
        for nome, caminho in {"outro nome": self.pasta / "outra.jsonl", "fora de ~/.claude/projects": fora / f"{SESSAO}.jsonl"}.items():
            with self.subTest(nome):
                self.limpar_log()
                self.duvida(self.rodar(caminho), "caminho", nome)

    def test_link(self):
        """Link no caminho do alvo (a pasta `subagents` ou o próprio arquivo) é dúvida `caminho`; o shell lançado fica lá."""
        real = self.transcript([lancado()], pasta=self.subagents)
        desvio = self.tmp / "desvio"
        desvio.mkdir()
        shutil.move(str(real), str(desvio / real.name))
        shutil.rmtree(self.subagents)
        os.symlink(desvio, self.subagents)  # a pasta subagents é link
        with self.subTest("pasta subagents é link"):
            self.duvida(self.rodar(self.sessao), "caminho", "pasta")
        self.limpar_log()
        os.unlink(self.subagents)
        self.subagents.mkdir()
        os.symlink(desvio / real.name, self.subagents / real.name)  # o arquivo é link
        with self.subTest("arquivo é link"):
            self.duvida(self.rodar(self.sessao), "caminho", "arquivo")
        self.limpar_log()
        with self.subTest("transcript_path é link"):
            self.duvida(self.rodar(self.subagents / real.name), "caminho", "transcript_path")

    def test_agent_id_fora_da_forma(self):
        """`fullmatch` de `a[0-9a-f]{16}`: 17 dígitos, maiúscula, quebra de linha final e `../x` são dúvida `caminho`."""
        for id_ in (AGENTE + "0", AGENTE.upper().replace("A", "a", 1), AGENTE + "\n", "../x", "a0123456789abcde"):
            with self.subTest(id_=id_):
                self.limpar_log()
                arq = self.subagents / (f"agent-{id_}.jsonl" if "/" not in id_ else "agent-x.jsonl")
                self.transcript([lancado()], id_=arq.name[6:-6], pasta=self.subagents)
                self.duvida(self.rodar(arq, agent_id=id_), "caminho", repr(id_))

    def test_session_id_fora_da_forma(self):
        self.transcript([lancado()])
        for sessao in (SESSAO.upper(), SESSAO + "0", "sessao", SESSAO + "\n"):
            with self.subTest(sessao=sessao):
                self.limpar_log()
                self.duvida(self.rodar(self.sessao, session_id=sessao), "caminho", repr(sessao))

    def test_so_arquivo_regular(self):
        """Pipe (FIFO) no lugar do transcript: não é arquivo regular, não se espera nele; vira dúvida, nunca recusa nem trava."""
        arq = self.subagents / f"agent-{AGENTE}.jsonl"
        os.mkfifo(arq)
        r = self.rodar(arq)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(self.motivos()), 1, self.log())
        self.assertIn(self.motivos()[0], {"caminho", "leitura"})


class PastaDeConfig(Base):
    """SEGUNDO-PLANO-CONFIG-DIR (E1.3638): com `CLAUDE_CONFIG_DIR` absoluta e sem link, o transcript também vale sob
    `<ela>/projects`, com as mesmas exigências do A6; vazia, relativa ou com link, só vale `~/.claude/projects`, como sem ela.
    Os casos de dúvida deixam um shell lançado no arquivo apontado: se a guarda cair, o hook recusa em vez de liberar."""

    def setUp(self):
        super().setUp()
        self.config = self.tmp / "config"
        self.sub_config = self.config / "projects" / "-proj" / SESSAO / "subagents"
        self.sub_config.mkdir(parents=True)

    def test_absoluta_decide_nas_duas_formas(self):
        agente = self.transcript([lancado()], pasta=self.sub_config)
        sessao = self.config / "projects" / "-proj" / f"{SESSAO}.jsonl"
        for nome, caminho, config in (("agente", agente, self.config), ("sessão", sessao, self.config),
                                      ("barra no fim", agente, f"{self.config}/")):
            with self.subTest(nome):
                self.limpar_log()
                self.recusa(self.rodar(caminho, config=config))

    def test_absoluta_entrega_normal_calada(self):
        r = self.rodar(self.transcript([fala("pronto")], pasta=self.sub_config), config=self.config)
        self.assertEqual((r.returncode, r.stderr, self.log()), (0, "", ""))

    def test_sem_a_variavel_a_outra_pasta_nao_vale(self):
        self.duvida(self.rodar(self.transcript([lancado()], pasta=self.sub_config)), "caminho")

    def test_vazia_ou_relativa_nao_vale(self):
        """O hook roda em `self.tmp`: a vazia daria `<tmp>/projects`, e a relativa, `<tmp>/config/projects`."""
        solta = self.tmp / "projects" / "-proj" / SESSAO / "subagents"
        solta.mkdir(parents=True)
        for config, pasta in (("", solta), (".", solta), ("config", self.sub_config), ("./config", self.sub_config)):
            with self.subTest(config=config):
                self.limpar_log()
                self.duvida(self.rodar(self.transcript([lancado()], pasta=pasta), config=config), "caminho", repr(config))

    def test_nao_absoluta_decide_com_o_diretorio_atual_apagado(self):
        """Ausente, vazia ou relativa, a variável não é resolvida contra o diretório atual: a pasta de sempre segue decidindo."""
        apagado = "import os\nos.mkdir('apagado')\nos.chdir('apagado')\nos.rmdir('../apagado')\n"
        arq = self.transcript([lancado()])
        for config in (None, "", ".", "config", "./config"):
            with self.subTest(config=config):
                self.limpar_log()
                self.recusa(self.rodar(arq, config=config, preludio=apagado))

    def test_com_link_nao_vale(self):
        """Link na própria pasta, num pai dela ou no `projects` dentro dela, e o `..` no caminho."""
        arq = self.transcript([lancado()], pasta=self.sub_config)
        (self.tmp / "link").symlink_to(self.config)
        (self.tmp / "pai").symlink_to(self.tmp)
        (self.tmp / "forjada").mkdir()
        (self.tmp / "forjada" / "projects").symlink_to(self.config / "projects")
        for config in ("link", "pai/config", "forjada", "forjada/../config"):
            with self.subTest(config=config):
                self.limpar_log()
                self.duvida(self.rodar(arq, config=self.tmp / config if ".." not in config else f"{self.tmp}/{config}"), "caminho", config)

    def test_forjada_nao_troca_o_transcript_do_evento(self):
        """O arquivo lido sai do evento, nunca da variável: a pasta forjada não libera o shell vivo nem inventa um."""
        for nome, real, forjado in (("libera", [lancado()], [fala("pronto")]), ("inventa", [fala("pronto")], [lancado()])):
            with self.subTest(nome):
                self.limpar_log()
                self.transcript(forjado, pasta=self.sub_config)
                r = self.rodar(self.transcript(real), config=self.config)
                if nome == "libera":
                    self.recusa(r)
                else:
                    self.assertEqual((r.returncode, r.stderr, self.log()), (0, "", ""))

    def test_forjada_nao_le_transcript_alheio(self):
        """Sob a pasta da variável valem as exigências do A6: outro agente, outra sessão, outro nível e link são `caminho`."""
        outra_sessao = self.config / "projects" / "-proj" / "11111111-2222-4333-8444-555555555555" / "subagents"
        profundo = self.config / "projects" / "x" / "-proj" / SESSAO / "subagents"
        sem_projects = self.config / "-proj" / SESSAO / "subagents"
        for pasta in (outra_sessao, profundo, sem_projects):
            pasta.mkdir(parents=True)
        casos = {"outro agente": self.transcript([lancado()], id_=OUTRO, pasta=self.sub_config),
                 "outra sessão": self.transcript([lancado()], pasta=outra_sessao),
                 "um nível a mais": self.transcript([lancado()], pasta=profundo),
                 "fora do projects": self.transcript([lancado()], pasta=sem_projects)}
        alheio = self.sub_config / f"agent-{AGENTE}.jsonl"
        alheio.symlink_to(casos["outro agente"])
        casos["link para o de outro agente"] = alheio
        for nome, caminho in casos.items():
            with self.subTest(nome):
                self.limpar_log()
                self.duvida(self.rodar(caminho, config=self.config), "caminho", nome)

    def test_variavel_valida_nao_desliga_a_pasta_de_sempre(self):
        self.recusa(self.rodar(self.transcript([lancado()]), config=self.tmp / "nao-existe"))


class Duvida(Base):
    """D2: toda dúvida libera (saída 0) e grava `segundo_plano: duvida <motivo>` no erros.log, com motivo do conjunto fechado."""

    def test_sem_agent_id(self):
        """O evento sem `agent_id` (chamada que não é de subagente) é dúvida `sem-agente`: libera, com a linha no log."""
        self.duvida(self.rodar(self.transcript([lancado()]), agent_id=None), "sem-agente")

    def test_leitura(self):
        """Forma da sessão sem o `agent-<id>.jsonl` do agente: o arquivo não abre, dúvida `leitura`, libera."""
        self.duvida(self.rodar(self.sessao), "leitura")

    def test_acima_do_teto(self):
        """A5: arquivo de 16 MiB + 1 byte (esparso: não custa disco): dúvida `tamanho`, sem ler. No teto exato, lê."""
        arq = self.subagents / f"agent-{AGENTE}.jsonl"
        with open(arq, "wb") as f:
            f.truncate(TETO + 1)
        self.duvida(self.rodar(arq), "tamanho")
        self.limpar_log()
        with open(arq, "wb") as f:
            f.truncate(TETO)
        r = self.rodar(arq)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("tamanho", self.motivos(), "no teto exato o arquivo ainda é lido")

    def test_prazo(self):
        """A5: o relógio monotônico corre 10 s a cada leitura: a leitura passa dos 2 s e vira dúvida `prazo`, sem recusa."""
        arq = self.transcript([fala(str(i)) for i in range(5)] + [lancado()])
        self.duvida(self.rodar(arq, preludio=RELOGIO_QUE_CORRE), "prazo")

    def test_forma(self):
        """O `backgroundTaskId` fora de `b[0-9a-z]{8}` (versão nova do Claude Code, ou texto estranho) é dúvida `forma`."""
        for id_ in ("BQ1W2E3R4", "bq1w2e3r", "bq1w2e3r45", "q1w2e3r4x", "../etc/pw", "bq1w2e3r\n", ""):
            with self.subTest(id_=id_):
                self.limpar_log()
                self.duvida(self.rodar(self.transcript([lancado(id_)])), "forma", repr(id_))

    def test_interno(self):
        """Exceção que o hook não previu (aqui, a abertura do arquivo explode): dúvida `interno <Tipo>`, libera."""
        arq = self.transcript([lancado()])
        r = self.rodar(arq, preludio=ABERTURA_QUE_EXPLODE)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(self.log(), r"segundo_plano: duvida interno RuntimeError")

    def test_dentro_do_conjunto(self):
        """Nenhuma dúvida grava motivo fora do conjunto fechado: o `grep` do dono conta por motivo."""
        self.duvida(self.rodar(self.transcript([lancado()], id_=OUTRO), agent_id=AGENTE), "caminho")
        for linha in self.log().splitlines():
            motivo = re.search(r"segundo_plano: duvida (\S+)", linha)
            self.assertIsNotNone(motivo, linha)
            self.assertIn(motivo.group(1), MOTIVOS)


if __name__ == "__main__":
    unittest.main()
