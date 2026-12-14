"""FORGE-FECHAR-PROMOVER-DESCOBRE-TARDE (v049 E1.906): o `--promover <sha> --dry-run` roda o P2 de verdade (só leitura, sem busca).

O `promover-homolog.py --conferir-ref` roda contra a origin/homolog local, como o 1c do --dry-run (`conferir_1c`), e a recusa para com rc 1
antes da rodada real. Reaproveita o ambiente de `test_fechar` (repositório temporário, `gh`, `git` e `forge-check` falsos).
"""
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)


class FecharPromoverDryRun(base.AmbienteFechar, unittest.TestCase):
    fechar = base.Fechar.fechar

    def setUp(self):
        super().setUp()
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge",\n  "version": "0.9.0"\n}\n')
        self.git("commit", "-q", "-am", "chore(release): 0.9.0")
        self.marca = self.git("rev-parse", "HEAD")
        self.git("push", "-q", "origin", "develop")

    def promover(self, *extra, sha=None, **env):
        return self.fechar("release-0.9.0", "--promover", sha or self.marca, "--dry-run", *extra, **env)

    def conferido(self):
        p = self.estado / "promover"
        return p.read_text() if p.exists() else ""

    def foto(self):
        """Refs e árvore do clone e refs do servidor: o --dry-run não muda nada."""
        return (self.git("for-each-ref"), self.git("status", "--porcelain", "--untracked-files=all"),
                self.git("ls-remote", "origin"))

    def assert_parou_sem_nada(self, r):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("nada foi aberto nem mesclado", r.stderr)
        self.assertNotIn("[P3]", r.stdout)
        self.assertEqual(self.chamadas(), [])

    # Ataque 1: a recusa do --conferir-ref para o --dry-run com rc 1 e a saída dele (antes: rc 0 e só texto)
    def test_p2_que_recusa_para_com_1_e_a_saida_do_conferir_ref(self):
        r = self.promover(PROMOVER_RC="1", PROMOVER_SAIDA="versão 0.9.0 menor que a 0.9.1 da homolog")
        self.assert_parou_sem_nada(r)
        self.assertIn("versão 0.9.0 menor que a 0.9.1 da homolog", r.stderr)
        self.assertIn("conferido contra a origin/homolog local", r.stderr)
        self.assertEqual(self.conferido(), f"--conferir-ref {self.marca}\n")

    # Ataque 2: --conferir-ref com rc 0 imprime P1 a P6 e sai com 0, sem gh nem servidor
    def test_p2_promovivel_imprime_os_seis_passos_e_sai_com_0(self):
        r = self.promover()
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        for p in ("P1", "P2", "P3", "P4", "P5", "P6"):
            self.assertIn(f"[{p}]", r.stdout)
        self.assertIn("P2: promovível (contra a origin/homolog local", r.stdout)
        self.assertEqual(self.conferido(), f"--conferir-ref {self.marca}\n")
        self.assertEqual(self.chamadas(), [])

    # Ataque 3: sem a origin/homolog local, para claro antes do script (não o fatal do git)
    def test_sem_origin_homolog_para_com_o_fetch_que_resolve_sem_rodar_o_script(self):
        self.sem_homolog_local()
        r = self.promover()
        self.assert_parou_sem_nada(r)
        self.assertIn("parou no passo P2 do --dry-run: sem a origin/homolog neste clone", r.stderr)
        self.assertIn("git fetch origin homolog", r.stderr)
        self.assertEqual(self.conferido(), "")

    # Ataque 4: script ausente para com 1 (a regra de conferir_1c)
    def test_script_ausente_para_com_1(self):
        r = self.promover(FORGE_PROMOVER=str(self.tmp / "nao-existe.py"))
        self.assert_parou_sem_nada(r)
        self.assertIn("não achei", r.stderr)

    # Ataque 5: sem --dry-run, o caminho real roda o P2 depois do P1, como antes (a recusa para no real também)
    def test_sem_dry_run_o_real_segue_parando_no_p2(self):
        r = self.fechar("release-0.9.0", "--promover", self.marca, "--espera", "0", PROMOVER_RC="1")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("[P2]", r.stdout)
        self.assertNotIn("[P3]", r.stdout)
        self.assertNotIn("--dry-run: conferido", r.stderr)

    # Ataque 6: sha mal formado ou que não é commit deste clone recusa antes de rodar o script
    def test_sha_mal_formado_ou_sem_commit_recusa_sem_rodar_o_script(self):
        for sha, trecho in (("XYZ", "sha de 40 hex"), ("f" * 40, "não é um commit deste clone")):
            with self.subTest(sha=sha):
                r = self.promover(sha=sha)
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn(trecho, r.stderr)
                self.assertEqual(self.conferido(), "")

    # Ataque 7: o --dry-run não grava nada (refs, árvore e servidor iguais), passe ou recuse
    def test_dry_run_nao_grava_nada(self):
        for rc in ("0", "1"):
            with self.subTest(rc=rc):
                antes = self.foto()
                self.promover(PROMOVER_RC=rc)
                self.assertEqual(self.foto(), antes)

    def test_o_sha_e_um_blob_nao_um_commit(self):
        blob = self.git("rev-parse", f"{self.marca}:a")
        r = self.promover(sha=blob)
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("não é um commit deste clone", r.stderr)
        self.assertEqual(self.conferido(), "")


class FecharPromoverP1Motivo(base.AmbienteFechar, unittest.TestCase):
    """PROMOCAO-PAR-MOTIVO (v049 E1.1647): o P1 do --promover separa a catraca que não carregou do par fora da tabela, cada um com o motivo
    real; os dois param com 1 antes do P2 (a recusa não muda). Roda uma cópia do script numa árvore temporária com o tests/catraca.py dado."""

    def setUp(self):
        super().setUp()
        self.arvore = self.tmp / "arvore"
        (self.arvore / "bin").mkdir(parents=True)
        (self.arvore / "tests").mkdir()
        shutil.copy(base.SCRIPT, self.arvore / "bin" / "forge-fechar")
        # link, não cópia: a catraca acha os vizinhos (neutralidade) pelo caminho resolvido, o da árvore real
        (self.arvore / "tests" / "catraca.py").symlink_to(base.RAIZ / "tests" / "catraca.py")

    def marca(self, versao):
        (self.proj / ".claude-plugin" / "plugin.json").write_text(f'{{\n  "name": "forge",\n  "version": "{versao}"\n}}\n')
        self.git("commit", "-q", "-am", f"chore(release): {versao}")
        self.git("push", "-q", "origin", "develop")
        return self.git("rev-parse", "HEAD")

    def promover(self, sha):
        return subprocess.run(["bash", str(self.arvore / "bin" / "forge-fechar"), "release-x", "--promover", sha, "--espera", "0"],
                              cwd=self.proj, env=dict(self.env, PROMOVER_RC="1"), capture_output=True, text=True, timeout=60)

    def assert_parou_no_p1(self, r):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo P1", r.stderr)
        self.assertNotIn("[P2]", r.stdout)
        self.assertEqual(self.estado.joinpath("promover").exists(), False)

    def test_catraca_que_nao_carrega_diz_o_motivo_e_nao_culpa_a_versao(self):
        sha = self.marca("0.9.0")
        for caso, trecho in (("sintaxe", "SyntaxError"), ("ausente", "FileNotFoundError")):
            with self.subTest(caso=caso):
                alvo = self.arvore / "tests" / "catraca.py"
                if caso == "sintaxe":
                    alvo.unlink()
                    alvo.write_text("isto não é python (\n", encoding="utf-8")
                else:
                    alvo.unlink(missing_ok=True)
                r = self.promover(sha)
                self.assert_parou_no_p1(r)
                self.assertIn("não consegui ler a tabela de promoções", r.stderr)
                self.assertIn(trecho, r.stderr)
                self.assertNotIn("não é X.Y.Z", r.stderr)
                self.assertNotIn("não está na tabela", r.stderr)

    def test_catraca_de_blob_diferente_da_develop_diz_recusado_e_nao_culpa_a_versao(self):
        # conferência ligada: a develop do servidor tem este forge-fechar e uma catraca de outro blob que o tests/catraca.py da árvore;
        # o carregar recusa com sys.exit(texto), um SystemExit que só o except BaseException leva ao rc 2 (A1 do QA)
        del self.env["FORGE_FECHAR_COPIA_LIVRE"]
        for rel, dados in (("bin/forge-fechar", base.SCRIPT.read_bytes()), ("tests/catraca.py", b"PROMOCOES = ()\n")):
            (self.proj / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.proj / rel).write_bytes(dados)
            self.git("add", rel)
        self.git("commit", "-q", "-m", "chore: auxiliares")
        r = self.promover(self.marca("0.9.0"))
        self.assert_parou_no_p1(r)
        self.assertIn("não consegui ler a tabela de promoções", r.stderr)
        self.assertIn("recusado", r.stderr)
        self.assertIn("difere do da origin/develop conferida", r.stderr)
        self.assertNotIn("não está na tabela", r.stderr)
        self.assertNotIn("não é X.Y.Z", r.stderr)

    def test_stderr_da_catraca_vira_uma_linha_com_os_ultimos_300(self):
        # A1 da segurança (sonda S8): o que a catraca escreve no stderr fora da exceção não forja linha nem passa do teto
        alvo = self.arvore / "tests" / "catraca.py"
        alvo.unlink()
        alvo.write_text('import sys\nsys.stderr.write("x" * 500 + "\\n[P2] FALSA\\r\\x1b[2K\\n")\nraise RuntimeError("fim")\n',
                        encoding="utf-8")
        r = self.promover(self.marca("0.9.0"))
        self.assert_parou_no_p1(r)
        linha = next(l for l in r.stderr.splitlines() if "não consegui ler a tabela de promoções" in l)
        self.assertIn("RuntimeError: fim", linha)
        self.assertNotIn("x" * 301, linha)
        self.assertFalse([l for l in r.stderr.splitlines() if l.startswith("[P2]")], r.stderr)
        self.assertNotIn("\r", r.stderr)
        self.assertNotIn("\x1b", r.stderr)

    def test_versao_fora_de_x_y_z_diz_que_o_par_nao_esta_na_tabela(self):
        r = self.promover(self.marca("0.9.0-rc1"))
        self.assert_parou_no_p1(r)
        self.assertIn("promocao/0.9.0-rc1 -> homolog não está na tabela de promoções", r.stderr)
        self.assertIn("a versão 0.9.0-rc1 não é X.Y.Z", r.stderr)
        self.assertNotIn("não consegui ler", r.stderr)

    def test_versao_x_y_z_passa_do_p1(self):
        r = self.promover(self.marca("0.9.1"))
        self.assertIn("[P2]", r.stdout, r.stderr)
        self.assertNotIn("parou no passo P1", r.stderr)


AVISO = "toca caminho de controle que a catraca protege"
NAO_CONFERI = "não consegui conferir se o diff toca caminho de controle"


class FecharPromoverDryRunControle(base.AmbienteFechar, unittest.TestCase):
    """I-175 e I-281 (v049 E1.1957): o `--promover --dry-run` avisa os caminhos de controle da catraca (PROTEGIDOS de tests/catraca.py) que
    a leva develop→homolog toca, como o --dry-run da branch; o aviso não muda o rc nem o --promover real. A leva é a da catraca: o diff
    desde o merge-base da marca com a origin/homolog local (base_efetiva), sem busca."""
    fechar = base.Fechar.fechar

    def marca(self, *protegidos):
        for rel in protegidos:
            (self.proj / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.proj / rel).write_text("x\n", encoding="utf-8")
            self.git("add", rel)
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge",\n  "version": "0.9.0"\n}\n')
        self.git("commit", "-q", "-am", "chore(release): 0.9.0")
        self.git("push", "-q", "origin", "develop")
        return self.git("rev-parse", "HEAD")

    def promover(self, sha, *extra, **env):
        return self.fechar("release-0.9.0", "--promover", sha, *extra, **env)

    # Ataque 1: a leva muda um workflow e um hook protegido; antes, o ensaio saía com 0 sem aviso e o rótulo só aparecia no P6
    def test_leva_com_controle_avisa_os_caminhos_e_sai_com_0(self):
        r = self.promover(self.marca(".github/workflows/ci.yml", "hooks/conformidade.py"), "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        linha = next((l for l in r.stdout.splitlines() if AVISO in l), "")
        self.assertIn("a leva develop→homolog", linha, r.stdout)
        self.assertIn(".github/workflows/ci.yml", linha)
        self.assertIn("hooks/conformidade.py", linha)
        self.assertIn("afrouxa-regra", linha)
        self.assertNotIn("plugin.json", linha)
        self.assertEqual(self.chamadas(), [])

    # Ataque 2: leva sem caminho de controle não avisa (aviso sempre presente vira ruído e deixa de ser lido)
    def test_leva_sem_controle_nao_avisa(self):
        r = self.promover(self.marca(), "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn(AVISO, r.stdout)
        self.assertNotIn(NAO_CONFERI, r.stdout)

    # Ataque 3: o controle que já está na origin/homolog local não é da leva (a catraca mede desde o merge-base com a homolog)
    def test_controle_ja_na_homolog_nao_e_da_leva(self):
        antes = self.marca(".githooks/pre-push")
        self.git("update-ref", "refs/remotes/origin/homolog", antes)
        (self.proj / "a").write_text("2\n")
        self.git("commit", "-q", "-am", "feat: a")
        r = self.promover(self.git("rev-parse", "HEAD"), "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertNotIn(AVISO, r.stdout)

    # Ataque 4: catraca que não carrega (blob diferente do da develop conferida) avisa que não conferiu, em vez de calar
    def test_catraca_que_nao_carrega_avisa_que_nao_conferiu(self):
        del self.env["FORGE_FECHAR_COPIA_LIVRE"]
        for rel, dados in (("bin/forge-fechar", base.SCRIPT.read_bytes()), ("tests/catraca.py", b"PROTEGIDOS = ()\n")):
            (self.proj / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.proj / rel).write_bytes(dados)
            self.git("add", rel)
        self.git("commit", "-q", "-m", "chore: auxiliares")
        r = self.promover(self.marca(), "--dry-run")
        self.assertIn(NAO_CONFERI, r.stdout, r.stderr)
        self.assertNotIn(AVISO, r.stdout)

    # Ataque 5: o P2 que recusa para antes do aviso; o --promover real não ganha o aviso nem chamada nova
    def test_p2_que_recusa_e_o_real_nao_avisam(self):
        sha = self.marca(".github/workflows/ci.yml")
        for extra in (("--dry-run",), ("--espera", "0")):
            with self.subTest(extra=extra):
                r = self.promover(sha, *extra, PROMOVER_RC="1")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertNotIn(AVISO, r.stdout + r.stderr)
                self.assertNotIn(NAO_CONFERI, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
