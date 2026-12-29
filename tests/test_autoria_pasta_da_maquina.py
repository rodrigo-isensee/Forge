"""PUBLICADOS-GRAVAVEIS, corte 0 (v052 E900.614): o hook `conformidade` protege a pasta de estado da
máquina (`~/.forge/maquina/`) como protege o estado dos hooks, para todo papel; a leitura e os docs seguem livres.

O hook roda de verdade num subprocesso, com casa, pasta da máquina e repositório fictícios: a pasta da máquina de quem
roda a suíte não é lida nem gravada."""
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hooks  # noqa: E402  (o módulo inteiro, para não recolher os testes dele aqui)

PAPEIS = ("forge:backend-developer", "forge:tech-lead", "forge:jarvis")
CAMPOS = {"Write": {"content": "x\n"}, "Edit": {"old_string": "a", "new_string": "b"},
          "MultiEdit": {"edits": [{"old_string": "a", "new_string": "b"}]}, "NotebookEdit": {"new_source": "x"}}
MOTIVO = "estado da máquina gravado só pelos hooks"


class PastaDaMaquina(unittest.TestCase):
    def setUp(self):
        tmp = Path(os.path.realpath(tempfile.mkdtemp(prefix="forge-pasta-da-maquina-")))
        self.addCleanup(shutil.rmtree, tmp, True)
        self.casa, self.repo = tmp / "casa", tmp / "repo"
        self.maquina = self.casa / ".forge" / "maquina"
        self.docs = self.casa / ".forge-contrib" / "docs"
        for pasta in (self.maquina / "autoria", self.docs, self.repo / ".claude-plugin"):
            pasta.mkdir(parents=True)
        (self.maquina / "registro.json").write_text("a\n", encoding="utf-8")
        (self.repo / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}\n', encoding="utf-8")
        test_hooks.git("init", "-q", "-b", "melhoria/x", cwd=self.repo)

    def hook(self, ferramenta, campos, papel="forge:tech-lead", forcar=None):
        entrada = {"tool_name": ferramenta, "tool_input": campos, "agent_type": papel, "cwd": str(self.repo),
                   "hook_event_name": "PreToolUse", "tool_use_id": "toolu_1", "session_id": "s1"}
        casa = {"HOME": str(self.casa), "FORGE_MAQUINA": str(self.maquina), "CLAUDE_PROJECT_DIR": str(self.repo)}
        return test_hooks.rodar("conformidade", entrada, self.repo, extra=casa, forcar=forcar)

    def gravar(self, alvo, ferramenta="Write", **opcoes):
        campo = "notebook_path" if ferramenta == "NotebookEdit" else "file_path"
        return self.hook(ferramenta, {campo: str(alvo), **CAMPOS[ferramenta]}, **opcoes)

    def test_a_escrita_na_pasta_e_recusada_para_todo_papel(self):
        atalho = self.repo / "atalho"
        atalho.symlink_to(self.maquina)
        casos = [(ferramenta, self.maquina / "registro.json") for ferramenta in CAMPOS]
        casos += [("Write", self.maquina / "autoria" / "novo.jsonl"), ("Write", atalho / "registro.json")]
        for papel in PAPEIS:
            for ferramenta, alvo in casos:
                with self.subTest(papel=papel, ferramenta=ferramenta, alvo=alvo.name, pasta=alvo.parent.name):
                    r = self.gravar(alvo, ferramenta, papel=papel)
                    self.assertEqual(r.returncode, 2, r.stderr)
                    self.assertIn(MOTIVO, r.stderr)

    def test_o_erro_interno_com_o_alvo_na_pasta_recusa(self):
        r = self.gravar(self.maquina / "registro.json", forcar={"onde": "Guarda.arquivo", "como": "erro"})
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("cita o estado dos hooks", r.stderr)

    def test_a_leitura_e_os_docs_seguem_livres(self):
        nota, registro = self.docs / "nota.md", self.maquina / "registro.json"
        casos = {"Read da pasta": self.hook("Read", {"file_path": str(registro)}),
                 "cat da pasta": self.hook("Bash", {"command": f"cat {registro}"}),
                 "Write nos docs": self.gravar(nota),
                 "Write nos docs, com erro interno": self.gravar(nota, forcar={"onde": "Guarda.arquivo", "como": "erro"})}
        for nome, r in casos.items():
            with self.subTest(nome):
                self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
