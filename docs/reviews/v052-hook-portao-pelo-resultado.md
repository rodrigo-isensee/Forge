---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-portao-pelo-resultado
commit: e1d7b3066d16792e0bfae38273d6b50f2637b7cd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: PR 2018, a trava decide pelo resultado da edição (v052 E900.1176)

Li o diff inteiro de `hooks/conformidade.py`, `docs/hooks.md`, do fragmento e dos três arquivos de teste contra a base 7c396915357fe4fa278d5a9c1d63d08b3e13b456, e a spec de mutação da linha de portão. A suíte e a mutação são as do CI.

## Achados
- A1 (recomendado) hooks/conformidade.py:1945 · a normalização da quebra de linha do arquivo, feita na linha 1866 para a linha de portão, não foi levada às outras duas guardas (1945 e 2058); reproduzido, igual na base, nada afrouxa. Sugestão: uma leitura só do arquivo para as três, em cartão próprio.

## Parecer
Aprovado, sem bloqueante.

**Só aperta contra a develop?** Sim, nos três consertos:

- Linha protegida (E900.1075): as duas leituras de antes ficam e entra uma terceira; basta uma recusar.
- Decisão do dono (E900.1076): a leitura nova só acrescenta uma saída de recusa antes do caminho antigo, que segue igual.
- Linha de portão (E900.1079): a conferência pelo texto da edição continua primeiro; a do resultado se soma a ela.

Comparei as guardas da base com as do head em 15.000 edições sorteadas, com semente fixa: nenhuma recusa da base sumiu, em nenhuma das três.

**Alguma edição comum passa a ser recusada?** Não encontrei. Na mesma comparação surgiram 349, 170 e 60 recusas novas (portão, protegida, decisão). Conferi cada uma com um modelo do editor escrito à parte do hook: em 274, 129 e 3 o texto gravado de fato forma ou altera a linha guardada; as outras 75, 41 e 57 são edições cujo trecho não está no arquivo, que o editor já rejeita. Recusa sem motivo no resultado: zero. Apagar o fim da linha logo acima de uma linha protegida passa a ser recusado, e com razão: o editor junta as duas linhas.

**Um PR só se justifica?** Sim. Os três usam a mesma função (`edicoes_em_ordem`), cada um parte do código do anterior e o comportamento é um só. São 68 linhas de código num arquivo, abaixo do teto de 150, com um commit, um arquivo de teste e uma spec por conserto.

**Custo:** num pedido sintético de 1,1 milhão de letras, as três guardas somadas levaram 0,22 s na edição com texto (0,28 s na base) e 0,41 s na de texto vazio (0,27 s na base). Aceitável.

**Teste rodado:** `tests.test_portao_pelo_resultado`, 4 testes, OK.

afrouxamento real: não. As conferências de antes continuam todas e as novas só acrescentam recusa; o rótulo é pedido só porque o PR toca arquivo de controle.

- ci: e1d7b3066d16792e0bfae38273d6b50f2637b7cd verde
