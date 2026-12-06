---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-classe-antes-do-main
commit: 5a69dc0b546df58498fceb15703f564ca66b386e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (E1.730, PR 1282)

Gatilhos: teste de controle mexido (tests/test_catraca.py; classe C pelo forge-check pr).

## Resumo
Diff 3f1c3735..5a69dc0b: em 8 arquivos `tests/test_*.py` (atualizar, catraca, clareza, forge, hooks, modelos_projeto, novo_projeto, sempre_atual) só o bloco `if __name__ == "__main__": unittest.main()` sai do meio e vai ao fim; entra `tests/test_main_por_ultimo.py` e o fragmento do changelog. Nenhum teste de controle foi desligado, pulado ou enfraquecido.

- Só move: as linhas `+`/`-` do diff nesses 8 arquivos são exatamente 8 pares do bloco (2 linhas cada) e 16 linhas em branco de cada lado; nenhuma asserção, classe ou constante muda.
- Nada de `skip`, `expectedFailure` nem variável de ambiente entra no diff (grep sem ocorrência).
- As classes de baixo agora rodam na execução direta: na base, `python3 tests/test_clareza.py -v` não roda `VersaoNomeada` (0 ocorrências); no head, roda os 2 testes dela (9 testes, OK). Na base, o `depois_do_main` do teste novo acusa em tests/test_catraca.py as classes `ExcecaoDoAcrescimoNaAdr`, `RotuladosDaLeva`, `ListaDaMain`, `EsperaNaoEVermelho`, `EsperaDoRotuloSoComAApiRespondendo`, entre outras; no head, nenhuma.
- Pela descoberta da suíte (o que o CI roda) a mudança é neutra: o módulo inteiro é carregado em qualquer posição do bloco, então nenhum teste sai da contagem.
- Teste novo: 3 testes OK localmente; tem piso de 100 arquivos contra glob vazio e auto-teste de positivo e negativo; só lê arquivos, sem rede nem escrita.
- CI do PR 1282 no head d2e0de80 (5a69dc0b + só o parecer de code review em docs/reviews/): todos os checks de suíte, bateria, catraca e instalação verdes; o único pendente é `bateria (espera parecer)`, que espera este parecer.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git diff, a stack local (unittest e ast da biblioteca padrão), gh. Sem varredura de segredos nem de dependências: o diff não toca dependência nem configuração.
