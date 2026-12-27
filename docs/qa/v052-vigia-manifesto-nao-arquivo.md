---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-manifesto-nao-arquivo
commit: 2447657ed405ebfcea6eb8eadea3210c5e9eb7ca
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-26
---
# QA: v052, PR 1813 (E900.453, parecer da E900.469)

Aprovado. Com manifesto do plugin que existe e não é arquivo comum legível, o `forge-vigiar-ci` sai com `fim=erro`, código 2, caminho, causa e próximo passo, sem prender. Projeto que não é plugin e o clone do Forge seguem iguais. Fica um achado baixo.

afrouxamento real: não. Nas sondas, o que muda de resultado vai de preso ou verde para erro, ou só troca o texto do erro; nenhum caso passou a dar verde. As duas asserções alteradas em `tests/test_vigiar_ci.py` seguem por igualdade exata.

- ci: 2447657ed405ebfcea6eb8eadea3210c5e9eb7ca verde

Lido no `gh pr checks 1813`: concluídos sem falha; os `skipping` são jobs de push na develop e a cobertura informativa; pendente só `bateria (espera parecer)`, que aguarda este parecer.

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:186 · Pasta `.claude-plugin` que é atalho quebrado conta como manifesto ausente: o vigia dá `fim=verde` sem conferir o piso (reproduzido; a base faz igual, e o PR declara). Tratar o atalho quebrado da pasta como o do arquivo.

## Critério → teste → resultado
Sem especificação de UX nem contrato: os critérios são os da etapa E900.453 e das perguntas da E900.469.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: pipe no lugar do manifesto não prende | CT-01 `test_pipe_no_lugar_do_manifesto_termina_em_erro` | pipe sem escritor, prazo de 15 s | passou; falha na base |
| CA-2: atalho quebrado não perde o piso | CT-02 `test_atalho_quebrado_nao_conta_como_manifesto_ausente` | sem o alvo; alvo que passa por arquivo | passou; falha na base |
| CA-3: o que não é arquivo comum legível sai com erro | CT-03 `test_pasta_no_lugar...`, `test_atalho_para_o_que_nao_e_arquivo_comum...`, `test_manifesto_do_plugin_ilegivel_sai_erro_2`, `test_manifesto_sem_permissao...` | pasta, atalho para pipe e pasta, laço, leitura negada (forjada) | passou; falha na base |
| CA-4: a mensagem traz o caminho sem forjar linha | CT-04 `test_caminho_com_quebra_de_linha_sai_escapado` | quebra de linha no nome da pasta | passou; falha na base |
| CA-5: ausente segue e atalho para arquivo comum vale como o arquivo | CT-05 `test_manifesto_ausente_segue_sem_piso`, `test_atalho_para_arquivo_comum_vale_como_o_arquivo` | ausente; piso pelo atalho | passou |

## Cenários e resultado real
Sondas com o `gh` falso dos testes, em repositórios de brinquedo, base `527d3b81b` contra a cabeça, prazo de 15 s por chamada.

| Manifesto | Base | Cabeça do PR |
|---|---|---|
| do Forge ou de outro plugin (brinquedo), ausente, sem a pasta, pasta trocada por arquivo | `fim=verde`, 0 | igual |
| pasta `.claude-plugin` como atalho quebrado | `fim=verde`, 0 | igual (A1) |
| vazio ou JSON quebrado | `fim=erro`, 2 | igual |
| pipe; atalho para `/dev/zero` | preso por mais de 15 s | `fim=erro`, 2, não é arquivo comum |
| pasta; atalho para `/dev/null` | `fim=erro` genérico | `fim=erro`, 2, não é arquivo comum |
| atalho quebrado | `fim=verde`, 0 | `fim=erro`, 2, atalho quebrado |
| laço (arquivo ou pasta), alvo de nome longo, atalho para `/proc/self/mem` | `fim=erro` genérico | `fim=erro`, 2, não se lê (causa do sistema) |

Soquete não foi criado (o sandbox nega). No clone real desta cópia, `piso_da_copia` devolve o piso inteiro na base e na cabeça.

Perguntas da etapa:
1. **A pessoa entende a mensagem e sabe o que fazer?** Sim: diz o arquivo, a causa e manda deixar um arquivo comum legível, ou nada se a cópia não é um plugin, e rodar de novo. A causa vinda do sistema sai em inglês. Manifesto vazio ou com JSON quebrado segue com a mensagem genérica de antes, fora desta etapa (já apontado no parecer do PR 1792).
2. **Projeto que não é plugin e o próprio Forge seguem iguais?** Sim, pela tabela e pelo clone real.
3. **Pasta, atalho quebrado, laço e pipe saem com erro no prazo?** Sim. A exceção é o atalho quebrado na pasta acima do arquivo (A1).

## Vermelho antes do verde
`forge-testes --vermelho 527d3b81b30ba68f94150077306ebb35d3f92896 --modulos test_vigiar_ci_manifesto,test_vigiar_ci` (linhas "não prova" omitidas), saída 0:

```
vermelho: base=527d3b81b30b head=2447657ed405 módulos=test_vigiar_ci_manifesto,test_vigiar_ci (restrito por --modulos)
revertidos à base: bin/forge-vigiar-ci, changelog.d/v052-vigia-manifesto-nao-arquivo.md
mantidos no HEAD: tests/mutantes/v052-vigia-manifesto-nao-arquivo.json, tests/test_vigiar_ci.py, tests/test_vigiar_ci_manifesto.py
tests.test_vigiar_ci.VigiarCi.test_manifesto_do_plugin_ilegivel_sai_erro_2 · H=ok · B=falha · prova (asserção)
tests.test_vigiar_ci_manifesto.Manifesto.test_atalho_para_o_que_nao_e_arquivo_comum_sai_erro · H=ok · B=falha · prova (asserção)
tests.test_vigiar_ci_manifesto.Manifesto.test_atalho_quebrado_nao_conta_como_manifesto_ausente · H=ok · B=falha · prova (asserção)
tests.test_vigiar_ci_manifesto.Manifesto.test_caminho_com_quebra_de_linha_sai_escapado · H=ok · B=falha · prova (asserção)
tests.test_vigiar_ci_manifesto.Manifesto.test_manifesto_sem_permissao_diz_o_caminho_e_a_causa · H=ok · B=falha · prova (asserção)
tests.test_vigiar_ci_manifesto.Manifesto.test_pasta_no_lugar_do_manifesto_sai_erro · H=ok · B=falha · prova (asserção)
tests.test_vigiar_ci_manifesto.Manifesto.test_pipe_no_lugar_do_manifesto_termina_em_erro · H=ok · B=erro · prova (exceção)
```

## Mutantes
`forge-mutante tests/mutantes/v052-vigia-manifesto-nao-arquivo.json` foi recusado duas vezes na máquina (CPU estrangulada no cgroup; nada executado). A evidência é o job `mutação (specs do diff)` do run 51900528345 (job 160463525528), rodado sobre o merge do PR (`rev=9363f908ce`, base `527d3b81b`). Os nove mutantes da spec morreram; o da conferência de tipo morreu por erro do teste, que passa sem ele.

`bin/forge-mutante --cobertura --base 527d3b81b30ba68f94150077306ebb35d3f92896`: as linhas 180, 184, 186, 198 e 315 de `bin/forge-vigiar-ci` saem `coberta`; li o diff e não achei linha de guarda sem mutante.

## Base de integração
A `origin/develop` avançou depois da base. `git merge-tree --write-tree origin/develop HEAD` sai sem conflito, e o trecho novo da develop não toca o `forge-vigiar-ci` nem os testes dele.
