---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-semaforo-pre-push
commit: f0f238ab9d9d55a35cd0fbfceb01a730c0a9741f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1407, delta do conserto do CI do PR 1138)

- ci: f0f238ab9d9d55a35cd0fbfceb01a730c0a9741f verde

Delta lido (`forge-check parecer delta`, a8476ae5..f0f238ab): no domínio, `bin/forge-testes` (uma entrada nova no `MAPA`, `hooks/pesado.py` ligado a `RODAM_OS_HOOKS` + `test_pre_push_semaforo`, `test_pesado_fila`: só escolhe testes a rodar, não afrouxa nada) e `tests/test_pre_push_semaforo.py` (`AMBIENTE = sem_manutencao(curto.AMBIENTE)`, o ponto único de `tests/ambiente_git.py`, que só junta chaves `GIT_CONFIG_*` de manutenção ao ambiente do teste). `.githooks/pre-push` não mudou. Nenhum achado novo.

## Gatilhos
Gatilhos: controle do Forge (`.githooks/pre-push`, hook `pesado`, R-TETO, R-VERIFY).

## Achados
- A3 (recomendado) .githooks/pre-push:655 · não explorável: a variável vem do ambiente de quem já roda o `git push`, sem fronteira nova. FORGE_SEMAFORO_ESPERA_S não inteiro aborta a conta depois de lançar o semáforo. Correção: validar o teto como inteiro (padrão 300) antes de lançar. Vira cartão.

## Detalhe dos achados
Achados anteriores: A1 e A2 resolvidos (código intocado). A3 inalterado em `.githooks/pre-push:655` (`teto=$((SECONDS + teto))` depois do `&` em 653); correção mínima `case "$teto" in ''|*[!0-9]*) teto=300 ;; esac` antes do lançamento; severidade baixa, esforço P, dono quem aplica no arquivo travado; aberto agora com `não explorável:` (R-SEGURANCA), para seguir como cartão.

Rodado aqui no head f0f238ab: `python3 -m unittest tests.test_pre_push_semaforo` (9 testes, OK). CI do PR 1138 no head f0f238ab todo verde (suítes 1 a 10, bateria, instalação, catraca).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: `forge-check parecer delta`, `gh pr checks`, o teste do semáforo; o delta não traz credencial, dependência nem workflow.
