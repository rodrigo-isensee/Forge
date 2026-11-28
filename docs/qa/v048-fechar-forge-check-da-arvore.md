---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-forge-check-da-arvore
commit: 6037cc12839f35df2152cb628472413986cd087f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: v048 (FECHAR-USA-FORGE-CHECK-DA-ARVORE, E14.109)

1ª rodada completa no head 6037cc12 (base 0885e4f8). Diff lido: `bin/forge-fechar` (+4), 5 testes, 3 mutantes, fragmento do changelog. Escopo: a escolha do forge-check fora do modo de teste e a linha `forge-check usado:`; a segurança do portão (blob, link) é do parecer de segurança, não deste.

- ci: 6037cc12839f35df2152cb628472413986cd087f verde

## Achados
- A1 (recomendado) tests/test_fechar_check_da_arvore.py:85 · sem teste para forge-fechar chamado por link e para o ao lado que é link (o parecer de segurança prova que ambos escapam da árvore); cada correção deles pede teste e mutante próprios.

## Critério → teste → resultado
Sem especificação de UX; as obrigações vêm do brief (E14.105).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| ao lado executável vale e vence o do PATH | test_com_o_forge_check_ao_lado_usa_o_dele_e_nao_o_do_path | arquivo executável | passou (vermelho na base) |
| ao lado sem permissão de execução cai no PATH | test_ao_lado_sem_permissao_de_execucao_usa_o_do_path | modo 0644 | passou (vermelho na base) |
| ao lado que é pasta cai no PATH | test_ao_lado_que_e_pasta_usa_o_do_path | não é arquivo | passou (vermelho na base) |
| sem ao lado, o do PATH | test_sem_o_forge_check_ao_lado_usa_o_do_path | ausente | passou (vermelho na base) |
| modo de teste inalterado | test_modo_de_teste_segue_o_forge_check_da_variavel | FORGE_CHECK com ao lado presente | passou (vermelho na base) |
| log diz qual foi (`forge-check usado:`) | os 5 acima (asserção no log) | caminho gravado | passou |

## Vermelho antes do verde
```
vermelho: base=0885e4f8ba32 head=6037cc12839f módulos=test_fechar_check_da_arvore (restrito por --modulos)
revertidos à base: bin/forge-fechar, changelog.d/v048-fechar-forge-check-da-arvore.md
contagem: prova (asserção)=5
```
Os 5 testes: H=ok, B=falha, prova (asserção).

## Mutantes
```
forge-mutante: pedido=v048 rev=6037cc12839f spec=f9b11f81f5369b1ba4b6cd726a713bc948b42db63dcfa836cb4532ce50904adc
FCA-M1 · morreu · bin/forge-fechar:261
FCA-M2 · morreu · bin/forge-fechar:261
FCA-M3 · morreu · bin/forge-fechar:261
```
Diff x lista: uma linha de guarda mudada (:261), três mutantes sobre ela; o `echo` do log (:470) não decide nada. `--cobertura --base 0885e4f8…` imprime `não coberto: bin/forge-fechar`, rc 0: é o aviso para arquivo shell (não Python), sem checagem automática; a cobertura foi conferida à mão contra o diff, como acima.

## Cenários e resultado real
- `python3 -m unittest tests.test_fechar_check_da_arvore tests.test_fechar`: 120 testes, OK (os 5 novos mais a suíte do forge-fechar, sem regressão).
- CI do head 6037cc12 (run 46194283019): suíte partes 1-5, bateria 3.14, verificações longas, instalação, teto de pulados, passos e pareceres: success. Os commits seguintes na branch só trazem pareceres.
