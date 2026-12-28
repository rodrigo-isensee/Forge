---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-forge-init-link-2
commit: cce448f570de63b6360b082aba1dca2b688da619
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049-forge-init-link-2 (E1.4156, PR 1843)

Primeira rodada, sobre o diff inteiro contra a base `899c03fe`: `bin/forge-init`, o teste, a spec de mutantes e o fragmento do changelog.

## Gatilhos
Gatilhos: configuração (o `forge-init` grava o settings do projeto, o `core.hooksPath` e, com `--sem-versionar`, o `exclude` do repositório).

## O que foi conferido
- **Pasta pessoal e raiz do sistema** (`bin/forge-init:49-53`): a conferência roda antes de qualquer gravação e compara a pasta real, não o texto do caminho. Sai com código 2 e mostra o caminho por `%q`. Testes: `test_pasta_pessoal_como_destino_e_recusada_por_qualquer_caminho` e `test_raiz_do_sistema_como_destino_e_recusada`.
- **`exclude` por link** (`bin/forge-init:213-218`): conferido junto das outras recusas, antes de gravar. O caminho montado aponta para o mesmo arquivo de antes no repositório comum, na subpasta e na worktree. Testes: `test_exclude_por_link_e_recusado_antes_de_mudar` e `test_sem_versionar_grava_no_exclude_do_repositorio_e_da_worktree`.
- **Sondas, base e head lado a lado:** 38 casos. Os 22 em que a recusa é esperada saem com código 2 no head, sem mudar o projeto nem o alvo. Os 10 legítimos instalam nos dois: repositório, subpasta, atalho fora de repositório, projeto dentro da pasta pessoal, nome com espaço, ambiente sem `HOME` ou com `HOME` inexistente, `--sem-versionar`, pasta `info` por link e `exclude` por link sem a opção. Os 6 restantes são de limite, têm o mesmo resultado na base e no head, e foram ao relatório da etapa.
- **Quem chama:** o `forge adotar` já recusa os mesmos destinos e trata a saída diferente de zero do `forge-init`, com a orientação para voltar.

afrouxamento real: não. O diff só acrescenta recusas; nenhuma guarda sai. O caminho do `exclude` passou a ser calculado antes, e o arquivo gravado é o mesmo.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. As observações sem bloqueio foram ao Jarvis pelo relatório da etapa.

Suíte: CI do PR 1843 no head revisado, lido por `gh pr checks` e `gh run view`: suíte 1 a 10, instalação, mutação da spec do diff, teto de pulados, catraca e bateria (passos, pareceres, verificações longas) verdes; pendente só `bateria (espera parecer)`. O commit seguinte da branch traz só o parecer do QA.
- ci: cce448f570de63b6360b082aba1dca2b688da619 verde

Ferramentas: leitura estática do diff, `shellcheck` sem aviso em `bin/forge-init` e sondas em pasta descartável, com HOME falso. `tests.test_forge_init_destino`: 15 de 15 no head. A raiz do sistema foi sondada só com stack inexistente, para nada ser gravado nela. O `gitleaks` não está no ambiente; na leitura, o diff não traz segredo nem dependência.
