"""bin/forge-copia: os registros que o Forge grava em .forge/run/ não seguram a cópia terminada (COPIA-LIMPAR-PYCACHE, v049
E1.3986, corte 1 do COPIA-LEVE-DISCO). Seis nomes exatos, lista fechada; qualquer outra coisa segue segurando. O gh é o falso do
test_forge_copia_varrer (sem rede, R-CUSTO)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_varrer  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)

COBRE = ("bin/forge-copia",)
SEIS = ("testes.log", "erros.log", "pesado.json", ".trava", "comandos.jsonl", ".gitignore")
PRESA = "mudança ou arquivo novo (ou ignorado)"


class RegistrosDoForge(test_forge_copia_varrer.BaseVarrer):
    def setUp(self):
        super().setUp()
        (self.origem / "lido").write_text("a\n")
        self.git(self.origem, "add", "lido")
        self.commit(self.origem)
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def commit(self, d):
        self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "c")

    def com_registros(self, nome, ignora=".forge\n.env\n"):
        """Cópia de item terminado, com os seis registros em .forge/run/ e o último uso há 2 h."""
        d = self.novo(nome)
        (d / ".git" / "info" / "exclude").write_text(ignora)
        run = d / ".forge" / "run"
        run.mkdir(parents=True)
        for n in SEIS:
            (run / n).write_text("x\n")
        return self.envelhecer(d)

    def segura(self, d, motivo=PRESA):
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn(motivo, r.stderr)
        self.assertTrue((d / ".git").is_dir())

    def test_t1_so_com_os_seis_registros_a_copia_sai(self):
        d = self.com_registros("c1")
        linha = self.varrer()["c1"]
        self.assertTrue(linha.startswith("sairia "), linha)
        r = self.copia("limpar", str(d))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(d.exists())

    def test_t1_o_varrer_apagar_tira_a_copia_e_poupa_a_de_uso_recente(self):
        velha, nova = self.com_registros("velha"), self.com_registros("nova")
        (nova / ".forge" / "run" / "testes.log").write_text("agora\n")
        r = self.copia("varrer", "--apagar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(velha.exists(), r.stdout)
        self.assertTrue(nova.is_dir(), r.stdout)

    def test_t2_t3_outro_nome_ou_outra_pasta_segura(self):
        for i, arq in enumerate((".forge/run/outro.txt", ".forge/run/autoria.jsonl", ".forge/run/x/run.json",
                                 ".forge/run/sub/testes.log", ".forge/run-x/testes.log", ".forge/testes.log",
                                 "sub/.forge/run/testes.log", ".forge/run/testes.log\n", ".forge/run/testes.log.1")):
            with self.subTest(arq=arq):
                d = self.com_registros(f"c{i}")
                (d / arq).parent.mkdir(parents=True, exist_ok=True)
                (d / arq).write_text("trabalho\n")
                self.segura(d)

    def test_t3_pasta_ou_repositorio_com_nome_de_registro_segura(self):
        for nome in ("pasta", "repositorio"):
            with self.subTest(nome=nome):
                d = self.com_registros(nome)
                alvo = d / ".forge" / "run" / "testes.log"
                alvo.unlink()
                alvo.mkdir()
                if nome == "repositorio":
                    self.git(alvo, "init", "-q")
                    self.commit(alvo)
                else:
                    (alvo / "nota.txt").write_text("trabalho\n")
                self.segura(d)

    def test_t4_registro_que_o_git_nao_ignora_segura(self):
        d = self.com_registros("c1", ignora="")
        for n in SEIS[1:]:
            (d / ".forge" / "run" / n).unlink()
        self.assertEqual(self.git(d, "status", "--porcelain", "-uall").stdout, "?? .forge/run/testes.log\n")
        self.segura(d)

    def test_t5_trabalho_ao_lado_dos_registros_segura(self):
        def guarda(d):
            (d / "lido").write_text("b\n")
            self.git(d, "-c", "user.name=t", "-c", "user.email=t@t", "stash", "push", "-q")

        casos = {"env": (lambda d: (d / ".env").write_text("x\n"), PRESA),
                 "mudanca": (lambda d: (d / "lido").write_text("b\n"), PRESA),
                 "commit": (self.commit, "commit fora da origem"),
                 "stash": (guarda, "tem stash;")}
        for nome, (suja, motivo) in casos.items():
            with self.subTest(nome=nome):
                d = self.com_registros(nome)
                suja(d)
                self.segura(d, motivo)

    def test_t6_link_no_lugar_da_pasta_segura_e_o_alvo_fica(self):
        for nome in (".forge/run", ".forge"):
            with self.subTest(nome=nome):
                d = self.com_registros(f"c{len(nome)}")
                alvo = self.fora / f"alvo{len(nome)}"
                (d / nome).rename(alvo)
                (d / nome).symlink_to(alvo)
                self.segura(d)
                self.assertEqual(len([a for a in alvo.rglob("*") if a.is_file()]), len(SEIS))


if __name__ == "__main__":
    unittest.main()
