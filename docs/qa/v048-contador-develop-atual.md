---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-contador-develop-atual
commit: c82fac2c2cfc774255550f58ddfcc6af76e67b57
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: contador pela develop do GitHub (v048 E14.1, cartão E14.4)

Domínio do QA aprovado no head c82fac2c. CI do PR #973 ainda pendente quando li (bateria, catraca, instalação em `pending`): a linha `- ci:` não pôde ser gravada e o `forge-check pr` recusa o aprovado até o CI do `Revisar-sha` fechar verde; o tech-lead confere antes do merge (PARECER-LE-O-CI).

## Achados
- A1 (recomendado) bin/forge_estado.py:166 · o corte do motivo foi de 120 para 160 caracteres e nenhum teste o guarda: trocar `[:160]` por `[:120]` mantém os 25 testes de test_forge_status_estado verdes (mutante vivo, rodado à mão). Pôr no teste do motivo uma mensagem maior que 120.

## Critério → teste → resultado
O pedido não traz `CA-n`; as obrigações vêm do brief (E14.1).
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem --ref lê a develop do origin, mesmo com origin/develop local velha, e diz de onde leu | DevelopDoOrigin.test_origin_develop_atrasada_conta_pela_do_origin | ref local atrasada (1 contra 3) | passou; vermelho na base |
| Commit já presente não busca nada | DevelopDoOrigin.test_commit_ja_presente_conta_sem_fetch | ref local intacta | passou; vermelho |
| Origin ilegível ou sem develop: falha clara, sem número, com saída por --ref | test_origin_ilegivel_e_erro_claro, test_origin_sem_develop_e_erro_claro | rc 2, stdout vazio | passou; vermelho |
| Fetch que falha: erro com o sha do origin | test_fetch_que_falha_e_erro_claro | commit ausente | passou; vermelho |
| Sem origin: develop local, ou erro sem develop | test_sem_origin_nem_develop_e_erro, LinhaDaVersao (valores trocados) | sem remoto | passou; vermelho |
| Com --ref a linha não muda | LinhaDaVersao.test_com_ref_nao_diz_a_fonte | formato antigo | passou; não prova na base (comportamento preservado, esperado) |
| Status mostra o motivo do contador e o teto do tempo | Contador.test_falha_do_contador_chega_com_o_motivo, test_contador_lento_nao_verificavel | timeout | passou; o primeiro não prova na base (ver A1) |

Valores esperados trocados nos testes antigos: conferi um a um no diff; só ganharam o sufixo ` (develop local, sem origin)`, sem afrouxar asserção (sete deles caem na base, provados).

## Cenários e resultado real
- `python3 -m unittest tests.test_forge_contador tests.test_forge_status_estado`: 58 testes, OK.
- `bin/forge-testes --vermelho 9479650b4b822b68656adaf20a714cf66e416ed7 --modulos test_forge_contador,test_forge_status_estado`: `vermelho: base=9479650b4b82 head=c82fac2c2cfc`; `test_origin_develop_atrasada_conta_pela_do_origin · H=ok · B=falha · prova (asserção)`; 18 provam por asserção, 40 não provam (herdados); os seis de DevelopDoOrigin provam.
- `bin/forge-mutante --cobertura --base 9479650b…`: toda condição mudada de forge-contador coberta (linhas 31, 36, 37, 44, 151, 154); as três specs antigas editadas conferem com a fonte nova.
- `bin/forge-mutante tests/mutantes/v048-contador-develop-atual.json tests/mutantes/v048-contador-develop-atual-2.json --processos 3`: `pedido=v048-contador-develop-atual rev=c82fac2c2cfc`; M1 a M11 todos `morreu` (11 de 11).
- Mutante extra à mão: `[:160]` para `[:120]` em forge_estado.py sobrevive (A1).
- Sem E2E nem acessibilidade: ferramenta de linha de comando, sem tela.
