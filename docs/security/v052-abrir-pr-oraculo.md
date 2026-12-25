---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-oraculo
commit: 77777175036280ed620215399d86d2d36a3b203d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052 (E900.145, PR 1751, oráculo fora do brief na abertura do PR, head 77777175)

Gatilhos: controle do fluxo de PR (`bin/forge-abrir-pr`, conferência do diff contra o brief selado).

## Resumo
Com `--brief`, o oráculo `tests/test_oraculo_*.py` sai da lista dos sempre aceitos e só entra no PR se o brief o declara. Aprovado, sem achado.

- afrouxamento real: não. A mudança só tira nomes do conjunto aceito (`bin/forge-abrir-pr:167`); em todas as sondas, o que a develop recusava o head também recusa.

## Respostas do brief
1. **Oráculo fora do brief.** Novo, alterado, removido, renomeado (na origem e no destino), trocado por link, só com o modo mudado ou em subpasta: todos viram falta `brief:`. Pela linha de comando, a remoção sai com 1 e o `gh` falso não é chamado.
2. **Regra da entrega.** O nome barrado é o mesmo de `bin/forge-check:13241`, e o declarado sai da mesma função (`escopo_declarado`). Nas sondas, a abertura e o cálculo de escopo do `forge-check` deram a mesma resposta para cada nome de oráculo, com o brief que o declara pelo caminho, por pasta, por padrão ou pelo módulo da prova, e com o que não o declara.
3. **Develop contra head.** Nenhum arquivo antes recusado passou a ser aceito. Os outros testes seguem aceitos, inclusive o de nome parecido (`tests/test_oraculos.py`).
4. **Sem `--brief`.** Nada mudou: a função alterada só é chamada com o brief, e a sonda sem ele abre o rascunho no `gh` falso com o oráculo no diff.

## Provas
- Sondas: 11 casos em repositórios descartáveis, com o `gh` falso dos testes; nenhum PR real foi criado.
- Testes do diff: `tests.test_forge_abrir_pr`, classes `ArquivosDoBrief` e `ForaDoBriefDireto`, 13 testes, OK.
- Mutação no CI do head: as specs `tests/mutantes/v052-abrir-pr-oraculo.json` e `tests/mutantes/v048-abrir-pr-arquivos.json` passaram, no passo que reprova mutante sobrevivente. A spec realinhada mantém a mesma guarda e o mesmo teste.
- Suíte: verde no CI do head; não foi rodada aqui.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e das duas funções de escopo, sondas locais e os checks do PR 1751.
