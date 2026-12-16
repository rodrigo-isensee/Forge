---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-textos
commit: c5275823ab4f2d598e0f0673917fd6190e3f8c21
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049, decisão de negócio só com o dono, corte 1 (PR 1505), revalidação

Etapa E1.2316. Revalidação só do delta da volta E1.2300 (H3). A instância que revisa não é a autora. Delta lido: `forge-check parecer delta docs/reviews/v049-decisao-negocio-textos.md`, intervalo b51062d3..c5275823, domínio código e testes, com 5 arquivos: `docs/regras/R-REVIEW.md`, `docs/regras/R-SEGURANCA.md`, `skills/briefs-e-conferencia/autor-ate-o-merge.md`, `tests/evals/test_erros_por_papel.py` e `tests/test_achado_teto_doc.py`. Nada fora do delta foi relido.

## Sondas

## Parecer
Aprovado. Os três achados da 1.ª rodada estão resolvidos, os cortes de texto não mudam o sentido e o delta não traz bloqueante novo.

- **A1 (bloqueante, resolvido):** `R-REVIEW.md:15` agora prende o merge só quando o diff traz a mudança de negócio sem decisão do dono, como pede o desenho (3.2). O eval (`test_erros_por_papel.py:284-285`) fixa a condição na mesma linha do `(negocio)`. Esse caso também cobre o A3 do QA. Mutante à mão: voltei a frase antiga numa cópia e o eval falhou (`FAILED (failures=1, expected failures=3)`). Depois restaurei o arquivo.
- **A2 (recomendado, resolvido, A1 da segurança):** `R-SEGURANCA.md:15` limita a classe `(negocio)` à sugestão de privacidade sem ataque e cita `R-REVIEW`. O eval (`:319`) fixa o texto novo. Mutante à mão: com o texto antigo, o eval falha.
- **A3 (recomendado, resolvido, A4 do QA):** `autor-ate-o-merge.md:10` não diz mais para onde vai o recomendado de review e de QA, e cita `R-REVIEW` (META85). A chave em `CARTAO` acompanhou, e o `assertNotIn` novo (`test_achado_teto_doc.py:81`) impede a frase antiga de voltar.
- **Cortes para caber no orçamento:** foram quatro, e nenhum muda o que a regra exige.
  - `R-REVIEW.md:12`: "no fim da implementação" virou "no fim". "Uma vez, juntos" já diz o momento.
  - `R-SEGURANCA.md:11`: saiu o "também" da classe C.
  - `R-SEGURANCA.md:15`: "quando é" virou "ou é".
  - `R-SEGURANCA.md:15`: saiu a marca de origem "(dono, 28/11)" do `não explorável:`. A regra fica igual, e a decisão continua no pedido e no passo 6 do Jarvis.
  - Nenhum invariante caiu: das 10 partes da suíte no CI, só a 3/10 está vermelha, pela causa descrita abaixo.
- **QA A2 (parecer anterior copiava a lista de `R-DECISAO`):** este parecer cita a regra só pelo ID. Rodei `AntiDuplicacao.test_regra_so_na_fonte` sobre este arquivo antes do envio.
- **Testes do delta, rodados à mão:** `python3 -I tests/evals/test_erros_por_papel.py` deu `OK (expected failures=3)`. `python3 -I tests/test_achado_teto_doc.py` deu `OK`. Não rodei a suíte inteira, que roda no CI.
- **Catraca:** está vermelha por dois motivos. O primeiro é o teste renomeado na 1.ª rodada, que pede o rótulo `afrouxa-regra` do dono. O segundo são os dois valores esperados já conferidos no parecer anterior. Nenhum dos dois vem do delta.
- **CI do Revisar-sha:** todos os checks estão verdes, menos a `suíte (python 3.12, parte 3/10)`. O único teste que falha nela é `AntiDuplicacao.test_regra_so_na_fonte` sobre `docs/reviews/v049-decisao-negocio-textos.md`, o parecer anterior, que este substitui. A prova verde vem do descendente que só toca pareceres (G3.7), na linha abaixo.

- ci: c5275823ab4f2d598e0f0673917fd6190e3f8c21 verde via 0004a263a26866edda40dae9eb0bf5c416252e92
No descendente 0004a263, que só muda este parecer, todos os checks estão verdes, a parte 3/10 inclusa. Ficam de fora a `catraca` e a `catraca (conferência)`, que esperam o rótulo do dono, e a `bateria (espera parecer)`, que espera os pareceres.
