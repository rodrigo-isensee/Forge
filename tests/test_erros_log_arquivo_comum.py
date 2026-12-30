"""v052 E900.934: o registro de erros dos hooks só escreve em arquivo comum, na pasta do projeto, e o
que ele não pode escrever nunca muda o código de saída do hook. Cada caso roda o `executar` de verdade em subprocesso, com
ambiente limpo e Python `-I`. Mutantes: tests/mutantes/v052-erros-log-sem-link.json."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_git_herdado  # noqa: E402

HOOKS = Path(__file__).resolve().parent.parent / "hooks"
LIMITE = 256 * 1024
HOOK_QUE_FALHA = """
import re, sys
sys.path.insert(0, sys.argv[1])
import _comum
_comum.PRAZO_DA_SESSAO_S = 50  # o prazo de produção (0,5 s) some com a linha na máquina carregada
def falha(hook):
    raise RuntimeError("falha de prova")
_comum.executar("prova", falha, critico=re.compile("acao-critica"))
"""


class ErrosLogArquivoComum(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory(prefix="forge-erros-log-")
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name).resolve()
        self.raiz, self.fora = self.base / "projeto", self.base / "fora"
        self.run_ = self.raiz / ".forge" / "run"
        self.log = self.run_ / "erros.log"
        self.fora.mkdir()
        self.raiz.mkdir()
        self.env = sem_git_herdado({"PATH": os.environ["PATH"], "HOME": str(self.base), "CLAUDE_PROJECT_DIR": str(self.raiz)})
        subprocess.run(["git", "init", "-q", str(self.raiz)], env=self.env, check=True)
        (self.raiz / ".forge").mkdir()
        (self.raiz / ".forge" / "versao").write_text("0.52.0\n", encoding="utf-8")

    def falhar(self, comando="ls", codigo=0, prazo=60):
        entrada = {"cwd": str(self.raiz), "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": comando}}
        r = subprocess.run([sys.executable, "-I", "-c", HOOK_QUE_FALHA, str(HOOKS)], input=json.dumps(entrada), env=self.env,
                           capture_output=True, text=True, timeout=prazo)
        self.assertEqual(r.returncode, codigo, r.stderr)

    def outro(self, texto="conteúdo de outro\n"):
        """Um arquivo que não é do registro, com o texto que tem de continuar igual."""
        self.run_.mkdir(exist_ok=True)
        arquivo = self.fora / "outro"
        arquivo.write_text(texto, encoding="utf-8")
        return arquivo

    # O que segue igual
    def test_pasta_nova(self):
        self.falhar()
        self.assertRegex(self.log.read_text(encoding="utf-8"), r"\A\S+ prova RuntimeError: falha de prova\n\Z")

    def test_arquivo_comum_ganha_a_linha_no_fim(self):
        self.run_.mkdir()
        self.log.write_text("linha antiga\n", encoding="utf-8")
        self.falhar()
        linhas = self.log.read_text(encoding="utf-8").splitlines()
        self.assertEqual((len(linhas), linhas[0]), (2, "linha antiga"))
        self.assertFalse((self.run_ / "erros.log.1").exists())

    def test_troca_pelo_tamanho(self):
        self.run_.mkdir()
        self.log.write_text("x" * (LIMITE + 1), encoding="utf-8")
        (self.run_ / "erros.log.1").write_text("mais antigo", encoding="utf-8")
        self.falhar()
        self.assertEqual((self.run_ / "erros.log.1").stat().st_size, LIMITE + 1)
        self.assertEqual(len(self.log.read_text(encoding="utf-8").splitlines()), 1)

    def test_no_limite_exato_nao_troca(self):
        self.run_.mkdir()
        self.log.write_text("x" * LIMITE, encoding="utf-8")
        self.falhar()
        self.assertGreater(self.log.stat().st_size, LIMITE)
        self.assertFalse((self.run_ / "erros.log.1").exists())

    # O que não é arquivo comum na pasta do projeto
    def test_registro_por_link(self):
        outro = self.outro()
        self.log.symlink_to(outro)
        self.falhar()
        self.assertEqual(outro.read_text(encoding="utf-8"), "conteúdo de outro\n")

    def test_registro_por_link_sem_alvo(self):
        self.run_.mkdir()
        self.log.symlink_to(self.fora / "novo")
        self.falhar()
        self.assertFalse((self.fora / "novo").exists())

    def test_registro_com_outro_nome(self):
        outro = self.outro()
        os.link(outro, self.log)
        self.falhar()
        self.assertEqual(outro.read_text(encoding="utf-8"), "conteúdo de outro\n")

    def test_registro_que_e_fifo(self):
        self.run_.mkdir()
        os.mkfifo(self.log)
        leitor = os.open(self.log, os.O_RDONLY | os.O_NONBLOCK)
        self.addCleanup(os.close, leitor)
        self.falhar()
        self.assertEqual(os.read(leitor, 100), b"")

    def test_registro_que_e_fifo_sem_leitor_nao_espera(self):
        self.run_.mkdir()
        os.mkfifo(self.log)
        self.falhar(prazo=20)  # menos que os 50 s do vigia de HOOK_QUE_FALHA

    def test_registro_antigo_por_link(self):
        outro = self.outro()
        self.log.write_text("x" * (LIMITE + 1), encoding="utf-8")
        (self.run_ / "erros.log.1").symlink_to(outro)
        self.falhar()
        self.assertEqual(outro.read_text(encoding="utf-8"), "conteúdo de outro\n")
        self.assertFalse((self.run_ / "erros.log.1").is_symlink())
        self.assertEqual(len(self.log.read_text(encoding="utf-8").splitlines()), 1)

    def test_pasta_run_por_link(self):
        self.run_.symlink_to(self.fora)
        self.falhar()
        self.assertFalse((self.fora / "erros.log").exists())

    def test_pasta_forge_por_link(self):
        (self.raiz / ".forge").rename(self.fora / "forge")
        (self.raiz / ".forge").symlink_to(self.fora / "forge")
        self.falhar()
        self.assertFalse((self.fora / "forge" / "run" / "erros.log").exists())

    def test_sem_registro_o_codigo_de_saida_e_o_mesmo(self):
        self.falhar("acao-critica", codigo=2)
        self.log.unlink()
        self.log.symlink_to(self.fora / "novo")
        self.falhar("acao-critica", codigo=2)
        self.falhar()


if __name__ == "__main__":
    unittest.main()
