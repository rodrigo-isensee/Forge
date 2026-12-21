"""COPIA-APAGA-AO-ENVIAR, corte P5b (v049 E1.3218; M10 do A10 e M14 (2) do A14; T10 e T16 b e c): o hook `agentes`, no disparo
e na retomada por `SendMessage`, recusa quando a cópia "já criada" que o brief nomeia não existe, não é o topo de uma cópia do
repositório ou não está na `Branch:` do brief, e manda `forge-check brief gerar --volta`. O brief de parecer, o brief sem a frase
e o erro de leitura liberam.

O hook roda como no Claude Code (subprocesso com o ambiente limpo e `python3 -I`); as guardas de erro, no processo, com falso."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
if str(HOOKS) not in sys.path:
    sys.path.insert(0, str(HOOKS))
import agentes  # noqa: E402

LANCADOR = ("import runpy, sys; sys.path.insert(0, sys.argv[1]); import _comum; "
            "_comum.forge_check().GIT_TIMEOUT_S = 120; "
            "sys.argv = [sys.argv[2]]; runpy.run_path(sys.argv[0], run_name='__main__')")
A = "a0123456789abcdef"
BRIEF = "docs/briefs/p1-tech-lead-1.md"
BRANCH = "melhoria/p1"
GIT = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
       "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}


def git(pasta, *args):
    return subprocess.run(["git", "-C", str(pasta), *args], capture_output=True, text=True, check=True,
                          env=sem_git_herdado(**GIT), timeout=60).stdout.strip()


class Cenario(unittest.TestCase):
    """Projeto com a `develop`, a cópia (worktree) na `melhoria/p1` em `.forge/wt/`, o brief selado e o pedido."""

    def setUp(self):
        # caminho longo, como o do CI em partes: a mensagem traz o fim dele
        self.projeto = Path(tempfile.mkdtemp(prefix="forge-copia-some-" + "p" * 60 + "-")).resolve()
        self.addCleanup(shutil.rmtree, self.projeto, True)
        git(self.projeto, "init", "-q", "-b", "develop")
        git(self.projeto, "commit", "-q", "--allow-empty", "-m", "base")
        (self.projeto / ".forge").mkdir()
        (self.projeto / ".forge" / "versao").write_text("0.0.0\n", encoding="utf-8")
        proc = self.projeto / "proc"
        proc.mkdir()
        (proc / "loadavg").write_text("0.1 0.1 0.1\n", encoding="utf-8")
        (proc / "meminfo").write_text(f"MemTotal: {16 * 1024 * 1024} kB\nMemAvailable: {8 * 1024 * 1024} kB\n", encoding="utf-8")
        self.proc = proc
        self.copia = self.projeto / ".forge" / "wt" / "p1-tech-lead"
        git(self.projeto, "worktree", "add", "-q", "-b", BRANCH, str(self.copia))
        self.chamadas = 0

    def selar(self, etapa="codigo", frase="(já criada)", branch=BRANCH):
        """Grava o brief com a linha da cópia e o selo dele no histórico do pedido; devolve o sha256."""
        cabeca = f"Branch: {branch}   Base: develop\n" if branch else ""
        dados = (f"Agente destino: forge:tech-lead\nPedido: p1\n{cabeca}Etapa: {etapa}   Cobre: E1.1\n\n## Ler\n"
                 f"- cópia só sua {frase} (CLONE-NOME-UNICO): `{self.copia}`, já na branch {BRANCH} e limpa; trabalhe nela\n"
                 "\n## Objetivo\nFazer.\n").encode()
        (self.projeto / "docs" / "briefs").mkdir(parents=True, exist_ok=True)
        (self.projeto / "docs" / "pedidos").mkdir(parents=True, exist_ok=True)
        (self.projeto / BRIEF).write_bytes(dados)
        sha = hashlib.sha256(dados).hexdigest()
        (self.projeto / "docs" / "pedidos" / "p1.md").write_text(
            f"# p1\n\n## Histórico\n- 2026-01-01 10:00: brief selado {BRIEF} {sha}\n", encoding="utf-8")
        return sha

    def apagar_a_copia(self):
        git(self.projeto, "worktree", "remove", "--force", str(self.copia))

    def rodar(self, entrada):
        self.chamadas += 1
        entrada = {"session_id": "s", "cwd": str(self.projeto), "tool_use_id": f"toolu_{self.chamadas}", **entrada}
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_")) and k != "CLAUDE_PROJECT_DIR"}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, FORGE_PROC=str(self.proc), FORGE_NPROC="8",
                   HOME=str(self.projeto / "home"))
        return subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOKS), str(HOOKS / "agentes.py")],
                              input=json.dumps(entrada), cwd=self.projeto, env=env, capture_output=True, text=True, timeout=120)

    def disparar(self):
        return self.rodar({"hook_event_name": "PreToolUse", "tool_name": "Agent",
                           "tool_input": {"subagent_type": "forge:tech-lead", "description": f"d{self.chamadas}",
                                          "prompt": f"Execute {BRIEF}"}})

    def retomar(self, sha, autores=None):
        run = self.projeto / ".forge" / "run"
        run.mkdir(parents=True, exist_ok=True)
        if autores is None:
            autores = [{"id": A, "desde": time.time() - 60, "escrita": [BRANCH], "briefs": [{"caminho": BRIEF, "sha256": sha}]}]
        (run / "agentes.json").write_text(json.dumps({"agentes": [], "autores": autores}), encoding="utf-8")
        return self.rodar({"hook_event_name": "PreToolUse", "tool_name": "SendMessage",
                           "tool_input": {"to": A, "message": "continue"}})

    def recusado(self, r):
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-BRIEF", r.stderr)
        self.assertIn(str(self.copia)[-56:], r.stderr)  # o fim do caminho, em qualquer pasta temporária
        self.assertIn(f"saiu da branch {BRANCH}", r.stderr)
        self.assertIn("forge-check brief gerar --volta", r.stderr)

    def liberado(self, r):
        self.assertEqual(r.returncode, 0, r.stderr)


class Disparo(Cenario):
    """M10 (T10, T16c): o disparo do brief com a cópia "já criada"."""

    def test_copia_apagada_recusa_citando_a_copia(self):
        self.selar()
        self.apagar_a_copia()
        self.recusado(self.disparar())

    def test_pasta_recriada_fora_de_copia_recusa(self):
        """A10: o Write recria a pasta, e o git ali acha outro repositório, mesmo na branch do brief."""
        self.selar()
        self.apagar_a_copia()
        git(self.projeto, "switch", "-q", BRANCH)
        self.copia.mkdir(parents=True)
        self.recusado(self.disparar())

    def test_copia_presente_e_na_branch_libera(self):
        self.selar()
        self.liberado(self.disparar())

    def test_link_para_a_copia_recusa(self):
        """O link nunca é a cópia do papel: pode apontar para a de outro agente (A1 da segurança do PR 1272)."""
        real = self.copia.with_name("p1-real")
        git(self.projeto, "worktree", "move", str(self.copia), str(real))
        self.copia.symlink_to(real)
        self.selar()
        self.recusado(self.disparar())

    def test_sem_selo_segue_a_recusa_do_selo(self):
        self.selar()
        (self.projeto / "docs" / "pedidos" / "p1.md").write_text("# p1\n\n## Histórico\n", encoding="utf-8")
        self.apagar_a_copia()
        r = self.disparar()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-BRIEF", r.stderr)
        self.assertNotIn("--volta", r.stderr)

    def test_copia_em_outra_branch_recusa(self):
        self.selar()
        git(self.copia, "switch", "-q", "-c", "melhoria/outra")
        self.recusado(self.disparar())

    def test_copia_suja_na_branch_libera(self):
        """A conferência é de existência e de branch: o arquivo solto na cópia do autor não a recusa."""
        self.selar()
        (self.copia / "solto.txt").write_text("x\n", encoding="utf-8")
        self.liberado(self.disparar())

    def test_brief_de_parecer_com_a_copia_apagada_libera(self):
        self.selar(etapa="review")
        self.apagar_a_copia()
        self.liberado(self.disparar())

    def test_brief_sem_a_frase_da_copia_libera(self):
        self.selar(frase="(crie)")
        self.apagar_a_copia()
        self.liberado(self.disparar())

    def test_brief_sem_branch_libera(self):
        self.selar(branch=None)
        self.liberado(self.disparar())

    def test_brief_novo_sem_a_copia_libera(self):
        """No disparo, a cópia "(novo)" ainda não existe: o autor a cria."""
        self.selar(frase="(novo)")
        self.apagar_a_copia()
        self.liberado(self.disparar())


class Retomada(Cenario):
    """M14 (2) (T16b): a retomada por `SendMessage` do autor gravado em `autores`."""

    def test_copia_apagada_recusa_e_nao_reserva(self):
        sha = self.selar()
        self.apagar_a_copia()
        self.recusado(self.retomar(sha))
        estado = (self.projeto / ".forge" / "run" / "agentes.json").read_text(encoding="utf-8")
        self.assertNotIn("SendMessage", estado)

    def test_copia_presente_e_na_branch_libera_e_reserva(self):
        sha = self.selar()
        self.liberado(self.retomar(sha))
        self.assertIn("SendMessage", (self.projeto / ".forge" / "run" / "agentes.json").read_text(encoding="utf-8"))

    def test_copia_em_outra_branch_recusa(self):
        sha = self.selar()
        git(self.copia, "switch", "-q", "-c", "melhoria/outra")
        self.recusado(self.retomar(sha))

    def test_brief_trocado_depois_do_autor_nao_conta(self):
        """Vale o brief com o sha256 gravado no autor: o arquivo reescrito é outro brief."""
        sha = self.selar()
        self.apagar_a_copia()
        (self.projeto / BRIEF).write_bytes((self.projeto / BRIEF).read_bytes() + b"\n")
        self.liberado(self.retomar(sha))

    def test_so_o_brief_do_autor_retomado_conta(self):
        """A cópia sumida de outro autor não recusa a retomada deste."""
        sha = self.selar()
        self.apagar_a_copia()
        outro = [{"id": "afedcba9876543210", "desde": time.time() - 60, "escrita": ["melhoria/x"],
                  "briefs": [{"caminho": BRIEF, "sha256": sha}]}]
        self.liberado(self.retomar(sha, autores=outro))

    def test_brief_novo_com_a_copia_apagada_recusa(self):
        """S1 da segurança (PR 1647): o autor de brief "(novo)" criou a cópia; sumida, a retomada é recusada."""
        sha = self.selar(frase="(novo)")
        self.apagar_a_copia()
        self.recusado(self.retomar(sha))

    def test_brief_novo_com_a_copia_presente_libera(self):
        sha = self.selar(frase="(novo)")
        self.liberado(self.retomar(sha))

    def test_brief_recusado_pelo_leitor_nao_solta_os_demais(self):
        """A1 do review (PR 1647): o brief que o `ler_brief` recusa (mais de 256 KiB) fica de fora; o outro segue conferido."""
        sha = self.selar()
        self.apagar_a_copia()
        grande = "docs/briefs/p1-grande.md"
        (self.projeto / grande).write_bytes(b"x" * (agentes.LIMITE_DO_BRIEF + 1))
        autores = [{"id": A, "desde": time.time() - 60, "escrita": [BRANCH],
                    "briefs": [{"caminho": grande, "sha256": "b" * 64}, {"caminho": BRIEF, "sha256": sha}]}]
        self.recusado(self.retomar(sha, autores=autores))

    def test_autores_ilegivel_libera(self):
        self.selar()
        self.apagar_a_copia()
        self.liberado(self.retomar(None, autores={"x": 1}))
        self.liberado(self.retomar(None, autores=[{"id": A, "desde": time.time() - 60, "escrita": [BRANCH], "briefs": "x"}]))


class Falso:
    def __init__(self, raiz, entrada=None):
        self.raiz, self.entrada, self.erros = raiz, entrada or {}, []

    def cwd(self):
        return self.raiz

    def campo(self, nome):
        return self.entrada.get(nome)

    def registrar_erro(self, erro):
        self.erros.append(erro)


class ErroLibera(unittest.TestCase):
    """(g) Sem ler a pasta ou o brief, a conferência registra o erro e libera."""

    def test_erro_na_conferencia_libera_e_registra(self):
        hook = Falso(Path(tempfile.gettempdir()))
        with mock.patch.object(agentes, "copia_sumida", side_effect=OSError("ilegível")):
            self.assertIsNone(agentes.recusa_da_copia(hook, ["texto"]))
        self.assertEqual(len(hook.erros), 1)

    def test_erro_ao_ler_o_brief_do_autor_libera_a_retomada(self):
        hook = Falso(Path(tempfile.gettempdir()), {"tool_input": {"to": A}})
        with mock.patch.object(agentes, "textos_do_autor", side_effect=OSError("ilegível")):
            agentes.recusar_retomada_sem_copia(hook, [{"id": A}])  # sem SystemExit
        self.assertEqual(len(hook.erros), 1)

    def test_entrada_que_nao_e_objeto_libera_sem_erro(self):
        hook = Falso(Path(tempfile.gettempdir()), {"tool_input": "texto"})
        agentes.recusar_retomada_sem_copia(hook, [{"id": A}])  # sem SystemExit nem exceção
        self.assertEqual(hook.erros, [])


class AutorGuardaOBrief(unittest.TestCase):
    """M14 (2): o autor guarda os briefs do registro; a retomada, sem briefs próprios, herda os do autor anterior."""

    BRIEFS = [{"caminho": BRIEF, "sha256": "a" * 64}]

    def test_registro_com_brief_grava_no_autor(self):
        autores = agentes.guardar_autores([], [{"id": A, "escrita": [BRANCH], "briefs": self.BRIEFS}], 5.0)
        self.assertEqual(autores[0]["briefs"], self.BRIEFS)

    def test_registro_sem_brief_nao_grava_a_chave(self):
        autores = agentes.guardar_autores([], [{"id": A, "escrita": [BRANCH]}], 5.0)
        self.assertEqual(autores, [{"id": A, "desde": 5.0, "escrita": [BRANCH]}])

    def test_retomada_nao_herda_o_brief_de_outro_autor(self):
        outro = [{"id": "afedcba9876543210", "desde": 1.0, "escrita": ["melhoria/x"], "briefs": self.BRIEFS}]
        autores = agentes.guardar_autores(outro, [{"id": A, "tipo": "forge:tech-lead", "escrita": [BRANCH]}], 5.0)
        self.assertEqual(autores[-1], {"id": A, "desde": 5.0, "escrita": [BRANCH]})

    def test_retomada_herda_o_brief_do_autor(self):
        anterior = [{"id": A, "desde": 1.0, "escrita": [BRANCH], "briefs": self.BRIEFS}]
        autores = agentes.guardar_autores(anterior, [{"id": A, "tipo": "forge:tech-lead"}], 5.0)
        self.assertEqual(autores, [{"id": A, "desde": 5.0, "escrita": [BRANCH], "briefs": self.BRIEFS}])


if __name__ == "__main__":
    unittest.main()
