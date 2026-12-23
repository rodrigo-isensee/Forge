---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-upgrade-para-sem-migrar
commit: 9705484dd4635c8e0cf9b157d2c423bd9751671c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 2
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, upgrade para sem gravar a versão (E1.3465, PR 1683)

Aprovado. A migração que não aplicou sai 1, o `forge-upgrade` não grava `.forge/versao` e, corrigido o arquivo na origem, repetir aplica as entradas. A mensagem de parada tem dois defeitos médios, com contorno: viram cartão.

Afrouxamento real: **não**. As asserções mudadas passam de saída 0 para saída 1 e ficam mais estritas (motivo no stderr, stdout vazio, arquivo intacto); o mapa de testes só ganha um módulo.

- ci: 9705484dd4635c8e0cf9b157d2c423bd9751671c verde
(`gh pr checks 1683`: tudo verde fora `bateria (espera parecer)`, que aguarda este parecer.)

## Achados
- A1 (recomendado) migrations/0.50.5/migrar:18 · a parada manda voltar à origem, mas a última linha (bin/forge-upgrade:193) manda resolver na branch nova; quem commita nela fica preso ("já existe", `-d` recusa, `-D` apaga a correção). Falta dizer a ordem e o comando.
- A2 (recomendado) migrations/0.50.5/migrar:19 · "rode de novo" não nomeia o comando; quem veio de `forge atualizar` e o repete, já com o plugin novo, ouve "já está na última versão" (bin/forge-atualizar:437) e a migração não roda. Dizer `forge-upgrade`. Visto no código.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.3465: não aplicou, sai 1 e não grava a versão | `UpgradeParaSemMigrar` (fora do formato, não é arquivo comum) e CT-03, CT-04 | chave repetida, tipo, JSON inválido, FIFO, pasta | passou |
| E1.3465: poder repetir | mesmos testes e CT-06 | branch que sobra, com e sem commit | passou; A1 e A2 |
| Sem o que migrar, segue gravando | `test_sem_o_que_migrar_segue_gravando_a_versao` e CT-01, CT-02 | `.claude` ausente, sandbox desligado | passou |
| Link simbólico recusado, FIFO não trava | `Migracao0505` | atalho, arquivo especial | passou (CI) |

## Cenários e resultado real
Projetos temporários em `$TMPDIR`, com HOME próprio, pelo `bin/forge-upgrade` do head.

| Cenário | Resultado |
|---|---|
| CT-01 settings bom | saída 0, versão 0.50.5, as duas entradas no fim do `denyWrite` |
| CT-02 settings ausente | saída 0, versão 0.50.5 |
| CT-03 chave repetida | saída 1, versão 0.50.4, arquivo intacto, motivo "chave repetida" |
| CT-04 JSON inválido | saída 1, versão 0.50.4, motivo com linha e coluna |
| CT-05 repetir sem corrigir | saída 1 de novo, versão 0.50.4 |
| CT-06a corrigir, voltar à origem, commitar, `git branch -d`, repetir | saída 0, aplicou (com e sem `develop`) |
| CT-06b corrigir e commitar na branch nova (última linha), voltar, apagar | `-d` recusa "not fully merged"; repetir e `--apagar-mesclada` dão "já existe" (saída 2); após `-D` a correção some e o erro volta |
| CT-06c repetir sem sair da branch nova | saída 2, versão não gravada |
| CT-07 `settings.local.json` quebrado, settings bom | saída 0, aplicou |

**A pessoa termina só com a mensagem?** Só se seguir a frase do meio (CT-06a), souber apagar a branch e souber que o comando é o `forge-upgrade`. Seguindo a última linha à risca (CT-06b), não termina sem descobrir sozinha que precisa levar a correção para a origem. O LEIA diz o caminho, mas a mensagem não aponta para ele.

## Mutação (CI)
Check-run `mutação (specs do diff)` do head, verde, spec `tests/mutantes/v049-upgrade-para-sem-migrar.json`:

```
base=bdc2e194a4fb048b2b4e87188f0e1ce67d9c0cf6 mb=bdc2e194a4fb048b2b4e87188f0e1ce67d9c0cf6
migrations/0.50.5/migrar:36 morreu (settings ou .claude que não abre)
migrations/0.50.5/migrar:92 morreu (settings fora do formato)
```

As duas linhas de guarda mudadas têm mutante. `bin/forge-mutante --cobertura --base` não apontou condição sem mutante.

## Vermelho antes do verde
`bin/forge-testes --vermelho bdc2e194a4fb048b2b4e87188f0e1ce67d9c0cf6 --modulos test_migracao_0_50_5`:

```
vermelho: base=bdc2e194a4fb head=9705484dd463 módulos=test_migracao_0_50_5 (restrito por --modulos)
revertidos à base: bin/forge-testes, changelog.d/v049-upgrade-para-sem-migrar.md, migrations/0.50.5/LEIA.md, migrations/0.50.5/migrar
Migracao0505.test_ilegivel_ou_com_tipo_errado_avisa_e_nao_altera · H=ok · B=falha · prova (asserção)
Migracao0505.test_leia_resume_para_o_forge_upgrade_e_diz_o_passo_da_pessoa · H=ok · B=falha · prova (asserção)
Migracao0505.test_pasta_sem_permissao_de_leitura_avisa_e_nao_altera · H=ok · B=falha · prova (asserção)
Migracao0505.test_settings_que_nao_e_arquivo_comum_avisa_sem_travar · H=ok · B=falha · prova (asserção)
UpgradeParaSemMigrar.test_arquivo_que_nao_e_comum_nao_grava_a_versao_e_corrigido_aplica · H=ok · B=falha · prova (asserção)
UpgradeParaSemMigrar.test_com_migracao_anterior_ja_commitada_na_branch_que_sobrou · H=ok · B=falha · prova (asserção)
UpgradeParaSemMigrar.test_fora_do_formato_nao_grava_a_versao_e_corrigido_aplica · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=10; prova (asserção)=7
```
