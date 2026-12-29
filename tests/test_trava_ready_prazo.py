"""TRAVA-PR-READY-PRAZO-3S (v049 E1.1161): o `gh pr ready` decide pelo mesmo `verificar` do `gh pr merge` (o resultado gravado
do `forge-check pr` como atalho, E2.117), e só o merge tinha o prazo longo (`PRAZO_DO_MERGE_S`). O erros.log de 09/12 mostra a
decisão do parecer em cerca de 3 s de CPU com a carga em 1,7 em 12 núcleos (`passo=decisao`): os 3 s venciam com a máquina
folgada. Os quatro ataques da etapa rodam a decisão de verdade (`parecer.verificar` com o `forge-check` carregado) sob o relógio
falso do vigia (`RelogioFalso`, BP1), sem sono nem alarme de verdade."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "hooks"))
from ambiente_git import sem_manutencao  # noqa: E402
from test_hooks import RelogioFalso  # noqa: E402

import _comum  # noqa: E402
import parecer  # noqa: E402

BRANCH = "melhoria/x"
PRONTO = f"gh pr ready {BRANCH}"
LENTO = 4.0  # acima dos 3 s de hoje e abaixo do prazo longo


def git(raiz, *args):
    return subprocess.run(["git", *args], cwd=raiz, env=sem_manutencao(), check=True, capture_output=True,
                          text=True).stdout.strip()


class ReadyComPrazoLongo(unittest.TestCase):
    def setUp(self):
        self.casa = Path(tempfile.mkdtemp(prefix="forge-ready-prazo-"))
        self.addCleanup(shutil.rmtree, self.casa, ignore_errors=True)
        self.raiz = self.casa / ".forge-contrib" / "wt" / "clone"  # o clone do Forge na área de uma casa fictícia
        (self.raiz / ".claude-plugin").mkdir(parents=True)
        (self.raiz / ".claude-plugin" / "plugin.json").write_text('{"name": "forge"}\n', encoding="utf-8")
        git(self.raiz, "init", "-q", "-b", "develop")
        git(self.raiz, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "base")
        git(self.raiz, "switch", "-q", "-c", BRANCH)
        git(self.raiz, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "item")
        self.fc = _comum.forge_check()
        self.fc.avaliar_versao = lambda *_a: ("ok", "")

    def gravar(self, resultado, head=None, escritor=None):
        """O registro do `forge-check pr` (o formato de `gravar_resultado_do_pr`) para o pedido `v0`; `head` e `escritor`
        trocados fazem o registro de outro head e o escrito fora da ferramenta."""
        real = git(self.raiz, "rev-parse", BRANCH)
        base_sha = git(self.raiz, "rev-parse", "develop")
        pasta = self.fc.pasta_dos_resultados(self.raiz, real)
        pasta.mkdir(parents=True, exist_ok=True)
        registro = {"contrato": 1, "resultado": resultado, "pedido": "v0", "branch": BRANCH, "head": head or real,
                    "base_sha": base_sha, "pedidos_da_branch": ["v0"], "violacao": "parecer de review reprovado"
                    if resultado == "reprovado" else None, "escritor": escritor or self.fc.escritor_do_resultado()}
        (pasta / self.fc.arquivo_do_resultado("v0", base_sha)).write_text(json.dumps(registro), encoding="utf-8")

    def decidir(self, demora, comando=PRONTO):
        """(código, stderr, relógio) do `executar` de produção do parecer, com a decisão do `gh pr ready` (o `verificar` com
        `ATALHO`, como em `pronto_de_pr`) depois de `demora` s no relógio falso; sessão do clone do Forge."""
        relogio = RelogioFalso(_comum.PrazoVencido)

        def decisao(hook):
            relogio.dormir(demora)
            parecer.verificar(hook, self.raiz, BRANCH, BRANCH, "develop", "PR sai do rascunho só com parecer: ",
                              gravado=parecer.ATALHO, destino=lambda: parecer.DESTINO_FORGE)

        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "hook_event_name": "PreToolUse",
                   "cwd": str(self.raiz)}
        ambiente = {k: v for k, v in sem_manutencao().items() if k != "FORGE_GUARDA_ABERTA"}
        with mock.patch.dict(os.environ, {**ambiente, "CLAUDE_PROJECT_DIR": str(self.raiz)}, clear=True), \
                mock.patch("sys.stdin", io.StringIO(json.dumps(entrada))), \
                mock.patch.object(_comum, "carga_por_nucleo", lambda: 0.0), \
                mock.patch.object(parecer, "forge_check", lambda: self.fc), \
                mock.patch("pwd.getpwuid", lambda _uid: SimpleNamespace(pw_dir=str(self.casa))), \
                contextlib.redirect_stderr(io.StringIO()) as erro, self.assertRaises(SystemExit) as saida:
            _comum.executar("parecer", decisao, parecer.CriticoOuAlias, clone_do_forge=True, regra_do_prazo="R-REVIEW",
                            prazo_longo=parecer.MERGE_DE_PR, relogio=relogio, armar=relogio.armar, idade=0.0)
        return saida.exception.code, erro.getvalue(), relogio

    def test_ataque_1_ready_aprovado_e_lento_passa(self):
        """Pareceres aprovados e prévio verde gravado para o head; a decisão leva 4 s (acima dos 3 s, abaixo do prazo
        longo): passa. Antes da correção, recusava por prazo."""
        self.gravar("aprovado")
        saiu, erro, relogio = self.decidir(LENTO)
        self.assertEqual((saiu, erro), (0, ""))
        self.assertEqual(relogio.armados, [_comum.PRAZO_DA_DECISAO_S, _comum.PRAZO_DO_MERGE_S, 0])

    def test_ataque_2_parecer_reprovado_ou_faltando_segue_recusado(self):
        """O reprovado gravado recusa pelo conteúdo; sem resultado e sem parecer da branch, a conferência de hoje recusa."""
        self.gravar("reprovado")
        saiu, erro, _ = self.decidir(LENTO)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, r"^R-REVIEW: PR sai do rascunho só com parecer: forge-check pr v0 reprovou")
        shutil.rmtree(self.fc.pasta_dos_resultados(self.raiz, git(self.raiz, "rev-parse", BRANCH)))
        saiu, erro, _ = self.decidir(LENTO)
        self.assertEqual(saiu, 2, erro)
        self.assertRegex(erro, r"^R-REVIEW: PR sai do rascunho só com parecer: nenhum parecer em ")

    def test_ataque_3_prazo_longo_vencido_segue_recusando(self):
        """Com o aprovado gravado, a decisão que chega ao prazo longo (no limite ou depois) recusa: nunca libera por tempo."""
        self.gravar("aprovado")
        for demora in (_comum.PRAZO_DO_MERGE_S, _comum.PRAZO_DO_MERGE_S + 1.0):
            with self.subTest(demora=demora):
                saiu, erro, _ = self.decidir(demora)
                self.assertEqual(saiu, 2, erro)
                self.assertRegex(erro, f"^R-REVIEW: o hook não decidiu em {_comum.PRAZO_DO_MERGE_S:g} s a chamada com ação crítica")

    def test_ataque_4_gravado_de_outro_head_ou_fora_da_ferramenta_nao_libera(self):
        """O aprovado gravado com outro head, ou com outro escritor (escrito fora do `forge-check`), não decide: a
        conferência de hoje roda e, sem parecer da branch, recusa."""
        for como in ({"head": "0" * 40}, {"escritor": "f" * 64}):
            with self.subTest(como=como):
                self.gravar("aprovado", **como)
                saiu, erro, _ = self.decidir(LENTO)
                self.assertEqual(saiu, 2, erro)
                self.assertRegex(erro, r"^R-REVIEW: PR sai do rascunho só com parecer: nenhum parecer em ")

    def test_so_o_gh_pr_ready_como_comando_ganha_o_prazo_longo(self):
        """A palavra `ready` fora do comando `gh pr ready` (argumento, corpo de heredoc) fica com os 3 s, como no merge."""
        self.assertTrue(parecer.MERGE_DE_PR.search(PRONTO))
        self.assertTrue(parecer.MERGE_DE_PR.search(f"cd /x && gh pr ready {BRANCH}"))
        self.assertIsNone(parecer.MERGE_DE_PR.search("gh pr create --draft --title ready"))
        self.assertIsNone(parecer.MERGE_DE_PR.search("cat <<'EOF'\ngh pr ready x\nEOF"))


if __name__ == "__main__":
    unittest.main()
