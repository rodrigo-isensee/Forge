---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-com-filtro
commit: 8211c1ef62b1c9c022bc02288b92f116617df896
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, volta de versão em projeto com filtro na própria config (E900.439, PR 1808)

## Achados
- A1 (recomendado) bin/forge_versoes.py:650 · o corpo do PR diz "Muda um caso", mas a sonda mostra outros: igual ao objeto guardado e filtro configurado depois do commit (recusava, passa na conferência); arquivo novo escondido pela config (aceitava, recusa). Citar os três no corpo; "segue recusado" vira "passa a ser".
- A2 (recomendado) bin/forge-voltar-versao:151 · no caso de só a data mudada, a volta manda salvar ou desfazer; `forge-upgrade` e `forge atualizar` mandam rodar `git status` antes e não oferecem descartar. Dar à volta o mesmo aviso; o `pode_ser_so_a_data` de hoje dá False com submódulo pendente.
- A3 (recomendado) bin/forge-voltar-versao:170 · arquivo com filtro igual ao objeto guardado e ausente na branch de antes: a conferência passa, o plugin volta e a troca de branch falha (código 1). Sem perda: o ponto não é gasto, e desfazer e repetir conclui. A develop recusava antes de trocar o plugin.

## Sondas

## Parecer
**Aprovado.** A volta passa a conferir o projeto pela leitura que a atualização já usa, com menos código do que havia. Os três achados são recomendados e nenhum pede commit novo neste PR: o A1 se resolve editando o corpo.

afrouxamento real: não. Nenhuma regra, teste ou controle protegido perdeu exigência. Há dois casos em que a conferência aceita o que a develop recusava (A1); em nenhum a volta alterou o arquivo ou o pôs no registro.

- ci: 8211c1ef62b1c9c022bc02288b92f116617df896 verde

Run 51893236626: as 10 partes da suíte, a instalação e a mutação das 2 specs do diff verdes.

### A volta usa a mesma leitura do `forge-upgrade`, sem segunda versão?
Sim. `nao_salvas_alem_do_commit_de_submodulo` chama `estado(topo, "-unormal")`, a mesma chamada do `forge-upgrade` e do `forge atualizar`. O `git status` próprio que a volta tinha saiu. O que resta nela é só a exceção da volta: o submódulo registrado que apenas está em outro commit.

### Os testes antigos mudados provam ao menos o que provavam?
- **`test_arquivo_guardado_pelo_filtro_do_projeto_nao_e_mudanca`: sim, para o arquivo que ninguém tocou.** Na develop ele provava que o `a.dat` chegava à conferência como mudado e que a volta concluía. No head, prova que o `git status` da conferência mostra o `a.dat` e o submódulo, que a leitura deixa só o submódulo e que a volta conclui na branch de antes.
- **O que mudou de lado:** a montagem antiga usava só a data mudada e esperava a volta concluída. Esse caso agora é recusado, por decisão declarada no PR, e ganhou teste próprio, que confere a recusa, a mensagem e a liberação depois do `git status`.
- **`test_status_que_falha_nao_vira_arvore_limpa`: sim.** A falha é simulada no processo do git, e não mais na função auxiliar que a volta deixou de usar; a recusa exigida é a mesma.
- Os mutantes antigos foram apontados para as linhas novas sem perder guarda, e a spec está verde no CI.

### O corpo precisa citar o caso achado pela segurança?
Sim, como recomendação (A1). A decisão muda em relação à develop e o corpo afirma que só um caso muda. Repeti o caso na volta inteira:

| Situação | Resultado no head |
|---|---|
| Arquivo igual nas duas branches | volta concluída, arquivo intacto |
| Atualização já mesclada | volta concluída, arquivo intacto e fora do registro |
| Arquivo ausente na branch de antes | a troca de branch falha com o plugin já trocado, arquivo intacto (A3) |

### O que foi conferido
- `tests/test_voltar_versao.py` e `tests/test_atualizar_grava_git_neutro.py` no head: 32 testes verdes aqui.
- Sonda em repositório descartável, develop `c61f6ee2f` contra head, em 6 situações: projeto limpo volta nas duas; mudança real é recusada nas duas; as outras quatro são o caso de só a data mudada, declarado no PR, e os três do A1.
- Regras de leitura do `docs/engineering/praticas.md`: nomes, tamanho e duplicação sem ressalva; o fragmento do changelog existe. A segurança tem parecer próprio, aprovado.
