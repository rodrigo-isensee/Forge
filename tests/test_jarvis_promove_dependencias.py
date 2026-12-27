"""COPIA-LEVE-DISCO, corte K4 de docs/arquitetura/copia-leve-disco-2612.md (v049 E1.3984): com a sessão aberta, o `scripts/jarvis`
roda a cada passada do laço (`FORGE_SOLTAR_S`, padrão 600 s) e uma vez no fechar, depois da limpeza, a `forge-copia deps --selar`
do plugin num `python3 -I`, só com `.forge/deps-espera` pasta de verdade e com alguma espera. A saída vai ao
`promover-<projeto>.log`, nunca à tela, e o resultado nunca muda o código da sessão.

`Atalho` usa o mundo falso de tests.test_jarvis_soltar; `DePontaAPonta` usa a forge-copia de verdade e as esperas de
tests.test_forge_copia_deps. Nunca a rede, nunca o repositório real.
Rodar: python3 -m unittest tests.test_jarvis_promove_dependencias
"""
import fcntl
import os
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_forge_copia as tfc  # noqa: E402
import test_forge_copia_deps as tfd  # noqa: E402
import test_jarvis_soltar as tjs  # noqa: E402

SELAR = "deps --selar"
# o modo que o atalho procura no plugin (`def selar(`); com STUB_SELAR_SONO dorme e com STUB_SELAR_RC falha. Com STUB_SONO_ENVIADAS,
# o último varrer do fechar é que dorme, para comer o teto
COPIA_COM_O_MODO = tjs.COPIA_FALSA + """
def selar(seco):
    time.sleep(float(os.environ.get("STUB_SELAR_SONO", "0")))
    sys.exit(int(os.environ.get("STUB_SELAR_RC", "0")))
if sys.argv[1:] == ["deps", "--selar"]:
    selar(False)
if sys.argv[-1] == "--enviadas":
    time.sleep(float(os.environ.get("STUB_SONO_ENVIADAS", "0")))
"""


class Atalho(unittest.TestCase):
    GIT_FALSO, ARGS = tjs.Projeto.GIT_FALSO, tjs.Projeto.ARGS
    escrever = staticmethod(tjs.Mundo.escrever)
    rodar, linhas, chamadas, sonos = tjs.Mundo.rodar, tjs.Mundo.linhas, tjs.Mundo.chamadas, tjs.Mundo.sonos

    def setUp(self):
        tjs.Mundo.setUp(self)
        self.env.pop("SANDBOX_RUNTIME", None)

    def montar(self):
        tjs.Projeto.montar(self)
        self.copia = self.plugin / "bin" / "forge-copia"
        self.escrever(self.copia, COPIA_COM_O_MODO.replace("ORIGEM", "do-plugin"), bash=False)
        self.esperas = self.cwd_ferramenta / ".forge" / "deps-espera"
        self.registro = self.estado / "forge" / "promover-proj.log"
        # o timeout de verdade, que antes grava os argumentos
        self.reg_teto = self.tmp / "teto.log"
        self.escrever(self.tmp / "bin" / "timeout", f'echo "$*" >> "{self.reg_teto}"\nexec {shutil.which("timeout")} "$@"')

    def com_espera(self):
        (self.esperas / "uma").mkdir(parents=True)

    def selos(self):
        return [c for c in self.chamadas() if c[1] == SELAR]

    def sessao(self, passadas=3, **env):
        """uma sessão que sai com 7 depois de `passadas` voltas do laço"""
        r = self.rodar(**{"FORGE_SOLTAR_S": "60", "STUB_CLAUDE_RC": "7", "STUB_ARQ": str(self.reg_sono), "STUB_N": str(passadas),
                           "STUB_VOLTAS": "200", **env})
        self.assertEqual(r.returncode, 7, r.stderr)
        return r

    def ate_selar(self, n=1, **env):
        """uma sessão que sai com 7 depois de `n` promoções do laço"""
        return self.sessao(n, STUB_ARQ=str(self.reg_copia), STUB_ALVO=SELAR, **env)

    def test_promove_a_cada_passada_e_no_fechar_depois_da_limpeza(self):
        self.com_espera()
        self.ate_selar(2)
        modos = [c[1] for c in self.chamadas()]
        self.assertEqual(modos[-3:], ["varrer --apagar", "varrer --apagar --enviadas", SELAR])
        self.assertGreaterEqual(modos[:-3].count(SELAR), 2)
        self.assertLessEqual(modos[:-3].count(SELAR), self.sonos().count("60"), "no máximo uma por passada")
        for c in self.selos():
            self.assertEqual((c[0], c[2], c[3]), (str(self.cwd_ferramenta), "isolado=1", "do-plugin"), c)

    def test_toda_promocao_tem_teto(self):
        self.com_espera()
        self.ate_selar(FORGE_LIMPEZA_TETO="40")
        tetos = [linha.split()[:2] for linha in self.linhas(self.reg_teto) if linha.endswith(SELAR)]
        self.assertEqual(len(tetos), len(self.selos()))
        self.assertEqual({tuple(t) for t in tetos[:-1]}, {("--foreground", "60")})
        self.assertEqual(tetos[-1][0], "--foreground")
        self.assertTrue(30 <= int(tetos[-1][1]) <= 40, f"o fechar fica dentro do FORGE_LIMPEZA_TETO: {tetos[-1]}")

    def test_sem_espera_de_verdade_nao_chama_nem_avisa(self):
        alvo = self.tmp / "de-outro"
        (alvo / "uma").mkdir(parents=True)
        casos = {"sem a pasta": lambda: None, "vazia": self.esperas.mkdir, "link": lambda: self.esperas.symlink_to(alvo),
                 "arquivo": lambda: self.esperas.write_text("x"),
                 "só o .gitignore": lambda: (self.esperas.mkdir(), (self.esperas / ".gitignore").write_text("*\n"))}
        for nome, montar in casos.items():
            with self.subTest(caso=nome):
                if self.esperas.is_symlink() or self.esperas.is_file():
                    self.esperas.unlink()
                elif self.esperas.is_dir():
                    shutil.rmtree(self.esperas)
                for p in (self.reg_copia, self.reg_sono):
                    p.unlink(missing_ok=True)
                montar()
                r = self.sessao()
                self.assertGreaterEqual(self.sonos().count("60"), 3, "o laço rodou")
                self.assertEqual(self.selos(), [])
                self.assertEqual([c[1] for c in self.chamadas()], ["varrer --apagar", "varrer --apagar --enviadas"])
                self.assertNotIn("depend", r.stderr)
                self.assertFalse(self.registro.exists())

    def test_forge_limpeza_0_desliga(self):
        self.com_espera()
        self.sessao(FORGE_LIMPEZA="0", STUB_VOLTAS="10")
        self.assertEqual((self.sonos(), self.chamadas()), ([], []))

    def test_plugin_sem_o_modo_nao_chama_nem_avisa(self):
        self.com_espera()
        self.copia.write_text(self.copia.read_text(encoding="utf-8").replace("def selar(", "def outra("), encoding="utf-8")
        r = self.sessao()
        self.assertGreaterEqual(self.sonos().count("60"), 3, "o laço rodou")
        self.assertEqual(self.selos(), [])
        self.assertTrue(self.chamadas(), "o fechar de sempre rodou")
        self.assertNotIn("depend", r.stderr)
        self.assertFalse(self.registro.exists())

    def test_teto_estourado_no_fechar_corta_e_nao_muda_o_codigo(self):
        self.com_espera()
        inicio = time.monotonic()
        r = self.sessao(1, FORGE_LIMPEZA_TETO="2", STUB_DORME="30", STUB_VOLTAS="1", STUB_SELAR_SONO="25")
        self.assertLess(time.monotonic() - inicio, 15, "a promoção passou do teto")
        self.assertEqual(len(self.selos()), 1)
        self.assertRegex(self.linhas(self.registro)[-1], r"^passada \S+ teto=[12] segundos=[1-9]\d* rc=124$")
        self.assertNotIn("passou do teto", r.stderr, "a limpeza terminou; só a promoção foi cortada")

    def test_limpeza_que_come_o_teto_nao_deixa_promover_sem_teto(self):
        self.com_espera()
        self.sessao(1, FORGE_LIMPEZA_TETO="2", STUB_DORME="30", STUB_VOLTAS="1", STUB_SONO_ENVIADAS="25")
        self.assertEqual([c[1] for c in self.chamadas()], ["varrer --apagar", "varrer --apagar --enviadas"])

    def test_fechar_mata_a_promocao_em_curso(self):
        self.com_espera()
        inicio = time.monotonic()
        self.ate_selar(FORGE_LIMPEZA_TETO="2", STUB_SELAR_SONO="25")
        self.assertLess(time.monotonic() - inicio, 15, "a promoção em curso segurou o fechar")
        for c in self.selos():
            with self.assertRaises(ProcessLookupError, msg=f"o pid {c[4]} da promoção sobreviveu ao fechar"):
                os.kill(int(c[4]), 0)

    def test_falha_da_promocao_fica_no_registro_e_o_laco_segue(self):
        self.com_espera()
        r = self.ate_selar(2, STUB_SELAR_RC="2")
        self.assertGreaterEqual(len(self.selos()), 3, "a passada seguinte tenta de novo")
        texto = self.linhas(self.registro)
        self.assertEqual(texto[-3:-1], ["SAIDA-DA-COPIA", "SAIDA-DA-COPIA-ERRO"])
        self.assertEqual({linha.split()[-1] for linha in [*texto[:-3], texto[-1]]}, {"rc=2"})
        self.assertNotIn("SAIDA-DA-COPIA", r.stdout + r.stderr)
        self.assertNotIn("aviso: a limpeza", r.stderr, "a falha da promoção não é a da limpeza")
        self.assertEqual(self.registro.stat().st_mode & 0o077, 0, "o registro é só do dono")

    def test_registro_guarda_data_e_duracao_das_20_ultimas_passadas(self):
        self.com_espera()
        velhas = [f"passada 2026-01-01T00:00:{n:02}Z teto=60 segundos=60 rc=124" for n in range(30)]
        self.registro.parent.mkdir(parents=True)
        self.registro.write_text("\n".join(["saída de antes", *velhas]) + "\n", encoding="utf-8")
        self.sessao(1, STUB_DORME="30", STUB_VOLTAS="1")  # só o fechar promove
        texto = self.linhas(self.registro)
        self.assertEqual(texto[:-1], [*velhas[-19:], "SAIDA-DA-COPIA", "SAIDA-DA-COPIA-ERRO"])
        self.assertRegex(texto[-1], r"^passada \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ teto=\d+ segundos=\d+ rc=0$")

    def test_registro_que_e_link_nao_e_seguido(self):
        self.com_espera()
        alvo = self.tmp / "alvo.txt"
        alvo.write_text("intacto\n")
        self.registro.parent.mkdir(parents=True)
        self.registro.symlink_to(alvo)
        self.sessao()
        self.assertEqual((self.selos(), alvo.read_text()), ([], "intacto\n"))

    def test_estado_sem_escrita_nao_muda_o_codigo(self):
        self.com_espera()
        self.estado.write_text("nem pasta é\n")
        self.sessao()
        self.assertGreaterEqual(self.sonos().count("60"), 3, "a falha derrubou o laço")
        self.assertEqual(self.selos(), [])


class DePontaAPonta(tfc.Base):
    """a forge-copia de verdade, chamada pelo atalho"""
    pacote, arquivos, roda = tfc.Instalar.pacote, tfc.Subpasta.arquivos, tfc.Instalar.roda
    escreve, chave, esperas, preparar, direto = (tfd.Modelo.escreve, tfd.Modelo.chave, tfd.Modelo.esperas, tfd.Modelo.preparar,
                                                 tfd.Modelo.direto)
    preparar_espera, projeto = tfd.Selar.preparar_espera, tfd.PorProjeto.projeto

    def setUp(self):
        super().setUp()
        self.preparar_espera()
        self.p = self.projeto("proj")
        (self.p / ".forge" / "wt").mkdir()
        (self.pasta / "deps-espera").rename(self.p / ".forge" / "deps-espera")
        self.e = self.p / ".forge" / "deps-espera" / self.e.name
        self.modelo = self.p / ".forge" / "deps" / self.k / "dm" / "propria"
        Path(self.bin).chmod(0o755)
        self.script = Path(self.bin).parent.parent / "scripts" / "jarvis"
        self.script.parent.mkdir()
        shutil.copy(tjs.RAIZ / "scripts" / "jarvis", self.script)
        self.sono = self.fora / "sono.log"
        for nome, corpo in (("claude", tjs.CLAUDE_FALSO), ("sleep", tjs.SLEEP_FALSO), ("forge-doutor", "exit 0"), ("gh", "exit 1")):
            tjs.Mundo.escrever(self.fora / "fbin" / nome, corpo)
        self.env = {k: v for k, v in self.env.items() if not k.startswith(("FORGE_", "STUB_", "CLAUDE_")) and k != "TMUX"}
        self.env.update(FORGE_BASE="0", FORGE_SOLTAR_S="60", REGISTRO_SONO=str(self.sono), REGISTRO_CLAUDE=str(self.fora / "claude.log"),
                        STUB_CLAUDE_RC="7", STUB_ARQ=str(self.sono), STUB_N="3")

    def sessao(self):
        self.sono.unlink(missing_ok=True)
        r = subprocess.run(["bash", str(self.script), "--sem-tmux", "proj"], env=self.env, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=60, cwd=self.home)
        self.assertEqual(r.returncode, 7, r.stderr)

    def dito(self):
        return (self.fora / "estado" / "forge" / "promover-proj.log").read_text(encoding="utf-8")

    def test_espera_completa_vira_modelo(self):
        self.sessao()
        self.assertTrue(self.modelo.is_file())
        self.assertFalse(self.e.exists())

    def test_o_laco_promove_com_a_sessao_ainda_aberta(self):
        visto = self.fora / "visto"
        # o claude falso sai no 2.º sono, com a 1.ª passada completa, e na saída anota se o modelo já existe (o fechar vem depois)
        tjs.Mundo.escrever(self.fora / "fbin" / "claude",
                           f"trap '[ ! -f \"{self.modelo}\" ] || touch \"{visto}\"' EXIT\n{tjs.CLAUDE_FALSO}")
        self.env.update(STUB_N="2", STUB_VOLTAS="500")
        self.sessao()
        self.assertTrue(visto.exists(), "o modelo não existia quando a sessão saiu: só o fechar promoveu")

    def test_espera_em_escrita_fica_e_vira_modelo_quando_termina(self):
        (self.e / "registro.json").rename(self.fora / "registro.json")
        self.sessao()
        self.assertTrue((self.e / "dm" / "propria").is_file())
        self.assertFalse(self.modelo.exists())
        (self.fora / "registro.json").rename(self.e / "registro.json")
        self.sessao()
        self.assertTrue(self.modelo.is_file())

    def test_outra_limpeza_com_a_trava_fica_para_a_proxima(self):
        estado = self.fora / "estado" / "forge"
        estado.mkdir(parents=True)
        with open(estado / "limpeza.trava", "w") as t:
            fcntl.flock(t, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.sessao()
        self.assertIn("outra limpeza em curso", self.dito())
        self.assertRegex(self.dito().splitlines()[-1], "^passada .* rc=2$")
        self.assertTrue(self.e.is_dir())
        self.assertFalse(self.modelo.exists())
        self.sessao()
        self.assertTrue(self.modelo.is_file())


if __name__ == "__main__":
    unittest.main()
