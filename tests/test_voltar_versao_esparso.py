"""v052 E900.330: a volta de versão registra os arquivos restaurados mesmo com o checkout esparso ligado depois da atualização.
O caso é o do cone que deixa de fora uma pasta de dentro do `.forge/`; o `.forge/versao` continua no disco.

Tudo em repositório de brinquedo no TMPDIR; só a troca do plugin é de mentira."""
import importlib.machinery
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
sys.path.insert(0, str(RAIZ / "bin"))
from ambiente_git import sem_git_herdado, sem_manutencao  # noqa: E402

COBRE = ("bin/forge-voltar-versao",)
NOVA = "forge/voltar-0.0.1"


def carregar():
    carregador = importlib.machinery.SourceFileLoader("forge_voltar_versao_esparso", str(RAIZ / "bin" / "forge-voltar-versao"))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


class VoltaEsparsa(unittest.TestCase):
    ESPERADO = ["M\t.forge/fora/muda", "A\t.forge/fora/velho", "M\t.forge/versao"]

    def setUp(self):
        """A `develop` já atualizada: a atualização mudou `.forge/versao` e `.forge/fora/muda` e apagou `.forge/fora/velho`;
        o ponto guarda o de antes."""
        self.tmp = Path(tempfile.mkdtemp(prefix="volta-esparsa-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        config = self.tmp / "gitconfig"
        config.write_text("[user]\n\tname = t\n\temail = t@t\n", encoding="utf-8")
        ambiente = mock.patch.dict(os.environ, sem_git_herdado(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(config)), clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.proj, self.ponto = self.tmp / "proj", self.tmp / "ponto"
        self.git("init", "-q", "-b", "develop", str(self.proj), em=self.tmp)
        antes = {".forge/versao": "0.0.0\n", ".forge/fora/muda": "a\n", ".forge/fora/velho": "velho\n", ".forge/dentro/x": "x\n",
                 ".forge/local": "a\n", "app/f": "f\n"}
        for nome, texto in antes.items():
            self.escrever(self.proj / nome, texto)
            if nome.startswith(".forge/"):
                self.escrever(self.ponto / "forge" / nome.removeprefix(".forge/"), texto)
        self.git("add", ".")
        self.git("commit", "-q", "-m", "antes")
        self.escrever(self.proj / ".forge" / "versao", "0.0.1\n")
        self.escrever(self.proj / ".forge" / "fora" / "muda", "b\n")
        self.git("rm", "-q", ".forge/fora/velho")
        self.git("commit", "-q", "-am", "atualizacao")

    def escrever(self, caminho, texto):
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(texto, encoding="utf-8")

    def git(self, *args, em=None):
        r = subprocess.run(["git", *args], cwd=em or self.proj, capture_output=True, text=True, env=sem_manutencao(),
                           stdin=subprocess.DEVNULL, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def esparso(self):
        """O checkout esparso ligado depois da atualização, com `.forge/fora/` fora do cone."""
        self.git("sparse-checkout", "set", "app", ".forge/dentro")
        self.assertFalse((self.proj / ".forge" / "fora").exists(), "a pasta ficou no cone; o caso não prova nada")

    def voltar(self, falha_no_add=False):
        """(código, o que disse, os argumentos dos `git add`)."""
        v, adds = carregar(), []
        real = v.git

        def espiao(projeto, *args):
            if args[0] == "add":
                adds.append(args)
                if falha_no_add:
                    return 1, ""
            return real(projeto, *args)

        meta = {"plugin_antes": "0.0.0", "plugin_depois": "0.0.1", "branch_antes": "develop", "branch_upgrade": "forge/upgrade-0.0.1"}
        with mock.patch.multiple(v.fv, recusar_dentro_do_claude=lambda _: None, tem_terminal=lambda: True,
                                 marcar_usado=mock.DEFAULT, ultimo_ponto=lambda _: (self.ponto, meta),
                                 url_do_forge=lambda: "https://exemplo.test/x",
                                 fixar_plugin=lambda *a, **k: (True, "de mentira")), \
                mock.patch.object(v.fsa, "fixar_como_dono", return_value=(True, "")), \
                mock.patch.object(v, "git", espiao), mock.patch.object(v.Path, "cwd", return_value=self.proj), \
                mock.patch("builtins.print") as dito, mock.patch.object(sys, "argv", ["forge-voltar-versao", "--ja-confirmado"]):
            codigo = v.main()
        return codigo, "\n".join(str(c.args[0]) for c in dito.call_args_list), adds

    def registrados(self):
        self.assertEqual(self.git("branch", "--show-current"), NOVA)
        return self.git("diff", "--name-status", "develop", "HEAD").splitlines()

    def test_com_o_esparso_ligado_a_volta_registra_os_arquivos(self):
        self.esparso()
        codigo, dito, adds = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), self.ESPERADO)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertIn("--sparse", adds[0])

    def test_sem_o_esparso_registra_os_mesmos_arquivos(self):
        """Sem `--sparse`: o `git add` dele pede git 2.34, e a fábrica aceita 2.31 (v052 E900.343)."""
        codigo, dito, adds = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), self.ESPERADO)
        self.assertNotIn("--sparse", adds[0])

    def test_esparso_desligado_depois_de_ligado_nao_leva_sparse(self):
        self.esparso()
        self.git("sparse-checkout", "disable")
        codigo, dito, adds = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), self.ESPERADO)
        self.assertNotIn("--sparse", adds[0])

    def test_esparso_escrito_de_outro_jeito_tambem_liga(self):
        self.esparso()
        self.git("config", "--worktree", "core.sparseCheckout", "yes")
        codigo, dito, adds = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), self.ESPERADO)
        self.assertIn("--sparse", adds[0])

    def test_marca_posta_a_mao_fica_fora_do_git_add_e_do_registro(self):
        """O git de hoje já não grava a entrada marcada, mesmo com `--sparse`; o filtro não depende disso."""
        self.git("update-index", "--skip-worktree", ".forge/local")
        self.escrever(self.proj / ".forge" / "local", "so meu\n")
        codigo, dito, adds = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), self.ESPERADO)
        self.assertEqual(len(adds), 1, adds)
        self.assertNotIn(":(literal).forge/local", adds[0])
        self.assertIn(":(literal).forge/versao", adds[0])
        self.assertIn("  - .forge/local", dito)

    def escondido(self, nome, texto="PESSOAL\n"):
        """A marca já valia na atualização: o ponto de retorno copiou do disco o texto da pessoa."""
        self.git("update-index", "--skip-worktree", nome)
        self.escrever(self.proj / nome, texto)
        self.escrever(self.ponto / "forge" / nome.removeprefix(".forge/"), texto)

    def sem_o_texto_no_registro(self, nome, dito):
        self.assertNotIn("PESSOAL", self.git("diff", "develop", "HEAD"))
        self.assertIn("fora do registro", dito)
        self.assertIn(f"  - {nome}", dito)

    def test_escondido_com_o_esparso_ligado_depois_e_fora_do_cone_nao_entra_no_registro(self):
        self.escondido(".forge/fora/muda")
        self.esparso()
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), ["A\t.forge/fora/velho", "M\t.forge/versao"])
        self.sem_o_texto_no_registro(".forge/fora/muda", dito)

    def test_escondido_dentro_do_cone_e_ausente_do_disco_nao_entra_no_registro(self):
        self.esparso()
        self.escondido(".forge/local")
        (self.proj / ".forge" / "local").unlink()
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), self.ESPERADO)
        self.sem_o_texto_no_registro(".forge/local", dito)

    def test_sem_arquivo_escondido_a_mensagem_nao_muda(self):
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), self.ESPERADO)
        self.assertNotIn("fora do registro", dito)

    def test_sem_nada_a_registrar_e_com_arquivo_de_fora_a_mensagem_o_cita(self):
        self.git("revert", "--no-edit", "HEAD")
        self.escrever(self.ponto / "forge" / "local", "PESSOAL\n")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.git("branch", "--show-current"), "develop")
        self.assertIn("Não há o que registrar", dito)
        self.assertNotIn("já estão como eram", dito)
        self.assertIn("  - .forge/local", dito)

    def test_fim_de_linha_do_windows_so_no_disco_entra_no_registro(self):
        self.git("config", "core.autocrlf", "true")
        (self.ponto / "forge" / "fora" / "muda").write_bytes(b"a\r\n")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), self.ESPERADO)
        self.assertNotIn("fora do registro", dito)

    def test_fim_de_linha_do_windows_gravado_no_git_entra_no_registro(self):
        """O git guarda `\\r\\n` e o `core.autocrlf` é ligado depois: o conteúdo lido pelos filtros seria outro."""
        (self.proj / ".forge" / "local").write_bytes(b"a\r\n")
        self.git("commit", "-q", "-am", "com crlf")
        (self.ponto / "forge" / "local").write_bytes(b"a\r\n")
        self.git("config", "core.autocrlf", "true")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertNotIn("fora do registro", dito)

    def test_atalho_versionado_nao_e_citado(self):
        os.symlink("local", self.proj / ".forge" / "atalho")
        self.git("add", ".forge/atalho")
        self.git("commit", "-q", "-m", "atalho")
        self.escrever(self.ponto / "forge" / "atalho", "a\n")
        codigo, dito, _ = self.voltar()
        self.assertEqual(codigo, 0, dito)
        self.assertEqual(self.registrados(), self.ESPERADO)
        self.assertNotIn("fora do registro", dito)

    def test_git_add_que_falha_sai_1_sem_registro(self):
        self.esparso()
        antes = self.git("rev-parse", "develop")
        codigo, dito, _ = self.voltar(falha_no_add=True)
        self.assertEqual(codigo, 1, dito)
        self.assertIn("o git add falhou", dito)
        self.assertEqual(self.git("rev-parse", "HEAD"), antes)


if __name__ == "__main__":
    unittest.main()
