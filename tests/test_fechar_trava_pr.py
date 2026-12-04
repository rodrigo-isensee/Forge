"""FECHAR-TRAVA-POR-PR (v049 E1.158, cartão I-152): a trava por PR do `bin/forge-fechar`.

A segunda sessão que tenta fechar o mesmo PR enquanto a primeira roda, ou depois do merge, para antes do passo 1 com o código 4, sem
enviar, mesclar nem limpar; a trava de sessão morta (pid que não existe, pid reciclado, outro espaço de pids vencido) é liberada.
Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele.
"""
import os
import re
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
SCRIPT = base.SCRIPT

# forge-check falso que, no `pr`, segura só a primeira sessão (a que cria $ESTADO/segura) até o arquivo $ESTADO/solta existir; a
# segunda que passasse da trava seguiria sem esperar (o teste falha rápido, sem processo preso)
CHECK_QUE_SEGURA = ('#!/usr/bin/env bash\necho "forge-check $*" >> "$REGISTRO"\n'
                    '[ "$1" != pr ] || ! mkdir "$ESTADO/segura" 2>/dev/null || while [ ! -f "$ESTADO/solta" ]; do sleep 0.05; done\n'
                    'exit 0\n')
# mv falso: só o da trava morta (destino *.morta.*) muda; "falha" sai com 1 sem mover, "troca" grava uma trava nova antes de mover
MV_FALSO = r'''#!/usr/bin/env bash
case "${2-}" in
  *.morta.*)
    case "$(cat "$ESTADO/mv_modo" 2>/dev/null)" in
      falha) exit 1 ;;
      troca) printf 'rodando 1 nova pid:[0] %s outra\n' "$(date +%s)" > "$1" ;;
    esac ;;
esac
exec "$REAL_MV" "$@"
'''


def inicio_do_pid(pid):
    """A hora de início do pid como o script a grava (`ps -o lstart=` com os brancos trocados por `_`; sem leitura, `vivo`)."""
    saida = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True).stdout.rstrip("\n")
    return re.sub(" +", "_", saida) or "vivo"


class TravaPorPr(unittest.TestCase):
    tearDown = base.Fechar.tearDown
    setUp = base.Fechar.setUp
    git = base.Fechar.git
    fechar = base.Fechar.fechar
    chamadas = base.Fechar.chamadas

    def trava(self):
        url = self.git("remote", "get-url", "origin").rstrip("/")
        url = url[:-4] if url.endswith(".git") else url
        chave = subprocess.run(["git", "hash-object", "--stdin"], input=f"{url} melhoria/x", capture_output=True, text=True,
                               env=self.env, check=True).stdout.strip()
        return self.tmp / ".forge-contrib" / "run" / "fechar-trava" / chave

    def gravar_trava(self, linha):
        t = self.trava()
        t.parent.mkdir(parents=True, exist_ok=True)
        t.write_text(linha + "\n")
        return t

    def ns(self):
        return os.readlink("/proc/self/ns/pid")

    def assert_parou_sem_passo(self, r, trecho):
        self.assertEqual(r.returncode, 4, r.stderr + r.stdout)
        self.assertIn("parou antes do passo 1 (trava por PR", r.stderr)
        self.assertIn(trecho, r.stderr)
        self.assertIn("nada foi enviado, mesclado nem limpo", r.stderr)
        self.assertEqual(self.chamadas(), [])  # nem forge-check nem gh

    def assert_fechou(self, r):
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(any(c.startswith("gh pr merge melhoria/x") for c in self.chamadas()))

    def test_segunda_sessao_ao_mesmo_tempo_para_com_4_e_depois_do_merge_tambem(self):
        (self.tmp / "check").write_text(CHECK_QUE_SEGURA)
        p = subprocess.Popen(["bash", str(SCRIPT), "p1", "--ref", "melhoria/x"], cwd=self.proj, env=self.env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            limite = time.monotonic() + 30
            while not any(c.startswith("forge-check pr") for c in self.chamadas()):
                self.assertLess(time.monotonic(), limite, "a primeira sessão não chegou ao passo 1")
                time.sleep(0.05)
            r = self.fechar("p1", "--ref", "melhoria/x")
            self.assertEqual(r.returncode, 4, r.stderr + r.stdout)
            self.assertIn("outra sessão (pid ", r.stderr)
            self.assertEqual([c for c in self.chamadas() if c.startswith("forge-check pr")], [self.chamadas()[0]])
            (self.estado / "solta").write_text("")
            saida, erro = p.communicate(timeout=90)
            self.assertEqual(p.returncode, 0, erro + saida)
        finally:
            (self.estado / "solta").write_text("")  # o forge-check preso sai (senão segura o pipe e o communicate não volta)
            if p.poll() is None:
                p.kill()
                p.communicate()
        self.assertEqual(sum(c.startswith("gh pr merge") for c in self.chamadas()), 1)
        self.assertTrue(self.trava().read_text().startswith("mesclado "), self.trava().read_text())
        self.registro.write_text("")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_parou_sem_passo(r, "já foi mesclado por uma sessão")
        self.assertIn("--limpar", r.stderr)

    def test_parada_solta_a_propria_trava(self):
        r = self.fechar("p1", "--ref", "melhoria/x", CHECK_RC="1")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertFalse(self.trava().exists())

    def test_trava_de_pid_que_nao_existe_e_liberada(self):
        morto = subprocess.Popen(["true"])
        morto.wait()
        # `vivo` é a hora gravada sem o ps (sandbox com o /proc de outro espaço de pids): o kill -0 do morto falha
        for ini in ("Thu_Jan_1_00:00:00_1970", "vivo"):
            with self.subTest(ini=ini):
                self.gravar_trava(f"rodando {morto.pid} {ini} {self.ns()} {int(time.time())} melhoria/x")
                r = self.fechar("p1", "--ref", "melhoria/x", CHECK_RC="1")  # passou da trava: chega ao passo 1 e para nele
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("parou no passo 1: forge-check pr acusou", r.stderr)
                self.assertIn(f"liberei a trava morta de melhoria/x: o pid {morto.pid} não existe mais", r.stdout)
                self.assertFalse(self.trava().exists())

    def test_pid_reciclado_com_outra_hora_de_inicio_e_trava_morta(self):
        self.gravar_trava(f"rodando {os.getpid()} Thu_Jan_1_00:00:00_1970 {self.ns()} {int(time.time())} melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_fechou(r)
        self.assertIn("pid reciclado", r.stdout)

    def test_outro_espaco_de_pids_prende_ate_6_h(self):
        agora = int(time.time())
        self.gravar_trava(f"rodando 1 x pid:[1] {agora - 60} melhoria/x")
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), "de outro espaço de pids, há ")
        self.gravar_trava(f"rodando 1 x pid:[1] {agora - 21601} melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_fechou(r)
        self.assertIn("passou de 21600s", r.stdout)

    def test_mesclado_recente_para_e_o_limpar_segue_e_apaga(self):
        self.gravar_trava(f"mesclado 1 - {self.ns()} {int(time.time())} 9")
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), "o PR #9 de melhoria/x já foi mesclado")
        r = self.fechar("p1", "--ref", "melhoria/x", "--limpar")
        self.assertNotEqual(r.returncode, 4, r.stderr + r.stdout)
        self.assertIn("o --limpar a apaga", r.stdout)
        self.assertFalse(self.trava().exists())

    def test_mesclado_de_mais_de_24_h_vence(self):
        self.gravar_trava(f"mesclado 1 - {self.ns()} {int(time.time()) - 86401} 9")
        self.assert_fechou(self.fechar("p1", "--ref", "melhoria/x"))

    def test_trava_ilegivel_para(self):
        for linha in ("lixo", "rodando abc x pid:[1] z w"):
            with self.subTest(linha=linha):
                self.gravar_trava(linha)
                self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), "a trava está ilegível")

    def test_recomeco_do_2b_herda_a_trava_do_pai(self):
        # o pai é este processo: o bash do script tem o PPID dele, como o recomeço do trazer_a_base
        self.gravar_trava(f"rodando {os.getpid()} {inicio_do_pid(os.getpid())} {self.ns()} {int(time.time())} melhoria/x")
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x", "--trazida"), "outra sessão (pid ")
        r = self.fechar("p1", "--ref", "melhoria/x", "--trazida", FORGE_FECHAR_LOTE_PAI=str(os.getpid()))
        self.assert_fechou(r)

    def mv_falso(self, modo):
        (self.tmp / "bin" / "mv").write_text(MV_FALSO)
        (self.tmp / "bin" / "mv").chmod(0o755)
        (self.estado / "mv_modo").write_text(modo)
        self.env["REAL_MV"] = shutil.which("mv", path=os.defpath)

    def test_trava_tomada_por_outra_sessao_na_liberacao_volta_ao_lugar(self):
        self.mv_falso("troca")
        self.gravar_trava(f"rodando 1 x pid:[1] {int(time.time()) - 21601} melhoria/x")
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), "outra sessão acabou de tomar a trava")
        self.assertTrue(self.trava().read_text().startswith("rodando 1 nova "))

    def test_liberacao_que_falha_duas_vezes_para(self):
        self.mv_falso("falha")
        self.gravar_trava(f"rodando 1 x pid:[1] {int(time.time()) - 21601} melhoria/x")
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), "enquanto eu liberava a morta")

    def test_pasta_da_trava_que_nao_cria_para_com_1(self):
        (self.tmp / ".forge-contrib").write_text("arquivo no lugar da pasta\n")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("não criei a pasta da trava por PR", r.stderr)
        self.assertEqual(self.chamadas(), [])


if __name__ == "__main__":
    unittest.main()
