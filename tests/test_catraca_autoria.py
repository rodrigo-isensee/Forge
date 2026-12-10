"""v049 E1.1045 (PR-1 do desenho CATRACA-APROVADO-FORJADO-SEM-AUTORIA; ADR 0019, Emenda CA): a conferência pura da
publicação de um parecer que aprova, `conferir_publicacao` em tests/catraca.py, ainda sem chamador (o PR-4 a liga no modo
`pareceres`). Ataques A1 a A7 do desenho na unidade: sem rede, sem `gh`, sem git; as publicações entram já lidas, na forma
que o passo do workflow do PR-2 grava (commits do PR, statuses de cada commit e comentários do PR)."""
import hashlib
import importlib.util
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("catraca_autoria", AQUI / "catraca.py")
catraca = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(catraca)
fp = catraca.forge_pareceres()

DONA, PR, RAMO = "dona", 41, "melhoria/x"
BASE, C1, HEAD = "b" * 40, "1" * 40, "2" * 40


def texto(tipo="review", commit=HEAD, parecer="aprovado", branch=RAMO, resto="ok"):
    return (f"---\ntipo: {tipo}\ncontrato: 1\npedido: v1\nbranch: {branch}\ncommit: {commit}\nparecer: {parecer}\n"
            f"revisor: r\ndata: 2026-12-08\n---\n# Parecer\n{resto}\n")


def sha(t):
    return hashlib.sha256(fp.normalizar(t).encode()).hexdigest()


def status(corpo, ident, contexto="parecer-review", conta=DONA, estado="success", veredito="aprovado", pr=PR, quando="2026-12-08T10:00:00Z"):
    return {"context": contexto, "state": estado, "creator": {"login": conta}, "created_at": quando, "id": ident,
            "description": f"{veredito} · sha256 {sha(corpo)} · 0 bloqueantes · 0 recomendados",
            "target_url": f"https://github.com/{DONA}/forge/pull/{pr}#issuecomment-{ident}"}


def comentario(corpo, ident, pr=PR, conta=DONA):
    return {"id": ident, "html_url": f"https://github.com/{DONA}/forge/pull/{pr}#issuecomment-{ident}",
            "user": {"login": conta}, "body": corpo}


def publicacoes(statuses, comentarios, commits=(C1, HEAD)):
    return {"commits": list(commits), "statuses": statuses, "comentarios": comentarios}


def conferir(arquivo, pub, tipo="review", pr=PR, ramo=RAMO, dona=DONA):
    return catraca.conferir_publicacao(fp, tipo, arquivo, pr, ramo, dona, pub)


class Ataques(unittest.TestCase):
    def test_a1_aprovado_no_commit_do_autor_sem_publicacao_espera(self):
        self.assertEqual(conferir(texto(), publicacoes({}, [])), "falta")

    def test_a1_aprovado_com_status_de_outro_texto_reprova(self):
        outro = texto(resto="outro")
        pub = publicacoes({HEAD: [status(outro, 7)]}, [comentario(outro, 7)])
        self.assertEqual(conferir(texto(), pub), "diverge")

    def test_a2_parecer_e_status_de_outro_pr_reprova(self):
        t = texto()
        pub = publicacoes({HEAD: [status(t, 7, pr=40)]}, [comentario(t, 7, pr=40)])
        self.assertEqual(conferir(t, pub), "diverge")

    def test_a2_comentario_de_outro_pr_com_o_mesmo_id_reprova(self):
        t = texto()
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7)]}, [comentario(t, 7, pr=40)])), "diverge")

    def test_a2_branch_de_outro_pr_reprova(self):
        t = texto(branch="melhoria/outra")
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7)]}, [comentario(t, 7)])), "diverge")

    def test_a2_commit_da_base_trazida_nao_conta(self):
        """O `commit:` fora dos commits do PR (a base trazida pela develop) é defeito, com ou sem status no commit dele."""
        t = texto(commit=BASE)
        for statuses in ({BASE: [status(t, 7)]}, {BASE: [status(t, 7)], HEAD: [status(t, 8)]}):
            with self.subTest(statuses=list(statuses)):
                self.assertEqual(conferir(t, publicacoes(statuses, [comentario(t, 7), comentario(t, 8)])), "diverge")

    def test_a2_status_noutro_commit_do_pr_reprova(self):
        t = texto(commit=HEAD)
        self.assertEqual(conferir(t, publicacoes({C1: [status(t, 7)]}, [comentario(t, 7)])), "diverge")

    def test_a3_texto_de_qa_na_pasta_de_review_reprova(self):
        t = texto(tipo="qa")
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7)]}, [comentario(t, 7)])), "diverge")

    def test_a3_status_de_outro_contexto_nao_vale(self):
        t = texto()
        pub = publicacoes({HEAD: [status(t, 7, contexto="parecer-qa")]}, [comentario(t, 7)])
        self.assertEqual(conferir(t, pub), "falta")

    def test_a4_autor_do_commit_nao_prova_autoria(self):
        """O commit "do revisor" (`--author`, `GIT_COMMITTER_*`) não entra: a função nem recebe autor nem committer."""
        pub = publicacoes({}, [], commits=(C1, HEAD)) | {"autores": {HEAD: "tech-lead <r@x>"}}
        self.assertEqual(conferir(texto(), pub), "falta")

    def test_a5_status_do_bot_ou_de_outra_conta_nao_vale(self):
        t = texto()
        for conta in ("github-actions[bot]", "outra"):
            with self.subTest(conta=conta):
                pub = publicacoes({HEAD: [status(t, 7, conta=conta)]}, [comentario(t, 7, conta=conta)])
                self.assertEqual(conferir(t, pub), "falta")

    def test_a5_filtro_pela_conta_antes_de_escolher_o_mais_novo(self):
        """CA1 (achado A1 do review do #1335): o status mais novo de outra conta não esconde o da dona."""
        t, outro = texto(), texto(resto="forjado")
        pub = publicacoes({HEAD: [status(outro, 9, conta="outra", quando="2026-12-08T11:00:00Z"), status(t, 7)]},
                          [comentario(t, 7)])
        self.assertEqual(conferir(t, pub), "vale")

    def test_a5_comentario_de_outra_conta_reprova(self):
        t = texto()
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7)]}, [comentario(t, 7, conta="outra")])), "diverge")

    def test_a6_comentario_editado_reprova(self):
        t = texto()
        pub = publicacoes({HEAD: [status(t, 7)]}, [comentario(texto(resto="editado"), 7)])
        self.assertEqual(conferir(t, pub), "diverge")

    def test_a6_comentario_sumido_reprova(self):
        t = texto()
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7)]}, [])), "diverge")

    def test_a7_aprovado_antigo_com_reprovado_mais_novo_reprova(self):
        t, r = texto(commit=C1), texto(commit=HEAD, parecer="reprovado")
        pub = publicacoes({C1: [status(t, 7)], HEAD: [status(r, 8, estado="failure", veredito="reprovado",
                                                             quando="2026-12-08T11:00:00Z")]},
                          [comentario(t, 7), comentario(r, 8)])
        self.assertEqual(conferir(t, pub), "diverge")

    def test_a7_estado_failure_com_descricao_aprovada_reprova(self):
        t = texto()
        self.assertEqual(conferir(t, publicacoes({HEAD: [status(t, 7, estado="failure")]}, [comentario(t, 7)])), "diverge")

    def test_a7_descricao_reprovada_com_estado_success_reprova(self):
        """Estado e veredito da descrição divergentes (fora do `publicar`) não valem, nem com o arquivo igual ao texto."""
        t = texto(parecer="reprovado")
        pub = publicacoes({HEAD: [status(t, 7, veredito="reprovado")]}, [comentario(t, 7)])
        self.assertEqual(conferir(t, pub), "diverge")

    def test_a7_aprovado_novo_depois_de_reprovado_antigo_vale(self):
        r, t = texto(commit=C1, parecer="reprovado"), texto(commit=HEAD)
        pub = publicacoes({C1: [status(r, 7, estado="failure", veredito="reprovado")],
                           HEAD: [status(t, 8, quando="2026-12-08T11:00:00Z")]}, [comentario(r, 7), comentario(t, 8)])
        self.assertEqual(conferir(t, pub), "vale")

    def test_publicacoes_fora_da_forma_levantam(self):
        """Falha fechada: forma errada nunca vira `falta` nem `vale`."""
        t = texto()
        for pub in ({}, {"commits": HEAD, "statuses": {}, "comentarios": []}, {"commits": [HEAD], "statuses": [], "comentarios": []},
                    publicacoes({HEAD: [status(t, 7) | {"id": "7"}]}, [comentario(t, 7)])):
            with self.subTest(pub=pub), self.assertRaises(ValueError):
                conferir(t, pub)

    def test_status_da_dona_sem_descricao_ou_sem_url_reprova(self):
        """O GitHub devolve `description` e `target_url` nulos: status da dona fora da forma do `publicar` é defeito."""
        t = texto()
        for campo in ("description", "target_url"):
            with self.subTest(campo=campo):
                pub = publicacoes({HEAD: [status(t, 7) | {campo: None}]}, [comentario(t, 7)])
                self.assertEqual(conferir(t, pub), "diverge")


class Legitimos(unittest.TestCase):
    def test_legitimo_tres_publicados_passa(self):
        for tipo, contexto in (("review", "parecer-review"), ("qa", "parecer-qa"), ("revisao-seguranca", "parecer-seguranca")):
            with self.subTest(tipo=tipo):
                t = texto(tipo=tipo)
                pub = publicacoes({HEAD: [status(t, 7, contexto=contexto)]}, [comentario(t, 7)])
                self.assertEqual(conferir(t, pub, tipo=tipo), "vale")

    def test_legitimo_riscos_aceitos_com_aceite_passa(self):
        t = texto(tipo="revisao-seguranca", parecer="riscos-aceitos")
        pub = publicacoes({HEAD: [status(t, 7, contexto="parecer-seguranca", veredito="riscos-aceitos")]}, [comentario(t, 7)])
        self.assertEqual(conferir(t, pub, tipo="revisao-seguranca"), "vale")

    def test_legitimo_entre_outros_comentarios_do_pr_vale(self):
        """O comentário é o do id do `target_url`, não o primeiro da lista."""
        t, outro = texto(), texto(resto="conversa")
        pub = publicacoes({HEAD: [status(t, 7)]}, [comentario(outro, 6), comentario(t, 7)])
        self.assertEqual(conferir(t, pub), "vale")

    def test_texto_com_crlf_normalizado_vale(self):
        t = texto()
        pub = publicacoes({HEAD: [status(t, 7)]}, [comentario(t, 7)])
        self.assertEqual(conferir(t.replace("\n", "\r\n"), pub), "vale")


if __name__ == "__main__":
    unittest.main()
