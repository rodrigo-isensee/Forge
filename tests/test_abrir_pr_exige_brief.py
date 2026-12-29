"""bin/forge-abrir-pr (ABRIR-PR-SEM-BRIEF-CONTORNA, v052 E900.860): sem --brief, a branch com brief de código selado recusa e diz qual
passar; sem brief selado, segue com aviso; o que não se lê recusa. O gh é falso; git, briefs e pedido são arquivos reais."""
import contextlib
import hashlib
import io
import os
import resource
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_forge_abrir_pr import FERRAMENTA, Repo, carregar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

COBRE = ("bin/forge-abrir-pr",)
AVISO = "aviso: nenhum brief selado de código para melhoria/x; o escopo do diff não foi conferido"
DUVIDA = "brief: não consegui saber se melhoria/x tem brief selado: "
REMEDIO = "; corrija o caminho citado ou restaure o pedido do brief"
SOMA = "; se o diff soma mais de um, sele um que declare todos os arquivos)"
PRAZO = 60  # segundos: a leitura que espera um escritor não volta nunca
GIB = 1 << 30


def brief(branch="melhoria/x", etapa="Etapa: codigo\n", pedido="x"):
    return f"Pedido: {pedido}\nBranch: {branch}   Base: develop\n{etapa}\n## Entregar\n- o item (E1)\n- arquivos: lib.py\n"


class ExigeBrief(Repo):
    """Os briefs e o pedido moram em `~/.forge-contrib`, a raiz de brief do forge-check (o HOME de cada teste é temporário)."""
    def setUp(self):
        super().setUp()
        self.docs = Path(os.path.realpath(self.env["HOME"])) / ".forge-contrib" / "docs"
        self.salvar("if x > 9:")

    def gravar(self, nome, texto, selar=True, docs=None):
        docs = docs or self.docs
        for pasta in ("briefs", "pedidos"):
            (docs / pasta).mkdir(parents=True, exist_ok=True)
        arquivo, pedido = docs / "briefs" / nome, docs / "pedidos" / "x.md"
        arquivo.write_text(texto, encoding="utf-8")
        antes = pedido.read_text(encoding="utf-8") if pedido.exists() else "# Pedido x\n\n## Histórico\n"
        sha = hashlib.sha256(texto.encode("utf-8")).hexdigest()
        pedido.write_text(antes + (f"- 2026-12-29 10:00: brief selado docs/briefs/{nome} {sha}\n" if selar else ""), encoding="utf-8")
        return arquivo

    def recusado(self, *faltas):
        """Saiu com 1, só com estas faltas (nenhuma outra conferência rodou), sem aviso e sem chamar o gh."""
        r = self.abrir()
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout.splitlines(), ["forge-abrir-pr: x: falta resolver antes do PR (nada foi criado):", *faltas])
        self.assertEqual(self.chamadas_do_gh(), [])

    def aberto_com_aviso(self):
        self.log.unlink(missing_ok=True)
        r = self.abrir()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(AVISO, r.stdout)
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_com_brief_selado_recusa_e_diz_qual_e_com_ele_abre(self):
        arquivo = self.gravar("x-tech-lead-1.md", brief())
        self.recusado(f"brief: melhoria/x tem brief selado: passe --brief {arquivo}")
        r = self.abrir("--brief", str(arquivo))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("aviso: nenhum brief", r.stdout)
        self.assertEqual(len(self.chamadas_do_gh()), 1)

    def test_outro_pedido_na_chamada_nao_contorna(self):
        arquivo = self.gravar("x-tech-lead-1.md", brief())
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "y", "--corpo", "corpo.md", "--titulo", "feat: x"], cwd=self.dir,
                           env=self.env, capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(f"passe --brief {arquivo}", r.stdout)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_o_do_ultimo_selo_vem_primeiro_e_os_outros_sao_citados(self):
        primeiro = self.gravar("x-tech-lead-9.md", brief())
        ultimo = self.gravar("x-tech-lead-10.md", brief(etapa=""))  # sem `Etapa:`, conta como codigo
        self.recusado(f"brief: melhoria/x tem brief selado: passe --brief {ultimo} (outros selados para ela: {primeiro}{SOMA}")
        self.gravar("x-tech-lead-9.md", brief())  # selado de novo: passa a ser o último
        self.recusado(f"brief: melhoria/x tem brief selado: passe --brief {primeiro} (outros selados para ela: {ultimo}{SOMA}")

    def test_brief_mudado_depois_do_selo_segue_recusando(self):
        arquivo = self.gravar("x-tech-lead-1.md", brief())
        arquivo.write_text(brief() + "mudou\n", encoding="utf-8")
        self.recusado(f"brief: melhoria/x tem brief selado: passe --brief {arquivo}")

    def test_brief_com_byte_fora_do_utf8_nao_escapa(self):
        arquivo = self.gravar("x-tech-lead-1.md", brief())
        arquivo.write_bytes(brief().encode("utf-8") + b"\xff\n")
        self.recusado(f"brief: melhoria/x tem brief selado: passe --brief {arquivo}")

    def test_sem_brief_selado_de_codigo_para_a_branch_abre_com_aviso(self):
        self.aberto_com_aviso()  # nem a pasta docs/briefs existe
        self.gravar("x-tech-lead-1.md", brief(), selar=False)
        self.gravar("x-tech-lead-2.md", brief(branch="melhoria/x-outra"))
        self.gravar("x-tech-lead-3.md", brief(etapa="Etapa: review\n"))
        (self.docs / "briefs" / "anexos").mkdir()  # só `.md` é brief
        self.aberto_com_aviso()

    def test_brief_do_proprio_repositorio_tambem_vale(self):
        arquivo = self.gravar("x-tech-lead-1.md", brief(), docs=Path(os.path.realpath(self.dir)) / "docs")
        self.recusado(f"brief: melhoria/x tem brief selado: passe --brief {arquivo}")

    def test_brief_do_projeto_vale_na_copia_da_area_dele(self):
        projeto = Path(os.path.realpath(self.env["HOME"])) / "projeto"
        (projeto / ".forge" / "wt").mkdir(parents=True)
        (projeto / ".forge" / "versao").write_text("1\n", encoding="utf-8")
        self.dir = self.dir.rename(projeto / ".forge" / "wt" / "x")
        arquivo = self.gravar("x-dev-1.md", brief(), docs=projeto / "docs")
        self.recusado(f"brief: melhoria/x tem brief selado: passe --brief {arquivo}")

    def test_pedido_que_nao_se_le_recusa(self):
        arquivo = self.gravar("x-tech-lead-1.md", brief())
        (self.docs / "pedidos" / "x.md").write_bytes(b"\xff")
        self.recusado(f"{DUVIDA}{arquivo}: UnicodeDecodeError{REMEDIO}")
        (self.docs / "pedidos" / "x.md").unlink()
        self.recusado(f"{DUVIDA}{arquivo}: o pedido x do brief não existe em docs/pedidos/ (ou é link){REMEDIO}")

    def test_pasta_ou_brief_que_nao_se_le_recusa(self):
        self.gravar("a.md", brief(branch="melhoria/y"))
        (self.docs / "briefs" / "b.md").mkdir()
        self.recusado(f"{DUVIDA}{self.docs}/briefs/b.md: não é arquivo regular{REMEDIO}")
        (self.docs / "briefs").rename(self.docs / "guardados")
        (self.docs / "briefs").write_text("", encoding="utf-8")
        self.recusado(f"{DUVIDA}{self.docs}/briefs: NotADirectoryError{REMEDIO}")

    def recusado_no_prazo(self, caminho, motivo):
        """Recusa só com a dúvida, em até PRAZO segundos e com 1 GiB de memória: quem espera ou lê sem fim falha aqui."""
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "x", "--corpo", "corpo.md", "--titulo", "feat: x"], cwd=self.dir,
                           env=self.env, capture_output=True, text=True, timeout=PRAZO,
                           preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (GIB, GIB)))
        self.assertEqual((r.returncode, r.stdout.splitlines()[1:]), (1, [f"{DUVIDA}{caminho}: {motivo}{REMEDIO}"]), r.stderr)
        self.assertEqual(self.chamadas_do_gh(), [])

    def test_s1_entrada_especial_sem_escritor_recusa_no_prazo(self):
        self.gravar("b.md", brief(branch="melhoria/y"))
        os.mkfifo(self.docs / "briefs" / "a.md")
        self.recusado_no_prazo(self.docs / "briefs" / "a.md", "não é arquivo regular")

    def test_s2_link_recusa_no_prazo_sem_ler_o_destino(self):
        self.gravar("b.md", brief(branch="melhoria/y"))
        link = self.docs / "briefs" / "a.md"
        for destino in ("/dev/zero", "b.md", "nao-existe.md"):
            with self.subTest(destino):
                link.symlink_to(destino)
                try:
                    self.recusado_no_prazo(link, "é link simbólico")
                finally:
                    link.unlink()

    def test_brief_acima_do_teto_recusa_no_prazo(self):
        arquivo = self.gravar("a.md", brief())
        os.truncate(arquivo, 4 * GIB)  # esparso: quase nada no disco
        self.recusado_no_prazo(arquivo, "passa de 1048576 bytes")

    def test_pasta_que_e_link_recusa_no_prazo(self):
        self.gravar("a.md", brief(branch="melhoria/y"))
        pasta = self.docs / "briefs"
        pasta.rename(self.docs / "guardados")
        for destino in ("guardados", "nao-existe"):
            with self.subTest(destino):
                pasta.symlink_to(destino)
                try:
                    self.recusado_no_prazo(pasta, "é link simbólico")
                finally:
                    pasta.unlink()

    def test_erro_do_sistema_na_leitura_recusa(self):
        arquivo = self.gravar("a.md", brief())
        fc = carregar("forge_check", FERRAMENTA.with_name("forge-check"))
        fc.RAIZES_DE_BRIEF, fc.copias_de_estado = (self.docs.parent,), lambda raiz: ()

        def falha(_):
            raise PermissionError
        fc._ler_regular = falha
        self.assertEqual(carregar("forge_abrir_pr", FERRAMENTA).faltas_sem_brief(fc, self.dir, "melhoria/x"),
                         [f"{DUVIDA}{arquivo}: PermissionError{REMEDIO}"])

    def test_a_ajuda_diz_quando_o_brief_e_obrigatorio(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida), self.assertRaises(SystemExit):
            carregar("forge_abrir_pr", FERRAMENTA).argumentos(["--help"])
        self.assertIn("obrigatório quando a branch tem brief de código selado", " ".join(saida.getvalue().split()))


if __name__ == "__main__":
    unittest.main()
