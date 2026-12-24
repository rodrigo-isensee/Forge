---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-caminhos-de-guarda-resto
commit: d2423f9f8bc86d15ae16f3bf73d68d8f9bce28a2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-24
---
# QA: v049, caminhos de guarda que faltavam na marca sem guarda (PR 1714, E1.3803)

Escopo: diff `8cf4145d...d2423f9f` (E1.3620). Aprovado. Nada bloqueia. Os dois itens baixos contados acima são limites sem efeito sobre o que o item pede; foram relatados só ao coordenador (repositório público) e viram cartão.

- ci: d2423f9f8bc86d15ae16f3bf73d68d8f9bce28a2 verde
Check-runs do head lidos pela API: concluídos com sucesso (os de push na develop e a cobertura informativa, pulados). `bateria (espera parecer)` pendente.

**afrouxamento real: não.** Nenhuma entrada saiu da lista; a comparação nova aceita tudo o que a anterior aceitava (nenhuma entrada começa por aspa, então retirar a aspa inicial não perde caso); a marca "sem guarda" fica mais difícil de obter. A spec antiga de mutante só trocou o trecho procurado, com o mesmo teste.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3620: os nove caminhos citados contam como guarda | `test_rc_1_para_cada_caminho_de_guarda`, `test_release_que_toca_so_um_deles_e_recusada` | arquivo exato ou pasta | passou |
| O nome parecido continua fora | `test_vizinho_de_nome_parecido_fica_fora`, `test_caminho_comum_na_mesma_pasta_fica_fora` | começo e fim do nome | passou |
| A lista cobre o que a catraca protege por caminho | `test_todo_caminho_que_a_catraca_protege_e_guarda` e sonda | mínimo de 20 itens (hoje 21) | passou |
| Nome com acento, aspas ou espaço | `test_nome_com_acento_ou_aspas_e_guarda` e sonda | `core.quotePath` ligado e desligado | passou |
| Link no lugar da pasta ou do arquivo | `test_link_no_lugar_da_pasta_ou_do_arquivo_e_guarda`, `test_pasta_no_lugar_da_lista_fechada_e_guarda` | pasta inteira | passou |

Permissões e acessibilidade: `n/a` (ferramenta de linha de comando, sem tela nem usuário).

## Respostas pedidas
**O teste contra a lista da catraca pega um caminho protegido novo?** Sim, quando ele entra em `VIGIADOS_DO_ROTULO` (que inclui `PROTEGIDOS`). Na sonda, com a lista alterada em memória, o teste passou sem mudança e caiu com cada uma de sete entradas novas fora da guarda: arquivo, pasta, prefixo com `_`, prefixo com `-`, arquivo em `.github/`, arquivo na raiz e nome vizinho de um já listado. O alcance do teste é essa lista.

**Os nomes com aspas, acento e espaço caem no lugar certo?** Sim. Sonda em repositório temporário, rodando `sem-guarda-cabe`:
- contam como guarda (rc 1): espaço no meio e no começo do nome do arquivo, acento, aspas, barra invertida, tabulação, quebra de linha e pasta com acento e espaço;
- ficam fora (rc 0): espaço no fim de um arquivo exato da lista, espaço no começo do caminho, pasta de nome parecido com espaço, nome que começa por aspa de verdade e acento colado ao nome de arquivo exato;
- com `core.quotePath` desligado, um nome com separador de linha Unicode fora das pastas de guarda pode contar como guarda (rc 1). Erra para o lado fechado; não é achado.

## Vermelho antes do verde
`bin/forge-testes --vermelho 8cf4145dc9995e817211a835fc67a3618155d47f --modulos test_changelog_guarda` (head `90df6e737`, que só soma pareceres ao head revisado). Recorte da saída, com as linhas que provam e a contagem:

```
vermelho: base=8cf4145dc999 head=90df6e73719e módulos=test_changelog_guarda (restrito por --modulos)
tests.test_changelog_guarda.AtaquesAosCaminhos.test_link_no_lugar_da_pasta_ou_do_arquivo_e_guarda · H=ok · B=falha · prova (asserção)
tests.test_changelog_guarda.AtaquesAosCaminhos.test_nome_com_acento_ou_aspas_e_guarda · H=ok · B=falha · prova (asserção)
tests.test_changelog_guarda.AtaquesAosCaminhos.test_pasta_no_lugar_da_lista_fechada_e_guarda · H=ok · B=falha · prova (asserção)
tests.test_changelog_guarda.AtaquesAosCaminhos.test_todo_caminho_que_a_catraca_protege_e_guarda · H=ok · B=falha · prova (asserção)
tests.test_changelog_guarda.CaminhosCompletos.test_release_que_toca_so_um_deles_e_recusada · H=ok · B=falha · prova (asserção)
tests.test_changelog_guarda.CaminhosCompletos.test_rename_para_fora_conta · H=ok · B=falha · prova (asserção)
tests.test_changelog_guarda.SemGuardaCabe.test_rc_1_para_cada_caminho_de_guarda · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=34; prova (asserção)=7
```

## Mutantes
`bin/forge-mutante` à mão não rodou: o semáforo recusou em todas as tentativas (CPU estrangulada no cgroup, "Nada foi executado"). A prova é a dos quatro jobs `mutação (specs do diff)` do CI no head revisado (`rev=bebb913cc007`, merge de teste do PR), lidos nos logs: as três specs do pedido e `tests/mutantes/v049-versao-escritor-unico-3.json` somam 27 mutantes, todos `morreu`, sem sobrevivente nem "sem veredito". Cada linha abaixo é a guarda em `bin/forge-changelog` e o número de mortos:

```
:43 a :45 (entradas novas da lista) · 15 morreu
:234 e :235 (nome entre aspas, prefixo, pasta tomada) · 4 morreu
:48 a :488 (spec vizinha, v049-versao-escritor-unico-3) · 8 morreu
```

`bin/forge-mutante --cobertura --base 8cf4145dc9995e817211a835fc67a3618155d47f`: as linhas 235 e 241 saem `coberta`; nenhuma condição mudada sem mutante. Conferi a lista contra o diff: há um mutante por entrada nova e por ramo de `e_guarda`.

## Base
`git merge-tree` do head da branch com `origin/develop` em `29987a374`: sem conflito, e a develop não mudou as linhas de `PROTEGIDOS` nem de `VIGIADOS_DO_ROTULO` desde a base.
