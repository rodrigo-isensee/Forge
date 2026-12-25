---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-submodulo
commit: 68dbd6be5fcf735611fe2e10e46d078715824d16
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, limpeza que guarda a cópia com submódulo (E900.205, PR 1764)

**Veredito:** aprovado, sem achado no diff. **Afrouxamento real: não.** Em `bin/forge-copia`, o diff só acrescenta dois motivos para a cópia ficar (`bin/forge-copia:1189-1195`); nenhum motivo anterior saiu, e nada que ficava na develop passa a sair.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer foi pedido pelo risco de perda de trabalho.

## Achados

## Sondas

## O que foi conferido
Sondas em repositório de brinquedo, com pasta pessoal, registro e remoto temporários, no head e na develop `6f4aec9951e982d312a8a2ec26bcead26eb21f50`, em clone e worktree.

1. **Cópia com submódulo no índice e trabalho dentro dele.**
   - No head, ficou no `limpar`, no `varrer --apagar` e no `varrer --enviadas --apagar`, com o motivo novo.
   - Na develop, saiu só no `limpar`; nos dois modos do `varrer` já ficava, na conferência final. Confere com o relato do autor.
   - A cópia limpa de controle saiu nos três caminhos, nas duas versões: a sonda não passa à toa.
   - No `--entregues`, não medi: vi por leitura que ele passa pela `conferida` (`bin/forge-copia:1242`), e há teste que já existia, `test_submodulo_com_filtro_fica_sem_rodar_o_filtro`.
   - A guarda cobre o submódulo que está no índice, que é o escopo declarado. O limite desse alcance é igual na develop, não piora com o PR e foi relatado à parte.
2. **A exceção da sombra é segura.** O único chamador que passa `sombra=True` é a `conferida` (`bin/forge-copia:1698`), que lê o mesmo índice antes e recusa tanto o submódulo quanto a leitura que falha (`bin/forge-copia:1695-1697`). Medido em clone e worktree, nos dois casos: recusou sem chegar a chamar a `sujeira`.
3. **A leitura do índice não executa o que a cópia define.** Usa o prefixo `g`, com a blindagem de `bin/forge-copia:145`. Com monitor de arquivos, filtros, conversor, paginador, apelido e ganchos hostis na config da cópia, a leitura não acionou a isca e não regravou o índice; um `git status` sem a blindagem, de controle, acionou.
4. **Erro e formato.** A leitura que falha segura a cópia (`test_ls_files_stage_que_falha_fica`, falha simulada). Com o `-z`, nome de arquivo com quebra de linha não imita submódulo (`test_sem_submodulo_o_nome_que_imita_o_gitlink_sai`). A mensagem não imprime conteúdo vindo do índice.
5. **Repetição antes de apagar.** O `limpar` chama a `sujeira` duas vezes, a segunda logo antes da remoção (`bin/forge-copia:1271`), então a recusa nova vale nas duas.

**Custo aceito, sem risco de segurança:** projeto com submódulo não tem cópia limpa apagada sozinha. O custo é disco, e a recusa diz o que fazer.

## CI e mutação
No head `68dbd6be5fcf735611fe2e10e46d078715824d16`: a suíte (10 partes), a instalação e a catraca passaram; só o check `bateria` esperava parecer. O job `mutação (specs do diff)` de `tests/mutantes/v052-limpar-submodulo.json` passou; a spec cobre três guardas: o submódulo no índice, a falha da leitura e a condição sem a sombra. Aqui rodei só as classes `Submodulo` e `MarcaNoIndice` de `tests/test_forge_copia_varrer.py`: 14 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código, git 2.53.0 e sondas locais; a suíte inteira e a mutação não rodaram aqui.
