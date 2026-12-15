---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-deps-modelo
commit: 331c11b0e388e65dd52257a7969170f750704c67
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2398, PR 1535, corte C6a do COPIA-LEVE-DISCO)

Gatilhos: controles do Forge (`bin/forge-copia`), dependência de terceiros reaproveitada entre cópias, remoção de pasta, git sobre pasta que o agente escreve.

- ci: 331c11b0e388e65dd52257a7969170f750704c67 verde

Lido: o diff `origin/develop...331c11b0` em `bin/forge-copia`, `bin/forge-testes`, `stacks/node-react/` e `tests/test_forge_copia_deps.py`, contra as linhas C6a da tabela de ataques e a seção "Na cópia (C6a, dentro do sandbox)" de `docs/arquitetura/copia-leve-disco.md`. Os commits depois do Revisar-sha (e478ea1b, 3b2d775e) só tocam `docs/qa/` e `docs/reviews/`. Rodei `tests/test_forge_copia_deps.py` no Revisar-sha: 21 testes, OK.

## Ataques do C6a
| Ataque do desenho | Barrado por | Teste |
|---|---|---|
| modelo noutra montagem ou sem reflink | `bin/forge-copia:439` (mesmo `st_dev`) e `--reflink=always` sem volta para cópia cheia | `test_modelo_noutra_montagem_nem_tenta_o_clone`, `test_sem_reflink_instala_a_propria` |
| modelo alterado depois da âncora | `bin/forge-copia:405`: confere o resultado no `.novo` (caminho, tipo, modo, tamanho, mtime, sha256, alvo de link) contra a âncora, nunca contra o modelo | `test_modelo_alterado_depois_da_ancora_instala_a_propria` |
| pacote local mudado sem mudar o lockfile | id de árvore do git de cada dependência local na chave | `test_pacote_local_mudado_sem_mudar_o_lockfile_muda_a_chave` (ver A1 para a resolução do caminho) |
| dependência local fora da cópia | `bin/forge-copia:341`: `realpath` dentro do topo da cópia, senão recusa a chave | `test_dependencia_local_fora_da_copia_recusa_a_chave`, `test_dependencia_local_fora_do_git_recusa_a_chave` |
| link no modelo, em `deps/`, no `.novo` ou na âncora | `bin/forge-copia:435` (`islink` nos três níveis), `O_NOFOLLOW` na âncora, no lockfile e na config, `lexists` do `.novo`, e o inode do `.novo` conferido depois do clone | `test_link_no_modelo_ou_no_novo_nao_e_seguido`, `test_novo_ja_na_copia_nao_e_seguido`, `test_novo_trocado_por_link_durante_o_clone_e_recusado`, `test_ancora_como_link_nao_e_lida`, `test_config_da_chave_como_link_nao_e_lida` |
| interrupção no meio do clone | a pasta só aparece pelo `rename` atômico (`bin/forge-copia:411`); `.novo` que sobra fica no exclude e bloqueia o modelo na próxima vez | `test_interrupcao_no_meio_do_clone_nao_deixa_metade` |
| pasta de dependências no git | a pasta e o `.novo` no `info/exclude` da cópia antes do clone (`bin/forge-copia:394`, `O_NOFOLLOW`) | `test_pasta_de_dependencias_fica_fora_do_git_da_copia` |

Os TOCTOU que sobram (o modelo trocado entre o `islink` e o clone) caem na conferência do resultado contra a âncora, que está fora do `allowWrite`. A limpeza do `.novo` usa `unlink` se ele virou link e `shutil.rmtree`, que não segue link. O clone por blocos não leva xattr nem ACL (`--preserve=timestamps,links`). Hoje nenhum código grava modelo nem âncora (isso é do C6b e do C7), então o caminho novo fica inerte até lá.

## Achados
- A1 (recomendado) bin/forge-copia:341 · não explorável: o `link:` do lockfile da stack é relativo ao importador, mas o código resolve na pasta do lockfile. Importador aninhado com `../` recusa a chave (sonda S1: None); `link:lib` sob o importador `apps` vira `lib` da raiz (S2), e a chave usa a árvore errada.
- A2 (recomendado) bin/forge-init:232 · não explorável: `.forge/deps/` (e `.forge/wt/`) fora dos `ignorados` do projeto, que o desenho (linha 110) põe no C6a. Nada cria `.forge/deps/` antes do C7; até lá, nada a versionar. Correção: somar os dois aos `ignorados` no C6a ou, no máximo, no C7.

## Sondas

## Detalhe dos achados
**A1** · evidência: `bin/forge-copia:341` junta cada `link:` à pasta do lockfile. Sonda local, chamando `locais()` do script: o importador `apps/web` com `link:../lib` dá `None` (a chave é recusada e a cópia instala a própria); o importador `apps` com `link:lib` dá `['lib']` em vez de `apps/lib`. · caminho de ataque: nenhum. A chave errada só escolhe outro modelo, e qualquer modelo precisa bater com a âncora, que só o atalho grava. O dano é de correção: um modelo velho numa coincidência rara, ou o ganho perdido em monorepo com importadores aninhados. · severidade: baixa. · correção mínima: resolver o `link:` pela chave do importador (a pasta do importador relativa à do lockfile) ou recusar a chave quando houver `link:` sob importador diferente da raiz. · esforço: P · dono: `tech-lead`.

**A2** · evidência: `bin/forge-init:232` lista só `.forge/run/`, `.forge/perfil`, `.forge/novo-projeto.json`, `.forge/onboarding.md` e `.forge/ordens/`. · caminho de ataque: quando o C7 promover um modelo para `<projeto>/.forge/deps/<chave>/`, um `git add -A` na raiz do projeto versiona centenas de MB de código de terceiros e pode enviá-lo ao remoto. Hoje a pasta não existe. · severidade: baixa. · correção mínima: somar `.forge/deps/` e `.forge/wt/` aos `ignorados` (os dois ramos, `.gitignore` e `info/exclude`), com teste do `forge-init`. · esforço: P · dono: `tech-lead`.

Fica para o parecer do C7: o C6a confia na âncora para os alvos de link do modelo. A recusa de link que sai da cópia é do C7, e eu a confiro lá.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `tests/test_forge_copia_deps.py` no Revisar-sha, uma sonda local em `locais()` (sem rede), `gh run view` do CI do Revisar-sha. Sem reflink nesta estação; o clone real por blocos fica com os testes, que usam o `cp` falso.
