---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-upgrade-mostra-saida
commit: 57398130d1b354f65d6503f3ff4730cecb3b37ba
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-23
---
# QA: v049, `forge-upgrade` mostra a saída da migração que deu certo (PR 1690, E1.3523)

**Aprovado**, com um bug baixo, que vira cartão. **Afrouxamento real: não.** O diff só acrescenta `mostrar_saida`, a chamada dela, os testes, a spec e o fragmento; nenhuma regra, trava ou teste sai, e a migração que falha para no mesmo ponto.

- ci: 57398130d1b354f65d6503f3ff4730cecb3b37ba verde
<!-- check-runs do head lidos pela API: partes 1 a 10 da suíte, verificações longas, teto de pulados, catraca, mutação e `bateria` (id 158898334107) concluídos com sucesso; pulados só os jobs de push na develop e a cobertura. -->

## Achados
- A1 (recomendado) bin/forge-upgrade:135 · com stdout em latin-1, `→` numa migração que saiu com 0 derruba o upgrade (UnicodeEncodeError), sem commitar nem gravar a versão; a base termina. Exige locale não UTF-8; nenhuma migração atual imprime caractere acima de U+00FF.

## Passos do A1
 projeto na versão 9.8.0; migração que grava no stdout os bytes UTF-8 de `passo → feito` e sai com 0; `PYTHONIOENCODING=latin-1 forge-upgrade --ate 9.9.0 <projeto>`. Esperado: termina e grava a 9.9.0. Obtido: código 1, traceback em `mostrar_saida`, `.forge/versao` commitada continua 9.8.0. Correção possível: trocar por `?` também o que a codificação do `stdout` não escreve. Dono: quem mantém `bin/forge-upgrade`. Severidade baixa (só baixo, não bloqueia; `R-QA`): depende de codificação forçada ou locale antigo e de uma migração que ainda não existe.

## Critério → teste → resultado
Critérios tirados da etapa E1.3498 e do PR (não há especificação de UX).

| Critério | Teste (`tests.test_atualizar.SaidaDaMigracao`) | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: aviso no `stdout` com código 0 aparece | `test_aviso_no_stdout_com_sucesso_aparece` | n/a | passou |
| CA-2: aviso no `stderr` aparece, sem colar no `stdout` | `test_aviso_no_stderr_com_sucesso_aparece_sem_colar_no_stdout` | `stdout` sem quebra no fim | passou |
| CA-3: controle e marca bidirecional não chegam crus | `test_controle_e_marca_bidirecional_nao_chegam_crus` | ESC, BEL, CSI de um byte | passou |
| CA-4: a migração não troca o comando do PR | `test_linha_que_imita_o_comando_do_pr_nao_troca_o_do_upgrade` | U+2028 | passou |
| CA-5: sem saída, nenhuma linha nova | `test_migracao_sem_saida_nao_imprime_linha_vazia` | vazio, só espaços | passou |
| CA-6: migração que falha para como antes | `test_migracao_que_falha_continua_parando_com_a_saida_dela` | código diferente de 0 | passou |

## Cenários e resultado real: base 1976c763d e head 57398130d
Cópias de `bin`, `templates` e `.claude-plugin` de cada revisão, só com migrações de rascunho, em projetos temporários com `HOME` próprio.

| Cenário | Base | Head |
|---|---|---|
| Avisa (`stdout` e `stderr`), código 0 | código 0, nenhuma linha da migração | código 0, `  \| aviso: confira o settings` e `  \| aviso: falta um passo` |
| Sem saída, código 0 | código 0 | saída igual à da base |
| Falha, código 3 | código 1, `a migração 9.9.0 parou:` com a saída, versão 9.8.0 | igual à base |
| Avisa, sem saída e falha na mesma rodada | só a mensagem da que falhou; o aviso da primeira se perde | o aviso da primeira aparece no `stdout` e a falha segue igual no `stderr`, versão 9.8.0 |
| Tabulação, espaço não separável, `\r`, OSC, `gh pr create` imitado | nada mostrado | controles viram `?`, `\r` separa linhas, a imitação sai com `  \| ` |
| `→` com `PYTHONIOENCODING=latin-1` | código 0 | código 1 (A1) |

- O cenário de três migrações confirma o A1 do review: os três rótulos saem antes, na lista do plano, e as linhas não dizem de qual migração são.
- U+3164 (preenchimento invisível, mas "imprimível" para o Python) passa sem virar `?`; não engana o terminal nem o leitor do comando, sem achado.
- Limite declarado no PR, sem teste aqui: pelo `forge atualizar` e pela abertura automática o aviso do sucesso ainda não chega à pessoa (conferido por leitura de `bin/forge-atualizar:511-522`); precisa de cartão.

## Vermelho antes do verde
`bin/forge-testes --vermelho 1976c763dbc9ee43b576876c1aa67b26d39461fc --modulos test_atualizar.SaidaDaMigracao`

```
vermelho: base=1976c763dbc9 head=c5afe203fc0f módulos=test_atualizar.SaidaDaMigracao (restrito por --modulos)
revertidos à base: bin/forge-upgrade, changelog.d/v049-upgrade-mostra-saida.md, docs/reviews/v049-upgrade-mostra-saida.md
mantidos no HEAD: tests/mutantes/v049-upgrade-mostra-saida.json, tests/test_atualizar.py
contagem: não prova (passa na base)=2; prova (asserção)=4
```
Os 6 passam no head. Os 2 que passam na base são as guardas de comportamento mantido (CA-5 e CA-6).

## Mutação (log do job do CI no head)
Job `mutação (specs do diff) (tests/mutantes/v049-upgrade-mostra-saida.json)`, `base=1976c763dbc9ee43b576876c1aa67b26d39461fc`, `rev=f75f0358d3a6`. Os cinco morreram, nenhum sobrevivente nem sem veredito:

| Guarda da spec, na ordem do arquivo | Onde | Resultado |
|---|---|---|
| a saída da migração com sucesso é mostrada | `bin/forge-upgrade:202` | morreu |
| o `stderr` também é mostrado | `bin/forge-upgrade:133` | morreu |
| linha vazia não é mostrada | `bin/forge-upgrade:134` | morreu |
| controle e marca bidirecional não chegam crus | `bin/forge-upgrade:135` | morreu |
| a linha leva a marca e não passa pelo comando do PR | `bin/forge-upgrade:135` | morreu |

`bin/forge-mutante --cobertura --base 1976c763d`: as condições mudadas (linhas 134 e 135) estão cobertas; nenhuma linha de guarda sem mutante.
