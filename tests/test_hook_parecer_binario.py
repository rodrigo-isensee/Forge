"""HOOK-PARECER-SEM-BINARIO-DO-PLUGIN (v049, E1.3078): a recusa por prazo vencido do `gh pr ready` (e do `gh pr merge` e do
`gh pr create`) sem o resultado gravado diz o comando que o grava com o `forge-check` do diretório `bin` da raiz do plugin
(`CLAUDE_PLUGIN_ROOT`; sem ela, a raiz dos hooks), não o do PATH, que o agente não acha. O comando vai na cauda da recusa,
depois do corte de 200 caracteres de `mensagem`, e chega inteiro; antes, o texto fixo de 194 caracteres o cortava. A recusa
em si não muda (saída 2, o mesmo motivo). E1.3110: com um pedido só na branch, o comando o traz citado; sem ele, e sem a base,
os marcadores `PEDIDO` e `BASE`, sem `<>`, que o shell leria como redirecionamento."""
import contextlib
import io
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import RAIZ, git  # noqa: E402
import test_hooks  # noqa: E402
from test_hooks import HOOKS, modulos_dos_hooks, montar_proc, rodar  # noqa: E402
import test_pr_hook_prazo  # noqa: E402 - o módulo, não a classe: a classe importada rodaria de novo aqui
import test_pr_hook_rapido  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

FIM = " pr p1 --ref feature/x --base "
# o `cmd_pr` lento e dois pedidos na branch: o contorno fica com o marcador do pedido
LANCADOR_DOIS_PEDIDOS = test_pr_hook_prazo.LANCADOR_LENTO.replace(
    "sys.argv = [", "_comum.forge_check().pedidos_da_branch = lambda *a: ['p1', 'p2']\nsys.argv = [")


class ContornoComOBinarioDoPlugin(unittest.TestCase):
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    montar = test_pr_hook_rapido.AtalhoDoReadyEDoMerge.montar

    def recusa(self, raiz, extra, codigo=test_pr_hook_prazo.LANCADOR_LENTO):
        """A linha da recusa do `gh pr ready` com o vigia de produção e o `cmd_pr` lento, com `extra` no ambiente do hook."""
        lancador = [sys.executable, "-I", "-c", codigo, str(HOOKS), str(HOOKS / "parecer.py")]
        with mock.patch.object(test_hooks, "lancador", lambda *a: lancador):
            r = rodar("parecer", self.entrada, raiz, montar_proc(self._pasta_temporaria(), None), {**self.ambiente, **extra},
                      producao=True)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("R-REVIEW: o hook não decidiu", r.stderr)
        return r.stderr.strip()

    def outro_head(self):
        raiz = self.montar("ready")
        git("commit", "-q", "--allow-empty", "-m", "outro head", cwd=raiz)
        return raiz

    def test_cita_o_forge_check_do_plugin_inteiro_depois_do_corte(self):
        """A raiz longa, com espaço e um caractere bidirecional: o comando sai inteiro, citado para o shell e sem o invisível."""
        raiz_do_plugin = "/opt/" + "p" * 150 + "/plu\u202egin forge"
        linha = self.recusa(self.outro_head(), {"CLAUDE_PLUGIN_ROOT": raiz_do_plugin})
        comando = f"rode antes '/opt/{'p' * 150}/plugin forge/bin/forge-check'{FIM}develop"
        self.assertIn(f"Corrigir: {comando} (em `gh pr ready feature/x", linha)
        self.assertNotIn("\u202e", linha)
        self.assertLessEqual(len(linha.split(f" {comando}")[0]), modulos_dos_hooks()[0].LIMITE_MENSAGEM, "o motivo segue no corte")

    def test_sem_a_variavel_usa_a_raiz_dos_hooks(self):
        linha = self.recusa(self.outro_head(), {"CLAUDE_PLUGIN_ROOT": ""})
        self.assertIn(f"Corrigir: rode antes {RAIZ}/bin/forge-check{FIM}develop (em `", linha)

    def test_sem_a_base_local_diz_o_marcador_da_base(self):
        raiz = self.outro_head()
        git("branch", "-q", "-D", "develop", cwd=raiz)
        linha = self.recusa(raiz, {"CLAUDE_PLUGIN_ROOT": "/opt/forge"})
        self.assertIn("Corrigir: rode antes /opt/forge/bin/forge-check pr p1 --ref feature/x --base BASE (em `", linha)

    def test_dois_pedidos_na_branch_diz_o_marcador_do_pedido(self):
        linha = self.recusa(self.outro_head(), {"CLAUDE_PLUGIN_ROOT": "/opt/forge"}, LANCADOR_DOIS_PEDIDOS)
        self.assertIn("Corrigir: rode antes /opt/forge/bin/forge-check pr PEDIDO --ref feature/x --base develop (em `", linha)

    def test_merge_sem_resultado_gravado_nao_monta_contorno(self):
        """O `git merge` não lê o resultado gravado (sem o motivo do prazo): com um pedido só e os pareceres aprovados, libera."""
        raiz = self.montar("ready")
        git("switch", "-q", "develop", cwd=raiz)
        entrada = dict(self.entrada, tool_input={"command": "git merge feature/x"})
        r = rodar("parecer", entrada, raiz, montar_proc(self._pasta_temporaria(), None), {})
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_comando_colado_numa_pasta_com_arquivo_pedido_nao_redireciona(self):
        """A1 da segurança e do review (E1.3110): o comando da recusa, colado no shell numa pasta com um arquivo `pedido`, roda o
        forge-check com os argumentos certos; com o marcador `<pedido>`, o shell lia o arquivo e gravava a saída em `--ref`."""
        plugin = self._pasta_temporaria()
        (plugin / "bin").mkdir()
        falso = plugin / "bin" / "forge-check"
        falso.write_text("#!/bin/sh\nprintf '%s|' \"$@\"\n", encoding="utf-8")
        falso.chmod(0o755)
        linha = self.recusa(self.outro_head(), {"CLAUDE_PLUGIN_ROOT": str(plugin)})
        comando = linha.split("Corrigir: rode antes ", 1)[1].split(" (em `", 1)[0]
        pasta = self._pasta_temporaria()
        (pasta / "pedido").write_text("x\n", encoding="utf-8")
        r = subprocess.run(["bash", "-c", comando], cwd=pasta, env={"PATH": "/usr/bin:/bin"}, capture_output=True, text=True,
                           timeout=30)
        self.assertEqual((r.returncode, r.stdout), (0, "pr|p1|--ref|feature/x|--base|develop|"), r.stderr)
        self.assertFalse((pasta / "--ref").exists(), "a saída virou o arquivo --ref")


class ContornoNaCauda(unittest.TestCase):
    """O `prazo_vencido` direto (sem subprocesso): o contorno próprio do passo vai na cauda; o do heredoc pendente o ignora."""

    def recusa(self, marcado, corpos, contorno):
        _comum = modulos_dos_hooks()[0]
        hook = _comum.Hook("parecer")
        hook.raiz, hook.marcado, hook.corpos_pendentes, hook.prazo_s = RAIZ, marcado, corpos, 3.0
        hook.entrada, hook.contorno_do_prazo = {"hook_event_name": "PreToolUse"}, contorno
        with mock.patch.object(_comum, "sessao_vigiada", return_value=True), \
                contextlib.redirect_stderr(io.StringIO()) as erro, self.assertRaises(SystemExit) as saida:
            _comum.prazo_vencido(hook, re.compile("x"), "", False, "R-REVIEW")
        self.assertEqual(saida.exception.code, 2)
        return erro.getvalue().strip()

    def test_contorno_longo_inteiro_com_o_espaco_normalizado(self):
        contorno = "rode antes /x/" + "a" * 300 + "/bin/forge-check\n pr <pedido>"
        linha = self.recusa(True, 0, contorno)
        self.assertTrue(linha.endswith("Corrigir: rode antes /x/" + "a" * 300 + "/bin/forge-check pr <pedido>"), linha)
        self.assertNotIn(modulos_dos_hooks()[0].CONTORNO_DO_TETO, linha)

    def test_heredoc_pendente_ignora_o_contorno(self):
        linha = self.recusa(False, 2, "rode antes /x/bin/forge-check pr <pedido>")
        self.assertRegex(linha, r"2 corpo\(s\) de heredoc.*Corrigir: separe o comando em chamadas menores$")
        self.assertNotIn("rode antes", linha)

    def test_sem_contorno_segue_o_do_teto(self):
        linha = self.recusa(True, 0, None)
        self.assertIn("Corrigir: " + modulos_dos_hooks()[0].CONTORNO_DO_TETO[:20], linha)


if __name__ == "__main__":
    unittest.main()
