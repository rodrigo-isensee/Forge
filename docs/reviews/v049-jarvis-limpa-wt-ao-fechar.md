---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-jarvis-limpa-wt-ao-fechar
commit: 620b5473705d55551fe50f89f553c3a8d69c75ae
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2147, PR 1485, corte C11: o atalho dos projetos limpa .forge/wt ao fechar)

Revisor independente do autor (outra instância do tech-lead). Base `ac9fee9e`, um commit (`620b5473`). O diff muda `scripts/jarvis` (cerca de 33 linhas de código), uma entrada do mapa de `bin/forge-testes`, o README, o fragmento do changelog, o teste novo e três specs de mutantes. Fica dentro do teto H1 e faz uma coisa só.

## Achados
- A1 (recomendado) scripts/jarvis:130 · A guarda lê o .forge/config.json do PWD; a forge-copia acha a raiz pelo git toplevel. Em projeto aninhado em outro repositório, o varrer --apagar varre ~/.forge-contrib/wt (S1). Não apaga (A3), mas segura a trava e o teto. Sugestão: exigir toplevel igual ao PWD.

## Sondas
- S1 · forge-copia varrer --seco no subdiretório proj/ (com .forge/config.json e .forge/wt) de um repositório git com outro origin · espera: varrer em proj/.forge/wt · obtido: "0 sairiam e 252 ficam em '/workspaces/.forge-contrib/wt'"

## Parecer
**Aprovado.** O item faz o que a PR-10 do desenho `limpeza-clones-velhos` pede, e nada além disso:
- tira o `exec` e preserva o código do claude;
- `fechar` roda em todas as saídas do laço, incluindo o teto de quedas;
- a falha da limpeza vira só um aviso de uma linha e nunca o código da sessão (AR-6);
- tem teto validado de 1 a 300 s e o opt-out `FORGE_LIMPEZA=0`;
- os dois valores são validados antes de abrir o claude e chegam à sessão do tmux pelo `env`;
- a ferramenta usada é só a do plugin instalado, num `python3 -I`, e só roda fora de work tree.

Os ataques A1 a A11, que decidem o que sai, continuam com a `forge-copia varrer`. Aqui o teste cobre os ataques do atalho com claude, tmux e forge-copia falsos e o ambiente limpo (AR-4).

Conferi o caminho real do plugin. O trampolim do `instalar-atalho.sh` executa o script do installPath do cache. Esse cache não tem `.git` (conferido em `~/.claude/plugins/cache/forge/forge/0.49.7`), então a guarda do work tree não desliga a limpeza nos projetos.

Sobre o A1: a camada A3 da `forge-copia` (cópia de outro origin fica) impede a perda, como mostra a sonda S1. O defeito é de alcance (pasta errada, trava da máquina e até 300 s ao fechar), num arranjo que a própria `forge-copia` não suporta como projeto. Por isso é recomendado e vira cartão.

Execução local (só o que o diff toca):
- `python3 -m unittest tests.test_jarvis_limpa_wt`: 12 testes OK.
- `shellcheck scripts/jarvis`: rc=0.
- `bin/forge-mutante --cobertura --base ac9fee9e3e48d0c561aa4719f512a73429fbe453`: todas as guardas mudadas cobertas. Sobra um "texto sem mutante" na linha 19 (`--help`, intervalo do `sed`), que não é guarda de erro.
- `bin/forge-mutante` com 1 processo sobre `tests/mutantes/v049-jarvis-limpa-wt.json`, `tests/mutantes/v049-jarvis-limpa-wt-2.json` e `tests/mutantes/v049-atalho-laco-supervisor.json`: todos os 21 mutantes morreram, os 15 do item e os 6 do laço supervisor, cuja spec foi ajustada ao fim do `exec`.

Condição do desenho para juntar, registrada sem decidir o merge. Pelo desenho, a PR-10 entra só depois de uma semana de registro da PR-9 sem perda, e o Jarvis confere o `limpeza.jsonl` antes. A PR-9 (#1329) entrou na develop em 2026-12-08 às 14:55 (-0300), então a semana se completa em 2026-12-15 às 14:55. Nesta máquina não existe `limpeza.jsonl`: o registro da PR-5 não está na `forge-copia`. O `limpeza-ao-fechar.log` do `jarvis-forge` está vazio (0 bytes, 13/12). O registro que o desenho manda conferir não existe na forma prevista, e cabe ao Jarvis e ao dono dizer o que vale como "sem perda" antes do merge.

Commit: um só, Conventional Commits em português, com a etapa. O fragmento `changelog.d/v049-jarvis-limpa-wt-ao-fechar.md` bate com a branch. O README e a ajuda do script foram atualizados.

- ci: 620b5473705d55551fe50f89f553c3a8d69c75ae verde
Run 49323637159 no head, concluído com sucesso: suíte 10/10, instalação, catraca (conferência), teto de pulados e bateria (passos e verificações longas). Só `bateria (espera parecer)` está pendente, e ela espera este parecer.
