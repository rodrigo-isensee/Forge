---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-limpar-worktree
commit: 122b4b26fd8d13752cb42ef0e165437911abead2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049-fechar-limpar-worktree (E1.2995, PR 1603, primeira rodada)

Primeira rodada, sobre o diff `edd14bfe..122b4b26`: corte 2 do WORKTREE-REMOVE-LIMPAR-E-FECHAR. O passo 7 do `forge-fechar` deixa de usar `git worktree remove` e `prune` e passa a worktree ao `forge-copia limpar` do corte 1 (PR 1600, parecer `docs/security/v049-copia-limpar-worktree.md`). Fecha, no fechamento, o furo médio do parecer E1.2842: o link trocado no meio levava o alvo, fora do sandbox.

## Gatilhos
Gatilhos: controle do Forge que apaga pasta fora do sandbox (`forge-fechar`, passo 7), mitigação M13 de WORKTREE-REMOVE-SEGUE-LINK estendida ao fechamento, testes apagados com `afrouxa-regra` (R-CONFORMIDADE).

## Achados

## Sondas

## Lido
- **Saída da worktree.** `bin/forge-fechar:1067` chama o `forge-copia limpar` só com o diretório de pé, pelo `RODAR_CONFERIDO` com o `blob_copia` (`:529`, `:557`): roda os bytes conferidos com a develop, e o caminho trocado é recusado, nada roda. A decisão vem do registro relido (`:1068`), não do código de saída do `limpar` (o `|| true` só tira o fatal). Nenhum `git worktree remove` nem `prune` da worktree da branch sobra no arquivo; os de `:2060` e `:2191` são da cópia temporária do próprio script, sob `mktemp`, fora do corte.
- **Remoção de pasta fora da cópia.** O `limpar` resolve o caminho real e recusa o que fica fora da pasta das cópias ou é ela mesma (`bin/forge-copia:642-643`). O fechamento roda só no repositório do Forge, então a pasta é `~/.forge-contrib`. Antes, o `git worktree remove` apagava a worktree em qualquer lugar. Agora a de fora fica pendente: é mais estrito. O link para fora é o caso do teste `test_link_trocado_para_outra_pasta_nao_apaga_o_alvo` (`tests/test_fechar_limpar_worktree.py:35`): o alvo fica, código 3, pendência `forge-copia limpar`. O link para outra cópia dentro da pasta cai na `administracao` (`bin/forge-copia:701`), já sondado no parecer do corte 1. No pior caso, sai uma cópia que o `limpar` já apagaria sozinha: o atacante não ganha nada.
- **Registro órfão.** Com o diretório ausente, o `limpar` nem é chamado. O registro fica pendente com `git worktree prune` para o dono (`:1073`, `:1085`). O prune apaga só em `.git/worktrees`, que o sandbox não deixa o agente gravar: sem caminho realista. O mesmo vale para a administração que o `tirar_administracao` não tirou.
- **Comandos impressos.** A pendência (`:1091`), o aviso de quem está dentro da worktree (`:1053`) e o `--sem-limpar` (`:2991`) escapam o caminho com `%q`. O teste `test_c3_comandos_pendentes_escapam_o_nome_da_branch_e_o_caminho_da_worktree` (`tests/test_fechar_orfao.py:106`) cola as linhas num shell, com espaço e `;` no caminho, e confere os argumentos.
- **Git neutro.** `tests/test_fechar_git_neutro.py` tira as chamadas de git do `forge-copia` da conferência de config por chamada, porque ele tem a blindagem própria. A prova de efeito continua cobrindo todas: o fsmonitor e o gancho da cópia não rodam. Agora ela também confere que nenhum `worktree remove` saiu.

**Afrouxamento real: não, na proteção. Sim, no comportamento.** A poda automática dos órfãos de outras sessões acabou, e o órfão passa a deixar o fechamento com código 3. Isso tira uma operação destrutiva do script; não abre caminho de ataque. Os 7 testes que a catraca aponta como apagados ou renomeados protegiam o prune, que saiu inteiro: o `podar_orfaos`, a guarda do diretório de pé, a contagem e o log do prune. Cada um ganhou par no contrato novo, que é mais forte: "nunca prune" (`marcas("git worktree prune") == []` em `tests/test_fechar.py:1384`, `tests/test_fechar_orfao.py:67`, `:80` e `:92`, `tests/test_fechar_prune_sandbox.py:50` e `:74`, e `tests/test_fechar_limpar_worktree.py:31`). Nos 3 de valor esperado trocado (`test_fechar_git_neutro`, `test_fechar_orfao`, `test_fechar_r1_worktree`), o comando impresso troca `git worktree remove` por `forge-copia limpar`. O EBUSY falso vira `git worktree lock` real: a asserção de pendência, de código 3 e de pasta intacta fica.

Mutantes: `tests/mutantes/worktree-orfas.json` (inteira) e as entradas de `tests/mutantes/v046-fechar-lote-2.json` que saíram miravam só linhas apagadas. A spec nova, `tests/mutantes/v049-fechar-limpar-worktree.json`, cobre a chamada do `limpar` (`:1067`) e o comando do `--sem-limpar` (`:2991`). Em `tests/mutantes/v048-fechar-links-auxiliares.json`, o `de` ficou único e mantém a guarda do caminho do auxiliar na linha dos clones. A linha nova (`:1067`) não tem mutante de caminho. Uma troca dele cai no `blob_copia` e só deixa a worktree pendente: não é explorável, por isso não vira achado.

## Detalhe dos achados
Sem achado. Observações informativas, sem caminho de ataque:
- a pendência `forge-copia limpar` da worktree de fora da pasta das cópias é recusada de novo; o dono fica sem comando que funcione. O A1 do review já levou isso a cartão. Para a segurança, o risco é o dono voltar ao `git worktree remove` à mão: o cartão deve imprimir um comando seguro ou a leitura;
- `bin/forge-copia:1051` ainda cita "o prune do forge-fechar" (texto velho, já anotado no PR).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 122b4b26 (run 50530267552, `headSha` igual, `completed success`) verde: suíte 1 a 10, as baterias, a instalação, a mutação das três specs do diff e o teto de pulados. O vermelho é só a `catraca`, que espera os pareceres e o rótulo `afrouxa-regra` do dono.
- ci: 122b4b26fd8d13752cb42ef0e165437911abead2 verde

Ferramentas: leitura estática do diff, e o linter do script, sem aviso de nível warning em `bin/forge-fechar`. No 122b4b26, rodei `tests.test_fechar_limpar_worktree`, `tests.test_fechar_orfao` e `tests.test_fechar_prune_sandbox`: 23 testes, OK. A varredura de segredo não rodou, porque a ferramenta falta no PATH (lacuna registrada); o diff não traz credencial nem dependência.
