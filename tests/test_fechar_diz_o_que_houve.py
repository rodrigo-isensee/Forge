"""SIMPLIFICA-FECHAR (v052 E900.990): o `bin/forge-fechar` diz o que aconteceu de verdade e, quando a base anda na hora da junção, confere de
novo antes de juntar.

Reaproveita os ambientes de `test_fechar_2b_head_rotulo`, `test_fechar_corte` e `test_fechar` (repositório temporário, `gh`, `git` e
`forge-check` falsos), sem herdar os testes deles.
"""
import os
import re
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
import test_fechar_base_andou as andou  # noqa: E402
import test_fechar_corte as corte  # noqa: E402
import test_fechar_trava_pr as trava_pr  # noqa: E402
from apoio_forge_fechar_rapido import bash_direto  # noqa: E402

COBRE = ("bin/forge-fechar",)

# gh na frente do falso da base:
# $ESTADO/base_modificada N: os N primeiros `pr merge` saem com o erro do GitHub para a base que andou; antes de cada um roda
# $ESTADO/na_juncao_<ordem>, se existe (a develop do servidor anda, o PR ganha rótulo...); $ESTADO/erro_do_merge troca a frase do erro.
# $ESTADO/mescla_em "<comando>": nessa leitura (`pr checks` ou `run list`), outra sessão mescla o PR.
# $ESTADO/head_novo_vermelho <sha>: os check-runs de qualquer head diferente do <sha> trazem a bateria em failure.
# $ESTADO/falha_pre: a leitura do PR de antes do merge (base, estado e head) falha.
# $ESTADO/ao_ver "<trecho>": na 1.ª chamada que traz o trecho, outra sessão age ($ESTADO/outra_sessao, um sh).
# $ESTADO/falha_releitura: a leitura só do estado (a que a parada faz) falha.
# $ESTADO/catraca_do_pronto_roda: depois do `pr ready`, a rodada nova da catraca segue rodando (no falso da base, ela já nasce verde).
GH_JUNCAO = r'''#!/usr/bin/env bash
if [ -f "$ESTADO/ao_ver" ] && [[ "$*" == *"$(cat "$ESTADO/ao_ver")"* ]]; then rm "$ESTADO/ao_ver"; sh "$ESTADO/outra_sessao"; fi
if [ -f "$ESTADO/falha_releitura" ] && [[ "$*" == *"--json state --jq .state" ]]; then exit 1; fi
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
if [ -f "$ESTADO/catraca_do_pronto_roda" ] && [[ "$2" == *"/check-runs?"* ]] && grep -q '^gh pr ready' "$REGISTRO"; then
  echo "gh $*" >> "$REGISTRO"
  printf 'catraca\t9999\tin_progress\t-\n'; exit 0
fi
exec "$(dirname "$0")/gh-base" "$@"
'''


# Os arquivos de $ESTADO que armam os git falsos, lidos do texto deles (`falha_$f` vira o prefixo `falha_`).
GIT_ARMAVEIS = tuple(sorted(set(re.findall(r"\$ESTADO/(\w+)", base.GIT_FALSO + andou.GIT_BASE_ANDOU))))


class Ambiente(dois_b.Ambiente):
    def setUp(self):
        super().setUp()
        (self.tmp / "gh").rename(self.tmp / "gh-base")
        (self.tmp / "gh").write_text(bash_direto(GH_JUNCAO), encoding="utf-8")
        (self.tmp / "gh").chmod(0o755)

    def fechar(self, *args, **extra):
        """Sem arquivo que arme um git falso, o `git` da rodada é o real: dois bash a menos em cada chamada (S-SUITE-RAPIDA)."""
        git = self.tmp / "bin" / "git"
        falso = git.with_name("git-falso")
        if not falso.exists():
            git.rename(falso)
        git.unlink(missing_ok=True)
        if any(p.name.startswith(GIT_ARMAVEIS) for p in self.estado.iterdir()):  # sem falha armada não há bin/git: o PATH acha o real
            git.symlink_to(falso)
        return super().fechar(*args, **extra)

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


class BaseAndaNaJuncao(Ambiente):
    """FECHAR-REPETE-2B-QUANDO-BASE-MUDA-NO-MERGE: o merge recusado porque a base andou recomeça a cadeia uma vez, com todas as conferências."""

    def setUp(self):
        super().setUp()
        self.antigo = self.ramo_que_edita_c(2)
        self.marca("base_modificada", "1")

    def fecha(self, *args):
        return self.fechar("p1", "--ref", "melhoria/p", *args)

    def test_a_base_que_andou_e_conferida_de_novo_e_o_head_novo_e_o_juntado(self):
        nova = self.develop_futura(1, {"outro.md": "x\n"})
        r = self.fecha()
        self.assert_rc(r, 0)
        self.assertIn("Base branch was modified", r.stderr)
        self.assertIn("a develop andou na hora da junção; nada foi mesclado. Recomeço a cadeia para o 2b conferir a base nova (repetição 1 de 1).", r.stdout)
        primeiro, novo = self.heads_juntados()
        self.assertEqual(primeiro, self.antigo)
        self.assertTrue(self.traz(nova, novo) and self.traz(self.antigo, novo))
        # os pareceres, o CI da base e os checks do head novo são lidos de novo, antes do segundo merge
        chamadas = self.chamadas()
        self.assertEqual(len([c for c in chamadas if c.startswith("forge-check pr p1")]), 3)  # a 1.ª, a repetição e o recomeço do 2b
        depois = chamadas[chamadas.index(f"gh pr merge melhoria/p --merge --match-head-commit {self.antigo}"):]
        self.assertTrue([c for c in depois if f"commits/{novo}/check-runs" in c])
        self.assertTrue([c for c in depois if f"--event push --commit {nova}" in c])

    def test_o_teto_para_quando_a_base_anda_de_novo(self):
        self.marca("base_modificada", "9")
        self.develop_futura(1, {"outro.md": "x\n"})
        r = self.fecha()
        self.assert_rc(r, 1)
        self.assertIn("a develop andou de novo na hora da junção e o teto de repetições do 2b (1) acabou; nada foi mesclado", r.stderr)
        self.assertEqual(len(self.merges()), 2)
        self.assert_sem_trava()

    def test_a_cadeia_que_ja_trouxe_a_base_traz_a_nova_uma_vez(self):
        primeira = self.base_anda({"antes.md": "x\n"}) or self.git("rev-parse", "develop")  # o 2b já traz esta antes do 1.º merge
        nova = self.develop_futura(1, {"outro.md": "x\n"})
        r = self.fecha()
        self.assert_rc(r, 0)
        meio, novo = self.heads_juntados()
        self.assertTrue(self.traz(primeira, meio) and not self.traz(nova, meio) and self.traz(nova, novo))

    def test_head_novo_com_check_vermelho_nao_e_juntado(self):
        self.develop_futura(1, {"outro.md": "x\n"})
        self.marca("head_novo_vermelho", self.antigo)
        r = self.fecha()
        self.assert_rc(r, 1)
        self.assertIn("o check obrigatório bateria do head", r.stderr)
        self.assertEqual(self.heads_juntados(), [self.antigo])

    def para_no_2b_com_a_linha(self, linha, esperado):
        self.develop_futura(1, {"c": self.texto({linha: "da base\n"})})
        r = self.fecha()
        self.assert_rc(r, 1)
        self.assertIn(esperado, r.stderr)
        for falso in ("nenhum PR foi aberto", "nada foi aberto", "nem aberto"):  # a 1.ª rodada abriu o #7
            self.assertNotIn(falso, r.stderr)
        self.assertEqual((self.heads_juntados(), self.head_no_origin("melhoria/p")), ([self.antigo], self.antigo))

    def test_base_nova_que_muda_o_patch_para_no_2b(self):  # a linha 5 é contexto do patch da linha 2
        self.para_no_2b_com_a_linha(5, "o merge de origin/develop muda o patch de melhoria/p")

    def test_base_nova_com_conflito_para_no_2b(self):
        self.para_no_2b_com_a_linha(2, "o merge de origin/develop em melhoria/p tem conflito (o PR #7 já existe)")

    def test_conflito_na_primeira_rodada_sem_pr_segue_dizendo_que_nenhum_foi_aberto(self):
        self.base_anda({"c": self.texto({2: "da base\n"})})
        r = self.fecha()
        self.assert_rc(r, 1)
        self.assertIn("tem conflito (nenhum PR foi aberto)", r.stderr)

    def test_com_o_rotulo_do_dono_a_repeticao_para_no_2b_sem_enviar(self):
        self.develop_futura(1, {"outro.md": "x\n"})
        with (self.estado / "na_juncao_1").open("a") as f:
            f.write('echo afrouxa-regra > "$ESTADO/rotulos"\n')
        r = self.fecha()
        self.assert_rc(r, 1)
        self.assertIn("parou no passo 2b: a base andou 1 commit sem conflito com melhoria/p, mas o PR aberto já tem o rótulo afrouxa-regra", r.stderr)
        self.assertEqual((self.heads_juntados(), self.head_no_origin("melhoria/p")), ([self.antigo], self.antigo))

    def test_busca_da_base_que_falha_para_sem_repetir(self):
        self.develop_futura(1, {"outro.md": "x\n"})
        self.marca("falha_fetch_develop")
        r = self.fecha()
        self.assert_rc(r, 1)
        self.assertIn("a develop andou na hora da junção e a busca dela falhou; nada foi mesclado; rode: git fetch origin develop, e rode de novo", r.stderr)
        self.assertEqual(len(self.merges()), 1)

    def test_outro_erro_ou_pr_ja_mesclado_nao_repete(self):
        self.marca("erro_do_merge", "GraphQL: Head branch was modified. Review and try the merge again.\n")
        r = self.fecha()
        self.assert_rc(r, 1)
        self.assertIn("Head branch was modified", r.stderr)
        self.assertIn("parou no passo 6: o merge falhou", r.stderr)
        self.assertNotIn("Recomeço a cadeia", r.stdout)
        (self.estado / "erro_do_merge").unlink()
        self.marca("base_modificada", "1")
        self.marca("na_juncao_2", 'echo MERGED > "$ESTADO/estado"\n')
        r = self.fecha()
        self.assert_rc(r, 0)
        self.assertNotIn("Recomeço a cadeia", r.stdout)


class PrDaPrimeiraRodada(Ambiente):
    """A repetição só junta o PR da primeira rodada: fechado, trocado ou juntado com outro head, para, e nenhum outro PR nasce."""

    # forge-check falso: na N-ésima chamada de `pr`, outra sessão age antes ($ESTADO/no_pr_<N>); a 1.ª é a da primeira rodada, a 2.ª a da
    # repetição e a 3.ª a do recomeço do 2b
    CHECK = '''#!/usr/bin/env bash
echo "forge-check $*" >> "$REGISTRO"
[ "$1" = pr ] || exit 0
echo x >> "$ESTADO/prs"; n="$(wc -l < "$ESTADO/prs" | tr -d ' ')"
[ ! -f "$ESTADO/no_pr_$n" ] || sh "$ESTADO/no_pr_$n"
'''

    def setUp(self):
        super().setUp()
        self.antigo = self.ramo_que_edita_c(2)
        (self.tmp / "check").write_text(self.CHECK)
        self.marca("base_modificada", "1")
        self.marca("numero_criado", "7")

    def sai_da_lista(self, linha, estado, aberto=""):
        """sh de outra sessão: o #7 passa a `linha` na lista e a `estado` na leitura por número; `aberto` é o PR aberto da branch, se há."""
        troca = f'echo "{aberto}" > "$ESTADO/aberto"' if aberto else 'rm -f "$ESTADO/aberto"'
        return f'{troca}; echo "{linha}" > "$ESTADO/lista_extra"; echo {estado} > "$ESTADO/estado"; echo 8 > "$ESTADO/numero_criado"\n'

    def repete(self, chamada, acao, rc):
        self.develop_futura(1, {"outro.md": "x\n"})
        self.marca(f"no_pr_{chamada}", acao)
        r = self.fechar("p1", "--ref", "melhoria/p")
        self.assert_rc(r, rc)
        self.assertIn("Recomeço a cadeia", r.stdout)
        self.assertEqual((len(self.criacoes()), self.heads_juntados()), (1, [self.antigo]))  # só o #7, da primeira rodada, e só a 1.ª junção
        return r

    def para(self, chamada, acao, esperado):
        r = self.repete(chamada, acao, 1)
        self.assertIn(f"parou no passo 3: o PR #7, da primeira rodada, {esperado}", r.stderr)
        self.assert_sem_trava()

    def test_fechado_na_repeticao_para_antes_de_enviar_a_base(self):
        self.para(2, self.sai_da_lista(f"7 CLOSED develop {self.antigo} false", "CLOSED"), "não está mais aberto")
        self.assertEqual(self.head_no_origin("melhoria/p"), self.antigo)

    def test_fechado_depois_do_envio_do_2b_nao_abre_outro(self):
        self.para(3, self.sai_da_lista(f"7 CLOSED develop {self.antigo} false", "CLOSED"), "não está mais aberto")

    def test_outro_pr_aberto_no_lugar_nao_e_juntado(self):
        self.para(2, self.sai_da_lista(f"7 CLOSED develop {self.antigo} false", "CLOSED", "8 develop"), "não está mais aberto")

    def test_juntado_com_outro_head_nao_conta_nem_abre_outro(self):
        self.para(2, self.sai_da_lista(f"7 MERGED develop {'f' * 40} false", "MERGED"), "consta MERGED com outro head")

    def test_juntado_com_o_head_conferido_fecha_sem_repetir_o_merge(self):
        r = self.repete(2, self.sai_da_lista(f"7 MERGED develop {self.antigo} false", "MERGED"), 0)
        self.assertIn("já existe PR MERGED em develop com o head de melhoria/p", r.stdout)

    def test_fechado_com_o_head_ja_na_base_para(self):
        arvore, develop = self.git("rev-parse", "melhoria/p^{tree}"), self.git("rev-parse", "develop")
        com_ele = self.git("commit-tree", arvore, "-p", develop, "-p", self.antigo, "-m", "merge por fora")
        self.git("push", "-q", "origin", f"{com_ele}:refs/heads/por-fora")
        self.marca("na_juncao_1", f"git --git-dir={shlex.quote(str(self.remoto))} update-ref refs/heads/develop {com_ele}\n")
        self.marca("no_pr_2", self.sai_da_lista(f"7 CLOSED develop {self.antigo} false", "CLOSED"))
        r = self.fechar("p1", "--ref", "melhoria/p")
        self.assert_rc(r, 1)
        self.assertIn("parou no passo 3: o PR #7 foi fechado, e o head dele já está em origin/develop", r.stderr)

    def test_a_opcao_interna_sem_numero_de_pr_para(self):
        self.marca("falha_delete", "0")  # arma o git que registra, sem falhar: o registro vazio prova que nenhuma limpeza rodou
        for valor in ((), ("x",)):
            with self.subTest(valor=valor):
                r = self.fechar("p1", "--ref", "melhoria/p", "--repetida", *valor)
                self.assert_rc(r, 1)
                self.assertIn("--repetida (interno) pede o número do PR", r.stderr)
                self.assertEqual(self.chamadas(), [])


class TravaDoRecomeco(unittest.TestCase):
    """A trava por PR passa a todo recomeço da cadeia, em qualquer profundidade, e a mais ninguém."""
    setUp, tearDown, git = trava_pr.TravaPorPr.setUp, trava_pr.TravaPorPr.tearDown, trava_pr.TravaPorPr.git
    fechar, chamadas, ns = trava_pr.TravaPorPr.fechar, trava_pr.TravaPorPr.chamadas, trava_pr.TravaPorPr.ns
    trava, gravar_trava = trava_pr.TravaPorPr.trava, trava_pr.TravaPorPr.gravar_trava
    assert_parou_sem_passo, assert_fechou = trava_pr.TravaPorPr.assert_parou_sem_passo, trava_pr.TravaPorPr.assert_fechou

    def test_so_o_recomeco_filho_da_cadeia_herda_a_trava_da_primeira_rodada(self):
        dona = subprocess.Popen(["sleep", "300"])
        self.addCleanup(dona.wait)
        self.addCleanup(dona.kill)
        self.gravar_trava(f"rodando {dona.pid} {trava_pr.inicio_do_pid(dona.pid)} {self.ns()} {int(time.time())} melhoria/x")
        filho, da_dona = {"FORGE_FECHAR_LOTE_PAI": str(os.getpid())}, {"FORGE_FECHAR_TRAVA_DE": str(dona.pid)}
        (self.estado / "aberto").write_text("7 develop\n")
        repetida = ("--repetida", "7")
        for args, env in (((), {**filho, **da_dona}), (repetida, filho), (repetida, da_dona)):
            with self.subTest(args=args, env=sorted(env)):
                self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x", *args, **env), "outra sessão (pid ")
        self.assert_fechou(self.fechar("p1", "--ref", "melhoria/x", *repetida, **filho, **da_dona))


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


class OutraSessaoNoPasso6(Ambiente):
    """O PR que outra sessão junta ou fecha dentro do passo 6: a rodada lê o estado, diz o que houve e não gasta o --espera."""
    JUNTA = 'echo MERGED > "$ESTADO/estado"; echo UNKNOWN > "$ESTADO/merge_estado"\n'  # o GitHub devolve UNKNOWN para o PR já juntado
    CONSTA = "o PR #7 já consta MERGED por outra sessão"

    def fecha(self, ao_ver, acao, *args):
        self.marca("ao_ver", ao_ver)
        self.marca("outra_sessao", acao)
        return self.fechar("p1", "--ref", "melhoria/x", "--espera", "20", *args)

    def junta_e_segue_ate_o_fim(self, ao_ver):
        """Outra sessão junta o PR nessa chamada, e a develop do servidor anda com o merge dele: nada a conferir com ela nem a mesclar."""
        self.develop_futura(9, {"outro.md": "x\n"})
        r = self.fecha(ao_ver, self.JUNTA + (self.estado / "na_juncao_9").read_text())
        self.assert_rc(r, 0)
        self.assertEqual(r.stdout.count(self.CONSTA), 1)
        self.assertNotIn("andou durante os checks", r.stdout)
        self.assertNotIn("nada foi mesclado", r.stderr + r.stdout)
        self.assertEqual(self.merges(), [])

    def test_juntado_na_espera_do_clean(self):
        self.junta_e_segue_ate_o_fim("mergeStateStatus")

    def test_juntado_no_pr_ready(self):
        self.marca("pre", "develop true")
        self.junta_e_segue_ate_o_fim("pr ready")

    def test_juntado_no_pr_ready_com_a_catraca_ainda_rodando(self):
        self.marca("pre", "develop true")
        self.marca("catraca_do_pronto_roda")
        self.junta_e_segue_ate_o_fim("pr ready")
        chamadas = self.chamadas()
        depois = chamadas[chamadas.index("gh pr ready melhoria/x"):]
        self.assertEqual(len([c for c in depois if "/check-runs?" in c]), 1)  # uma leitura da catraca, sem gastar o prazo
        self.assertFalse([c for c in depois if "mergeStateStatus" in c])  # quem saiu foi a espera da catraca, não a do CLEAN

    def test_juntado_na_leitura_dos_check_runs_nao_e_posto_em_pronto(self):
        self.marca("pre", "develop true")
        self.junta_e_segue_ate_o_fim("/check-runs?")
        self.assertEqual([c for c in self.chamadas() if c.startswith("gh pr ready")], [])

    def test_fechado_na_espera_do_clean_para_na_hora(self):
        r = self.fecha("mergeStateStatus", 'echo CLOSED > "$ESTADO/estado"; echo UNKNOWN > "$ESTADO/merge_estado"\n')
        self.assert_rc(r, 1)
        self.assertIn("parou no passo 6: o PR #7 foi fechado sem junção; nada foi mesclado;", r.stderr)
        self.assertEqual(self.merges(), [])

    def test_parada_por_check_vermelho_diz_que_ja_consta_juntado(self):
        self.marca("head_novo_vermelho", "nenhum")
        r = self.fecha("/check-runs?", self.JUNTA)
        self.assert_rc(r, 1)
        self.assertIn(self.CONSTA, r.stderr)
        self.assertNotIn("nada foi mesclado", r.stderr)

    def test_parada_sem_reler_o_pr_nao_afirma_sozinha(self):
        self.marca("head_novo_vermelho", "nenhum")
        self.marca("falha_releitura")
        r = self.fecha("nunca", "")
        self.assert_rc(r, 1)
        self.assertIn("(não reli o PR #7: confira no GitHub se outra sessão o juntou)", r.stderr)

    def test_merge_com_erro_e_estado_que_nao_se_le(self):
        self.marca("base_modificada", "1")
        self.marca("na_juncao_1", 'echo 9 > "$ESTADO/falha_estado"\n')
        r = self.fecha("nunca", "")
        self.assert_rc(r, 1)
        self.assertIn("parou no passo 6: o merge falhou (ou o head do PR mudou desde o passo 2); não reli o PR #7: confira", r.stderr)

    def test_espera_do_rotulo_com_o_pr_ja_juntado(self):
        self.marca("checks", "bateria\tpass\t1m\turl\nbateria (python 3.14)\tpass\t1m\turl\ncatraca (conferência)\tpass\t5s\turl\n"
                             "catraca (conferência verde, falta rótulo)\tpass\t5s\turl\n")
        r = self.fecha("pr checks", self.JUNTA, "--esperar-rotulo")
        self.assert_rc(r, 6)
        self.assertIn(self.CONSTA, r.stderr)
        self.assertNotIn("nada foi mesclado", r.stderr)


class EnsaioELogDo2b(Ambiente):
    """FECHAR-2B-DRYRUN-E-LOG: o ensaio para onde o 2b real para pelo patch, e o log só diz que os pareceres valem para o head que subiu."""

    def setUp(self):
        super().setUp()
        self.ramo_que_edita_c(5)

    def test_patch_mudado_para_o_ensaio_com_a_frase_da_rodada_real(self):
        self.base_anda({"c": self.texto({3: "da base\n"})})
        frases = []
        for extra in (("--dry-run",), ()):
            with self.subTest(modo=extra or "real"):
                r = self.fechar("p1", "--ref", "melhoria/p", *extra)
                self.assert_rc(r, 1)
                frases.append([l for l in r.stderr.splitlines() if "parou no passo 2b: o merge de origin/develop muda o patch de melhoria/p" in l])
                self.nada_enviado()
        self.assertEqual(len(frases[0]), 1)
        self.assertEqual(frases[0], frases[1])

    def test_patch_igual_segue_no_ensaio(self):
        self.base_anda({"outro.md": "x\n"})
        r = self.fechar("p1", "--ref", "melhoria/p", "--dry-run")
        self.assert_rc(r, 0)
        self.nada_enviado()

    def test_comparacao_que_falha_para_o_ensaio(self):
        self.base_anda({"outro.md": "x\n"})
        self.marca("falha_merge_base", "1")
        r = self.fechar("p1", "--ref", "melhoria/p", "--dry-run")
        self.assert_rc(r, 1)
        self.assertIn("não consegui achar o ponto de partida de melhoria/p na base", r.stderr)
        self.assertIn("parou no passo 2b do --dry-run: não conferi o 2b", r.stderr)

    def test_envio_recusado_nao_deixa_no_log_um_head_que_nao_subiu(self):
        self.base_anda({"outro.md": "x\n"})
        gancho = self.remoto / "hooks" / "pre-receive"
        gancho.parent.mkdir(exist_ok=True)
        gancho.write_text("#!/bin/sh\nexit 1\n")
        gancho.chmod(0o755)
        r = self.fechar("p1", "--ref", "melhoria/p")
        self.assert_rc(r, 1)
        self.assertIn("o envio do merge foi recusado", r.stderr)
        self.assertNotIn("valem para", r.stdout)
        self.nada_enviado()


class BuscaSemRefspecNaRodadaReal(Ambiente):
    """FECHAR-DRYRUN-FETCH-SEM-REFSPEC no 2b e no 6a da rodada real: a busca pedida resolve também no clone sem o refspec padrão."""

    COM_DESTINO = "git fetch origin +refs/heads/develop:refs/remotes/origin/develop"

    def setUp(self):
        super().setUp()
        self.git("config", "--unset-all", "remote.origin.fetch")

    def test_a_busca_pedida_no_2b_resolve_a_parada(self):
        velha = self.git("rev-parse", "develop")
        self.base_anda({"outro.md": "x\n"})
        self.git("update-ref", "refs/remotes/origin/develop", velha)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_rc(r, 1)
        self.assertIn(f"rode: {self.COM_DESTINO}, e rode de novo", r.stderr)
        self.git(*self.COM_DESTINO.split()[1:])
        self.assert_rc(self.fechar("p1", "--ref", "melhoria/x"), 0)

    def test_a_busca_pedida_no_6a_leva_o_destino(self):
        nova = self.develop_futura(9, {"outro.md": "x\n"})
        self.marca("mescla_em", "nunca")
        (self.tmp / "gh").write_text(GH_JUNCAO.replace("#!/usr/bin/env bash\n", "#!/usr/bin/env bash\n"
                                     '[ "$1 $2" != "pr checks" ] || sh "$ESTADO/na_juncao_9"\n'), encoding="utf-8")
        self.marca("falha_fetch_develop")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_rc(r, 1)
        self.assertIn(f"-> {nova}) e a busca dela falhou; nada foi mesclado; rode: {self.COM_DESTINO}, e rode de novo", r.stderr)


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
        shutil.copy(base.SCRIPT.parent / "forge_check_provas.py", self.tmp / "fab" / "bin")  # só o forge-check falta (v052 E900.1209)
        self.assertIn(f"{self.AVISO} aqui nem em origin: {self.x}", self.roda(script=copia).stderr)


if __name__ == "__main__":
    unittest.main()
