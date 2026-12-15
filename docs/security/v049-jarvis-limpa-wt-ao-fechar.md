---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-limpa-wt-ao-fechar
commit: b8b056184d7c11a61ed3a15590db6598b27214a0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1485, o atalho dos projetos limpa .forge/wt ao fechar, volta 1, E1.2161)

Gatilhos: apagar arquivos fora do sandbox (o atalho roda fora dele), execução de ferramenta na saída da sessão, link simbólico.

Volta 1 por delta (a rodada anterior, no commit 620b5473, fica no git). Delta lido (`forge-check parecer delta`, 620b5473..b8b05618): no domínio, só `scripts/jarvis` (as duas condições novas de `limpar_ao_fechar` e o comentário); fora do domínio, `tests/test_jarvis_limpa_wt.py` e duas specs de `tests/mutantes/`, lidos para conferir os casos de abuso. O resto do PR não mudou desde a rodada anterior e segue como lá.

## Achados anteriores
- A1 (bloqueante): corrigido. `scripts/jarvis:132` só limpa se `git rev-parse --show-toplevel` é a pasta física atual (`pwd -P`); como a `forge-copia` decide a pasta pela mesma raiz do git (`bin/forge-copia:97-106`, já resolvida por `realpath`), a pasta conferida pelo atalho e a varrida passam a ser a mesma. Teste: `test_projeto_numa_subpasta_de_outro_git_nao_limpa` (a sonda S1 da rodada anterior, como caso). Repeti a S1 na condição nova: recusa.
- A2 (recomendado): corrigido. `scripts/jarvis:131` acrescenta `[ -L .forge ]`; com a raiz do git igual a `pwd -P`, nenhum nome do caminho até a pasta atual é link, e `.forge` e `.forge/wt` não são links, então a `forge-copia` abre a `wt` do próprio projeto. Teste: caso `forge-link` em `test_so_limpa_num_projeto_com_forge_wt_pasta_de_verdade` (o `.forge` inteiro como link para o de outro projeto não limpa).

Conferi ainda o caso de abrir o atalho dentro de uma cópia (`<projeto>/.forge/wt/<item>`, raiz do git dela): a `forge-copia` corta o caminho na marca e varre a `.forge/wt` do projeto dono, que é a pasta do contrato, com as mesmas travas; sem achado. A troca do `.forge` entre a conferência e a abertura pela `forge-copia` pede um processo concorrente que reescreva o projeto depois de a sessão fechar: sem caminho realista, sem achado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head b8b05618 verde (suíte 10/10, bateria, instalação, catraca, teto de pulados, árvore já provada), fora `bateria (espera parecer)`, que espera este parecer. Rodei `tests.test_jarvis_limpa_wt` (13 ok), o shellcheck em `scripts/jarvis` (sem aviso) e a sonda S1 refeita na condição nova (recusa). Ferramenta ausente: o varredor de segredos (lacuna; o delta não traz credencial).
