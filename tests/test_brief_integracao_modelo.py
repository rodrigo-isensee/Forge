"""BRIEF-INTEGRACAO-MODELO, PR 1 (v049 E1.1310): testes antes do código. O `forge-check brief gerar --etapa merge-integracao` monta o
modelo próprio da integração (R-BRIEF, R-FLUXO): Entregar fixo que manda rodar o `forge-fechar`, e Pronto quando com o estado MERGED
do PR amarrado ao sha do merge, a ancestralidade do head na base, o CI do push no merge e o cartão em Pronto; sem o PQ `(push)` da
branch (o `forge-fechar` a apaga), sem as Formas de commit (o integrador não commita) e sem marcador de preenchimento no Entregar.

Os T1 a T6 do desenho (software-architect, E1.1298) rodam o `bin/forge-check` real por subprocesso num pedido de fixture, com `gh`
falso. Cada um está marcado `falha_ate_o_codigo`: o `unittest.expectedFailure` com o motivo; o PR do código tira a marca de cada um
(o teste que passa sob a marca vira "unexpected success" e reprova a suíte, então a marca não sobrevive ao código). T5 já passa hoje:
é controle, sem marca, e guarda o que o PR 1 não pode mudar (`pedido-de-merge-ao-dono` e o brief de código).
Biblioteca padrão, sem rede (R-CUSTO)."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gh_falso import com_gh_falso  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_etapa_do_brief import FORGE_CHECK, Repo  # noqa: E402

# (valor do `Cartão:`, pedaço que não pode aparecer no brief)
CARTAO_INJETADO = (("X;rm -rf ~", "rm -rf"), ("`id`", "`id`"), ("$(id)", "$(id)"), ("X && touch /tmp/pwn", "touch /tmp/pwn"),
                   ("../../x", "../../x"))


def falha_ate_o_codigo(motivo):
    """`unittest.expectedFailure` com o motivo na documentação do teste: o código do PR 1 ainda não existe."""
    def marca(teste):
        teste.__doc__ = f"{(teste.__doc__ or '').strip()} [falha esperada até o código: {motivo}]"
        return unittest.expectedFailure(teste)
    return marca


class Integracao(Repo):
    """A raiz vira repositório git com a entrega e os pareceres; o `gh` falso responde ao `gh pr view` do `gerar`."""

    def setUp(self):
        super().setUp()
        self.entrega({"src/app.py": "v2\n"}, "review", "qa")
        self.head = self.git("rev-parse", "melhoria/x")

    def gh_do_pr(self, corpo="Cartão: ABC-1", estado="OPEN", numero=7, head=None, cruzado=False):
        """`isCrossRepository` entra no JSON (ataque 1 do E1.1309): sem ele o PR não é provado de dentro do repositório."""
        dados = {"number": numero, "state": estado, "headRefOid": head or self.head, "body": corpo, "title": "t",
                 "isCrossRepository": cruzado}
        json_em_shell = json.dumps(dados).replace("'", "'\\''")
        return f"case \"$1 $2\" in 'pr view') printf '%s' '{json_em_shell}'; exit 0;; esac\nexit 1\n"

    def gerar(self, etapa="merge-integracao", script=None, destino="revisor-exemplo", cobre="E1.5"):
        """(rc, stdout, stderr) do `gerar` real; `script`: o corpo do `gh` falso (padrão: PR 7 aberto, como no `gerar` real, com `Cartão: ABC-1`)."""
        env = com_gh_falso(dict(os.environ, HOME=str(self.tmp / "home")), script if script is not None else self.gh_do_pr())
        r = subprocess.run([sys.executable, str(FORGE_CHECK), "--raiz", str(self.tmp), "brief", "gerar", "--pedido", "exemplo",
                            "--destino", f"forge:{destino}", "--etapa", etapa, "--cobre", cobre, "--branch", "melhoria/x",
                            "--base", "develop"], capture_output=True, text=True, env=env, timeout=60)
        return r.returncode, r.stdout, r.stderr

    @staticmethod
    def secao(saida, titulo):
        return saida.split(f"## {titulo}", 1)[1].split("\n## ", 1)[0]


class ModeloDaIntegracao(Integracao):
    @falha_ate_o_codigo("o gerar ainda põe o PQ (push) da branch, as Formas de commit e o PREENCHER no Entregar da merge-integracao")
    def test_t1_sem_push_da_branch_sem_formas_e_sem_preencher_no_entregar(self):
        """T1 (molde de código fora): D1, D2, D3 e D4 do desenho."""
        rc, saida, _ = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("## Formas aceitas pelos hooks", saida)
        self.assertNotIn("git commit", saida)
        self.assertNotIn("(push)", saida)
        self.assertNotIn("refs/heads/melhoria/x", saida)
        self.assertNotIn("PREENCHER", self.secao(saida, "Entregar"))
        self.assertNotIn("\n- arquivos:", saida)

    @falha_ate_o_codigo("o Entregar da merge-integracao ainda é a linha PREENCHER aberta, sem o forge-fechar")
    def test_t2_entregar_fixo_manda_rodar_o_forge_fechar(self):
        """T2: o Entregar traz a citação da etapa e a linha fixa com `forge-fechar <id> --ref <branch>`."""
        rc, saida, _ = self.gerar()
        self.assertEqual(rc, 0, saida)
        entregar = self.secao(saida, "Entregar")
        self.assertIn("(E1.5)", entregar)
        self.assertIn("bin/forge-fechar exemplo --ref melhoria/x", entregar)
        self.assertEqual(len([linha for linha in entregar.splitlines() if linha.startswith("- ")]), 2, entregar)

    @falha_ate_o_codigo("o gerar ainda não monta os PQs do PR MERGED, do head na base, do CI do push e do cartão")
    def test_t3_pronto_quando_amarra_merged_sha_head_ci_e_cartao(self):
        """T3: PR 7, head H e `Cartão: ABC-1` viram os PQs; o <mergeCommit> do PQ-1 e o do PQ-2 são o mesmo marcador (A2)."""
        rc, saida, _ = self.gerar()
        self.assertEqual(rc, 0, saida)
        pronto = self.secao(saida, "Pronto quando")
        self.assertIn("gh pr view 7 --json state,mergeCommit", pronto)
        self.assertIn(f"git merge-base --is-ancestor {self.head} origin/develop", pronto)
        self.assertIn("gh run list --branch develop --event push", pronto)
        self.assertIn("| ABC-1 |", pronto)
        self.assertEqual(pronto.count("git merge-base --is-ancestor <mergeCommit> origin/develop"), 1, pronto)  # o PQ-2 de hoje, uma vez
        pq1 = next(linha for linha in pronto.splitlines() if "gh pr view 7" in linha)
        self.assertIn("<mergeCommit>", pq1)

    @falha_ate_o_codigo("sem gh o gerar ainda não monta as linhas do PR e do head na base, então não há PREENCHER nelas")
    def test_t4_sem_gh_as_linhas_do_pr_saem_com_preencher_e_rc_0(self):
        """T4: `gh` ausente (rc 127): rc 0, o PQ do `gh pr view` e o do head na base saem com PREENCHER no lugar do valor."""
        rc, saida, _ = self.gerar(script="echo 'gh: not found' >&2\nexit 127\n")
        self.assertEqual(rc, 0, saida)
        pronto = self.secao(saida, "Pronto quando")
        pr = [linha for linha in pronto.splitlines() if "gh pr view" in linha]
        self.assertEqual(len(pr), 1, pronto)
        self.assertIn("PREENCHER", pr[0])
        cabeca = [linha for linha in pronto.splitlines() if "--is-ancestor" in linha and "<mergeCommit>" not in linha]
        self.assertEqual(len(cabeca), 1, pronto)
        self.assertIn("PREENCHER", cabeca[0])
        self.assertNotIn("None", pronto)

    @falha_ate_o_codigo("o corpo do PR ainda não é lido pelo gerar: falta o PQ do cartão na forma fechada e o aviso no stderr")
    def test_t6_cartao_fora_da_forma_nao_chega_ao_comando_e_avisa(self):
        """T6 (A1, G-5): `Cartão:` com `;`, crase, `$(` ou `&&` não aparece no brief; o PQ do cartão sai com PREENCHER e há `aviso:`."""
        for cartao, pedaco in CARTAO_INJETADO:
            with self.subTest(cartao=cartao):
                rc, saida, erro = self.gerar(script=self.gh_do_pr(corpo=f"Resumo\n\nCartão: {cartao}\n"))
                self.assertEqual(rc, 0, saida)
                self.assertNotIn(pedaco, saida)
                linha = next((linha for linha in saida.splitlines() if "historico.md" in linha), "")
                self.assertIn("PREENCHER", linha, saida)
                self.assertIn("aviso:", erro)


PR_ERRADO = (("branch reusada, PR velho já MERGED", dict(estado="MERGED", numero=5)),
             ("PR de fork", dict(cruzado=True)),
             ("PR fechado", dict(estado="CLOSED")),
             ("head do PR diferente do da branch", dict()))


class AtaquesAoModelo(Integracao):
    """E1.1312: ataques 1 e 2 do E1.1309 (security-engineer), com a sonda de cada um, no `bin/forge-check` real e com o `gh` falso."""

    def com_origin(self):
        """`origin` local (bare, sem rede) com a branch no head da entrega: o `refs/remotes/origin/melhoria/x` existe."""
        bare = self.tmp.parent / (self.tmp.name + "-origin.git")
        self.addCleanup(lambda: __import__("shutil").rmtree(bare, ignore_errors=True))
        subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True)
        self.git("remote", "add", "origin", str(bare))
        self.git("push", "-q", "origin", "melhoria/x", "develop")
        self.git("fetch", "-q", "origin")

    @falha_ate_o_codigo("o gerar ainda não confere isCrossRepository, state OPEN nem headRefOid == origin/<branch> antes de amarrar o PR")
    def test_t7_pr_errado_leva_ao_preencher_nunca_a_pq_sobre_o_merge_antigo(self):
        """T7 (ataque 1): PR de branch reusada (MERGED), de fork, fechado ou com head diferente do origin/<branch>: PREENCHER e `aviso:`."""
        velho = self.git("rev-parse", "melhoria/x~1")
        for nome, campos in PR_ERRADO:
            with self.subTest(caso=nome):
                self.com_origin()
                if "estado" not in campos and "cruzado" not in campos:
                    campos = dict(campos, head=velho)
                elif campos.get("estado") == "MERGED":
                    campos = dict(campos, head=velho)
                rc, saida, erro = self.gerar(script=self.gh_do_pr(corpo="Cartão: VELHO-1", **campos))
                self.git("remote", "remove", "origin")
                self.assertEqual(rc, 0, saida)
                self.assertNotIn("VELHO-1", saida)
                self.assertNotIn(velho, saida)
                pronto = self.secao(saida, "Pronto quando")
                self.assertNotIn(f"gh pr view {campos.get('numero', 7)} --json", pronto)
                pr = [linha for linha in pronto.splitlines() if "gh pr view" in linha]
                self.assertEqual(len(pr), 1, pronto)
                self.assertIn("PREENCHER", pr[0])
                self.assertIn("aviso:", erro)

    @falha_ate_o_codigo("o corpo do PR ainda não é lido por linha, com [ \\t]* e token só: quebra de linha, NBSP e espaço interno atravessam")
    def test_t8_cartao_com_quebra_nbsp_ou_espaco_no_meio_nao_entra_no_pq(self):
        """T8 (ataque 2): `Cartão:\\nZZQ-9`, `Cartão:\\u00a0ZZQ-9` e `Cartão: ZZQ-9 Y` (um token só, por linha): sem PQ do cartão, com PREENCHER."""
        for corpo in ("Cartão:\nZZQ-9\n", "Cartão:\u00a0ZZQ-9\n", "Cartão: ZZQ-9 Y\n", "Cartão:\u2003ZZQ-9\n"):
            with self.subTest(corpo=corpo):
                rc, saida, erro = self.gerar(script=self.gh_do_pr(corpo=corpo))
                self.assertEqual(rc, 0, saida)
                self.assertNotIn("ZZQ-9", saida)
                linha = next((linha for linha in saida.splitlines() if "historico.md" in linha), "")
                self.assertIn("PREENCHER", linha, saida)
                self.assertIn("aviso:", erro)

    @falha_ate_o_codigo("o gerar ainda não monta o PQ do cartão: o fim de linha do corpo deve fechar o token, uma linha só no brief")
    def test_t9_cartao_com_fim_de_linha_vira_um_pq_de_uma_linha(self):
        """T9 (ataque 2, `$` do Python): `Cartão: ZZQ-9\\n` (e CRLF do editor web) vira um PQ só, com o token sem `\\n`/`\\r`, sem linha nova."""
        for fim in ("\n", "\r\n"):
            with self.subTest(fim=repr(fim)):
                rc, saida, _ = self.gerar(script=self.gh_do_pr(corpo=f"Resumo{fim}{fim}Cartão: ZZQ-9{fim}"))
                self.assertEqual(rc, 0, saida)
                linhas = [linha for linha in saida.splitlines() if "ZZQ-9" in linha]
                self.assertEqual(len(linhas), 1, saida)
                self.assertIn("| ZZQ-9 |", linhas[0])
                self.assertNotIn("PREENCHER", linhas[0])
                self.assertNotIn("\r", saida)

    @falha_ate_o_codigo("o PQ do cartão ainda não escapa o ponto: `A.1` casaria `AB1` no grep do integrador")
    def test_t10_ponto_do_cartao_nao_vira_curinga_no_grep(self):
        """T10 (ataque 2): `Cartão: A.1` sai com o ponto escapado (`A\\.1`) ou com `grep -F`; nunca o `| A.1 |` cru de regex."""
        rc, saida, _ = self.gerar(script=self.gh_do_pr(corpo="Cartão: A.1\n"))
        self.assertEqual(rc, 0, saida)
        linhas = [linha for linha in saida.splitlines() if "historico.md" in linha]
        self.assertEqual(len(linhas), 1, saida)
        self.assertNotIn("PREENCHER", linhas[0])
        escapado = "A\\.1" in linhas[0]
        fixo = " -F" in linhas[0] or "-cF" in linhas[0] or "-Fc" in linhas[0]
        self.assertTrue(escapado or (fixo and "| A.1 |" in linhas[0]), linhas[0])
        if not fixo:
            self.assertNotIn("| A.1 |", linhas[0])


class ControlesQueJaPassam(Integracao):
    """O que o PR 1 não pode mudar: vale hoje e deve valer depois."""

    def test_t5_pedido_de_merge_ao_dono_mantem_as_formas_e_o_pq_de_merge_uma_vez(self):
        """T5: só a `merge-integracao` muda; o PR homolog -> main, que o dono mescla, segue com Formas e `pq_de_merge`."""
        rc, saida, _ = self.gerar("pedido-de-merge-ao-dono")
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Formas aceitas pelos hooks (copie, não reescreva)", saida)
        self.assertEqual(saida.count("git merge-base --is-ancestor <mergeCommit> origin/develop"), 1, saida)

    def test_brief_de_codigo_mantem_formas_e_push(self):
        """O modelo é só da integração: o brief de `codigo` do mesmo pedido continua com as Formas e o PQ `(push)`."""
        rc, saida, _ = self.gerar("codigo", destino="dev-exemplo", cobre="E1.1", script="exit 1\n")
        self.assertEqual(rc, 0, saida)
        self.assertIn("## Formas aceitas pelos hooks", saida)
        self.assertIn("(push)", saida)

    def test_integracao_de_hoje_ja_traz_o_pq_de_merge_sem_pre_envio_nem_arquivos(self):
        """O que a merge-integracao já tem e fica: um PQ de ancestralidade do merge, sem `- arquivos:` nem PQ de pré-envio."""
        rc, saida, _ = self.gerar()
        self.assertEqual(rc, 0, saida)
        self.assertEqual(saida.count("git merge-base --is-ancestor <mergeCommit> origin/develop"), 1, saida)
        self.assertNotIn("\n- arquivos:", saida)
        self.assertNotIn("forge-check entrega", saida)
        self.assertNotIn("--mutantes", saida)


if __name__ == "__main__":
    unittest.main()
