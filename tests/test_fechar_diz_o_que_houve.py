"""SIMPLIFICA-FECHAR (v052 E900.990): o `bin/forge-fechar` diz o que aconteceu de verdade e, quando a base anda na hora da junção, confere de
novo antes de juntar.

Reaproveita os ambientes de `test_fechar_2b_head_rotulo`, `test_fechar_corte` e `test_fechar` (repositório temporário, `gh`, `git` e
`forge-check` falsos), sem herdar os testes deles.
"""
import os
import shlex
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (os módulos, não as classes: elas seriam coletadas de novo aqui)
import test_fechar_2b_head_rotulo as dois_b  # noqa: E402
import test_fechar_corte as corte  # noqa: E402
import test_fechar_trava_pr as trava_pr  # noqa: E402

COBRE = ("bin/forge-fechar",)

# gh na frente do falso da base:
# $ESTADO/base_modificada N: os N primeiros `pr merge` saem com o erro do GitHub para a base que andou; antes de cada um roda
# $ESTADO/na_juncao_<ordem>, se existe (a develop do servidor anda, o PR ganha rótulo...); $ESTADO/erro_do_merge troca a frase do erro.
# $ESTADO/mescla_em "<comando>": nessa leitura (`pr checks` ou `run list`), outra sessão mescla o PR.
# $ESTADO/head_novo_vermelho <sha>: os check-runs de qualquer head diferente do <sha> trazem a bateria em failure.
# $ESTADO/falha_pre: a leitura do PR de antes do merge (base, estado e head) falha.
GH_JUNCAO = r'''#!/usr/bin/env bash
if [ -f "$ESTADO/falha_pre" ] && [[ "$*" == *"baseRefName,isDraft,state,headRefOid"* ]]; then exit 1; fi
if [ "$1 $2" = "$(cat "$ESTADO/mescla_em" 2>/dev/null)" ]; then echo MERGED > "$ESTADO/estado"; fi
if [ "$1 $2" = "pr merge" ] && [ "$(cat "$ESTADO/base_modificada" 2>/dev/null || echo 0)" -gt 0 ]; then
  echo "gh $*" >> "$REGISTRO"
  echo $(($(cat "$ESTADO/base_modificada") - 1)) > "$ESTADO/base_modificada"
  n=$(($(cat "$ESTADO/juncoes" 2>/dev/null || echo 0) + 1)); echo "$n" > "$ESTADO/juncoes"
  [ ! -f "$ESTADO/na_juncao_$n" ] || sh "$ESTADO/na_juncao_$n"
  { cat "$ESTADO/erro_do_merge" 2>/dev/null || echo "GraphQL: Base branch was modified. Review and try the merge again. (mergePullRequest)"; } >&2
  exit 1
fi
if [ -f "$ESTADO/head_novo_vermelho" ] && [[ "$2" == *"/check-runs?"* ]] && [[ "$2" != *"$(cat "$ESTADO/head_novo_vermelho")"* ]]; then
  echo "gh $*" >> "$REGISTRO"
  printf 'bateria\t901\tcompleted\tfailure\t77\nbateria (python 3.14)\t902\tcompleted\tsuccess\t77\ncatraca\t903\tcompleted\tsuccess\t77\n'; exit 0
fi
exec "$(dirname "$0")/gh-base" "$@"
'''


class TituloDaMain(unittest.TestCase):
    """I2312-1931: o PR da main leva no título as regras que os itens com o rótulo já declararam, lidas como a catraca as lê."""
    preparar, tearDown, git, fechar = corte.Corte.setUp, corte.Corte.tearDown, corte.Corte.git, corte.Corte.fechar
    chamadas, versao, gh, corpo_da_main = corte.Corte.chamadas, corte.Corte.versao, corte.Corte.gh, corte.Corte.corpo_da_main

    def setUp(self):
        self.preparar()
        self.versao("0.9.1", "chore(release): marca da 0.9.1 na develop")
        self.git("push", "-q", "origin", "develop:homolog")
        self.sha = self.git("rev-parse", "HEAD")

    def test_titulo_traz_as_regras_dos_itens_sem_repetir(self):
        titulos = ("feat: a [afrouxa-regra: R-QA e R-NEUTRO, ordem do dono] (v048 E1.1)", "fix: b [afrouxa-regra: ordem do dono] (v048 E1.2)",
                   "fix: c [afrouxa-regra: R-QA] (v048 E1.3)", "fix: d cita R-MAIN fora da marca (v048 E1.4)")
        (self.estado / "itens_rotulo").write_text("".join(f"{900 + i} {self.sha} {t}\n" for i, t in enumerate(titulos)))
        titulo = "release 0.9.1 [afrouxa-regra: R-CONFORMIDADE, R-NEUTRO, R-QA]"
        r = self.fechar("--corte", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"--title '{titulo}'", r.stdout)
        r = self.fechar("--corte")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.gh(f"gh pr create --base main --head homolog --title {titulo} --body")), 1)
        self.assertIn("\n\nRegras declaradas nos títulos deles: R-CONFORMIDADE, R-NEUTRO, R-QA", self.corpo_da_main())
        self.assertEqual(self.gh("gh pr edit"), [])  # o rótulo segue do dono

    def test_sem_item_com_o_rotulo_ou_sem_leitura_o_titulo_nao_ganha_marca(self):
        for arquivo in ("nenhum", "itens_falha"):
            with self.subTest(arquivo=arquivo):
                (self.estado / arquivo).write_text("")
                self.registro.write_text("")
                r = self.fechar("--corte")
                self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
                self.assertEqual(len(self.gh("gh pr create --base main --head homolog --title release 0.9.1 --body")), 1)
                self.assertNotIn("Regras declaradas", self.corpo_da_main())


class ParecerCorrigido(base.AmbienteFechar, unittest.TestCase):
    """I2312-2215: a linha `parecer conferido` que outra corrigiu não é buscada nem avisada."""
    fechar = base.Fechar.fechar
    AVISO = "aviso: parecer conferido do pedido sem commit"

    def setUp(self):
        super().setUp()
        # C: o commit do parecer, só no origin; X: o blob que ele grava, anotado por engano no lugar do commit
        self.outra = self.tmp / "outra"
        self.git("clone", "-q", str(self.remoto), str(self.outra), cwd=self.tmp)
        (self.outra / "docs" / "reviews").mkdir(parents=True)
        (self.outra / "docs" / "reviews" / "p1.md").write_text("parecer\n")
        for args in (("switch", "-q", "-c", "parecer/c", "origin/develop"), ("add", "docs"), ("commit", "-q", "-m", "docs(review): c"),
                     ("push", "-q", "origin", "parecer/c")):
            self.git("-C", str(self.outra), *args)
        self.c = self.git("-C", str(self.outra), "rev-parse", "HEAD")
        self.x = self.git("-C", str(self.outra), "rev-parse", "HEAD:docs/reviews/p1.md")

    def pedido(self, corrigida):
        pasta = self.tmp / ".forge-contrib" / "docs" / "pedidos"
        pasta.mkdir(parents=True, exist_ok=True)
        linhas = [f"- 2026-12-01 10:00: review aprovado: parecer conferido {self.x}\n"]
        if corrigida:
            linhas.append(f"- 2026-12-01 11:00: parecer conferido {self.c} (no lugar do blob {self.x[:8]})\n")
        (pasta / "p1.md").write_text(f"# Pedido p1\n\n## Histórico\n{''.join(linhas)}", encoding="utf-8")

    def roda(self, *args, script=None):
        r = subprocess.run(["bash", str(script or base.SCRIPT), "p1", "--ref", "melhoria/x", "--sem-limpar", *args], cwd=self.proj,
                           env=self.env, capture_output=True, text=True, timeout=60)
        self.assertIn("[1c]", r.stdout, r.stderr)
        return r

    def test_linha_corrigida_nao_avisa_com_a_correcao_ja_aqui_nem_na_que_a_busca_traz(self):
        self.pedido(corrigida=True)
        r = self.roda()  # a correção chega na busca desta rodada
        self.assertEqual(self.git("cat-file", "-t", self.c), "commit")
        self.assertNotIn(self.AVISO, r.stderr)

    def test_linha_corrigida_com_o_commit_aqui_nao_e_buscada(self):
        self.pedido(corrigida=True)
        self.git("fetch", "-q", "origin", "parecer/c")
        self.git("push", "-q", "origin", "--delete", "parecer/c")
        r = self.roda()
        self.assertNotIn(self.AVISO, r.stderr)

    def test_linha_errada_sem_correcao_segue_avisada(self):
        self.pedido(corrigida=False)
        self.assertIn(f"{self.AVISO} aqui nem em origin: {self.x}", self.roda().stderr)

    def test_forge_check_ausente_nao_tira_nada_e_segue_avisando(self):
        self.pedido(corrigida=True)
        (self.tmp / "fab" / "bin").mkdir(parents=True)
        copia = shutil.copy(base.SCRIPT, self.tmp / "fab" / "bin" / "forge-fechar")
        self.assertIn(f"{self.AVISO} aqui nem em origin: {self.x}", self.roda(script=copia).stderr)


if __name__ == "__main__":
    unittest.main()
