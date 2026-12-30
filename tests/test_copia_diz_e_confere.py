"""bin/forge-copia diz só o que faz e confere a base e a espera certas (v052 E900.957): a ajuda do --enviadas, o aviso do nome que o
hook recusa, a conferência da base de objetos e a idade da espera que ficou boa depois de vista.
Só repositório, pasta de casa, base e pasta de estado fictícios, em pasta temporária; nada vai à rede."""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia_base as base  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_copia_deps as deps  # noqa: E402
import test_forge_copia_gerados as gerados  # noqa: E402
import test_forge_copia_nome as nome_unico  # noqa: E402
from apoio_carregar import carregar  # noqa: E402

COBRE = ("bin/forge-copia", "hooks/conformidade.py")  # o hook: a regra do nome, que o aviso repete
MOD = base.MOD
HOOK = Path(__file__).resolve().parent.parent / "hooks" / "conformidade.py"


class Ajuda(unittest.TestCase):
    def test_enviadas_diz_que_troca_o_criterio_e_nao_que_soma(self):
        """O varrer --enviadas não solta a cópia do item que acabou com a branch remota apagada: a ajuda não pode prometer `também`."""
        r = subprocess.run([sys.executable, "-I", str(base.BIN), "--help"], capture_output=True, text=True,
                           env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8"})
        ajuda = " ".join(r.stdout.split())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("--enviadas varrer: no lugar do fim do item, solta a cópia limpa com tudo num ramo vivo do origin e sem PR aberto", ajuda)
        self.assertNotIn("solta também", ajuda)


class NomeDaCopia(unittest.TestCase):
    """O nome que o hook recusa na primeira escrita é avisado já na criação; a cópia nasce do mesmo jeito."""
    setUp, git, clone = nome_unico.NomeUnico.setUp, nome_unico.NomeUnico.git, nome_unico.NomeUnico.clone
    AVISO = "o hook recusa a escrita"

    def test_avisa_exatamente_quando_o_hook_recusaria(self):
        with mock.patch.object(sys, "path", [str(HOOK.parent), *sys.path]):
            hook, wt = carregar("conformidade_do_nome", HOOK), self.pasta / "wt"
        casos = {"x-tech-lead": False, "x-tech-lead-2": False, "x-tech-lead-e23": True, "x-tech-lead-rev": True, "x-tech-lead-2-3": True,
                 "tech-lead": True, "xtech-lead": True, "x-qa-engineer": True, "grupo/x": False}
        for nome, recusa in casos.items():
            with self.subTest(nome):
                r = self.clone(wt / nome, "melhoria/x", "--papel", "tech-lead")
                self.assertEqual(r.returncode, 0, r.stderr)
                motivo = hook.fora_da_propria_copia(str(wt / nome / "f"), str(self.home), str(self.origem), "forge:tech-lead")
                self.assertEqual((self.AVISO in r.stderr, "cópia de outro agente" in (motivo or "")), (recusa, recusa), r.stderr)

    def test_o_aviso_sugere_um_nome_livre_que_o_hook_aceita(self):
        wt = self.pasta / "wt"
        (wt / "x-tech-lead").mkdir(parents=True)
        (wt / "x-tech-lead" / "f").write_text("de outro\n")
        r = self.clone(wt / "x-tech-lead-e23", "melhoria/x", "--papel", "tech-lead")
        self.assertIn(f"use {str(wt / 'x-tech-lead-2')!r}", r.stderr)

    def test_o_clone_sem_branch_tambem_avisa(self):
        d = self.pasta / "wt" / "solto"
        r = subprocess.run([sys.executable, "-I", str(nome_unico.BIN), "clone", str(d), "--d2", "--papel", "tech-lead", "--origem",
                            str(self.origem)], cwd=self.origem, env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"use {str(d.with_name('d2-tech-lead'))!r}", r.stderr)

    def test_sem_papel_ou_fora_da_pasta_das_copias_nao_avisa(self):
        for destino, extra in ((self.pasta / "wt" / "x", ()), (self.pasta / "x", ("--papel", "tech-lead"))):
            with self.subTest(destino=destino.name, extra=extra):
                r = self.clone(destino, "melhoria/x", *extra)
                self.assertEqual((r.returncode, self.AVISO in r.stderr), (0, False), r.stderr)


class BaseConferida(base.Base):
    def setUp(self):
        super().setUp()
        rc, err = self.rodar("base", "--atualizar")
        self.assertEqual(rc, 0, err)

    def objetos_da_sombra(self, comum):
        """As pastas de objetos que a sombra de uma cópia lista."""
        copia = self.tmp / "copia"
        self.git(self.tmp, "init", "-q", str(copia))
        try:
            with mock.patch.dict(os.environ, self.env, clear=True), MOD.sombra(str(copia), False, str(comum)) as g:
                [s] = [x.removeprefix("GIT_COMMON_DIR=") for x in g if x.startswith("GIT_COMMON_DIR=")]
                return (Path(s) / "objects" / "info" / "alternates").read_text().splitlines()
        finally:
            shutil.rmtree(copia)

    def test_a_sombra_confere_a_base_pelo_topo_tambem_com_o_git_em_outra_pasta(self):
        longe = self.tmp / "longe" / "principal.git"
        longe.parent.mkdir()
        for comum in (self.principal / ".git", longe):
            with self.subTest(comum=comum.name):
                if comum == longe:
                    self.git(self.principal, "init", "-q", "--separate-git-dir", str(longe))
                arq = self.principal / ".claude" / "settings.json"
                self.assertEqual(self.objetos_da_sombra(comum)[0], str(self.base / "objects"), "sem cruzar, a base vale")
                self.allow(arq, self.estado)
                self.assertNotIn(str(self.base / "objects"), self.objetos_da_sombra(comum))
                arq.unlink()

    def trancar(self, *livres):
        """Tira a escrita de toda a pasta de estado, menos dos caminhos `livres`."""
        for pasta, subs, arqs in os.walk(self.estado, topdown=False):
            for c in (*(os.path.join(pasta, a) for a in arqs), pasta):
                modo = os.lstat(c).st_mode & 0o777
                os.chmod(c, modo | 0o200 if Path(c) in livres else modo & ~0o222)

    def destrancar(self):
        for pasta, _, _ in os.walk(self.estado):
            os.chmod(pasta, 0o755)

    def motivo_no_sandbox(self):
        """O motivo do base_conferida num filho sem o privilégio que passa por cima do modo (o root do sandbox): a permissão é a real."""
        r = subprocess.run([sys.executable, "-I", "-c", deps.CARGA + "import json\nm = carregar('m', sys.argv[1])\n"
                            "print(json.dumps(m.base_conferida(sys.argv[2], sys.argv[3])))", str(base.BIN), base.URL, str(self.principal)],
                           env={**self.env, "SANDBOX_RUNTIME": "1"}, cwd=self.principal, preexec_fn=gerados.sem_privilegio,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        achada, motivo = json.loads(r.stdout)
        self.assertEqual(achada, None if motivo else str(self.base))
        return motivo

    def test_no_sandbox_a_base_so_vale_sem_escrita_em_nenhum_nivel(self):
        self.addCleanup(self.destrancar)
        self.trancar()
        self.assertIsNone(self.motivo_no_sandbox())
        pacote = next((self.base / "objects" / "pack").glob("*.pack"))
        for livre in (self.estado / "forge", self.base.parent, self.base, self.base / "objects", self.base / "objects" / "pack", pacote,
                      self.base / "config"):
            with self.subTest(livre=str(livre.relative_to(self.estado))):
                self.trancar(livre)
                self.assertIn("o processo escreve", self.motivo_no_sandbox() or "a base valeu")

    def test_no_sandbox_a_pasta_da_base_que_nao_se_lista_nao_vale(self):
        self.addCleanup(self.destrancar)
        self.trancar(self.base / "objects" / "pack")
        os.chmod(self.base / "objects", 0o111)
        self.assertIn("o processo escreve", self.motivo_no_sandbox() or "a base valeu")

    def test_no_sandbox_a_base_ausente_segue_dita_como_ausente(self):
        shutil.rmtree(self.base)
        self.addCleanup(self.destrancar)
        self.trancar()
        self.assertIn("não existe", self.motivo_no_sandbox())


class VistaDaEspera(deps.tfc.Base):
    """A vista criada com a espera em escrita não conta contra a espera que ficou completa: o prazo dela recomeça, uma vez só."""
    pacote, roda, arquivos = deps.tfc.Instalar.pacote, deps.tfc.Instalar.roda, deps.tfc.Subpasta.arquivos
    escreve, chave, esperas = deps.Modelo.escreve, deps.Modelo.chave, deps.Modelo.esperas
    preparar, direto = deps.Modelo.preparar, deps.Modelo.direto
    selar, preparar_espera, fotografia = deps.Selar.selar, deps.Selar.preparar_espera, deps.Selar.fotografia
    na_casa, gancho = deps.Promover.na_casa, deps.Promover.gancho
    vista, vista_ha, linha = deps.EsperaVencida.vista, deps.EsperaVencida.vista_ha, deps.LimpaEspera.linha
    ERRO = "def cai(*a, **k):\n    raise OSError(errno.EIO, 'passageiro')\nm.conferir_espera = cai"

    def setUp(self):
        super().setUp()
        self.preparar_espera()
        self.deps = self.pasta / "deps"
        self.na_casa(self.pasta)

    def com_erro(self):
        """A linha da espera numa rodada em que a conferência dela dá erro de sistema."""
        return self.linha(self.gancho(self.ERRO), self.e)

    def test_espera_completa_vista_em_escrita_ha_8_dias_fica_no_primeiro_erro_e_promove_depois(self):
        registro = self.e / "registro.json"
        texto = registro.read_text()
        registro.unlink()
        self.assertEqual(self.selar("--selar").stdout, "")  # a rodada vê a espera em escrita
        self.vista_ha(self.e, 8 * deps.DIA)
        registro.write_text(texto)
        self.assertRegex(self.com_erro(), r"passageiro.* \(espera \S+\)\Z")
        self.assertLess(abs(time.time() - self.vista(self.e).stat().st_mtime), 600)
        self.assertEqual(self.linha(self.selar("--selar"), self.e), f"promovida {self.k} (espera {self.e.name})")
        self.assertFalse(self.vista(self.e).exists())

    def test_o_prazo_recomeca_uma_vez_e_o_erro_que_dura_7_dias_ainda_apaga(self):
        self.vista_ha(self.e, 8 * deps.DIA)
        self.assertNotIn("apaga", self.com_erro())
        self.vista_ha(self.e, 7 * deps.DIA - 300)
        antes = self.vista(self.e).stat().st_mtime_ns
        self.assertNotIn("apaga", self.com_erro())
        self.assertEqual(self.vista(self.e).stat().st_mtime_ns, antes, "a rodada seguinte não renova o prazo")
        self.vista_ha(self.e, 7 * deps.DIA + 60)
        self.assertTrue(self.com_erro().endswith("; apagada"))
        self.assertFalse(self.e.exists() or self.vista(self.e).exists())

    def test_tirar_o_registro_depois_nao_renova_o_prazo(self):
        """Quem escreve na espera não a segura indo e voltando entre completa e em escrita."""
        self.com_erro()
        (self.e / "registro.json").unlink()
        self.vista_ha(self.e, deps.HORA + 60)
        self.assertTrue(self.linha(self.selar("--selar"), self.e).endswith("; apagada"))

    def test_o_seco_diz_o_mesmo_e_nao_mexe_na_vista(self):
        (self.e / "marca.lock").unlink()  # a conferência dá erro de sistema
        self.vista_ha(self.e, 8 * deps.DIA)
        antes = self.fotografia()
        seco = self.linha(self.selar(), self.e)
        self.assertEqual(self.fotografia(), antes)
        self.assertTrue(re.fullmatch(r"recusaria .*FileNotFoundError.* \(espera \S+\)", seco), seco)
        self.assertEqual(self.linha(self.selar("--selar"), self.e), seco.replace("recusaria", "recusada", 1))


if __name__ == "__main__":
    unittest.main()
