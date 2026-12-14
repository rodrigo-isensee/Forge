---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-limpa-wt-ao-fechar
commit: b8b056184d7c11a61ed3a15590db6598b27214a0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2147 e E1.2159, PR 1485, corte C11: o atalho dos projetos limpa .forge/wt ao fechar)

Revisor independente do autor (outra instância do tech-lead). Base `ac9fee9e`.

## Revalidação (volta 1, E1.2159): head `b8b05618`
Delta lido: `forge-check parecer delta docs/reviews/v049-jarvis-limpa-wt-ao-fechar.md`, intervalo `620b5473..b8b05618`, domínio `scripts/jarvis`, `tests/test_jarvis_limpa_wt.py`, `tests/mutantes/v049-jarvis-limpa-wt-2.json` e `tests/mutantes/v049-jarvis-limpa-wt-3.json`. O resto do intervalo são os pareceres de QA, segurança e review.

O commit `b8b05618` responde aos achados da 1.ª rodada:
- **A1 do review (S1) e A1 da segurança:** a limpeza só roda com `git rev-parse --show-toplevel` igual a `pwd -P` (`scripts/jarvis:132`). Os dois lados dão o caminho real, e a falha do `git` (sem git, sem repositório, `safe.directory`) dá vazio, então não limpa: a falha cai no lado seguro. O teste `test_projeto_numa_subpasta_de_outro_git_nao_limpa` reproduz a sonda S1 com `mono/proj`, um repositório com `origin` e sem `.forge`. Mutante em `tests/mutantes/v049-jarvis-limpa-wt-3.json`, que tira a linha 132.
- **A2 da segurança:** a guarda recusa `.forge` inteiro como link (`[ -L .forge ]`, `scripts/jarvis:131`). O caso `forge-link` só cai nessa guarda: `.forge/wt` não é link, e o `config.json` existe pelo link. Mutante em `tests/mutantes/v049-jarvis-limpa-wt-3.json`, que tira o `[ -L .forge ]`.
- **A1 do QA:** novo caso `sem-config`, com `.forge/wt` como pasta de verdade e sem `config.json`. Mutante em `tests/mutantes/v049-jarvis-limpa-wt-2.json`, que tira o teste do `config.json`.
- O teste ganhou o controle positivo: o `proj` de verdade, ao lado dos seis casos recusados, limpa. Os projetos do teste passam a ser raiz de git (`criar_projeto(git=True)`), senão a guarda nova recusaria todos e os testes positivos ficariam vazios.

Execução local (só o que o delta toca):
- `python3 -m unittest tests.test_jarvis_limpa_wt`: 13 testes OK.
- `shellcheck scripts/jarvis`: rc=0.
- `bin/forge-mutante --cobertura --base 620b5473…`: as linhas 131 e 132 cobertas pelas specs `-2.json` e `-3.json`.
- `bin/forge-mutante --conferir --base ac9fee9e…`: o trecho de cada spec está no lugar.
- `bin/forge-mutante` não rodou a vez: o semáforo deu saída 3 (load1/nproc 1.00, teto 0.75). Rodei à mão os três mutantes novos do delta (um da `-2.json`, dois da `-3.json`), um processo, cada um com os testes da spec e a fonte restaurada depois. Os três morreram, com 2, 2 e 1 falhas.

A ajuda e o README não mudaram no delta. A condição do desenho para juntar (uma semana de registro da PR-9, que fecha em 2026-12-15 às 14:55 -0300, e o `limpeza.jsonl` que não existe nesta máquina) segue registrada abaixo, sem decidir o merge.

- ci: b8b056184d7c11a61ed3a15590db6598b27214a0 verde
Run 49349469295 no head, concluído com sucesso: suíte 10/10, instalação, catraca (conferência), teto de pulados e bateria (passos, verificações longas, pareceres). Só `bateria (espera parecer)` está pendente, e ela espera este parecer.

## Parecer
**Aprovado.** O item faz o que a PR-10 do desenho `limpeza-clones-velhos` pede, e nada além disso:
- tira o `exec` e preserva o código do claude;
- `fechar` roda em todas as saídas do laço, incluindo o teto de quedas;
- a falha da limpeza vira só um aviso de uma linha e nunca o código da sessão (AR-6);
- tem teto validado de 1 a 300 s e o opt-out `FORGE_LIMPEZA=0`;
- os dois valores são validados antes de abrir o claude e chegam à sessão do tmux pelo `env`;
- a ferramenta usada é só a do plugin instalado, num `python3 -I`, e só roda fora de work tree, num projeto que é raiz do git, com `.forge` e `.forge/wt` como pastas de verdade.

Os ataques A1 a A11, que decidem o que sai, continuam com a `forge-copia varrer`. Aqui o teste cobre os ataques do atalho com claude, tmux e forge-copia falsos e o ambiente limpo (AR-4).

Conferi o caminho real do plugin. O trampolim do `instalar-atalho.sh` executa o script do installPath do cache. Esse cache não tem `.git` (conferido em `~/.claude/plugins/cache/forge/forge/0.49.7`), então a guarda do work tree não desliga a limpeza nos projetos.

1.ª rodada (`620b5473`): o A1 recomendado (projeto aninhado em outro repositório varria `~/.forge-contrib/wt`) veio da sonda S1: `forge-copia varrer --seco` em `proj/` dentro de um git com outro origin deu "0 sairiam e 252 ficam em '/workspaces/.forge-contrib/wt'". O autor o corrigiu na volta 1, como descrito acima.

Condição do desenho para juntar, registrada sem decidir o merge. Pelo desenho, a PR-10 entra só depois de uma semana de registro da PR-9 sem perda, e o Jarvis confere o `limpeza.jsonl` antes. A PR-9 (#1329) entrou na develop em 2026-12-08 às 14:55 (-0300), então a semana se completa em 2026-12-15 às 14:55. Nesta máquina não existe `limpeza.jsonl`: o registro da PR-5 não está na `forge-copia`. O `limpeza-ao-fechar.log` do `jarvis-forge` está vazio (0 bytes, 13/12). O registro que o desenho manda conferir não existe na forma prevista, e cabe ao Jarvis e ao dono dizer o que vale como "sem perda" antes do merge.

Commits: Conventional Commits em português, com a etapa (`b8b05618` cita E1.2142). O fragmento `changelog.d/v049-jarvis-limpa-wt-ao-fechar.md` bate com a branch.
