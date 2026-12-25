---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-projeto-com-filtro
commit: 380bc76ed55f1e5610c1d667758a4df189a53bfc
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-25
---
# QA: atualizar projeto com filtro do git na própria config (PR 1776, E900.282)

**Aprovado.** A sequência da abertura e a atualização à mão passam em projeto com filtro. O que deve ser recusado segue recusado. O motivo ajuda no `forge atualizar` para mudança, arquivo novo e submódulo; no arquivo só com a data mudada a mensagem não ensina a saída (A1).

afrouxamento real: não (contra a develop: a conferência passa a aceitar só o arquivo por filtro que segue como o git o gravou; mudança, arquivo novo, item no índice e submódulo em outro commit têm a mesma decisão; sem filtro, nada muda)

- ci: 380bc76ed55f1e5610c1d667758a4df189a53bfc verde

Check-runs do sha: todos com sucesso ou pulados, inclusive as dez partes da suíte, `teto de pulados`, `catraca` e a mutação das duas specs do diff.

## Achados
- A1 (recomendado) bin/forge-upgrade:197 · arquivo por filtro só com a data mudada: a recusa não diz que `git status` resolve e, com ele vazio, "commite ou guarde" não ajuda; o `forge atualizar` (bin/forge-atualizar:82) sugere `forge desfazer`. O limite está aceito e escrito no PR; falta a mensagem.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Abertura: cópia nova e atualização em seguida | CT-01, CT-02 | índice recém-gravado | passou |
| Atualização à mão | CT-03 | arquivo recém-gravado ou recém-tirado do git | passou |
| Mudança real, arquivo novo e submódulo em outro commit recusados | CT-04, CT-05 | troca do mesmo tamanho com a data devolvida | passou |
| Só a data mudada recusado, dito no corpo e no fragmento | CT-06 | limite aceito | passou |
| Projeto sem filtro não muda | CT-07 | sem filtro | passou |

## Cenários e resultado real
Repositórios de brinquedo, com filtro de mentira na config local, que troca o conteúdo guardado. "Base" é d4b561793; o código de produção do head é o de a3ac21421 (o commit seguinte só muda um teste).

- CT-01, cópia nova com 40 arquivos filtrados: `forge-upgrade --simular` 20 vezes, base saiu 2 em 19 e head saiu 0 em 20. De verdade, 8 vezes: base 2 em 8, head 0 em 8, com a pasta limpa e o guardado igual.
- CT-02, projeto marcado como 0.1.0 e como 0.30.0, atualização com as migrações: base 2, head 0 nos dois, pasta limpa, arquivo e guardado intactos.
- CT-03, pelas duas conferências (`forge-atualizar` e `forge-upgrade`): commit em seguida (6 vezes), `checkout` do arquivo, troca de branch ida e volta e clone novo. A base recusou em todos; o head aceitou em todos. Também passou com nome com espaço, acento e quebra de linha, subpasta, filtro de nome com ponto e `=`, e a leitura não regravou o índice.
- CT-04, recusados pelo head e pela base: conteúdo novo; mesmo tamanho com a data devolvida, no lugar e por troca de nome; esvaziado; apagado; modo executável; virou link; arquivo novo; no índice sem commit; no índice e mudado depois; intenção de adicionar; renomeado; troca do mesmo tamanho logo após o `git add` (5 vezes).
- CT-05, submódulo em outro commit, com e sem filtro: os dois recusam; o `forge atualizar` nomeia a pasta e diz como resolver.
- CT-06, só a data: os dois recusam; depois de `git status`, os dois aceitam. O corpo do PR e o fragmento dizem o limite e a saída.
- CT-07, sem filtro (limpo, só a data, mudado): base e head iguais.

## Testes, vermelho e mutação
- `python3 -m unittest tests.test_atualizar_git_neutro` em a3ac21421: 35 testes, OK.
- Mutação: no head a3ac21421 o CI acusou um sobrevivente na guarda da lista vazia (`bin/forge_versoes.py:559`); o commit 380bc76ed aperta o teste, e a mutação das duas specs passou no CI. Local: `forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado` (duas tentativas).
- `forge-mutante --cobertura --base d4b561793`: as condições mudadas em `bin/forge_versoes.py` saem como cobertas; nenhuma sem mutante.

```
vermelho: base=d4b561793e67 head=380bc76ed55f módulos=test_atualizar_git_neutro (restrito por --modulos)
revertidos à base: bin/forge_versoes.py, changelog.d/v052-atualizar-projeto-com-filtro.md
mantidos no HEAD: tests/mutantes/v052-atualizar-projeto-com-filtro-2.json, tests/mutantes/v052-atualizar-projeto-com-filtro.json, tests/test_atualizar_git_neutro.py
FiltroDoProjeto.test_arquivo_fora_do_filtro_segue_a_leitura_do_git · H=ok · B=erro · prova (API ausente)
FiltroDoProjeto.test_cada_dado_do_indice_conta · H=ok · B=erro · prova (API ausente)
FiltroDoProjeto.test_indice_que_nao_se_le_para · H=ok · B=falha · prova (asserção)
FiltroDoProjeto.test_mudanca_real_e_arquivo_novo_seguem_recusados · H=ok · B=falha · prova (asserção)
FiltroDoProjeto.test_recem_gravado_e_recem_tirado_do_git_estao_limpos · H=ok · B=falha · prova (asserção)
FiltroDoProjeto.test_submodulo_em_outro_commit_segue_recusado · H=ok · B=falha · prova (asserção)
FiltroDoProjeto.test_worktree_nova_e_atualizacao_em_seguida · H=ok · B=falha · prova (asserção)
```

## Limites
- Não rodado: `forge atualizar` e abertura de ponta a ponta com sessão real, filtro de arquivos grandes de verdade e outro sistema de arquivos.
- O limite do relógio descrito no PR não foi reproduzido nem descartado.
