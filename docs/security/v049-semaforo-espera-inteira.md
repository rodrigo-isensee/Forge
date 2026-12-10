---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-semaforo-espera-inteira
commit: 320bf7caf89be22c4510ce2eea25dfe5bfe0bb7d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-06
---
# Review de segurança: v049 (E1.748, SEMAFORO-ESPERA-NAO-INTEIRA-ORFAO, PR 1270)

## Gatilhos
Gatilhos: hook protegido (`.githooks/pre-push`, semáforo da rodada pesada), entrada de ambiente que chega a conta aritmética do shell.

## Achados

## Sondas
- S1 · `FORGE_SEMAFORO_ESPERA_S='a[$(touch invadiu)]'` na guarda de .githooks/pre-push:655 · espera: teto=300, sem arquivo invadiu · obtido: teto=300, invadiu ausente
- S2 · valores `1.5`, `1 0`, `-5`, `0`, `08`, `99999999999999999999`, `1000000`, `$'5\n'` na mesma guarda · espera: teto=300 em todos · obtido: teto=300 em todos
- S3 · valores `1`, `999999` e vazio (cai no `:-300`) na mesma guarda · espera: 1, 999999 e 300, sem aviso · obtido: 1, 999999 e 300
- S4 · `python3 -m unittest tests.test_pre_push_semaforo` na cópia de revisão · espera: OK · obtido: Ran 17 tests, OK

## Detalhe dos achados
Diff lido: `d7841adc..320bf7ca` (3 commits): `.githooks/pre-push:653-658`, o teste em `tests/test_pre_push_semaforo.py`, a spec de mutantes e o fragmento do changelog.

- **afrouxa: não.** A mudança só acrescenta uma guarda antes de lançar o semáforo (`.githooks/pre-push:655-658`); nenhum bloqueio do hook foi tocado (fila `flock`, conferência da árvore, `R-VERIFY`, saídas de falha seguem iguais). O caminho com valor válido é idêntico ao de antes.
- **Contorno fechado:** antes, o valor do ambiente ia direto a `$((SECONDS + teto))` (`:661`); a conta do shell avalia o índice de `a[...]` e roda o `$( )` dele, e um valor inválido abortava a função com o semáforo já em segundo plano (órfão). Agora a regex ancorada `^[1-9][0-9]{0,5}$` roda antes do `&` (`:659`), então nada não numérico chega à conta e o semáforo só nasce com teto válido. Ancoragem de fim confere a linha nova (S2). Seis dígitos no máximo afastam o estouro do inteiro; sem zero à esquerda afasta a leitura octal.
- **Caminho de ataque realista do defeito antigo:** baixo. Quem define a variável de ambiente já executa comandos como o próprio usuário; o ganho era confiabilidade (semáforo órfão, conta quebrada), não elevação. A correção é proporcional (configuração validada, sem código novo além da guarda).
- **Testes:** os 8 novos de `PrePushSemaforo` cobrem `$( )`, crase, 20 dígitos, espaço, negativo, 0, 08, vazio e valor válido, e afirmam semáforo não órfão e o arquivo `invadiu` ausente; mutantes M1-M3 conferidos por leitura (âncora única, `para` válido), não rodados aqui.
- **Mesma família, fora do delta (cartão, não achado deste PR; G1.2):** `bin/forge-testes:1407` e `bin/forge-mutante:1283` leem a mesma variável com `float(...)`; `inf` vira espera sem teto e texto não numérico levanta exceção. Sem caminho de ataque além do próprio usuário; vai como melhoria ao dono dos scripts.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, grep, sondas locais da guarda no shell e os testes afetados; nenhuma varredura externa, nenhum mutante nesta máquina.

- ci: 320bf7caf89be22c4510ce2eea25dfe5bfe0bb7d verde
- detalhe: `gh pr checks 1270` rc=0; suíte 1-10/10, bateria, catraca e instalação em pass; pendente só `bateria (espera parecer)`.
- suíte: 320bf7caf89be22c4510ce2eea25dfe5bfe0bb7d rc=0 módulos=test_pre_push_semaforo
