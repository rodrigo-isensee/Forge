---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-contador-ref-expressao
commit: c8bfcbf1b58a4217958db1df4c2005c986119fb9
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 contador --ref expressão (E1.3121)

- ci: c8bfcbf1b58a4217958db1df4c2005c986119fb9 verde

`gh pr checks 1626` no head: todos os checks concluídos e verdes (suíte 10 partes, instalação, mutação das specs do diff, teto de pulados, catraca e conferência), fora `bateria` e `bateria (espera parecer)`, que esperam este parecer.

## Escopo testado
Diff da entrega: `bin/forge-contador` (`conferir_ref`: ref que não dá nome de ramo e não é prefixo do sha diz no stderr que não foi comparada com a do origin), teste novo `tests/test_forge_contador_ref_expressao.py`, spec de mutantes e fragmento de changelog. O stdout não muda.

## Afrouxamento
Afrouxamento real: não. O diff não toca `.githooks/`, `tests/config.json`, `docs/regras/` nem invariante; só acrescenta um aviso no stderr. O rótulo `afrouxa-regra` do PR não corresponde a regra afrouxada.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3121: expressão (`develop~0`, `develop^0`, `develop@{0}`) com a develop atrás avisa | `test_expressao_com_a_develop_atras_diz_que_nao_comparou` | ref sem nome simbólico | passou |
| Nome ambíguo (ramo e marca iguais) avisa | `test_nome_ambiguo_diz_que_nao_comparou` | ambiguidade | passou |
| sha inteiro, curto ou maiúsculo segue sem aviso | `test_sha_inteiro_curto_ou_maiusculo_segue_sem_aviso` | prefixo mínimo (7), caixa | passou |
| ramo segue com o aviso de atrasada | `test_ramo_segue_com_o_aviso_de_atrasada` | regressão do caminho antigo | passou |
| ref inexistente segue erro (rc 2) | `test_ref_inexistente_segue_erro` | ref inválida | passou |

## Cenários e resultado real
- Local: `python3 -m unittest tests.test_forge_contador_ref_expressao tests.test_forge_contador`: 79 testes, OK.
- Vermelho antes do verde, `bin/forge-testes --vermelho origin/develop --modulos test_forge_contador_ref_expressao`: os dois testes de aviso provam (asserção, H=ok, B=falha); os outros três guardam o comportamento que não muda e passam na base, como o desenho pede (não provam mudança, provam não regressão).
- Mutação: `bin/forge-mutante` local recusou pela carga da máquina (`load1/nproc 1.00` acima do teto 0.75; nada executado). Vale o check `mutação (specs do diff)` do CI no mesmo sha, verde, e a conferência da lista contra o diff: a única linha de guarda mudada (a condição de `conferir_ref`) tem quatro mutantes (remover a guarda, aceitar sha como expressão, sha em maiúsculas, remover a checagem do nome), cada um com teste que deve cair. Cobertura da lista: completa.
- Janela de carga: não é rodada de velocidade nem E2E; não se aplica.
- Acessibilidade e permissões: não se aplicam (CLI sem interface).

## Bugs
Nenhum.
