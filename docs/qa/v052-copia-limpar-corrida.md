---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-limpar-corrida
commit: aaaa266afb3df627f79b716737cd887124632d15
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-29
---
# QA: v052, o limpar não apaga o que foi escrito durante a remoção (PR 1949, E900.742)

- ci: aaaa266afb3df627f79b716737cd887124632d15 verde
(`gh pr checks 1949`: tudo passou ou foi pulado, com as dez partes da suíte e as seis specs de mutação do diff; o único pendente é o check exigido `bateria`, que espera este parecer.)

afrouxamento real: não. O clone passa a sair pela troca de nome com nova conferência, como a worktree já saía; a conferência de origin passa a valer para toda cópia, e não só para o clone em `--detach`; a remoção que falha diz onde está a sobra. Nos testes alterados, o do clone com worktree ligada ficou mais estrito; o da remoção que falha troca "a cópia segue no nome" por "a sobra está inteira no `.lixo/`", que é o comportamento novo; o auxiliar do `varrer` só deixa de contar o `.lixo` como cópia. As specs de mutação alteradas só acompanham as linhas mudadas.

## Achados
- A1 (recomendado) bin/forge-copia:1852 · (negocio) Escrita na janela: a mensagem chama a cópia pelo caminho no `.lixo/`, que já não existe, e não diz o que fazer; o motivo e o nome para onde ela voltou saem certos. A worktree já tinha essa forma; agora o clone também.

## Teste de negócio
O A1 muda o que aparece na tela (saída da ferramenta), então vai como `(negocio)` ao dono, sem cartão.

## Critério → teste → resultado
| Critério (E900.742) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Clone e worktree limpos saem, sem pasta da cópia para trás | CT-01, CT-02 | cópia limpa; rodada de dentro dela; subpasta | passou |
| Arquivo novo ou outra escrita no meio não se perde | CT-03, CT-04 | entre a última conferência e a remoção | passou |
| Origin diferente segura a cópia | CT-05 | outro repositório, sem origin, barra final | passou |
| Remoção que falha diz onde está a sobra | CT-06 | falha no `rmtree` e na troca de nome | passou |
| Mensagens dizem o motivo e o que fazer | CT-03, CT-05, CT-06 | texto de recusa | passou, com A1 |
| Nenhum controle mais fraco | CT-07 | testes e specs do diff | passou |

## Cenários e resultado real
Ensaios com o `bin/forge-copia` do head em origem, principal, `HOME` e `gh` falsos, em pasta temporária. Nenhuma cópia real foi tocada. A falha de remoção e a escrita na janela foram provocadas dentro do processo.

| CT | Ensaio | Código | Resultado |
|---|---|---|---|
| CT-01 | clone e worktree limpos | 0 | "apaguei a cópia"; pasta da cópia some, `.lixo/` fica vazio e a worktree sai da lista do principal |
| CT-02 | limpos, rodados de dentro da própria cópia; clone em subpasta | 0 | saem; na subpasta fica só o `.lixo/` vazio |
| CT-03 | na janela: arquivo novo (clone e worktree), arquivo ignorado, stash | 1 | a cópia volta ao nome, com o conteúdo e o motivo |
| CT-04 | arquivo novo na janela e o nome ocupado por outra pasta | 1 | nada é sobrescrito; a cópia volta como `<nome>-<época>` e a mensagem diz o nome |
| CT-05 | clone de outro origin (também com `--seco`), clone sem origin, worktree e clone rodados de fora do repositório | 2 | fica; a mensagem manda rodar no repositório dela. Origin com barra final sai normalmente |
| CT-06 | `rmtree` que falha (clone e worktree); troca de nome que falha | 1 | na primeira, a mensagem diz a sobra em `.lixo/'<nome>-<época>-ok'` e que o `varrer --apagar` a termina; na segunda, a cópia fica no nome, com o erro |
| CT-07 | leitura dos testes e specs alterados; `bin/forge-mutante --cobertura` | 0 | toda linha de condição mudada tem mutante declarado; a prova é a do CI |

No ensaio, o `varrer --apagar` rodado dentro do sandbox manteve as sobras porque não lê `/proc/1/cwd`. É limite do ambiente; o término da sobra de um `limpar` interrompido é provado por `test_interrompido_no_meio_da_remocao_a_rodada_seguinte_termina`.

Limites já declarados no corpo do PR (processo que já está dentro da pasta; `rm -rf` do `forge-fechar`; sobra de clone fora da pasta das cópias) são de outro corte e não entram no veredito.

## Testes rodados
Um módulo por vez, no head:
- `tests.test_copia_limpar_corrida`: 9 testes, OK.
- `tests.test_forge_copia_varrer`: 135 testes, OK.
- `tests.test_forge_copia`: 178 testes, OK.

Mutação: a do CI (`mutação (specs do diff)`, seis specs, verdes no `commit:`).

Vermelho antes do verde (`bin/forge-testes --vermelho 3d2de63173ae840e8ab0d4c57adb44b810a2b003 --modulos test_copia_limpar_corrida`):

```
vermelho: base=3d2de63173ae head=aaaa266afb3d módulos=test_copia_limpar_corrida (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-limpar-corrida.md
test_arquivo_escrito_na_janela_nao_se_perde · H=ok · B=falha · prova (asserção)
test_branch_config_ou_origin_trocados_na_janela_seguram · H=ok · B=falha · prova (asserção)
test_clone_de_outro_repositorio_fica · H=ok · B=falha · prova (asserção)
test_clone_destacado_do_fechamento_sai_e_o_que_entra_numa_branch_na_janela_fica · H=ok · B=falha · prova (asserção)
test_clone_limpo_sai_e_nada_sobra · H=ok · B=ok · não prova (passa na base)
test_commit_feito_na_janela_nao_se_perde · H=ok · B=falha · prova (asserção)
test_interrompido_na_janela_com_escrita_volta_ao_nome_na_rodada_seguinte · H=ok · B=falha · prova (asserção)
test_interrompido_no_meio_da_remocao_a_rodada_seguinte_termina · H=ok · B=falha · prova (asserção)
test_limpar_de_dentro_da_worktree_nao_regrava_a_administracao · H=ok · B=ok · não prova (passa na base)
contagem: não prova (passa na base)=2; prova (asserção)=7
```

Os dois que passam na base guardam comportamento que não podia mudar (clone limpo sai; a administração da worktree não é regravada).
