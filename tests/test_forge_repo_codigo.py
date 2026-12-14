"""E1.1727 (v049, SUG-REPO-NO-PARECER-DELTA, F-2 parte 1): `bin/forge_repo_codigo.py` diz qual é o repositório de código de
um pedido. Decisão do dono de 13/12: a declaração é a linha `Repositório de código: <caminho>` no próprio pedido; o `--repo`
vence; caminho que não é repositório git dá rc 3; sem dado, `não medido` (nunca o repositório do Forge por suposição); duas
linhas divergentes recusam. Um teste por guarda, com o ramo de falha."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_git_herdado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
MODULO = RAIZ / "bin" / "forge_repo_codigo.py"
sys.path.insert(0, str(RAIZ / "bin"))
import forge_repo_codigo as R  # noqa: E402


def criar_repo(pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(pasta)], env=sem_git_herdado(), check=True, capture_output=True, timeout=30)
    return str(pasta.resolve())


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name).resolve()
        self.repo_a = criar_repo(self.tmp / "codigo-a")
        self.repo_b = criar_repo(self.tmp / "codigo-b")
        self.sem_git = self.tmp / "pasta-comum"
        self.sem_git.mkdir()

    def pedido(self, *linhas):
        caminho = self.tmp / "pedido.md"
        caminho.write_text("# Pedido x\n\n## Escopo\n" + "".join(l + "\n" for l in linhas), encoding="utf-8")
        return str(caminho)

    def resolver(self, pedido, repo=None):
        """`resolver_repo` que devolve valor; recusa ou exceção solta é falha do teste (asserção), não erro."""
        try:
            return R.resolver_repo(pedido, repo=repo)
        except Exception as erro:  # a exceção vira asserção, com o tipo na mensagem
            self.fail(f"resolver_repo levantou {type(erro).__name__}: {erro}")

    def recusa(self, pedido, repo=None):
        """A `RecusaRepo` levantada; exceção solta de outro tipo ou nenhuma recusa é falha do teste (asserção)."""
        try:
            R.resolver_repo(pedido, repo=repo)
        except R.RecusaRepo as erro:
            return erro
        except Exception as erro:  # exceção solta no lugar da recusa vira asserção, não erro
            self.fail(f"exceção solta {type(erro).__name__} no lugar de RecusaRepo: {erro}")
        self.fail("resolver_repo não recusou")


class RepoDeclarado(Base):
    def test_repo_vence_a_linha_do_pedido(self):
        pedido = self.pedido(f"Repositório de código: {self.repo_a}")
        self.assertEqual(self.resolver(pedido, repo=self.repo_b), self.repo_b)

    def test_linha_com_caminho_absoluto_e_lida(self):
        self.assertEqual(self.resolver(self.pedido(f"Repositório de código: {self.repo_a}")), self.repo_a)

    def test_linha_em_item_de_lista_e_lida(self):
        self.assertEqual(self.resolver(self.pedido(f"- Repositório de código: {self.repo_a}")), self.repo_a)

    def test_linha_com_til_usa_o_home(self):
        with mock.patch.dict(os.environ, {"HOME": str(self.tmp)}):
            self.assertEqual(self.resolver(self.pedido("Repositório de código: ~/codigo-a")), self.repo_a)

    def test_subpasta_do_repositorio_devolve_a_raiz(self):
        sub = Path(self.repo_a) / "src"
        sub.mkdir()
        self.assertEqual(self.resolver(None, repo=str(sub)), self.repo_a)

    def test_duas_linhas_iguais_valem(self):
        pedido = self.pedido(f"Repositório de código: {self.repo_a}", f"- Repositório de código: {self.repo_a}/")
        self.assertEqual(self.resolver(pedido), self.repo_a)


class NaoMedido(Base):
    def test_sem_repo_e_sem_linha_e_nao_medido(self):
        self.assertEqual(self.resolver(self.pedido("nada declarado")), R.NAO_MEDIDO)
        self.assertEqual(R.NAO_MEDIDO, "não medido")

    def test_sem_pedido_e_sem_repo_e_nao_medido_mesmo_dentro_do_forge(self):
        anterior = os.getcwd()
        self.addCleanup(os.chdir, anterior)
        os.chdir(RAIZ)
        self.assertEqual(self.resolver(None), R.NAO_MEDIDO)

    def test_linha_citada_no_meio_do_texto_nao_conta(self):
        pedido = self.pedido(f"- 2026-12-13: decisão: a linha 'Repositório de código: {self.repo_a}' no pedido")
        self.assertEqual(self.resolver(pedido), R.NAO_MEDIDO)

    def test_linha_em_bloco_cercado_nao_conta(self):  # sonda S1 da segurança (f883c8a, A1)
        pedido = self.pedido("```", f"Repositório de código: {self.repo_a}", "```")
        self.assertEqual(self.resolver(pedido), R.NAO_MEDIDO)

    def test_linha_com_4_espacos_de_recuo_nao_conta(self):  # sonda S2 da segurança (f883c8a, A1)
        self.assertEqual(self.resolver(self.pedido(f"    Repositório de código: {self.repo_a}")), R.NAO_MEDIDO)

    def test_cerca_de_til_sem_fechamento_vai_ate_o_fim(self):
        pedido = self.pedido("~~~ markdown", f"Repositório de código: {self.repo_a}")
        self.assertEqual(self.resolver(pedido), R.NAO_MEDIDO)

    def test_cerca_menor_nao_fecha_a_cerca(self):
        pedido = self.pedido("````", "```", f"Repositório de código: {self.repo_a}", "````")
        self.assertEqual(self.resolver(pedido), R.NAO_MEDIDO)

    def test_cerca_com_texto_depois_nao_fecha_a_cerca(self):
        pedido = self.pedido("```", "``` texto", f"Repositório de código: {self.repo_a}", "```")
        self.assertEqual(self.resolver(pedido), R.NAO_MEDIDO)

    def test_cerca_aberta_em_item_de_lista_esconde_a_linha(self):  # sonda S3 da segurança (e133f0f, A2)
        pedido = self.pedido("- ```", f"  Repositório de código: {self.repo_a}", "  ```")
        self.assertEqual(self.resolver(pedido), R.NAO_MEDIDO)

    def test_cerca_aberta_em_item_numerado_esconde_a_linha(self):  # correção mínima do A2 (e133f0f)
        pedido = self.pedido("1. ~~~", f"   Repositório de código: {self.repo_a}", "   ~~~")
        self.assertEqual(self.resolver(pedido), R.NAO_MEDIDO)

    def test_cerca_em_item_de_lista_nao_fecha_a_cerca(self):
        pedido = self.pedido("```", "- ```", f"Repositório de código: {self.repo_a}", "```")
        self.assertEqual(self.resolver(pedido), R.NAO_MEDIDO)


class DepoisDaCerca(Base):
    def test_linha_depois_da_cerca_fechada_vale(self):
        pedido = self.pedido("```", "exemplo", "```", f"Repositório de código: {self.repo_a}")
        self.assertEqual(self.resolver(pedido), self.repo_a)

    def test_linha_depois_da_cerca_de_item_fechada_vale(self):
        pedido = self.pedido("- ```", "  exemplo", "  ```", f"Repositório de código: {self.repo_a}")
        self.assertEqual(self.resolver(pedido), self.repo_a)

    def test_linha_com_3_espacos_de_recuo_vale(self):
        self.assertEqual(self.resolver(self.pedido(f"   Repositório de código: {self.repo_a}")), self.repo_a)


class Recusas(Base):
    def test_linha_que_nao_e_repositorio_git_da_rc_3(self):
        erro = self.recusa(self.pedido(f"Repositório de código: {self.sem_git}"))
        self.assertEqual(erro.rc, 3)
        self.assertIn(str(self.sem_git), str(erro))
        self.assertIn("não é repositório git", str(erro))

    def test_repo_que_nao_e_repositorio_git_da_rc_3(self):
        self.assertEqual(self.recusa(None, repo=str(self.sem_git)).rc, 3)

    def test_caminho_inexistente_da_rc_3(self):
        self.assertEqual(self.recusa(None, repo=str(self.tmp / "nao-existe")).rc, 3)

    def test_repositorio_bare_da_rc_3(self):  # recomendado A1 do review (5bf15f54)
        bare = self.tmp / "bare.git"
        subprocess.run(["git", "init", "-q", "--bare", str(bare)], env=sem_git_herdado(), check=True,
                       capture_output=True, timeout=30)
        remoto_sem_manutencao(bare)
        erro = self.recusa(None, repo=str(bare))
        self.assertEqual(erro.rc, 3)
        self.assertIn("não é repositório git", str(erro))

    def test_git_dir_herdado_nao_faz_a_pasta_comum_passar(self):
        with mock.patch.dict(os.environ, {"GIT_DIR": str(Path(self.repo_a) / ".git")}):
            self.assertEqual(self.recusa(None, repo=str(self.sem_git)).rc, 3)

    def test_sem_git_no_path_da_rc_3_sem_excecao_solta(self):
        with mock.patch.dict(os.environ, {"PATH": str(self.sem_git)}):
            erro = self.recusa(None, repo=self.repo_a)
        self.assertEqual(erro.rc, 3)
        self.assertIn("git não respondeu", str(erro))

    def test_duas_linhas_divergentes_recusam(self):
        erro = self.recusa(self.pedido(f"Repositório de código: {self.repo_a}", f"Repositório de código: {self.repo_b}"))
        self.assertEqual(erro.rc, 2)
        self.assertIn(self.repo_a, str(erro))
        self.assertIn(self.repo_b, str(erro))

    def test_linha_com_caminho_relativo_recusa(self):
        erro = self.recusa(self.pedido("Repositório de código: <caminho>"))
        self.assertEqual(erro.rc, 2)
        self.assertIn("absoluto", str(erro))

    def test_pedido_ilegivel_recusa(self):
        self.assertEqual(self.recusa(str(self.tmp / "sem-pedido.md")).rc, 2)


class Linha(Base):
    """O CLI devolve o mesmo rc da recusa; subprocesso com ambiente limpo e Python -I."""

    def rodar(self, *args):
        env = sem_git_herdado({k: v for k, v in os.environ.items() if not k.startswith(("FORGE_", "PYTHON"))})
        return subprocess.run([sys.executable, "-I", str(MODULO), *args], env=env, capture_output=True, text=True,
                              timeout=60)

    def test_sem_dado_imprime_nao_medido_rc_0(self):
        feito = self.rodar(self.pedido("nada"))
        self.assertEqual((feito.returncode, feito.stdout.strip()), (0, "não medido"))

    def test_repo_imprime_a_raiz_rc_0(self):
        feito = self.rodar(self.pedido("nada"), "--repo", self.repo_b)
        self.assertEqual((feito.returncode, feito.stdout.strip()), (0, self.repo_b))

    def test_repo_que_nao_e_git_sai_3_com_mensagem(self):
        feito = self.rodar(self.pedido("nada"), "--repo", str(self.sem_git))
        self.assertEqual(feito.returncode, 3)
        self.assertIn("não é repositório git", feito.stderr)


if __name__ == "__main__":
    unittest.main()
