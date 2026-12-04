---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-verde-conta-vigia
commit: 62e6c7665d5bc401511b7b94af8582c7ba9c5ab9
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-04
---
# Parecer de devops: v049, corte V1 do VERDE-CONTA no vigia (PR 1165)

Gatilho: classe C (controle do Forge que lê as regras da branch de destino e decide o verde do CI). Escopo: diff `9b5679d6..62e6c766` em `bin/forge-vigiar-ci`, `skills/esperar-estado/envio-longo.md`, `tests/test_vigiar_ci.py` e specs de mutante. Nenhum arquivo de `.github/`, `Dockerfile*`, `compose*` ou IaC mudou.

- ci: 62e6c7665d5bc401511b7b94af8582c7ba9c5ab9 verde

## Conferência
- Leitura das regras: ruleset (`rules/branches/<base>?per_page=100`) e proteção clássica (`protection/required_status_checks`), só REST de leitura pelo gh, uma vez por execução, com o destino validado por `DESTINO` antes de entrar no caminho. Nada altera proteção, ruleset ou segredo (`R-CONFORMIDADE`).
- Saídas: `fim=espera` rc 3 (só o nome de espera no rollup, nunca verde), `fim=erro` rc 2 (regras não lidas, lista positiva, falha fechada), `fim=vermelho` rc 1 (exigido pulado ou neutro). Nenhum consumidor no repositório trata rc 3 como verde; a skill `esperar-estado` documenta os quatro códigos.
- Falha fechada: gh ausente, timeout, corpo fora da forma ou regra malformada dão erro 2. A única tolerância é a proteção clássica em 403 ou 404 diferente de `Branch not protected`, com aviso em stderr (decisão D-a do desenho); no Forge a proteção responde `Branch not protected`.
- `ESPERA` continua ligado aos nomes que `ci.yml` e `catraca.yml` dão aos agregadores (teste `test_agregadores_do_vigia_sao_os_dos_workflows`).
- R-CUSTO: conforme. Duas leituras da API e o `pr view` por volta, nenhum run de CI, nenhum `rerun`, nenhum workflow tocado.
- R-VERIFY: sem `continue-on-error`, `[skip ci]`, teste pulado ou check desligado no diff.
- Tempo: o diff não altera jobs nem a duração do CI; nada a medir nesta entrega.

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:86 · ruleset lido só na 1.ª página (`per_page=100`): com 100 regras ou mais, o `required_status_checks` da 2.ª some calado. Só admin cria regras; tratar página cheia como não lida ou paginar (mesmo achado do parecer de segurança).
- A2 (recomendado) bin/forge-vigiar-ci:190 · ruleset vazio dá `fim=verde` sem `bateria` nem `catraca`: o vigia não soma o piso `CHECKS_EXIGIDOS_DO_FORGE` que o desenho pede. Só admin esvazia o ruleset; cartão depois do merge.

## Provas
- Diff e CI lidos no `Revisar-sha`; o run de CI do `62e6c766` (47254767629) concluiu em success. Os runs dos descendentes (só `docs/qa/`, `docs/security/`, `docs/reviews/`) estavam em andamento ou na fila na leitura e não entram.
- Não rodei a suíte nem mutante: a segurança já rodou os 19 mutantes das 3 specs do item e o módulo de testes (35 OK); a ordem do dono veda repetir a carga.
