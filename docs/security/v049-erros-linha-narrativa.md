---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-erros-linha-narrativa
commit: 37d172be9408aa3e97feb153cafa24073a90b96e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.873, PR 1300, revalidação)

Gatilhos: controle do Forge (`bin/forge_erros.py`, contagem de erros do time que a retro de erros precisa classificar antes do fechamento)

## Delta lido
`forge-check parecer delta` de d986de19..37d172be: no domínio, só `bin/forge_erros.py`. A marca conta quando abre o texto depois da hora ou abre uma frase (`. `, `; `, `(` ou uma segunda hora `hh:mm: `), sem `-` nem letra colada, com os trechos entre crases trocados por uma crase antes da busca (`bin/forge_erros.py:25`, `:26`, `:71`). As duas expressões são lineares, sem retrocesso aninhado, e a entrada continua presa ao teto de 1 MB por pedido.

## Achados anteriores
- A1 (bloqueante, d986de19): corrigido. O erro `v049@2026-12-05 19:50#0970d823` (v049.md:2042, classificado `base` em erros-0.49.1) volta a contar. A forma `. ERRO-JARVIS:` tem teste próprio e guardas no arquivo de mutantes do pedido (`tests/mutantes/v049-erros-linha-narrativa.json`). A forma da hora repetida, apontada pelo review, também foi coberta.

## Sondas
- S1 · erros_dos_pedidos('/root/.forge-contrib') na base 399f3d81, em d986de19 e no head 37d172be · espera: head com v049@2026-12-05 19:50#0970d823 e sem perder chave de d986de19 · obtido: 388, 147 e 335 chaves; v049 com 8, a das 19:50 inclusa; d986de19 menos head vazio

## Verificações
- Chaves classificadas nas retros: das 24, saem 4 (v049 23:38, 10:57, 11:26 e 14:00). As próprias retros registram as quatro como "menção, não erro" (erros-0.49.0:13, 14 e 17; erros-0.49.1:12). Nenhuma chave do head falta na base.
- Erro real que deixa de contar: nenhum dentro de uma janela de retro (a primeira janela é a de 0.48.6, que abre em 2026-12-01 07:25). Das 53 linhas que saem, as que registram erro real com outra forma (`, ERRO-JARVIS:`, `: ERRO-JARVIS`, `— ERRO-JARVIS`, `hh:mm ERRO-JARVIS` sem os dois-pontos, `AAAA-MM-DD ERRO-JARVIS`) são todas de 06/11 a 30/11, antes dessa janela. Não mudam nenhum `falta_na_retro`. O formato do erro novo é o do `LINHA_DE_ERRO`, que abre o texto depois da hora. Por isso não abro achado.
- Rodei um por vez os 3 testes novos de `tests/test_forge_erros.py` (`test_marca_que_abre_frase_depois_da_narracao_conta`, `test_hora_repetida_antes_da_marca_conta` e `test_marca_entre_crases_ou_colada_em_hifen_ou_letra_nao_conta`): os três deram OK.
- ci: run 47899466307 no 37d172be, todo verde, com instalação (e2e), bateria e suíte 1 a 10/10. A Catraca também passou (run 47899466199). Os commits depois do Revisar-sha (7be7b7e8 e 14159b27) só trazem os pareceres de review e QA, fora do domínio.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Só leitura local e a sonda S1, feita com a biblioteca padrão. O diff não traz credencial nem configuração, por isso não rodei varredura de segredos.
