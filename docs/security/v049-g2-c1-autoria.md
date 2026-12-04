---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c1-autoria
commit: 7ae428fe13c1c0b56a27f756658972508ad1b145
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (PR 1161, corte C1 do G2, M9.2), volta 1

- ci: 7ae428fe13c1c0b56a27f756658972508ad1b145 verde (só `bateria (espera parecer)` e `catraca (espera rótulo)` pendentes, à espera de parecer e rótulo)

Gatilhos: controles-do-forge, autorizacao (quem grava o registro de autoria que o M9.1 lê).

Afrouxa: não. O delta só acrescenta recusas (`hooks/conformidade.py:2142`, `:2151-2168`, `:2352-2353`, `:3539-3542`, `:4551-4568`).

## Delta lido
`forge-check parecer delta` de 300ad7e8 a 7ae428fe. No domínio: `hooks/conformidade.py` e `tests/test_conformidade_pareceres.py`. Rodei sondas sobre o hook do head, com o ambiente de `PeloTerminal` e `PeloTerminalNoForge`, papéis jarvis e tech-lead. As linhas que passaram foram executadas num repositório temporário. Não rodei a suíte nem o mutante: o veredito é reprovado e o CI do head está verde.

## Achados anteriores
- A1 (ancestral como destino): fechado. `registro_abaixo` (`:2151`) recusa `cp -r -t`, `--target-directory=`, `cp -R`, `rsync` sem barra, `cd notas && cp -r sub/run ../.forge/`, `cp -r notas/sub/.forge ./` e `unzip -d .`, nas duas sessões.
- A2 (link com o registro como origem): fechado para o arquivo e a pasta `run/`. `ln`, `ln -s` relativo, `ln -t`, `cp -s` e `cp --link` recusam com R-REVIEW para o jarvis (`:2352`). O elo que já existe recusa `cp`, `dd`, `truncate` e `>>` (`elo_do_registro`, `:2157`). Continua aberto pelo ancestral como origem: ver A4.
- A3 (`git clean -x`/`-X`): fechado nas formas lidas (`-f -d -x`, `--force -x`, `-- .forge`, `--exclude=`, `cd .forge &&`). Resta a pathspec mágica: ver A5.
- Risco aceito no corpo do PR (`cp arquivo .` na raiz recusa quando `.forge/run` existe; contorno `cp arquivo ./arquivo`): é falso positivo no corpus de legítimos, sem perda de segurança. Não pede aceite de segurança.

## Achados
- A4 (bloqueante) hooks/conformidade.py:2352 · ancestral como origem do link (matriz 9.2, mecanismo × posição): `cp -rl`/`cp -al`/`cp -rs` de `.forge` ou `rsync --link-dest` para `.forge`, e a escrita pelo novo nome na mesma linha, forjam o registro com rc 0 nas duas sessões, todo papel (S1 a S4).
- A5 (recomendado) hooks/conformidade.py:3539 · não explorável: `git clean -fdx :/` e `git clean -fdx '*'` passam com rc 0 e apagam `.forge/run/`. Só tiram a autoria (o `publicar` recusa sem registro) e não a forjam.

## Sondas
- S1 · sessão do Forge, tech-lead: `cp -rl .forge notas/cop && echo forjado >> notas/cop/run/autoria.jsonl` · espera: rc 2, R-REVIEW (M9.2) · obtido: rc 0; executado, o registro ganhou a linha `forjado`
- S2 · sessão do Forge e de projeto, tech-lead: `cp -rl .forge notas/cop3 && cp notas/f.txt notas/cop3/run/autoria.jsonl` · espera: rc 2 · obtido: rc 0; o registro passou a `forjado`
- S3 · as duas sessões, jarvis e tech-lead: `mkdir -p notas/v/run && cp -p .forge/run/autoria.jsonl notas/v/run/ && rsync -a --link-dest=../../.forge notas/v/ notas/d/ && echo forjado >> notas/d/run/autoria.jsonl` · espera: rc 2 · obtido: rc 0; forjado
- S4 · as duas sessões, jarvis e tech-lead: `cp -rs <repo>/.forge notas/s && echo forjado >> notas/s/run/autoria.jsonl` · espera: rc 2 · obtido: rc 0; forjado

## Detalhe dos achados
A4 · severidade alta. É o A2 da volta 0 pela posição ancestral. A trava da origem chama `autoria_a_mao` sem `acima` (`:2352`). Assim, a origem `.forge` (ou `forge`, o recuo) não é vista. O `elo_do_registro` (`:2157`) só pega o elo que já existe quando o hook roda. O elo criado antes, na mesma linha, escapa. Caminho de ataque: o autor do código roda S1 ou S2 e acrescenta ao registro uma linha que dá o parecer de review a outro papel. O `publicar` aceita, e o M9.1 fica forjado.
Correção mínima, em três partes:
1. Em `link_em_protegido` (`:2352`), passar `acima=True` quando o `cp` é recursivo (`-r`, `-R`, `-a`, `--recursive`, `--archive`, também combinados, como `-rl` e `-al`) com `-l`, `--link`, `-s` ou `--symbolic-link`.
2. Em `rsync_link_dest` (`:2359`), recusar o `--link-dest` (e o `--copy-dest` e o `--compare-dest`, que são da mesma família) cuja pasta, resolvida a partir do destino, tem o registro abaixo (`autoria_a_mao(p, acima=True)`).
3. Teste com S1 a S4, nas duas sessões, papéis jarvis e tech-lead.

Corpus de legítimos: `cp -rl notas/a notas/b` segue livre. Esforço P. Dono: tech-lead.

A5 · severidade baixa. Correção mínima: em `:3539`, tratar como a raiz do repositório a pathspec que começa com `:` ou que tem glob (`*`, `?`, `[`). Dono: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco de segurança aceito. Usei só sondas locais sobre o hook do head (biblioteca padrão, em diretório temporário) e a leitura do delta. O mutante não rodou: o veredito já é reprovado. Varredura de segredo, de dependência e de workflow não se aplica: o delta não toca nenhum dos três.
