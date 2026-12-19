---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c4
commit: 4d45642f179ea23bb6696a80527ecec5828bf9ca
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049 (E1.2941), PR 1599, primeira rodada

4º corte do MESCLA-AUTOMATICA-DEVELOP: o RB6 do E1.2575 (fecha o AT8 e o CA10). Lido o diff de `dd93e13f` (develop) a `4d45642f`: `bin/forge-fechar`, `tests/test_fechar_automatico.py`, `tests/mutantes/v049-mescla-automatica-c4.json`, o fragmento do changelog.

- ci: 4d45642f179ea23bb6696a80527ecec5828bf9ca vermelho (suíte partes 7/10 e 9/10 e `bateria` em failure; reproduzido à mão, ver A1 e A2)
- afrouxamento real: não. O comportamento só estreita: o `--disparo` ganha a conferência do RB6 e o `avancar_so_de_parecer` chama a mesma regra, extraída sem mudar o case de caminhos, o modo 100644, o A/M nem o pai único. O teste removido (`test_parecer_da_branch_noutro_nome_vale_como_no_forge_check_pr`) provava que um parecer de nome fora do pedido e da branch mesclava no automático; agora ele vai ao manual (`test_parecer_de_outro_nome_para`). É aperto: o commit que grava esse parecer fica sempre entre o `commit:` e o head e não casa com o nome exato. O caminho manual segue igual (`test_sem_o_disparo_o_commit_fora_de_parecer_segue_o_caminho_manual`).

Gatilhos: portão de merge (mescla automática da develop), código executado fora do sandbox (`bin/forge-fechar`).

## O que o RB6 entrega (conferido)
- `commit:` lido pelo `forge-check` no parecer escolhido, só 40 hex minúsculos e único (`bin/forge-fechar:2709`); o valor vai ao git só depois do regex, sem injeção de opção.
- Ancestralidade, pai único, A ou M, 100644 e nome exato (`:2467-2479`), falha de leitura fecha (`:2468`, `:2471`). Commit vazio, apagamento, link, submódulo, `docs/security/aceites/` e subpasta param. O head conferido é o mesmo do merge (`--match-head-commit`, AT9).
- `python3 -I tests/test_fechar_automatico.py` no 4d45642f: 77 testes, OK. `shellcheck -S info bin/forge-fechar`: limpo.

Risco residual, sem mudança por este corte: quem tem escrita pode reescrever o `commit:` de um parecer para depois do próprio código, e o RB6 aceita. É o AT7 da conta única de autor e revisor (ADR 0019, risco do dono já registrado no E1.2575), fechado só pela identidade própria dos agentes (G4).

## Achados
- A1 (bloqueante) bin/forge-fechar:2467 · a extração tira da fonte o `de` da guarda de ancestralidade do --esperar-pareceres (spec v049-merge-esperar-pareceres.json) e duplica o laço do RB5 (:2750; 3 mutantes da v049-mescla-automatica-c3-2.json): o portão perde a prova por mutação; alinhar as specs no mesmo commit
- A2 (bloqueante) tests/test_fechar_automatico.py:473 · `README.md` citado como caminho fora de parecer reprova o Guarda do test_reval_delta. Citação benigna (nome, sem leitura de conteúdo): somar `"tests/test_fechar_automatico.py": 1` ao `_NOME` de tests/test_reval_delta.py:117-128

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a suíte do arquivo e os dois testes vermelhos do CI rodados à mão, `shellcheck`. Não usadas: `gitleaks`, `osv-scanner`, `zizmor` (o diff não traz workflow, dependência nem segredo).
