"""E13.1 do v0456 (decisão do dono, 2026-11-10 21:02): o `bin/forge-testes` carrega o `bin/forge_apoio_testes.py` da
pasta dele; com o apoio como link, a branch apontaria o plano dirigido para outro código. A função `afetados` do
pre-push recusa o plano dirigido quando o apoio é link e roda a suíte inteira (falha fechada); como arquivo comum, o
plano dirigido segue. Reusa o repositório de brinquedo de `test_pre_push_afetados`.
E1.3080 (A1 e A2 da segurança): o `bin/forge-testes` carrega também o `bin/forge_semaforo.py`; a guarda recusa o link
dele e um teste de classe exige na guarda cada módulo que o script carrega pelo caminho.
"""
import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_pre_push_afetados import AFETADOS, HOOK, RAIZ, TODAS, Base  # noqa: E402


class PrePushLinkApoio(Base):
    def test_apoio_comum_segue_o_plano_dirigido(self):
        self.commit("toca a ferramenta", bin__forge_sugerir="x = 2\n")
        codigo, marcas, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(marcas, AFETADOS)
        self.assertIn("rodando só os testes afetados", erro)

    def test_apoio_que_e_link_recusa_o_plano_e_roda_a_suite_inteira(self):
        apoio = self.repo / "bin" / "forge_apoio_testes.py"
        apoio.unlink()
        (self.repo / "bin" / "apoio_real.py").write_text((RAIZ / "bin" / "forge_apoio_testes.py").read_text())
        os.symlink("apoio_real.py", apoio)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "apoio vira link")
        self.git("update-ref", "refs/remotes/origin/develop", self.git("rev-parse", "HEAD"))  # o link já está na base
        self.commit("toca a ferramenta", bin__forge_sugerir="x = 2\n")
        codigo, marcas, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(marcas, TODAS)
        self.assertNotIn("rodando só os testes afetados", erro)

    def test_semaforo_que_e_link_para_fora_do_clone_recusa_o_plano_sem_rodar_o_codigo(self):
        # Sonda S1 da segurança (a8e4fc8): o semáforo comitado como link para um arquivo de fora do clone que grava uma marca.
        fora = self.repo.parent / "semaforo_de_fora.py"
        marca = self.repo.parent / "marca-de-fora"
        fora.write_text((RAIZ / "bin" / "forge_semaforo.py").read_text()
                        + f"\nimport pathlib\npathlib.Path({str(marca)!r}).write_text('rodou')\n")
        semaforo = self.repo / "bin" / "forge_semaforo.py"
        semaforo.unlink()
        os.symlink(fora, semaforo)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "semaforo vira link")
        self.git("update-ref", "refs/remotes/origin/develop", self.git("rev-parse", "HEAD"))
        self.commit("toca a ferramenta", bin__forge_sugerir="x = 2\n")
        codigo, marcas, erro = self.roda()
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(marcas, TODAS)
        self.assertNotIn("rodando só os testes afetados", erro)
        self.assertFalse(marca.exists(), "o plano dirigido rodou o código de fora do clone")


class GuardaCobreOsModulosCarregados(Base):
    """A2: cada módulo que o forge-testes carrega pelo caminho tem `[ ! -L bin/<módulo> ]` na guarda da função afetados."""

    def test_cada_modulo_carregado_pelo_caminho_esta_na_guarda(self):
        fonte = (RAIZ / "bin" / "forge-testes").read_text()
        carregados = re.findall(r'spec_from_file_location\([^)]*Path\(__file__\)\.resolve\(\)\.parent / "([^"]+)"\)', fonte)
        self.assertGreaterEqual(len(carregados), 2, "o padrão de carga mudou: reveja este teste")
        guarda = next(linha for linha in HOOK.read_text().splitlines() if "[ ! -L bin/forge-testes ]" in linha)
        for modulo in carregados:
            self.assertIn(f"[ ! -L bin/{modulo} ]", guarda, f"{modulo} carregado pelo forge-testes fora da guarda do link")


if __name__ == "__main__":
    unittest.main()
