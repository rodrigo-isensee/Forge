"""FECHAR-TRAVA-POR-PR (v049 E1.158, cartão I-152): a trava por PR do `bin/forge-fechar`.

A segunda sessão que tenta fechar o mesmo PR enquanto a primeira roda, ou depois do merge, para antes do passo 1 com o código 4, sem
enviar, mesclar nem limpar; a trava de sessão morta (pid que não existe, pid reciclado, outro espaço de pids vencido) é liberada.
Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele.
"""
import hashlib
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
import test_fechar_base_andou as andou  # noqa: E402  (idem)
from apoio_locale import exigir_locale  # noqa: E402
SCRIPT = base.SCRIPT

# forge-check falso que, no `pr`, segura só a primeira sessão (a que cria $ESTADO/segura) até o arquivo $ESTADO/solta existir; a
# segunda que passasse da trava seguiria sem esperar (o teste falha rápido, sem processo preso)
CHECK_QUE_SEGURA = ('#!/usr/bin/env bash\necho "forge-check $*" >> "$REGISTRO"\n'
                    '[ "$1" != pr ] || ! mkdir "$ESTADO/segura" 2>/dev/null || while [ ! -f "$ESTADO/solta" ]; do sleep 0.05; done\n'
                    'exit 0\n')
# FECHAR-TRAVA-ORFA-NO-FATAL: forge-check falso cujo `pr` de número $SEGURA_NA (1 o do passo 1, 2 o do recomeço do 2b) grava
# $ESTADO/segurando e fica preso até $ESTADO/solta; com $ESTADO/morre, o `pr` morre por KILL (o erro fatal do filho)
CHECK_SEGURA_NA = ('#!/usr/bin/env bash\necho "forge-check $*" >> "$REGISTRO"\n[ "$1" = pr ] || exit 0\n'
                   '[ ! -f "$ESTADO/morre" ] || kill -KILL $$\necho x >> "$ESTADO/prs"\n'
                   '[ "$(wc -l < "$ESTADO/prs")" -ge "$SEGURA_NA" ] || exit 0\ntouch "$ESTADO/segurando"\n'
                   'while [ ! -f "$ESTADO/solta" ]; do sleep 0.05; done\nexit 0\n')
# gh embrulhado (formato da sonda S1 da segurança): o `pr merge` grava o pid de quem o chama em $ESTADO/merge_preso_ppid e fica preso até
# $ESTADO/solta (marca gravada num temporário e renomeada: quem espera o arquivo nunca o lê vazio); o resto vai ao gh falso ($GH_REAL)
GH_PRESO_NO_MERGE = ('#!/usr/bin/env bash\ncase "$*" in "pr merge"*) echo $PPID > "$ESTADO/merge_preso_ppid.tmp"; mv "$ESTADO/merge_preso_ppid.tmp" "$ESTADO/merge_preso_ppid"; '
                     'while [ ! -f "$ESTADO/solta" ]; do sleep 0.05; done ;; esac\nexec "$GH_REAL" "$@"\n')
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


def proc_proprio():
    """O /proc é deste espaço de pids (o pid de /proc/self/stat é o deste processo); no sandbox do Bash, não."""
    return int(Path("/proc/self/stat").read_text(encoding="ascii").split(" ", 1)[0]) == os.getpid()


def inicio_do_pid(pid):
    """O início do pid como o script o grava: o campo 22 do /proc/<pid>/stat; com o /proc de outro espaço de pids, `vivo`."""
    if not proc_proprio():
        return "vivo"
    return Path(f"/proc/{pid}/stat").read_text(encoding="ascii").rpartition(")")[2].split()[19]


class TravaPorPr(unittest.TestCase):
    tearDown = base.Fechar.tearDown
    setUp = base.Fechar.setUp
    git = base.Fechar.git
    fechar = base.Fechar.fechar
    chamadas = base.Fechar.chamadas

    def trava(self):
        url = self.git("remote", "get-url", "origin").rstrip("/")
        url = url[:-4] if url.endswith(".git") else url
        chave = hashlib.sha256(f"{url} melhoria/x".encode()).hexdigest()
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
        self.assertTrue(self.trava().exists(), "a trava sumiu depois do merge")
        self.assertTrue(self.trava().read_text().startswith("mesclado "), self.trava().read_text())
        self.registro.write_text("")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_parou_sem_passo(r, "já foi mesclado por uma sessão")
        self.assertIn("--limpar", r.stderr)

    def test_parada_solta_a_propria_trava(self):
        r = self.fechar("p1", "--ref", "melhoria/x", CHECK_RC="1")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertFalse(self.trava().exists())

    def morto_com_o_filho_preso(self, sinal, segura_na):
        """FECHAR-TRAVA-ORFA-NO-FATAL: roda com o `pr` de número `segura_na` preso, manda `sinal` só ao pid do script (não ao grupo, que
        mataria o filho junto) e devolve o código de saída; antes da correção, o sinal esperava o filho e o processo não saía."""
        original = (self.tmp / "check").read_text()
        (self.tmp / "check").write_text(CHECK_SEGURA_NA)
        env = dict(self.env, SEGURA_NA=str(segura_na))
        with open(self.tmp / "saida", "w") as saida:
            p = subprocess.Popen(["bash", str(SCRIPT), "p1", "--ref", "melhoria/x", "--sem-limpar"], cwd=self.proj, env=env,
                                 stdout=saida, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            limite = time.monotonic() + 60
            while not (self.estado / "segurando").exists():
                self.assertIsNone(p.poll(), (self.tmp / "saida").read_text())
                self.assertLess(time.monotonic(), limite, "o forge-check preso não chegou")
                time.sleep(0.05)
            self.assertTrue(self.trava().read_text().startswith(f"rodando {p.pid} "), self.trava().read_text())
            os.kill(p.pid, sinal)
            try:
                rc = p.wait(timeout=20)
            except subprocess.TimeoutExpired:
                self.fail(f"{sinal.name} ao pid não saiu com o forge-check preso em primeiro plano; trava: {self.trava().exists()}")
        finally:
            (self.estado / "solta").write_text("")
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
        (self.tmp / "check").write_text(original)
        return rc

    def test_term_e_int_ao_pid_com_o_passo_1_em_curso_soltam_a_trava(self):
        for sinal, codigo in ((signal.SIGTERM, 143), (signal.SIGINT, 130)):
            with self.subTest(sinal=sinal.name):
                self.tearDown()
                self.setUp()
                self.assertEqual(self.morto_com_o_filho_preso(sinal, 1), codigo, (self.tmp / "saida").read_text())
                self.assertFalse(self.trava().exists(), "a trava ficou órfã depois do sinal")
                self.assertFalse(any(c.startswith("gh pr merge") for c in self.chamadas()))
                r = self.fechar("p1", "--ref", "melhoria/x", CHECK_RC="1")  # a rodada seguinte passa da trava e para no passo 1
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertIn("parou no passo 1: forge-check pr acusou", r.stderr)

    def test_term_ao_pid_com_o_recomeco_do_2b_em_curso_solta_a_trava(self):
        andou.Teste.base_anda(self, {"outro.md": "x\n"})
        self.assertEqual(self.morto_com_o_filho_preso(signal.SIGTERM, 2), 143, (self.tmp / "saida").read_text())
        self.assertIn("recomeço a cadeia no head novo", (self.tmp / "saida").read_text())
        self.assertFalse(self.trava().exists(), "a trava ficou órfã depois do sinal")
        self.assertFalse(any(c.startswith("gh pr merge") for c in self.chamadas()))

    def test_term_ao_pid_com_o_filho_do_2b_num_comando_em_primeiro_plano_espera_o_filho(self):
        """A1 do review e da segurança (S1): com o filho do 2b preso no `gh pr merge`, o TERM ao pid do pai não solta a trava enquanto o
        filho vive; ela só sai depois que ele acaba."""
        andou.Teste.base_anda(self, {"outro.md": "x\n"})
        embrulho = self.tmp / "gh_embrulho"
        embrulho.write_text(GH_PRESO_NO_MERGE)
        embrulho.chmod(0o755)
        env = dict(self.env, FORGE_GH=str(embrulho), GH_REAL=str(self.tmp / "gh"))
        marca = self.estado / "merge_preso_ppid"
        with open(self.tmp / "saida", "w") as saida:
            p = subprocess.Popen(["bash", str(SCRIPT), "p1", "--ref", "melhoria/x", "--sem-limpar"], cwd=self.proj, env=env,
                                 stdout=saida, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            limite = time.monotonic() + 120
            while not marca.exists():
                self.assertIsNone(p.poll(), (self.tmp / "saida").read_text()[-3000:])
                self.assertLess(time.monotonic(), limite, "o filho do 2b não chegou ao gh pr merge")
                time.sleep(0.05)
            filho = int(marca.read_text())
            self.assertNotEqual(filho, p.pid)  # quem chama o merge é o filho --trazida, não o pai
            os.kill(p.pid, signal.SIGTERM)
            time.sleep(2)
            self.assertIsNone(p.poll(), "o pai saiu com o filho preso no gh pr merge")
            os.kill(filho, 0)  # o filho segue vivo (ProcessLookupError se não)
            self.assertTrue(self.trava().exists(), "a trava saiu com o filho vivo no gh pr merge")
            (self.estado / "solta").write_text("")
            self.assertEqual(p.wait(timeout=60), 143, (self.tmp / "saida").read_text()[-3000:])
        finally:
            (self.estado / "solta").write_text("")
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
        self.assertFalse(self.trava().exists(), "a trava ficou órfã depois que o filho saiu")

    def test_filho_do_passo_1_morto_por_erro_fatal_solta_a_trava(self):
        (self.tmp / "check").write_text(CHECK_SEGURA_NA)
        (self.estado / "morre").write_text("")
        r = self.fechar("p1", "--ref", "melhoria/x", SEGURA_NA="1")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo 1: forge-check pr acusou", r.stderr)
        self.assertFalse(self.trava().exists(), "a trava ficou órfã depois do erro fatal")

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

    def test_trava_de_estado_desconhecido_para_e_fica(self):
        """I2312-0195 (A3): pid e hora na forma, mas o estado não é `rodando` nem `mesclado`: para e não apaga a trava."""
        linha = f"suspenso 1 x {self.ns()} {int(time.time())} melhoria/x"
        self.gravar_trava(linha)
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), f"a trava está ilegível ({linha})")
        self.assertEqual(self.trava().read_text(), linha + "\n")

    def test_trava_com_digito_de_outra_escrita_para_em_qualquer_locale(self):
        """E1.646: o pid e a hora da trava são conferidos com os dígitos 0 a 9, sem o `[0-9]` do locale (en_US.UTF-8 casa o U+0663)."""
        exigir_locale(self, "en_US.UTF-8")
        for loc in ("en_US.UTF-8", "C"):
            with self.subTest(locale=loc):
                self.registro.write_text("")  # cada locale lê só as chamadas dele
                self.gravar_trava(f"rodando \u0663 x {self.ns()} \u0663 melhoria/x")
                self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x", LANG=loc, LC_ALL=loc), "a trava está ilegível")

    def test_recomeco_do_2b_herda_a_trava_do_pai(self):
        # o pai é este processo: o bash do script tem o PPID dele, como o recomeço do trazer_a_base
        self.gravar_trava(f"rodando {os.getpid()} {inicio_do_pid(os.getpid())} {self.ns()} {int(time.time())} melhoria/x")
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x", "--trazida"), "outra sessão (pid ")
        r = self.fechar("p1", "--ref", "melhoria/x", "--trazida", FORGE_FECHAR_LOTE_PAI=str(os.getpid()))
        self.assert_fechou(r)

    def test_pid_vivo_pelo_campo_22_para_com_qualquer_tz_e_locale(self):
        # A1 da segurança: o início lido do /proc não muda com TZ nem locale (o `ps -o lstart` mudava e soltava a trava viva).
        # Com o /proc deste espaço de pids: o pid deste processo e o campo 22 dele. No sandbox do Bash (o /proc é de outro espaço): o pid 1,
        # vivo aqui e com /proc/1/stat de outro processo lá; o script não o lê (seria um início alheio) e grava `vivo` pelo kill -0.
        pid = os.getpid() if proc_proprio() else 1
        ini = inicio_do_pid(pid)
        self.assertRegex(ini, r"^[0-9]+$" if proc_proprio() else r"^vivo$")
        for tz, lc in (("UTC0", "C"), ("Asia/Tokyo", "C.UTF-8"), ("America/Sao_Paulo", "pt_BR.UTF-8")):
            with self.subTest(tz=tz):
                self.registro.write_text("")
                self.gravar_trava(f"rodando {pid} {ini} {self.ns()} {int(time.time())} melhoria/x")
                self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x", TZ=tz, LC_ALL=lc), "outra sessão (pid ")

    def test_trava_e_trava_minha_do_ambiente_nao_apagam_arquivo(self):
        # A2 da segurança: as duas nascem vazias antes do trap; o fim() do --dry-run (que sai antes da trava) não apaga o apontado
        alheio = self.tmp / "alheio"
        alheio.write_text("rodando 1\n")
        r = self.fechar("p1", "--ref", "melhoria/x", "--dry-run", trava=str(alheio), trava_minha="rodando 1")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(alheio.exists(), "o fim() apagou o arquivo apontado pelo ambiente")

    def mv_falso(self, modo):
        (self.tmp / "bin" / "mv").write_text(MV_FALSO)
        (self.tmp / "bin" / "mv").chmod(0o755)
        (self.estado / "mv_modo").write_text(modo)
        self.env["REAL_MV"] = shutil.which("mv", path=os.defpath)

    def test_trava_tomada_por_outra_sessao_na_liberacao_volta_ao_lugar(self):
        self.mv_falso("troca")
        self.gravar_trava(f"rodando 1 x pid:[1] {int(time.time()) - 21601} melhoria/x")
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), "outra sessão acabou de tomar a trava")
        self.assertTrue(self.trava().exists(), "a trava da outra sessão não voltou ao lugar")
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


class LocaleExigido(unittest.TestCase):
    """I2312-0576: o locale ausente reprova no CI e avisa fora dele, sem pular o teste."""
    AUSENTE = "xx_YY.UTF-8"

    def test_ausente_no_ci_reprova(self):
        with mock.patch.dict(os.environ, {"CI": "true"}), self.assertRaisesRegex(self.failureException, self.AUSENTE + ".*O que fazer"):
            exigir_locale(self, self.AUSENTE)

    def test_ausente_fora_do_ci_avisa_e_segue(self):
        """Também o locale que existe e não casa o dígito (o C) e o que o LOCPATH esconde, que o script sob teste herda."""
        with tempfile.TemporaryDirectory() as vazia:
            for nome, extra in ((self.AUSENTE, {}), ("C", {}), ("en_US.UTF-8", {"LOCPATH": vazia})):
                with self.subTest(locale=nome), mock.patch.dict(os.environ, {"CI": "", **extra}), \
                        self.assertWarnsRegex(UserWarning, f"locale {nome} .*O que fazer"):
                    exigir_locale(self, nome)

    def test_presente_na_maquina_nao_e_dado_como_ausente(self):
        """O veredito segue o `=~` do bash desta máquina: com `==` na conferência, o locale presente saía como ausente."""
        casa = subprocess.run(["bash", "-c", "[[ $1 =~ [0-9] ]]", "bash", "\u0663"], env={**os.environ, "LC_ALL": "en_US.UTF-8"},
                              stderr=subprocess.DEVNULL).returncode == 0
        with mock.patch.dict(os.environ, {"CI": "true"}):
            try:
                exigir_locale(self, "en_US.UTF-8")
                aceito = True
            except self.failureException:
                aceito = False
        self.assertEqual(aceito, casa)


if __name__ == "__main__":
    unittest.main()
