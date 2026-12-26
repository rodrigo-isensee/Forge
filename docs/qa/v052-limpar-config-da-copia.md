---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-config-da-copia
commit: cdcfcfa6d5bc39e0cb5e2be48405b39f032ab2cd
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 3
bugs_baixos: 2
data: 2026-12-26
---
# QA: v052-limpar-config-da-copia (PR 1805, E900.421)

- ci: cdcfcfa6d5bc39e0cb5e2be48405b39f032ab2cd verde

Afrouxamento real: não. Comparado com a develop, o `limpar` segura mais cópias e nada que ficava passa a sair. A perda de prova do achado A2 é nos testes, não no comportamento.

O comportamento pedido funciona. A reprovação é pelos achados A1, A2 e A3. Os pareceres de segurança e de review já estavam na branch: A1 repete um achado da segurança e A2 um do review, os dois reproduzidos aqui.

## Achados
- A1 (bloqueante) bin/forge-copia:1251 · o motivo repete o nome inteiro da chave, e nome com endereço pode trazer dado sensível; no `limpar` da develop não aparecia (sonda S1, mesmo achado A1 da segurança). Ocultar essa parte do nome, com teste.
- A2 (bloqueante) tests/test_forge_copia_varrer.py:624 · J4 e J5 deixam de provar a proteção: sem `core.fsmonitor=false` ou sem `log.showSignature=false` no `BLINDADO`, falham na base e passam no head (sonda S2). A cópia fica antes, pela config. Refazer para o teste voltar a cair.
- A3 (bloqueante) docs/security/v052-limpar-config-da-copia.md:34 · o texto traz um nome de stack e derruba o teste de neutralidade do núcleo: a parte 3 da suíte fica vermelha no head 684b7a7b2 da branch. Trocar pelo papel, sem o nome da stack.
- A4 (recomendado) bin/forge-copia:1251 · o motivo não é claro para quem não programa: não diz que nada se perdeu nem o que fazer, e manda rodar `git config --list`, que mostra todos os valores. Dizer em frase simples o que houve e a saída, listando só os nomes das chaves.
- A5 (recomendado) bin/forge-copia:146 · chaves que não rodam programa passam a segurar a cópia no `limpar`, até identidade que o próprio `bin/forge-novo-projeto:191` grava: toda worktree desse projeto fica. Cartão para rever a lista.

## Perguntas do brief
1. **A cópia comum, criada pelo `forge-copia` com a config que o Forge põe, segue sendo limpa?** Sim para o clone e a worktree criados pelo `forge-copia`, também com envio que grava o ramo remoto e com os ganchos do Forge. Exceção: a worktree de um projeto cujo principal tem nome e e-mail gravados só no repositório (o `forge-novo-projeto` grava assim quando não há config global) fica (A5).
2. **A cópia com config própria fica, com motivo claro para quem não programa?** Fica, sem rodar o programa da config. O motivo diz a chave, mas não é claro para quem não programa (A4) e pode repetir dado sensível (A1).
3. **Quanto da limpeza de hoje deixa de sair sozinha?**
   - No `varrer`: nada muda, ele já segurava pela mesma lista.
   - No `limpar` e no fechamento que passa por ele: medido só por leitura da config das cópias desta máquina. São 696 clones, e 1 tem chave fora da lista (o `base`, nome já protegido). São 6 worktrees: 5 têm `remote.origin.tagopt` no principal e 1 tem a config ilegível, que já ficava. No máximo 5 de 702 cópias deixam de sair; se sairiam pelos outros critérios, não medi.
   - O principal da fábrica tem 66 chaves de editor fora da lista: worktree dele ficaria. Não há nenhuma na pasta das cópias hoje.
   - Os clones que o `forge-fechar` apaga por conta própria não passam por essa conferência.

## Critério → teste → resultado
O plano veio dos casos do estudo da E900.286 (pedido sem especificação de UX).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Filtro na config ou por include: fica e não roda | `ConfigDaCopia`, casos G1 | clone e worktree | passou |
| Programa do remoto: fica e não roda | casos G2 | clone e worktree | passou |
| Config posta durante a consulta ao `gh` | casos G4 | releitura antes de apagar | passou |
| `.git` apontando para outro clone | casos G5 | repositório alheio | passou |
| Busca do PR não entra em submódulo | casos S2, S3 e S5 | `limpar` e `varrer` | passou |
| Motivo sem valor | `test_o_motivo_diz_a_chave_e_nunca_o_valor` | valor | passou |
| Motivo sem dado sensível no nome da chave | sonda S1 | nome da chave | falhou (A1) |
| Cópia comum segue saindo | sonda S4 | clone e worktree | passou |
| Proteções antigas seguem provadas | sondas S2 e S3 | `BLINDADO` | falhou (A2) |

Sem teste próprio para os casos G3, S4 e G6: G3 e S4 são da mesma classe (chave fora da lista) e o G6 já é barrado pelo `BLINDADO`.

## Sondas
- S1 · em brinquedo, com o `bin/` da base e do head: chave local cujo nome carrega um endereço com valor falso, depois `limpar` · espera: saída sem o valor · obtido: a base apaga a cópia sem imprimir; o head recusa com o valor no texto (o `varrer` do head também)
- S2 · tirar `core.fsmonitor=false` ou `log.showSignature=false` do `BLINDADO` e rodar os testes J4 e J5 da classe `Apagar` · espera: falha, como na base · obtido: base `FAILED`, head `OK`, nos dois
- S3 · tirar, uma por vez, `core.hooksPath`, `protocol.ext.allow`, `--no-lazy-fetch`, `--no-optional-locks` e `core.untrackedCache`, com `Varrer`, `Apagar` e `test_forge_copia_limpar_worktree` (49 testes) · espera: o mesmo resultado na base e no head · obtido: nenhum teste cai só na base
- S4 · em brinquedo, `limpar` de cópia mesclada, clone e worktree, nas 11 configurações da tabela abaixo · espera: a comum sai; a com config própria fica sem rodar nada · obtido: como na tabela

## Configurações sondadas (S4)
| Configuração | Base | Head |
|---|---|---|
| comum; envio com ramo remoto; ganchos do Forge | sai | sai |
| `user.name` e `user.email` na cópia | sai | fica |
| marca de base de comparação gravada por editor | sai | fica |
| `pull.rebase`; `remote.origin.gh-resolved`; `remote.origin.tagopt` | sai | fica |
| ganchos em outra pasta; chave de arquivos grandes (`lfs.*`) | sai | fica |
| `user.name` no principal | sai | clone sai; worktree fica |

Os ganchos em outra pasta são o que uma ferramenta de ganchos de pacote grava na instalação; só gravei a chave, não rodei a ferramenta.

## Execução
- CI do head `cdcfcfa6d`: check-runs todos concluídos em sucesso ou pulados, com a suíte nas 10 partes e o job de mutação da spec do pedido.
- Local: `test_forge_copia_varrer`, `test_fechar_git_neutro`, `test_forge_copia`, `test_forge_copia_limpar_worktree`, `test_fechar_limpar_clone` e `test_fechar_limpar_worktree`, 400 testes, `OK`.
- Simulação de merge com a develop `d0779cab2`: sem conflito.
- Mutantes: `bin/forge-mutante --cobertura` lista as três condições mudadas como `coberta`. A rodada local não executou (teto de CPU e fila de tarefa pesada); vale o job do CI.

Vermelho antes do verde (`bin/forge-testes --vermelho`, head `ef4d58090`, que soma só o parecer de segurança ao head revisado):

```
vermelho: base=8987853b728e head=ef4d5809009f módulos=test_forge_copia_varrer,test_fechar_git_neutro (restrito por --modulos)
revertidos à base: bin/forge-copia, changelog.d/v052-limpar-config-da-copia.md, docs/security/v052-limpar-config-da-copia.md
mantidos no HEAD: tests/mutantes/v052-limpar-config-da-copia.json, tests/test_fechar_git_neutro.py, tests/test_forge_copia_varrer.py
contagem: não prova (passa na base)=163; prova (asserção)=18
```

Os 18 que provam: os 16 de `ConfigDaCopia`, `MarcaNoIndice.test_c6_sparse_com_a_config_do_recorte_fica` e `Teste.test_worktree_de_principal_com_config_fora_da_lista_fica_sem_rodar_nada`.
