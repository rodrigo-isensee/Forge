"""Os três tropeços do `forge atualizar` (ATUALIZAR-TROPECOS-DO-COMANDO): fora do PATH, mudanças não salvas sem lista nem saída,
e a marketplace presa numa versão nas configurações do projeto. Mesmo ambiente sem rede de `test_atualizar` (Base)."""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_atualizar import ATUALIZAR, RAIZ, Base  # noqa: E402


class ForaDoPath(Base):
    def recusa_dentro(self):
        codigo, saida = self.rodar(ATUALIZAR, respostas=[], env={**self.env, "CLAUDECODE": "1"})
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
        saida = self.recusa_dentro()
        self.assertIn("No terminal: forge atualizar", saida)
        self.assertNotIn("instalar-atalho", saida)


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
