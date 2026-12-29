"""bin/forge-copia confere o lugar certo antes de confiar numa pasta ou apagar uma sobra (COPIA-LUGAR-CERTO, v052 E900.758).
Só repositório, base e pasta de estado fictícios, em pasta temporária; o origin é falso e nada vai à rede."""
import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_base as base  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)

COBRE = ("bin/forge-copia",)
MOD, REAL = base.MOD, base.REAL


class ComBase(base.Base):
    """Os ajudantes da classe Clone, sem herdar (e rodar de novo) os testes dela."""
    com_base, clonar = base.Clone.com_base, base.Clone.clonar


class Sobra(base.Base):
    """I2312-2020: a remoção do .novo não passa pelo link que tomou o lugar da pasta dele."""

    def setUp(self):
        super().setUp()
        self.pac, self.alheia = self.principal / "pac", self.tmp / "alheia"
        self.novo = self.pac / "dm.novo"
        self.novo.mkdir(parents=True)
        (self.novo / "meu").write_text("x")
        (self.alheia / "dm.novo").mkdir(parents=True)
        (self.alheia / "dm.novo" / "f").write_text("x")

    def trocar(self):
        self.pac.rename(self.tmp / "pac-antiga")
        self.pac.symlink_to(self.alheia, target_is_directory=True)

    def chamar(self, funcao, *args, run=REAL):
        tela = io.StringIO()
        with mock.patch.dict(os.environ, self.env, clear=True), mock.patch.object(MOD.subprocess, "run", run), redirect_stderr(tela):
            return funcao(*args), tela.getvalue()

    def sem_sobra(self, run=REAL):
        return self.chamar(MOD.sem_sobra, str(self.principal), str(self.novo), run=run)

    def test_pasta_trocada_por_link_na_janela_nao_apaga_o_alvo_e_avisa(self):
        def troca(cmd, *a, **kw):
            r = REAL(cmd, *a, **kw)
            if "ls-files" in cmd:
                self.trocar()
            return r
        livre, err = self.sem_sobra(troca)
        self.assertTrue((self.alheia / "dm.novo" / "f").exists(), "apagou por dentro do link")
        self.assertFalse(livre)
        self.assertIn("aviso: deixei a sobra", err)

    def test_pasta_que_e_link_sem_sobra_no_alvo_nao_vale(self):
        (self.alheia / "dm.novo").rename(self.alheia / "outra")
        self.trocar()
        self.assertFalse(self.sem_sobra()[0], "a instalação seguiria pelo link")

    def test_a_sobra_na_pasta_certa_sai_sem_aviso_e_a_ausente_tambem(self):
        for vez in ("com a sobra", "sem ela"):
            with self.subTest(vez):
                self.assertEqual(self.sem_sobra(), (True, ""))
                self.assertFalse(self.novo.exists())

    def pelo_novo(self, cp):
        """O clone de blocos que falha depois de o `cp` falso mexer na pasta."""
        def run(cmd, *a, **kw):
            if cmd[0] != "cp":
                return REAL(cmd, *a, **kw)
            cp()
            return subprocess.CompletedProcess(cmd, 1)
        ancora = self.tmp / "ancora"
        ancora.write_text("[]")
        MOD.shutil.rmtree(self.novo)
        return self.chamar(MOD.pelo_novo, str(self.principal), str(self.pac), "dm", str(self.tmp), str(ancora), run=run)

    def test_clone_que_falha_com_a_pasta_trocada_nao_apaga_o_alvo_e_avisa(self):
        motivo, err = self.pelo_novo(self.trocar)
        self.assertIn("o clone de blocos falhou", motivo)
        self.assertTrue((self.alheia / "dm.novo" / "f").exists(), "apagou por dentro do link")
        self.assertIn("aviso: deixei a sobra", err)

    def test_clone_que_falha_tira_o_novo_pasta_ou_link_sem_tocar_o_alvo(self):
        def link():
            self.novo.rmdir()
            self.novo.symlink_to(self.alheia, target_is_directory=True)
        for cp in (lambda: None, link):
            with self.subTest(cp=cp):
                self.novo.mkdir(exist_ok=True)
                self.assertNotIn("deixei a sobra", self.pelo_novo(cp)[1])
                self.assertFalse(os.path.lexists(self.novo))
        self.assertTrue((self.alheia / "dm.novo" / "f").exists())


class Principal(ComBase):
    """I2312-0781 e I2312-1817: a config e o topo do principal, lidos como o git os lê."""

    def confiavel(self, texto):
        (self.tmp / "config").write_text(texto)
        with mock.patch.dict(os.environ, self.env, clear=True):
            return MOD.principal_confiavel(str(self.tmp))

    def test_worktreeconfig_ligada_em_toda_forma_do_git_nao_e_confiavel(self):
        for valor in ("= true", "= TRUE", "= yes", "= on", "= 1", "= 2", "", "= talvez", "= true\n\tworktreeConfig = false",
                      "= false\n\tworktreeConfig = talvez"):
            with self.subTest(valor=valor):
                self.assertFalse(self.confiavel(f"[extensions]\n\tworktreeConfig {valor}\n"))

    def test_worktreeconfig_ausente_ou_desligada_e_confiavel_e_o_include_nao(self):
        for valor in ("false", "no", "off", "0", ""):
            with self.subTest(valor=valor):
                self.assertTrue(self.confiavel(f"[extensions]\n\tworktreeConfig = {valor}\n"))
        self.assertTrue(self.confiavel("[core]\n\tbare = false\n"))
        self.assertFalse(self.confiavel("[include]\n\tpath = x\n"))
        self.assertFalse(self.confiavel("[quebrada\n"))

    def na_sombra(self, comum):
        """Se a sombra da cópia lista a base."""
        with mock.patch.dict(os.environ, self.env, clear=True), MOD.sombra(str(self.copia), False, str(comum)) as g:
            s = next(x for x in g if x.startswith("GIT_COMMON_DIR=")).split("=", 1)[1]
            return f"{self.base}/objects\n" in Path(s, "objects/info/alternates").read_text()

    def test_com_a_pasta_do_git_separada_o_settings_do_principal_vale_na_sombra(self):
        self.com_base()
        self.copia, separada = self.clonar()[2], self.tmp / "longe" / "git"
        separada.parent.mkdir()
        self.git(self.principal, "init", "-q", "--separate-git-dir", str(separada))
        self.assertTrue(self.na_sombra(separada))
        self.allow(self.principal / ".claude" / "settings.json", self.estado)
        self.assertFalse(self.na_sombra(separada), "a pasta de estado que o sandbox escreve não vale")

    def test_de_fora_de_repositorio_o_topo_segue_o_da_pasta_do_git(self):
        self.com_base()
        self.copia = self.clonar()[2]
        os.chdir("/")
        self.assertTrue(self.na_sombra(self.principal / ".git"))
        self.allow(self.principal / ".claude" / "settings.json", self.estado)
        self.assertFalse(self.na_sombra(self.principal / ".git"))


class Objetos(ComBase):
    """I2312-1838: dentro do sandbox, a base só vale se nada em objects/ nem abaixo dela é gravável."""

    def setUp(self):
        super().setUp()
        self.com_base()

    def conferida(self, gravavel=None, **env):
        """O base_conferida com o os.access de um sandbox em que só `gravavel` se escreve."""
        with mock.patch.dict(os.environ, {**self.env, "SANDBOX_RUNTIME": "1", **env}, clear=True), \
                mock.patch.object(MOD.os, "access", lambda p, *a, **kw: str(p) == str(gravavel)):
            return MOD.base_conferida(base.URL)

    def test_objects_ou_algo_abaixo_gravavel_nao_vale(self):
        objetos = self.base / "objects"
        pacote = next((objetos / "pack").glob("*.pack"))
        for onde in (objetos, objetos / "pack", pacote):
            with self.subTest(onde=onde):
                achada, motivo = self.conferida(onde)
                self.assertIsNone(achada)
                self.assertIn(str(onde), motivo)

    def test_link_ou_pasta_que_nao_se_le_abaixo_de_objects_nao_vale(self):
        with mock.patch.object(MOD.os, "scandir", side_effect=PermissionError("negado")):
            self.assertIn("negado", self.conferida()[1])
        (self.base / "objects" / "ab").symlink_to(self.tmp, target_is_directory=True)
        self.assertIn("objects/ab", self.conferida()[1] or "")

    def test_nada_gravavel_vale_e_fora_do_sandbox_nao_se_olha(self):
        self.assertEqual(self.conferida(), (str(self.base), None))
        self.assertEqual(self.conferida(self.base / "objects", SANDBOX_RUNTIME=""), (str(self.base), None))


if __name__ == "__main__":
    unittest.main()
