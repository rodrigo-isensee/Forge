"""v052 E900.1031: o `scripts/verificar-contribuicao.sh` recusa o arquivo .env qualquer que seja o jeito como ele entrou no diff.

Roda o script de verdade num repositório descartável; a contribuição honesta segue com a mesma saída."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

COBRE = ("scripts/verificar-contribuicao.sh",)
SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "verificar-contribuicao.sh"
TOKEN = "ghp" + "_" + "Ab3" * 8  # montado aqui para a própria varredura do Forge não achar este arquivo
TEXTO = "".join(f"linha neutra {i}\n" for i in range(30))  # comprido: o git reconhece o renomeado com uma linha a mais


class ArquivoEnv(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="forge-contribuicao-env-")
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "repo"
        self.repo.mkdir()
        self.env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k not in ("BASH_ENV", "ENV")})
        self.env.update(HOME=tmp.name, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
        self.git("init", "-q", "-b", "develop")
        self.gravar("config.txt", TEXTO)
        (self.repo / "elo").mkdir()
        (self.repo / "elo" / ".env").symlink_to("../config.txt")
        self.commit()
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        r = subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args], env=self.env,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="surrogateescape", timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def gravar(self, nome, texto="X=1\n"):
        alvo = self.repo / nome
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "c")

    def conferir(self):
        """Commita o que o caso mudou, roda o script contra a base e volta ao ponto de partida."""
        self.commit()
        r = subprocess.run(["bash", "--noprofile", "--norc", str(SCRIPT), self.base, "HEAD"], cwd=self.repo, env=self.env,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="surrogateescape", timeout=60)
        self.git("reset", "-q", "--hard", self.base)
        return r.returncode, r.stdout, r.stderr

    def recusa(self, nome):
        """O stderr só pelo fim: com nome fora do UTF-8, o gawk (o awk do CI) avisa nele antes; o mawk não avisa."""
        codigo, saida, erro = self.conferir()
        self.assertEqual((codigo, saida), (1, f"  {nome}: arquivo .env não pode ser versionado\n"), erro)
        self.assertTrue(erro.endswith(f"Contribuição barrada: 1 achado(s) no diff contra {self.base}.\n"), erro)

    def passa(self):
        self.assertEqual(self.conferir(), (0, f"ok: nenhum segredo nem caminho pessoal no diff contra {self.base}.\n", ""))

    def test_renomeado_para_env(self):
        self.git("mv", "config.txt", ".env")
        self.assertRegex(self.git("diff", "-M", "--name-status", self.base), r"\AR100\t", "a montagem tem de ser um renomeado")
        self.recusa(".env")

    def test_renomeado_para_env_com_mudanca(self):
        (self.repo / "config.txt").unlink()
        self.gravar("p/.env", TEXTO + "X=1\n")
        self.recusa("p/.env")

    def test_copiado_para_env(self):
        self.git("config", "diff.renames", "copies")
        self.addCleanup(self.git, "config", "--unset", "diff.renames")
        self.gravar("config.txt", TEXTO + "mais uma\n")
        self.gravar("p/.env", TEXTO)
        self.recusa("p/.env")

    def test_tipo_trocado(self):
        (self.repo / "elo" / ".env").unlink()
        self.gravar("elo/.env")
        self.recusa("elo/.env")

    def test_pasta_com_sinais_no_nome(self):
        """O caractere de controle sai como `?`: o nome de um arquivo não escreve linha própria no log."""
        for pasta, impresso in (('a"b', 'a"b'), ("a\tb", "a?b"), ("a\nb", "a?b"), ("a\\b", "a\\b"), ("-a", "-a"), ("a b", "a b"),
                                ("ação", "ação"), ("a\udcffb", "a\udcffb")):  # o último é um byte fora do UTF-8
            with self.subTest(pasta=ascii(pasta)):
                self.gravar(f"{pasta}/.env")
                self.recusa(f"{impresso}/.env")

    def test_maiusculas(self):
        for nome in (".ENV", ".Env", ".ENV.producao", ".env.local", ".env.EXAMPLE"):
            with self.subTest(nome=nome):
                self.gravar(nome)
                self.recusa(nome)

    def test_modelo_e_nome_parecido_passam(self):
        for nome in (".env.example", ".env.sample", ".env.template", 'a"b/.env.example', "a\nb/.env.sample", ".envrc", "meu.env", "nota.md"):
            with self.subTest(nome=nome):
                self.gravar(nome)
                self.passa()

    def test_renomeado_para_modelo_e_env_apagado_passam(self):
        self.git("mv", "config.txt", ".env.example")
        self.passa()
        self.git("rm", "-q", "elo/.env")
        self.passa()

    def test_segredo_em_linha_somada_segue_achado(self):
        """A leitura das linhas somadas não muda: o renomeado com mudança e o nome com sinais já apareciam nela."""
        for nome, impresso in (("p/n.txt", "p/n.txt"), ('a"b.md', 'a\\"b.md'), ("a\tb.md", "a\\tb.md"), ("a\nb.md", "a\\nb.md")):
            with self.subTest(nome=nome):
                (self.repo / "config.txt").unlink()
                self.gravar(nome, TEXTO + f"t = {TOKEN}\n")
                codigo, saida, _ = self.conferir()
                self.assertEqual((codigo, saida), (1, f"  {impresso}:31: possível segredo\n"))


if __name__ == "__main__":
    unittest.main()
