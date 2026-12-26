---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-config-da-copia
commit: 5e029e594bca225d77afa753ad3be1856e5d0cc6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052-limpar-config-da-copia (PR 1805, E900.472)

Gatilhos: segredos e configuração (o motivo impresso pode repetir credencial da config)

- ci: 5e029e594bca225d77afa753ad3be1856e5d0cc6 verde

Delta lido: `cdcfcfa6d..5e029e594` (`forge-check parecer delta`), mais o diff dos testes e dos mutantes. O que o parecer anterior já aprovou segue valendo.

afrouxamento real: não. O delta só acrescenta uma releitura que faz a cópia ficar e tira texto do motivo. A lista permitida e o `BLINDADO` não mudaram, e nenhuma cópia que ficava passa a sair.

## Achados anteriores
- **Segurança A1 (bloqueante): fechado.** `sem_endereco` (`bin/forge-copia:1566`) troca por `***` a parte do nome com `://` ou `@`. Testes no `limpar`, no `varrer --seco` e no `forge-fechar`.
- **Segurança A2 (recomendado): fechado.** `config_fora` é relida depois do `gh` e antes da busca na rede (`bin/forge-copia:1143`). Testes no clone e na worktree.
- **Review A1 e QA A2 (bloqueantes): fechados.** J4 e J5 põem a config logo antes da `sujeira`, e um teste novo cobre o fsmonitor da config global. Há mutante declarado para cada uma das duas opções do `BLINDADO`.
- **QA A1 (bloqueante): fechado**, é o mesmo A1 da segurança.
- **QA A3 (bloqueante): fechado** no commit `0afc17349`; a parte 3 da suíte está verde no head.

**Os testes caem sem o conserto?** Sim, pelo CI: o job de mutação da spec reprova com mutante sobrevivente e está verde neste head. A spec tira cada conserto acima, menos o de texto do QA A3.

## Respostas do brief
- **O motivo deixou de repetir valor, endereço ou credencial em todos os caminhos? Sim.** `limpar`, `limpar --seco`, `varrer`, `--entregues` e o fechamento tiram o motivo da mesma função, `config_da_copia`, que não devolve mais nenhum valor. A saída de erro do git é descartada (`ler`, `bin/forge-copia:1102`). O motivo também deixou de mandar listar a config inteira, que mostraria os valores.
- **A volta abriu algo novo? Não.** A releitura só roda `git config`, sem árvore, índice nem rede. Quando ela barra, a cópia fica.
- **Limite conhecido, sem achado:** nome de chave sem `://` nem `@` sai inteiro. Provei com `u:<valor>%40h.invalid:`, mas essa forma não serve como credencial para o git, então não há caminho de ataque.

## Provas e ferramentas
- CI do head: suíte (10 partes), mutação da spec, instalação e catraca verdes; só `bateria (espera parecer)` pendente.
- Rodado aqui: `ConfigDaCopia`, `MarcaNoIndice`, J4, J5 e `test_fechar_git_neutro` (82 testes, OK), e 11 formas de chave com valor falso em repositório de brinquedo.
- Não rodado aqui: os mutantes. O `forge-mutante` recusou duas vezes por uso de CPU da máquina; vale a conclusão do job no CI, cujo registro por mutante não pude abrir (rede do sandbox).
- Riscos aceitos: nenhum.
