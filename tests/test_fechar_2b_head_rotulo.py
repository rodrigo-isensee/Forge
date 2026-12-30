"""FECHAR-2B-HEAD-NOVO-E-ROTULO-EM-LACO (v049 E1.544): no passo 2b do forge-fechar o head mesclado é sempre um head conferido ou o
fechamento para com aviso, e o PR rotulado sai do 2b com o caminho escrito, sem envio que a base andando repetiria.

(a) sem rótulo, o 2b só traz a base quando o merge não muda o patch (patch-id do diff contra a base igual) e grava a linha
"pareceres de <head conferido> valem para <head novo>"; patch mudado ou comparação que falha param sem enviar.
(b) com o rótulo afrouxa-regra: sem arquivo em comum com o que a base andou, a parada diz que o dono junta pelo GitHub (regra do
Controlador de 05/12 13h12) e não pede envio; com arquivo em comum, lista os arquivos e pede trazer a base uma vez.

Reaproveita o ambiente de `test_fechar_rotulo_perdido.Ambiente` (repositório temporário, `gh`, `git` e `forge-check` falsos).
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar_rotulo_perdido as perdido  # noqa: E402

LINHAS = [f"linha {i}\n" for i in range(1, 21)]
FALHAS = ("falha_merge_base", "falha_diff_tree", "falha_diff_tree_com")


class Ambiente(perdido.Ambiente):
    def texto(self, trocas):
        """O arquivo `c` de 20 linhas com as linhas de `trocas` ({número: texto}) trocadas."""
        return "".join(trocas.get(i, l) for i, l in enumerate(LINHAS, 1))

    def ramo_que_edita_c(self, linha):
        """`c` nasce na develop; melhoria/p, saída dela, troca a `linha` de `c`. Guarda e devolve o head de melhoria/p."""
        self.base_anda({"c": self.texto({})})
        self.git("switch", "-q", "--no-track", "-c", "melhoria/p", "develop")
        (self.proj / "c").write_text(self.texto({linha: "da branch\n"}))
        self.git("add", "--", "c")
        self.git("commit", "-q", "-m", "feat: edita c")
        self.git("push", "-q", "origin", "melhoria/p")
        self.git("switch", "-q", "develop")
        self.antigo = self.git("rev-parse", "melhoria/p")
        return self.antigo

    def head_no_origin(self, ramo):
        return self.git("ls-remote", "origin", f"refs/heads/{ramo}").split()[0]

    def nada_enviado(self):
        self.assertEqual(self.head_no_origin("melhoria/p"), self.antigo)
        self.assertEqual((self.criacoes(), self.merges()), ([], []))

    def falhas(self, casos, ausentes=()):
        """Cada caso (arquivo de estado, conteúdo, trecho esperado) para o 2b sem enviar, abrir nem mesclar; a parada não muda nada."""
        for falha, conteudo, esperado in casos:
            with self.subTest(falha=falha):
                for f in FALHAS:
                    (self.estado / f).unlink(missing_ok=True)
                (self.estado / falha).write_text(conteudo)
                r = self.fechar("p1", "--ref", "melhoria/p")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn(esperado, r.stderr)
                for trecho in ausentes:
                    self.assertNotIn(trecho, r.stderr)
                self.nada_enviado()


class HeadNovoNo2b(Ambiente):
    def test_merge_que_muda_o_patch_para_sem_enviar(self):
        # a base troca a linha 3 e a branch a 5: merge limpo, mas o contexto do diff da branch contra a base muda
        antigo = self.ramo_que_edita_c(5)
        self.base_anda({"c": self.texto({3: "da base\n"})})
        r = self.fechar("p1", "--ref", "melhoria/p")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2b: o merge de origin/develop muda o patch de melhoria/p", r.stderr)
        self.assertIn(f"head conferido {antigo}", r.stderr)
        self.assertNotIn("valem para", r.stdout)
        self.nada_enviado()

    def traz_e_grava_a_linha(self, arquivos):
        antigo = self.ramo_que_edita_c(2)
        self.base_anda(arquivos)
        r = self.fechar("p1", "--ref", "melhoria/p")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        # o head mesclado (o --match-head-commit do merge) é o head novo da linha
        merges = self.merges()
        self.assertEqual(len(merges), 1, merges)
        novo = merges[0].split("--match-head-commit ")[1].split()[0]
        self.assertNotEqual(novo, antigo)
        self.assertIn(f"pareceres de {antigo} valem para {novo} (merge da base sem mudança no patch).", r.stdout)

    def test_mesmo_arquivo_longe_do_patch_traz_e_grava_que_os_pareceres_valem(self):
        self.traz_e_grava_a_linha({"c": self.texto({18: "da base\n"})})  # linhas 2 e 18: o patch contra a base é o mesmo

    def test_outro_arquivo_traz_e_grava_que_os_pareceres_valem(self):
        self.traz_e_grava_a_linha({"outro.md": "x\n"})

    def test_base_que_so_muda_o_recuo_do_contexto_para_sem_enviar(self):
        # FECHAR-PATCHID-VERBATIM (v052 E900.912): a linha 3 é contexto do patch da linha 5; só o recuo dela muda, e o patch já não é o mesmo
        self.ramo_que_edita_c(5)
        self.base_anda({"c": self.texto({3: "    linha 3\n"})})
        r = self.fechar("p1", "--ref", "melhoria/p")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 2b: o merge de origin/develop muda o patch de melhoria/p", r.stderr)
        self.assertNotIn("valem para", r.stdout)
        self.nada_enviado()

    def test_recuo_longe_do_patch_traz_e_grava_que_os_pareceres_valem(self):
        self.traz_e_grava_a_linha({"c": self.texto({18: "    linha 18\n"})})  # fora do contexto da linha 2: o patch é o mesmo

    def test_git_sem_a_opcao_verbatim_para_sem_enviar(self):
        # o git anterior ao 2.39 recusa o `patch-id --verbatim` com 129, e dois ids vazios não podem valer como patch igual
        self.ramo_que_edita_c(2)
        self.base_anda({"outro.md": "x\n"})
        falso = self.tmp / "bin" / "git"
        recusa = 'case "$*" in *"patch-id --verbatim"*) echo "usage: git patch-id [--stable | --unstable]" >&2; exit 129 ;; esac\n'
        inicio, resto = falso.read_text(encoding="utf-8").split("\n", 1)
        falso.write_text(f"{inicio}\n{recusa}{resto}", encoding="utf-8")
        r = self.fechar("p1", "--ref", "melhoria/p")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("usage: git patch-id", r.stderr)
        self.assertIn("parou no passo 2b: não consegui comparar o patch de melhoria/p antes do merge", r.stderr)
        self.assertNotIn("valem para", r.stdout)
        self.nada_enviado()

    def test_leitura_que_falha_para_sem_enviar(self):
        self.ramo_que_edita_c(2)
        self.base_anda({"outro.md": "x\n"})
        base = self.git("rev-parse", "develop")  # só a comparação do patch depois do merge cita a base nova
        self.falhas((("falha_merge_base", "1", "parou no passo 2b: não consegui achar o ponto de partida de melhoria/p na base"),
                     ("falha_diff_tree", "1", "parou no passo 2b: não consegui comparar o patch de melhoria/p antes do merge"),
                     ("falha_diff_tree_com", base, "parou no passo 2b: não consegui comparar o patch de melhoria/p depois do merge")))


class RotuloNo2b(Ambiente):
    def com_rotulo(self):
        (self.estado / "aberto").write_text("7 develop\n")
        (self.estado / "rotulos").write_text("afrouxa-regra\n")

    def test_sem_arquivo_em_comum_diz_que_o_dono_junta_e_nao_pede_envio(self):
        self.ramo_que_edita_c(2)
        self.com_rotulo()
        self.base_anda({"outro.md": "x\n"})
        for extra in ((), ("--dry-run",)):
            with self.subTest(modo=extra or "real"):
                r = self.fechar("p1", "--ref", "melhoria/p", *extra)
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("nenhum arquivo em comum com o que a base andou: não traga a base nem envie nada", r.stderr)
                self.assertIn("avise o número dele ao dono, que o junta pelo GitHub", r.stderr)
                self.assertNotIn("git push origin", r.stderr)
                self.nada_enviado()

    def test_com_arquivo_em_comum_lista_e_pede_trazer_a_base(self):
        self.ramo_que_edita_c(2)
        self.com_rotulo()
        self.base_anda({"c": self.texto({18: "da base\n"}), "outro.md": "x\n"})
        for extra in ((), ("--dry-run",)):
            with self.subTest(modo=extra or "real"):
                r = self.fechar("p1", "--ref", "melhoria/p", *extra)
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("rótulo afrouxa-regra e arquivo em comum com o que a base andou (c):", r.stderr)
                self.assertIn("git push origin melhoria/p", r.stderr)
                self.assertIn("--esperar-rotulo", r.stderr)
                self.nada_enviado()

    def test_comparacao_dos_arquivos_que_falha_para(self):
        self.ramo_que_edita_c(2)
        self.com_rotulo()
        self.base_anda({"outro.md": "x\n"})
        base = self.git("rev-parse", "develop")  # só a segunda leitura (base contra o merge) cita a base nova
        esperado = "parou no passo 2b: não consegui comparar os arquivos de melhoria/p com os que a base andou"
        # a leitura que falha não cai no caminho sem arquivo em comum nem segue para o merge da base
        self.falhas((("falha_diff_tree", "1", esperado), ("falha_diff_tree_com", base, esperado)),
                    ausentes=("junta pelo GitHub", "comparar o patch"))


if __name__ == "__main__":
    unittest.main()
