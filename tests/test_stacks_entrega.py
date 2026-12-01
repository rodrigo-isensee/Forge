"""BP15 P5 (v048 E14.1201): cada stack diz, em `## Entrega` do `pronto.md`, a pasta do preview, como ler flag e como
emitir o evento de uso, sem serviço hospedado como padrão (R-CUSTO, desenho bp15-entrega-de-produto, "Stacks (P5)")."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
STACKS = RAIZ / "stacks"
TETO_LINHAS = 5
# Campos permitidos do evento (templates/projeto/docs/devops/uso.md, "Campos permitidos").
CAMPOS_USO = ("evento", "funcao", "resultado", "duracao", "versao", "dia")
# rótulo da linha -> trechos que ela precisa ter
LINHAS = {
    "Preview": ("PREVIEW_PASTA",),
    # feature-flags.md:7: valor fora do esperado dá o padrão (A3 da segurança).
    "Flag": ("valor padrão", "valores esperados", "provedor local"),
    # uso.md:28: log próprio, sem a hora do envelope e sem o id da requisição (A1 e A2 da segurança).
    "Uso": CAMPOS_USO + ("log próprio", "sem hora do envelope", "requisição", "nunca hospedado"),
}
# Serviço hospedado de flag, telemetria ou analítica citado sem endereço (A1 do QA): não entra na seção.
HOSPEDADOS = ("launchdarkly", "datadog", "new relic", "honeycomb", "sentry", "posthog", "mixpanel", "amplitude",
              "grafana cloud", "vercel", "netlify")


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
    minusculo = corpo.lower()
    erros += [f"serviço hospedado '{h}' na seção" for h in HOSPEDADOS if h in minusculo]
    for rotulo, trechos in LINHAS.items():
        achadas = [ln for ln in linhas if ln.startswith(f"- {rotulo}:")]
        if len(achadas) != 1:
            erros.append(f"linha '- {rotulo}:' {len(achadas)} vezes")
            continue
        erros += [f"'- {rotulo}:' sem '{t}'" for t in trechos if t not in achadas[0]]
    return erros


BOA = ("## Entrega\nIntro.\n- Preview: `PREVIEW_PASTA=x`.\n"
       "- Flag: aceita só os valores esperados, senão o valor padrão; provedor local.\n"
       "- Uso: evento, funcao, resultado, duracao, versao, dia; num log próprio, sem hora do envelope e sem o id da "
       "requisição; exportador local, nunca hospedado por padrão.\n\n## Outra\n")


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

    def test_no_teto_passa(self):
        """Fronteira (A2 do QA): exatamente 5 linhas úteis passam; baixar o teto para 4 reprova este caso."""
        self.assertEqual(problemas(BOA.replace("Intro.\n", "Intro.\nMais.\n")), [])

    def test_acima_do_teto_reprova(self):
        self.assertIn("6 linhas, teto 5", problemas(BOA.replace("Intro.\n", "Intro.\nMais.\nOutra.\n")))

    def test_endereco_de_servico_reprova(self):
        self.assertIn("endereço de serviço na seção", problemas(BOA.replace("Intro.", "Veja https://exemplo.invalid")))

    def test_servico_hospedado_sem_endereco_reprova(self):
        self.assertIn("serviço hospedado 'datadog' na seção", problemas(BOA.replace("Intro.", "Envie ao Datadog.")))

    def test_linha_faltando_reprova(self):
        self.assertIn("linha '- Flag:' 0 vezes", problemas(BOA.replace("- Flag:", "- Chave:")))

    def test_linha_repetida_reprova(self):
        self.assertIn("linha '- Uso:' 2 vezes", problemas(BOA.replace("Intro.", "- Uso: de novo")))

    def test_hospedado_como_padrao_reprova(self):
        self.assertIn("'- Uso:' sem 'nunca hospedado'", problemas(BOA.replace("nunca hospedado", "hospedado")))

    def test_uso_pelo_logger_da_stack_reprova(self):
        self.assertIn("'- Uso:' sem 'log próprio'", problemas(BOA.replace("num log próprio", "pelo logger")))

    def test_uso_com_hora_do_envelope_reprova(self):
        self.assertIn("'- Uso:' sem 'sem hora do envelope'", problemas(BOA.replace("sem hora do envelope", "com hora")))

    def test_uso_sem_falar_da_requisicao_reprova(self):
        self.assertIn("'- Uso:' sem 'requisição'", problemas(BOA.replace(" e sem o id da requisição", "")))

    def test_uso_sem_campo_permitido_reprova(self):
        for campo in CAMPOS_USO:
            with self.subTest(campo=campo):
                sem_campo = BOA.replace(f" {campo},", " x,").replace(f" {campo};", " x;")
                self.assertIn(f"'- Uso:' sem '{campo}'", problemas(sem_campo))

    def test_flag_sem_valor_padrao_reprova(self):
        self.assertIn("'- Flag:' sem 'valor padrão'", problemas(BOA.replace("valor padrão", "valor")))

    def test_flag_sem_valores_esperados_reprova(self):
        texto = BOA.replace("aceita só os valores esperados, senão", "lê")
        self.assertIn("'- Flag:' sem 'valores esperados'", problemas(texto))

    def test_flag_sem_provedor_local_reprova(self):
        self.assertIn("'- Flag:' sem 'provedor local'", problemas(BOA.replace("provedor local", "provedor")))

    def test_preview_sem_a_variavel_reprova(self):
        self.assertIn("'- Preview:' sem 'PREVIEW_PASTA'", problemas(BOA.replace("PREVIEW_PASTA=x", "x")))


if __name__ == "__main__":
    unittest.main()
