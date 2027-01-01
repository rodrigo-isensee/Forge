"""FECHAR-DEFEITOS-TRIADOS, último corte (v052 E900.1583): o `bin/forge-fechar` mostra a causa da recusa e não imprime texto cru.

Reaproveita os ambientes de `test_fechar` e vizinhos (repositório temporário, `gh`, `git` e `forge-check` falsos); o aviso da suíte sai do
`bin/forge-check` de verdade, carregado como módulo.
"""
import contextlib
import io
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (os módulos, não as classes: a classe seria coletada de novo aqui)
import test_fechar_diz_o_que_houve as houve  # noqa: E402
import test_fechar_move_cartao as cartao  # noqa: E402
import test_fechar_recomeco_aviso as recomeco  # noqa: E402
import test_fechar_trava_pr as trava_pr  # noqa: E402
from test_pre_envio_brief import fc  # noqa: E402  (o bin/forge-check carregado como módulo)

COBRE = ("bin/forge-fechar",)

# forge-check falso: a 1.ª conferência passa; a do recomeço grava os bytes de $ESTADO/erro no stderr e sai com $ESTADO/rc
CHECK_DO_RECOMECO = ('#!/usr/bin/env bash\necho "forge-check $*" >> "$REGISTRO"\n[ "$1" = pr ] || exit 0\necho x >> "$ESTADO/prs"\n'
                     '[ "$(wc -l < "$ESTADO/prs")" -gt 1 ] || exit 0\ncat "$ESTADO/erro" >&2\nexit "$(cat "$ESTADO/rc")"\n')
MOTIVO = "docs/reviews/p1.md: parecer reprovado, com a explicação"


class RecusaNoRecomeco(base.AmbienteFechar, unittest.TestCase):
    """F8: a recusa do forge-check pr no recomeço do 2b chega inteira a quem lê, e só o aviso da suíte é trocado."""
    base_anda = recomeco.RecomecoSemAviso.base_anda

    def no_recomeco(self, erro, rc, **extra):
        (self.tmp / "check").write_text(CHECK_DO_RECOMECO, encoding="utf-8")
        (self.estado / "erro").write_bytes(erro)
        (self.estado / "rc").write_text(str(rc))
        self.base_anda()
        r = subprocess.run(["bash", str(base.SCRIPT), "p1", "--ref", "melhoria/x"], cwd=self.proj, env=dict(self.env, **extra),
                           capture_output=True, timeout=60)
        self.assertEqual(sum(c.startswith("forge-check pr p1") for c in self.chamadas()), 2, r.stderr)  # houve o recomeço
        return r.returncode, r.stderr.decode("utf-8", "replace")

    def test_recusa_com_nul_ou_byte_invalido_mostra_a_explicacao(self):
        # o byte inválido só é binário para o grep num locale UTF-8, e ali só a linha dele some: a asserção do `depois` é a que o pega
        for nome, lixo, ambiente in (("nul", b"antes\0depois\n", {}), ("byte invalido", b"antes\xffdepois\n", {"LC_ALL": "C.UTF-8"})):
            with self.subTest(nome):
                self.setUp()
                rc, erro = self.no_recomeco(lixo + f"{recomeco.AVISO}\n{MOTIVO}\n".encode(), 1, **ambiente)
                self.assertEqual(rc, 1, erro)
                self.assertIn("depois\n", erro)
                self.assertIn(f"{MOTIVO}\n", erro)
                self.assertNotIn(recomeco.AVISO, erro)
                self.assertEqual(erro.count(recomeco.HEAD_NOVO), 1, erro)
                self.assertIn("parou no passo 1: forge-check pr acusou violação", erro)
                self.assertFalse([c for c in self.chamadas() if c.startswith("gh pr merge")])

    def test_recusa_que_cita_a_suite_sem_ser_o_aviso_nao_e_escondida(self):
        recusa = recomeco.AVISO.removeprefix("aviso: ")
        rc, erro = self.no_recomeco(f"{recusa}\n".encode(), 1)
        self.assertEqual(rc, 1, erro)
        self.assertIn(f"{recusa}\n", erro)
        self.assertNotIn(recomeco.HEAD_NOVO, erro)

    def test_o_aviso_que_o_forge_check_imprime_hoje_e_o_trocado(self):
        escrito = io.StringIO()
        with mock.patch.multiple(fc, e_o_forge=lambda raiz: True, leu_o_ci=lambda *a: False, leu_o_ci_via=lambda *a: False,
                                 cobra_a_linha_do_ci=lambda *a: False, falta_na_prova=lambda *a: "sem a linha"), \
                contextlib.redirect_stderr(escrito):
            self.assertEqual(fc.suite_do_parecer(self.proj, "x", "origin/develop", "melhoria/x", "docs/reviews/p1.md", {}, "", "R-REVIEW", True, {}), [])
        aviso = escrito.getvalue()
        self.assertEqual(aviso.count("\n"), 1, aviso)
        rc, erro = self.no_recomeco(aviso.encode(), 0)
        self.assertEqual(rc, 0, erro)
        self.assertNotIn(aviso, erro)
        self.assertEqual(erro.count(recomeco.HEAD_NOVO), 1, erro)

    def test_saida_do_filho_nao_vai_ao_arquivo_que_vem_do_ambiente(self):
        for nome in ("saida_em_fundo", "erro_em_fundo"):
            with self.subTest(nome):
                self.setUp()
                alheio = self.tmp / "alheio"
                rc, erro = self.no_recomeco(b"", 0, **{nome: str(alheio)})
                self.assertEqual(rc, 0, erro)
                self.assertFalse(alheio.exists(), "o filho escreveu no arquivo que veio do ambiente")


class ColunaImpressa(unittest.TestCase):
    """F9: a coluna lida do quadro sai escapada, no ensaio e depois do movimento; a coluna comum sai como sempre."""
    M = cartao.Teste
    setUp, tearDown, git, fechar, chamadas, movimentos = M.setUp, M.tearDown, M.git, M.fechar, M.chamadas, M.movimentos
    CRUA = "Em \x1b[31m\x07\x9b2J curso $(touch INJETADO)"

    def com_coluna(self, coluna, *args):
        texto = cartao.KANBAN.replace("## Em andamento (WIP 1 por agente)", f"## {coluna}")
        self.assertNotEqual(texto, cartao.KANBAN)
        (self.quadro / "KANBAN.md").write_text(texto, encoding="utf-8")
        r = self.fechar("p1", "--ref", "melhoria/x", "--cartao", "K-1", *args)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        return r.stdout, next(ln for ln in r.stdout.splitlines() if ln.startswith("cartão K-1: "))

    def assert_escapada(self, saida, linha):
        for c in "\x1b\x07\x9b":
            self.assertNotIn(c, saida)
        self.assertIn("$'Em \\E[31m\\a", linha)

    def test_ensaio_escapa_a_coluna(self):
        saida, linha = self.com_coluna(self.CRUA, "--dry-run")
        self.assert_escapada(saida, linha)
        self.assertIn("forge-check movimento K-1 --de $'", linha)
        self.assertEqual(self.movimentos(), [])

    def test_ensaio_nao_deixa_comando_solto_na_linha(self):
        _, linha = self.com_coluna("Em $(touch INJETADO)", "--dry-run")
        self.assertIn("--de Em \\$\\(touch INJETADO\\) --para Pronto", linha)

    def test_movimento_feito_escapa_a_coluna_e_passa_a_crua_ao_forge_check(self):
        saida, linha = self.com_coluna(self.CRUA)
        self.assert_escapada(saida, linha)
        self.assertIn(f"--de {self.CRUA} --para Pronto", self.movimentos()[0])

    def test_coluna_comum_sai_como_sempre(self):
        _, linha = self.com_coluna("Em andamento", "--dry-run")
        self.assertIn("--de Em andamento --para Pronto", linha)


class CorrecaoNaRaizPedida(base.AmbienteFechar, unittest.TestCase):
    """I2312-2215 com --raiz-pedidos: a linha corrigida no pedido da pasta pedida não é avisada como parecer sem commit."""
    pedido, roda, AVISO = houve.ParecerCorrigido.pedido, houve.ParecerCorrigido.roda, houve.ParecerCorrigido.AVISO

    def setUp(self):
        super().setUp()
        # C: o commit do parecer, já nesta cópia; X: o blob que ele grava, anotado por engano no lugar do commit
        outra = self.tmp / "outra"
        self.git("worktree", "add", "-q", "--detach", str(outra), "develop")
        (outra / "parecer.md").write_text("parecer\n")
        self.git("add", "parecer.md", cwd=outra)
        self.git("commit", "-q", "-m", "docs(review): c", cwd=outra)
        self.c, self.x = self.git("rev-parse", "HEAD", cwd=outra), self.git("rev-parse", "HEAD:parecer.md", cwd=outra)
        self.git("branch", "parecer/c", self.c)

    def pedido_na_raiz(self, corrigida):
        """O pedido na pasta pedida; o da pasta de controle fica com a situação oposta."""
        raiz, controle = self.tmp / "pasta dos pedidos", self.tmp / ".forge-contrib"
        self.pedido(corrigida)
        raiz.mkdir()
        (controle / "docs").rename(raiz / "docs")
        self.pedido(not corrigida)
        return raiz

    def test_correcao_na_pasta_pedida_cala_o_aviso(self):
        r = self.roda("--raiz-pedidos", str(self.pedido_na_raiz(True)))
        self.assertNotIn(self.AVISO, r.stderr)

    def test_correcao_so_na_pasta_de_controle_nao_vale_para_a_pedida(self):
        r = self.roda("--raiz-pedidos", str(self.pedido_na_raiz(False)))
        self.assertIn(f"{self.AVISO} aqui nem em origin: {self.x}", r.stderr)


# gh embrulhado: na última leitura antes da junção (o estado de merge), roda o $TROCA do teste com a trava em $TRAVA; o resto vai ao gh falso
GH_QUE_TROCA = ('#!/usr/bin/env bash\ncase "$*" in *"--json mergeStateStatus,headRefOid"*) eval "$TROCA" ;; esac\nexec "$GH_REAL" "$@"\n')


class TravaAntesDaJuncao(base.AmbienteFechar, unittest.TestCase):
    """I2312-0211: a sessão relê a trava por PR logo antes da junção e para se ela não for mais a da rodada."""
    trava, base_anda = trava_pr.TravaPorPr.trava, recomeco.RecomecoSemAviso.base_anda
    OUTRA = "rodando 1 nova pid:[0] 1 melhoria/x\n"

    def fecha(self, troca):
        gh = self.tmp / "gh-que-troca"
        gh.write_text(GH_QUE_TROCA, encoding="utf-8")
        gh.chmod(0o755)
        env = dict(self.env, FORGE_GH=str(gh), GH_REAL=self.env["FORGE_GH"], TROCA=troca, TRAVA=str(self.trava()), OUTRA=self.OUTRA)
        r = subprocess.run(["bash", str(base.SCRIPT), "p1", "--ref", "melhoria/x"], cwd=self.proj, env=env, capture_output=True, text=True,
                           timeout=60)
        return r, [c for c in self.chamadas() if c.startswith("gh pr merge")]

    def assert_parou(self, r, merges):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 6: a trava de melhoria/x não é mais a desta rodada", r.stderr)
        self.assertEqual(merges, [])

    def test_trava_de_outra_sessao_ou_apagada_para_sem_juntar(self):
        for nome, troca, fica in (("outra sessão", 'printf %s "$OUTRA" > "$TRAVA"', True), ("apagada", 'mv "$TRAVA" "$TRAVA.fora"', False)):
            with self.subTest(nome):
                self.setUp()
                self.assert_parou(*self.fecha(troca))
                self.assertEqual(self.trava().exists(), fica)
                if fica:
                    self.assertEqual(self.trava().read_text(), self.OUTRA, "a trava da outra sessão foi mexida")

    def test_a_parada_diz_quando_o_pr_ja_saiu_do_rascunho(self):
        for rascunho in ("true", "false"):
            with self.subTest(rascunho=rascunho):
                self.setUp()
                (self.estado / "aberto").write_text("9 develop\n")
                (self.estado / "pre").write_text(f"develop {rascunho}\n")
                r, merges = self.fecha('printf %s "$OUTRA" > "$TRAVA"')
                self.assert_parou(r, merges)
                self.assertEqual("nada foi mesclado; o PR #9 já saiu do rascunho; confira" in r.stderr, rascunho == "true", r.stderr)
                self.assertEqual("gh pr ready melhoria/x" in self.chamadas(), rascunho == "true")

    def test_recomeco_confere_a_trava_da_primeira_rodada(self):
        self.base_anda()
        r, merges = self.fecha(":")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("recomeço a cadeia no head novo", r.stdout)
        self.assertEqual(len(merges), 1)

    def test_recomeco_com_a_trava_de_outra_sessao_para_sem_juntar(self):
        self.base_anda()
        r, merges = self.fecha('printf %s "$OUTRA" > "$TRAVA"')
        self.assertEqual(merges, [], r.stdout)
        self.assertIn("não é mais a desta rodada", r.stderr)
        self.assertEqual(self.trava().read_text(), self.OUTRA)

    def test_pr_ja_juntado_por_outra_sessao_segue_para_a_limpeza(self):
        r, merges = self.fecha('printf %s "$OUTRA" > "$TRAVA"; echo MERGED > "$ESTADO/estado"')
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(merges, [])
        self.assertIn("já consta MERGED por outra sessão", r.stdout)


if __name__ == "__main__":
    unittest.main()
