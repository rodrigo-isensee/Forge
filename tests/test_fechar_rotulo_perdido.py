"""I-013 (v049 E1.250): o forge-fechar não invalida nem espera à toa o rótulo afrouxa-regra.

FECHAR-2B-SEM-ROTULO-PERDIDO: com o rótulo já no PR aberto, o passo 2b não envia o merge da base (o head novo o invalidaria na catraca); para.
FECHAR-ROTULO-PERDIDO-PARA: sem --esperar-rotulo, a catraca que espera o rótulo sem nada dela rodando para o passo 4 na hora, sem gastar o --espera
(com a opção, a parada retomável de código 6: test_fechar_espera_rotulo_para).

Reaproveita o ambiente de `test_fechar_base_andou.Teste` (repositório temporário, `gh`, `git` e `forge-check` falsos).
"""
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_base_andou as andou  # noqa: E402

FALTA = "catraca (conferência verde, falta rótulo)"


class Ambiente(unittest.TestCase):
    """Só o ambiente de `andou.Teste` (sem herdar a classe: os testes dela seriam coletados de novo aqui)."""
    setUp, tearDown, git, fechar = andou.Teste.setUp, andou.Teste.tearDown, andou.Teste.git, andou.Teste.fechar
    criacoes, merges, chamadas, base_anda = andou.Teste.criacoes, andou.Teste.merges, andou.Teste.chamadas, andou.Teste.base_anda


class RotuloNo2b(Ambiente):
    def test_rotulo_no_pr_aberto_para_o_2b_sem_enviar_o_merge(self):
        antigo = self.git("rev-parse", "melhoria/x")
        (self.estado / "aberto").write_text("7 develop\n")
        (self.estado / "rotulos").write_text("afrouxa-regra\n")
        self.base_anda({"outro.md": "x\n"})
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2b: a base andou 1 commit sem conflito com melhoria/x, mas o PR aberto já tem o rótulo afrouxa-regra", r.stderr)
        self.assertIn("junta pelo GitHub", r.stderr)  # sem arquivo em comum (E1.544); com ele, o --esperar-rotulo: test_fechar_2b_head_rotulo
        self.assertIn(antigo, self.git("ls-remote", "origin", "refs/heads/melhoria/x"))
        self.assertEqual((self.criacoes(), self.merges()), ([], []))

    def test_sem_o_rotulo_o_2b_traz_a_base_como_antes(self):
        (self.estado / "aberto").write_text("7 develop\n")
        (self.estado / "rotulos").write_text("outro\n")
        self.base_anda({"outro.md": "x\n"})
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("trago a base por merge (H4)", r.stdout)

    def test_pr_de_fork_ou_de_outra_base_na_frente_para_o_2b_sem_enviar(self):
        # sonda S1 da segurança (b2d0c01): o PR alheio sem rótulo vem antes do próprio, que tem o afrouxa-regra
        antigo = self.git("rev-parse", "melhoria/x")
        casos = {"fork": f"8 OPEN develop {antigo} true\n", "outra base": f"8 OPEN main {antigo} false\n"}
        self.base_anda({"outro.md": "x\n"})
        for nome, alheio in casos.items():
            with self.subTest(caso=nome):
                (self.estado / "lista_extra").write_text(alheio + f"7 OPEN develop {antigo} false\n")
                (self.estado / "rotulos_7").write_text("afrouxa-regra\n")
                r = self.fechar("p1", "--ref", "melhoria/x")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("parou no passo 2b: a base andou 1 commit sem conflito com melhoria/x, mas melhoria/x tem mais de um PR aberto", r.stderr)
                self.assertIn(antigo, self.git("ls-remote", "origin", "refs/heads/melhoria/x"))
                self.assertEqual((self.criacoes(), self.merges()), ([], []))

    def test_leitura_dos_rotulos_que_falha_para_o_2b(self):
        antigo = self.git("rev-parse", "melhoria/x")
        (self.estado / "aberto").write_text("7 develop\n")
        (self.estado / "falha_leitura").write_text("1")
        self.base_anda({"outro.md": "x\n"})
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2b: não consegui ler os rótulos do PR #7", r.stderr)
        self.assertIn(antigo, self.git("ls-remote", "origin", "refs/heads/melhoria/x"))


class RotuloNoDryRun(Ambiente):
    """FECHAR-DRYRUN-DIVERGE-DO-REAL (v049 E1.420, PR 1198): o ensaio lê o PR e o rótulo e para no 2b onde a rodada real para."""
    def test_dry_run_com_rotulo_e_base_andada_para_como_o_real(self):
        antigo = self.git("rev-parse", "melhoria/x")
        (self.estado / "aberto").write_text("7 develop\n")
        (self.estado / "rotulos").write_text("afrouxa-regra\n")
        self.base_anda({"outro.md": "x\n"})
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2b: a base andou 1 commit sem conflito com melhoria/x, mas o PR aberto já tem o rótulo afrouxa-regra", r.stderr)
        self.assertNotIn("faz o merge da base", r.stdout)
        self.assertIn(antigo, self.git("ls-remote", "origin", "refs/heads/melhoria/x"))
        self.assertEqual((self.criacoes(), self.merges()), ([], []))

    def test_dry_run_sem_rotulo_descreve_o_2b_e_sai_0(self):
        (self.estado / "aberto").write_text("7 develop\n")
        self.base_anda({"outro.md": "x\n"})
        # fora de melhoria/* o 2b real não traz a base (E8) e não para pelo rótulo: o ensaio também não
        self.git("branch", "fix/y", "melhoria/x")
        self.git("push", "-q", "origin", "fix/y")
        for nome, ref, rotulos in (("sem rótulo", "melhoria/x", "outro\n"), ("fora de melhoria/*", "fix/y", "afrouxa-regra\n")):
            with self.subTest(caso=nome):
                (self.estado / "rotulos").write_text(rotulos)
                r = self.fechar("p1", "--ref", ref, "--dry-run")
                self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
                self.assertIn("[2b]", r.stdout)
                self.assertNotIn("parou no passo 2b", r.stderr)
                self.assertEqual((self.criacoes(), self.merges()), ([], []))

    def test_dry_run_leitura_dos_rotulos_falha_para(self):
        (self.estado / "aberto").write_text("7 develop\n")
        (self.estado / "falha_leitura").write_text("1")
        self.base_anda({"outro.md": "x\n"})
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2b do --dry-run: não conferi o 2b (não consegui ler os rótulos do PR aberto)", r.stderr)
        self.assertNotIn("[2b]", r.stdout)
        self.assertEqual((self.criacoes(), self.merges()), ([], []))

    def test_dry_run_lista_de_prs_que_falha_para(self):
        # sonda S1 do review (3a1483b): dry-run melhoria/x, base andada, falha_lista=9 no gh falso
        # sem a lista, o ensaio não vê o rótulo: sair 0 repõe a divergência com o real
        (self.estado / "aberto").write_text("7 develop\n")
        (self.estado / "rotulos").write_text("afrouxa-regra\n")
        (self.estado / "falha_lista").write_text("9")  # as 3 tentativas do `ler` falham
        self.base_anda({"outro.md": "x\n"})
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2b do --dry-run: não conferi o 2b (não consegui ler os PRs de melhoria/x)", r.stderr)
        self.assertNotIn("[2b]", r.stdout)
        self.assertEqual((self.criacoes(), self.merges()), ([], []))

    def test_dry_run_contagem_da_base_que_falha_para(self):
        # sonda S2 do review (3a1483b): dry-run melhoria/x, base andada, revlist_falha no git falso
        # a contagem que falha não deixa o ensaio seguir sem conferir o 2b
        (self.estado / "aberto").write_text("7 develop\n")
        (self.estado / "revlist_falha").write_text("1")
        self.base_anda({"outro.md": "x\n"})
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2b do --dry-run: não conferi o 2b (não consegui contar os commits da base)", r.stderr)
        self.assertNotIn("[2b]", r.stdout)
        self.assertEqual((self.criacoes(), self.merges()), ([], []))

    # sonda S3 do review (3a1483b): aberto 7 develop mais lista_extra 8 OPEN main, base andada, sem rótulo
    # (espera: dry-run igual ao real, rc 1; hoje o dry-run sai 0). Cortada com o A2 para o PR2 do desenho
    # v049-fechar-dryrun-diverge (Retira do escopo original): o teste dela entra com o PR2, não aqui.


class RotuloPerdidoNo4(Ambiente):
    def checks(self, *linhas):
        (self.estado / "checks").write_text("bateria\tpass\t1m\turl\n" + "".join(f"{l}\n" for l in linhas))

    def test_catraca_parada_no_rotulo_para_na_hora_sem_gastar_a_espera(self):
        self.checks(f"{FALTA}\tpass\t5s\turl", "catraca (conferência)\tpass\t5s\turl")
        inicio = time.monotonic()
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "40", FORGE_FECHAR_INTERVALO="5")
        self.assertLess(time.monotonic() - inicio, 30)
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 4: a catraca espera o rótulo afrouxa-regra do dono", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_status_de_espera_do_rotulo_tambem_para(self):
        self.checks("catraca (espera rótulo)\tpending\t0\turl")
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "40")
        self.assertIn("parou no passo 4: a catraca espera o rótulo", r.stderr)

    def test_catraca_rodando_ou_verde_nao_para_pelo_rotulo(self):
        for linha in ("catraca (conferência)\tpending\t0\turl", "catraca\tpass\t5s\turl"):
            with self.subTest(linha=linha):
                self.registro.write_text("")
                self.checks(f"{FALTA}\tpass\t5s\turl", linha)
                r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
                self.assertNotIn("a catraca espera o rótulo", r.stderr)

    def test_com_esperar_rotulo_a_espera_continua(self):
        # FECHAR-ESPERA-ROTULO-PARA (v049 E1.669): com a opção, a espera continua noutra rodada: a parada é a retomável (código 6), não a do I-013 (código 1)
        self.checks(f"{FALTA}\tpass\t5s\turl")
        (self.estado / "texto").write_text("feat: x\n")
        r = self.fechar("p1", "--ref", "melhoria/x", "--esperar-rotulo", "--espera", "0")
        self.assertEqual(r.returncode, 6, r.stderr + r.stdout)
        self.assertNotIn("a catraca espera o rótulo", r.stderr)


if __name__ == "__main__":
    unittest.main()
