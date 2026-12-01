---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-tmp-fora-do-clone
commit: d93915ff49eb2dcbf5bae89dfdfb9881ae9ac6fe
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (PR 1104, E14.1092)

Escopo: o diff `37048f5a...d93915ff` (`tests/test_forge.py` e o fragmento `changelog.d/v048-tmp-fora-do-clone.md`), 1.ª rodada.

- ci: d93915ff49eb2dcbf5bae89dfdfb9881ae9ac6fe verde

## Gatilhos
Gatilhos: `tests/test_forge.py` (suíte que guarda os controles do Forge; só a fixture `ForgeCheck` e a guarda nova).

## O que foi conferido
- **`git add .` com pasta solta:** a guarda `pasta_fora_do_clone` (`tests/test_forge.py:727`) resolve a pasta temporária do sistema e recusa a raiz do clone e qualquer descendente; a fixture usa a guarda em `tests/test_forge.py:3633`, e o `-proc` ganhou cleanup em `tests/test_forge.py:3671` (o `-casa` já tinha). Com TMPDIR dentro do clone, o `setUp` falha com `RuntimeError` antes de criar qualquer pasta: falha fechada, nada solto para o `git add .` pegar. Depois das sondas, `git status --porcelain` da cópia ficou vazio.
- **Links:** `resolve()` nos dois lados (`RAIZ` já é resolvida em `tests/test_forge.py:36`). Sonda na cópia de revisão: TMPDIR apontado para um link simbólico em `/tmp/claude-0/sonda236/link` que leva a `tests/` do clone · espera: recusa · obtido: `RuntimeError pasta temporária dentro do clone (.../tests)`. O mesmo TMPDIR em `tests/` direto num teste da `ForgeCheck`: o `setUp` recusou. Sonda apagada.
- **Pasta temporária manipulada pelo ambiente:** o recuo do `tempfile` para a pasta corrente (TMPDIR não gravável) é exatamente o caso recusado; TMPDIR apontado para fora do clone é escolha de quem roda a suíte e não cruza fronteira de confiança. A pasta da cópia sai de `mkdtemp` (0700, nome aleatório).
- Testes novos rodados na cópia: `test_pastas_do_teste_fora_do_clone_e_apagadas_no_fim` e `test_pasta_temporaria_dentro_do_clone_e_recusada`, OK.

## Achados

## Sondas

## Detalhe dos achados
Sem achado no delta. Informativo, fora do delta e sem caminho de ataque realista (estação de um usuário só e CI efêmero): o `-proc` e o `-casa` têm nome previsível derivado da pasta da cópia, ao lado dela na pasta temporária compartilhada, e o `mkdir(exist_ok=True)` aceitaria um link plantado antes por outro usuário local; o efeito seria só mudar o resultado do teste ou gravar `loadavg`/`meminfo` no alvo do link. O padrão já existia antes do PR; o `rmtree` novo não segue o link. As outras pastas temporárias de `tests/test_forge.py` (fora da `ForgeCheck`) ainda não usam a guarda: fora do escopo deste pedido.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão manual e sondas locais; varredura de segredos não aplicável a um diff só de teste sem credencial.
