"""v052 E900.1884: o hook `conformidade` não confunde o modelo de parecer de `templates/projeto` com um parecer, na escrita
por comando; todo outro caminho segue recusado, e também a linha que faz mais do que gravar o modelo (E900.1920). De ponta a
ponta: o hook de verdade num subprocesso, num repositório temporário, sem rodar o comando."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
import test_conformidade_pareceres as base  # noqa: E402  (o módulo: a classe importada rodaria aqui de novo)

COBRE = ("hooks/conformidade.py",)
MODELOS = [f"templates/projeto/docs/{p}/_modelo.md" for p in ("reviews", "qa", "security", "devops")]
MODELO, PARECER = MODELOS[0], "docs/reviews/v1.md"
ESCRITA = f"echo x > {MODELO}"
# as formas comuns de gravar um arquivo por comando
FORMAS = ("echo a > MODELO", "echo 'a; b' \"c d\" >> MODELO", "printf '%s\\n' a > MODELO", "echo a | tee MODELO",
          "echo a | tee -a MODELO", "cat > MODELO <<'EOF'\nlinha; outra\nEOF\n", "sed -i s/a/b/ MODELO", "sed -i -E 's|a+|b|g' MODELO",
          "sed -i '3d' MODELO", "perl -pi -e s/a/b/ MODELO", "cp nota.txt MODELO", "mv nota.txt MODELO",
          "install -m 644 nota.txt MODELO", "dd if=nota.txt of=MODELO", "truncate -s 0 MODELO")


class ModeloDeParecer(base.NoTerminal):

    def setUp(self):
        super().setUp()
        self.cria(*MODELOS, PARECER, "nota.txt")

    def cria(self, *caminhos):
        for caminho in caminhos:
            (self.repo / caminho).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / caminho).write_text("x\n", encoding="utf-8")
        return caminhos

    def recusa(self, *comandos):
        for comando in comandos:
            with self.subTest(comando=comando):
                r = self.bash(comando)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertRegex(r.stderr, r"^R-REVIEW: parecer \S+ gravado pelo Bash")

    def edita(self, *caminhos):
        return [f"sed -i s/a/b/ {c}" for c in caminhos]

    def test_modelo_das_quatro_pastas_passa(self):
        self.libera(self.edita(*MODELOS))
        self.libera([f"echo x >> {self.repo}/{MODELO}", f"echo x > '{self.repo}/{MODELO}'",
                     "cd templates/projeto && sed -i s/a/b/ docs/reviews/_modelo.md", *self.edita(" ".join(MODELOS))])

    def test_formas_comuns_passam(self):
        self.libera([forma.replace("MODELO", MODELO) for forma in FORMAS])

    def test_parecer_e_nome_igual_fora_do_modelo_recusam(self):
        self.recusa(*self.edita(*self.cria(PARECER, "docs/reviews/_modelo.md", "outra/pasta/docs/reviews/_modelo.md",
                                           "outra/templates/projeto/docs/reviews/_modelo.md")))

    def test_outro_arquivo_na_pasta_do_modelo_recusa(self):
        self.recusa(*self.edita(*self.cria("templates/projeto/docs/reviews/v1.md", "templates/projeto/docs/reviews/a/_modelo.md",
                                           "templates/projeto/docs/ux/_modelo.md"), "templates/projeto/docs/reviews/*.md"))

    def test_subida_de_pasta_recusa(self):
        self.recusa(*self.edita(f"templates/projeto/../../{PARECER}", "templates/projeto/../../docs/reviews/_modelo.md"))

    def test_maiuscula_recusa(self):
        self.recusa(*self.edita(*self.cria("templates/projeto/docs/reviews/_MODELO.md",
                                           "Templates/Projeto/docs/reviews/_modelo.md")))

    def test_link_no_lugar_do_modelo_recusa(self):
        """O nome é o do modelo e o arquivo real é o parecer: o link no arquivo e o link na pasta."""
        (self.repo / MODELO).unlink()
        (self.repo / MODELO).symlink_to(self.repo / PARECER)
        (self.repo / MODELOS[1]).unlink()
        (self.repo / MODELOS[1]).parent.rmdir()
        (self.repo / MODELOS[1]).parent.symlink_to(self.repo / "docs/reviews")
        self.recusa(*self.edita(MODELO, MODELOS[1]))

    def test_modelo_e_parecer_na_mesma_linha_recusam(self):
        self.recusa(*self.edita(f"{MODELO} {PARECER}", f"{PARECER} {MODELO}"), f"cp {MODELO} {PARECER}", f"mv {PARECER} {MODELO}")

    def test_modelo_com_outro_nome_no_disco_recusa(self):
        """No link físico, a escrita cai também no outro nome."""
        (self.repo / MODELO).unlink()
        os.link(self.repo / PARECER, self.repo / MODELO)
        self.recusa(*self.edita(MODELO), ESCRITA)

    def test_modelo_ausente_recusa(self):
        (self.repo / MODELO).unlink()
        self.recusa(ESCRITA)

    def test_modelo_que_nao_e_arquivo_comum_recusa(self):
        """O fifo existe e tem um nome só no disco: só o `is_file` o recusa."""
        (self.repo / MODELO).unlink()
        os.mkfifo(self.repo / MODELO)
        self.recusa(ESCRITA)

    def test_outro_comando_na_linha_recusa(self):
        """O hook decide antes de a linha rodar: outro comando pode trocar o arquivo ou a pasta da escrita."""
        self.recusa(f"true && {ESCRITA}", f"true; {ESCRITA}", f"true\n{ESCRITA}", f"true & {ESCRITA}", f"{ESCRITA}; true",
                    f"true | tee {MODELO}", f"echo $(true) > {MODELO}")

    def test_link_no_comando_recusa(self):
        self.recusa(f"ln -sf alvo {MODELO}", f"ln -sf alvo {MODELO} && {ESCRITA}", f"cp -P alvo {MODELO}",
                    f"cp -l alvo {MODELO}")

    def test_troca_de_pasta_que_nao_vale_recusa(self):
        self.cria("docs/reviews/_modelo.md")
        escrita = "echo x > docs/reviews/_modelo.md"
        self.recusa(f"(cd templates/projeto); {escrita}", f"cd templates/projeto | true; {escrita}",
                    f"cd templates/projeto & {escrita}", f"false && cd templates/projeto; {escrita}",
                    f"cd templates/projeto || {escrita}", f"cd templates/../templates/projeto && {escrita}")

    def test_modelo_levado_ou_copiado_para_outra_pasta_recusa(self):
        self.recusa(f"mv {MODELO} docs/reviews/", f"mv {MODELO} outro_modelo.md", f"mv '{MODELO}' outro.md",
                    f"mv -t docs/reviews {MODELO}", f"mv -tdocs/reviews nota.txt {MODELO}", f"sed -i.bak s/a/b/ {MODELO}")

    def test_roteiro_que_faz_mais_que_trocar_texto_recusa(self):
        self.recusa(f"sed -i 's/a/b/e' {MODELO}", f"sed -i '1e true' {MODELO}", f"sed -i 's/a/b/;s/c/d/' {MODELO}",
                    f'sed -i "s/a/b\\\\\\/e/" {MODELO}', f"perl -pi -e 's/a/@{{[1]}}/' {MODELO}", f"perl -pi -e 'print 1' {MODELO}")


if __name__ == "__main__":
    unittest.main()
