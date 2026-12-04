---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c1-autoria
commit: 7ae428fe13c1c0b56a27f756658972508ad1b145
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (PR 1161, corte C1 do G2, M9.2), volta 1, reemissão

- ci: 7ae428fe13c1c0b56a27f756658972508ad1b145 verde (suíte 1 a 10, teto de pulados, bateria, instalação e catraca com sucesso)

Gatilhos: controles-do-forge, autorizacao (quem grava o registro de autoria que o M9.1 lê).

Afrouxa: não. O delta só acrescenta recusas (`hooks/conformidade.py:2142`, `:2151-2168`, `:2352-2353`, `:3539-3542`, `:4551-4568`).

## Delta lido
Reemissão de c8e1fc9b no mesmo head, pela ordem do dono de 03/12: trava que lê grafia de comando vai a ideias; a proteção real é o ambiente ou o GitHub. `forge-check parecer delta` de 7ae428fe a 0a919370: nenhum arquivo do domínio mudou (só os três pareceres). Sem nova análise: confirmei só que nada fora de grafia de comando ficou aberto.

## Achados anteriores
- A1 (ancestral como destino): fechado (c8e1fc9b).
- A2 (link com o registro como origem): fechado para o arquivo e a pasta `run/` (c8e1fc9b).
- A3 (`git clean -x`/`-X`): fechado nas formas lidas (c8e1fc9b).
- A4 (ancestral como origem do link, `hooks/conformidade.py:2352`): achado de grafia de comando. `cp -rl`/`-al`/`-rs` de `.forge` ou `rsync --link-dest` com escrita pelo novo nome na mesma linha forjam o registro (sondas S1 a S4 de c8e1fc9b). Reclassificado como ideia I-C1-LINK-ANCESTRAL-MESMA-LINHA, sem segurar o merge.
- A5 (pathspec mágica no `git clean`, `hooks/conformidade.py:3539`): achado de grafia de comando, não explorável para forjar (só apaga o registro). Reclassificado como ideia I-C1-GIT-CLEAN-PATHSPEC, sem segurar o merge.
- Fora de grafia de comando, nada ficou aberto no domínio: A1 a A3 fechados; a recusa do `publicar` sem registro e o M9.1 seguem como no head lido.

## Detalhe dos achados
As duas ideias seguem com a correção mínima registrada em c8e1fc9b (`acima=True` para `cp` recursivo com link em `link_em_protegido`; `--link-dest`, `--copy-dest` e `--compare-dest` com o registro abaixo em `rsync_link_dest`; pathspec com `:` ou glob tratada como a raiz em `:3539`). A proteção real do registro contra o próprio autor é de ambiente ou do GitHub, fora deste PR. Dono das ideias: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco de segurança aceito: A4 e A5 viram ideias por ordem do dono, não por aceite de risco. Sem nova sonda nem mutante nesta reemissão (o brief limita a confirmar o que ficou aberto); a suíte e a bateria do head estão verdes no CI. Varredura de segredo, de dependência e de workflow não se aplica: o delta não toca nenhum dos três.
