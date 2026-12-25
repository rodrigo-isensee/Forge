---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-suite-prazo-na-descoberta
commit: 4f1d51fcbc5e1f20e6babb41359cd7c1573df0e7
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052 E900.315 (PR 1781)

- ci: 4f1d51fcbc5e1f20e6babb41359cd7c1573df0e7 verde

Rodada 51855935821: tudo verde, fora o check que espera os pareceres.

Reprovado por cobertura de guarda, não por comportamento. No head, o import que trava, o teste que trava e a parte sã no prazo terminam como devem. Falta teste e mutante para a linha que segura o processo principal enquanto o alarme da descoberta termina o relato.

Afrouxamento real: não. Na comparação com a develop, o prazo passa a cobrir também a descoberta, o código de saída do estouro é vermelho e nenhum teste nem regra saiu.

## Achados

- A1 (bloqueante) scripts/suite-partes.py:216 · `alarme.join()` é guarda sem mutante nem teste. Sem ela, com o encerramento do alarme atrasado, a anotação perde o arquivo e diz `em curso: nenhuma unidade`. O caso se reproduz sem depender de corrida: pede teste e mutante.

## Evidência do A1
Sonda em repositório de brinquedo (os da própria suíte), com um módulo preso no import à espera de um subprocesso. O `matar_tudo` chamado pelo alarme (lista de filhos vazia) ganhou uma espera de 3 s depois de encerrar; prazo de 6 s.

```
[com a linha] rc=1 FAILED (prazo) ::error ... esgotado na descoberta dos testes, ao importar tests/test_b.py
[sem a linha] rc=1 FAILED (prazo) ::error ... esgotado; em curso: nenhuma unidade. Rode esse teste sozinho ...
```

Sem a espera injetada, a sonda sem a linha ainda nomeou o arquivo: por isso os testes atuais não a alcançam. O código de saída segue vermelho nos dois casos, porque a execução divide o mesmo prazo. Para o teste novo: o mesmo atraso pelo parâmetro `antes` de `PrazoDaParte.parte`, afirmando a causa com o nome do arquivo, e o mutante que remove a linha em `tests/mutantes/v052-suite-prazo-na-descoberta.json`. Dono: autor da entrega.

## Critério → teste → resultado
Critérios tirados do texto da E900.253 e das perguntas do brief.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Import preso: vermelho, com o arquivo | `test_modulo_preso_no_import_estoura_na_descoberta_e_e_nomeado`; sonda: `__init__.py` de pacote e import que troca `sys.stdout` e `sys.stderr` | prazo na descoberta | passou |
| O que o import soltou é encerrado | o mesmo teste (trava do processo órfão) | órfão em sessão própria | passou |
| Descoberta e execução dividem o prazo | `test_a_descoberta_conta_no_mesmo_prazo_da_parte` | soma acima do prazo | passou |
| Teste preso: vermelho, com a unidade | `test_filho_preso_sai_vermelho_com_a_unidade_e_sem_netos_vivos` | prazo na execução | passou |
| Parte sã no prazo: verde | `test_parte_no_prazo_sai_como_hoje_com_pulados_e_tempos`, `test_o_alarme_e_desarmado_depois_de_descoberta_sa` | alarme desarmado | passou |
| Nome só no alfabeto seguro | `test_o_arquivo_em_importacao_so_sai_no_alfabeto_seguro` | caractere fora do alfabeto, arquivo fora de `tests/` | passou |
| Mutantes cobrem as guardas | specs no CI e sonda | linha de guarda mudada | falhou (A1) |

Parte lenta mas sã: o prazo agora soma descoberta e execução. Passando de 12 min (17 no Diário), sai vermelha; nas partes deste CI o job mais longo levou 8 min 10 s.

## Cenários e resultado real

- `python3 -m unittest discover -s tests -p test_suite_partes.py`: `Ran 77 tests in 109.582s`, `OK`.
- `forge-testes --vermelho b1176a7f22579c7e301151220ad962e7377037e6 --modulos test_suite_partes` (saída 0; final da saída):

```
tests.test_suite_partes.PrazoDaParte.test_a_descoberta_conta_no_mesmo_prazo_da_parte · H=ok · B=falha · prova (asserção)
tests.test_suite_partes.PrazoDaParte.test_modulo_preso_no_import_estoura_na_descoberta_e_e_nomeado · H=ok · B=falha · prova (asserção)
tests.test_suite_partes.PrazoDaParte.test_o_arquivo_em_importacao_so_sai_no_alfabeto_seguro · H=ok · B=erro · prova (API ausente)
contagem: não prova (passa na base)=74; prova (API ausente)=1; prova (asserção)=2
```

- `forge-mutante --cobertura --base b1176a7f22579c7e301151220ad962e7377037e6`: as condições mudadas saem `coberta`; ele só lista condições, não a linha do A1.
- `forge-mutante tests/mutantes/v052-suite-prazo-na-descoberta.json` local: não rodou (`CPU estrangulada no cgroup. Nada foi executado`, em três tentativas). Vale o check `mutação (specs do diff)` da rodada 51855935821, verde no mesmo head.
- Acessibilidade e E2E de tela: não se aplicam.
- Não exercitado: import preso em código que não solta a trava do interpretador e parte real presa no Actions.
