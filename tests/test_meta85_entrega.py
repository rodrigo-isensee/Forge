"""META85-ENTREGA-COM-MUTANTES (v0478 E34.1): na etapa codigo com código no escopo, o `forge-check entrega` (forma antiga, o PQ do
autor) só passa com os logs da mutação (`--mutantes`) e do pronto (`--pronto`) da stack: `head=<sha40>` do head entregue na 1.ª
linha e `rc=0` na última. Sem código no escopo, ou fora da etapa codigo, nada muda."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import ambiente_limpo, git  # noqa: E402
from test_volta_por_delta import FORGE_CHECK, Repositorio  # noqa: E402
from ambiente_git import remoto_sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401


class ProvasDaEntrega(Repositorio):
    def setUp(self):
        super().setUp()
        self.gravar_pedido()
        self.specs = []  # E14.773: o texto de cada spec commitada, cujo sha256 a linha do forge-mutante traz

    def log(self, nome, texto):
        caminho = self.tmp / nome
        caminho.write_text(texto, encoding="utf-8")
        return caminho

    def verde(self, nome):
        return self.log(nome, f"head={self.head()}\nRan 3 tests\nOK\nrc=0\n")

    def mutacao(self, pedido="p-certo", rev=None, specs=None, antes=""):
        rev = self.head()[:12] if rev is None else rev
        hashes = " ".join(f"spec={hashlib.sha256(t.encode()).hexdigest()}" for t in (self.specs if specs is None else specs))
        return self.log("m.log", f"head={self.head()}\n{antes}forge-mutante: pedido={pedido} rev={rev} {hashes}\nM1 · morreu\nrc=0\n")

    def com_spec(self, pedido="p-certo", nome="p-certo"):
        texto = '{"pedido": "%s", "mutantes": [], "nome": "%s"}\n' % (pedido, nome)
        self.specs.append(texto)
        return self.commitar({"src/app.py": f"x = {len(self.specs)}\n", f"tests/mutantes/{nome}.json": texto})

    def volta(self):
        """E14.773: a spec e o código na entrega conferida c1; a volta só muda código."""
        c1 = self.com_spec()
        self.gravar_pedido([c1])
        self.commitar({"src/app.py": "x = 2\n"})
        return c1

    def entregar(self, *provas, etapa="codigo"):
        return self.check("entrega", self.pedido, "--branch", "melhoria/x", "--base", "develop", "--base-sha", self.base,
                          "--etapa", etapa, *provas)

    def pendentes(self, saida):
        return [l for l in saida.splitlines() if l.startswith("pendente: entrega de código sem a prova de")]

    def test_codigo_com_as_duas_provas_verdes_passa(self):
        self.commitar({"src/app.py": "x = 1\n"})
        rc, saida = self.entregar("--mutantes", self.verde("m.log"), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"prova: mutação verde no head {self.head()[:7]}", saida)
        self.assertIn(f"prova: pronto verde no head {self.head()[:7]}", saida)

    def test_codigo_sem_provas_reprova_as_duas(self):
        self.commitar({"src/app.py": "x = 1\n"})
        rc, saida = self.entregar()
        self.assertEqual(rc, 1, saida)
        self.assertEqual(len(self.pendentes(saida)), 2, saida)
        self.assertIn("(--mutantes <log>: sem log)", saida)
        self.assertIn("(--pronto <log>: sem log)", saida)

    def test_so_o_pronto_faltando_continua_barrado(self):
        self.commitar({"src/app.py": "x = 1\n"})
        rc, saida = self.entregar("--mutantes", self.verde("m.log"))
        self.assertEqual(rc, 1, saida)
        self.assertEqual(self.pendentes(saida), [l for l in self.pendentes(saida) if "de pronto" in l], saida)
        self.assertEqual(len(self.pendentes(saida)), 1, saida)

    def test_mutante_vivo_rc_1_reprova(self):
        self.commitar({"src/app.py": "x = 1\n"})
        vivo = self.log("m.log", f"head={self.head()}\nM1 sobreviveu\nrc=1\n")
        rc, saida = self.entregar("--mutantes", vivo, "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("(--mutantes <log>: a última linha não é rc=0)", saida)

    def test_log_de_outro_head_reprova(self):
        antigo = self.verde("m.log")  # o log do head anterior não prova o novo
        self.commitar({"src/app.py": "x = 1\n"})
        rc, saida = self.entregar("--mutantes", antigo, "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("(--mutantes <log>: a 1.ª linha não é o head entregue (head=<sha40>))", saida)

    def test_log_vazio_reprova(self):
        self.commitar({"src/app.py": "x = 1\n"})
        rc, saida = self.entregar("--mutantes", self.log("m.log", "\n\n"), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("(--mutantes <log>: a 1.ª linha não é o head entregue", saida)

    def test_linhas_vazias_nas_pontas_nao_contam(self):
        self.commitar({"src/app.py": "x = 1\n"})
        com_brancos = self.log("m.log", f"\n  \nhead={self.head()}\nOK\nrc=0\n\n\n")
        rc, saida = self.entregar("--mutantes", com_brancos, "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 0, saida)

    def test_log_ausente_reprova(self):
        self.commitar({"src/app.py": "x = 1\n"})
        rc, saida = self.entregar("--mutantes", self.tmp / "nao-existe.log", "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("(--mutantes <log>: log ilegível)", saida)

    def test_log_acima_do_teto_reprova(self):
        self.commitar({"src/app.py": "x = 1\n"})
        grande = self.log("m.log", f"head={self.head()}\n" + "x" * (8 * 1024 * 1024) + "\nrc=0\n")
        rc, saida = self.entregar("--mutantes", grande, "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("(--mutantes <log>: log maior que o teto)", saida)

    def test_mutacao_do_pedido_e_do_head_certos_passa(self):  # E14.728
        self.com_spec()
        rc, saida = self.entregar("--mutantes", self.mutacao(), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 0, saida)

    def test_mutacao_de_outro_pedido_com_head_colado_reprova(self):  # E14.728: o caso do PR 1051
        self.com_spec()
        rc, saida = self.entregar("--mutantes", self.mutacao(pedido="outro-pedido"), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("a linha do forge-mutante é de outro pedido (pedido=outro-pedido", saida)

    def test_mutacao_de_outro_rev_reprova(self):  # E14.728
        self.com_spec()
        rc, saida = self.entregar("--mutantes", self.mutacao(rev="968a3c9d0000"), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("a linha do forge-mutante é de outro head (rev=968a3c9d0000)", saida)

    def test_spec_no_diff_sem_a_linha_do_mutante_reprova(self):  # E14.728
        self.com_spec()
        rc, saida = self.entregar("--mutantes", self.verde("m.log"), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("sem a linha `forge-mutante: pedido= rev=` da spec do diff (p-certo)", saida)

    def test_linha_do_mutante_sem_spec_no_diff_reprova(self):  # E14.728: a spec de outro PR não prova este
        self.commitar({"src/app.py": "x = 1\n"})
        rc, saida = self.entregar("--mutantes", self.mutacao(), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("a linha do forge-mutante é de outro pedido (pedido=p-certo", saida)

    def test_spec_ilegivel_nao_conta(self):  # E14.728
        self.commitar({"src/app.py": "x = 1\n", "tests/mutantes/p-certo.json": "{nao e json"})
        rc, saida = self.entregar("--mutantes", self.mutacao(), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("de outro pedido", saida)

    def test_spec_que_nao_e_objeto_nao_conta(self):  # E14.728
        self.commitar({"src/app.py": "x = 1\n", "tests/mutantes/p-certo.json": '["p-certo"]\n'})
        rc, saida = self.entregar("--mutantes", self.mutacao(), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("de outro pedido", saida)

    def test_volta_le_as_specs_da_branch_inteira(self):  # E14.773 (review S1, segurança S1)
        """Review S1: arnês de test_meta85_entrega: spec p-certo e código em c1 (conferida), depois só código; `entrega --desde c1 --mutantes` com `forge-mutante: pedido=p-certo rev=<head12>`.
        Segurança S1: volta: spec p-certo e código no commit conferido c1, depois só código; `entrega --desde c1 --mutantes` com `forge-mutante: pedido=p-certo rev=<head12>`."""
        c1 = self.volta()
        rc, saida = self.entregar("--mutantes", self.mutacao(), "--pronto", self.verde("p.log"), "--desde", c1)
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"prova: mutação verde no head {self.head()[:7]}", saida)

    def test_volta_sem_a_linha_do_mutante_reprova(self):  # E14.773 (segurança S2)
        """Segurança S2: mesma volta de S1, `--mutantes` com só `head=<head>` e `rc=0` (linha do forge-mutante apagada)."""
        c1 = self.volta()
        rc, saida = self.entregar("--mutantes", self.verde("m.log"), "--pronto", self.verde("p.log"), "--desde", c1)
        self.assertEqual(rc, 1, saida)
        self.assertIn("sem a linha `forge-mutante: pedido= rev=` da spec do diff (p-certo)", saida)

    def test_rodada_parcial_por_ids_reprova(self):  # E14.773 (segurança A2)
        self.com_spec()
        rc, saida = self.entregar("--mutantes", self.mutacao(antes="só os ids: M1\n"), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("(--mutantes <log>: rodada parcial (`só os ids:`)", saida)

    def spec_com(self, mutantes, pedido="p-certo"):
        """E900.1720: commita a spec com os `mutantes` e devolve a linha `forge-mutante:` da rodada dela no head novo."""
        texto = json.dumps({"pedido": pedido, "mutantes": mutantes})
        self.commitar({"src/app.py": f"x = '{pedido}'\n", f"tests/mutantes/{pedido}.json": texto})
        return lambda: f"forge-mutante: pedido={pedido} rev={self.head()[:12]} spec={hashlib.sha256(texto.encode()).hexdigest()}\n"

    def entregar_mutacao(self, corpo):
        log = self.log("m.log", f"head={self.head()}\nbranch=melhoria/x\n{corpo}rc=0\n")
        return self.entregar("--mutantes", log, "--pronto", self.verde("p.log"))

    def test_cada_id_da_spec_com_a_linha_de_resultado_passa(self):  # E900.1720: as quatro formas que o forge-mutante grava
        linha = self.spec_com([{"id": i} for i in ("M1", "M-2", "m_3", "M4")])
        rc, saida = self.entregar_mutacao(
            linha() + "M1 · morreu · src/app.py:1\nM-2 · morreu · src/app.py:1 (par com src/app.py:2) · (erro) caiu\n"
            "m_3 · equivalente · src/app.py:1\nequivalente: M4 · a troca não muda o resultado\n")
        self.assertEqual(rc, 0, saida)

    def test_id_da_spec_sem_a_linha_de_resultado_reprova(self):  # E900.1720
        linha = self.spec_com([{"id": "M1"}, {"id": "M2"}])
        m1 = "M1 · morreu · src/app.py:1\n"
        for caso, resto in (("sem linha", ""), ("outro id", "M21 · morreu · src/app.py:1\n"),
                            ("outra classe", "M2 · inválido · src/app.py · morreu · \n"),
                            ("citado na justificativa", "equivalente: M1 · o M2 · morreu · também\n")):
            with self.subTest(caso):
                rc, saida = self.entregar_mutacao(linha() + m1 + resto)
                self.assertEqual(rc, 1, saida)
                self.assertIn("(--mutantes <log>: falta a linha de resultado do mutante na rodada da spec "
                              "(M2 de tests/mutantes/p-certo.json))", saida)

    def test_o_mesmo_id_vale_so_na_rodada_da_sua_spec(self):  # E900.1720
        certo, alheio = self.spec_com([{"id": "M1"}]), self.spec_com([{"id": "M1"}], pedido="alheio")
        m1 = "M1 · morreu · src/app.py:1\n"
        rc, saida = self.entregar_mutacao(certo() + m1 + alheio())
        self.assertEqual(rc, 1, saida)
        self.assertIn("(M1 de tests/mutantes/alheio.json)", saida)
        rc, saida = self.entregar_mutacao(certo() + m1 + alheio() + m1)
        self.assertEqual(rc, 0, saida)

    def test_spec_com_mutantes_fora_do_formato_reprova_sem_erro(self):  # E900.1720
        for caso, mutantes in (("sem id", [{}]), ("texto", ["M1"]), ("nulo", None)):
            with self.subTest(caso):
                linha = self.spec_com(mutantes)
                rc, saida = self.entregar_mutacao(linha() + "M1 · morreu · src/app.py:1\n")
                self.assertEqual(rc, 1, saida)
                self.assertIn("(id ilegível de tests/mutantes/p-certo.json)", saida)

    def test_outra_spec_do_mesmo_pedido_sem_rodada_reprova(self):  # E14.773 (segurança A2)
        self.com_spec()
        self.com_spec(nome="p-certo-2")
        rc, saida = self.entregar("--mutantes", self.mutacao(specs=self.specs[:1]), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("sem a rodada da spec no head (spec=<sha256> de tests/mutantes/p-certo-2.json)", saida)

    def test_so_a_spec_alheia_tocada_reprova(self):  # E14.773 (segurança A2): a rodada só da spec de outro pedido não prova a do pedido
        self.com_spec()
        self.com_spec(pedido="alheio", nome="alheia")
        rc, saida = self.entregar("--mutantes", self.mutacao(pedido="alheio", specs=self.specs[1:]), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("sem a rodada da spec no head (spec=<sha256> de tests/mutantes/p-certo.json)", saida)

    def test_spec_rodada_em_outra_versao_reprova(self):  # E14.773: o sha256 é o do blob no head, não o de uma versão anterior
        self.com_spec()
        antiga = self.specs[0]
        self.specs[0] = antiga.replace("}", ', "versao": 2}')
        self.commitar({"tests/mutantes/p-certo.json": self.specs[0]})
        rc, saida = self.entregar("--mutantes", self.mutacao(specs=[antiga]), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("sem a rodada da spec no head (spec=<sha256> de tests/mutantes/p-certo.json)", saida)

    def test_todas_as_specs_da_branch_rodadas_em_duas_linhas_passam(self):  # E14.773: specs de pedidos diferentes rodam em chamadas separadas
        self.com_spec()
        self.com_spec(pedido="alheio", nome="alheia")
        duas = self.mutacao(pedido="alheio", specs=self.specs[1:]).read_text(encoding="utf-8")
        primeira = f"forge-mutante: pedido=p-certo rev={self.head()[:12]} spec={hashlib.sha256(self.specs[0].encode()).hexdigest()}\n"
        log = self.log("m2.log", duas.replace("rc=0\n", primeira + "M1 · morreu\nrc=0\n"))
        rc, saida = self.entregar("--mutantes", log, "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 0, saida)

    def herdar_da_develop(self, alterar_por_cima=False):
        """I-212: a develop do `origin` ganha a spec de um PR já integrado depois do Base-sha, e a branch a traz por merge."""
        git("init", "-q", "--bare", str(self.tmp / "origem.git"), cwd=self.tmp)
        remoto_sem_manutencao(self.tmp / "origem.git")
        git("remote", "add", "origin", str(self.tmp / "origem.git"), cwd=self.repo)
        git("switch", "-q", "develop", cwd=self.repo)
        self.commitar({"src/outro.py": "y = 1\n", "tests/mutantes/integrado.json": '{"pedido": "integrado", "mutantes": []}\n'})
        git("push", "-q", "origin", "develop", cwd=self.repo)
        git("fetch", "-q", "origin", cwd=self.repo)
        git("switch", "-q", "melhoria/x", cwd=self.repo)
        git("merge", "-q", "--no-edit", "origin/develop", cwd=self.repo)
        if alterar_por_cima:
            self.commitar({"tests/mutantes/integrado.json": '{"pedido": "integrado", "mutantes": [], "mudada": 1}\n'})

    def test_spec_de_pr_ja_integrado_pelo_merge_da_develop_nao_e_cobrada(self):  # I-212
        self.com_spec()
        self.herdar_da_develop()
        rc, saida = self.entregar("--mutantes", self.mutacao(), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 0, saida)
        self.assertIn(f"prova: mutação verde no head {self.head()[:7]}", saida)

    def test_spec_herdada_mudada_por_cima_segue_cobrada(self):  # I-212: o que o autor muda sobre a base continua da entrega
        self.com_spec()
        self.herdar_da_develop(alterar_por_cima=True)
        rc, saida = self.entregar("--mutantes", self.mutacao(), "--pronto", self.verde("p.log"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("sem a rodada da spec no head (spec=<sha256> de tests/mutantes/integrado.json)", saida)

    def test_pronto_sem_testes_rodados_reprova(self):  # E14.728
        self.commitar({"src/app.py": "x = 1\n"})
        rc, saida = self.entregar("--mutantes", self.verde("m.log"), "--pronto", self.log("p.log", f"head={self.head()}\nOK\nrc=0\n"))
        self.assertEqual(rc, 1, saida)
        self.assertIn("(--pronto <log>: nenhum teste rodado no log", saida)

    def test_pronto_que_diz_suite_nao_roda_reprova(self):  # E14.728
        self.commitar({"src/app.py": "x = 1\n"})
        leve = self.log("p.log", f"head={self.head()}\npre-push: envio leve: sem testes locais; a bateria roda no CI\nRan 3 tests\nrc=0\n")
        rc, saida = self.entregar("--mutantes", self.verde("m.log"), "--pronto", leve)
        self.assertEqual(rc, 1, saida)
        self.assertIn("(--pronto <log>: a suíte não rodou", saida)

    def test_pronto_com_passed_do_pytest_passa(self):  # E14.728
        self.commitar({"src/app.py": "x = 1\n"})
        rc, saida = self.entregar("--mutantes", self.verde("m.log"), "--pronto", self.log("p.log", f"head={self.head()}\n=== 4 passed in 0.1s ===\nrc=0\n"))
        self.assertEqual(rc, 0, saida)

    def test_sem_codigo_no_escopo_nao_cobra(self):
        self.commitar({"docs/guia.md": "# guia\n", "tests/test_app.py": "x = 1\n"})
        rc, saida = self.entregar()
        self.assertEqual(rc, 0, saida)
        self.assertEqual(self.pendentes(saida), [], saida)

    def test_fora_da_etapa_codigo_nao_cobra(self):
        self.commitar({"src/app.py": "x = 1\n"})
        rc, saida = self.entregar(etapa="review")
        self.assertEqual(self.pendentes(saida), [], saida)

    def test_forma_nova_recusa_as_opcoes(self):
        r = subprocess.run([sys.executable, FORGE_CHECK, "--raiz", str(self.repo), "entrega", "--pedido", "p1", "--branch", "melhoria/x",
                            "--etapa", "codigo", "--mutantes", "m.log"], env=dict(ambiente_limpo(), HOME=str(self.home)),
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("--mutantes e --pronto", r.stderr)


if __name__ == "__main__":
    import unittest
    unittest.main()
