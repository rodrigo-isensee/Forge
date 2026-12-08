---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-apagar
commit: 0acfe874bbe387d21d3f798b639ce01f5f1cfc15
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (PR 1294, varrer --apagar, volta 2, E1.894)

Revalidação por delta (`R-REVIEW`): `forge-check parecer delta` de 6ce630fd..0acfe874; no domínio só `bin/forge-copia` (`sujeira` `:348` e `conferida` `:637-642`). A rodada anterior fica no git (3a8dba0f). CI do head 0acfe874: todos os checks da suíte verdes, instalação inclusa (`gh pr checks 1294`); só `bateria (espera parecer)` pendente, que espera este parecer. Testes do delta, um por vez (`FORGE_SUITE_PROCS=1`): `test_s2_submodulo_na_janela_fica` OK, `test_s2_submodulo_depois_da_leitura_do_indice` OK, `test_s1_j1_filtro_na_janela` OK.

## Gatilhos
Gatilhos: remoção de pasta fora do sandbox, git sobre cópia que o agente escreve (config da cópia, A7), trava e estado fora do sandbox

## Achados
- A2 (recomendado) bin/forge-copia:660 · aberto, sem mudança no delta: o rename sai de `real` por caminho e a conferência depois dele (dentro, `:661`) e a volta rodam por caminho; usar o fd da pasta das cópias e do .lixo.

## Sondas

## Detalhe dos achados
**Estado dos achados anteriores.** A1 (submódulo, S2): fechado, com duas barreiras. (1) `conferida` (`:639-641`) lê o índice pela sombra (`ls-files --stage`, que não roda filtro) e a cópia com qualquer entrada 160000, ou com índice que não abre, fica (falha segura). (2) O `status` da sombra (`:348`) leva `--ignore-submodules=all` sempre que há `rede`, e `remover` (`:649`) sempre a passa: o git não desce no submódulo mesmo com o gitlink gravado depois da leitura do índice. A S2 virou teste nas duas janelas, clone e worktree (`test_s2_submodulo_na_janela_fica`), e na corrida entre a leitura do índice e o status (`test_s2_submodulo_depois_da_leitura_do_indice`). Conferi que este último pega a barreira (2): sem o `--ignore-submodules=all`, na minha cópia, ele falha (a marca aparece); restaurado, passa. Na worktree, um gitlink populado gravado depois da conferência faz o `worktree remove` (`:657`, sem `--force`) recusar antes do status filho: falha segura. O cartão do parecer anterior (o mesmo `status` sem a sombra no `varrer --seco` e no `limpar`) segue fora do delta, com o `tech-lead`.

**A2 (baixa), aberto.** Código igual. Lido de novo: se a pasta das cópias (gravável pelo sandbox) for trocada por um link entre a conferência (`:649`) e o rename (`:660`), o rename e a conferência de `dentro` resolvem o link. Não sondei e não marco como não explorável: pode tirar do lugar uma pasta fora do alcance de escrita do sandbox. A segunda conferência pela sombra e a volta reduzem o efeito. Correção mínima: abrir a pasta das cópias por fd uma vez e usar `src_dir_fd` no rename e na volta. Esforço: P. Dono: `tech-lead`. Pela `R-SEGURANCA`, volta ao autor antes do merge.

**Caminho para executar filtro fora do sandbox no head:** nenhum dos lidos. Config e `info/attributes` da cópia (sombra), include/includeIf (releitura), `GIT_CONFIG_*` herdado (`env -i`), commondir da worktree (J11), submódulo (índice e `--ignore-submodules=all`), rede no principal e `principal_confiavel` seguem barrados.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do delta, os três testes acima e uma troca local e desfeita no `:348` para ver o teste falhar (temporários só no scratchpad; nenhuma cópia real tocada). Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna). O delta não traz segredo, dependência nem workflow.
