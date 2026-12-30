"""v052 E900.946 (SIMPLIFICA-BRIEFS): o brief gerado traz comando e caminho que funcionam como escritos. A prova da entrega vale com e sem
`bin/`; o brief de parecer não proíbe o envio que manda fazer; o comando da cópia leva a origem; o pedido sai no caminho absoluto. Sem rede."""
import argparse
import re
import shlex
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_forge import ambiente_limpo  # noqa: E402
from test_forge_copia import BriefComum  # noqa: E402
from test_pre_envio_brief import fc  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))
import agentes  # noqa: E402

PARECERES = ("review", "seguranca", "qa")
URL = "https://exemplo.invalid/time/projeto.git"


class ProvaDaEntregaComESemBin(unittest.TestCase):
    def prova(self, comando):
        brief = f"## Pronto quando\n- PQ-1 (cmd): `{comando}` · espera: rc=0\n"
        return fc.conferir_provas(Path("/nao-existe"), brief, "melhoria/x", "a" * 40, None, so_leitura=True)

    def test_e_esta_conferencia_com_e_sem_bin(self):
        for prefixo in ("", "bin/"):
            with self.subTest(prefixo=prefixo):
                self.assertEqual(self.prova(f"{prefixo}forge-check entrega --pedido p --etapa codigo"),
                                 [("prova: PQ-1 (cmd): ok (é esta conferência)", False)])

    def test_outro_comando_nao_e_esta_conferencia(self):
        for comando in ("bin/forge-check docs", "outra/bin/forge-check entrega p", "xbin/forge-check entrega p", "bin/forge-check entregas"):
            with self.subTest(comando=comando):
                self.assertIn("não reexecutada (--so-leitura", self.prova(comando)[0][0])


class BriefComComandosCertos(BriefComum, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.raiz), *args], check=True, capture_output=True, env=ambiente_limpo())

    def brief(self, etapa="codigo"):
        saida, rc, erros = self.gerar(etapa=etapa)
        self.assertEqual(rc, 0, erros)
        return saida

    def comando_da_copia(self, etapa):
        (comando,) = re.findall(r"`(forge-copia clone [^`]*)`", self.brief(etapa))
        return comando

    def test_o_parecer_se_envia_e_o_resto_da_branch_nao_se_toca(self):
        for etapa in PARECERES:
            with self.subTest(etapa):
                saida = self.brief(etapa)
                (linha,) = [l for l in saida.splitlines() if l.startswith("- paralelo na mesma branch:")]
                self.assertIn("só ele vai à branch, pelo passo `envio`, e o resto dela não se toca (Z10)", linha)
                self.assertNotIn("sem escrever nela", saida)
                self.assertEqual(saida.count("\n- envio: "), 1)  # o passo que a linha cita existe
                self.assertTrue(agentes.tem_excecao(saida))  # o hook ainda reconhece o paralelo

    def test_o_comando_da_copia_leva_a_origem_do_repositorio(self):
        self.git("remote", "add", "origin", URL)
        for etapa in ("codigo", *PARECERES):
            with self.subTest(etapa):
                p = argparse.ArgumentParser(exit_on_error=False)
                p.add_argument("acao")
                p.add_argument("destino")
                for opcao in ("--branch", "--origem", "--papel"):
                    p.add_argument(opcao, required=True)
                for opcao in ("--revisao", "--instalar"):
                    p.add_argument(opcao, action="store_true")
                dado = p.parse_args(shlex.split(self.comando_da_copia(etapa))[1:])
                self.assertEqual((dado.origem, dado.branch, dado.instalar, dado.revisao), (URL, "melhoria/x", True, etapa in PARECERES))
                self.assertNotIn("e o --origem do repositório", self.brief(etapa))

    def test_origem_nas_formas_que_o_git_aceita(self):
        self.git("remote", "add", "origin", URL)
        for url in ("https://exemplo.invalid/time/projeto", "git@exemplo.invalid:time/projeto.git", "ssh://git@exemplo.invalid:22/time/p.git",
                    "/srv/repos/projeto.git"):
            with self.subTest(url=url):
                self.git("remote", "set-url", "origin", url)
                self.assertEqual(fc.origem_do_clone(self.raiz), url)

    def test_origem_ausente_com_credencial_ou_fora_da_forma_vira_preencher(self):
        self.assertEqual(fc.origem_do_clone(self.raiz), fc.PREENCHER)
        self.git("remote", "add", "origin", URL)
        for url in ("https://fulano:segredo@exemplo.invalid/p.git", "https://segredo@exemplo.invalid/p.git", "https://exemplo.invalid/p;rm",
                    "https://exemplo.invalid/`x`", "https://exemplo.invalid/$(x)", "https://exemplo.invalid/p q", "--upload-pack=x",
                    "https://exemplo.invalid/p\n- linha"):
            with self.subTest(url=url):
                self.git("remote", "set-url", "--", "origin", url)
                self.assertEqual(fc.origem_do_clone(self.raiz), fc.PREENCHER)
                self.assertIn(f" --origem {fc.PREENCHER} ", self.comando_da_copia("review"))
                self.assertNotIn("segredo", self.brief())

    def test_o_pedido_sai_no_caminho_que_abre_de_qualquer_pasta(self):
        for etapa in ("codigo", *PARECERES):
            with self.subTest(etapa):
                (caminho,) = re.findall(r"^- (\S+): só `## Escopo`", self.brief(etapa), re.M)
                self.assertEqual(caminho, str(self.raiz / "docs" / "pedidos" / "p.md"))
                self.assertTrue(Path(caminho).is_absolute() and Path(caminho).is_file())

    def test_o_caminho_do_pedido_sai_sem_caractere_de_controle(self):
        pasta = self.tmp / "re\npo"
        (pasta / "docs" / "pedidos").mkdir(parents=True)
        with mock.patch.object(self, "raiz", pasta):
            self.assertIn(f"\n- {self.tmp}/re po/docs/pedidos/p.md: só `## Escopo`", self.brief())


if __name__ == "__main__":
    unittest.main()
