"""SALVAR-RECUSA-CLONE-DO-FORGE-COPIA (v049 E1.1405, sonda E1.1404): o `config_permitida` do hook salvar aceita a config
local que o `forge-copia clone` grava (`gc.auto=0` e `maintenance.auto=false`, COPIA-GC-AUTO) e a do clone com `--no-tags`
(`remote.origin.tagopt=--no-tags`); antes, o salvar não salvava em nenhuma cópia nova. A lista segue positiva e por chave e
valor exatos: outro valor nessas chaves e chave parecida fora da lista seguem recusados (outra chave pode rodar código do
agente no git do hook). Um teste roda o próprio `bin/forge-copia clone` e prende a lista do salvar ao que ele grava.

Repositórios temporários, sem rede: o remoto é bare local; o git do teste passa pelo `sem_manutencao`."""
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

TESTES = Path(__file__).resolve().parent
RAIZ = TESTES.parent
sys.path.insert(0, str(TESTES))
sys.path.insert(0, str(RAIZ / "hooks"))
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
import salvar  # noqa: E402
import test_hooks  # noqa: E402  (o módulo, não a classe: importada aqui, os testes dela rodariam de novo)
from test_forge_copia import versionar  # noqa: E402

FORGE_COPIA = RAIZ / "bin" / "forge-copia"


class ConfigDoClone(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name).resolve()
        self.home = self.tmp / "home"
        self.home.mkdir()
        limpo = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env = sem_manutencao({**limpo, "HOME": str(self.home), "GIT_CONFIG_GLOBAL": "/dev/null",
                                   "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"})
        self.remoto, self.principal = self.tmp / "remoto.git", self.tmp / "principal"
        self.git(self.tmp, "init", "-q", "--bare", "-b", "develop", str(self.remoto))
        remoto_sem_manutencao(self.remoto)
        self.git(self.tmp, "clone", "-q", str(self.remoto), str(self.principal))
        versionar(self.git, self.principal)  # sem a .githooks, o `forge-copia clone` não grava o core.hooksPath
        self.git(self.principal, "push", "-q", "origin", "HEAD:develop")
        self.git(self.principal, "fetch", "-q", "origin")
        prazo = mock.patch.object(salvar, "FIM", time.monotonic() + 30)  # o FIM nasce no import; o prazo é deste teste
        prazo.start()
        self.addCleanup(prazo.stop)

    def git(self, cwd, *args):
        r = subprocess.run(["git", *args], cwd=cwd, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def clone(self, *opcoes, nome="copia"):
        destino = self.tmp / nome
        self.git(self.tmp, "clone", "-q", *opcoes, "--", str(self.remoto), str(destino))
        return destino

    def com_chave(self, chave, valor):
        copia = self.clone(nome=f"c-{chave}-{valor}".replace("/", "_"))
        self.git(copia, "config", "--local", chave, valor)
        return copia

    def permitida(self, copia):
        return salvar.config_permitida(copia, self.principal)

    def local(self, copia):
        return self.git(copia, "config", "--local", "--no-includes", "--list")

    # o defeito (vermelho na base 261ce0da)
    def test_clone_com_gc_auto_0_e_maintenance_auto_false_passa(self):
        copia = self.clone("-c", "gc.auto=0", "-c", "maintenance.auto=false")
        self.assertIn("gc.auto=0", self.local(copia))
        self.assertTrue(self.permitida(copia), self.local(copia))

    def test_clone_com_no_tags_passa(self):
        copia = self.clone("--no-tags")
        self.assertIn("remote.origin.tagopt=--no-tags", self.local(copia))
        self.assertTrue(self.permitida(copia), self.local(copia))

    def test_clone_do_forge_copia_passa_no_salvar(self):
        """Presa ao `bin/forge-copia clone`: o que ele grava (SEM_GC e o resto) passa no salvar; chave nova nele cai aqui."""
        pasta = self.home / ".forge-contrib" / "wt"
        pasta.mkdir(parents=True)
        destino = pasta / "item"
        r = subprocess.run([sys.executable, "-I", str(FORGE_COPIA), "clone", str(destino), "--branch", "melhoria/x",
                            "--origem", str(self.principal)], cwd=self.principal, env=self.env, capture_output=True, text=True,
                           timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("maintenance.auto=false", self.local(destino))
        self.assertIn("core.hookspath=.githooks", self.local(destino))
        self.assertTrue(self.permitida(destino), self.local(destino))

    def test_trabalho_na_copia_com_hooks_e_gravado_sem_rodar_os_hooks(self):
        """v052 E900.701: o hook inteiro, como processo, na cópia que o `forge-copia clone` cria com os hooks ligados."""
        h = test_hooks.SalvarAoParar()
        self.addCleanup(h.doCleanups)
        h.setUp()
        versionar(self.git, h.raiz, ".githooks/pre-commit")
        self.git(h.raiz, "push", "-q", "origin", "develop")
        (h.raiz / ".forge" / "config.json").write_text("{}\n", encoding="utf-8")
        h.copia = h.raiz / ".forge" / "wt" / "nova"
        subprocess.run([sys.executable, "-I", str(FORGE_COPIA), "clone", str(h.copia), "--branch", "melhoria/x",
                        "--origem", str(h.raiz)], cwd=h.raiz, env=self.env, capture_output=True, check=True, timeout=60)
        for chave in ("user.name", "user.email"):
            self.git(h.copia, "config", chave, "t@example.com")
        h.brief()
        h.gravar({"hooks/x.py": "x = 1\n"})
        h.parar()
        self.assertEqual(h.salvo(), "x = 1\n", "o trabalho não foi gravado na cópia")
        self.assertFalse((h.copia / "rodou").exists(), "o git do salvar rodou um hook da cópia")
        self.git(h.copia, "commit", "-q", "--allow-empty", "-m", "isca")
        self.assertTrue((h.copia / "rodou").exists(), "a isca não dispara no git comum: o teste não provaria nada")

    # controles (verdes na base e depois da correção)
    def test_clone_simples_passa(self):
        copia = self.clone()
        self.assertTrue(self.permitida(copia), self.local(copia))

    def test_outro_valor_nas_chaves_novas_segue_recusado(self):
        for chave, valor in (("gc.auto", "1"), ("gc.auto", "6700"), ("maintenance.auto", "true"),
                             ("remote.origin.tagopt", "--tags"), ("core.hookspath", "/tmp"), ("core.hookspath", ".githooks/x")):
            with self.subTest(chave=chave, valor=valor):
                self.assertFalse(self.permitida(self.com_chave(chave, valor)))

    def test_chave_parecida_fora_da_lista_segue_recusada(self):
        for chave, valor in (("gc.autodetach", "false"), ("gc.autopacklimit", "0"), ("maintenance.strategy", "none"),
                             ("core.hookspath", "/tmp"), ("remote.origin.receivepack", "true"),
                             ("remote.other.tagopt", "--no-tags"), ("gc.auto.x", "0")):
            with self.subTest(chave=chave):
                self.assertFalse(self.permitida(self.com_chave(chave, valor)))

    def test_chaves_novas_com_origin_diferente_seguem_recusadas(self):
        copia = self.clone("-c", "gc.auto=0", "-c", "maintenance.auto=false", "--no-tags")
        self.git(copia, "remote", "set-url", "origin", str(self.tmp / "outro.git"))
        self.assertFalse(self.permitida(copia))


if __name__ == "__main__":
    unittest.main()
