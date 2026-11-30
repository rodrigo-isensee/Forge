"""CATRACA-ROTULO-SO-AFROUXA (v048 E14.700, DECISÃO DO DONO 30/11 07:04): as ferramentas de controle do dia a dia
(`DIA_A_DIA`) dispensam o rótulo `afrouxa-regra` com o parecer de segurança aprovado e `afrouxa: não`, conferido pelo
forge-check; o núcleo de PROTEGIDOS e o afrouxamento real seguem pedindo o rótulo."""
import contextlib
import io
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_catraca import Repo, catraca  # noqa: E402

RAMO = "pr"


class RotuloSoAfrouxa(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.addCleanup(self.repo.fecha)

    def parecer(self, parecer="aprovado", corpo="afrouxa: não\n", ramo=RAMO, commit=None, data="2026-01-01", nome="ped"):
        """Commita o código e grava, num commit à parte, o parecer de segurança sobre ele (o `commit:` é o do código)."""
        self.repo.commit()
        commit = commit or self.repo.git("rev-parse", "--short", "HEAD").strip()
        self.repo.escreve(f"docs/security/{nome}.md",
                          f"---\ntipo: revisao-seguranca\ncontrato: 1\npedido: ped\nbranch: {ramo}\ncommit: {commit}\n"
                          f"parecer: {parecer}\nrevisor: forge:security-engineer\ndata: {data}\n---\n# parecer\n{corpo}")
        self.repo.commit()

    def protegidos(self, ramo=RAMO):
        return [v for v in catraca.violacoes_das_regras(self.repo.dir, "base", "HEAD", ramo) if catraca.arquivo_da_violacao(v)]

    def muda(self, *rels):
        for rel in rels:
            self.repo.escreve(rel, "x = 'mudou'\n")

    def test_dia_a_dia_com_parecer_que_nao_afrouxa_passa_sem_rotulo(self):
        for rel in catraca.DIA_A_DIA:
            with self.subTest(rel):
                self.setUp()
                self.muda(rel)
                self.parecer()
                self.assertEqual(self.protegidos(), [])

    def test_dia_a_dia_sem_parecer_ou_sem_ramo_pede_o_rotulo(self):
        self.muda("hooks/conformidade.py")
        self.repo.commit()
        self.assertEqual(len(self.protegidos()), 1)
        self.parecer()
        self.assertEqual(len(self.protegidos(ramo="")), 1)
        self.assertEqual(len(self.protegidos(ramo="outra")), 1)

    def test_parecer_de_seguranca_de_outra_branch_nao_vale(self):
        """O pedido é da branch pelo review; o parecer de segurança dele que não afrouxa é de outra branch."""
        self.muda("hooks/conformidade.py")
        self.parecer(ramo="outra")
        self.repo.escreve("docs/reviews/ped.md", "---\ntipo: review\ncontrato: 1\npedido: ped\nbranch: pr\ncommit: abcdef1\n"
                                                 "parecer: aprovado\nrevisor: forge:tech-lead\ndata: 2026-01-01\n---\n# parecer\n")
        self.repo.commit()
        self.assertEqual(len(self.protegidos()), 1)

    def test_parecer_que_afrouxa_ou_sem_a_linha_pede_o_rotulo(self):
        for corpo in ("afrouxa: sim\n", "", "afrouxa: não\nafrouxa: sim\n", "afrouxa: não sei\n"):
            with self.subTest(corpo=corpo):
                self.setUp()
                self.muda("hooks/conformidade.py")
                self.parecer(corpo=corpo)
                self.assertEqual(len(self.protegidos()), 1)

    def test_parecer_reprovado_ou_de_forma_invalida_pede_o_rotulo(self):
        for kw in ({"parecer": "reprovado"}, {"commit": "naoehash"}):
            with self.subTest(**kw):
                self.setUp()
                self.muda("bin/forge_tamanho.py")
                self.parecer(**kw)
                self.assertEqual(len(self.protegidos()), 1)

    def test_vale_so_o_ultimo_parecer_de_seguranca(self):
        self.muda("hooks/conformidade.py")
        self.parecer(nome="ped-1")
        self.parecer(corpo="afrouxa: sim\n", data="2026-01-02", nome="ped-2")
        self.assertEqual(len(self.protegidos()), 1)

    def test_codigo_mudado_depois_do_parecer_pede_o_rotulo(self):
        self.muda("hooks/conformidade.py")
        self.parecer()
        self.repo.escreve("hooks/conformidade.py", "x = 'mudou de novo'\n")
        self.repo.commit()
        self.assertEqual(len(self.protegidos()), 1)

    def test_nucleo_pede_o_rotulo_mesmo_com_o_parecer(self):
        self.muda("hooks/conformidade.py", "bin/forge-check", "hooks/_comum.py")
        self.parecer()
        achadas = self.protegidos()
        self.assertEqual(sorted(map(catraca.arquivo_da_violacao, achadas)), ["bin/forge-check", "hooks/_comum.py"])

    def test_afrouxamento_real_pede_o_rotulo_mesmo_com_o_parecer(self):
        """O parecer só dispensa o critério pelo caminho; o teste que some segue barrando (regra_testes)."""
        self.muda("hooks/conformidade.py")
        self.repo.escreve("tests/test_x.py", "import unittest\nclass T(unittest.TestCase):\n    def test_a(self): pass\n")
        self.parecer()
        self.assertEqual(self.protegidos(), [])
        self.assertTrue(catraca.violacoes_das_regras(self.repo.dir, "base", "HEAD", RAMO))

    def test_linha_de_comando_usa_o_ramo(self):
        """O modo regras passa o `--ramo` à regra; sem ele e sem token, a branch fica desconhecida e o rótulo segue pedido."""
        self.muda("hooks/conformidade.py")
        self.parecer()
        env = {k: os.environ[k] for k in ("PATH", "HOME", "LANG") if k in os.environ}
        base = [sys.executable, "-I", str(Path(catraca.__file__)), "--raiz", str(self.repo.dir), "--base", "base", "--modo", "regras"]
        for extra, rc in ((["--ramo", RAMO], 0), ([], 1)):
            with self.subTest(extra=extra):
                r = subprocess.run(base + extra, capture_output=True, text=True, env=env, timeout=120)
                self.assertEqual(r.returncode, rc, r.stdout + r.stderr)

    def regras_com_ramo_da_api(self):
        """Roda o modo regras sem `--ramo`, com a branch do PR lida pela API (falsa); devolve (rc, chamadas à API)."""
        argv = ["--raiz", str(self.repo.dir), "--base", "base", "--modo", "regras"]
        with mock.patch.object(catraca, "ramo_do_pr", return_value=RAMO) as api, \
                mock.patch.object(catraca, "listar_valores_para_conferir"), contextlib.redirect_stdout(io.StringIO()):
            return catraca.main(argv), api.call_count

    def test_branch_do_pr_lida_da_api_so_com_mudanca_no_dia_a_dia(self):
        """Sem `--ramo`, a branch do PR vem da API, e só quando a dispensa pode valer (no CI, nenhuma chamada a mais)."""
        self.muda("hooks/conformidade.py")
        self.parecer()
        self.assertEqual(self.regras_com_ramo_da_api(), (0, 1))
        self.setUp()
        self.muda("tests/neutralidade.py")
        self.parecer()
        self.assertEqual(self.regras_com_ramo_da_api(), (1, 0))

    def test_dia_a_dia_fora_de_monotonicas(self):
        """Item novo em DIA_A_DIA dispensa o rótulo: nunca é acréscimo inerte (S2)."""
        self.assertNotIn("DIA_A_DIA", catraca.MONOTONICAS)


if __name__ == "__main__":
    unittest.main()
