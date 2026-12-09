"""TESTE-TEMPORARIOS-NA-RAIZ-DA-COPIA (v049 E1.1100): os temporários dos testes nunca nascem dentro da cópia.

No sandbox o TMPDIR pode apontar para a raiz da cópia; `tempfile.mkdtemp` sem `dir` cai lá, e a pasta fica no
`git status` quando o processo morre antes da limpeza (teto, kill), além de pôr os repositórios temporários dentro do
repositório real. `modelo_git.pasta_temporaria` escolhe a primeira base gravável fora da cópia."""
import ast
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import modelo_git  # noqa: E402

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
TOCADOS = ("modelo_git.py", "test_hooks.py", "test_forge.py")
PREFIXOS = ("forge-hook-", "forge-modelos-")


class BaseForaDaCopia(unittest.TestCase):
    def setUp(self):
        base = modelo_git.pasta_temporaria_base(candidatas=(tempfile.gettempdir(),))  # sem o padrão, que M8 muta
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-tempbase-", dir=base))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.raiz = self.tmp / "copia"
        (self.raiz / "tests").mkdir(parents=True)
        self.fora = self.tmp / "fora"
        self.fora.mkdir()

    def base(self, *candidatas):
        return Path(modelo_git.pasta_temporaria_base(raiz=self.raiz, candidatas=candidatas))

    def test_a1_tmpdir_na_raiz_da_copia_cai_fora(self):
        self.assertEqual(self.base(self.raiz, self.fora), self.fora)

    def test_a2_tmpdir_numa_subpasta_da_copia_cai_fora(self):
        self.assertEqual(self.base(self.raiz / "tests", self.fora), self.fora)

    def test_a3_tmpdir_fora_da_copia_e_respeitado(self):
        self.assertEqual(self.base(self.fora, self.tmp), self.fora)

    def test_a4_tmpdir_por_link_para_a_copia_cai_fora(self):
        link = self.tmp / "link"
        link.symlink_to(self.raiz, target_is_directory=True)
        self.assertEqual(self.base(link, self.fora), self.fora)

    def test_base_sem_escrita_e_pulada(self):
        self.assertEqual(self.base(self.tmp / "inexistente", self.fora), self.fora)

    def test_sem_base_valida_falha_com_motivo(self):
        """Com a raiz em /, nenhuma base fica fora da cópia, nem a pasta acima dela."""
        with self.assertRaisesRegex(RuntimeError, "fora da cópia"):
            modelo_git.pasta_temporaria_base(raiz=Path("/"), candidatas=(self.fora,))

    def test_pasta_acima_da_copia_e_o_ultimo_recurso(self):
        """Sem candidata fora da cópia (sandbox com o /tmp só de leitura), vale a pasta acima da cópia."""
        self.assertEqual(self.base(self.raiz, self.raiz / "tests"), self.tmp)


class TmpdirNaRaizDeVerdade(unittest.TestCase):
    """Medida de pronto: com TMPDIR na raiz desta cópia, os temporários dos módulos tocados nascem fora dela."""

    def test_modelos_e_pasta_temporaria_fora_da_raiz(self):
        codigo = ("import sys, os, tempfile; sys.path.insert(0, sys.argv[1]); import modelo_git as m; "
                  "tempfile.tempdir = None; os.environ['TMPDIR'] = sys.argv[2]; "  # sem o desvio da carga (passo 2)
                  "print(m._pasta_dos_modelos()); p = m.pasta_temporaria('forge-hook-'); print(p); "
                  "import shutil; shutil.rmtree(p)")
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_", "PYTHON"))}
        env["TMPDIR"] = str(RAIZ)
        r = subprocess.run([sys.executable, "-I", "-c", codigo, str(AQUI), str(RAIZ)], env=env, capture_output=True, text=True,
                           timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        pastas = [Path(linha).resolve() for linha in r.stdout.split()]
        self.assertEqual(len(pastas), 2, r.stdout)
        for pasta in pastas:
            self.assertNotIn(RAIZ, [pasta, *pasta.parents], pasta)

    def test_chamadas_dos_modulos_tocados_passam_pela_base(self):
        """As 12 pastas forge-hook-/forge-modelos- dos módulos tocados nascem por `pasta_temporaria`; nenhum
        `mkdtemp` com esses prefixos sem `dir=` sobra neles."""
        pela_base = 0
        for nome in TOCADOS:
            for no in ast.walk(ast.parse((AQUI / nome).read_text(encoding="utf-8"))):
                if not isinstance(no, ast.Call):
                    continue
                textos = [a.value for a in [*no.args, *(k.value for k in no.keywords)]
                          if isinstance(a, ast.Constant) and str(a.value).startswith(PREFIXOS)]
                if not textos:
                    continue
                if isinstance(no.func, ast.Name) and no.func.id == "pasta_temporaria":
                    pela_base += 1
                else:
                    self.assertIn("dir", [k.arg for k in no.keywords], f"{nome}:{no.lineno}")
        self.assertGreaterEqual(pela_base, 12)


class DesvioNaCarga(unittest.TestCase):
    """Passo 2: com o TMPDIR na cópia, a carga de `modelo_git` desvia o `mkdtemp` e o `TemporaryDirectory` sem `dir`
    (e o TMPDIR dos filhos) para fora dela; com o TMPDIR fora, nada muda."""

    CODIGO = ("import os, subprocess, sys, tempfile; sys.path.insert(0, sys.argv[1]); import modelo_git; "
              "d = tempfile.mkdtemp(prefix='forge-ataque-'); print(d); os.rmdir(d); "
              "t = tempfile.TemporaryDirectory(prefix='forge-ataque-'); print(t.name); t.cleanup(); "
              "print(os.environ['TMPDIR']); print(subprocess.run([sys.executable, '-I', '-c', "
              "'import tempfile; print(tempfile.gettempdir())'], capture_output=True, text=True).stdout.strip())")

    def rodar(self, tmpdir):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_", "PYTHON"))}
        env["TMPDIR"] = str(tmpdir)
        r = subprocess.run([sys.executable, "-I", "-c", self.CODIGO, str(AQUI)], env=env, capture_output=True,
                           text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        pastas = [Path(linha).resolve() for linha in r.stdout.split()]
        self.assertEqual(len(pastas), 4, r.stdout)
        return pastas

    def assertForaDaCopia(self, pastas):
        for pasta in pastas:
            self.assertNotIn(RAIZ, [pasta, *pasta.parents], pasta)

    def test_a1_tmpdir_na_raiz_da_copia_desvia_tudo(self):
        self.assertForaDaCopia(self.rodar(RAIZ))

    def test_a2_tmpdir_numa_subpasta_da_copia_desvia_tudo(self):
        self.assertForaDaCopia(self.rodar(AQUI))

    def test_a3_tmpdir_fora_da_copia_fica_como_esta(self):
        base = modelo_git.pasta_temporaria_base(candidatas=(tempfile.gettempdir(),))
        fora = Path(tempfile.mkdtemp(prefix="forge-tempfora-", dir=base)).resolve()
        self.addCleanup(shutil.rmtree, fora, ignore_errors=True)
        pastas = self.rodar(fora)
        self.assertEqual(pastas[0].parent, fora)
        self.assertEqual(pastas[1].parent, fora)
        self.assertEqual(pastas[2:], [fora, fora])

    def test_a4_tmpdir_por_link_para_a_copia_desvia_tudo(self):
        base = modelo_git.pasta_temporaria_base(candidatas=(tempfile.gettempdir(),))
        tmp = Path(tempfile.mkdtemp(prefix="forge-templink-", dir=base))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        link = tmp / "link"
        link.symlink_to(RAIZ, target_is_directory=True)
        self.assertForaDaCopia(self.rodar(link))


if __name__ == "__main__":
    unittest.main()
