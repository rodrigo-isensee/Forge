---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-lido-config-neutra
commit: eeb3ed2d7d35d74659a9e22b822266fc0ffaa9b6
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (PR 1283, git_lido com config neutra, revalidação E1.745)

Volta por delta (R-REVIEW): `forge-check parecer delta` de `4a6600c6..eeb3ed2d` (volta 3, `a22d3d3b..eeb3ed2d`): nenhum arquivo do domínio mudou; fora dele só `tests/test_forge_pareceres.py`. A rodada anterior (aprovada no head 4a6600c6) fica no git. Afrouxa regra: não.

## Gatilhos
Gatilhos: arquivo protegido (`bin/forge_pareceres.py`), git lido fora do sandbox pelo publicar e pela lista fechada (C2b).

## Sondas
- S1 · env do git_lido + `credential fill` (https, github.com), ~/.gitconfig com credential.helper que responde a senha SONDA · espera: senha SONDA entregue (rc 0) · obtido: rc 0, senha SONDA entregue (head eeb3ed2d)

## Detalhe
- Delta lido: `test_safe_directory_da_config_global_segue` (`tests/test_forge_pareceres.py:401-411`) passa `GIT_CONFIG_SYSTEM` para um arquivo vazio do teste no `git` falso. Isola o teste do `safe.directory` da config de sistema do runner, e o teste fica mais estrito: a recusa sem o `safe.directory` passa a ser provada de fato. Nenhum controle afrouxado; `bin/forge_pareceres.py` (`config_repassada`, `git_lido`, :317-340) igual ao head 4a6600c6.
- Achados anteriores: A1 (bloqueante, rodada de 1c0b1928) segue resolvido; S1 segue verde.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Testes `GitLidoConfigNeutra` e `ListaFechada` nesta cópia: 18 OK.
- ci: eeb3ed2d7d35d74659a9e22b822266fc0ffaa9b6 verde (pendente só `bateria (espera parecer)`)

Ferramentas: sonda local com a biblioteca padrão e o git do PATH; nenhuma ferramenta externa usada nem faltante para este escopo.
