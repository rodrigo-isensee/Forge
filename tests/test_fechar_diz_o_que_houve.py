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


class Ambiente(dois_b.Ambiente):
    def setUp(self):
        super().setUp()
        (self.tmp / "gh").rename(self.tmp / "gh-base")
        (self.tmp / "gh").write_text(GH_JUNCAO, encoding="utf-8")
        (self.tmp / "gh").chmod(0o755)

    def marca(self, nome, texto=""):
        (self.estado / nome).write_text(texto)

    def assert_rc(self, r, rc):
        self.assertEqual(r.returncode, rc, r.stderr + r.stdout)

    def develop_futura(self, ordem, arquivos):
        """Um commit da develop que o servidor só passa a mostrar na `ordem`-ésima junção; devolve o sha."""
        antes = self.git("rev-parse", "develop")
        for nome, texto in arquivos.items():
            (self.proj / nome).write_text(texto)
        self.git("add", "--", *arquivos)
        self.git("commit", "-q", "-m", f"feat: outra entrega {ordem}")
        sha = self.git("rev-parse", "HEAD")
        self.git("push", "-q", "origin", f"{sha}:refs/heads/fila-{ordem}")
        self.git("reset", "-q", "--hard", antes)
        self.marca(f"na_juncao_{ordem}", f"git --git-dir={shlex.quote(str(self.remoto))} update-ref refs/heads/develop {sha}\n")
        return sha

    def heads_juntados(self):
        return [c.split("--match-head-commit ")[1].split()[0] for c in self.merges()]

    def traz(self, base_, head):
        """O head traz a base? (o commit do merge do 2b está no repositório local)"""
        return self.git("merge-base", base_, head) == base_

    def assert_sem_trava(self):
        self.assertEqual([p.read_text() for p in (self.tmp / ".forge-contrib" / "run" / "fechar-trava").iterdir()], [])


class MescladoPorOutraSessao(Ambiente):
    """I2312-0254 e I2312-0265: o PR que outra sessão mesclou durante os checks não vira "a develop andou" nem "nada foi mesclado"."""

    def test_mesclado_durante_os_checks_pula_o_6a_e_o_6b(self):
        self.marca("mescla_em", "pr checks")
        self.marca("runs", "9\tcompleted\tfailure\n")  # o CI da develop já é o do merge do próprio PR
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_rc(r, 5)  # fechado; o CI do push no merge, lido no passo 8, está vermelho
        self.assertIn("o PR #7 já consta MERGED por outra sessão;", r.stdout)
        self.assertNotIn("[6b]", r.stdout)
        self.assertNotIn("nada foi mesclado", r.stderr + r.stdout)
        self.assertEqual(self.merges(), [])

    def test_mesclado_durante_a_espera_do_ci_da_base_segue_para_o_passo_6(self):
        self.marca("mescla_em", "run list")
        self.marca("runs", "9\tcompleted\tfailure\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_rc(r, 5)
        self.assertIn("[6b]", r.stdout)
        self.assertNotIn("nada foi mesclado", r.stderr + r.stdout)
        self.assertEqual(self.merges(), [])

    def test_ci_verde_da_base_segue_dizendo_que_esta_verde(self):
        self.marca("mescla_em", "run list")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_rc(r, 0)
        self.assertIn("CI do push na develop verde no ", r.stdout.split("[6b]")[1].split("[6]")[0])

    def test_mesclado_com_outro_head_continua_parando(self):
        self.marca("mescla_em", "pr checks")
        self.marca("head_final", "f" * 40)
        self.marca("aberto_head", self.git("rev-parse", "melhoria/x"))
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_rc(r, 1)
        self.assertIn("não o conferido", r.stderr)

    def test_aberto_com_a_develop_vermelha_para_no_6b_como_antes(self):
        self.marca("runs", "9\tcompleted\tfailure\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_rc(r, 1)
        self.assertIn("parou no passo 6b", r.stderr)
        self.assertIn("nada foi mesclado", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_lote_com_a_develop_vermelha_nao_le_o_estado_de_um_pr(self):
        self.ramo_que_edita_c(2)
        self.marca("runs", "9\tcompleted\tfailure\n")
        r = self.fechar("--lote", "p1:melhoria/x", "p2:melhoria/p")
        self.assert_rc(r, 1)
        self.assertIn("parou no passo L2: a develop está vermelha", r.stderr)
        self.assertNotIn("pr_n", r.stderr)  # o lote não tem PR: a leitura acusaria a variável vazia

    def test_estado_que_nao_se_le_para_sem_mesclar(self):
        self.marca("falha_pre")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_rc(r, 1)
        self.assertIn("parou no passo 6: não consegui ler a base do PR", r.stderr)
        self.assertNotIn("[6b]", r.stdout)
        self.assertEqual(self.merges(), [])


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
