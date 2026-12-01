"""BP15 P5 (v048 E14.1201): cada stack diz, em `## Entrega` do `pronto.md`, a pasta do preview, como ler flag e como
emitir o evento de uso, sem serviço hospedado como padrão (R-CUSTO, desenho bp15-entrega-de-produto, "Stacks (P5)")."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
STACKS = RAIZ / "stacks"
TETO_LINHAS = 5
# rótulo da linha -> trechos que ela precisa ter
LINHAS = {
    "Preview": ("PREVIEW_PASTA",),
    "Flag": ("valor padrão", "provedor local"),
    "Uso": ("uso", "nunca hospedado"),
}


def secao_entrega(texto):
    """Corpo da seção `## Entrega` (até o próximo `## `), ou None sem a seção."""
    achado = re.search(r"(?ms)^## Entrega[ \t]*\n(.*?)(?=^## |\Z)", texto)
    return None if achado is None else achado.group(1)


def problemas(texto):
    corpo = secao_entrega(texto)
    if corpo is None:
        return ["sem a seção ## Entrega"]
    erros = []
    if len(re.findall(r"(?m)^## Entrega[ \t]*$", texto)) > 1:
        erros.append("## Entrega repetida")
    linhas = [ln for ln in corpo.splitlines() if ln.strip()]
    if len(linhas) > TETO_LINHAS:
        erros.append(f"{len(linhas)} linhas, teto {TETO_LINHAS}")
    if re.search(r"https?://", corpo):
        erros.append("endereço de serviço na seção")
    for rotulo, trechos in LINHAS.items():
        achadas = [ln for ln in linhas if ln.startswith(f"- {rotulo}:")]
        if len(achadas) != 1:
            erros.append(f"linha '- {rotulo}:' {len(achadas)} vezes")
            continue
        erros += [f"'- {rotulo}:' sem '{t}'" for t in trechos if t not in achadas[0]]
    return erros


BOA = ("## Entrega\nIntro.\n- Preview: `PREVIEW_PASTA=x`.\n- Flag: devolve o valor padrão; provedor local.\n"
       "- Uso: evento uso, exportador local, nunca hospedado por padrão.\n\n## Outra\n")


class StacksEntrega(unittest.TestCase):
    def test_toda_stack_tem_entrega_com_as_tres_linhas(self):
        pacotes = sorted(p for p in STACKS.iterdir() if p.is_dir())
        self.assertGreaterEqual(len(pacotes), 2, "esperadas ao menos as stacks node-react e python")
        for pacote in pacotes:
            with self.subTest(stack=pacote.name):
                self.assertEqual(problemas((pacote / "pronto.md").read_text(encoding="utf-8")), [])

    def test_modelo_bom_passa(self):
        self.assertEqual(problemas(BOA), [])

    def test_sem_secao_reprova(self):
        self.assertEqual(problemas(BOA.replace("## Entrega", "## Outra coisa")), ["sem a seção ## Entrega"])

    def test_secao_repetida_reprova(self):
        self.assertIn("## Entrega repetida", problemas(BOA + BOA))

    def test_acima_do_teto_reprova(self):
        self.assertIn("6 linhas, teto 5", problemas(BOA.replace("Intro.\n", "Intro.\nMais.\nOutra.\n")))

    def test_endereco_de_servico_reprova(self):
        self.assertIn("endereço de serviço na seção", problemas(BOA.replace("Intro.", "Veja https://exemplo.invalid")))

    def test_linha_faltando_reprova(self):
        self.assertIn("linha '- Flag:' 0 vezes", problemas(BOA.replace("- Flag:", "- Chave:")))

    def test_linha_repetida_reprova(self):
        self.assertIn("linha '- Uso:' 2 vezes", problemas(BOA.replace("Intro.", "- Uso: de novo")))

    def test_hospedado_como_padrao_reprova(self):
        self.assertIn("'- Uso:' sem 'nunca hospedado'", problemas(BOA.replace("nunca hospedado", "hospedado")))

    def test_flag_sem_valor_padrao_reprova(self):
        self.assertIn("'- Flag:' sem 'valor padrão'", problemas(BOA.replace("valor padrão", "valor")))

    def test_preview_sem_a_variavel_reprova(self):
        self.assertIn("'- Preview:' sem 'PREVIEW_PASTA'", problemas(BOA.replace("PREVIEW_PASTA=x", "x")))


if __name__ == "__main__":
    unittest.main()
