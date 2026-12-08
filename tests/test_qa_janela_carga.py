"""SUG-JANELA-DE-CARGA-QA (v049 E1.984, lote I2): na seção ## E2E da skill de QA, o parecer de
velocidade ou de E2E registra a carga do início e do fim da rodada, lida pela pressão de CPU do
cgroup (cpu.pressure ou, sem PSI no kernel, cpu.stat), não pelo /proc/loadavg; sem essa janela,
sai inconclusivo.

Só texto: a prova é de leitura. A medida pela ferramenta é o cartão de código, que segue aberto."""
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SKILL = RAIZ / "skills" / "qa-testing" / "SKILL.md"
TITULO = "## E2E"
EXIGIDAS = ("carga", "início", "fim", "inconclusivo")
ROTULO_ANTERIOR = "**Teste que não rodou não aprova:**"
PROMESSA_DE_FERRAMENTA = ("forge-check", "forge ritmo")


def secao(texto, titulo=TITULO):
    """O trecho do título até a próxima seção `## ` (ou o fim); vazio se o título não existe."""
    linhas = texto.splitlines()
    if titulo not in linhas:
        return ""
    inicio = linhas.index(titulo) + 1
    fim = next((i for i in range(inicio, len(linhas)) if linhas[i].startswith("## ")), len(linhas))
    return "\n".join(linhas[inicio:fim])


def itens(trecho):
    """Os itens de lista do trecho: cada um começa em `- ` e vai até o próximo `- ` (continuação inclusa)."""
    blocos = []
    for linha in trecho.splitlines():
        if linha.startswith("- "):
            blocos.append(linha)
        elif blocos and linha.strip():
            blocos[-1] += "\n" + linha
    return blocos


def item_da_janela(trecho):
    """O primeiro item que reúne as quatro palavras exigidas; vazio se nenhum reúne."""
    return next((i for i in itens(trecho) if all(p in i.lower() for p in EXIGIDAS)), "")


def faltas(item):
    """O que o item da janela não cumpre (vazio quando cumpre tudo)."""
    baixo = item.lower()
    erros = [f"falta {p!r}" for p in EXIGIDAS if p not in baixo]
    if "cpu.pressure" not in baixo:
        erros.append("falta cpu.pressure")
    if "cpu.stat" not in baixo:  # volta 1, A1: sem PSI no kernel, o cpu.pressure não existe
        erros.append("falta cpu.stat")
    if "/proc/loadavg" in baixo and "não vale" not in baixo:
        erros.append("manda ler o /proc/loadavg")
    if "/proc/loadavg" not in baixo:
        erros.append("não diz que o /proc/loadavg não vale")
    erros += [f"promete ferramenta {f!r}" for f in PROMESSA_DE_FERRAMENTA if f in baixo]
    return erros


class JanelaDeCarga(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trecho = secao(SKILL.read_text(encoding="utf-8"))
        cls.item = item_da_janela(cls.trecho)

    def test_secao_existe(self):
        self.assertTrue(self.trecho.strip(), f"{TITULO} sumiu de {SKILL}")

    def test_quatro_palavras_no_mesmo_item(self):  # ataques 1 e 3
        self.assertTrue(self.item, f"nenhum item de {TITULO} reúne {EXIGIDAS}")

    def test_item_cumpre_tudo(self):  # ataques 2 e 5
        self.assertEqual(faltas(self.item), [])

    def test_item_anterior_segue(self):  # ataque 4: só o rótulo, sem copiar a frase
        self.assertIn(ROTULO_ANTERIOR, self.trecho)
        self.assertNotIn(ROTULO_ANTERIOR, self.item, "o item novo se soma, não substitui o anterior")

    def test_linhas_ate_100_colunas(self):  # ataque 6: o teto linhas_longas não sobe
        self.assertEqual([linha for linha in self.item.splitlines() if len(linha) > 100], [])


class AtaquesNoTexto(unittest.TestCase):
    """Os ataques contra os auxiliares: texto sintético que deve reprovar."""

    BOM = ("- Velocidade e E2E: o parecer registra a carga do início e do fim da rodada pelo\n"
           "  `cpu.pressure` do cgroup, ou `cpu.stat` sem ele; o `/proc/loadavg` não vale.\n"
           "  Sem a janela, sai inconclusivo.")

    def test_bom_passa(self):
        self.assertEqual(faltas(item_da_janela(self.BOM)), [])

    def test_palavras_espalhadas_nao_valem(self):  # ataque 3
        texto = "- carga do início\n- fim da rodada\n- inconclusivo\n"
        self.assertEqual(item_da_janela(texto), "")

    def test_mandar_ler_o_loadavg_reprova(self):  # ataque 2
        item = "- Registre a carga do início e do fim pelo `/proc/loadavg` e `cpu.pressure`; senão inconclusivo."
        self.assertIn("manda ler o /proc/loadavg", faltas(item))

    def test_sem_cpu_pressure_reprova(self):  # ataque 2
        item = ("- Carga do início e do fim pelo `cpu.stat`; o `/proc/loadavg` não vale;"
                " sem ela, inconclusivo.")
        self.assertIn("falta cpu.pressure", faltas(item))

    # Sonda S1 do review 4a4617c, sem arquivo nos dois caminhos; o cpu.stat existe:
    # `ls /sys/fs/cgroup/cpu.pressure /proc/pressure` (kernel 6.12 uek, cgroup2)
    def test_sem_cpu_stat_reprova(self):  # volta 1, A1: host sem PSI fica sem fonte
        item = ("- Carga do início e do fim pelo `cpu.pressure`; o `/proc/loadavg` não vale;"
                " senão inconclusivo.")
        self.assertEqual(faltas(item), ["falta cpu.stat"])

    def test_prometer_ferramenta_reprova(self):  # ataque 5
        item = self.BOM + " O `forge-check` já mede."
        self.assertIn("promete ferramenta 'forge-check'", faltas(item))

    def test_corte_para_na_proxima_secao(self):
        texto = f"{TITULO}\n- a\n## Outra\n{self.BOM}\n"
        self.assertEqual(item_da_janela(secao(texto)), "")

    def test_sem_titulo_o_trecho_e_vazio(self):
        self.assertEqual(secao(self.BOM), "")


if __name__ == "__main__":
    unittest.main()
