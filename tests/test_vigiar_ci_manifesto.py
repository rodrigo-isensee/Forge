"""bin/forge-vigiar-ci com o manifesto do plugin que não é arquivo comum legível (v052 E900.453): sai `fim=erro` e 2, com o
caminho, a causa e o próximo passo; nunca prende nem segue sem o piso. O vigia roda em subprocesso, com o gh falso e prazo."""
import contextlib
import errno
import io
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_vigiar_ci import ComGhFalso, carregar_ferramenta, pr, run  # noqa: E402

COBRE = ("bin/forge-vigiar-ci",)
PRAZO = 15  # o pipe sem escritor prende a leitura: o teste cai pelo prazo do subprocesso


def erro(caminho, causa):
    return (f"fim=erro: manifesto do plugin {caminho}: {causa}; deixe ali um arquivo comum legível, "
            "ou nada se a cópia não é um plugin, e rode o vigia de novo\n")


class Manifesto(ComGhFalso):

    def copia(self, nome="copia"):
        """Um clone só com o `.git` e a pasta do manifesto; sem regra no destino e com um check verde."""
        self.cwd = self.tmp.resolve() / nome
        (self.cwd / ".git").mkdir(parents=True)
        (self.cwd / ".claude-plugin").mkdir()
        self.regras([])
        self.respostas(pr(run("testes"), exigidos=False))
        return self.cwd / ".claude-plugin" / "plugin.json"

    def saida(self):
        r = self.vigiar(timeout=PRAZO)
        return r.returncode, r.stdout

    def test_pipe_no_lugar_do_manifesto_termina_em_erro(self):
        manifesto = self.copia()
        os.mkfifo(manifesto)
        self.assertEqual(self.saida(), (2, erro(manifesto, "não é arquivo comum")))

    def test_atalho_quebrado_nao_conta_como_manifesto_ausente(self):
        for caso, alvo in (("sem o alvo", "nada"), ("o caminho do alvo passa por um arquivo", "vazio/nada")):
            with self.subTest(caso=caso):
                manifesto = self.copia(caso.replace(" ", "-"))
                (manifesto.parent / "vazio").write_text("", encoding="utf-8")
                manifesto.symlink_to(alvo)
                self.assertEqual(self.saida(), (2, erro(manifesto, "atalho quebrado")))

    def test_pasta_no_lugar_do_manifesto_sai_erro(self):
        manifesto = self.copia()
        manifesto.mkdir()
        self.assertEqual(self.saida(), (2, erro(manifesto, "não é arquivo comum")))

    def test_atalho_para_o_que_nao_e_arquivo_comum_sai_erro(self):
        for caso, criar in (("pipe", os.mkfifo), ("pasta", os.mkdir)):
            with self.subTest(caso=caso):
                manifesto = self.copia(caso)
                criar(manifesto.parent / "alvo")
                manifesto.symlink_to("alvo")
                self.assertEqual(self.saida(), (2, erro(manifesto, "não é arquivo comum")))

    def test_manifesto_ausente_segue_sem_piso(self):
        self.copia()
        self.assertEqual(self.saida(), (0, "fim=verde\n"))

    def test_atalho_para_arquivo_comum_vale_como_o_arquivo(self):
        manifesto = self.copia()
        (manifesto.parent / "alvo").write_text('{"name": "forge"}', encoding="utf-8")
        manifesto.symlink_to("alvo")
        self.respostas(pr(run("testes"), exigidos=False), pr(run("testes"), run("bateria (python 3.14)")))
        self.assertEqual(self.saida(), (0, "fim=verde\n"))
        self.assertEqual(len(self.leituras_do_pr()), 2)  # o piso segurou a 1.ª leitura

    def test_caminho_com_quebra_de_linha_sai_escapado(self):
        manifesto = self.copia("a\nfim=verde")
        manifesto.mkdir()
        escapado = str(manifesto).replace("\n", "\\u000a")
        self.assertEqual(self.saida(), (2, erro(escapado, "não é arquivo comum")))

    def test_manifesto_sem_permissao_diz_o_caminho_e_a_causa(self):
        """A leitura negada é forjada: com root (e no contêiner) o chmod não nega nada."""
        manifesto = self.copia()
        manifesto.write_text('{"name": "forge"}', encoding="utf-8")
        ferramenta = carregar_ferramenta()
        negado = PermissionError(errno.EACCES, "Permission denied")
        saida = io.StringIO()
        with mock.patch.object(Path, "cwd", return_value=self.cwd), \
                mock.patch.object(Path, "read_bytes", side_effect=negado), \
                mock.patch.object(Path, "read_text", side_effect=negado), \
                mock.patch.multiple(ferramenta, caminho_do_batimento=lambda: None, exigidos_do_destino=lambda _: set(),
                                    ler_pr=lambda _: pr(run("testes"), exigidos=False), ESPERA={"bateria": " (x)"}), \
                contextlib.redirect_stdout(saida):
            codigo = ferramenta.main(["123", "--intervalo", "0"])
        self.assertEqual((codigo, saida.getvalue()), (2, erro(manifesto, "não se lê (Permission denied)")))


if __name__ == "__main__":
    unittest.main()
