---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-qa-mock-contrato
commit: 6e4c74c70f1bc53262fb8c911e0c3ee7b7e6841b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (PR 1316, mock do consumidor com contrato mudado, E1.948)

Primeira rodada, diff inteiro contra a `develop` (Base-sha 436483d2) no head 6e4c74c7; depois dele, na branch, só os commits dos pareceres de review (833e22da) e de QA (dcadd6e2), fora do código.

Gatilhos: mapa de seleção de testes do Forge (`bin/forge-testes`, controle que decide o que roda no envio).

## O que conferi
- Critério não afrouxa: `skills/qa-testing/SKILL.md:91-92` é a frase antiga palavra por palavra, só quebrada em duas linhas (quebra branda do Markdown, mesmo parágrafo, mesmo sentido); `:93-94` só acrescenta exigência. `tests/config.json` não foi tocado, então o teto `linhas_longas` não mudou; as invariantes da skill não estão na seção mexida.
- Mapa: `bin/forge-testes:388-391`, `:625` e `:741` usam a primeira regra que casa. A regra nova (`:278`) dá `CONTEUDO + test_comando_pronto + test_qa_mock_contrato`, superconjunto do que a regra de grupo (`:279`) dava ao mesmo arquivo; os outros arquivos de `skills/qa-testing/` seguem na regra de grupo. Nenhum módulo sai do plano.
- Teste novo `tests/test_qa_mock_contrato.py`: só leitura de arquivo do repositório e textos literais; sem rede, subprocesso nem escrita.
- Rodei, um por vez, `FORGE_SUITE_PROCS=1`, `python3 -m unittest`: `tests.test_qa_mock_contrato` (8 OK), `tests.test_comando_pronto` (3 OK), `tests.test_testes_tocados` (219 OK, 1 pulado, já existente).
- CI do PR no head dcadd6e2 (mesmo código de 6e4c74c7): suíte 10/10, instalação, verificações longas e catraca `pass`.
- ci: dcadd6e24b23c1a0e03639ad229b1e72ee022545 verde

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varredores de segredo, de workflow e de dependências não rodados: o delta não toca workflow, dependência nem segredo. Revisão estática e testes locais.

## Parecer
Aprovado no head 6e4c74c7, sem achado: o critério só ganha exigência e a regra nova do mapa não tira módulo.
