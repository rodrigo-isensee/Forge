---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-trocas-c
commit: 29cbaa2b86e6e0a76fd0f50d83b34e5cba8a2373
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, trocas-c (PR 1966, E900.828)

Base do diff: `452dacc90991d94bc382e593d6355266ce1d77e5`. Só testes e o fragmento do changelog; nenhum teste novo e nenhuma guarda de produção.

- ci: 29cbaa2b86e6e0a76fd0f50d83b34e5cba8a2373 verde

afrouxamento real: não · as 47 chamadas de `trocar` voltam à mesma árvore sintática da base quando desfeitas (mais o `import`); nenhum valor esperado, asserção ou marca de pulo muda, e o apoio só acrescenta uma falha.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A troca falha quando o trecho some | CT-01: trecho estragado nas 8 trocas de dois módulos | trecho ausente | passou: as 8 acusam no head |
| O lote não muda o que os testes provam | CT-02: comparação de árvore sintática dos 13 módulos | trocas com e sem contagem, aninhadas | passou |
| Trecho do teste `expectedFailure` coberto | CT-03: leitura dos vizinhos e do texto de origem | trecho ausente dentro de falha esperada | coberto |
| Pulos de `tests/test_hooks.py` explicados | CT-04: condições de pulo avaliadas, sem rodar o módulo | ambiente sem `/proc` e processo root | explicados |

## Cenários e resultado real

**CT-01.** Em cópias descartáveis da base e do head, o trecho de cada troca de `tests/test_criterios.py` e `tests/test_selo_desenho_existente.py` recebeu um sufixo que não existe no texto, uma por vez. No head, as 8 rodadas falham com a mensagem do `trocar`. Na base:
- `tests/test_criterios.py:141`: passava (`OK`) com o trecho ausente; agora cai.
- `tests/test_selo_desenho_existente.py`, linhas 184 a 186: `test_desenho_novo_reprova` e `test_fifo_na_pasta_de_desenho_nao_trava` passavam com o trecho ausente; agora caem. O terceiro teste da classe já caía.
- `tests/test_criterios.py`, linhas 113, 127 e 135, e `tests/test_selo_desenho_existente.py:129`: o teste já caía por outra asserção; o ganho ali é a mensagem apontar o trecho.

Controles sem alteração, na base e no head: 10 e 18 testes, `OK`. A amostra é só desses dois módulos (limite de carga da etapa); nos outros 11 vale a leitura do diff e o CI.

**CT-02.** 47 trocas e 13 `import`, árvore igual nos 13 módulos.

**CT-03.** Os vizinhos cobrem o trecho. `test_brief_que_manda_o_destino_usar_sendmessage_reprova` troca `## Entregar` (com a quebra de linha) no `BRIEF`; `test_pasta_tmp_sem_o_id_do_pedido_no_entregar_reprova` e `test_controle_pasta_com_o_id_do_pedido_e_modelo_do_mktemp_passam`, do mesmo módulo e sem a marca, trocam o mesmo trecho do mesmo `BRIEF` e cairiam. O trecho ocorre uma vez no head e na árvore do merge. No teste marcado, a falta do trecho continua contada como falha esperada, o mesmo desfecho de antes. O módulo não foi rodado aqui.

**CT-04.** Os 11 pulos batem com a soma abaixo, neste sandbox (uid 0, sem sinal de CI):
- 5 por `exigir(..., "proc")`, a lista fechada de `tests/apoio_sandbox.py` (o `/proc` é de outro namespace de pid): os cinco que o autor atribuiu ao sandbox.
- 4 subtestes das fixtures de pid e sessão e 1 teste `test_com_ns_de_pid_do_pai_legivel_as_fixtures_de_pid_e_sessao_rodam_e_gravam`: o namespace de pid do pai é ilegível.
- 1 em `test_erro_interno_com_lista_de_permissao_falha_fechado`: o processo root ignora permissão de pasta.

Os seis são do ambiente, e nenhum contém uma das duas trocas do módulo. A atribuição dos 4 subtestes vem da leitura do código e da contagem, sem rodar o módulo.

## Merge com a develop, CI e mutação
- Árvore do merge com a `develop` em `8b7f3646e`: `tests/test_criterios.py` (10) e `tests/test_selo_desenho_existente.py` (18) `OK`; os trechos de `BRIEF` e `CABECALHO` usados pelos vizinhos continuam presentes.
- CI do `commit:`: suíte nas 10 partes, teto de pulados, catraca e instalação verdes; só `bateria (espera parecer)` pendente.
- `bin/forge-mutante --cobertura --base 452dacc90991d94bc382e593d6355266ce1d77e5`: nenhuma condição sem mutante. Sem spec própria, porque não há guarda nova.
- `forge-testes --vermelho`: não se aplica, sem teste novo; a prova de falha é o CT-01.
- `forge-check docs --base develop`: `docs: ok`.
