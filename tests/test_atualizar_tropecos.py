"""Os três tropeços do `forge atualizar` (ATUALIZAR-TROPECOS-DO-COMANDO): fora do PATH, mudanças não salvas sem lista nem saída,
e a marketplace presa numa versão nas configurações do projeto. Mesmo ambiente sem rede de `test_atualizar` (Base)."""
import importlib.machinery
import importlib.util
import json
import os
import shlex
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_atualizar import ATUALIZAR, RAIZ, Base  # noqa: E402


class ForaDoPath(Base):
    def recusa_dentro(self, path=None):
        env = {**self.env, "CLAUDECODE": "1", **({"PATH": path} if path else {})}
        codigo, saida = self.rodar(ATUALIZAR, respostas=[], env=env)
        self.assertEqual(codigo, 2, saida)
        self.assertEqual(self.chamadas_do_claude(), [])
        return saida

    def test_sem_o_atalho_a_recusa_da_o_caminho_completo_e_como_instalar(self):
        saida = self.recusa_dentro()
        self.assertIn(f"No terminal: {RAIZ / 'bin' / 'forge'} atualizar", saida)
        self.assertIn(f"bash {RAIZ / 'scripts' / 'instalar-atalho.sh'}", saida)

    def test_com_o_atalho_a_recusa_da_o_comando_curto(self):
        atalho = self.home / ".local" / "bin" / "forge"
        atalho.parent.mkdir(parents=True)
        atalho.write_text("#!/bin/sh\n", encoding="utf-8")
        atalho.chmod(0o755)
        saida = self.recusa_dentro(path=f"{atalho.parent}:{self.env['PATH']}")
        self.assertIn("No terminal: forge atualizar", saida)
        self.assertNotIn("instalar-atalho", saida)


class ComandoCurto(unittest.TestCase):
    """FORGE-ATUALIZAR-STATUS-PORCELAIN-PARSE (E1.847): `comando_forge` só devolve `forge <sub>` com o atalho executável em
    ~/.local/bin E essa pasta no PATH do processo (pelo caminho real); senão, o caminho completo e como instalar o atalho."""

    @classmethod
    def setUpClass(cls):
        carregador = importlib.machinery.SourceFileLoader("forge_atualizar_comando_curto", str(ATUALIZAR))
        especificacao = importlib.util.spec_from_loader(carregador.name, carregador)
        cls.modulo = importlib.util.module_from_spec(especificacao)
        carregador.exec_module(cls.modulo)

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-curto-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.usar_home(self.tmp / "home")

    def usar_home(self, home):
        self.home = home
        self.pasta = home / ".local" / "bin"
        self.pasta.mkdir(parents=True)

    def atalho(self, modo=0o755):
        arquivo = self.pasta / "forge"
        arquivo.write_text("#!/bin/sh\n", encoding="utf-8")
        arquivo.chmod(modo)

    def comando(self, path, cwd=None):
        if cwd:
            self.addCleanup(os.chdir, os.getcwd())
            os.chdir(cwd)
        with mock.patch.dict(os.environ, {"HOME": str(self.home), "PATH": path}):
            return self.modulo.comando_forge("salvar")

    def assertCompleto(self, obtido):
        self.assertTrue(obtido.startswith(f"{shlex.quote(str(self.modulo.RAIZ / 'bin' / 'forge'))} salvar (o comando forge não"),
                        obtido)

    def test_atalho_executavel_fora_do_path_da_o_caminho_completo(self):  # ataque 1 (caía antes: devolvia `forge salvar`)
        self.atalho()
        self.assertCompleto(self.comando("/usr/bin:/bin"))

    def test_atalho_executavel_no_path_da_o_comando_curto(self):  # ataque 2
        self.atalho()
        self.assertEqual(self.comando(f"/usr/bin:{self.pasta}:/bin"), "forge salvar")

    def test_entrada_vazia_ponto_ou_relativa_nao_conta(self):  # ataque 3: da própria pasta, elas apontariam para ela
        self.atalho()
        for path in ("/usr/bin::/bin", "/usr/bin:.", ":"):
            with self.subTest(path=path):
                self.assertCompleto(self.comando(path, cwd=self.pasta))
        self.assertCompleto(self.comando("/usr/bin:.local/bin", cwd=self.home))

    def test_atalho_sem_execucao_ou_link_quebrado_da_o_caminho_completo(self):  # ataque 4
        self.atalho(0o644)
        self.assertCompleto(self.comando(str(self.pasta)))
        (self.pasta / "forge").unlink()
        (self.pasta / "forge").symlink_to(self.tmp / "nao-existe")
        self.assertCompleto(self.comando(str(self.pasta)))

    def test_home_com_espaco_e_aspas(self):  # ataque 5: a pasta conta como está; o caminho completo sai com shlex.quote
        self.usar_home(self.tmp / "minha casa 'x\"")
        self.atalho()
        self.assertEqual(self.comando(f"/bin:{self.pasta}"), "forge salvar")
        self.assertCompleto(self.comando("/bin"))

    def test_barra_no_fim_ou_link_para_a_pasta_conta(self):  # ataque 6: compara pelo caminho real
        self.atalho()
        self.assertEqual(self.comando(f"/bin:{self.pasta}/"), "forge salvar")
        link = self.tmp / "atalhos"
        link.symlink_to(self.pasta)
        self.assertEqual(self.comando(f"/bin:{link}"), "forge salvar")


class NaoSalvas(Base):
    def test_lista_os_arquivos_e_diz_o_que_fazer(self):
        self.publicar("9.9.0")
        self.escrever("novo.txt", "trabalho meu\n")
        self.escrever(".forge/perfil", "mudado\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("(2 arquivo(s))", saida)
        self.assertIn("  - novo.txt", saida)
        self.assertIn("  - .forge/perfil", saida)
        self.assertIn("git stash push --include-untracked -m forge-atualizar", saida)
        self.assertIn("salvar", saida)
        self.assertNotIn("e mais", saida)
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_mais_de_vinte_mostra_vinte_e_conta_o_resto(self):
        for n in range(25):
            self.escrever(f"novo-{n:02d}.txt", "x\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("  ... e mais 5", saida)
        self.assertIn("novo-19.txt", saida)
        self.assertNotIn("novo-20.txt", saida)


    def test_renomeado_e_nome_com_espaco_ou_aspas_saem_com_o_nome_exato(self):
        """FORGE-ATUALIZAR-STATUS-PORCELAIN-PARSE: o renomeado sai pelo nome novo (não `velho -> novo`) e o nome com espaço
        ou aspas sai sem as aspas e a barra que o `git status --porcelain` sem `-z` põe."""
        self.escrever("velho.txt", "conteudo\n")
        self.git("add", "velho.txt")
        self.git("commit", "-q", "-m", "chore: velho")
        self.git("mv", "velho.txt", "novo.txt")
        self.escrever("com espaco.txt", "x\n")
        self.escrever('aspa"s.txt', "y\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("(3 arquivo(s))", saida)
        self.assertIn("  - novo.txt\n", saida)
        self.assertIn("  - com espaco.txt\n", saida)
        self.assertIn('  - aspa"s.txt\n', saida)
        self.assertNotIn("->", saida)
        self.assertNotIn('"com espaco.txt"', saida)
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_nome_que_nao_e_utf8_sai_na_lista_escapado(self):
        """Com `-z` o git dá o nome cru; nome que não é UTF-8 válido sai na lista, escapado, em vez de derrubar o comando."""
        (self.proj / os.fsdecode(b"caf\xe9.txt")).write_bytes(b"x\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("(1 arquivo(s))", saida)
        self.assertIn("  - caf\\xe9.txt\n", saida)
        self.assertNotIn("Traceback", saida)
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_arquivo_novo_sai_mesmo_com_showuntrackedfiles_no_na_config(self):
        self.git("config", "--global", "status.showUntrackedFiles", "no")
        self.escrever("novo.txt", "trabalho meu\n")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("  - novo.txt\n", saida)
        self.assertEqual(self.chamadas_do_claude(), [])

    def test_git_status_que_falha_para_sem_mexer(self):
        """Índice corrompido: o git status sai com erro, e a guarda para em vez de dar a árvore por limpa."""
        (self.proj / ".git" / "index").write_bytes(b"lixo")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("o git status falhou", saida)
        self.assertIn("Não mudei nada.", saida)
        self.assertEqual(self.chamadas_do_claude(), [])
        self.assertEqual(self.pontos(), [])


class MarketplacePresa(Base):
    def fonte(self, arquivo, **extra):
        dados = {"agent": "forge:jarvis", "enabledPlugins": {"forge@forge": True},
                 "extraKnownMarketplaces": {"forge": {"source": {"source": "github", "repo": "dono/Forge", **extra}}}}
        self.escrever(f".claude/{arquivo}", json.dumps(dados))
        if arquivo == "settings.json":
            self.git("commit", "-q", "-am", "chore: marketplace do projeto")

    def test_presa_no_settings_do_projeto_para_antes_de_mexer(self):
        self.publicar("9.9.0")
        self.fonte("settings.json", ref="v0.1.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn(f"{self.proj / '.claude' / 'settings.json'}: presa em v0.1.0", saida)
        self.assertIn('chave "ref"', saida)
        self.assertEqual(self.chamadas_do_claude(), [])
        self.assertEqual(self.pontos(), [])

    def test_presa_no_settings_local_tambem_para(self):
        self.publicar("9.9.0")
        self.fonte("settings.local.json", ref="v0.1.0")
        codigo, saida = self.rodar(ATUALIZAR, respostas=["s"])
        self.assertEqual(codigo, 1, saida)
        self.assertIn("settings.local.json: presa em v0.1.0", saida)

    def test_sem_ref_ou_na_versao_nova_segue(self):
        for extra in ({}, {"ref": "v9.9.0"}, {"ref": "main"}, {"source": "desconhecida", "ref": "v0.1.0"}):
            with self.subTest(extra=extra):
                self.publicar("9.9.0")
                self.fonte("settings.local.json", **extra)
                codigo, saida = self.rodar(ATUALIZAR, respostas=["n"])
                self.assertEqual(codigo, 0, saida)
                self.assertNotIn("presa", saida)
                self.assertIn("Atualizar o Forge", saida)


if __name__ == "__main__":
    unittest.main()
