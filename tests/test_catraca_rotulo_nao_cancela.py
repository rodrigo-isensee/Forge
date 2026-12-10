"""ROTULO-CANCELA-CATRACA (v048 E14.1322, refeito em E14.1395): nenhum evento cancela a rodada da catraca (o cancelado ficava
preso na checagem obrigatória). Modelo em série: um grupo único por PR com `cancel-in-progress: false`; a em andamento termina,
só a pendente mais nova espera na fila e o evento MAIS NOVO do PR decide (a revogação do rótulo, a edição e o push vencem)."""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
YML = (RAIZ / ".github" / "workflows" / "catraca.yml").read_text(encoding="utf-8")
TODAS = ("opened", "synchronize", "reopened", "labeled", "unlabeled", "edited")


def concorrencia():
    bloco = re.search(r"(?m)^concurrency:\n  group: (.+)\n  cancel-in-progress: (.+)\n", YML)
    assert bloco, "catraca.yml: sem o bloco concurrency (group e cancel-in-progress)"
    return bloco.group(1), bloco.group(2)


def grupo_de(acao, run_id=1):
    grupo, _ = concorrencia()
    saida = grupo.replace("${{ github.ref }}", "refs/pull/7/merge").replace("${{ github.event.action }}", acao)
    saida = saida.replace("${{ github.run_id }}", str(run_id))
    assert "${{" not in saida, f"grupo com expressão fora das formas conhecidas: {grupo}"
    return saida


def cancela(acao):
    """Avalia cancel-in-progress só nas formas usadas: literal, `github.event.action != 'x'` e `== 'x'`, com `!` opcional."""
    _, expr = concorrencia()
    m = re.fullmatch(r"\$\{\{\s*(.+?)\s*\}\}", expr.strip())
    e = m.group(1) if m else expr.strip()
    if e in ("true", "false"):
        return e == "true"
    f = re.fullmatch(r"github\.event\.action\s*(!=|==)\s*'([a-z_]+)'", e)
    assert f, f"cancel-in-progress fora das formas conhecidas: {e}"
    return (acao != f.group(2)) if f.group(1) == "!=" else (acao == f.group(2))


def simular(eventos):
    """Modelo da fila de concorrência do GitHub: um grupo tem uma rodada em andamento e no máximo uma pendente (a pendente nova
    cancela a pendente velha); cancel-in-progress cancela também a em andamento. Devolve (em andamento, pendente, cancelados,
    cancelados_em_andamento_por) com índices dos eventos."""
    andamento = pendente = None
    cancelados, por = [], {}
    grupos = {i: grupo_de(a, 100 + i) for i, a in enumerate(eventos)}
    for i, acao in enumerate(eventos):
        assert grupos[i] == grupos[0], "eventos do mesmo PR em grupos diferentes correriam em paralelo (decisão da rodada velha)"
        if cancela(acao):
            for v in (andamento, pendente):
                if v is not None:
                    cancelados.append(v)
            if andamento is not None:
                por[andamento] = acao
            andamento, pendente = i, None
        elif andamento is None:
            andamento = i
        else:
            if pendente is not None:
                cancelados.append(pendente)
            pendente = i
    return andamento, pendente, cancelados, por


class RotuloNaoCancela(unittest.TestCase):
    def test_labeled_nao_cancela_a_rodada_em_andamento(self):
        """O defeito original: o rótulo posto cancelava a rodada do código e o cancelado ficava preso na checagem."""
        self.assertFalse(cancela("labeled"))
        for anterior in ("opened", "synchronize", "reopened", "edited", "unlabeled", "labeled"):
            with self.subTest(anterior=anterior):
                _, _, _, por = simular([anterior, "labeled"])
                self.assertNotIn(0, por, "o labeled cancelou a rodada em andamento")

    def test_nenhum_evento_cancela_a_rodada(self):
        """LIMPEZA-CANCELA-CATRACA (E14.1395): nenhum evento cancela a rodada; a pendente mais nova decide, em série."""
        for acao in TODAS:
            with self.subTest(acao=acao):
                self.assertFalse(cancela(acao), f"{acao} cancela a rodada em andamento")

    def test_todo_evento_do_pr_cai_no_mesmo_grupo(self):
        """Grupos separados deixam a rodada velha terminar depois da nova (verde velho vale; revisão e segurança, 7f99265)."""
        self.assertEqual({grupo_de(a, n) for n, a in enumerate(TODAS)}, {grupo_de("synchronize")})

    def test_o_evento_mais_novo_do_rotulo_decide(self):
        # labeled -> unlabeled: a do labeled termina e a do unlabeled, pendente, roda por último e decide.
        andamento, pendente, cancelados, _ = simular(["labeled", "unlabeled"])
        self.assertEqual((andamento, pendente, cancelados), (0, 1, []))
        # unlabeled -> labeled -> unlabeled: o segundo unlabeled descarta o labeled pendente (sem job) e roda por último.
        andamento, pendente, cancelados, _ = simular(["unlabeled", "labeled", "unlabeled"])
        self.assertEqual((andamento, pendente), (0, 2))
        self.assertEqual(cancelados, [1])
        # labeled -> labeled: o segundo espera na fila e decide por último.
        andamento, pendente, _, por = simular(["labeled", "labeled"])
        self.assertEqual((andamento, pendente, por), (0, 1, {}))

    def test_revogacao_ou_edicao_depois_do_rotulo_vence(self):
        """Rodada de rótulo velha (payload antigo de título e corpo) nunca termina por último depois de edited, unlabeled ou push."""
        for depois in ("edited", "unlabeled", "synchronize"):
            with self.subTest(depois=depois):
                andamento, pendente, cancelados, por = simular(["labeled", depois])
                self.assertEqual((andamento, pendente), (0, 1))
                self.assertNotIn(0, cancelados)
                self.assertEqual(por, {})

    def test_push_com_rotulo_valido_nao_sobrevive_a_revogacao(self):
        andamento, pendente, _, _ = simular(["synchronize", "unlabeled"])
        self.assertEqual((andamento, pendente), (0, 1))

    def test_o_ultimo_evento_sempre_e_a_rodada_que_decide(self):
        import itertools
        for seq in itertools.product(TODAS, repeat=3):
            with self.subTest(seq=seq):
                andamento, pendente, _, _ = simular(list(seq))
                ultimo = len(seq) - 1
                self.assertEqual(pendente if pendente is not None else andamento, ultimo)

    def test_grupo_continua_separado_por_pr(self):
        grupo, _ = concorrencia()
        self.assertIn("github.ref", grupo)

    def test_rotulo_continua_disparando_a_catraca(self):
        """Sem o gatilho, o rótulo tirado não reavaliaria o head e valeria o verde velho (a brecha que a espera fecha)."""
        tipos = re.search(r"(?m)^    types: \[(.+)\]", YML)
        self.assertIsNotNone(tipos)
        for t in ("labeled", "unlabeled", "synchronize"):
            self.assertIn(t, [x.strip() for x in tipos.group(1).split(",")])

    def test_agregador_segue_reprovando_cancelado(self):
        self.assertRegex(YML, r"(?m)^    if: always\(\)\s*$")
        self.assertIn('[ "$CONFERENCIA" = success ]', YML)

    def test_comentario_nao_afirma_rodadas_paralelas(self):
        """O comentário do bloco descreve a série (não o paralelo) e cita o run do defeito (A4 e A5 do review)."""
        self.assertIn("46840249483", YML)
        self.assertIn("em série", YML)


def agregador(conferencia, tentativa_da_conferencia, tentativa):
    """Executa o passo do agregador `catraca` como o runner: o `env` do YAML com as expressões trocadas pelos valores dados
    (falha se aparecer expressão fora das conhecidas) e o `run` no bash. Devolve o rc."""
    passo = re.search(r"(?ms)^  catraca:\n.*?      - name: Conferência verde\n        env:\n(.*?)        run: \|\n(.*)\Z", YML)
    assert passo, "catraca.yml: sem o passo 'Conferência verde' do agregador"
    valores = {"needs.conferencia.result": conferencia, "needs.conferencia.outputs.tentativa": tentativa_da_conferencia,
               "github.run_attempt": tentativa}
    env = {}
    for linha in passo.group(1).splitlines():
        nome, expr = re.fullmatch(r"          (\w+): \$\{\{ (.+?) \}\}", linha).groups()
        assert expr in valores, f"expressão fora das conhecidas no agregador: {expr}"
        env[nome] = str(valores[expr])
    script = "\n".join(l[10:] for l in passo.group(2).splitlines())
    return subprocess.run(["bash", "-c", script], env=env, capture_output=True, text=True).returncode


class RerunParcialNaoRepoeVerde(unittest.TestCase):
    """E1.385 (opção A do desenho v049 E1.383): reexecutar só o job `catraca` não roda a conferência, que mantém o `success`
    e as saídas da tentativa anterior; o agregador só vale com a conferência da MESMA tentativa."""

    def test_tentativa_2_com_a_conferencia_da_1_sai_vermelha(self):
        self.assertNotEqual(agregador("success", 1, 2), 0)

    def test_tentativa_2_com_a_conferencia_da_2_passa(self):
        self.assertEqual(agregador("success", 2, 2), 0)

    def test_primeira_tentativa_passa_e_conferencia_vermelha_segue_vermelha(self):
        self.assertEqual(agregador("success", 1, 1), 0)
        for res in ("failure", "cancelled", "skipped"):
            with self.subTest(res=res):
                self.assertNotEqual(agregador(res, 2, 2), 0)

    def test_conferencia_exporta_a_tentativa_e_agregador_segue_sem_token(self):
        self.assertIn("      tentativa: ${{ github.run_attempt }}\n", YML)
        self.assertRegex(YML, r"(?m)^    permissions: \{\}\s*$")


class MensagemDaEspera(unittest.TestCase):
    """E1.416 (PR 2 de E1.383): na espera do rótulo, o último catraca do head vermelho é da rodada substituída; falta o rótulo."""

    def espera(self, ultimo):
        linhas = YML.splitlines()
        ini = next(i for i, l in enumerate(linhas) if l.strip().startswith('case "$ultimo" in nenhum|'))
        fim = next(i for i, l in enumerate(linhas) if i > ini and l.strip().startswith('echo "espera='))
        trecho = "\n".join(l.strip() for l in linhas[ini:fim + 1])
        with tempfile.TemporaryDirectory() as d:
            saida, resumo = Path(d, "out"), Path(d, "sum")
            saida.touch()
            resumo.touch()
            env = {"PATH": os.environ["PATH"], "ultimo": ultimo, "GITHUB_OUTPUT": str(saida), "GITHUB_STEP_SUMMARY": str(resumo)}
            r = subprocess.run(["bash", "-c", trecho], env=env, capture_output=True, text=True)
            return r.returncode, r.stdout, resumo.read_text(encoding="utf-8"), saida.read_text(encoding="utf-8")

    def test_vermelho_do_head_diz_que_e_da_rodada_substituida_e_falta_o_rotulo(self):
        for ultimo in ("failure", "cancelled"):
            with self.subTest(ultimo=ultimo):
                rc, log, resumo, saida = self.espera(ultimo)
                self.assertEqual(rc, 0)
                for texto in (log, resumo):
                    self.assertIn("rodada substituída", texto)
                    self.assertIn("rótulo do dono", texto)
                self.assertIn("espera=", saida)

    def test_demais_conclusoes_nao_mudam(self):
        rc, log, resumo, _ = self.espera("nenhum")
        self.assertEqual((rc, log, resumo), (0, "", ""))
        for ultimo in ("success", "skipped", "in_progress"):
            with self.subTest(ultimo=ultimo):
                self.assertEqual(self.espera(ultimo)[0], 1)


if __name__ == "__main__":
    unittest.main()
