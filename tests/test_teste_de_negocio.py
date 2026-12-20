"""DECISAO-NEGOCIO-1 (v049 E1.2502, cartão DECISAO-DE-NEGOCIO-SO-COM-DONO, passo 2): regra de negócio entrava no projeto como
recomendado ou cartão porque a marca `(negocio)` nunca era aplicada no parecer. A skill `kanban-scrum` traz o teste de negócio
de quatro perguntas por achado; os agentes de parecer o citam, e o Jarvis não despacha nem chama de "decisão do time" o item
marcado. Cada texto cai se o teste de negócio sumir."""
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
KANBAN = "skills/kanban-scrum/SKILL.md"
MARCA = "**Teste de negócio antes do cartão (`R-DECISAO`):**"
# As quatro perguntas (seção 5 de docs/kanban/decisao-de-negocio-passo1.md), uma por letra.
PERGUNTAS = ("(a) o que aparece na tela ou na API", "(b) quem vê o quê", "(c) dado pessoal",
             "(d) regra de cálculo, total, limiar ou supressão")
PARECERES = ("agents/security-engineer.md", "agents/tech-lead.md", "agents/qa-engineer.md", "agents/ux-designer.md")


def ler(rel):
    return (RAIZ / rel).read_text(encoding="utf-8")


def linha(rel, trecho):
    achadas = [l for l in ler(rel).splitlines() if trecho in l]
    if len(achadas) != 1:
        raise AssertionError(f"{rel}: {len(achadas)} linhas com {trecho!r} (precisa de uma)")
    return achadas[0]


class TesteDeNegocio(unittest.TestCase):
    def test_a_skill_traz_as_quatro_perguntas_no_achado_vira_cartao(self):
        secao = ler(KANBAN).split("**1. Achado vira cartão**", 1)[1].split("**2. Agrupamento**", 1)[0]
        self.assertIn(MARCA, secao)
        teste = linha(KANBAN, MARCA)
        self.assertEqual(len(PERGUNTAS), 4)
        for pergunta in PERGUNTAS:
            with self.subTest(pergunta=pergunta):
                self.assertIn(pergunta, teste)
        for trecho in ("o parecer responde, por achado e recomendado", "Sim ou dúvida: `(negocio)`, sem cartão nem brief",
                       "O Jarvis o leva ao dono como pergunta, uma por vez, com recomendação",
                       "Sem a linha `DECISÃO DO DONO`, não é despachado, juntado nem aceito como recomendado",
                       "\"Decisão do time\" sobre item com sim é `ERRO-JARVIS:`", "`Prevenção: sem trava possível`"):
            with self.subTest(trecho=trecho):
                self.assertIn(trecho, teste)

    def test_cada_agente_de_parecer_responde_ao_teste_por_achado(self):
        self.assertEqual(len(PARECERES), 4)
        for rel in PARECERES:
            with self.subTest(agente=rel):
                frase = linha(rel, "teste de negócio (`kanban-scrum`) por achado")
                self.assertIn("sim ou dúvida, `(negocio)`", frase)
                self.assertIn("sem cartão", frase)

    def test_o_devops_responde_ao_teste_por_achado(self):
        """E1.3012 (qa aa416b6 A1): o parecer de devops traz a mesma frase do teste de negócio por achado, com o
        Jarvis levando o `(negocio)` ao dono; cai se a frase sumir do agents/devops-engineer.md."""
        frase = linha("agents/devops-engineer.md", "teste de negócio (`kanban-scrum`) por achado")
        self.assertIn("sim ou dúvida, `(negocio)` ao dono pelo Jarvis", frase)
        self.assertIn("sem cartão", frase)

    def test_achado_de_seguranca_com_ataque_nao_vira_negocio(self):
        """E1.2510 A1 (R-SEGURANCA): o "sim" em (b) ou (c) não tira do portão o achado com caminho de ataque; ele segue
        bloqueante ou com aceite em docs/security/aceites/, e a DECISÃO DO DONO não substitui esse aceite."""
        ressalva = "caminho de ataque segue `R-SEGURANCA` (bloqueante ou aceite em `docs/security/aceites/`) e não vira `(negocio)`"
        self.assertIn(ressalva, linha(KANBAN, MARCA))
        frase = linha("agents/security-engineer.md", "teste de negócio (`kanban-scrum`) por achado")
        self.assertIn("com caminho de ataque, `R-SEGURANCA` (bloqueante ou aceite em `docs/security/aceites/`)", frase)

    def test_o_jarvis_espera_o_dono_e_le_o_teste_na_skill(self):
        """O núcleo do Jarvis não tem folga (orçamento e diretriz 25): ele traz o resumo, e a proibição de "decisão do time"
        fica na skill que ele lê antes de disparar ou mover cartão."""
        jarvis = ler("agents/jarvis.md")
        self.assertIn("O `(negocio)` espera a `DECISÃO DO DONO` (`R-DECISAO`).", jarvis)
        self.assertIn("e `${CLAUDE_PLUGIN_ROOT}/skills/kanban-scrum/SKILL.md`.", linha("agents/jarvis.md", "Antes de disparar, esperar ou mover cartão"))


if __name__ == "__main__":
    unittest.main()
