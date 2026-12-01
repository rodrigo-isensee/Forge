"""GIT-OBJETOS-VAZIOS-APOS-REINICIO: objeto vazio no `.git` (desligamento no meio de uma escrita) tem um caminho de reparo
que só passa com o ok do dono: o `forge doutor` no terminal dele, fora do Claude, depois de um "s" só para isso. O agente
continua barrado pelo hook `conformidade` (abuso), e o diagnóstico rápido do hook `doutor` avisa ao abrir a sessão.
Só repositórios temporários: nenhum teste lê ou apaga o `.git` real."""
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOK = RAIZ / "hooks" / "conformidade.py"
LANCADOR = ("import runpy, sys; sys.path.insert(0, sys.argv[1]); import _comum; _comum.forge_check().GIT_TIMEOUT_S = 120; "
            "_comum.PRAZO_DA_DECISAO_S = 120.0; sys.argv = [sys.argv[2]]; runpy.run_path(sys.argv[0], run_name='__main__')")
NOME = "ab" + "c" * 38


def carregar_doutor():
    carregador = importlib.machinery.SourceFileLoader("forge_doutor_ov", str(RAIZ / "bin" / "forge-doutor"))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_doutor_ov", carregador))
    carregador.exec_module(modulo)
    return modulo


class Repositorio(unittest.TestCase):
    def ambiente_limpo(self):
        """Sem GIT_*, FORGE_* nem a raiz da sessão que roda os testes; git sem config global nem de sistema."""
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_")) and k != "CLAUDE_PROJECT_DIR"}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, FORGE_MAQUINA=tempfile.mkdtemp(prefix="forge-maquina-"))
        self.addCleanup(shutil.rmtree, env["FORGE_MAQUINA"], ignore_errors=True)
        return sem_manutencao(env)

    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp(prefix="forge-objetos-vazios-"))
        self.addCleanup(shutil.rmtree, self.raiz, ignore_errors=True)
        subprocess.run(["git", "-C", str(self.raiz), "init", "-q", "-b", "develop"], env=self.ambiente_limpo(), check=True,
                       capture_output=True)
        (self.raiz / ".forge").mkdir()
        (self.raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        (self.raiz / ".forge" / "config.json").write_text("{}", encoding="utf-8")
        self.vazio = self.raiz / ".git" / "objects" / NOME[:2] / NOME[2:]
        self.vazio.parent.mkdir()
        self.vazio.write_bytes(b"")


class AgenteBarrado(Repositorio):
    """Abuso: sem o ok do dono, o agente segue barrado ao apagar objeto do `.git`, e a recusa diz o caminho do dono."""

    def conformidade(self, comando, papel="forge:tech-lead"):
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "agent_type": papel,
                   "hook_event_name": "PreToolUse", "tool_use_id": "toolu_9"}
        return subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOK.parent), str(HOOK)], input=json.dumps(entrada),
                              cwd=self.raiz, env=self.ambiente_limpo(), capture_output=True, text=True, timeout=120)

    def test_apagar_objeto_vazio_segue_barrado_e_aponta_o_doutor(self):
        for comando in ("find .git/objects -type f -empty -delete", f"rm .git/objects/{NOME[:2]}/{NOME[2:]}"):
            for papel in ("forge:tech-lead", "forge:jarvis"):
                with self.subTest(comando=comando, papel=papel):
                    r = self.conformidade(comando, papel)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertIn("forge doutor", r.stderr)
        self.assertTrue(self.vazio.exists())

    def test_outra_pasta_do_git_nao_aponta_o_doutor(self):
        r = self.conformidade("rm .git/HEAD")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertNotIn("forge doutor", r.stderr)


class Doutor(Repositorio):
    def setUp(self):
        super().setUp()
        self.d = carregar_doutor()
        self.cheio = self.raiz / ".git" / "objects" / NOME[:2] / ("d" * 38)
        self.cheio.write_bytes(b"x")
        self.alheio = self.raiz / ".git" / "objects" / NOME[:2] / "nao-e-objeto"
        self.alheio.write_bytes(b"")
        self.no_pack = self.raiz / ".git" / "objects" / "pack" / ("e" * 38)
        self.no_pack.write_bytes(b"")

    def problemas(self, dentro):
        with unittest.mock.patch.object(self.d, "dentro_do_claude", return_value=dentro):
            return self.d.conferir_objetos_vazios(self.raiz)

    def test_dentro_do_claude_so_avisa_sem_conserto(self):
        [p] = self.problemas(dentro=True)
        self.assertIsNone(p.conserto)
        self.assertIn("objetos vazios (1;", p.texto)
        self.assertIn("fora do Claude", p.texto)
        self.assertTrue(self.vazio.exists())

    def test_fora_do_claude_o_conserto_pede_o_s_proprio_e_apaga_so_o_objeto_vazio(self):
        [p] = self.problemas(dentro=False)
        self.assertTrue(p.sem_volta)
        self.assertIn("git fetch", p.aviso)
        self.assertTrue(self.vazio.exists())
        p.conserto[1]()
        self.assertFalse(self.vazio.exists())
        self.assertTrue(self.cheio.exists())
        self.assertTrue(self.alheio.exists())
        self.assertTrue(self.no_pack.exists())
        self.assertEqual(self.problemas(dentro=False), [])

    def rodar_no_terminal(self, resposta):
        """O `forge doutor` num terminal fora do Claude: `resposta` só para a pergunta dos objetos vazios, "n" nas outras."""
        perguntas = []

        def responder(pergunta):
            perguntas.append(pergunta)
            return resposta if "objetos vazios" in pergunta else "n"
        for rede in ("conferir_gh", "conferir_relogio", "conferir_cache", "conferir_protecao_github"):  # sem rede
            self.enterContext(unittest.mock.patch.object(self.d, rede, return_value=[]))
        with unittest.mock.patch.object(self.d, "dentro_do_claude", return_value=False), \
                unittest.mock.patch.object(sys, "argv", ["forge-doutor", str(self.raiz)]), \
                unittest.mock.patch.object(sys.stdin, "isatty", return_value=True), \
                unittest.mock.patch.object(sys.stdout, "isatty", return_value=True), \
                unittest.mock.patch("builtins.input", side_effect=responder), \
                unittest.mock.patch("builtins.print"):
            self.d.main()
        return perguntas

    def test_no_terminal_sem_o_s_do_dono_nada_se_apaga(self):
        for resposta in ("n", "", "sim, mas não"):
            with self.subTest(resposta=resposta):
                perguntas = self.rodar_no_terminal(resposta)
                self.assertTrue(any("objetos vazios" in p for p in perguntas), perguntas)
                self.assertTrue(self.vazio.exists())

    def test_no_terminal_com_o_s_do_dono_apaga(self):
        self.rodar_no_terminal("s")
        self.assertFalse(self.vazio.exists())

    def test_objeto_que_ganhou_conteudo_depois_da_lista_fica(self):
        [p] = self.problemas(dentro=False)
        self.vazio.write_bytes(b"y")
        p.conserto[1]()
        self.assertTrue(self.vazio.exists())

    def test_git_que_falha_nao_lista_nada(self):
        with unittest.mock.patch.object(self.d, "rodar", return_value=(128, str(self.raiz / ".git"))):
            self.assertEqual(self.d.objetos_vazios(self.raiz), [])

    def test_sem_objeto_vazio_silencio(self):
        self.vazio.unlink()
        self.assertEqual(self.problemas(dentro=False), [])

    def test_diagnostico_rapido_do_hook_avisa(self):
        with unittest.mock.patch.object(self.d, "dentro_do_claude", return_value=True):
            textos = [p.texto for p in self.d.diagnosticar(self.raiz, rapido=True)]
        self.assertTrue(any("objetos vazios" in t for t in textos), textos)


if __name__ == "__main__":
    unittest.main()
