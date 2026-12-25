---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ferramentas-git-neutro
commit: b556c12c5479afd05310fe377468e179bb56061d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v049 (as ferramentas de teste leem o git pelo caminho protegido, PR 1737)

Etapa E1.3972, revalidação. Substitui o parecer da E1.3932, que aprovou 0ac491db9e78d9b23f4d99779743ec1927a6453e. Delta lido: 0ac491db9e78d9b23f4d99779743ec1927a6453e até b556c12c5479afd05310fe377468e179bb56061d, isto é, a junção da develop (90e20011c), 475ba4c93, 1f0e0f46a e b556c12c5. O resto da entrega vale pelo parecer anterior, que leu o diff inteiro.

## Achados
- A1 (recomendado) bin/forge-testes:1589 · Já estava no parecer anterior e segue igual: o resumo do `--regerar` ignora o código de saída do git; se o diff falha, não sai nada e nenhum aviso. Visto na leitura. O veredito do comando não muda; basta avisar.

## Parecer
Aprovado, com um recomendado que não devolve a entrega.

### A junção guardou as duas partes do mapa e nada da develop se perdeu?
Sim. Refiz a junção e comparei com o que foi gravado. O conflito era em dois pontos de `bin/forge-testes`:
- lista `FORGE_CHECK`: ficaram a linha dos cinco módulos desta entrega e `test_pre_push_arvore_conferida`, da develop;
- `MAPA`: ficaram a regra nova de `scripts/anotar-motivo.py`, da develop, e as de `bin/forge-testes` e `bin/forge-mutante` com `test_ferramentas_git_neutro`, desta entrega. Fora esse módulo, as duas regras são iguais às da develop.

Comparei também as linhas que a entrega muda, fora de `docs/`, contra a base antiga e contra a nova (9605c02d96336cd492391ff8ed0c0a9037bad930). A única diferença são as mudanças dos três commits seguintes. Nada da develop saiu.

### Os dois pontos chamam o git protegido, e algum teste cai se a proteção sair de lá?
Sim, nos dois:
- `bin/forge_apoio_testes.py`: `git_lido` chama o `git()` do `bin/forge-check`;
- `bin/forge_erros.py`: `_git` chama o mesmo `git()`.

O `git()` põe `diff.submodule=short` em toda chamada, e essa opção vence a configuração da cópia lida. A opção repetida nos dois pontos era redundante.

Tirei a opção do `GIT_NEUTRO` numa árvore temporária. `test_diff_entre_commits_nao_entra_no_submodulo` cai na leitura do `forge-mutante`. Como ele para na primeira falha, rodei a parte do `forge_erros.py` num caso separado, e ela também cai, pela marca da isca. O teste desta entrega prova, então, os dois pontos.

### As mudanças em testes e specs seguem provando o mesmo?
Sim:
- **Dois mutantes retirados** (a opção repetida em cada um dos dois pontos): sem a linha, não há o que trocar. A guarda está em `bin/forge-check:650`, com mutante declarado em `tests/mutantes/v049-git-neutro-gancho-da-config-4.json`. O teste que os dois citavam continua, sem mudança.
- **Isenção da busca** (`tests/mutantes/v049-ferramentas-git-neutro-3.json`): só o número da linha mudou, e a 1472 da base nova é a mesma condição.
- **`tests/test_mapa_calculado.py`**: a árvore de brinquedo passa a copiar o `forge-check`, de que o `forge-testes` agora depende. Nenhuma asserção mudou.
- `forge-mutante --cobertura` contra a base nova: todas as condições novas cobertas e as mesmas duas isentas.

### O corpo do PR confere?
Sim. São 25 mutantes (7, 7, 7 e 4 nas quatro listas) e nove antigos atualizados, um deles apontando para `bin/forge-check`. O limite de 60 s está dito como mudança de comportamento, com o risco em máquina carregada, e confere com o código: a busca da base e o `forge_erros.py` já o tinham; as outras leituras, não.

### Há afrouxamento real?
afrouxamento real: não. Comparado com a develop, nenhuma recusa, limite ou teste saiu. A opção retirada continua aplicada pelo `git()`. Segue valendo o que o parecer anterior registrou e o PR declara: mudança não commitada dentro de submódulo vira aviso em vez de contar como árvore mudada, e a troca de commit do submódulo continua contando.

### Testes
Rodados aqui, no head: `tests.test_ferramentas_git_neutro`, `tests.test_mapa_calculado` e `tests.test_git_neutro.DiffEntreCommits`: 43 testes, OK. A mutação foi lida no CI, não repetida.

- ci: b556c12c5479afd05310fe377468e179bb56061d verde
Run 51820051793: suíte 1 a 10, instalação, verificações longas e as onze listas de mutação do diff. Pendente só a espera deste parecer.
