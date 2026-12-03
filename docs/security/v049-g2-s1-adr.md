---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-s1-adr
commit: 563e1f47dc0c5b50da2f6257c36d0dadfb18b868
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (PR 1159, Emenda S1 da ADR 0019)

- ci: 563e1f47dc0c5b50da2f6257c36d0dadfb18b868 verde

Gatilhos: controles-do-forge, autorizacao (quem grava e quem faz contar um status aprovado).

Afrouxa: não. O diff (88c4886e..563e1f47) toca só `docs/adr/0019-parecer-como-status.md` e `changelog.d/v049-g2-s1-adr.md`. Não tira nada de `docs/regras/`, de `tests/config.json` nem de controle. Cada ponto vale só a partir do PR do corte que traz o código. A E9 parte 1 (o `--previo` avisa em vez de reprovar) não afrouxa portão: o `--previo` não grava o resultado que o hook `parecer` lê (`bin/forge-check:12744`). A E12 só lista o que sai, com o rótulo e a D-3 do dono em cada PR.

## Escopo lido
O diff inteiro, contra o código da base 88c4886e: `lista_fechada` e `contas_aceitas` (`bin/forge_pareceres.py`), o E50.6 (`parecer_mesclado_na_volta` e `autores_da_volta`, `bin/forge-check:3760-3808`), `CAMINHOS_DO_CONTROLE` e `parecer_de_item` (`hooks/conformidade.py:4643-4646`, `:3034-3056`), `PROTEGIDOS` (`tests/catraca.py:48-51`). O CI do head está todo verde, instalação inclusa. Só o check `bateria (espera parecer)` fica pendente, à espera deste parecer.

## Quem grava e quem faz contar um status aprovado (pela emenda)
- Grava: só a conta dona do `origin` (E2, M1.4; `gh api user` diferente recusa no `publicar`), pelo `publicar` confiável (M10.1), com o registro na pasta de controle (M4.1, `quem: []`) e o comentário íntegro (M5.1).
- Faz contar: quem lê (`pr`, `parecer agregar`, `forge-fechar`), pelo status mais novo da conta entre os commits do PR, com o domínio medido da origem (E1, M11.1, M12.1), as conferências de texto do arquivo (E4), a linha `- ci:` (E11) e, para o papel autor do código, o `parecer conferido` do Jarvis (E10, M9.3). A âncora do M9.3 é o pedido da pasta de controle, que só o Jarvis grava, também na sessão do Forge (`hooks/conformidade.py:4643`). É a mesma força do E50.6.
- M9.2 e M9.3 reabertos no modelo de ameaças (`docs/security/ameacas/g2-parecer-status.md`, seção 9, casos C24 e C25), com a matriz de dimensões do hook para o C1. A emenda acolhe os dois (E10) e condiciona a virada a C1 e C3, como pede o E1.2.
- Nova no modelo: M20.2 (seção 9.3, caso C26). A lista fechada não está em `PROTEGIDOS`, então um PR comum na `develop` mudaria a transição. Entra no C14.

## Achados
- A1 (recomendado) docs/adr/0019-parecer-como-status.md:110 · não explorável: a lista fechada não existe antes do C14. E3 diz que a lista "só diminui", mas nada o impõe: `.github/pareceres-lista-fechada.json` fica fora de `PROTEGIDOS` (`tests/catraca.py:48`). Requisito M20.2 e caso C26 no modelo; o C14 o inclui. Dono: software-architect, no C14.
- A2 (recomendado) docs/adr/0019-parecer-como-status.md:117 · não explorável: a trava ainda não existe. O E10 (M9.2) não cita o ancestral como destino nem o `ln` duro com `autoria.jsonl` como origem, e o brief do C1 cobre só Write, Edit, `>>` e `tee -a`. A matriz fica na seção 9.2 do modelo (C25). Dono: tech-lead, no C1.

## Detalhe dos achados
A1 · severidade média depois da virada. Caminho de ataque: um PR mesclado acrescenta à lista o número de outro PR, que volta a valer pelo arquivo já sem o job `pareceres`, ou apaga a lista e adormece a leitura do status e a trava `parecer_de_item`. Correção mínima, no C14: `.github/pareceres-lista-fechada.json` em `PROTEGIDOS`, provado por `test_lista_fechada_protegida`. Esforço P.
A2 · severidade alta depois da virada se a lacuna ficar, porque forja o M9.1. Caminho de ataque: `ln .forge/run/autoria.jsonl x` e depois `echo ... >> x`, ou trocar `.forge/run` inteiro por outro diretório. Nos dois, o destino escrito não é `autoria.jsonl`. Correção mínima, no C1: decidir pelo destino resolvido, incluindo os ancestrais e a origem do `ln` duro, com todas as dimensões da seção 9.2 no teste (Write, Edit, MultiEdit; `>`, `>>`, `tee`, `tee -a`; `cp`, `install`, `rsync`, `dd of=`, o comando de mover; `sed -i`, `truncate`; `ln` e `ln -s` como destino; `ln` duro como origem; interpretador e heredoc como alvo opaco; ancestral como destino; link no meio do caminho; `..`; variável; o recuo `<git-common-dir>/forge/run/`; todo papel; as duas sessões). Esforço P.
Os dois ficam abertos por `não explorável:`: corrigir o texto da ADR agora custaria um head novo e uma rodada de CI, e o requisito já está no modelo de ameaças, que os cortes C1 e C14 seguem.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão só de leitura, sobre um diff só de documentação. Não rodei mutante, porque não há guarda nem código. Nenhuma varredura se aplica: não há segredo, dependência nem workflow no diff.
