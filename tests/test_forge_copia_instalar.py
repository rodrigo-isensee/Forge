"""bin/forge-copia --instalar, corte C5 do COPIA-LEVE-DISCO: o lockfile na raiz ou numa subpasta direta, e a instalação nela.

Ataques do C5 (docs/arquitetura/copia-leve-disco.md): subpasta ou lockfile que é link (para fora ou para mais fundo), dois
lockfiles (ordem fixa: a raiz, depois as subpastas em ordem alfabética, e em cada pasta a ordem de `detecta`) e nome de pasta
com shell (o comando é argv, sem shell). Stack falsa em raiz temporária, sem rede, com o ambiente limpo da classe Base.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia as tfc  # noqa: E402  (módulo, não a classe: o unittest não roda os testes dele duas vezes)

PWD = ["sh", "-c", "pwd > instalado.txt"]


class Subpasta(tfc.Base):
    pacote = tfc.Instalar.pacote
    roda = tfc.Instalar.roda

    def arquivos(self, *caminhos, links=()):
        """Cria os lockfiles (e os links, pares caminho -> alvo) na origem e os commita na develop."""
        for c in caminhos:
            (self.origem / c).parent.mkdir(parents=True, exist_ok=True)
            (self.origem / c).write_text("x")
        for c, alvo in links:
            (self.origem / c).parent.mkdir(parents=True, exist_ok=True)
            os.symlink(alvo, self.origem / c)
        self.git(self.origem, "add", "-A")
        self.git(self.origem, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "lock")
        self.git(self.origem, "update-ref", "refs/remotes/origin/develop", "HEAD")

    def instala(self, nome, spec=None):
        self.pacote(spec or {"detecta": ["marca.lock"], "comandos": [PWD]})
        d = self.pasta / nome
        r = self.roda(d, "--instalar")
        return d, r

    def test_lockfile_em_subpasta_instala_nela(self):
        self.arquivos("web/marca.lock")
        d, r = self.instala("s1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(Path((d / "web" / "instalado.txt").read_text().strip()).resolve(), (d / "web").resolve())
        self.assertFalse((d / "instalado.txt").exists())

    def test_raiz_vem_antes_da_subpasta_e_avisa_a_ignorada(self):
        self.arquivos("marca.lock", "web/marca.lock")
        d, r = self.instala("s2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((d / "instalado.txt").exists())
        self.assertFalse((d / "web" / "instalado.txt").exists())
        self.assertIn("ignorei web/marca.lock", r.stderr)

    def test_duas_subpastas_instala_so_na_primeira_em_ordem_alfabetica(self):
        self.arquivos("b/marca.lock", "a/marca.lock")
        d, r = self.instala("s3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((d / "a" / "instalado.txt").exists())
        self.assertFalse((d / "b" / "instalado.txt").exists())
        self.assertIn("ignorei b/marca.lock", r.stderr)

    def test_subpasta_que_e_link_para_fora_nao_instala(self):
        (self.fora / "ext").mkdir()
        (self.fora / "ext" / "marca.lock").write_text("x")
        self.arquivos(links=[("web", str(self.fora / "ext"))])
        d, r = self.instala("s4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("nenhuma stack detectada", r.stderr)
        self.assertFalse((self.fora / "ext" / "instalado.txt").exists())

    def test_subpasta_link_para_mais_fundo_nao_instala(self):
        self.arquivos("pacotes/x/marca.lock", links=[("web", "pacotes/x")])
        d, r = self.instala("s5")
        self.assertIn("nenhuma stack detectada", r.stderr)
        self.assertFalse((d / "pacotes" / "x" / "instalado.txt").exists())

    def test_lockfile_que_e_link_nao_conta(self):
        (self.fora / "marca.lock").write_text("x")
        self.arquivos(links=[("web/marca.lock", str(self.fora / "marca.lock")), ("marca.lock", str(self.fora / "marca.lock"))])
        d, r = self.instala("s6")
        self.assertIn("nenhuma stack detectada", r.stderr)
        self.assertFalse((d / "web" / "instalado.txt").exists() or (d / "instalado.txt").exists())

    def test_nome_de_pasta_com_shell_nao_executa(self):
        nome = "$(touch pwned);touch pwned2"
        self.arquivos(f"{nome}/marca.lock")
        d, r = self.instala("s7")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((d / nome / "instalado.txt").exists())
        for pasta in (d, d / nome, self.origem):
            self.assertFalse((pasta / "pwned").exists() or (pasta / "pwned2").exists(), pasta)

    def test_comandos_por_lockfile_e_ordem_de_detecta(self):
        spec = {"detecta": ["a.lock", "b.lock"], "comandos": [["sh", "-c", "echo geral > feito.txt"]],
                "por_lockfile": {"b.lock": [["sh", "-c", "echo b > feito.txt"]]}}
        self.arquivos("web/b.lock", "api/a.lock", "api/b.lock")
        d, r = self.instala("s8", spec)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((d / "api" / "feito.txt").read_text().strip(), "geral")  # api antes de web; a.lock antes de b.lock
        self.assertIn("ignorei api/b.lock", r.stderr)
        self.assertFalse((d / "web" / "feito.txt").exists())

    def test_comando_do_lockfile_proprio(self):
        spec = {"detecta": ["a.lock", "b.lock"], "comandos": [["sh", "-c", "echo geral > feito.txt"]],
                "por_lockfile": {"b.lock": [["sh", "-c", "echo b > feito.txt"]]}}
        self.arquivos("web/b.lock")
        d, r = self.instala("s9", spec)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((d / "web" / "feito.txt").read_text().strip(), "b")

    def test_spec_invalida_do_c5_sai_1(self):
        self.arquivos("marca.lock")
        for i, spec in enumerate(({"detecta": ["web/marca.lock"], "comandos": [PWD]},
                                  {"detecta": ["marca.lock"], "comandos": [PWD], "por_lockfile": [PWD]},
                                  {"detecta": ["marca.lock"], "comandos": [PWD], "por_lockfile": {"marca.lock": ["sh -c true"]}},
                                  {"detecta": ["marca.lock"], "comandos": ""})):
            (self.fora / "raiz").exists() and tfc.shutil.rmtree(self.fora / "raiz")
            d, r = self.instala(f"s10-{i}", spec)
            self.assertEqual(r.returncode, 1, (spec, r.stderr))
            self.assertIn("inválido", r.stderr)

    def test_node_react_instala_o_package_lock_com_npm_ci(self):
        spec = json.loads((tfc.BIN.parent.parent / "stacks" / "node-react" / "instalar.json").read_text())
        self.assertEqual(spec["detecta"], ["pnpm-lock.yaml", "package-lock.json"])  # ordem fixa: pnpm antes do npm
        self.assertEqual(spec["por_lockfile"], {"package-lock.json": [["npm", "ci"]]})
