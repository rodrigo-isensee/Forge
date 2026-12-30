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


if __name__ == "__main__":
    unittest.main()
