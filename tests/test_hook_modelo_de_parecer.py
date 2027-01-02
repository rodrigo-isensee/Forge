"""v052 E900.1884: o hook `conformidade` não confunde o modelo de parecer de `templates/projeto` com um parecer, na escrita
por comando; todo outro caminho segue recusado, e também a linha que faz mais do que gravar o modelo (E900.1920). De ponta a
ponta: o hook de verdade num subprocesso, num repositório temporário, sem rodar o comando."""
import os
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
import test_conformidade_pareceres as base  # noqa: E402  (o módulo: a classe importada rodaria aqui de novo)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))
import conformidade  # noqa: E402

COBRE = ("hooks/conformidade.py",)
MODELOS = [f"templates/projeto/docs/{p}/_modelo.md" for p in ("reviews", "qa", "security", "devops")]
MODELO, PARECER = MODELOS[0], "docs/reviews/v1.md"
ESCRITA = f"echo x > {MODELO}"
# as três formas aceitas, de um arquivo só
FORMAS = ("cat > MODELO <<'EOF'\nlinha; $(outra) `x`\nEOF\n", "cat >> MODELO <<'EOF'\nEOF", "echo a > MODELO",
          "echo 'a; $b' \"c d\" e=1 >> MODELO", "echo > MODELO", "sed -i s/a/b/ MODELO", "sed -i 's/a b/c; d/g' MODELO",
          "sed -i '3d' MODELO", "sed -i 3,5d MODELO", "cd templates/projeto && echo a > docs/reviews/_modelo.md")
# as que saíram: a alternativa é a ferramenta Write
FORA = ("printf a > MODELO", "echo a | tee MODELO", "echo a | tee -a MODELO", "perl -pi -e s/a/b/ MODELO", "cp nota.txt MODELO",
        "mv nota.txt MODELO", "install -m 644 nota.txt MODELO", "dd if=nota.txt of=MODELO", "truncate -s 0 MODELO",
        "cat nota.txt > MODELO", "sed -i -E 's/a+/b/' MODELO", "sed -i 's|a|b|' MODELO", 'sed -i "s/a/b/" MODELO')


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
                     "cd templates/projeto && sed -i s/a/b/ docs/reviews/_modelo.md"])

    def test_formas_comuns_passam(self):
        self.libera([forma.replace("MODELO", MODELO) for forma in FORMAS])

    def test_formas_que_sairam_recusam(self):
        self.recusa(*[forma.replace("MODELO", MODELO) for forma in FORA])

    def test_argumento_que_o_shell_avalia_recusa(self):
        """O bash avalia o índice do `printf -v`, com a opção solta, entre aspas ou colada, e também o do `%n`."""
        indice = "'a[$(true)]'"
        for formato in (f"-v {indice} x", f"'-v' {indice} x", "'-va[$(true)]' x", f"'%n' {indice}"):
            self.recusa(f"printf {formato} > {MODELO}", f"printf {formato} >> {MODELO}", f"printf {formato} | tee {MODELO}",
                        f"printf {formato} | tee nota.txt > {MODELO}",
                        f"cd templates/projeto && printf {formato} > docs/reviews/_modelo.md")
        self.recusa(f'echo "$(true)" > {MODELO}', f"echo * > {MODELO}", f"echo ~ > {MODELO}")

    def test_aspas_duplas_sem_crase_nem_barra(self):
        """Só a forma: na linha inteira, outra regra do hook já recusa os dois."""
        for texto, aceita in (("a b", True), ("`true`", False), ("a\\", False)):
            with self.subTest(texto=texto):
                self.assertIs(conformidade.so_grava_o_destino(f'echo "{texto}" > {MODELO}'), aceita)

    def test_opcao_recusa(self):
        """Solta ou entre aspas, no `echo`, no `sed` e no `cd`."""
        self.recusa(f"echo -e a > {MODELO}", f"echo '-e' a > {MODELO}", f'echo "-n" a > {MODELO}', f"sed -i -e s/a/b/ {MODELO}",
                    f"cd - && echo a > {self.repo}/{MODELO}")

    def test_arquivo_a_mais_recusa(self):
        """O modelo e outro arquivo, nas duas ordens, e também dois modelos: a forma tem um arquivo só."""
        self.recusa(*self.edita(f"{MODELO} nota.txt", f"nota.txt {MODELO}", " ".join(MODELOS)), f"{ESCRITA} > nota.txt",
                    f"echo x > nota.txt > {MODELO}", f"perl -pi -e s/a/b/ {MODELO} nota.txt", f"cp nota.txt outra.txt {MODELO}")

    def test_retorno_de_carro_recusa(self):
        """O bash põe o retorno de carro no nome: o arquivo gravado (ou o programa) seria outro."""
        self.recusa(f"{ESCRITA}\r", f"{ESCRITA}\r\n", f"sed -i s/a/b/ {MODELO}\r")
        self.recusa(f"\r{ESCRITA}")

    def test_atribuicao_e_comentario_recusam(self):
        self.recusa(f"A=1 {ESCRITA}", f"PATH=. {ESCRITA}", f"{ESCRITA} # x")

    def test_comando_depois_do_heredoc_recusa(self):
        """O heredoc fecha na primeira linha do marcador; o que vem depois é comando, até o marcador repetido (`true`)."""
        self.recusa(f"cat > {MODELO} <<'FIM'\na\nFIM\ntrue", f"cat > {MODELO} <<'true'\na\ntrue\necho b\ntrue")

    def test_link_que_leva_ao_modelo_recusa(self):
        """O `sed -i` troca o link por um arquivo novo: o nome gravado seria o do link, aqui o de um parecer."""
        (self.repo / "docs/reviews/v2.md").symlink_to(self.repo / MODELO)
        (self.repo / "atalho").symlink_to(self.repo / "templates/projeto")
        self.recusa(*self.edita("docs/reviews/v2.md", "atalho/docs/reviews/_modelo.md"),
                    "cd docs/reviews && sed -i s/a/b/ v2.md")

    def test_custo_da_linha_grande(self):
        """4900 destinos: perto do tempo da mesma linha com destinos que não são modelo."""
        tempos = []
        for nome in ("_modelo.md", "v1_item.md"):
            inicio = time.monotonic()
            self.recusa("cd templates/projeto && sed -i s/a/b/" + f" docs/devops/{nome}" * 4900)
            tempos.append(time.monotonic() - inicio)
        self.assertLess(tempos[0], 3 * tempos[1] + 1)

    def test_forma_decidida_uma_vez_por_linha(self):
        conformidade.so_grava_o_destino("outra linha")
        with mock.patch.object(conformidade.re, "fullmatch", wraps=conformidade.re.fullmatch) as casa:
            self.assertEqual([conformidade.so_grava_o_destino(ESCRITA) for _ in range(50)], [True] * 50)
        self.assertEqual(casa.call_count, 1)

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
                    f"sed -i 's/a\\.b/c/' {MODELO}", f"sed -i 's/a/b\nw s/' {MODELO}",
                    f"perl -pi -e 's/a/@{{[1]}}/' {MODELO}", f"perl -pi -e 'print 1' {MODELO}")


if __name__ == "__main__":
    unittest.main()
