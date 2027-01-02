"""BRIEF-GERAR-PAPEL-CONTRA-O-HOOK, caso 1 (v052 E900.1886): o `forge-check brief gerar --volta` só põe no Entregar do autor o achado
em arquivo que o hook `conformidade` deixa o papel dele gravar; o barrado aparece à parte, com o texto inteiro e quem grava. Nenhum
achado some, e a volta que é toda do autor não ganha o bloco à parte."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_volta_por_delta  # noqa: E402
from test_volta_por_delta import carregar_forge_check  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

A_PARTE = "De outro papel ("
SEM_TRABALHO = "nenhum achado bloqueante lido dos pareceres que este papel possa gravar"
BARRADOS = {"docs/qa/p.md:3": ("parecer sem a prova do caso vazio", "peça a qa"),
            "docs/security/ameacas/p.md:1": ("ameaça sem a condição nova", "peça a seguranca"),
            ".githooks/pre-push:1": ("gancho sem a conferência", "só o usuário altera")}


class _SemTestesHerdados(test_volta_por_delta.BriefDeVolta):
    """A base do `BriefDeVolta` (repositório, pedido, parecer reprovado), sem rodar de novo os testes dele aqui."""


for _nome in [n for n in dir(test_volta_por_delta.BriefDeVolta) if n.startswith("test_")]:
    setattr(_SemTestesHerdados, _nome, None)


def achados(gravidade):
    return "".join(f"- A{i} ({gravidade}) {onde} · {texto}\n" for i, (onde, (texto, _)) in enumerate(BARRADOS.items(), 1))


class VoltaSoDoAutor(_SemTestesHerdados):
    parecer_p = "reprovado"

    def volta(self, corpo, *extra, destino="forge:tech-lead"):
        """(saída, Entregar do autor, bloco à parte) da volta gerada para o `destino` com o bloco `corpo` no parecer."""
        self.parecer(self.parecer_p, "## Achados\n" + corpo)
        rc, saida = self.gerar("--destino", destino, *extra)
        self.assertEqual(rc, 0, saida)
        entregar = saida.split("## Entregar (volta 1)\n")[1].split("\n## ")[0]
        do_autor, _, a_parte = entregar.partition(A_PARTE)
        return saida, do_autor, a_parte

    def conferir_a_parte(self, do_autor, a_parte):
        for onde, (texto, quem) in BARRADOS.items():
            with self.subTest(onde):
                self.assertNotIn(onde, do_autor)
                linha = next((l for l in a_parte.splitlines() if f"{texto} [{onde}]" in l), "")
                self.assertRegex(linha, r"^- \(review [0-9a-f]{7} A\d\) ")
                self.assertIn(quem, linha)

    def test_bloqueante_barrado_sai_do_autor_e_diz_quem_grava(self):
        saida, do_autor, a_parte = self.volta(achados("bloqueante") + "- A4 (bloqueante) src/app.txt:3 · erro perdido\n")
        self.conferir_a_parte(do_autor, a_parte)
        self.assertIn("A4) erro perdido [src/app.txt:3]\n", do_autor)
        self.assertNotIn("erro perdido", a_parte)
        self.assertNotIn(SEM_TRABALHO, saida)
        _, conferencia = self.conferir(self.preenchido(saida), "--destino", "forge:tech-lead")
        self.assertNotIn("falta achado", conferencia)  # o achado à parte segue no Entregar para a conferência da volta
        self.assertNotIn("escrita: barrada", conferencia)

    def test_recomendado_barrado_sai_do_autor(self):
        _, do_autor, a_parte = self.volta(achados("recomendado") + "- A4 (bloqueante) src/app.txt:3 · erro perdido\n"
                                          "- A5 (recomendado) src/app.txt:7 · nome\n")
        self.conferir_a_parte(do_autor, a_parte)
        self.assertRegex(do_autor, r"Recomendados \(.*\n- \(review \w{7} A5\) nome \[src/app.txt:7\] · PREENCHER: entra ou corta\n")
        self.assertEqual(do_autor.count("[src/app.txt:7]"), 1)
        self.assertNotIn("entra ou corta", a_parte)

    def test_so_recomendado_barrado_nao_abre_a_lista_de_recomendados(self):
        _, do_autor, a_parte = self.volta(achados("recomendado") + "- A4 (bloqueante) src/app.txt:3 · erro perdido\n")
        self.conferir_a_parte(do_autor, a_parte)
        self.assertNotIn("Recomendados", do_autor)

    def test_recomendado_incluido_barrado_aparece_a_parte_uma_vez(self):
        self.parecer_p = "aprovado"  # só recomendados: o reprovado exige bloqueante
        saida, do_autor, a_parte = self.volta(achados("recomendado"), "--parecer", "docs/reviews/p1.md", "--incluir", "docs/reviews/p1.md:A1")
        self.conferir_a_parte(do_autor, a_parte)
        self.assertEqual(saida.count("[docs/qa/p.md:3]"), 1)
        self.assertIn(SEM_TRABALHO, do_autor)

    def test_recomendado_incluido_do_papel_fica_no_entregar(self):
        self.parecer_p = "aprovado"
        _, do_autor, a_parte = self.volta("- A1 (recomendado) src/app.txt:7 · nome\n", "--parecer", "docs/reviews/p1.md",
                                          "--incluir", "docs/reviews/p1.md:A1")
        self.assertRegex(do_autor, r"- \(incluído review \w{7} A1 de docs/reviews/p1.md\) nome \[src/app.txt:7\]\n")
        self.assertNotIn("nenhum achado bloqueante", do_autor)
        self.assertEqual(a_parte, "")

    def test_volta_sem_nada_do_autor_pede_decisao(self):
        _, do_autor, a_parte = self.volta(achados("bloqueante"))
        self.conferir_a_parte(do_autor, a_parte)
        self.assertIn(f"- PREENCHER: {SEM_TRABALHO}\n", do_autor)

    def test_sem_bloqueante_de_ninguem_a_frase_segue_a_de_antes(self):
        self.parecer_p = "aprovado"
        _, do_autor, a_parte = self.volta("- A1 (recomendado) src/app.txt:7 · nome\n", "--parecer", "docs/reviews/p1.md")
        self.assertIn("- PREENCHER: nenhum achado bloqueante lido dos pareceres\n", do_autor)
        self.assertEqual(a_parte, "")

    def test_parecer_sem_bloco_nao_ganha_a_frase_de_nenhum_achado(self):
        self.parecer(corpo="texto livre\n")
        rc, saida = self.gerar("--destino", "forge:tech-lead")
        self.assertEqual(rc, 0, saida)
        self.assertIn("(sem bloco ## Achados; redija o Entregar desta parte)", saida)
        self.assertNotIn("nenhum achado bloqueante", saida)

    def test_quem_grava_recebe_o_achado_sem_o_bloco_a_parte(self):  # o dono vem do papel, não do caminho
        linha = "- A1 (bloqueante) docs/qa/p.md:3 · parecer sem a prova do caso vazio\n"
        _, do_autor, a_parte = self.volta(linha, destino="forge:qa-engineer")
        self.assertIn("A1) parecer sem a prova do caso vazio [docs/qa/p.md:3]\n", do_autor)
        self.assertEqual(a_parte, "")

    def test_sem_destino_nada_e_tirado(self):  # sem papel, o hook responderia pela sessão principal
        modulo = carregar_forge_check()
        self.assertEqual(modulo.por_que_nao_grava(None, ".githooks/pre-push", self.repo, "melhoria/x"), "")

    def test_hook_ilegivel_deixa_o_achado_a_vista_com_o_motivo(self):
        modulo = carregar_forge_check()
        with mock.patch.dict(sys.modules, {"conformidade": None}):
            motivo = modulo.por_que_nao_grava("forge:tech-lead", "src/app.txt", self.repo, "melhoria/x")
        self.assertIn("hook ilegível", motivo)


if __name__ == "__main__":
    unittest.main()
