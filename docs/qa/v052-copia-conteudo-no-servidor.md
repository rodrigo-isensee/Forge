---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-copia-conteudo-no-servidor
commit: 965a55f5ff61505ee18e144aa5fa786fc5edc6a1
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: conteúdo que já está no servidor não segura a cópia (v052, E900.1464, PR 2049)

Aprovado, com um recomendado de texto. Nas sondas, nenhum conteúdo de arquivo só local se perdeu.

afrouxamento real: sim. A limpeza passa a soltar cópia com commit local fora do origin quando as mudanças dele já estão num commit do servidor; antes, qualquer commit local segurava. É o que a decisão do dono pede. O que se perde está abaixo.

- ci: 965a55f5ff61505ee18e144aa5fa786fc5edc6a1 verde

Checks concluídos e verdes fora o status `bateria (espera parecer)` e o agregado `pareceres`, que esperam os pareceres.

## Achados
- A1 (recomendado) changelog.d/v052-copia-conteudo-no-servidor.md:2 · "a combinação que nenhum commit do servidor tem" só vale dentro de um commit; dois commits com cada arquivo numa branch do servidor saem (S1). Dizer "a combinação feita num mesmo commit"; idem em bin/forge-copia:73.

## O que se perde e o que não se perde
Perde-se o commit local como objeto da cópia: mensagem, autor, datas, assinatura, sha e pais. Perdem-se também a ordem e o agrupamento entre commits locais, as branches e tags locais do clone, com a mensagem da tag, e o reflog que vai com a pasta. Na worktree, a branch fica no repositório principal.

Não se perde conteúdo de arquivo: cada mudança solta (modo, conteúdo e caminho, antes e depois) está num commit de uma branch do origin ou do PR mesclado. Seguram a cópia o que as sondas S2 a S12 mostram e, pelos testes, a versão intermediária, o desfazer só local, o commit vazio, o clone raso com commit local e o servidor que não responde.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Parecer levado por cherry-pick deixa a cópia sair | `test_parecer_levado_por_cherry_pick_sai_em_todo_modo` | clone e worktree, três modos | passou |
| Versão intermediária segura | `test_versao_intermediaria_que_so_a_copia_tem_fica` e `..._so_no_reflog_fica` | reflog | passou |
| Arquivo não rastreado segura | `test_arquivo_nao_rastreado_fica` | status | passou |
| Conteúdo só da cópia segura | `test_conteudo_que_nao_foi_ao_servidor_fica`, `test_um_commit_levado_e_outro_nao_fica` | um de dois commits | passou |
| Servidor que não responde segura | `test_servidor_que_nao_responde_fica`, `test_ls_remote_que_falha_depois_de_responder_fica`, `test_busca_que_falha_fica` | falha com saída | passou |
| Arquivo escrito durante a consulta segura | `test_escrita_durante_a_consulta_ao_servidor_fica` e sondas S11 e S12 | arquivo, commit, stash, branch | passou |

## Sondas
- S1 · a.md e b.md num commit cada, cada um numa branch do servidor · espera: sai, sem perda de conteúdo · obtido: saiu em limpar, varrer e --enviadas
- S2 · commit levado e mais um stash · espera: fica · obtido: ficou nos três modos
- S3 · commit só numa outra branch local · espera: fica · obtido: ficou nos três modos
- S4 · git notes no commit levado · espera: fica · obtido: ficou
- S5 · arquivo preparado, e arquivo ignorado · espera: fica · obtido: ficou
- S6 · junção limpa só local · espera: fica · obtido: ficou
- S7 · junção com arquivo próprio, com e sem commit vazio depois · espera: fica · obtido: ficou
- S8 · enxerto em info/grafts · espera: fica · obtido: ficou, pelo aviso do git
- S9 · tag anotada no commit levado · espera: sai e perde a tag · obtido: saiu nos três modos
- S10 · worktree solta com versão só no reflog do HEAD · espera: fica · obtido: ficou nos três modos
- S11 · stash feito durante a consulta · espera: fica · obtido: ficou
- S12 · branch com commit criada durante a consulta · espera: fica · obtido: ficou
- S13 · commit levado e depois só a mensagem emendada · espera: fica, pela mudança repetida · obtido: ficou

## Vermelho e mutação
As sondas e os testes usaram repositórios descartáveis; nenhuma cópia de verdade foi apagada nem ensaiada.

`bin/forge-testes --vermelho 38a4e64fbbc09d3d2c5e852a84ab80b6f26a167b --modulos test_copia_conteudo_no_servidor`, saída:

```
vermelho: base=38a4e64fbbc0 head=965a55f5ff61 módulos=test_copia_conteudo_no_servidor (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-copia-conteudo-no-servidor.md
contagem: não prova (passa na base)=18; prova (API ausente)=1; prova (asserção)=10
```

Os 29 passam no head. Os 18 que passam na develop não podiam falhar nela: ela segurava todo commit local, e eles conferem que a cópia segue presa (ou, num, que o clone raso com tudo enviado sai). O que os prova é a mutação: 11 são citados em mutantes das specs; dos outros 7, numa cópia que solta qualquer commit local, 6 falharam e `test_arquivo_nao_rastreado_fica` passou, por ser controle da guarda de status, que o diff não muda.

`--cobertura --base 38a4e64f`: todas as linhas de guarda mudadas estão cobertas. Os checks `mutação (specs do diff)` das cinco specs estão verdes no mesmo head; o `forge-mutante` local não foi rodado.

À mão: o teste mudado de `test_forge_copia` e o mapa de `test_testes_tocados` (28 testes, OK). O teste mudado passa a usar um servidor à parte; o que ele exige não muda.
