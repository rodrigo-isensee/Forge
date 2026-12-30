---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-leitor
commit: bad17643ee1bf2c2a4d2c4d41cacc08ae0c9c6bb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, leitor das provas arquivadas (E900.1146, PR 2013)

Corte 1, parte 1: o PR só ensina o `bin/forge-check` a ler as partes; nada é movido. Base `3d13a07b73f4eca0f5899fcd822eb060df64d066`.

- ci: bad17643ee1bf2c2a4d2c4d41cacc08ae0c9c6bb verde
Lido por `gh pr checks 2013`: suíte nas 10 partes, instalação, catraca (conferência) e as 4 specs de mutação do diff verdes; pendentes só os que esperam o parecer e o rótulo.

afrouxamento real: sim
Motivo: na develop de antes, uma linha de referência não vale nada. Neste head, a referência mais a parte, escritas à mão, contam como prova (selo, entrega e parecer conferidos) no `bin/forge-check`, e o hook ainda não guarda nenhuma das duas. Vale até o corte 2 entrar. A condição "não sai em versão sem o corte 2" está só no texto do PR e do desenho; não vi trava automática no diff. O corpo do PR diz "sem afrouxamento real" e convém corrigir antes do pedido de rótulo.

## Achados

- A1 (recomendado) bin/forge_check_provas.py:87 · a recusa diz a parte, o motivo e o sha256, mas não o que fazer, e não há comando que resolva (o que devolve as provas é do corte 3). Ausente sai com texto em inglês do sistema. Hoje nada grava a referência.
- A2 (recomendado) bin/forge_check_provas.py:55 · até o corte 2, referência e parte escritas à mão valem como prova; o hook deixa as duas passarem e recusa a mesma linha de prova no pedido. Condicionar a versão ao corte 2 por algo que a ferramenta confira, não só por texto.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Sem parte, nada muda | CT-01 | pedido sem referência | passou |
| Parte íntegra responde como antes | CT-02 | provas fora do pedido | passou |
| Parte mudada recusa | CT-03 | sha256 | passou |
| Parte faltando recusa | CT-04 | arquivo ausente | passou |
| Parte repetida recusa | CT-05 | mesma referência 2 vezes | passou |
| Recusa diz o que fazer e o comando resolve | CT-06 | mensagem | não atendido (A1, recomendado) |
| Nenhum controle mais fraco | CT-07 | escrita à mão da prova | não atendido até o corte 2 (A2) |

Acessibilidade e permissão de usuário: n/a (ferramenta de linha de comando).

## Cenários e resultado real

### CT-01 a CT-05: develop e head lado a lado
Pedido de mentira em pasta descartável, `HOME` falso, 11 comandos (`criterios`, `proximo`, `entrega` nas duas formas, `parecer novo`, `brief` conferir, gerar e selar, `pr` com e sem `--previo`, `docs`), 5 estados, 2 versões.

| Estado | develop `3d13a07b7` | head `bad17643e` |
|---|---|---|
| sem parte | referência da comparação | igual à develop nos 11 comandos |
| íntegra | responde diferente: não vê as provas (ex.: `criterios` rc=1, 0 entregues) | igual à develop sem parte |
| mudada | como sem provas, sem avisar da parte | recusa com o motivo: rc=2; `pr` rc=1 |
| faltando | idem | recusa: rc=2; `pr` rc=1 |
| repetida | idem | recusa: `parte exemplo-historico-1.md repetida, na linha 23`; rc=2; `pr` rc=1 |

`docs` deu a mesma saída nos 10 casos (não lê prova). Com parte ruim, `brief gerar` recusou, e `parecer novo` recusou sem usar sha de reserva. O `pr --previo` só avisa da parte, como faz com as demais faltas de conferência; o `pr` sem `--previo` recusa.

Nenhum pedido real do controle tem linha que comece pela marca da referência (busca só de leitura), então o "nada muda" vale para os registros de hoje.

### CT-06: a mensagem
Saída real:
```
criterios: pedido "exemplo": não verificável (o arquivo do pedido não abre)
aviso: pedido 'exemplo.md' ilegível: parte arquivada exemplo-historico-1.md: o sha256 não confere (sha256 esperado <64 hex>)
aviso: pedido 'exemplo.md' ilegível: parte arquivada exemplo-historico-1.md: No such file or directory (sha256 esperado <64 hex>)
```
Não há `Corrigir:` nem comando para rodar. O requisito do desenho de segurança (dizer a parte e o sha256 esperado) está atendido.

### CT-07: o que o hook do head deixa passar
```
controle: conferida no pedido por >>: rc=2
parte com conferida, Write: rc=0
referencia no pedido por Edit que acrescenta: rc=0
controle: conferida no pedido por Edit: rc=2
```
E o `forge-check` do head conta a prova lida de uma parte escrita à mão (estado "íntegra" acima, em que o roteiro gravou a parte direto).

## Testes, vermelho e mutantes
- `python3 -m unittest -q tests.test_provas_arquivadas`: `Ran 24 tests in 35.329s`, `OK`.
- `bin/forge-testes --vermelho 3d13a07b73f4eca0f5899fcd822eb060df64d066 --modulos test_provas_arquivadas` (rodado como root):
```
vermelho: base=3d13a07b73f4 head=bad17643ee1b módulos=test_provas_arquivadas (restrito por --modulos)
CadaLeitor.test_brief_gerar_com_a_parte_trocada_diz_o_motivo_e_o_pedido · H=ok · B=falha · prova (asserção)
CadaLeitor.test_cada_leitor_da_o_mesmo_antes_e_depois_e_diz_a_parte_trocada · H=ok · B=falha · prova (asserção)
CadaLeitor.test_copia_sem_o_leitor_das_partes_sai_com_2_e_uma_linha · H=ok · B=falha · prova (asserção)
CadaLeitor.test_parecer_novo_com_a_parte_trocada_recusa_sem_o_sha_de_reserva · H=ok · B=falha · prova (asserção)
Leitor.test_arquivar_comum_nao_move_a_referencia · H=ok · B=erro · prova (API ausente)
NenhumLeitorFicaParaTras.test_forge_check_nao_abre_o_pedido_direto · H=ok · B=falha · prova (asserção)
NenhumLeitorFicaParaTras.test_leitores_que_faltam_sao_so_os_da_lista · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=17; prova (API ausente)=1; prova (asserção)=6
```
  Os 17 que passam na base exercitam o leitor novo sozinho ou o caso sem referência; a guarda deles é a mutação.
- `bin/forge-mutante --cobertura --base 3d13a07b73f4eca0f5899fcd822eb060df64d066`: 15 linhas de condição, todas `coberta`; nenhuma sem mutante.
- A mutação não rodou aqui (máquina carregada); vale a do CI neste head, job `mutação (specs do diff)`, as 4 specs com `pass`. Não li o log, então não há saída do `forge-mutante` colada.

## Fora deste parecer
Os cinco leitores fora do `bin/forge-check` são a parte 2; o corte 2 protege a parte e a referência; o corte 3 escreve.
