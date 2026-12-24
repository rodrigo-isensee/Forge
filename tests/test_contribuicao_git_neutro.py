"""v049 E1.3712: o `scripts/verificar-contribuicao.sh` lê só o diff do próprio repositório, e segue achando o que achava.

Roda o script de verdade num repositório descartável; o programa de prova só cria um arquivo vazio na pasta temporária."""
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "verificar-contribuicao.sh"
TOKEN = "ghp" + "_" + "Ab3" * 8  # montado aqui para a própria varredura do Forge não achar este arquivo


class LeituraDoDiff(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="forge-contribuicao-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.marca = self.tmp / "rodou"
        self.env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k not in ("BASH_ENV", "ENV")})
        self.env.update(HOME=str(self.tmp), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
        self.repo = self.tmp / "repo"
        self.interno = self.repo / "a-interno"  # vem antes de `z.md` no diff
        for pasta in (self.repo, self.interno):
            pasta.mkdir()
            self.git(pasta, "init", "-q", "-b", "develop")
        prova = self.tmp / "prova"
        prova.write_text(f"#!/bin/sh\n: > {shlex.quote(str(self.marca))}\ncat -- \"$1\"\n", encoding="utf-8")
        prova.chmod(0o755)
        self.git(self.interno, "config", "diff.prova.textconv", shlex.quote(str(prova)))
        self.commit(self.interno, **{".gitattributes": "*.txt diff=prova\n", "x.txt": "1\n"})
        self.commit(self.repo, **{"z.md": "limpo\n"})
        self.base = self.git(self.repo, "rev-parse", "HEAD")
        self.commit(self.interno, **{"x.txt": "2\n"})
        self.git(self.repo, "config", "diff.submodule", "diff")

    def git(self, pasta, *args):
        r = subprocess.run(["git", "-C", str(pasta), "-c", "user.name=t", "-c", "user.email=t@example.com", *args], env=self.env,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def commit(self, pasta, **arquivos):
        for nome, texto in arquivos.items():
            (pasta / nome).write_text(texto, encoding="utf-8")
        self.git(pasta, "add", "-A")
        self.git(pasta, "commit", "-q", "-m", "c")

    def conferir(self):
        r = subprocess.run(["bash", "--noprofile", "--norc", str(SCRIPT), self.base, "HEAD"], cwd=self.repo, env=self.env,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout + r.stderr

    def test_diff_limpo_passa_sem_sair_do_repositorio(self):
        self.commit(self.repo, **{"z.md": "limpo 2\n"})
        saida = self.git(self.repo, "diff", self.base, "HEAD")
        self.assertTrue(self.marca.exists(), "a montagem não prova nada: o git sem a proteção tem de rodar o programa")
        self.assertIn("x.txt", saida)
        self.marca.unlink()
        codigo, saida = self.conferir()
        self.assertEqual(codigo, 0, saida)
        self.assertFalse(self.marca.exists(), "o script rodou programa de fora do repositório")

    def test_segredo_ao_lado_segue_barrado_no_arquivo_e_na_linha(self):
        self.commit(self.repo, **{"z.md": f"limpo\nt = {TOKEN}\n"})
        codigo, saida = self.conferir()
        self.assertEqual(codigo, 1, saida)
        self.assertIn("z.md:2: possível segredo", saida)
        self.assertIn("1 achado(s)", saida)
        self.assertNotIn(TOKEN, saida)
        self.assertFalse(self.marca.exists(), "o script rodou programa de fora do repositório")


if __name__ == "__main__":
    unittest.main()
