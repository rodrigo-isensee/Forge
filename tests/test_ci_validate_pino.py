"""v049 E1.539: o plugin validate do CI roda na versão do time e o aviso de bin/ que o --strict reprova aparece, sem esconder outro."""
import os
import re
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CI = RAIZ / ".github" / "workflows" / "ci.yml"
VERSAO_DO_TIME = "2.1.337"
AVISO_BIN = "  ❯ bin: claude.ai refuses a plugin with files in its bin/ folder, though Claude Code loads it."
FALHA = "✘ Validation failed (--strict treats warnings as errors)"


def passo_validate():
    """O `run:` do passo `claude plugin validate --strict` do ci.yml (bloco indentado em 10 espaços)."""
    linhas = CI.read_text(encoding="utf-8").splitlines()
    i = next(n for n, l in enumerate(linhas) if l.strip() == "- name: claude plugin validate --strict")
    j = next(n for n in range(i, len(linhas)) if linhas[n].startswith("        run:"))
    if not linhas[j].rstrip().endswith("|"):
        return linhas[j].split("run:", 1)[1].strip()
    corpo = []
    for l in linhas[j + 1:]:
        if l.strip() and not l.startswith("          "):
            break
        corpo.append(l[10:])
    return "\n".join(corpo) + "\n"


def rodar_passo(saida, rc):
    """Executa o passo com um `claude` falso que imprime `saida` e sai com `rc`; devolve (rc, stdout)."""
    with tempfile.TemporaryDirectory() as d:
        pasta = Path(d)
        (pasta / "saida.txt").write_text(saida, encoding="utf-8")
        falso = pasta / "claude"
        falso.write_text(f'#!/bin/sh\ncat "{pasta}/saida.txt"\nexit {rc}\n', encoding="utf-8")
        falso.chmod(falso.stat().st_mode | stat.S_IEXEC)
        env = {"PATH": f"{pasta}:{os.environ['PATH']}", "RUNNER_TEMP": d, "HOME": d, "LANG": "C.UTF-8"}
        r = subprocess.run(["bash", "-e", "-c", passo_validate()], capture_output=True, text=True, env=env, cwd=d)
        return r.returncode, r.stdout


def saida_com(*avisos, final=FALHA):
    n = len(avisos)
    plural = "warning" if n == 1 else "warnings"
    corpo = f"Validating plugin: x/bin\n\n⚠ Found {n} {plural}:\n\n" + "\n".join(avisos) + "\n\n"
    return corpo + "⚠ Found 1 plugin directory warning:\n\n  ❯ icon: No icon (ICON_MISSING).\n\n" + final + "\n"


class ValidateDoCiTest(unittest.TestCase):
    def test_instalacao_da_validacao_usa_a_versao_do_time(self):
        texto = CI.read_text(encoding="utf-8")
        i = texto.index("- name: claude plugin validate --strict")
        antes = texto[:i].rsplit("- name: Claude Code CLI", 1)[1]
        self.assertIn(f"@anthropic-ai/claude-code@{VERSAO_DO_TIME} &&", antes)

    def test_aviso_de_bin_aparece_no_log_e_nao_reprova(self):
        rc, out = rodar_passo(saida_com(AVISO_BIN), 1)
        self.assertEqual(rc, 0, out)
        self.assertIn("claude.ai refuses a plugin", out)
        self.assertIn("::warning title=plugin validate::", out)

    def test_validacao_limpa_passa(self):
        self.assertEqual(rodar_passo("✔ Validation passed\n", 0)[0], 0)

    def test_outro_aviso_junto_do_de_bin_reprova(self):
        rc, _ = rodar_passo(saida_com(AVISO_BIN, "  ❯ agents: algo novo"), 1)
        self.assertEqual(rc, 1)

    def test_outro_aviso_sozinho_reprova(self):
        rc, _ = rodar_passo(saida_com("  ❯ hooks: outra coisa"), 1)
        self.assertEqual(rc, 1)

    def test_erro_real_com_o_aviso_de_bin_reprova(self):
        rc, _ = rodar_passo(saida_com(AVISO_BIN, final="✘ Validation failed"), 1)
        self.assertEqual(rc, 1)

    def test_dois_blocos_de_um_aviso_reprovam(self):
        """S2: o contador exige um só bloco `Found 1 warning`; só a cláusula do contador reprova aqui."""
        saida = saida_com(AVISO_BIN) + "⚠ Found 1 warning:\n\n  ❯ agents: algo novo\n\n" + FALHA + "\n"
        rc, _ = rodar_passo(saida, 1)
        self.assertEqual(rc, 1)

    def test_aviso_de_bin_com_erro_real_reprova(self):
        """S3: com o aviso de bin/ e a última linha do --strict, só a cláusula dos erros reprova."""
        saida = saida_com(AVISO_BIN, final="✘ Found 1 error:\n\n  ❯ x: quebrado\n\n" + FALHA)
        rc, _ = rodar_passo(saida, 1)
        self.assertEqual(rc, 1)

    def test_aviso_de_bin_longe_do_cabecalho_reprova(self):
        """O aviso de bin/ tem de vir logo após o cabeçalho do aviso, não em qualquer linha."""
        saida = saida_com("  ❯ agents: algo novo\n" + AVISO_BIN)
        rc, _ = rodar_passo(saida, 1)
        self.assertEqual(rc, 1)

    def test_aviso_de_bin_com_processo_caido_reprova_com_o_rc_original(self):
        """rc 2 (processo caído depois de imprimir o aviso) não é o rc 1 do --strict: reprova com o rc 2."""
        rc, _ = rodar_passo(saida_com(AVISO_BIN), 2)
        self.assertEqual(rc, 2)

    def test_validacao_que_cai_com_rc_zero_nao_e_aceita_pelo_aviso(self):
        """rc 0 sai logo, sem a anotação; o aviso só importa com rc 1."""
        rc, out = rodar_passo(saida_com(AVISO_BIN), 0)
        self.assertEqual(rc, 0)
        self.assertNotIn("::warning", out)

    def test_passo_nao_usa_continue_on_error(self):
        self.assertNotRegex(CI.read_text(encoding="utf-8"), r"continue-on-error")


if __name__ == "__main__":
    unittest.main()
