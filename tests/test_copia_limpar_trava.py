"""bin/forge-copia limpar: a trava da limpeza geral e a sobra da cópia aninhada (COPIA-LIMPAR-LIXO-E-TRAVA, v052 E900.747).
Só cópias fictícias, em pasta temporária, com a trava em XDG_STATE_HOME temporário; o gh e o origin são falsos."""
import fcntl
import os
import shutil
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_copia_limpar_corrida as corrida  # noqa: E402  (pelo módulo: a classe importada pelo nome rodaria aqui de novo)
import test_forge_copia_interrompida as interrompida  # noqa: E402
import test_forge_copia_varrer as varrer  # noqa: E402

COBRE = ("bin/forge-copia",)


class LimparTrava(interrompida.Parada, varrer.BaseVarrer):
    limpar = corrida.LimparCorrida.limpar

    def travar(self, modo):
        self.trava = self.home.parent / "estado" / "forge" / "limpeza.trava"
        self.trava.parent.mkdir(parents=True, exist_ok=True)
        arq = open(self.trava, "w")
        self.addCleanup(arq.close)
        fcntl.flock(arq, modo | fcntl.LOCK_NB)  # presa por alguém, o BlockingIOError derruba o teste
        return arq

    def assertRecusa(self, d, *motivos):
        r = self.copia("limpar", str(d))
        self.assertEqual((r.returncode, (d / ".git").is_dir()), (2, True), r.stdout + r.stderr)
        for motivo in motivos:
            self.assertIn(motivo, r.stderr)

    def test_com_a_limpeza_geral_em_curso_a_copia_fica_e_depois_sai(self):
        d, arq = self.novo("c1"), self.travar(fcntl.LOCK_EX)
        self.assertRecusa(d, f"a cópia {d} fica: outra limpeza em curso", "rode o mesmo comando de novo")
        self.assertEqual(self.copia("limpar", str(d), "--seco").returncode, 0)  # o --seco não muda nada: não pede a trava
        arq.close()
        self.assertEqual((self.copia("limpar", str(d)).returncode, d.exists()), (0, False))

    def test_durante_o_limpar_a_limpeza_geral_recusa_e_a_trava_solta_no_fim(self):
        d, vistas = self.novo("c1"), []
        rc, saida = self.limpar(d, lambda: vistas.append(self.copia("varrer", "--apagar")))
        self.assertEqual((vistas[0].returncode, rc), (2, 0), vistas[0].stdout + saida)
        self.assertIn("outra limpeza em curso", vistas[0].stderr)
        self.travar(fcntl.LOCK_EX)

    def test_so_leitura_como_no_sandbox_serve_e_dois_limpar_nao_se_barram(self):
        d, original = self.novo("c1"), os.open
        self.travar(fcntl.LOCK_SH)

        def abrir(caminho, flags, *a, **k):
            if str(caminho) == str(self.trava) and flags & (os.O_RDWR | os.O_WRONLY):
                raise OSError(30, "Read-only file system")
            return original(caminho, flags, *a, **k)
        with mock.patch.object(os, "open", side_effect=abrir):
            rc, saida = self.limpar(d, lambda: None)
        self.assertEqual((rc, d.exists()), (0, False), saida)

    def test_trava_que_nao_abre_segura_a_copia(self):
        d = self.novo("c1")
        (self.home.parent / "estado").write_text("não é pasta")
        self.assertRecusa(d, "não abri a trava da limpeza")

    def test_sobra_da_copia_aninhada_a_limpeza_geral_termina(self):
        d = self.novo("grupo/c1")
        with mock.patch.object(shutil, "rmtree", side_effect=OSError(13, "negado")):
            rc, saida = self.limpar(d, lambda: None)
        self.assertEqual((rc, os.listdir(self.wt / "grupo")), (1, []), saida)
        sobra, = self.lixo()
        self.assertIn(f"terminei .lixo/{sobra!r}", self.copia("varrer", "--apagar").stdout)
        self.assertEqual(self.lixo(), [])

    def test_aninhada_interrompida_na_janela_a_limpeza_geral_devolve_a_wt(self):
        d = self.novo("grupo/c1")
        self.parar("janela", d, "escreve", ("limpar", str(d)))
        self.assertVoltou(self.wt / "c1", self.copia("varrer", "--apagar").stdout)  # e a trava da rodada morta não ficou presa

    def test_aninhada_que_mudou_na_janela_ou_noutra_particao_fica_na_pasta_dela(self):
        d = self.novo("grupo/c1")
        with mock.patch.object(os, "rename", side_effect=OSError(18, "Invalid cross-device link")):
            rc, saida = self.limpar(d, lambda: (d / "escrito").write_text("só aqui"))
        self.assertEqual((rc, (d / "escrito").is_file(), self.lixo()), (1, True, []), saida)
        (d / "escrito").unlink()
        self.assertVoltou(d, self.limpar(d, lambda: (d / "escrito").write_text("só aqui"))[1])


if __name__ == "__main__":
    unittest.main()
