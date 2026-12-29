"""PN5-ESPERAR-ESTADO (P-N5): a skill `esperar-estado` espera o PR pelo estado e sai em MERGED ou CLOSED.

O laço do PR é o bloco de código da própria skill, rodado no bash com `gh` e `sleep` falsos no PATH (sem rede, sem
custo). Os blocos passam pelos hooks `parecer` e `conformidade` com o papel `tech-lead`, no clone do Forge e em projeto."""
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hooks  # noqa: E402
from gh_falso import pasta_com_gh  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from test_hooks import Fixture  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SKILL = RAIZ / "skills" / "esperar-estado" / "SKILL.md"
ESPERA_YML = RAIZ / ".github" / "workflows" / "espera.yml"
DETALHE = RAIZ / "skills" / "esperar-estado" / "envio-longo.md"  # o laço sem teto (regra 6) mudou para cá (v0478 E96.1)
TECH_LEAD = RAIZ / "agents" / "tech-lead.md"
# Aos 180 s a ferramenta Bash passa a chamada para segundo plano (ESPERAR-ESTADO-180S): cada laço cabe em 170 s.
TETO_S, VOLTAS = 170, 5
BLOCOS = re.findall(r"```bash\n(.*?)```", SKILL.read_text(encoding="utf-8"), re.S)
BLOCOS_DO_DETALHE = re.findall(r"```bash\n(.*?)```", DETALHE.read_text(encoding="utf-8"), re.S)

# `gh` falso: `pr view` devolve a linha N de `estados` na N-ésima leitura (a última se repete) e anota a leitura;
# `pr checks` sai com o código gravado em `checks` e põe no stderr o texto de `saida`, se houver (com o arquivo `sequencia`,
# a N-ésima leitura sai com o `código|texto` da linha N); com o arquivo `falha`,
# `pr view` sai com 1.
GH = """d=$(dirname "$0")
if [ "$2" = view ]; then
  [ -f "$d/falha" ] && { echo 'gh falso: falhou' >&2; exit 1; }
  echo v >> "$d/vistas"; n=$(wc -l < "$d/vistas")
  e=$(sed -n "${n}p" "$d/estados"); [ -n "$e" ] || e=$(tail -n 1 "$d/estados"); echo "$e"; exit 0
fi
if [ -f "$d/sequencia" ]; then
  echo c >> "$d/lidas"; n=$(wc -l < "$d/lidas"); l=$(sed -n "${n}p" "$d/sequencia"); [ -n "$l" ] || l=$(tail -n 1 "$d/sequencia")
  echo "${l#*|}" >&2; exit "${l%%|*}"
fi
[ -f "$d/saida" ] && cat "$d/saida" >&2
exit "$(cat "$d/checks")"
"""
# Fora do terminal, o `gh pr checks` separa as colunas por tabulação: nome, resultado, tempo, endereço.
LINHA_DO_CODIGO = {0: "suíte\tpass\t1m\thttps://x", 1: "suíte\tfail\t1m\thttps://x", 8: "suíte\tpending\t0\thttps://x"}


def laco():
    blocos = [b for b in BLOCOS if "gh pr view" in b and "seq 1" in b]
    assert len(blocos) == 1, "a skill tem um laço do PR com teto só"
    return blocos[0]


def laco_longo():
    """ESPERA-CI-LONGA: o laço do PR sem teto, para o segundo plano da sessão principal."""
    blocos = [b for b in BLOCOS + BLOCOS_DO_DETALHE if "gh pr view" in b and "seq 1" not in b]
    assert len(blocos) == 1, "a skill tem um laço do PR sem teto só"
    return blocos[0]


def laco_do_log():
    blocos = [b for b in BLOCOS if "'^rc='" in b]
    assert len(blocos) == 1, "a skill tem um laço do log só"
    return blocos[0]


def lancamento():
    linhas = re.findall(r"(?m)^`(<envio> > .*)`$", SKILL.read_text(encoding="utf-8"))
    assert len(linhas) == 1, "a skill tem uma linha de lançamento só"
    return linhas[0]


def com_log(texto, caminho):
    """Troca o marcador `<log>` da skill pelo caminho literal do log, como o agente faz."""
    return texto.replace("<log>", str(caminho))


class LacoDoPr(unittest.TestCase):
    def rodar(self, estados, checks=8, falha=False, saida=None, bloco=None, sequencia=None):
        pasta = pasta_com_gh(GH)
        if sequencia is not None:
            (pasta / "sequencia").write_text("\n".join(sequencia) + "\n", encoding="utf-8")
        (pasta / "estados").write_text("\n".join(estados) + "\n", encoding="utf-8")
        (pasta / "checks").write_text(f"{checks}\n", encoding="utf-8")
        saida = LINHA_DO_CODIGO[checks] if saida is None else saida
        (pasta / "saida").write_text(saida + "\n", encoding="utf-8")
        if falha:
            (pasta / "falha").write_text("", encoding="utf-8")
        sleep = pasta / "sleep"
        sleep.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        sleep.chmod(0o755)
        # sem herdar o ambiente (AR-4): o PATH (falsos antes do bash e do awk), uma HOME vazia e o idioma
        env = {"PATH": f"{pasta}{os.pathsep}{os.environ.get('PATH', os.defpath)}", "HOME": str(pasta), "LC_ALL": "C.UTF-8"}
        r = subprocess.run(["bash", "--norc", "--noprofile", "-c", bloco or laco()], env=env, capture_output=True, text=True,
                           timeout=60)
        vistas = pasta / "vistas"
        return r, len(vistas.read_text(encoding="utf-8").splitlines()) if vistas.exists() else 0

    def test_pr_mesclado_com_checks_pendentes_sai_na_segunda_volta(self):  # o caso P-N5
        r, vistas = self.rodar(["OPEN", "MERGED"], checks=8)
        self.assertEqual((r.stdout, r.returncode, vistas), ("fim=MERGED\n", 0, 2))

    def test_pr_fechado_sai(self):
        r, vistas = self.rodar(["CLOSED"])
        self.assertEqual((r.stdout, r.returncode, vistas), ("fim=CLOSED\n", 0, 1))

    def test_checks_sem_pendencia_saem_com_o_codigo(self):
        for codigo in (0, 1):
            with self.subTest(codigo=codigo):
                r, vistas = self.rodar(["OPEN"], checks=codigo)
                self.assertEqual((r.stdout, r.returncode, vistas), (f"fim=checks:{codigo}\n", 0, 1))

    def test_pendente_o_tempo_todo_sai_no_teto_depois_de_5_leituras(self):
        r, vistas = self.rodar(["OPEN"], checks=8)
        self.assertEqual(r.stdout, "fim=teto\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(vistas, VOLTAS)

    def test_gh_que_falha_sai_com_erro(self):
        r, vistas = self.rodar(["OPEN"], falha=True)
        self.assertEqual((r.stdout, r.returncode, vistas), ("fim=erro\n", 0, 0))
        self.assertEqual(r.stderr, "", "o erro do gh pr view não vaza para a saída do laço (2>/dev/null)")
        r, vistas = self.rodar(["OPEN"], falha=True, bloco=laco_longo())
        self.assertEqual((r.stdout, r.stderr, r.returncode, vistas), ("fim=erro\n", "", 0, 0))

    def test_pr_recem_aberto_sem_checks_espera_e_sem_rodada_sai_com_sem_ci(self):
        """v0478 E96.1: `no checks reported` (código 1) é pendente; ESPERA-404-NA-ABERTURA (v049 E1.171): 4 voltas seguidas
        sem rodada saem com `fim=sem-ci`, sem esperar até o teto; outro texto de erro com código 1 segue sendo falha."""
        sem_checks = "no checks reported on the 'melhoria/x' branch"
        for bloco in (None, laco_longo()):
            with self.subTest(longo=bloco is not None):
                r, vistas = self.rodar(["OPEN"], checks=1, saida=sem_checks, bloco=bloco)
                self.assertEqual((r.stdout, r.returncode, vistas), ("fim=sem-ci\n", 0, 4))
                r, vistas = self.rodar(["OPEN"] * 2 + ["MERGED"], checks=1, saida=sem_checks, bloco=bloco)
                self.assertEqual((r.stdout, r.returncode, vistas), ("fim=MERGED\n", 0, 3))
                r, vistas = self.rodar(["OPEN"], checks=1, saida="error connecting to api.github.com", bloco=bloco)
                self.assertEqual((r.stdout, r.returncode, vistas), ("fim=checks:1\n", 0, 1))

    def test_pendente_no_meio_zera_a_contagem_de_voltas_sem_rodada(self):
        """ESPERA-404-NA-ABERTURA (v049 E1.171, qa A1): só 4 voltas SEGUIDAS sem rodada são `fim=sem-ci`; uma volta com
        checks pendentes de verdade no meio recomeça a conta (sem-checks, pendente, sem-checks não soma 4)."""
        s, p = "1|no checks reported on the 'melhoria/x' branch", "8|suíte\tpending"
        r, vistas = self.rodar(["OPEN"], sequencia=[s, s, s, p, s])
        self.assertEqual((r.stdout, vistas), ("fim=teto\n", VOLTAS))
        r, vistas = self.rodar(["OPEN"] * 7 + ["MERGED"], sequencia=[s, s, s, p, s, s, s], bloco=laco_longo())
        self.assertEqual((r.stdout, r.returncode, vistas), ("fim=MERGED\n", 0, 8))

    def test_checks_pendentes_de_verdade_nao_viram_sem_ci(self):
        r, vistas = self.rodar(["OPEN"], checks=8, saida="bateria (python 3.14)\tpending")
        self.assertEqual((r.stdout, vistas), ("fim=teto\n", VOLTAS))

    def test_laco_longo_espera_alem_de_5_leituras_e_sai_no_estado(self):  # CI de ~20 min: sem o teto de 170 s
        r, vistas = self.rodar(["OPEN"] * 12 + ["MERGED"], checks=8, bloco=laco_longo())
        self.assertEqual((r.stdout, r.returncode, vistas), ("fim=MERGED\n", 0, 13))

    # ESPERAR-ESTADO-ESPERA (v052 E900.16): decidem as linhas, não o código do `gh pr checks` (1 com uma falha e 18 pendentes;
    # 8 com só o parecer ou o rótulo por vir). `codigo` é o que o gh devolve em cada caso.
    # Os dois `falta` são os agregadores do CI, pendentes na fila e na execução (v052 E900.298).
    ESPERAM = ("bateria", "bateria (pareceres)", "bateria (espera parecer)", "catraca (espera rótulo)",
               "bateria (suíte verde, falta parecer)", "catraca (conferência verde, falta rótulo)")

    def conferir(self, linhas, codigo, fim):
        """`fim=None`: o laço continua (o com teto dá fim=teto; o longo só sai no MERGED da 7.ª leitura)."""
        saida = "\n".join(f"{nome}\t{resultado}\t0\thttps://x\t" for nome, resultado in linhas)
        for bloco, volta in ((None, "teto"), (laco_longo(), "MERGED")):
            with self.subTest(linhas=linhas, longo=bloco is not None):
                r, vistas = self.rodar(["OPEN"] * 6 + ["MERGED"], checks=codigo, saida=saida, bloco=bloco)
                self.assertEqual(r.stdout, f"fim={fim or volta}\n")
                self.assertEqual(vistas, 1 if fim else VOLTAS if bloco is None else 7)

    def test_check_pendente_de_verdade_segura_o_laco_mesmo_com_falha(self):
        self.conferir([("lint", "fail"), ("suíte", "pending")], 1, None)
        self.conferir([("lint", "pass"), ("suíte", "pending"), ("bateria (espera parecer)", "pending")], 8, None)
        for nome in ("bateria (python 3.14)", "catraca (conferência)", "minha bateria"):  # testes de verdade, de nome parecido
            self.conferir([("lint", "pass"), (nome, "pending")], 8, None)

    def test_so_parecer_ou_rotulo_pendente_encerra_o_laco(self):
        for nome in self.ESPERAM:
            self.conferir([("suíte", "pass"), (nome, "pending")], 8, "checks:3")
        self.conferir([("suíte", "pass")] + [(nome, "pending") for nome in self.ESPERAM], 8, "checks:3")
        self.conferir([("suíte", "fail"), ("bateria (espera parecer)", "pending")], 1, "checks:1")

    def test_os_nomes_de_espera_sao_os_do_workflow(self):
        """v052 E900.298: o status e o job de cada fluxo, lidos do espera.yml; nome novo lá sem o laço saber cai aqui."""
        nomes = re.findall(r'(?:CONTEXTO|job)="([^"]+)"', ESPERA_YML.read_text(encoding="utf-8"))
        self.assertEqual(len(nomes), 4)
        self.assertEqual(set(nomes), set(self.ESPERAM) - {"bateria", "bateria (pareceres)"})

    def test_nome_parecido_com_o_de_espera_segura_o_laco(self):
        """v052 E900.298: o nome da `bateria` é exato; o do rótulo, o parêntese inteiro (a `conformidade` recusa o laço
        que escreve `catraca`)."""
        for nome in ("bateria (passos)", "bateria (suíte verde)", "outra (espera parecer)", "catraca (espera parecer)",
                     "x bateria (suíte verde, falta parecer)", "bateria (suíte verde, falta parecer) 2",
                     "catraca (conferência verde, falta rótulo) 2", "catraca (falta rótulo)", "catraca (conferência)"):
            self.conferir([("lint", "pass"), (nome, "pending")], 8, None)

    def test_so_a_espera_na_lista_ainda_e_pendente(self):  # PR recém-aberto: os testes ainda não apareceram
        self.conferir([("catraca (espera rótulo)", "pending"), ("cobertura", "skipping")], 8, None)

    def test_tudo_terminado_encerra_com_o_resultado(self):
        self.conferir([("suíte", "pass"), ("cobertura", "skipping"), ("bateria", "pass")], 0, "checks:0")
        self.conferir([("suíte", "pass"), ("bateria (pareceres)", "fail")], 1, "checks:1")

    # v052 E900.119: o verde pede um `pass` e só resultados conhecidos; na dúvida, `checks:1`.
    def test_resultado_desconhecido_nunca_da_verde(self):
        for resultado in ("neutral", "bypass", "passou", ""):  # os do meio contêm `pass`; o vazio é coluna sem resultado
            self.conferir([("suíte", "pass"), ("lint", resultado)], 0, "checks:1")
        self.conferir([("suíte", "pass"), ("lint", "neutral"), ("bateria (espera parecer)", "pending")], 8, "checks:1")
        self.conferir([("lint", "neutral"), ("suíte", "pending")], 8, None)

    def test_so_check_pulado_nao_da_verde(self):
        self.conferir([("cobertura", "skipping"), ("lint", "skipping")], 0, "checks:1")

    def test_check_cancelado_sai_como_reprovado(self):
        self.conferir([("suíte", "pass"), ("lint", "cancel")], 1, "checks:1")

    def test_check_pulado_junto_de_pass_segue_verde(self):
        self.conferir([("suíte", "pass"), ("cobertura", "skipping")], 0, "checks:0")

    def test_aviso_sem_tabulacao_junto_de_pass_nao_vira_vermelho(self):
        """v052 E900.183: o `gh` mistura um aviso na saída (`2>&1`); linha sem tabulação não é check (guarda `NF>1`)."""
        saida = f"A new release of gh is available: 2.0.0 -> 2.1.0\n{LINHA_DO_CODIGO[0]}"
        for bloco in (None, laco_longo()):
            with self.subTest(longo=bloco is not None):
                r, vistas = self.rodar(["OPEN"], checks=0, saida=saida, bloco=bloco)
                self.assertEqual((r.stdout, r.returncode, vistas), ("fim=checks:0\n", 0, 1))

    def test_a_skill_diz_o_que_o_checks_1_cobre(self):
        linha = re.search(r"(?m)^\| `fim=checks:1` \|.*$", SKILL.read_text(encoding="utf-8")).group(0)
        self.assertRegex(linha, r"sem `pass`.*desconhecido")

    def test_a_skill_diz_o_prazo_e_o_que_fazer_com_falha_e_pendente(self):
        teto = re.search(r"(?m)^\| `fim=teto` \|.*$", SKILL.read_text(encoding="utf-8")).group(0)
        self.assertRegex(teto, r"Repita até \d+ vezes .*relate os pendentes.*já há falha")

    def test_a_skill_manda_ler_o_estado_do_pr_antes_de_procurar_a_rodada(self):
        """ESPERAR-ESTADO-ESPERA (v049 E1.4303): o PR em conflito não dispara o CI; o `fim=sem-ci` lê isso primeiro."""
        linha = re.search(r"(?m)^\| `fim=sem-ci` \|.*$", SKILL.read_text(encoding="utf-8")).group(0)
        self.assertRegex(linha, r"leia `gh pr view <n> --json mergeStateStatus`\. `DIRTY` \(conflito\): "
                                r"traga a base e envie\. Senão, `gh run list --branch <branch>`")


# `gh` falso da rodada: aceita só `run view 123 --json status,conclusion --jq ...` (outra chamada sai com 9) e anota a leitura.
# A N-ésima leitura responde pela linha N de `rodadas` (a última se repete): `ok <status> <conclusion>` escreve o que o --jq
# do laço escreveria; `falha <texto>` vai ao stderr, com código 1; `mudo` sai com 0 sem dizer nada. A `dica` vai ao stderr antes.
GH_RODADA = """d=$(dirname "$0")
[ "$1 $2 $3 $4 $5 $6" = "run view 123 --json status,conclusion --jq" ] || { echo "gh falso: $*" >&2; exit 9; }
[ "$7" = '"rodada=\\(.status)/\\(.conclusion)."' ] || { echo "gh falso: jq $7" >&2; exit 9; }
echo v >> "$d/vistas"; n=$(wc -l < "$d/vistas")
l=$(sed -n "${n}p" "$d/rodadas"); [ -n "$l" ] || l=$(tail -n 1 "$d/rodadas")
[ -f "$d/dica" ] && cat "$d/dica" >&2
case $l in
  ok*) set -- $l; echo "rodada=$2/$3." ;;
  falha*) echo "${l#falha }" >&2; exit 1 ;;
esac
exit 0
"""


class LacoDaRodada(unittest.TestCase):
    """ESPERAR-ESTADO, corte 2 (v052 E900.699): a forma pronta para esperar uma rodada do CI pelo número dela."""

    def laco(self):
        blocos = [b for b in BLOCOS_DO_DETALHE if "gh run view" in b]
        self.assertEqual(len(blocos), 1, "o detalhe da skill tem um laço da rodada só")
        return blocos[0]

    def rodar(self, *rodadas, dica=None):
        pasta = pasta_com_gh(GH_RODADA)
        (pasta / "rodadas").write_text("\n".join(rodadas) + "\n", encoding="utf-8")
        if dica:
            (pasta / "dica").write_text(dica + "\n", encoding="utf-8")
        sleep = pasta / "sleep"
        sleep.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        sleep.chmod(0o755)
        env = {"PATH": f"{pasta}{os.pathsep}{os.environ.get('PATH', os.defpath)}", "HOME": str(pasta), "LC_ALL": "C.UTF-8"}
        r = subprocess.run(["bash", "--norc", "--noprofile", "-c", self.laco()], env=env, capture_output=True, text=True, timeout=60)
        vistas = pasta / "vistas"
        return r.stdout, r.stderr, r.returncode, len(vistas.read_text(encoding="utf-8").splitlines()) if vistas.exists() else 0

    def test_rodada_verde(self):
        self.assertEqual(self.rodar("ok completed success"), ("fim=verde\n", "", 0, 1))

    def test_rodada_vermelha_e_todo_resultado_que_nao_e_success(self):
        for resultado in ("failure", "timed_out", "startup_failure", "action_required", "skipped", "neutral", "stale", ""):
            with self.subTest(resultado=resultado):
                self.assertEqual(self.rodar(f"ok completed {resultado}"), ("fim=vermelho\n", "", 0, 1))

    def test_rodada_cancelada(self):
        self.assertEqual(self.rodar("ok completed cancelled"), ("fim=cancelada\n", "", 0, 1))

    def test_rodada_inexistente(self):
        erro = "falha failed to get run: HTTP 404: Not Found (https://api.github.com/repos/x/y/actions/runs/123)"
        self.assertEqual(self.rodar(erro), ("fim=inexistente\n", "", 0, 1))

    def test_erro_de_leitura(self):
        for linha in ("falha error connecting to api.github.com", "falha HTTP 403: Resource not accessible", "mudo"):
            with self.subTest(linha=linha):
                self.assertEqual(self.rodar(linha), ("fim=erro\n", "", 0, 1))

    def test_rodada_em_andamento_sai_no_teto_com_codigo_1(self):
        for estado in ("queued", "in_progress", "waiting", "requested", "pending"):
            with self.subTest(estado=estado):
                self.assertEqual(self.rodar(f"ok {estado}"), ("fim=teto\n", "", 1, VOLTAS))

    def test_rodada_que_termina_no_meio_encerra_na_hora(self):
        self.assertEqual(self.rodar("ok queued", "ok in_progress", "ok completed success"), ("fim=verde\n", "", 0, 3))

    def test_a_dica_do_gh_nao_confunde_o_laco(self):
        dica = "To wait for the run, use `gh event listen` until it is completed/success"
        self.assertEqual(self.rodar("ok in_progress", "ok completed failure", dica=dica), ("fim=vermelho\n", "", 0, 2))
        self.assertEqual(self.rodar("mudo", dica=dica), ("fim=erro\n", "", 0, 1))

    def test_dentro_do_teto_por_chamada(self):
        bloco = self.laco()
        self.assertLessEqual(int(re.search(r"seq 1 (\d+)", bloco).group(1)) * int(re.search(r"sleep (\d+)", bloco).group(1)), TETO_S)
        for proibido in ("sh -c", "timeout", "--watch", "run_in_background"):
            self.assertNotIn(proibido, bloco)

    def test_a_tabela_diz_o_que_fazer_em_cada_saida_e_a_skill_aponta(self):
        secao = DETALHE.read_text(encoding="utf-8").partition("## Uma rodada do CI")[2].partition("\n## ")[0]
        self.assertEqual(re.findall(r"(?m)^\| `fim=(\w+)` \| \S", secao),
                         ["verde", "vermelho", "cancelada", "inexistente", "erro", "teto"])
        self.assertIn("Uma rodada do CI: `envio-longo.md`", SKILL.read_text(encoding="utf-8"))


class LacoDoLog(unittest.TestCase):
    """BG-MORRE-TURNO: a linha de lançamento da skill, com `git` falso, grava `rc=` no log; o laço sai nele ou no teto."""

    def rodar(self, codigo_do_git=None):
        pasta = pasta_com_gh()
        (pasta / "git").write_text(f"#!/bin/sh\necho 'git falso'\nexit {codigo_do_git}\n", encoding="utf-8")
        (pasta / "sleep").write_text('#!/bin/sh\necho s >> "$(dirname "$0")/sonos"\n', encoding="utf-8")
        for nome in ("git", "sleep"):
            (pasta / nome).chmod(0o755)
        env = dict(os.environ, PATH=f"{pasta}{os.pathsep}{os.environ.get('PATH', '')}")
        log = pasta / "envio.log"
        if codigo_do_git is not None:
            envio = com_log(lancamento().replace("<envio>", "git push origin melhoria/x"), log)
            subprocess.run(["bash", "--norc", "--noprofile", "-c", envio], env=env, timeout=60)
        r = subprocess.run(["bash", "--norc", "--noprofile", "-c", com_log(laco_do_log(), log)], env=env,
                           capture_output=True, text=True, timeout=60)
        sonos = pasta / "sonos"
        return r, len(sonos.read_text(encoding="utf-8").splitlines()) if sonos.exists() else 0

    def test_envio_que_passa_sai_na_hora(self):
        r, sonos = self.rodar(0)
        self.assertEqual((r.stdout, r.returncode, sonos), ("fim=rc=0\n", 0, 0))

    def test_envio_que_falha_sai_e_mostra_rc_1(self):
        r, sonos = self.rodar(1)
        self.assertEqual((r.stdout, r.returncode, sonos), ("fim=rc=1\n", 0, 0))

    def test_envio_com_saida_3_mostra_rc_3(self):  # E1.774: o 3 do forge-fechar (integrado, limpeza pendente) não vira rc=1
        r, sonos = self.rodar(3)
        self.assertEqual((r.stdout, r.returncode, sonos), ("fim=rc=3\n", 0, 0))

    def test_embrulhos_gravam_o_codigo_real(self):  # E1.774: a skill e o detalhe, nenhum com o rc=1 fixo
        linhas = re.findall(r"(?m)^`(.*<envio> > <log> 2>&1.*)`$", SKILL.read_text(encoding="utf-8") + DETALHE.read_text(encoding="utf-8"))
        self.assertEqual(len(linhas), 2)
        for linha in linhas:
            self.assertTrue(linha.endswith('; echo "rc=$?" >> <log>'), linha)
        texto = SKILL.read_text(encoding="utf-8") + DETALHE.read_text(encoding="utf-8")
        self.assertNotIn("echo rc=1", texto)
        self.assertIn("(3 do fechamento: sucesso com pendência)", SKILL.read_text(encoding="utf-8"))
        self.assertIn("o `fim=rc=3` é sucesso com pendência", DETALHE.read_text(encoding="utf-8"))

    def test_o_detalhe_lista_o_codigo_5_do_fechamento(self):  # v052 E900.699: o CI da develop não verde, conferido no script
        secao = DETALHE.read_text(encoding="utf-8").partition("## O `bin/forge-fechar")[2].partition("\n## ")[0]
        self.assertRegex(" ".join(secao.split()), r"; 5 integrado, mas o CI .* não ficou verde")

    def test_log_sem_rc_sai_no_teto_depois_de_5_voltas(self):
        r, sonos = self.rodar()
        self.assertEqual((r.stdout, r.returncode, sonos), ("fim=teto\n", 1, VOLTAS))

    def test_laco_do_log_dentro_do_teto(self):
        voltas = int(re.search(r"seq 1 (\d+)", laco_do_log()).group(1))
        intervalo = int(re.search(r"sleep (\d+)", laco_do_log()).group(1))
        self.assertLessEqual(voltas * intervalo, TETO_S)


class TextoDaSkill(unittest.TestCase):
    def test_frontmatter_e_tech_lead_carrega(self):
        texto = SKILL.read_text(encoding="utf-8")
        self.assertRegex(texto, r"\A---\nname: esperar-estado\ndescription: \S")
        self.assertRegex(TECH_LEAD.read_text(encoding="utf-8"), r"(?m)^skills: .*\besperar-estado\b")

    def test_blocos_sem_espera_proibida_e_dentro_do_teto(self):
        self.assertGreaterEqual(len(BLOCOS), 1)
        for bloco in BLOCOS:
            with self.subTest(bloco=bloco[:40]):
                for proibido in ("sh -c", "timeout", "--watch", "run_in_background"):
                    self.assertNotIn(proibido, bloco)
        voltas = int(re.search(r"seq 1 (\d+)", laco()).group(1))
        intervalo = int(re.search(r"sleep (\d+)", laco()).group(1))
        self.assertLessEqual(voltas * intervalo, TETO_S)

    def test_espera_longa_vai_para_segundo_plano_na_sessao_principal(self):
        texto = SKILL.read_text(encoding="utf-8")
        regra = re.search(r"(?m)^6\. \*\*CI longo.*$", texto)
        self.assertIsNotNone(regra, "a skill tem a regra 6 de CI longo")
        self.assertIn("run_in_background", regra.group(0))
        self.assertIn("sessão principal", regra.group(0))
        self.assertIn("subagente", regra.group(0))

    def test_skill_sem_palavra_de_marcador_dos_hooks(self):
        marcador = re.compile(r"\b(merge|push|pull|create|ready|review|edit|close|label|api)\b", re.I)
        self.assertEqual(marcador.findall(SKILL.read_text(encoding="utf-8")), [])


class BlocosPassamPelosHooks(unittest.TestCase):
    executar_em_lote = test_hooks.Hooks.executar_em_lote
    executar_fixture = test_hooks.Hooks.executar_fixture
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(test_hooks.Hooks.depende_de_pid_ou_trava)

    AMBIENTES = {
        "forge": {"arquivos": {".claude-plugin/plugin.json": "{\"name\": \"forge\"}\n"}, "forge": False,
                  "git": [{"branch": "melhoria/x"}]},
        "projeto": {"git": [{"branch": "feature/x"}]},
    }

    LOG = "/tmp/forge-tmp/envio.log"

    def test_blocos_saem_0_no_parecer_e_na_conformidade(self):
        """Os blocos e a linha de lançamento com o envio de verdade (`git` na branch do ambiente), com `<log>` literal."""
        casos = []
        for hook in ("parecer", "conformidade"):
            for nome, ambiente in self.AMBIENTES.items():
                envio = lancamento().replace("<envio>", f"git push origin {ambiente['git'][0]['branch']}")
                for i, bloco in enumerate([*BLOCOS, *BLOCOS_DO_DETALHE, envio]):
                    bloco = com_log(bloco, self.LOG)
                    entrada = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_use_id": "toolu_9",
                               "agent_type": "forge:tech-lead", "tool_input": {"command": bloco.strip()}}
                    dados = dict(ambiente, env={"HOME": "{tmp}/home"}, entrada=entrada, esperado={"codigo": 0})
                    casos.append((f"{hook}/{nome}-{i}", Fixture(Path(hook) / f"esperar-{nome}-{i}.json", dados)))
        self.assertEqual(len(casos), 4 * (len(BLOCOS) + len(BLOCOS_DO_DETALHE) + 1))
        self.assertEqual(self.executar_em_lote(casos), len(casos))


if __name__ == "__main__":
    unittest.main()
