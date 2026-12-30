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

COBRE = ("bin/forge-copia",)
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


if __name__ == "__main__":
    unittest.main()
