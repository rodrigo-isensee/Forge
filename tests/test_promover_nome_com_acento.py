"""E900.1003: `scripts/promover-homolog.py` confere todo arquivo da leva, qualquer que seja o nome.

Repositório temporário com remoto local e `gh` falso, os do test_promover_homolog. Sem rede.
"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_promover_homolog as promo  # noqa: E402  (o módulo: o repositório de brinquedo, sem herdar os testes dele)

COBRE = ("bin/forge-changelog",)

# caso: (nome no disco, nome na mensagem)
NOMES = {
    "acento": ("promoção.md", "promoção.md"),
    "espaço": ("a b.md", "a b.md"),
    "aspas": ('a"b.md', 'a"b.md'),
    "barra invertida": ("a\\b.md", "a\\b.md"),
    "tabulação": ("a\tb.md", "a\\tb.md"),
    "quebra de linha": ("a\nb.md", "a\\nb.md"),
    "CR": ("a\rb.md", "a\\rb.md"),
    "fora do UTF-8": (os.fsdecode(b"promo\xe7\xe3o.md"), "promo\\udce7\\udce3o.md"),
    "extensão em maiúsculas": ("a.MD", "a.MD"),
}
MODOS = ("completo", "ensaio", "conferência de referência")
REPROVADO, APROVADO = (promo.PARECER.format(p="x", v=v) for v in ("reprovado", "aprovado"))
FRAGMENTO = "### Corrigido\n- x\n"


class NomeDoArquivo(promo.Promover):
    def setUp(self):
        super().setUp()
        self.pronta()
        self.inicio = self.git("rev-parse", "HEAD")

    def levar(self, *arquivos):
        """A develop de `pronta()` mais um commit com `arquivos` (caminho, texto), no lugar do que o caso anterior deixou."""
        self.git("reset", "-q", "--hard", self.inicio)
        for rel, texto in arquivos:
            self.escrever(rel, texto)
        self.enviar()

    def enviar(self):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "docs: leva")
        self.git("push", "-q", "-f", "origin", "develop")
        self.git("fetch", "-q", "origin")

    def no_modo(self, modo):
        return self.roda(*{"completo": (), "ensaio": ("--dry-run",),
                           "conferência de referência": ("--conferir-ref", self.git("rev-parse", "HEAD"))}[modo])

    def para(self, **trechos):
        """Os três modos param com 1, dizem o trecho de cada caso e não abrem PR."""
        for modo in MODOS:
            r = self.no_modo(modo)
            with self.subTest(modo=modo):
                self.assertEqual((r.returncode, self.gh_chamadas()), (1, []), r.stdout + r.stderr)
                self.assertNotIn("Traceback", r.stderr)
            for caso, trecho in trechos.items():
                with self.subTest(modo=modo, caso=caso):
                    self.assertIn(trecho, r.stderr)

    def passa(self, **trechos):
        """Os três modos passam, com o trecho de cada caso na saída."""
        for modo in MODOS:
            r = self.no_modo(modo)
            with self.subTest(modo=modo):
                self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
            for caso, trecho in trechos.items():
                with self.subTest(modo=modo, caso=caso):
                    self.assertIn(trecho, r.stdout)

    def test_parecer_reprovado_para_com_qualquer_nome(self):
        """Uma leva com um reprovado por tipo de nome: cada modo diz os nove, um por linha."""
        self.levar(*((f"docs/qa/{nome}", REPROVADO) for nome, _ in NOMES.values()))
        self.para(**{caso: f"docs/qa/{dito}: parecer 'reprovado'" for caso, (_, dito) in NOMES.items()})

    def test_parecer_aprovado_e_documento_livre_passam_com_qualquer_nome(self):
        self.levar(*((f"docs/qa/{nome}", APROVADO) for nome, _ in NOMES.values()),
                   *((f"docs/devops/{nome}", "# Relatório\n") for nome, _ in NOMES.values()))
        self.passa(conta=f"pareceres: {3 + len(NOMES)} arquivo(s) da promoção, todos aprovados\n",
                   livres=f"pareceres: {len(NOMES)} documento(s) livre(s), fora da conta: ",
                   **{caso: f"docs/devops/{dito}" for caso, (_, dito) in NOMES.items()})

    def test_fragmento_pendente_para_com_qualquer_nome(self):
        self.levar(*((f"changelog.d/{nome}", FRAGMENTO) for nome, _ in NOMES.values()))
        self.para(motivo="fragmento(s) pendente(s)", **{caso: f"changelog.d/{dito}" for caso, (_, dito) in NOMES.items()})

    def test_um_so_parecer_com_acento_basta_para_parar(self):
        self.levar(("docs/qa/promoção.md", REPROVADO))
        self.para(acento="docs/qa/promoção.md: parecer 'reprovado'")

    def test_arquivo_da_lista_que_nao_se_le_para_e_diz_qual(self):
        """O submódulo com nome de parecer não tem texto na ref: numa pasta de documento livre, passaria por um."""
        self.git("update-index", "--add", "--cacheinfo", f"160000,{'1' * 40},docs/devops/promoção.md")
        self.git("commit", "-q", "-m", "docs: leva")
        self.git("push", "-q", "origin", "develop")
        self.git("fetch", "-q", "origin")
        self.para(submodulo="docs/devops/promoção.md: não consegui ler o arquivo na ref")

    def por(self, rel, forma):
        """`rel` na forma pedida, no lugar do que houver: texto, link (`-> destino`) ou submódulo num commit deste repositório."""
        arquivo = self.proj / rel
        arquivo.unlink(missing_ok=True)
        if forma == "submódulo":
            self.git("update-index", "--add", "--cacheinfo", f"160000,{self.inicio},{rel}")
        elif forma.startswith("-> "):
            arquivo.parent.mkdir(parents=True, exist_ok=True)
            arquivo.symlink_to(forma.removeprefix("-> "))
            self.git("add", rel)
        else:
            self.escrever(rel, forma)
            self.git("add", rel)

    def trocar_forma(self, antes, depois):
        """Os arquivos de `antes` já na homolog; a leva os deixa como em `depois`. As duas listas são (caminho, forma)."""
        self.git("reset", "-q", "--hard", self.inicio)
        for destino, formas in (("homolog", antes), ("develop", depois)):
            for rel, forma in formas:
                self.por(rel, forma)
            self.git("commit", "-q", "-m", "docs: forma")
            self.git("push", "-q", "-f", "origin", f"develop:{destino}")
        self.git("fetch", "-q", "origin")

    def test_link_ou_submodulo_que_vira_arquivo_reprovado_para(self):
        pastas = ("docs/reviews", "docs/qa", "docs/security", "docs/devops")
        for forma in ("-> outro.md", "submódulo"):
            with self.subTest(forma=forma):
                self.trocar_forma([(f"{p}/x.md", forma) for p in pastas], [(f"{p}/x.md", REPROVADO) for p in pastas])
                self.para(**{p: f"{p}/x.md: parecer 'reprovado'" for p in pastas})

    def test_link_ou_submodulo_que_vira_arquivo_aprovado_passa(self):
        for forma in ("-> outro.md", "submódulo"):
            with self.subTest(forma=forma):
                self.trocar_forma([("docs/qa/x.md", forma)], [("docs/qa/x.md", APROVADO)])
                self.passa(conta="pareceres: 1 arquivo(s) da promoção, todos aprovados\n")

    def test_parecer_aprovado_que_vira_link_ou_submodulo_para(self):
        """Também na pasta de documento livre, onde o destino do link passaria por um texto sem cabeçalho."""
        pastas = ("docs/reviews", "docs/qa", "docs/security", "docs/devops")
        for forma in ("-> ../qa/_reprovado.md", "submódulo"):
            with self.subTest(forma=forma):
                self.trocar_forma([("docs/qa/_reprovado.md", REPROVADO), *((f"{p}/x.md", APROVADO) for p in pastas)],
                                  [(f"{p}/x.md", forma) for p in pastas])
                self.para(**{p: f"{p}/x.md: é link ou submódulo" for p in pastas})

    def test_link_novo_em_pasta_de_documento_livre_para(self):
        self.git("reset", "-q", "--hard", self.inicio)
        self.por("docs/devops/promoção.md", "-> tempos.md")
        self.enviar()
        self.para(link="docs/devops/promoção.md: é link ou submódulo")

    def test_seguir_a_mensagem_do_fragmento_resolve(self):
        """O comando sai da mensagem, sem os nomes; com a extensão em maiúsculas, a troca vem antes."""
        for nome, troca in (("a.md", False), ("promoção.MD", True)):
            with self.subTest(nome=nome):
                self.registro.write_text("")  # a promoção do caso anterior abriu PR
                self.levar((f"changelog.d/{nome}", FRAGMENTO))
                self.para(fragmento=f"changelog.d/{nome}; ")
                dito = self.no_modo("ensaio").stderr.strip().split(f"changelog.d/{nome}; ")[1]
                self.assertEqual(dito.startswith("troque a extensão em maiúsculas para .md (git mv) e depois "), troca, dito)
                if troca:
                    self.git("mv", f"changelog.d/{nome}", f"changelog.d/{Path(nome).stem}.md")
                comando = dito.partition("rode bin/forge-changelog ")[2].split()
                r = subprocess.run([sys.executable, str(promo.RAIZ / "bin" / "forge-changelog"), *comando], cwd=self.proj,
                                   env=self.env, capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.enviar()
                self.passa(changelog="changelog.d/ sem fragmentos\n")

    def test_renomeado_conta_pelo_nome_novo_e_apagado_nao_conta(self):
        self.levar(("docs/qa/antes.md", REPROVADO))
        self.git("push", "-q", "origin", "develop:homolog")  # o parecer já está na homolog
        self.levar(("docs/qa/antes.md", REPROVADO))
        self.git("mv", "docs/qa/antes.md", "docs/qa/promoção.md")
        self.enviar()
        self.para(renomeado="docs/qa/promoção.md: parecer 'reprovado'")
        self.git("rm", "-q", "docs/qa/promoção.md")
        self.enviar()
        self.passa(apagado="pareceres: 0 arquivo(s) da promoção, todos aprovados")

    def test_leva_de_nomes_comuns_segue_com_a_mesma_saida(self):
        self.levar(("docs/devops/tempos.md", "# Tempos\n"), ("docs/qa/_modelo.md", REPROVADO),
                   ("docs/qa/anexos/x.md", REPROVADO))
        self.passa(pareceres="pareceres: 3 arquivo(s) da promoção, todos aprovados\n"
                             "pareceres: 1 documento(s) livre(s), fora da conta: docs/devops/tempos.md\n",
                   changelog="changelog.d/ sem fragmentos\n")


if __name__ == "__main__":
    unittest.main()
