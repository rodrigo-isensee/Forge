---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-quem-grava-texto
commit: e5f4a67868c80ad1fc5ed4c017c374221537c743
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (PR 1539, revalidação da volta E1.2420, E1.2426)

Volta por delta sobre o parecer anterior (add4c2d6, E1.2419, no git). Pergunta da etapa: o A1 ("desde o parecer") voltou e nada foi afrouxado? Resposta: sim, voltou, e nada foi afrouxado.

## Gatilhos
Gatilhos: controles do Forge (texto dos agentes de portão)

## Delta lido
`forge-check parecer delta docs/security/v049-parecer-quem-grava-texto.md`, intervalo `add4c2d6..e5f4a678`. No domínio: `agents/qa-engineer.md`, `agents/security-engineer.md`, `tests/test_parecer_quem_grava_texto.py`; fora: `tests/mutantes/v049-parecer-quem-grava-texto.json`, lido mesmo assim porque prende a guarda.
- `agents/security-engineer.md:18`: volta "(o diff do seu domínio desde o parecer)". A âncora do delta volta ao texto.
- `agents/security-engineer.md:17` e `agents/qa-engineer.md:20`: "o conflito com a delegação vai" passa a "o conflito vai". Não afrouxa: o conflito fica definido pela marca da própria linha ("Brief e delegação divergem"), a precedência do brief selado continua igual e o "sem adivinhar" se mantém. Nenhum ramo deixa o agente escolher a instrução mais frouxa.
- `agents/qa-engineer.md`: "contrato da API não coberto" e "reporta, indica o dono". Mudam o alcance da automação e a forma de reportar, e nenhum dos dois toca controle de segurança. "Não declara seguro", proibição de `skip`, casos de abuso e oráculo EXT-1 continuam lá.
- Teste novo `EncurtarSemMudarOSentido` prende os três trechos à linha da instrução que cada um limita, com uma linha por marca. Os mutantes M3, M4 e M5 da spec revertem cada trecho. O M4 cobre o A1. Rodei o teste aqui no e5f4a678: 3 testes, OK.

## Achados anteriores
- A1 (recomendado, `agents/security-engineer.md:18`): corrigido no e5f4a678 e preso pelo teste e pelo mutante M4.

## Provas
- CI do Revisar-sha (run 49657713415, headSha e5f4a678, conclusion success): bateria (passos, verificações longas, pareceres), suíte 10/10, instalação, mutação (specs do diff, incluindo esta spec) e catraca estão `pass`. Os jobs de push na develop foram pulados. Só `bateria (espera parecer)` ficou pendente, à espera do parecer.
- `python3 -E -s -m unittest tests.test_parecer_quem_grava_texto`: `Ran 3 tests ... OK`.
- ci: e5f4a67868c80ad1fc5ed4c017c374221537c743 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Esta volta foi só leitura de texto e do diff. As varreduras de segredo e de dependência não se aplicam, porque o diff não tem dependência nem segredo.
