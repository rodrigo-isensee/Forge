"""GH-DICA-EVENT-LISTEN (v049 E1.932): a forma pronta de ler o estado de um PR sem a dica do `gh event listen`.

`gh pr view` e `gh pr create` imprimem no stderr uma dica de várias linhas sobre `gh event listen`; o
`skills/qa-testing/comandos.md` traz a leitura com `--json ... 2>/dev/null`, diz quais comandos a imprimem e não manda
calar o stderr do `gh pr create` (lá vêm o erro e o URL do PR). Texto puro: lê os arquivos com `Path.read_text`.
"""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COMANDOS = RAIZ / "skills" / "qa-testing" / "comandos.md"
ESPERAR = [RAIZ / "skills" / "esperar-estado" / "SKILL.md", RAIZ / "skills" / "esperar-estado" / "envio-longo.md"]
TITULO = "sem a dica"


def secao(texto, marca):
    """O trecho da seção `## ` cujo título contém `marca`, até a próxima `## `; '' se não houver."""
    m = re.search(r"^## [^\n]*" + re.escape(marca) + r"[^\n]*\n(.*?)(?=^## |\Z)", texto, re.M | re.S)
    return m.group(1) if m else ""


def problemas(item):
    """O que falta ou sobra no item; lista vazia quando ele está certo."""
    erros = []
    if not re.search(r"gh pr view <n> --json \S+ --jq \S+ 2>/dev/null", item):
        erros.append("sem a forma `gh pr view <n> --json <campos> --jq <expr> 2>/dev/null`")
    if "event listen" not in item:
        erros.append("não nomeia a dica do `gh event listen`")
    for trecho in re.findall(r"`([^`\n]*2>/dev/null[^`\n]*)`", item):
        if "--json" not in trecho:
            erros.append("`2>/dev/null` sem `--json`: " + trecho)
        if "gh pr create" in trecho:
            erros.append("cala o stderr do `gh pr create`: " + trecho)
    if "GH_" in item or "--no-hint" in item:
        erros.append("promete variável ou flag que desligue a dica")
    for comando in ("gh pr create", "gh pr checks", "gh pr list", "gh run list"):
        if comando not in item:
            erros.append("não diz se `" + comando + "` imprime a dica")
    if not re.search(r"\brc\b", item):
        erros.append("não diz que o erro real volta pelo rc")
    return erros


class ComandosGhDica(unittest.TestCase):
    def setUp(self):
        self.texto = COMANDOS.read_text(encoding="utf-8")
        self.item = secao(self.texto, TITULO)

    def test_item_traz_a_forma_e_nomeia_a_dica(self):
        self.assertTrue(self.item, "comandos.md sem a seção '## ... " + TITULO + "'")
        self.assertEqual(problemas(self.item), [])

    def test_reprova_item_que_cala_o_stderr_do_create(self):
        ruim = self.item + "\n- `gh pr create --draft --body-file <arq> 2>/dev/null`\n"
        self.assertTrue(any("gh pr create" in e for e in problemas(ruim)))

    def test_reprova_2_dev_null_sem_json(self):
        ruim = self.item + "\n- `gh pr view <n> 2>/dev/null`\n"
        self.assertTrue(any("sem `--json`" in e for e in problemas(ruim)))

    def test_reprova_flag_ou_variavel_inexistente(self):
        for extra in ("GH_NO_HINT=1", "--no-hint"):
            with self.subTest(extra=extra):
                self.assertTrue(any("promete" in e for e in problemas(self.item + "\n" + extra + "\n")))

    def test_reprova_item_sem_a_forma(self):
        self.assertTrue(problemas("Use `gh pr view <n>` e leia a dica do event listen.\n"))

    def test_secao_fora_do_titulo_nao_vale(self):
        self.assertEqual(secao("## Outra\n`gh pr view <n> --json state --jq .state 2>/dev/null`\n", TITULO), "")

    def test_lacos_do_esperar_estado_ja_redirecionam(self):
        chamadas = []
        for arq in ESPERAR:
            chamadas += re.findall(r"\$\(gh pr view[^)]*\)", arq.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(chamadas), 2)
        for chamada in chamadas:
            self.assertIn("2>/dev/null", chamada)

    def test_resto_do_comandos_intacto(self):
        for trecho in ("python3 -m unittest tests.test_x", "TMPDIR=$(mktemp -d) <comando>",
                       "## Um módulo de teste", "## Mutantes declarados", "## Simulação de merge"):
            self.assertIn(trecho, self.texto)


if __name__ == "__main__":
    unittest.main()
