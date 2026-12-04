---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c1-autoria
commit: 6530a46247371908175a93bd736b969157794eea
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1161, corte C1 do G2, M9.2), volta 2

- ci: 6530a46247371908175a93bd736b969157794eea verde (suíte 1 a 10, teto de pulados, bateria, instalação e catraca (conferência) com sucesso; `catraca` e `bateria (espera parecer)` aguardam o rótulo do dono e os pareceres)

Gatilhos: controles-do-forge, autorizacao (quem grava o registro de autoria que o M9.1 lê).

Afrouxa: não para o registro que existe; o caso sem registro é o risco declarado no PR (abaixo).

## Delta lido
`forge-check parecer delta` de 7ae428fe a 6530a462: no domínio, `hooks/conformidade.py` e `tests/test_conformidade_pareceres.py`.
- `Guarda.registro_sob` (`hooks/conformidade.py:2157`): recusa quando o `realpath` da pasta é ancestral do `realpath` de `run()/autoria.jsonl` e o registro existe. Usado no destino que recebe pasta (`:2154`) e no `git clean -x` (`:3548`). Cobre qualquer altura (`.forge/`, a raiz, `..`), o recuo `<diretório comum do git>/forge/run/` e link simbólico na pasta, porque compara caminhos resolvidos e não nomes.
- `autoria_a_mao` perde `acima` (`:4558`): o destino que é o próprio registro ou a pasta `run/` segue nas regras do caminho, que falam antes do `registro_abaixo`.
- Teste `PeloTerminal.test_autoria_jsonl_acima_da_raiz` (sondas S1 a S7 do review anterior): rodei, OK (1 teste, 1,5 s).

## Achados anteriores
- A1 a A3: fechados. O A3 agora vale pelo registro real em qualquer altura (`cp -r`/`rsync -a` para `..`, `git clean -f -x`, `git clean -fdx ..`).
- A4 e A5: seguem como ideias (I-C1-LINK-ANCESTRAL-MESMA-LINHA, I-C1-GIT-CLEAN-PATHSPEC), por ordem do dono (trava que lê grafia de comando). Este delta não muda isso.

## Achados

## Sondas

## Detalhe dos achados
Risco declarado no PR (cópia para ancestral antes do primeiro registro). Sonda local, fora do bloco porque não prova bloqueante: num projeto sem `autoria.jsonl`, com `.forge/run/` criado pelo `run()`, `cp -r falso/run .forge/` passa (rc 0) e cria um registro forjado. A escrita direta (`echo x > .forge/run/autoria.jsonl`) continua barrada (rc 2). Na cabeça anterior, `acima` também barrava o primeiro caso sem registro, então há um afrouxamento só nesse estado. Ganho do atacante: antes do primeiro registro o `forge-check pr` não exige autoria (`bin/forge-check:170`, "se existir"), mas as linhas forjadas continuam valendo depois que o M9.1 passa a ser exigido. Quem pode fazer isso é o próprio agente, na máquina dele. É trava que lê grafia de comando, e a proteção real é o ambiente ou o GitHub. Pela ordem do dono, vai a ideia (I-C1-ANTES-DO-PRIMEIRO-REGISTRO) e não segura o merge. Correção mínima, se a ideia for adiante: no `registro_sob` sem o registro, recusar quando a pasta resolvida é `run()` ou o pai dele (o candidato `run/autoria.jsonl` do antigo `acima`). A raiz fica de fora, para não barrar toda cópia para ela; `cp -r x/.forge .` antes do primeiro registro continua livre e é o resto da ideia. Esforço P. Dono: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco de segurança aceito pelo usuário neste parecer: o caso sem registro e A4/A5 viram ideias por ordem do dono, não por aceite de risco (por isso o veredito é `aprovado`, não `riscos-aceitos`). Mutante não rodou: o brief pede trabalho leve, e o teste novo e a sonda acima bastaram para o delta. Varredura de segredo, de dependência e de workflow não se aplica: o delta não toca nenhum dos três.
