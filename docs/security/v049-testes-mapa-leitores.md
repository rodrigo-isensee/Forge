---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-testes-mapa-leitores
commit: cab1ead923ca0ecbf68ca5882f8f58a3c68a1e6c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049-testes-mapa-leitores (E1.1337, PR 1383)

Diff `6fd94d03..cab1ead9`: `bin/forge-testes` (`LIDO_POR_PARTES`, `leem_o_caminho`, `pedacos_dos_literais` e as duas chamadas no plano dirigido e no afetado), a classe `LeitoresSemLista` em `tests/test_testes_tocados.py`, duas specs novas de mutantes, o `de`/`para` do M8 de `v047-mapa-testes.json` ajustado à linha nova e o fragmento do changelog. Sem workflow, dependência nem segredo.

## Gatilhos
Gatilhos: controle do Forge que decide o plano de testes do envio local (`.githooks/pre-push:585-603`, modo ENVIO-LEVE).

## Ataques
- **O plano pode encolher e deixar teste quebrado sem rodar no envio?** Não. A mudança só une módulos (`bin/forge-testes:410-411` e `:679`, `update`/`|=`); nada sai do MAPA, da convenção nem do fecho de imports. Caminho fora de `agents/` e `skills/` devolve vazio (`:579-580`). O CI segue rodando a suíte inteira (verde no head).
- **Texto de teste que o ast não lê esconde o leitor?** Não: `pedacos_dos_literais` devolve `None` em `SyntaxError`, `ValueError`, `RecursionError` e `MemoryError` (`:597-600`), e `None` põe o módulo no plano (`:587`, na dúvida entra). Provado por `test_quebrado` em `tests/test_testes_tocados.py:397`.
- **Entrada hostil (caminho do diff ou texto do teste) executa algo ou sai do repositório?** Não. O caminho vem de `caminhos_pedidos` (`:383-391`, `..` recusado) e só vira conjunto de partes; o texto só é lido por `ast.parse`, sem execução. Link simbólico em `tests/` fica fora (`:645`), e o pre-push chama a ferramenta com `python3 -I` e recusa link nela (`.githooks/pre-push:585-587`).
- **Custo:** `lru_cache` em `pedacos_dos_literais` (`:592`) e o filtro pelo nome antes do ast (`:584`) limitam a uma análise por texto; o texto é do próprio repositório. Sem caminho de ataque.
- **Falso negativo conhecido:** leitor que monta o nome do arquivo em tempo de execução, ou que o parte com `+` (`"agents/" + "qa.md"`, fixado fora em `tests/test_testes_tocados.py:401`), não entra pela regra nova; é anterior ao PR (o MAPA à mão continua) e o CI roda tudo. Não é vulnerabilidade.

Rodei `tests.test_testes_tocados.LeitoresSemLista` no cab1ead9: 3 testes OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do cab1ead9 todo verde (suíte 1-10, bateria, catraca, instalação, teto de pulados), fora o `bateria (espera parecer)`, que espera este parecer.
- ci: cab1ead923ca0ecbf68ca5882f8f58a3c68a1e6c verde

Ferramentas: leitura estática do diff e unittest local da classe nova. Sem varredura de segredo nem de dependência, porque o diff não traz segredo, dependência nem workflow.
