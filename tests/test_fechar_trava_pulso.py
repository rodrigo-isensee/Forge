"""FECHAR-TRAVA-POR-PR, pulso (v049 D3, E1.481): testes vermelhos antes do código da correção D3 do desenho
docs/arquitetura/v049-fechar-merge-rotulo.md e dos ataques A3.1, A3.2 e A3.3 (mtime no futuro) do parecer de segurança.

Obrigações (o que precisa quebrar para o teste falhar):
- D3: a linha da trava ganha o 7.º campo `pulso` (literal, depois da ref); de outro espaço de pids, trava com `pulso` e mtime de mais de 900 s é
  morta, e com mtime recente vale enquanto o processo vive (mesmo acima do teto de 6 h); sem o campo segue o teto de 6 h; o `dormir` e o
  `passo` renovam o mtime só da própria trava.
- A3.1: o recomeço do 2b (o filho, que entra sem trava própria) mantém o pulso da trava do pai.
- A3.2: quem perdeu a trava (o conteúdo não é mais o seu) para com "perdi a trava de <ref>" antes de cada passo que muda o PR ou a
  branch: push do 2b, `gh pr create`, `gh pr ready` e `gh pr merge`.
- A3.3: mtime no futuro além de 60 s vale trava ilegível (para com o `rm` sugerido); até 60 s é relógio torto e a trava segue valendo.

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele. Os ganchos
(`gancho_gh`, `gancho_check` em $ESTADO) rodam num `gh` e num `forge-check` que embrulham os falsos e mexem na trava no meio da rodada.
"""
import os
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
import test_fechar_trava_pr as trava_pr  # noqa: E402  (idem: só as ajudas, não a classe)

AJUDAS = r'''
trava_do_teste() {
  local f
  for f in "$HOME"/.forge-contrib/run/fechar-trava/*; do
    case "${f##*/}" in *.*) ;; *) [ -f "$f" ] && { printf '%s' "$f"; return 0; } ;; esac
  done
  return 1
}
# velho <segundos>: o mtime da trava volta no tempo (o pulso parou); troca: outra sessão toma a trava (conteúdo e mtime novos)
velho() { local f; f="$(trava_do_teste)" && touch -d "@$(( $(date +%s) - $1 ))" "$f"; }
troca() { local f; f="$(trava_do_teste)" && printf 'rodando 1 x pid:[1] %s melhoria/x pulso\n' "$(date +%s)" > "$f"; }
uma_vez() { [ ! -f "$ESTADO/vez_$1" ] && : > "$ESTADO/vez_$1"; }
'''
GH_COM_GANCHO = '#!/usr/bin/env bash\n' + AJUDAS + '[ ! -f "$ESTADO/gancho_gh" ] || source "$ESTADO/gancho_gh"\nexec "$GH_BASE" "$@"\n'
CHECK_COM_GANCHO = ('#!/usr/bin/env bash\n' + AJUDAS + '"$CHECK_BASE" "$@"; rc=$?\n'
                    '[ ! -f "$ESTADO/gancho_check" ] || source "$ESTADO/gancho_check"\nexit "$rc"\n')
TROCA_NO_CHECK_PR = '[ "$1" = pr ] && uma_vez troca && troca\n'  # depois do 1.º forge-check pr (passo 1): antes do 2b, do create, do ready e do merge
TROCA_NOS_CHECK_RUNS = '[ "$1" = api ] && [[ "$2" == *check-runs* ]] && uma_vez troca && troca\n'  # na 1.ª leitura dos check-runs do passo 6


class TravaPulso(unittest.TestCase):
    tearDown = base.Fechar.tearDown
    git = base.Fechar.git
    fechar = base.Fechar.fechar
    chamadas = base.Fechar.chamadas
    trava = trava_pr.TravaPorPr.trava
    gravar_trava = trava_pr.TravaPorPr.gravar_trava
    ns = trava_pr.TravaPorPr.ns
    assert_parou_sem_passo = trava_pr.TravaPorPr.assert_parou_sem_passo
    assert_fechou = trava_pr.TravaPorPr.assert_fechou

    def setUp(self):
        base.Fechar.setUp(self)
        for nome, texto in (("gh-gancho", GH_COM_GANCHO), ("check-gancho", CHECK_COM_GANCHO)):
            (self.tmp / nome).write_text(texto, encoding="utf-8")
            (self.tmp / nome).chmod(0o755)
        self.env.update(FORGE_GH=str(self.tmp / "gh-gancho"), GH_BASE=str(self.tmp / "gh"),
                        FORGE_CHECK=str(self.tmp / "check-gancho"), CHECK_BASE=str(self.tmp / "check"))

    def gancho(self, gh="", check=""):
        for nome, texto in (("gancho_gh", gh), ("gancho_check", check)):
            if texto:
                (self.estado / nome).write_text(texto, encoding="utf-8")

    def com_mtime(self, linha, segundos_atras):
        """Grava a trava e põe o mtime dela `segundos_atras` no passado (negativo: no futuro)."""
        t = self.gravar_trava(linha)
        m = time.time() - segundos_atras
        os.utime(t, (m, m))
        return t

    def pulso(self, ep_atras, mtime_atras):
        return self.com_mtime(f"rodando 1 x pid:[1] {int(time.time()) - ep_atras} melhoria/x pulso", mtime_atras)

    def base_anda(self):
        """Um commit novo na develop (e no origin), sem conflito com a branch: o 2b traz a base e recomeça a cadeia."""
        self.git("switch", "-q", "develop")
        (self.proj / "outro.md").write_text("x\n")
        self.git("add", "--", "outro.md")
        self.git("commit", "-q", "-m", "feat: base anda")
        self.git("push", "-q", "origin", "develop")

    def head_remoto(self, ref="melhoria/x"):
        return self.git("ls-remote", "origin", f"refs/heads/{ref}").split()[0]

    def chamou(self, prefixo):
        return [c for c in self.chamadas() if c.startswith(prefixo)]

    # ---- D3: o pulso decide a trava de outro espaço de pids ----
    def test_outro_espaco_com_pulso_velho_e_trava_morta(self):
        # a sessão dona morreu sem soltar: o pulso parou há 1000 s (> 900), embora a trava só tenha 1000 s (< 6 h); cai hoje: para com 4
        self.pulso(ep_atras=1000, mtime_atras=1000)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_fechou(r)
        self.assertIn("liberei a trava morta de melhoria/x", r.stdout)

    def test_outro_espaco_com_pulso_recente_para_com_4_mesmo_acima_do_teto_de_6_h(self):
        # o dono vive (pulso de 60 s) há mais de 6 h: com o campo, vale enquanto o processo vive; cai hoje: o teto de 6 h a libera
        self.pulso(ep_atras=21601 + 600, mtime_atras=60)
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), "de outro espaço de pids")
        self.assertTrue(self.trava().read_text().startswith("rodando 1 x pid:[1] "))  # a trava do dono segue lá

    def test_sem_pulso_com_mtime_velho_segue_o_teto_de_6_h(self):
        # controle (versão velha da linha, sem o campo): o mtime não conta; 1000 s < 6 h, a trava prende
        self.com_mtime(f"rodando 1 x pid:[1] {int(time.time()) - 1000} melhoria/x", 1000)
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), "de outro espaço de pids, há ")
        self.com_mtime(f"rodando 1 x pid:[1] {int(time.time()) - 21601} melhoria/x", 1000)
        self.assert_fechou(self.fechar("p1", "--ref", "melhoria/x"))

    def test_trava_viva_do_mesmo_espaco_barra_mesmo_com_pulso_velho(self):
        # controle: no mesmo espaço de pids a prova de vida é o pid, não o pulso; o dono (este processo) vive
        pid = os.getpid() if trava_pr.proc_proprio() else 1
        self.com_mtime(f"rodando {pid} {trava_pr.inicio_do_pid(pid)} {self.ns()} {int(time.time()) - 1000} melhoria/x pulso", 1000)
        self.assert_parou_sem_passo(self.fechar("p1", "--ref", "melhoria/x"), "outra sessão (pid ")

    # ---- A3.3: mtime no futuro ----
    def test_pulso_no_futuro_para_como_ilegivel(self):
        # mtime 1 h à frente (relógio ou touch -d): idade negativa além de 60 s; sem a regra a trava seria eterna; cai hoje: "outra sessão ..."
        t = self.pulso(ep_atras=60, mtime_atras=-3600)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_parou_sem_passo(r, "a trava está ilegível")
        self.assertIn(f"rm {t}", r.stderr)

    def test_pulso_no_futuro_dentro_de_60_s_e_relogio_torto_e_a_trava_vale(self):
        # fronteira (controle): 30 s à frente não é ilegível; o dono vivo segue barrando
        self.pulso(ep_atras=60, mtime_atras=-30)
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assert_parou_sem_passo(r, "de outro espaço de pids")
        self.assertNotIn("ilegível", r.stderr)

    # ---- renovação do pulso: dormir e passo, só da própria trava ----
    def test_passo_renova_o_pulso_da_propria_trava(self):
        # depois do forge-check do passo 1 o pulso "para" (mtime 800 s atrás); o merge lê o mtime: os passos entre eles o renovaram
        self.gancho(gh='[ "$1 $2" = "pr merge" ] && stat -c %Y "$(trava_do_teste)" > "$ESTADO/mtime_no_merge"\n',
                    check='[ "$1" = pr ] && uma_vez velho && velho 800\n')
        antes = time.time()
        self.assert_fechou(self.fechar("p1", "--ref", "melhoria/x"))
        self.assertGreater(int((self.estado / "mtime_no_merge").read_text()), antes - 5, "nenhum passo renovou o pulso (mtime de 800 s atrás)")

    def test_dormir_renova_o_pulso_da_propria_trava(self):
        # a 1.ª leitura dos check-runs traz a catraca pendente (o script dorme) e o pulso "para" nela; a 2.ª lê o mtime, e entre as duas só há o dormir
        (self.estado / "check_runs_pendentes").write_text("1")
        self.gancho(gh='if [ "$1" = api ] && [[ "$2" == *check-runs* ]]; then\n'
                       '  if uma_vez leitura1; then velho 800; elif uma_vez leitura2; then stat -c %Y "$(trava_do_teste)" > "$ESTADO/mtime_apos_dormir"; fi\nfi\n')
        antes = time.time()
        self.assert_fechou(self.fechar("p1", "--ref", "melhoria/x"))
        self.assertGreater(int((self.estado / "mtime_apos_dormir").read_text()), antes - 5, "o dormir não renovou o pulso (mtime de 800 s atrás)")

    def test_dormir_nao_renova_a_trava_de_outra_sessao(self):
        # controle do "só a própria": outra sessão toma a trava (mtime de 800 s atrás) e o dormir não a toca; a rodada pode seguir ou parar com "perdi"
        (self.estado / "check_runs_pendentes").write_text("1")
        self.gancho(gh='if [ "$1" = api ] && [[ "$2" == *check-runs* ]]; then\n'
                       '  if uma_vez leitura1; then troca; velho 800; elif uma_vez leitura2; then stat -c %Y "$(trava_do_teste)" > "$ESTADO/mtime_apos_dormir"; fi\nfi\n')
        r = self.fechar("p1", "--ref", "melhoria/x")
        lido = self.estado / "mtime_apos_dormir"
        if lido.exists():
            self.assertLess(int(lido.read_text()), time.time() - 700, "o dormir renovou a trava de outra sessão")
        else:
            self.assertIn("perdi a trava de melhoria/x", r.stderr)

    # ---- A3.1: o recomeço do 2b mantém o pulso do pai ----
    def test_recomeco_do_2b_mantem_o_pulso_do_pai(self):
        # o filho (2.º forge-check pr) vê o pulso do pai 800 s atrás e a espera dos checks dele (1 leitura pendente) corre sem trava própria;
        # o merge do filho lê o mtime: sem a renovação pelo filho, o pai (parado em primeiro plano) deixaria a trava vencer em 900 s
        self.base_anda()
        (self.estado / "check_runs_pendentes").write_text("1")
        self.gancho(gh='[ "$1 $2" = "pr merge" ] && stat -c %Y "$(trava_do_teste)" > "$ESTADO/mtime_no_merge"\n',
                    check='[ "$1" = pr ] && [ "$(grep -c "^forge-check pr" "$REGISTRO")" = 2 ] && velho 800\n')
        antes = time.time()
        r = self.fechar("p1", "--ref", "melhoria/x", "--sem-limpar")
        self.assertEqual(r.returncode, 3, r.stderr + r.stdout)
        self.assertEqual(len(self.chamou("forge-check pr")), 2, "a cadeia não recomeçou (o 2b não trouxe a base)")
        self.assertGreater(int((self.estado / "mtime_no_merge").read_text()), antes - 5, "o filho do 2b não renovou o pulso do pai")

    # ---- A3.2: quem perdeu a trava para antes de cada passo que muda o PR ou a branch ----
    def assert_perdi(self, r, ref="melhoria/x"):
        self.assertNotEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn(f"perdi a trava de {ref}", r.stderr)
        self.assertTrue(self.trava().read_text().startswith("rodando 1 x pid:[1] "), "a trava da outra sessão foi apagada ou sobrescrita")

    def test_trava_tomada_por_outra_sessao_para_antes_do_push_do_2b(self):
        self.base_anda()
        antigo = self.head_remoto()
        self.gancho(check=TROCA_NO_CHECK_PR)
        self.assert_perdi(self.fechar("p1", "--ref", "melhoria/x"))
        self.assertEqual(self.head_remoto(), antigo, "o push do 2b saiu sem a trava")
        self.assertEqual(self.chamou("gh pr create") + self.chamou("gh pr merge"), [])

    def test_trava_tomada_por_outra_sessao_para_antes_do_pr_create(self):
        self.gancho(check=TROCA_NO_CHECK_PR)
        self.assert_perdi(self.fechar("p1", "--ref", "melhoria/x"))
        self.assertEqual(self.chamou("gh pr create") + self.chamou("gh pr merge"), [])

    def test_trava_tomada_por_outra_sessao_para_antes_do_pr_ready(self):
        (self.estado / "aberto").write_text("9 develop\n")
        (self.estado / "pre").write_text("develop true\n")  # rascunho: o passo 6 roda o `pr ready`
        self.gancho(gh=TROCA_NOS_CHECK_RUNS)
        self.assert_perdi(self.fechar("p1", "--ref", "melhoria/x"))
        self.assertEqual(self.chamou("gh pr ready") + self.chamou("gh pr merge"), [])

    def test_trava_tomada_por_outra_sessao_para_antes_do_merge(self):
        (self.estado / "aberto").write_text("9 develop\n")  # PR pronto: do passo 6 só falta o merge
        self.gancho(gh=TROCA_NOS_CHECK_RUNS)
        self.assert_perdi(self.fechar("p1", "--ref", "melhoria/x"))
        self.assertEqual(self.chamou("gh pr merge"), [])


if __name__ == "__main__":
    unittest.main()
