"""v049 E1.1316: testes antes do código do PR 2 do BRIEF-INTEGRACAO-MODELO (T7 a T10 do desenho E1.1298) e dos ataques 3 e 4 do
E1.1309. O selo (`forge-check brief <arquivo>`, a mesma `avaliar_brief` do `brief selar`) de um brief com `Etapa: merge-integracao`
recusa: a linha `arquivos:`, a leitura da branch remota do cabeçalho (o `forge-fechar` a apaga), `refs/pull/` fora de `ls-remote` ou
`fetch`, e o `n`, o head e o cartão fora da forma fechada. O brief de `Etapa: codigo` não muda.

Obrigações: T7 a T10 (desenho) e ataques 3 e 4 (modelo de ameaças), cada um com a sonda; AR-2 (o ramo de recusa tem teste de
comportamento) e AR-15/AR-10 (lista negativa: matriz de fugas e corpus de legítimos que não pode ser recusado).
Os testes marcados `expectedFailure` falham de propósito até o código do PR 2 existir; quem o escreve tira a marca (o sucesso
inesperado derruba o módulo e avisa). Os controles já passam. Biblioteca padrão, `forge-check` real por subprocesso, sem rede."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_etapa_do_brief import Base, ETAPAS, SHA  # noqa: E402

H40 = "fedcba9876543210fedcba9876543210fedcba98"
BRANCH = "melhoria/x"
PQ_PR = """PQ-1 (pr): `gh pr view 7 --json state,mergeCommit --jq '.state+" "+.mergeCommit.oid'` · espera: igual 'MERGED %s'""" % SHA
PQS_MODELO = (
    PQ_PR,
    f"PQ-2 (cmd): `git merge-base --is-ancestor {SHA} origin/develop` · espera: rc=0",
    f"PQ-3 (cmd): `git merge-base --is-ancestor {H40} origin/develop` · espera: rc=0",
    f"PQ-4 (pr): `gh run list --branch develop --event push --commit {SHA} --json conclusion --jq '.[0].conclusion'` · espera: igual 'success'",
    "PQ-5 (cmd): `grep -c '| ABC-1 | [^|]* | Pronto |' ~/.forge-contrib/docs/kanban/historico.md` · espera: linhas>=1",
)
ENTREGAR_MODELO = ("- \"E1.5 (revisor-exemplo, outra instância): merge na develop.\" (E1.5)",
                   "- E1.5: integrar pelo `bin/forge-fechar exemplo --ref melhoria/x`: entrega só o estado MERGED, o sha do merge, "
                   "o CI do push no merge e o cartão movido")


def brief_de(etapa, entregar=ENTREGAR_MODELO, pqs=PQS_MODELO, ler=("- o pedido.",)):
    tipo = "codigo" if etapa == "codigo" else "merge"
    return (f"Agente destino: forge:revisor-exemplo\nPedido: exemplo\nTipo: {tipo}\nBranch: {BRANCH}   Base: develop   Base-sha: {SHA}\n"
            f"Etapa: {etapa}   Cobre: E1.5\n\n## Objetivo\nExemplo.\n\n## Ler\n" + "".join(f"{x}\n" for x in ler)
            + "\n## Entregar\n" + "".join(f"{x}\n" for x in entregar)
            + "\n## Fora do escopo (outras etapas do pedido, sem a marca; R-BRIEF)\n"
            + "".join(f"- {t} · outra etapa do pedido; continua nele\n" for e, t in ETAPAS.items() if e != "E1.5")
            + '\n## Decisões e restrições\n- DECISÃO DO DONO (2026-01-01): "A".\n\n## Pronto quando\n'
            + "".join(f"- {pq}\n" for pq in pqs) + "\n## Relatório\nAté 8 linhas.\n")


class Selo(Base):
    def reprovados(self, casos):
        """Os casos que o selo NÃO recusou (rc != 1): lista vazia = todos recusados. Sem subTest: o expectedFailure não os mistura."""
        return [nome for nome, texto in casos.items() if self.conferir(texto)[0] != 1]

    def aprovados(self, casos):
        """Os casos legítimos que o selo recusou (rc != 0), com a saída: vazio = nenhum falso positivo."""
        saidas = {nome: self.conferir(texto) for nome, texto in casos.items()}
        return {nome: s for nome, (rc, s) in saidas.items() if rc != 0}

    def integracao(self, pqs=PQS_MODELO, entregar=ENTREGAR_MODELO, ler=("- o pedido.",)):
        return brief_de("merge-integracao", entregar, pqs, ler)

    def com_pq(self, antigo, novo):
        """O brief modelo com um PQ trocado (uma só mudança em relação ao controle verde)."""
        return self.integracao(pqs=tuple(novo if pq == antigo else pq for pq in PQS_MODELO))


class Controles(Selo):
    """Já passam hoje: o que o PR 2 não pode quebrar e a prova de que a base de comparação é verde (a recusa vem de UMA mudança)."""

    def test_o_brief_modelo_de_integracao_passa_ida_e_volta(self):  # T10 (o `gerar` do PR 1 ainda não existe: a forma dele, à mão)
        rc, saida = self.conferir(self.integracao())
        self.assertEqual(rc, 0, saida)

    def test_arquivos_e_push_da_branch_num_brief_de_codigo_passam(self):  # T7 (controle): a recusa vale só na integração
        entregar = ("- \"E1.5 (revisor-exemplo, outra instância): X (E1.5)\"", "- arquivos: tests/x.py")
        pqs = ("PQ-1 (push): `git ls-remote origin refs/heads/melhoria/x` igual ao head local.",
               "PQ-2 (cmd): `git ls-remote origin refs/pull/5/head` · espera: rc=0")
        rc, saida = self.conferir(brief_de("codigo", entregar, pqs))
        self.assertEqual(rc, 0, saida)

    def test_corpus_de_legitimos_do_pull_nao_e_recusado(self):  # ataque 4: o que a correção não pode recusar
        legitimos = {
            "ls-remote": "git ls-remote origin refs/pull/5/head",
            "fetch sem refs": "git fetch origin pull/5/head",
            "fetch com refspec e uso": "git fetch origin +refs/pull/5/head:refs/x && git rev-parse refs/x",
            "gh headRefOid": "gh pr view 5 --json headRefOid",
        }
        casos = {nome: self.com_pq(PQS_MODELO[2], f"PQ-3 (cmd): `{cmd}` · espera: rc=0") for nome, cmd in legitimos.items()}
        recusados = self.aprovados(casos)
        self.assertEqual(recusados, {})

    def test_outra_branch_no_ls_remote_nao_e_a_do_cabecalho(self):  # controle: só a branch do cabeçalho conta (sem falso positivo)
        pq = "PQ-6 (cmd): `git ls-remote origin refs/heads/outra` · espera: linhas=1"
        rc, saida = self.conferir(self.integracao(pqs=PQS_MODELO + (pq,)))
        self.assertEqual(rc, 0, saida)

    def test_valores_legitimos_nos_limites_da_forma_passam(self):  # controle: fronteiras de dentro (n com 9 dígitos, cartão com 80 e ponto)
        casos = {"n 9 dígitos": self.com_pq(PQ_PR, PQ_PR.replace("pr view 7 ", "pr view 123456789 ")),
                 "n 1": self.com_pq(PQ_PR, PQ_PR.replace("pr view 7 ", "pr view 1 ")),
                 "cartão com ponto, hífen e _": self.com_pq(PQS_MODELO[4], PQS_MODELO[4].replace("ABC-1", "A.b_c-9")),
                 "cartão de 80": self.com_pq(PQS_MODELO[4], PQS_MODELO[4].replace("ABC-1", "A" * 80))}
        self.assertEqual(self.aprovados(casos), {})


class RecusaDoModeloDeCodigo(Selo):
    """T7 e T8: a linha `arquivos:` e a leitura da branch do cabeçalho no brief de integração (hoje o selo as aceita)."""

    @unittest.expectedFailure
    def test_arquivos_na_integracao_reprova_em_qualquer_escrita(self):  # T7 e a matriz de escritas (ataque 4)
        escritas = ("- arquivos: bin/x", "-  arquivos: bin/x", "* arquivos: bin/x", "- **arquivos:** bin/x", "- Arquivos: bin/x")
        casos = {e: self.integracao(entregar=ENTREGAR_MODELO + (e,)) for e in escritas}
        self.assertEqual(self.reprovados(casos), [])

    @unittest.expectedFailure
    def test_leitura_da_branch_remota_do_cabecalho_reprova_com_qualquer_rotulo(self):  # T8 e a matriz de fugas do (push)
        formas = {
            "push refs/heads": "PQ-6 (push): `git ls-remote origin refs/heads/melhoria/x` igual ao head local.",
            "push sem refs/heads": "PQ-6 (push): `git ls-remote origin melhoria/x` igual ao head local.",
            "push --heads": "PQ-6 (push): `git ls-remote --heads origin melhoria/x` igual ao head local.",
            "cmd refs/heads": "PQ-6 (cmd): `git ls-remote origin refs/heads/melhoria/x` · espera: linhas=1",
            "cmd rev-parse origin/B": "PQ-6 (cmd): `git rev-parse origin/melhoria/x` · espera: rc=0",
            "pr rev-parse origin/B": "PQ-6 (pr): `git rev-parse origin/melhoria/x` · espera: rc=0",
        }
        casos = {nome: self.integracao(pqs=PQS_MODELO + (pq,)) for nome, pq in formas.items()}
        self.assertEqual(self.reprovados(casos), [])


class RefsPull(Selo):
    """T9 e ataque 4: `refs/pull/` só dentro do argumento de `ls-remote` ou `fetch`, por ocorrência, com ou sem `refs/`, em todo o brief."""
    FUGAS = {
        "rev-parse refs/pull": "git rev-parse refs/pull/5/head",
        "ls-remote e rev-parse na mesma linha (A4)": "git ls-remote origin refs/pull/5/head && git rev-parse refs/pull/5/head",
        "ls-remote e log com ponto e vírgula": "git ls-remote origin refs/pull/5/head; git log refs/pull/5/head",
        "pull sem refs/ (DWIM)": "git rev-parse pull/5/head",
        "origin/pull": "git rev-parse origin/pull/5/head",
        "merge em vez de head": "git rev-parse refs/pull/5/merge",
        "log": "git log -1 refs/pull/5/head",
        "cat-file": "git cat-file -t refs/pull/5/head",
        "merge-base": "git merge-base --is-ancestor refs/pull/5/head origin/develop",
        "checkout": "git checkout refs/pull/5/head",
        "fetch e uso do nome pull": "git fetch origin +refs/pull/5/head:refs/x && git rev-parse refs/pull/5/head",
    }

    @unittest.expectedFailure
    def test_pull_fora_de_ls_remote_ou_fetch_reprova_no_pronto_quando(self):  # T9
        casos = {n: self.com_pq(PQS_MODELO[2], f"PQ-3 (cmd): `{cmd}` · espera: rc=0") for n, cmd in self.FUGAS.items()}
        self.assertEqual(self.reprovados(casos), [])

    @unittest.expectedFailure
    def test_pull_com_outro_rotulo_de_pq_reprova(self):  # dimensão "rótulo": push e pr também
        casos = {rot: self.integracao(pqs=PQS_MODELO + (f"PQ-6 ({rot}): `git rev-parse refs/pull/5/head` · espera: rc=0",))
                 for rot in ("push", "pr", "cmd")}
        self.assertEqual(self.reprovados(casos), [])

    @unittest.expectedFailure
    def test_pull_no_entregar_e_no_ler_reprova(self):  # a checagem lê o brief inteiro, não só o Pronto quando (D4 vem do Entregar)
        uso = "- rode `git rev-parse refs/pull/5/head` e confira"
        casos = {"entregar": self.integracao(entregar=ENTREGAR_MODELO + (uso,)), "ler": self.integracao(ler=("- o pedido.", uso))}
        self.assertEqual(self.reprovados(casos), [])

    def test_pull_num_brief_de_codigo_nao_e_recusado(self):  # controle (o desenho limita o (c) à integração)
        pqs = ("PQ-1 (cmd): `git rev-parse refs/pull/5/head` · espera: rc=0",)
        rc, saida = self.conferir(brief_de("codigo", ("- X (E1.5)",), pqs))
        self.assertEqual(rc, 0, saida)


class FormaDosValores(Selo):
    """Ataque 3: o brief preenchido à mão não reabre a injeção. n do PR, head e cartão passam pela forma fechada também no selo."""

    @unittest.expectedFailure
    def test_n_do_pr_fora_da_forma_reprova(self):  # T9b
        ns = ("7;id", "-1", "0", "07", "1234567890", "$(id)", "x", "7 8", "`id`")
        casos = {n: self.com_pq(PQ_PR, PQ_PR.replace("gh pr view 7 ", f"gh pr view {n} ")) for n in ns}
        self.assertEqual(self.reprovados(casos), [])

    @unittest.expectedFailure
    def test_head_do_is_ancestor_sem_40_hex_reprova(self):  # T9b e A3
        heads = ("HEAD", "main", H40[:39], H40 + "0", H40.upper(), "$(git rev-parse HEAD)", f"{H40};id", H40[:7])
        casos = {h: self.com_pq(PQS_MODELO[2], PQS_MODELO[2].replace(H40, h)) for h in heads}
        self.assertEqual(self.reprovados(casos), [])

    @unittest.expectedFailure
    def test_cartao_do_grep_fora_da_forma_reprova(self):  # T9b e T6 no selo
        cartoes = ("$(id)", "`id`", "X'", "A B", "X;rm", "-A", ".x", "A" * 81, "A|B")
        casos = {c: self.com_pq(PQS_MODELO[4], PQS_MODELO[4].replace("ABC-1", c)) for c in cartoes}
        self.assertEqual(self.reprovados(casos), [])


if __name__ == "__main__":
    unittest.main()
