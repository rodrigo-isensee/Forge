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
import test_fechar_recomeco_aviso as recomeco  # noqa: E402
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
        for nome, lixo in (("nul", b"antes\0depois\n"), ("byte invalido", b"antes\xffdepois\n")):
            with self.subTest(nome):
                self.setUp()
                rc, erro = self.no_recomeco(lixo + f"{recomeco.AVISO}\n{MOTIVO}\n".encode(), 1)
                self.assertEqual(rc, 1, erro)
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


if __name__ == "__main__":
    unittest.main()
