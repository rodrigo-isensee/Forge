---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-salvar-com-git-rm
commit: e3d8bdc1f926d6fed8ad3b254d370081a8ccda0f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 1
data: 2026-12-25
---
# QA: v052 E900.150, PR 1752 (o `salvar` com arquivo removido ou renomeado)

Aprovado. Afrouxamento real: não.

- ci: e3d8bdc1f926d6fed8ad3b254d370081a8ccda0f verde

Lido pelo `gh pr checks 1752`: suíte 1 a 10, mutação das specs do diff, instalação e catraca concluídas e verdes; pendente só a `bateria` que espera os pareceres.

## Achados
- A1 (recomendado) hooks/salvar.py:163 · `git rm --cached` de arquivo do escopo que passa a ser ignorado: o `add` sai com 1 e nada é salvo. Sem o ignore, o hook devolve o arquivo ao índice e desfaz o `rm --cached`. Igual na base. Reproduzido em brinquedo.
- A2 (recomendado) hooks/salvar.py:166 · Arquivo do escopo removido com `git rm` e trocado por pasta de mesmo nome com arquivo preparado: o `commit` sai com 128 e nada é salvo. Igual na base. Reproduzido em brinquedo.

## Por que os achados não bloqueiam
Os dois são anteriores ao PR, de uso raro, e ficam fora das formas pedidas na etapa (`git rm` e `git mv` de arquivo ou pasta). Viram cartão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| `git rm` no escopo não impede o resto | `test_git_rm_nao_impede_o_resto` | pasta, nome com curinga | passou; cai na base |
| `git mv` dentro e para fora do escopo | `test_git_mv_dentro_e_para_fora_do_escopo` | ponta fora do escopo | passou; cai na base |
| criado, preparado e apagado | `test_novo_no_indice_e_apagado_nao_impede_o_resto` | arquivo que o HEAD não tem | passou; cai na base |
| só remoção não leva o que é de fora | `test_so_o_git_rm_nao_leva_o_que_e_de_fora` | `add` sem caminho | passou; cai na base |
| caminho atrás de link segue recusado | `test_pasta_removida_que_vira_link_para_fora_segue_recusada` | link para fora | passou; passa na base (guarda preservada) |
| caso comum | `test_trabalho_comum_segue_salvo` e `SalvarAoParar` | n/a | passou |

## Cenários e resultado real
Sondas em repositório de brinquedo, o mesmo cenário na árvore da base (976351fa0) e na do head.

| Cenário | Base | Head |
|---|---|---|
| só mudança, sem remoção | salva | salva |
| `rm` sem git, só ou com resto | salva | salva |
| `git rm` só | nada salvo (128) | salva a remoção |
| `git rm` no escopo com mudança | nada salvo (128) | salva os dois |
| `git mv` e depois apaga o destino | nada salvo (128) | salva a remoção |
| criado sem preparar e apagado, com resto | salva o resto | salva o resto |
| criado, preparado e apagado, sem mais nada | nada a salvar | nada a salvar |
| pasta trocada por arquivo, preparado ou não | salva | salva |
| pasta removida vira link para pasta sem o arquivo | nada salvo (128) | salva a remoção e o resto; nada de fora entra |
| remoção com arquivo não rastreado ao lado | n/a | salva; o não rastreado fica de fora |

- **Só remoção:** o commit WIP é feito e o `salvar.log` diz `N arquivo(s) salvo(s) na cópia, sem envio`. A mensagem é clara. O N conta entradas do `git status`, então no `git mv` seguido de apagar o destino ele diz 2 com 1 mudança no commit.
- **Criado, preparado e apagado, sem mais nada:** o log diz `nada a salvar: o escopo está igual ao último commit`. Diferença para a base: a entrada preparada fica no índice como o agente deixou (antes o `add` a tirava). Nenhum conteúdo do disco se perde.

## Vermelho antes do verde
`bin/forge-testes --vermelho 976351fa0a14277a0733fe2989931b7c0443991b --modulos test_salvar_git_neutro`:

```
vermelho: base=976351fa0a14 head=e3d8bdc1f926 módulos=test_salvar_git_neutro (restrito por --modulos)
revertidos à base: changelog.d/v052-salvar-com-git-rm.md, hooks/salvar.py
mantidos no HEAD: tests/mutantes/v052-salvar-com-git-rm.json, tests/test_salvar_git_neutro.py
test_git_mv_dentro_e_para_fora_do_escopo · H=ok · B=falha · prova (asserção)
test_git_rm_nao_impede_o_resto · H=ok · B=falha · prova (asserção)
test_novo_no_indice_e_apagado_nao_impede_o_resto · H=ok · B=falha · prova (asserção)
test_so_o_git_rm_nao_leva_o_que_e_de_fora · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=15; prova (asserção)=4
```

As linhas dos 15 que passam na base foram omitidas.

No head: `tests.test_salvar_git_neutro` 19 testes OK; `tests.test_hooks.SalvarAoParar` 29 testes OK.

## Mutação
O autor não rodou os mutantes. A prova é o check `mutação (specs do diff) (tests/mutantes/v052-salvar-com-git-rm.json)` do CI no head, verde. `bin/forge-mutante --cobertura --base 976351fa0a14277a0733fe2989931b7c0443991b` dá a única linha de guarda mudada (`hooks/salvar.py:163`) como coberta.

## Afrouxamento
Não. O que a develop recusava e agora passa é a gravação de remoção que o agente já fez. O caminho que está no disco continua passando pelo `add`, que recusa o que está atrás de link.
