"""E1.1140 (RELEASE-ABRE-PEDIDO-PELA-FERRAMENTA, fatia 1): scripts/abrir-pedido-release.py grava o pedido
release-X.Y.Z.md com o corte do pedido da release anterior, sem sobrescrever. A pasta de pedidos é fixture no TMPDIR."""
import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "abrir-pedido-release.py"
ANTERIOR = "---\nid: release-0.49.4\n---\n# Pedido release-0.49.4\n\n- **Depende de:** v049\n\n## Histórico\n"
ETAPAS = ("E2.1 (tech-lead)", "E2.2 (qa-engineer)", "E2.3 (devops-engineer)", "E2.4 (security-engineer)",
          "E2.5 (agile-coach)", "E3.1 (tech-lead)")


def rodar(*args, timeout=30):
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8"}  # ambiente limpo (AR-4)
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True, env=env,
                          timeout=timeout)


def carregar():
    """O script carregado no processo, para simular erro de E/S que o root não provoca por permissão."""
    spec = importlib.util.spec_from_file_location("abrir_pedido_release", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class AbrirPedidoRelease(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.base = Path(self._tmp.name)
        self.pedidos = self.base / "pedidos"
        self.pedidos.mkdir()
        (self.pedidos / "release-0.49.4.md").write_text(ANTERIOR, encoding="utf-8")

    def conteudo(self):
        return sorted(p.name for p in self.pedidos.iterdir())

    def test_ataque_1_cria_o_pedido_com_o_corte_da_release_anterior(self):
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 0, r.stderr)
        texto = (self.pedidos / "release-0.49.5.md").read_text(encoding="utf-8")
        self.assertTrue(texto.startswith("---\nid: release-0.49.5\n---\n"), texto[:60])
        self.assertIn("\n- **Depende de:** v049\n", texto)
        linhas = texto.splitlines()
        for etapa in ETAPAS:
            self.assertEqual(sum(1 for l in linhas if l.startswith(f"- {etapa}: ")), 1, etapa)
        self.assertIn("docs/reviews/release-0.49.5.md", texto)
        self.assertIn("pedido aberto pela ferramenta", texto.split("## Histórico", 1)[1])
        self.assertNotIn("0.49.4", texto)

    def test_e3_1_lista_os_pre_requisitos_que_o_1c_do_forge_fechar_confere(self):
        # E1.1242: o 1c (promover-homolog.py --conferir-ref) para sem a retro, com fragmento em changelog.d/ ou sem a versão nova
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 0, r.stderr)
        texto = (self.pedidos / "release-0.49.5.md").read_text(encoding="utf-8")
        e3_1 = [l for l in texto.splitlines() if l.startswith("- E3.1 (tech-lead): ")]
        self.assertEqual(len(e3_1), 1, texto)
        exigidos = {
            "retro": ("a retro dos erros da 0.49.5 (a da E2.5, no repositório de controle), com todo erro da janela classificado",),
            "fragmentos": ("bin/forge-changelog release", "`## [0.49.5]`", "`## [Não publicado]` vazio",
                           "nenhum fragmento em changelog.d/"),
            "versao": ("a versão 0.49.5 no .claude-plugin/plugin.json do commit promovido, maior que a da homolog",),
        }
        for nome, trechos in exigidos.items():
            for trecho in trechos:
                with self.subTest(pre_requisito=nome, trecho=trecho):
                    self.assertIn(trecho, e3_1[0])
        self.assertIn("o 1c do forge-fechar (scripts/promover-homolog.py --conferir-ref) só promove com: ", e3_1[0])

    def test_ataque_2_segunda_rodada_sai_1_e_nao_toca_o_pedido(self):
        self.assertEqual(rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos)).returncode, 0)
        alvo = self.pedidos / "release-0.49.5.md"
        with alvo.open("a", encoding="utf-8") as f:
            f.write("- 2026-12-09 10:00: Jarvis: linha acrescentada depois\n")
        antes = alvo.read_bytes()
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos), "--depende-de", "outro")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("já existe", r.stderr)
        self.assertEqual(alvo.read_bytes(), antes)

    def test_ataque_3_versao_fora_da_forma_sai_2_sem_gravar(self):
        antes = self.conteudo()
        # S1: dígitos não ASCII (U+1D7CE, arábico-índicos, largura cheia), zeros à esquerda e tamanho livre
        for versao in ("0.49", "v0.49.5", "0.49.5/../x", "", "0.49.5\n", "0.49.5.1", "\U0001D7CE.49.5",
                       "٠.٤٩.٥", "０.49.5", "0.049.5", "00.49.05", "0.49." + "9" * 300,
                       "0.49.1234567"):
            with self.subTest(versao=versao):
                r = rodar("--versao", versao, "--pedidos", str(self.pedidos))
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("forma X.Y.Z", r.stderr)
                self.assertEqual(self.conteudo(), antes)
        self.assertEqual(sorted(p.name for p in self.base.iterdir()), ["pedidos"])

    def test_ataque_4_pasta_link_ou_inexistente_sai_2_sem_gravar(self):
        link = self.base / "link"
        link.symlink_to(self.pedidos, target_is_directory=True)
        for pasta in (link, self.base / "nao-existe"):
            with self.subTest(pasta=pasta.name):
                r = rodar("--versao", "0.49.5", "--pedidos", str(pasta))
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("--pedidos", r.stderr)
        self.assertEqual(self.conteudo(), ["release-0.49.4.md"])
        self.assertFalse((self.base / "nao-existe").exists())

    def test_ataque_5_sem_origem_pede_depende_de(self):
        (self.pedidos / "release-0.49.4.md").unlink()
        (self.pedidos / "v049.md").write_text("- **Depende de:** v048\n", encoding="utf-8")  # só release-*.md conta
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("informe --depende-de", r.stderr)
        self.assertEqual(self.conteudo(), ["v049.md"])
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos), "--depende-de", "v049")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("\n- **Depende de:** v049\n", (self.pedidos / "release-0.49.5.md").read_text(encoding="utf-8"))

    def test_release_anterior_sem_depende_de_conta_como_sem_origem(self):
        (self.pedidos / "release-0.49.4.md").write_text("---\nid: release-0.49.4\n---\n", encoding="utf-8")
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("informe --depende-de", r.stderr)

    def test_origem_e_a_maior_versao_pela_ordem_numerica(self):
        (self.pedidos / "release-0.49.10.md").write_text("- **Depende de:** v0410\n", encoding="utf-8")
        (self.pedidos / "release-0.49.9.md").write_text("- **Depende de:** v049\n", encoding="utf-8")
        (self.pedidos / "release-9.9.9.md.bak").write_text("- **Depende de:** errado\n", encoding="utf-8")  # nome inteiro
        r = rodar("--versao", "0.49.11", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("\n- **Depende de:** v0410\n", (self.pedidos / "release-0.49.11.md").read_text(encoding="utf-8"))

    def test_origem_so_de_nome_ascii_sem_zeros_a_esquerda(self):
        # S2: release-*.md com homóglifo ou zero à esquerda venceria o max e ditaria o Depende de
        (self.pedidos / "release-\U0001D7D7.99.99.md").write_text("- **Depende de:** veneno\n", encoding="utf-8")
        (self.pedidos / "release-0.050.0.md").write_text("- **Depende de:** zeros\n", encoding="utf-8")
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("\n- **Depende de:** v049\n", (self.pedidos / "release-0.49.5.md").read_text(encoding="utf-8"))

    def test_origem_que_nao_e_arquivo_comum_fica_de_fora(self):
        # S3: pasta homônima, simbólico para fora, simbólico pendente e FIFO como maior release-*.md
        fora = self.base / "fora.md"
        fora.write_text("- **Depende de:** de-fora\n", encoding="utf-8")
        maior = self.pedidos / "release-9.9.9.md"
        criar = {"pasta": maior.mkdir, "simbolico": lambda: maior.symlink_to(fora),
                 "simbolico-pendente": lambda: maior.symlink_to(self.base / "sumiu"),
                 "fifo": lambda: os.mkfifo(maior)}
        for nome, cria in criar.items():
            with self.subTest(origem=nome):
                cria()
                try:
                    r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos), timeout=10)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    alvo = self.pedidos / "release-0.49.5.md"
                    self.assertIn("\n- **Depende de:** v049\n", alvo.read_text(encoding="utf-8"))
                    alvo.unlink()
                finally:
                    maior.rmdir() if nome == "pasta" else maior.unlink()

    def test_origem_ilegivel_sai_2_sem_gravar(self):
        (self.pedidos / "release-9.9.9.md").write_bytes(b"- **Depende de:** \xff\xfe\n")
        r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("ilegível", r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertFalse((self.pedidos / "release-0.49.5.md").exists())

    def test_erro_de_leitura_ou_gravacao_sai_2(self):
        mod = carregar()
        erro = PermissionError(13, "Permission denied")
        alvos = {"leitura": (Path, "read_text"), "gravacao": (mod.os, "open")}
        for nome, (dono, atributo) in alvos.items():
            with self.subTest(erro=nome), unittest.mock.patch.object(dono, atributo, side_effect=erro):
                saida = io.StringIO()
                with contextlib.redirect_stderr(saida):
                    rc = mod.main(["--versao", "0.49.5", "--pedidos", str(self.pedidos)])
                self.assertEqual(rc, 2, saida.getvalue())
                self.assertIn("Permission denied", saida.getvalue())
        self.assertEqual(self.conteudo(), ["release-0.49.4.md"])

    def test_depende_de_fora_da_forma_sai_2_sem_gravar(self):
        for dep in ("v049\n## Etapas", "../v049", ""):
            with self.subTest(dep=dep):
                r = rodar("--versao", "0.49.5", "--pedidos", str(self.pedidos), "--depende-de", dep)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("--depende-de", r.stderr)
        self.assertEqual(self.conteudo(), ["release-0.49.4.md"])


if __name__ == "__main__":
    unittest.main()
