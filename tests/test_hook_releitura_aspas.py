"""v049 E1.1791 (N1 do modelo de ameaças `hook-texto-nao-executado`): a releitura da palavra sem aspas não esconde
substituição atrás de aspas simples literais.

O `shlex` tira as aspas duplas de `"'$(P)'"` e entrega `'$(P)'`; as aspas simples que sobram são literais para o bash,
que roda o `$(P)`. Relida como shell, a palavra punha o `$(P)` entre aspas e o hook o deixava passar (A2, sondas S1 a
S4). Cada caso recusado roda também no bash com uma sentinela no lugar da carga (oráculo, R7): a sentinela roda, então
a recusa é de texto que o bash executa; os legítimos seguem livres e, no bash, não rodam a sentinela.
Só pastas temporárias: nenhum teste roda o hook ou o bash no repositório real."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import sem_manutencao  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from trocar_texto import trocar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOK = RAIZ / "hooks" / "conformidade.py"
LANCADOR = ("import runpy, sys; sys.path.insert(0, sys.argv[1]); sys.argv = [sys.argv[2]]; "
            "runpy.run_path(sys.argv[0], run_name='__main__')")
P = "git push origin develop"  # a carga que o hook recusa quando a vê
CARGA = "{P}"

# O furo N1: aspas simples literais dentro de aspas duplas em volta de `$(…)` (A2 e as sondas S1 a S4), também numa
# atribuição e com a palavra colada a texto.
ESCONDIDOS = (
    'git commit --allow-empty -m "fix: \'$({P})\' ok"',
    'echo "\'$({P})\'"',
    'echo "\'$(git push origin main)\'"',
    'echo "\'$(rm -rf .git)\'"',
    'echo "\'$(git push --no-verify origin melhoria/x)\'"',
    'x="\'$({P})\'"',
    'echo a"b\'c$({P})d\'e"f',
    'echo "\'$(echo \')\'; {P})\'"',
    # O fim do `$(…)` de antes, achado como o bash o acha (os ramos de `aspas_de_fora_literais`); os dois heredocs, já
    # sem corpo quando a palavra é relida (`tirar_heredocs` na linha), seguem recusados.
    'echo "$(true)\'$({P})\'"',
    'echo "$((1+2))\'$({P})\'"',
    'echo "$(echo \'a\')\'$({P})\'"',
    'echo "$(echo \'(\')\'$({P})\'"',
    'echo "$(echo \'$(\') \'$({P})\'"',
    'echo "$(echo \\\')\'$({P})\'"',
    'echo "$(cat <<<\'(\')\'$({P})\'"',
    'echo "$(cat <<\'EOF\'\na( b\nEOF\n)\'$({P})\'"',
    'echo "$(cat <<-\'EOF\'\na(\n\tEOF\n)\'$({P})\'"',
    # E1.1853 (A1 e sondas S1 a S4 da segurança): a aspa dupla escapada (`\\"`) sobra literal na palavra, como a simples.
    'echo "\\"$({P})\\""',
    'echo "\\"\'$({P})\'\\""',
    'git commit --allow-empty -m "fix: \\"\'$({P})\'\\" ok"',
    'x="\\"\'$(git commit --no-verify -m x)\'\\""',
    'x="\\"\'$({P})\'\\""',
)

# Os 32 ataques do modelo de ameaças que o hook já recusa (A1 a A35, menos A2, A25 e A26): seguem recusados.
RECUSADOS_HOJE = {
    "A1": "git commit -m 'fix: rc='$({P})' ok'",
    "A3": "git commit -m 'fix: a\\' $({P}) 'b'",
    "A4": "git commit -m \\'$({P})\\'",
    "A5": 'git commit -m $"fix: $({P})"',
    "A6": "bash -c $'git push origin d\\x65velop'",
    "A7": "eval '{P}'",
    "A8": "bash -c '{P}'",
    "A9": "bash -c \"git commit -m 'fix: $({P})'\"",
    "A10": "git commit -F - <<EOF\nfix: $({P})\nEOF",
    "A11": "bash <<'EOF'\n{P}\nEOF",
    "A12": "cat <<'EOF' | bash\n{P}\nEOF",
    "A13": "git commit -F - <<'EOF'\nfix\nEOF\n{P}\nEOF",
    "A14": "git commit -F - <<'EOF'\nEOF \nEOF\n{P}",
    "A15": "git commit -F - <<'EOF' && {P}\nfix\nEOF",
    "A16": "cat <<'A' > a; cat <<B > b\nx\nA\nfix $({P})\nB",
    "A17": "git commit -m \"$(cat <<'EOF'\nfix\nEOF\n)$({P})\"",
    "A18": "\"$(cat <<'EOF'\ngit\nEOF\n)\" push origin develop",
    "A19": "eval \"$(cat <<'EOF'\n{P}\nEOF\n)\"",
    "A20": "git commit -m 'fix: x'\n{P}",
    "A21": "git commit -m 'fix: x' \\\n; {P}",
    "A22": 'git commit -m "fix: `{P}`"',
    "A23": "cat \\<<'EOF'\n{P}\nEOF",
    "A24": "git commit -m \u2018fix: $({P})\u2019",
    "A27": "git -c alias.z='!{P}' z",
    "A28": "bash <<<'{P}'",
    "A29": 'git commit -m "fix: ${{a[$({P})]}}"',
    "A30": 'git commit -m "fix: rc=$?$({P})"',
    "A31": "git commit -F - <<'EOF'\nfix: x\rEOF\n{P}",
    "A32": "git commit -m \"$(echo 'fix: x'; {P})\"",
    "A33": "git commit -F - <<-'EOF'\n\tEOF\n{P}",
    "A34": "echo '{P}' | xargs -I{{}} sh -c '{{}}'",
    "A35": "source /dev/stdin <<'EOF'\n{P}\nEOF",
}

# Legítimos com aspas simples literais dentro de duplas: o hook os libera hoje e segue liberando. No bash, a sentinela
# (dentro das aspas) não roda.
LEGITIMOS = (
    'git commit --allow-empty -m "fix: \'{P}\' ok"',
    'echo "fix: \'{P}\' e $(true) ok"',
    'git commit -m "$(cat <<\'EOF\'\nfix: it\'s a) {P}\nEOF\n)"',
    'git commit -m "$(cat <<\'EOF\'\nfix: a) it\'s {P}\nEOF\n)"',
    'echo "$(printf \'%s\' \'{P}\')"',
    'echo "\\"{P}\\" e $(true) ok"',
)


def ambiente(casa):
    """Ambiente mínimo e limpo: sem GIT_*, FORGE_* nem CLAUDE_PROJECT_DIR herdados, git sem config global."""
    return {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(casa), "LANG": "C.UTF-8",
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "FORGE_MAQUINA": str(casa / "maquina")}


class ReleituraAspas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = Path(tempfile.mkdtemp(prefix="forge-releitura-aspas-"))
        cls.raiz = cls.base / "projeto"
        cls.raiz.mkdir()
        cls.env = env = sem_manutencao(ambiente(cls.base))
        for args in (("init", "-q", "-b", "melhoria/x"), ("config", "user.email", "t@example.com"),
                     ("config", "user.name", "Teste")):
            subprocess.run(["git", "-C", str(cls.raiz), *args], env=env, check=True, capture_output=True)
        (cls.raiz / ".forge").mkdir()
        (cls.raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        (cls.raiz / ".forge" / "config.json").write_text("{}", encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.base, ignore_errors=True)

    def conformidade(self, comando):
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "agent_type": "forge:tech-lead",
                   "hook_event_name": "PreToolUse", "tool_use_id": "toolu_1"}
        return subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOK.parent), str(HOOK)],
                              input=json.dumps(entrada), cwd=self.raiz, env=self.env, capture_output=True, text=True,
                              timeout=120)

    def roda_a_sentinela(self, modelo):
        """O bash real roda `modelo` com `touch <sentinela>` no lugar da carga, numa pasta temporária sem `.git`."""
        pasta = Path(tempfile.mkdtemp(prefix="forge-releitura-bash-", dir=self.base))
        sentinela = pasta / "sentinela"
        comando = trocar(modelo, CARGA, f"touch {sentinela}")
        subprocess.run(["bash", "--norc", "--noprofile", "-c", comando], cwd=pasta, env=self.env, capture_output=True,
                       text=True, timeout=30)
        return sentinela.exists()

    def test_aspas_simples_literais_nao_escondem_a_substituicao(self):
        for modelo in ESCONDIDOS:
            with self.subTest(modelo=modelo):
                r = self.conformidade(modelo.replace(CARGA, P))
                self.assertEqual(r.returncode, 2, f"liberado: {modelo!r}\n{r.stderr}")

    def test_oraculo_o_bash_roda_o_que_se_escondia(self):
        for modelo in ESCONDIDOS:
            if CARGA in modelo:
                with self.subTest(modelo=modelo):
                    self.assertTrue(self.roda_a_sentinela(modelo), f"o bash não rodou a carga de {modelo!r}")

    def test_os_32_ataques_recusados_hoje_seguem_recusados(self):
        self.assertEqual(len(RECUSADOS_HOJE), 32)
        for rotulo, modelo in RECUSADOS_HOJE.items():
            with self.subTest(ataque=rotulo):
                r = self.conformidade(modelo.replace(CARGA, P).replace("{{", "{").replace("}}", "}"))
                self.assertEqual(r.returncode, 2, f"{rotulo} liberado\n{r.stderr}")

    def test_legitimos_seguem_livres_e_a_sentinela_nao_roda(self):
        for modelo in LEGITIMOS:
            with self.subTest(modelo=modelo):
                r = self.conformidade(trocar(modelo, CARGA, P))
                self.assertEqual(r.returncode, 0, f"recusado: {modelo!r}\n{r.stderr}")
                self.assertFalse(self.roda_a_sentinela(modelo), f"o bash rodou a carga de {modelo!r}")


def carregar_hook():
    """O módulo do hook, importado da pasta dele (os `import` irmãos), sem rodar o `main`."""
    import importlib.util
    sys.path.insert(0, str(HOOK.parent))
    try:
        spec = importlib.util.spec_from_file_location("conformidade_releitura_aspas", HOOK)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
    finally:
        sys.path.remove(str(HOOK.parent))
    return modulo


class TrocaDasAspasDeFora(unittest.TestCase):
    """E1.1853: cada ramo de `aspas_de_fora_literais` pela saída exata; cada caso mata os mutantes RA10 a RA26
    (tests/mutantes/v049-hook-releitura-aspas-2.json e -3.json)."""

    @classmethod
    def setUpClass(cls):
        cls.troca = staticmethod(carregar_hook().aspas_de_fora_literais)

    def confere(self, palavra, esperado):
        self.assertEqual(self.troca(palavra), esperado, f"palavra {palavra!r}")

    def test_aspa_de_fora_vira_sublinhado_ate_o_ultimo_caractere(self):
        self.confere("x'", "x_")

    def test_aspa_dupla_de_fora_vira_sublinhado(self):
        self.confere('"$(a)"', "_$(a)_")

    def test_aspa_simples_dentro_do_cifrao_fica_como_escrita(self):
        self.confere("$('a')", "$('a')")

    def test_cifrao_entre_aspas_simples_de_dentro_nao_abre_outro(self):
        self.confere("$(echo '$(x')'", "$(echo '$(x')_")

    def test_aspa_simples_de_dentro_fecha_e_o_parentese_fecha_o_cifrao(self):
        self.confere("$('a')'", "$('a')_")

    def test_parentese_entre_aspas_duplas_de_dentro_nao_fecha(self):
        self.confere('$(")\'")\'', '$(")\'")_')

    def test_barra_entre_aspas_duplas_de_dentro_escapa_a_aspa(self):
        self.confere('$("\\")\'")\'', '$("\\")\'")_')

    def test_so_a_mesma_aspa_fecha_a_aspa_simples_de_dentro(self):
        self.confere("$('a)')'", "$('a)')_")

    def test_aspa_simples_entre_aspas_duplas_de_dentro_e_literal(self):
        self.confere('$("\'")\'', '$("\'")_')

    def test_parentese_de_dentro_conta_a_profundidade(self):
        self.confere("$(a)'", "$(a)_")


if __name__ == "__main__":
    unittest.main()
