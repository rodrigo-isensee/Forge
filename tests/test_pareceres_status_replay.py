"""v049 E1.2682 (achado A1 de docs/security/ameacas/v049-g2-parecer-status-v0.md, sonda S1): o status `success` antigo de um
papel, regravado igual (mesma descrição, mesmo `target_url`) depois do `failure` do mesmo papel, escondia o reprovado no CI
(`conferir_publicacao` em tests/catraca.py) e na leitura local (`vigentes` em bin/forge_pareceres.py), porque o registro M4.1
não guarda o id do status. A regra, igual nos dois leitores: cada comentário publicado vale para um status só. Os fluxos
legítimos da seção 4 da lista (publicação única, reprovado e depois aprovado noutro commit, republicação com comentário novo)
seguem valendo. Sem rede: o CI recebe as publicações já lidas e o local usa o `gh` falso de tests/test_forge_pareceres.py."""
import hashlib
import importlib.util
import sys
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))  # tests/ no caminho também no modo `tests.<módulo>`
import test_forge_pareceres as tfp  # noqa: E402  (o módulo, não as classes: os testes dele não rodam de novo aqui)

_spec = importlib.util.spec_from_file_location("catraca_replay", AQUI / "catraca.py")
catraca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catraca)
fp = catraca.forge_pareceres()

DONA, PR, RAMO = "dona", 41, "melhoria/x"
X, HEAD = "1" * 40, "2" * 40


def texto(commit, parecer="aprovado"):
    return (f"---\ntipo: revisao-seguranca\ncontrato: 1\npedido: v1\nbranch: {RAMO}\ncommit: {commit}\nparecer: {parecer}\n"
            f"revisor: r\ndata: 2026-12-17\n---\n# Parecer\nok\n")


def sha(t):
    return hashlib.sha256(fp.normalizar(t).encode()).hexdigest()


def status(corpo, ident, comentario, segundo, veredito="aprovado"):
    return {"context": "parecer-seguranca", "state": "success" if veredito == "aprovado" else "failure",
            "creator": {"login": DONA}, "created_at": f"2026-12-17T10:00:{segundo:02d}Z", "id": ident,
            "description": f"{veredito} · sha256 {sha(corpo)} · 0 bloqueantes · 0 recomendados",
            "target_url": f"https://github.com/{DONA}/forge/pull/{PR}#issuecomment-{comentario}"}


def comentario(corpo, ident):
    return {"id": ident, "html_url": f"https://github.com/{DONA}/forge/pull/{PR}#issuecomment-{ident}",
            "user": {"login": DONA}, "body": corpo}


def no_ci(arquivo, statuses, comentarios):
    pub = {"commits": [X, HEAD], "statuses": statuses, "comentarios": comentarios}
    return catraca.conferir_publicacao(fp, "revisao-seguranca", arquivo, PR, RAMO, DONA, pub)


class NoCi(unittest.TestCase):
    """A S1 na `conferir_publicacao`: 3 status `parecer-seguranca` da dona no commit X (success → 101, failure → 102, e o id 3
    igual ao id 1)."""
    aprovado, reprovado = texto(X), texto(X, "reprovado")

    def s1(self, replay=True):
        lista = [status(self.aprovado, 1, 101, 1), status(self.reprovado, 2, 102, 2, "reprovado")]
        if replay:
            lista.append(dict(lista[0], id=3, created_at="2026-12-17T10:00:03Z"))
        return {X: lista}, [comentario(self.aprovado, 101), comentario(self.reprovado, 102)]

    def test_s1_sem_replay_o_failure_barra(self):
        self.assertEqual(no_ci(self.aprovado, *self.s1(replay=False)), "diverge")

    def test_r12_status_regravado_apos_reprovado_nao_vale(self):
        self.assertEqual(no_ci(self.aprovado, *self.s1()), "diverge")

    def test_regravado_noutro_commit_do_pr_nao_vale(self):
        """O id 3 no head, com a descrição e o `target_url` do id 1 de X: o comentário 101 segue apontado por dois status (a
        origem diferente do `commit:` já o barrava; o teste fixa que a regra nova não o solta)."""
        statuses, comentarios = self.s1(replay=False)
        statuses[HEAD] = [dict(statuses[X][0], id=3, created_at="2026-12-17T10:00:03Z")]
        self.assertEqual(no_ci(self.aprovado, statuses, comentarios), "diverge")

    def test_legitimo_publicacao_unica_vale(self):
        self.assertEqual(no_ci(self.aprovado, {X: [status(self.aprovado, 1, 101, 1)]}, [comentario(self.aprovado, 101)]),
                         "vale")

    def test_legitimo_reprovado_em_x_e_aprovado_no_head_vale(self):
        """Fluxo 3: o portão reprova em X, o autor corrige e o portão aprova no head com um comentário novo."""
        novo = texto(HEAD)
        statuses = {X: [status(self.reprovado, 1, 101, 1, "reprovado")], HEAD: [status(novo, 2, 102, 2)]}
        self.assertEqual(no_ci(novo, statuses, [comentario(self.reprovado, 101), comentario(novo, 102)]), "vale")

    def test_r12_mesmo_sha256_dois_comentarios_vale_o_mais_novo(self):
        """Fluxo 4 (C12): o mesmo texto republicado, com comentário novo e status novo, não é regravação."""
        statuses = {X: [status(self.aprovado, 1, 101, 1), status(self.aprovado, 2, 102, 2)]}
        comentarios = [comentario(self.aprovado, 101), comentario(self.aprovado, 102)]
        self.assertEqual(no_ci(self.aprovado, statuses, comentarios), "vale")

    def test_commit_repetido_na_lista_nao_duplica_o_status(self):
        """O mesmo status lido duas vezes (o commit duas vezes em `commits`) é um status só: conta o id, não a leitura."""
        pub = {"commits": [X, X, HEAD], "statuses": {X: [status(self.aprovado, 1, 101, 1)]},
               "comentarios": [comentario(self.aprovado, 101)]}
        self.assertEqual(catraca.conferir_publicacao(fp, "revisao-seguranca", self.aprovado, PR, RAMO, DONA, pub), "vale")

    def test_status_sem_target_url_no_contexto_nao_dispara(self):
        """Um status do contexto sem `target_url` (mais velho) não aponta comentário nenhum: não conta como repetição."""
        sem_url = dict(status(self.aprovado, 1, 0, 1), target_url=None)
        statuses = {X: [sem_url, status(self.aprovado, 2, 101, 2)]}
        self.assertEqual(no_ci(self.aprovado, statuses, [comentario(self.aprovado, 101)]), "vale")

    def test_status_de_outro_contexto_no_mesmo_comentario_nao_conta(self):
        """A regra olha só os status do contexto do tipo: o de outro contexto apontando o mesmo comentário não a dispara."""
        outro = dict(status(self.aprovado, 2, 101, 2), context="parecer-qa")
        statuses = {X: [status(self.aprovado, 1, 101, 1), outro]}
        self.assertEqual(no_ci(self.aprovado, statuses, [comentario(self.aprovado, 101)]), "vale")


class NaLeituraLocal(tfp.GhFalso):
    """A S1 no `vigentes`: o registro M4.1 tem as duas publicações legítimas, e a regravação repete a linha da primeira."""
    URL, publicado, registrar = tfp.Ler.URL, tfp.Ler.publicado, tfp.Ler.registrar
    commit, em, vigentes = tfp.Vigentes.commit, tfp.Vigentes.em, tfp.Vigentes.vigentes

    def setUp(self):
        super().setUp()
        self.a = self.sha
        self.b = self.commit("b")  # o head, filho de a
        self.estado(prs=[self.estado()["prs"][0] | {"headRefOid": self.b}], pr_view={
            "number": 7, "headRefName": tfp.BRANCH, "url": "https://github.com/dono/repo/pull/7",
            "commits": [{"oid": self.a}, {"oid": self.b}]})

    def regravado(self, origem, segundo, sha=None):
        return sha or origem[0], origem[1] | {"created_at": f"2026-11-27T10:00:{segundo:02d}Z", "id": segundo}

    def test_s1_sem_replay_o_failure_barra(self):
        lido = self.vigentes(self.em(self.a, 1), self.em(self.a, 2, state="failure", veredito="reprovado"))
        self.assertEqual(lido["review"][0], "reprovado")

    def test_c0_status_regravado_apos_reprovado_nao_vale(self):
        antigo = self.em(self.a, 1)
        lido = self.vigentes(antigo, self.em(self.a, 2, state="failure", veredito="reprovado"), self.regravado(antigo, 3))
        self.assertEqual(lido["review"][:3], (None, "comentário apontado por mais de um status do contexto (A1, v049 E1.2682)",
                                              self.a))
        self.assertEqual(lido["review"][3:], (None, None, None))

    def test_regravado_noutro_commit_do_pr_nao_vale(self):
        antigo = self.em(self.a, 1)
        lido = self.vigentes(antigo, self.em(self.a, 2, state="failure", veredito="reprovado"),
                             self.regravado(antigo, 3, sha=self.b))
        self.assertIn("A1", lido["review"][1])

    def test_legitimo_publicacao_unica_vale(self):
        self.assertEqual(self.vigentes(self.em(self.a, 1))["review"][0], "aprovado")

    def test_legitimo_reprovado_em_a_e_aprovado_no_head_vale(self):
        lido = self.vigentes(self.em(self.a, 1, state="failure", veredito="reprovado"), self.em(self.b, 2))
        self.assertEqual(lido["review"][0], "aprovado")

    def test_mesmo_texto_republicado_vale_o_mais_novo(self):
        """C12: `em` cria um comentário por status (601, 602), com o mesmo corpo."""
        lido = self.vigentes(self.em(self.a, 1), self.em(self.a, 2))
        self.assertEqual(lido["review"][:2], ("aprovado", self.URL.format(602)))

    def test_status_sem_target_url_no_contexto_nao_dispara(self):
        """Um status do contexto sem `target_url` (mais velho) não aponta comentário nenhum: não conta como repetição."""
        sem_url = {"context": "parecer-review", "state": "success", "creator": {"login": "dono"}, "id": 1,
                   "created_at": "2026-11-27T10:00:01Z",
                   "description": "aprovado · sha256 " + "0" * 64 + " · 0 bloqueantes · 0 recomendados"}
        self.assertEqual(self.vigentes((self.a, sem_url), self.em(self.a, 2))["review"][0], "aprovado")

    def test_mais_novo_sem_target_url_nao_vale_sem_recusa(self):
        """O status mais novo sem `target_url` segue para a conferência de sempre (M6.1), sem derrubar a leitura."""
        sem_url = {"context": "parecer-review", "state": "success", "creator": {"login": "dono"}, "id": 3,
                   "created_at": "2026-11-27T10:00:03Z",
                   "description": "aprovado · sha256 " + "0" * 64 + " · 0 bloqueantes · 0 recomendados"}
        lido = self.vigentes(self.em(self.a, 1), (self.a, sem_url))
        self.assertEqual(lido["review"][0], None)
        self.assertIn("target_url", lido["review"][1])


if __name__ == "__main__":
    unittest.main()
