"""GIT-LIDO-CONFIG-DA-COPIA (v049 E1.3657), fatia do `hooks/vigia.py`: a leitura do git do vigia não roda programa definido na
cópia vigiada, e o hook segue acusando a mudança nos caminhos que vigia.

O hook roda de ponta a ponta, como processo, num repositório de brinquedo no TMPDIR; o programa gravado na cópia só cria um
arquivo-marca, que não pode surgir."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_git_herdado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "hooks"))
import vigia  # noqa: E402

VIGIA = RAIZ / "hooks" / "vigia.py"
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")
PASTAS = [p + "x" for p in vigia.em_vigor() if p.endswith("/")]  # uma em cada pasta vigiada: pasta nova entra sozinha


class VigiaGitNeutro(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="vigia-git-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.rep, self.marca = self.tmp / "r", self.tmp / "marca"
        casa = self.tmp / "casa"
        casa.mkdir()
        base = {k: v for k, v in os.environ.items() if not k.startswith(("FORGE_", "CLAUDE_"))}
        self.env = sem_git_herdado(base, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, HOME=str(casa))
        self.programa = self.tmp / "programa"
        self.programa.write_text(f'#!/bin/sh\ntouch "{self.marca}"\nexec cat\n', encoding="utf-8")
        self.programa.chmod(0o755)
        self.repositorio(self.rep)
        self.gravar(self.rep / ".forge" / "versao", "0.0.0\n")
        self.gravar(self.rep / ".claude" / "comum.md", "a\n")
        self.commit(self.rep)

    @staticmethod
    def gravar(arquivo, texto):
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")

    def git(self, cwd, *args):
        """Git da montagem: não entra no aninhado, para a isca só valer no hook."""
        return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *QUEM, *args], cwd=cwd,
                              check=True, capture_output=True, text=True, env=self.env, stdin=subprocess.DEVNULL).stdout

    def repositorio(self, pasta):
        pasta.mkdir(parents=True)
        self.git(pasta, "init", "-q")

    def commit(self, pasta):
        self.git(pasta, "add", "-A")
        self.git(pasta, "commit", "-q", "-m", "c")

    def aninhado(self, rel):
        """Repositório em `rel` com `f` commitado, registrado no índice da cópia vigiada e commitado nela."""
        pasta = self.rep / rel
        self.repositorio(pasta)
        self.gravar(pasta / "f", "x\n")
        self.commit(pasta)
        self.git(self.rep, "add", rel)
        self.git(self.rep, "commit", "-q", "-m", "aninhado")
        return pasta

    def isca(self, pasta, *chave):
        """`f` do aninhado passa pelo programa da config dele e precisa ser relido (conteúdo novo, do mesmo tamanho)."""
        self.git(pasta, "config", *chave, str(self.programa))
        self.gravar(pasta / ".git" / "info" / "attributes", "f filter=y\n")
        self.gravar(pasta / "f", "y\n")
        os.utime(pasta / "f", (1, 1))

    def hook(self, evento):
        r = subprocess.run([sys.executable, "-I", "-c", "import runpy, sys; sys.path.insert(0, sys.argv[1]); "
                            "runpy.run_path(sys.argv[2], run_name='__main__')", str(VIGIA.parent), str(VIGIA)],
                           input=json.dumps({"hook_event_name": evento, "session_id": "s1", "cwd": str(self.rep)}),
                           capture_output=True, text=True, env={**self.env, "CLAUDE_PROJECT_DIR": str(self.rep)},
                           cwd=self.rep, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        erros = self.rep / ".forge" / "run" / "erros.log"
        self.assertFalse(erros.exists(), erros.exists() and erros.read_text(encoding="utf-8"))
        return r.stdout

    def achados(self):
        """[(tipo, detalhe)] que o hook gravou."""
        arquivo = self.rep / ".forge" / "run" / "violacoes.jsonl"
        linhas = arquivo.read_text(encoding="utf-8").splitlines() if arquivo.exists() else []
        return [(d["tipo"], d["detalhe"]) for d in map(json.loads, linhas)]

    def test_programa_do_aninhado_nao_roda(self):
        self.assertLessEqual({".claude/x", ".githooks/x", "docs/security/aceites/x"}, set(PASTAS))
        for i, rel in enumerate(PASTAS):
            for chave in ("filter.y.clean", "filter.y.process", "core.fsmonitor"):
                with self.subTest(pasta=rel, chave=chave):
                    self.marca.unlink(missing_ok=True)
                    pasta = self.aninhado(f"{rel}{i}-{chave.replace('.', '-')}")
                    self.isca(pasta, chave)
                    self.hook("SessionStart")
                    self.hook("Stop")
                    rodou = self.marca.exists()
                    shutil.rmtree(pasta)  # a isca de um caso não conta no seguinte
                    self.git(self.rep, "rm", "-q", "--cached", str(pasta.relative_to(self.rep)))
                    self.git(self.rep, "commit", "-q", "-m", "sem o aninhado")
                    self.assertFalse(rodou, "o programa da cópia rodou")

    def test_configuracao_do_projeto_nao_reabre_o_aninhado(self):
        pasta = self.aninhado(PASTAS[0])
        self.gravar(self.rep / ".gitmodules", f'[submodule "x"]\n\tpath = {PASTAS[0]}\n\turl = ./x\n\tignore = none\n')
        self.git(self.rep, "config", "submodule.x.ignore", "none")
        self.git(self.rep, "config", "diff.ignoreSubmodules", "none")
        self.isca(pasta, "filter.y.clean")
        self.hook("SubagentStop")
        self.assertFalse(self.marca.exists(), "o programa da cópia rodou")

    def test_isca_roda_no_status_que_entra_no_aninhado(self):
        """Controle: a montagem arma a isca de verdade; sem isto, a marca ausente nada provaria."""
        self.isca(self.aninhado(PASTAS[0]), "filter.y.clean")
        self.git(self.rep, "status", "--porcelain", "--ignore-submodules=none")
        self.assertTrue(self.marca.exists())

    def test_arquivo_do_aninhado_segue_acusado(self):
        pasta = self.aninhado(PASTAS[0])
        self.hook("SessionStart")
        self.gravar(pasta / "f", "mudou\n")
        self.gravar(pasta / "novo", "n\n")
        self.assertIn("Forge:", self.hook("Stop"))
        self.assertEqual(self.achados(), [("em-vigor", f"{PASTAS[0]}/f alterado"), ("em-vigor", f"{PASTAS[0]}/novo criado")])

    def test_link_do_aninhado_segue_acusado(self):
        """O link conta pelo destino, sem que o hook entre na pasta apontada: criado, trocado, apagado ou quebrado."""
        pasta = self.aninhado(PASTAS[0])
        self.gravar(pasta / "d" / "g", "g\n")
        self.gravar(pasta / "igual", "x\n")  # mesmo conteúdo de `f`
        self.gravar(pasta / "nome", "d")  # o conteúdo é o destino do link que o substitui
        for nome, destino in (("troca", "d"), ("some", "d"), ("arq", "f")):
            os.symlink(destino, pasta / nome)
        self.hook("SessionStart")
        self.hook("Stop")
        self.assertEqual(self.achados(), [], "link parado não é mudança")
        for nome, destino in (("troca", "."), ("arq", "igual"), ("nome", "d")):
            (pasta / nome).unlink()
            os.symlink(destino, pasta / nome)
        (pasta / "some").unlink()
        os.symlink("d", pasta / "novo")
        os.symlink("nada", pasta / "quebrado")
        self.hook("Stop")
        self.assertEqual(self.achados(), [("em-vigor", f"{PASTAS[0]}/{nome}") for nome in (
            "arq alterado", "nome alterado", "novo criado", "quebrado criado", "some apagado", "troca alterado")])

    def test_arquivo_acima_do_limite_fica_sem_aviso(self):
        """Perda declarada no fragmento: o `git` não entra no aninhado e os `hashes` pulam o arquivo grande."""
        pasta = self.aninhado(PASTAS[0])
        self.hook("SessionStart")
        self.gravar(pasta / "grande", "a" * (vigia.LIMITE_ARQUIVO + 1))
        self.hook("Stop")
        self.assertEqual(self.achados(), [])

    def test_arquivo_ignorado_segue_sem_aviso(self):
        """Arquivo, link e o que está em pasta podada: nenhum conta; o vizinho comum prova que o hook leu a pasta."""
        self.hook("SessionStart")
        pasta = self.rep / ".claude"
        self.gravar(pasta / "settings.local.json", "{}\n")
        os.symlink("nada", pasta / "scheduled_tasks.lock")
        self.gravar(pasta / "node_modules" / "f", "n\n")
        self.gravar(pasta / "comum.md", "b\n")
        self.hook("Stop")
        self.assertEqual([a for a in self.achados() if a[0] == "em-vigor"], [("em-vigor", ".claude/comum.md alterado")])

    def test_commit_novo_no_aninhado_segue_acusado(self):
        pasta = self.aninhado(PASTAS[0])
        self.hook("SessionStart")
        self.git(pasta, "commit", "-q", "--allow-empty", "-m", "outro")
        self.hook("Stop")
        self.assertEqual(self.achados(), [("git", f"M {PASTAS[0]}")])

    def test_arquivo_comum_pendente_segue_acusado(self):
        self.gravar(self.rep / ".claude" / "comum.md", "b\n")
        self.gravar(self.rep / ".githooks" / "pre-push", "n\n")
        self.hook("SessionStart")
        self.hook("Stop")
        self.assertEqual(self.achados(), [("git", "M .claude/comum.md"), ("git", "?? .githooks/")])


if __name__ == "__main__":
    unittest.main()
