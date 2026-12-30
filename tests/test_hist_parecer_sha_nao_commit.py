"""HIST-PARECER-SHA-NAO-COMMIT (v049 E1.2808, PR-1, só a leitura): a linha `parecer conferido X` gravada com o sha do blob do parecer
sai do `## Histórico` só por uma linha posterior `parecer conferido C (... no lugar do blob <h>)` com C commit e X o blob, em C, de
um arquivo do `git diff C^1 C`; C vale na posição de X. Sem correção válida, a falha fechada segue, com a mensagem que separa o
objeto que não é commit do ausente. Casos do modelo de ameaças docs/security/ameacas/v049-hist-parecer-sha-nao-commit.md (A1 a A8,
A13, A14 e o corpus legítimo). Repositório temporário."""
import ast
import hashlib
import itertools
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import RAIZ, git  # noqa: E402
from test_pre_envio_brief import fc  # noqa: E402  (o bin/forge-check carregado como módulo)
from test_revisor_wt import ComParecer, MARCAS, PARECER  # noqa: E402
from test_volta_por_delta import SHA_FALSO  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

REVIEW, SEGURANCA = "docs/reviews/x.md", "docs/security/x.md"
AUSENTE = "o git não lê o commit nem o pai dele; rode git fetch origin {} (VOLTAS-REVISOR-WT)"


def linha(sha, resto="(review E1.1 aprovado)", minuto=10):
    return f"- 2026-12-18 10:{minuto}: PR 1579 parecer conferido {sha} {resto}\n"


def correcao(c, h, pr="1579"):
    """A forma real da linha de 10:24 do v049."""
    return (f"- 2026-12-18 10:24: ERRO-JARVIS: a linha de 10:14 gravou o sha do blob do parecer, não o commit; correção, mesmo "
            f"veredito: PR {pr} parecer conferido {c} (segurança E1.2792, no lugar do blob {h}).\n")


def maiusculo(sha):
    """O menor prefixo de 8 ou mais de sha com letra, em maiúscula: `sha[:8].upper()` só de dígitos é o próprio prefixo válido
    (TESTE-HIST-PARECER-INSTAVEL, cerca de 2,3% dos blobs; h='08657484' no CI do PR 1604)."""
    return next(sha[:k] for k in range(8, len(sha) + 1) if not sha[:k].isdigit()).upper()


def texto(*linhas, antes=""):
    return f"# Pedido p1\n\n## Escopo\n- E1. x\n{antes}\n## Histórico\n- 2026-12-18 10:00: aberto\n{''.join(linhas)}"


class Base(ComParecer):
    def setUp(self):
        super().setUp()
        fc.NOMES_DO_CONFERIDO.clear()
        self.p1 = self.parecer("r1")
        self.x = self.blob(self.p1)

    def blob(self, commit, arquivo=REVIEW):
        return git("rev-parse", f"{commit}:{arquivo}", cwd=self.repo).stdout.strip()

    def ler(self, *linhas, antes=""):
        return fc.ultimos_do_historico(self.repo, texto(*linhas, antes=antes), "melhoria/x", "HEAD")

    def commit_com_entrada(self, modo, sha, arquivo):
        """Um commit cujo arquivo é a entrada `modo` crua apontando para `sha` (o gitlink ou o commit posto como blob)."""
        git("update-index", "--add", "--cacheinfo", f"{modo},{sha},{arquivo}", cwd=self.repo)
        git("commit", "-q", "-m", "entrada crua", cwd=self.repo)
        return self.head()


class Leitura(Base):
    def test_corpus_a_correcao_real_tira_o_blob_e_poe_o_commit(self):  # corpus legítimo (linhas 5267 e 5276 do v049)
        self.assertEqual(self.ler(linha(self.x), correcao(self.p1, self.x[:8])), ({REVIEW: self.p1}, []))
        self.assertEqual(self.ler(linha(self.x), correcao(self.p1, self.x)), ({REVIEW: self.p1}, []))  # 40 caracteres

    def test_sem_correcao_segue_ilegivel_e_diz_que_nao_e_commit(self):  # falha fechada; a mensagem não manda buscar
        self.assertEqual(self.ler(linha(self.x)), ({}, [self.x]))
        self.assertEqual(fc.motivo_do_ilegivel(self.repo, self.x),
                         f"não é commit (blob): grave depois dele `parecer conferido <commit do parecer> (no lugar do blob "
                         f"{self.x[:8]})` (HIST-PARECER-SHA-NAO-COMMIT)")
        self.assertEqual(fc.motivo_do_ilegivel(self.repo, SHA_FALSO), AUSENTE.format(SHA_FALSO))  # o ausente: o git fetch do próprio sha
        self.assertEqual(fc.motivo_do_ilegivel(self.repo, self.base), AUSENTE.format(self.base))  # o commit sem pai também

    def test_a1_commit_ausente_nunca_sai_pela_correcao(self):
        self.assertEqual(self.ler(linha(SHA_FALSO), correcao(self.p1, SHA_FALSO[:8])), ({REVIEW: self.p1}, [SHA_FALSO]))

    def test_a1_gitlink_ou_apagado_com_o_sha_nao_vinculam(self):  # o sha de um submódulo ou do apagado não é blob
        c = self.commit_com_entrada("160000", SHA_FALSO, "sub")
        self.assertEqual(self.ler(linha(SHA_FALSO), correcao(c, SHA_FALSO[:8]))[1], [SHA_FALSO])
        git("rm", "-q", "--cached", "sub", cwd=self.repo)
        apaga = self.commitar({}, "apaga o submódulo")
        zeros = "0" * 40
        self.assertEqual(self.ler(linha(zeros), correcao(apaga, zeros[:8]))[1], [zeros])

    def test_a2_commit_legivel_nunca_sai_nem_posto_como_blob(self):
        p2 = self.parecer("r2", parecer="reprovado")
        c = self.commit_com_entrada("100644", p2, "docs/reviews/falso.md")  # C "grava" o commit P2 como se fosse blob
        ultimos, ilegiveis = self.ler(linha(p2), correcao(c, p2[:8]))
        self.assertEqual((ultimos[REVIEW], ilegiveis), (p2, []))

    def test_a3_blob_de_outro_arquivo_ou_de_outra_rodada_nao_vincula(self):
        s = self.parecer("s1", arquivo=SEGURANCA, data="2026-11-07")  # outro texto: outro blob
        xs = self.blob(s, SEGURANCA)
        self.assertEqual(self.ler(linha(xs), correcao(self.p1, xs[:8])), ({REVIEW: self.p1}, [xs]))  # a correção sem efeito conta
        p2 = self.parecer("r2", parecer="reprovado")  # a rodada seguinte: o mesmo arquivo, outro blob
        self.assertEqual(self.ler(linha(self.x), correcao(p2, self.x[:8])), ({REVIEW: p2}, [self.x]))

    def test_a4_o_texto_do_pr_nao_decide(self):
        self.assertEqual(self.ler(linha(self.x), correcao(self.p1, self.x[:8], pr="9999")),
                         self.ler(linha(self.x), correcao(self.p1, self.x[:8])))

    def test_a5_prefixo_curto_maiusculo_ou_de_outro_sha_nao_tira(self):
        for h in (self.x[:6], maiusculo(self.x), "deadbee"):
            with self.subTest(h=h):
                self.assertEqual(self.ler(linha(self.x), correcao(self.p1, h)), ({REVIEW: self.p1}, [self.x]))
        x2 = self.x[:8] + ("1" if self.x[8] != "1" else "2") * 32  # o mesmo prefixo de 8, que C não grava
        self.assertEqual(self.ler(linha(x2), linha(self.x), correcao(self.p1, self.x[:8])), ({REVIEW: self.p1}, [x2]))

    def test_a5_prefixo_so_de_digitos_o_maiusculo_tem_letra(self):  # TESTE-HIST-PARECER-INSTAVEL: o vermelho de antes, fixo
        datas = (f"{a}-{m:02d}-{d:02d}" for a, m, d in itertools.product(range(2026, 2031), range(1, 13), range(1, 29)))
        data = next(d for d in datas if self.sha_do_blob(d)[:8].isdigit())  # um parecer cujo blob começa por 8 dígitos
        p = self.parecer("digitos", data=data)
        x = self.blob(p)
        self.assertTrue(x[:8].isdigit(), x)
        self.assertEqual(self.ler(linha(x), correcao(p, x[:8].upper())), ({REVIEW: p}, []))  # o de antes: a correção válida tira
        h = maiusculo(x)
        self.assertEqual((len(h) > 8, h.lower() == x[:len(h)], h != h.lower()), (True, True, True))
        self.assertEqual(self.ler(linha(x), correcao(p, h)), ({REVIEW: p}, [x]))

    def sha_do_blob(self, data):
        conteudo = PARECER.format(branch="melhoria/x", commit=self.c1, parecer="aprovado", data=data).encode()
        return hashlib.sha1(b"blob %d\0" % len(conteudo) + conteudo).hexdigest()

    def test_a6_correcao_antes_da_linha_ou_fora_do_historico_nao_tira(self):
        self.assertEqual(self.ler(correcao(self.p1, self.x[:8]), linha(self.x)), ({REVIEW: self.p1}, [self.x]))
        self.assertEqual(self.ler(linha(self.x), antes=correcao(self.p1, self.x[:8])), ({}, [self.x]))

    def test_a7_a_correcao_vale_na_posicao_da_linha_corrigida(self):
        p2 = self.parecer("r2", parecer="reprovado")
        self.assertEqual(self.ler(linha(self.x), linha(p2, minuto=20), correcao(self.p1, self.x[:8])), ({REVIEW: p2}, []))
        self.assertEqual(self.ler(linha(self.x), correcao(self.p1, self.x[:8])), ({REVIEW: self.p1}, []))

    def test_a8_dois_shas_ou_duas_marcas_na_linha_nao_corrigem(self):
        p2 = self.parecer("r2", parecer="reprovado")
        dois_shas = correcao(p2, self.x[:8]).replace(").", f"); depois parecer conferido {self.p1}.")  # o último é o C que vincula
        self.assertEqual(self.ler(linha(self.x), dois_shas), ({REVIEW: self.p1}, [self.x]))
        duas_marcas = correcao(self.p1, self.x[:8]).replace(").", f", no lugar do blob {self.x[:8]}).")
        self.assertEqual(self.ler(linha(self.x), duas_marcas), ({REVIEW: self.p1}, [self.x]))

    def test_a13_chamadas_do_git_crescem_com_as_linhas(self):
        linhas = [linha(self.p1)] * 160 + [linha(self.x)] * 20 + [correcao(self.p1, self.x[:8])] * 20
        with mock.patch.object(fc, "git", wraps=fc.git) as chamado:
            self.assertEqual(self.ler(*linhas), ({REVIEW: self.p1}, []))
        self.assertLessEqual(chamado.call_count, len(linhas) + 20 + 1)

    def test_a14_um_so_leitor_e_os_dois_dao_os_mesmos_shas(self):
        fonte = (RAIZ / "bin" / "forge-check").read_text(encoding="utf-8")
        funcoes = {f.name: f for f in ast.walk(ast.parse(fonte)) if isinstance(f, ast.FunctionDef)}
        dentro = {n.lineno for n in ast.walk(funcoes["conferidos_do_historico"]) if isinstance(n, ast.Name) and n.id == "PARECER_CONFERIDO"}
        usos = {n.lineno for n in ast.walk(ast.parse(fonte)) if isinstance(n, ast.Name) and n.id == "PARECER_CONFERIDO"}
        self.assertEqual(len(dentro), 1)
        self.assertEqual(len(usos - dentro), 1)  # só a definição
        lido = texto(linha(self.x), correcao(self.p1, self.x[:8]))
        self.assertEqual(fc.merges_nao_conferidos(self.repo, lido, "HEAD", "HEAD", None)[1], {self.p1})


class PrEVolta(Base):
    def test_pr_honra_a_correcao_e_sem_ela_diz_que_nao_e_commit(self):
        git("merge", "-q", "--no-edit", self.p1, cwd=self.repo)
        self.gravar_pedido(extra=linha(self.x))
        rc, saida = self.check("pr", "x", "--ref", "melhoria/x")
        self.assertIn(f"docs/pedidos: parecer conferido {self.x[:7]}: não é commit (blob): grave depois dele", saida)
        self.assertNotEqual(rc, 0)
        self.gravar_pedido(extra=linha(self.x) + correcao(self.p1, self.x[:8]))
        rc, saida = self.check("pr", "x", "--ref", "melhoria/x")
        self.assertEqual([l for l in saida.splitlines() if any(m in l for m in MARCAS)], [])

    def test_volta_le_a_correcao_e_a_falha_fechada_segue_sem_ela(self):
        fora = fc.conferidos_fora_da_ref(self.repo, texto(linha(self.x)), "HEAD", "melhoria/x")
        self.assertEqual(fora[0], None)
        self.assertIn(f"parecer conferido {self.x[:7]}: não é commit (blob)", fora[1])
        self.assertEqual(fc.conferidos_fora_da_ref(self.repo, texto(linha(self.x), correcao(self.p1, self.x[:8])), "HEAD", "melhoria/x"),
                         ({REVIEW: self.p1}, None))


if __name__ == "__main__":
    unittest.main()
