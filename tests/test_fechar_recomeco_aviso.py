"""I-090 (v049 E1.2858, SIMPLIFICA-FECHAR lote 1): no recomeço --trazida do `bin/forge-fechar` (passo 2b, depois do merge da base), o
passo 1 não repete o aviso `suíte:` do head antigo e diz numa linha que o head é o novo; fora do recomeço, o aviso passa como sempre.

Reaproveita o ambiente de `test_fechar.AmbienteFechar` (repositório temporário, `gh` e `forge-check` falsos); o `forge-check` falso daqui
grava no stderr o aviso com o texto do aviso real do forge-check (copiado, sem ler o arquivo: ler o forge-check pediria registro no MAPA
do `bin/forge-testes`, fora deste lote) e uma linha que não é dele. Se o texto mudar lá, o filtro deixa de casar e o aviso volta a
repetir, sem esconder nada.
"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)

AVISO = ("aviso: docs/reviews/p1.md: suíte: o parecer aprovado só conta com o CI verde no head ou com a prova da suíte dos módulos "
         "tocados no `commit:` (sem a linha) (PARECER-SO-COM-CI-VERDE, R-REVIEW); o CI do head fica para os passos seguintes")
OUTRO = "aviso: outra coisa do forge-check"
# $ESTADO/sem_aviso: o pr não grava o aviso `suíte:` (só a outra linha)
CHECK_COM_AVISO = f'''#!/usr/bin/env bash
echo "forge-check $*" >> "$REGISTRO"
if [ "$1" = pr ]; then
  [ -f "$ESTADO/sem_aviso" ] || echo '{AVISO}' >&2
  echo '{OUTRO}' >&2
fi
exit "${{CHECK_RC:-0}}"
'''
HEAD_NOVO = "aviso: suíte: o head agora é o novo"


class RecomecoSemAviso(base.AmbienteFechar, unittest.TestCase):
    def setUp(self):
        super().setUp()
        (self.tmp / "check").write_text(CHECK_COM_AVISO, encoding="utf-8")

    def fechar(self, *args):
        return subprocess.run(["bash", str(base.SCRIPT), *args], cwd=self.proj, env=self.env, capture_output=True, text=True,
                              timeout=60)

    def base_anda(self):
        """Um commit novo na develop (e no origin), sem conflito com melhoria/x: o 2b traz a base e recomeça com --trazida."""
        (self.proj / "outro.md").write_text("x\n")
        self.git("add", "--", "outro.md")
        self.git("commit", "-q", "-m", "feat: base anda")
        self.git("push", "-q", "origin", "develop")

    def test_recomeco_nao_repete_o_aviso_e_diz_que_o_head_e_o_novo(self):
        self.base_anda()
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(sum(1 for c in self.chamadas() if c.startswith("forge-check pr p1")), 2)  # houve o recomeço
        self.assertEqual(r.stderr.count(AVISO), 1, r.stderr)  # só o da 1ª rodada
        self.assertEqual(r.stderr.count(OUTRO), 2, r.stderr)  # os outros avisos passam nas duas rodadas
        novo = re.search(r"recomeço a cadeia no head novo ([0-9a-f]{40})", r.stdout).group(1)
        linhas = [l for l in r.stderr.splitlines() if l.startswith(HEAD_NOVO)]
        self.assertEqual(len(linhas), 1, r.stderr)
        self.assertIn(novo[:12], linhas[0])

    def test_recomeco_sem_o_aviso_nao_diz_nada_do_head(self):
        self.base_anda()
        (self.estado / "sem_aviso").write_text("")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn(HEAD_NOVO, r.stderr)
        self.assertEqual(r.stderr.count(OUTRO), 2, r.stderr)

    def test_sem_recomeco_o_aviso_passa_como_sempre(self):
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(r.stderr.count(AVISO), 1, r.stderr)
        self.assertNotIn(HEAD_NOVO, r.stderr)


if __name__ == "__main__":
    unittest.main()
