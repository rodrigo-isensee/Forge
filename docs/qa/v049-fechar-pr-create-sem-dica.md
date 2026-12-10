---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-pr-create-sem-dica
commit: dcf9530b760e48b85bc96aa30ec985c33c762999
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049-fechar-pr-create-sem-dica (E1.1127, PR 1354, cartão GH-DICA-EVENT-LISTEN)

- ci: dcf9530b760e48b85bc96aa30ec985c33c762999 verde

## Achados
- A1 (recomendado) bin/forge-fechar:372 · Com rc 0 a criar_pr descarta todo o stderr do gh, não só a dica; um aviso útil do gh num create bem-sucedido some. Aceito: a URL e o número vêm do stdout e o rc 0 não deixa o passo em dúvida. Cartão depois do merge, se aparecer caso real.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Com rc 0 a dica não vai à tela nem ao log (CA do cartão) | `test_dica_em_rc_0_nao_vai_a_tela_nem_ao_log` | stderr da dica de 8 linhas | passou (cai na base) |
| Com rc diferente de 0 o stderr sai inteiro antes do die | `test_erro_do_gh_sai_inteiro_e_para` | rc 1, dica junto do erro, ordem erro antes do die | passou (passa também na base: guarda o que já valia; mortos M2 e M3) |
| A URL nunca se perde, o número segue lido do stdout | `test_stdout_sem_um_numero_unico_segue_recusado` | duas URLs, URL sem /pull/n | passou (cai na base) |
| Com e sem a dica a tela é idêntica | `test_com_e_sem_a_dica_a_saida_e_a_mesma` | stdout e stderr inteiros | passou (cai na base) |
| Os quatro create (P5, V3, V5 e passo 3) passam pela função | `test_forge_fechar_so_abre_pr_pela_criar_pr` e o detector | create solto, mínimo 4 usos, um único `"$gh" pr create` | passou (cai na base); o detector não cai na base por ser meta-teste |
| Regra não afrouxada | leitura do diff (+12 -4 em `bin/forge-fechar`, mapa em `bin/forge-testes`) | n/a | nenhuma regra com ID mexida |

## Cenários e resultado real
Cópia própria em `/root/.forge-contrib/wt/v049-fechar-pr-create-sem-dica-qa-engineer`, head dcf9530b, `FORGE_SUITE_PROCS=1`, um módulo por vez.

Vermelho antes do verde (`bin/forge-testes --vermelho 7f062093aec7f5e68e1ce2390f56a3f8cad3288c --modulos test_fechar_pr_create_sem_dica`, rc 0):
```
vermelho: base=7f062093aec7 head=dcf9530b760e módulos=test_fechar_pr_create_sem_dica (restrito por --modulos)
revertidos à base: bin/forge-fechar, bin/forge-testes, changelog.d/v049-fechar-pr-create-sem-dica.md
test_com_e_sem_a_dica_a_saida_e_a_mesma · H=ok · B=falha · prova (asserção)
test_dica_em_rc_0_nao_vai_a_tela_nem_ao_log · H=ok · B=falha · prova (asserção)
test_erro_do_gh_sai_inteiro_e_para · H=ok · B=ok · não prova (passa na base)
test_stdout_sem_um_numero_unico_segue_recusado · H=ok · B=falha · prova (asserção)
test_forge_fechar_so_abre_pr_pela_criar_pr · H=ok · B=falha · prova (asserção)
test_o_detector_pega_o_create_solto_e_poupa_o_que_so_imprime · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=2; prova (asserção)=4
```
Dos 5 ataques, 4 caem na base; o do erro inteiro passa na base de propósito (a base já mandava tudo à tela) e é provado pelos mutantes M2 e M3 abaixo.

Mutantes (`bin/forge-mutante tests/mutantes/v049-fechar-pr-create-sem-dica.json`, rc 0), um por linha de guarda mudada (a condição do rc e a leitura do rc):
```
forge-mutante: pedido=v049-fechar-pr-create-sem-dica rev=dcf9530b760e spec=0b5836e2159be57df6acce986e6ee2e1b29c61f36410f73127ae835aa73f939d
M1 · morreu · bin/forge-fechar:377
M2 · morreu · bin/forge-fechar:377
M3 · morreu · bin/forge-fechar:376
```
(A 1.ª tentativa saiu 2 por carga acima do teto, sem executar nada; a 2.ª rodou com folga.)

Módulos do delta: `python3 -m unittest tests.test_fechar_corte` Ran 34, OK; `python3 -m unittest tests.test_fechar` Ran 116, OK.

Revisão da função: `{ erro_gh="$("$gh" pr create "$@" 2>&1 1>&3 3>&-)"; } 3>&1 || rc_gh=$?` leva o stdout do gh ao `$(...)` de quem chama por um descritor auxiliar e captura só o stderr; o rc é o do gh. A URL não se perde (stdout intocado); em rc diferente de 0 o stderr sai antes do `die`, então a causa continua visível. Nenhuma regra afrouxada.

CI do head dcf9530b (`gh pr checks 1354`, run 48245703794): todos os checks concluídos e verdes, fora `bateria (espera parecer)`, que espera os pareceres. O head remoto avançou para 4858da42 só com os pareceres de review e segurança (diff só em docs/reviews/ e docs/security/).
