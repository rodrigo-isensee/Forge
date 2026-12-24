---
tipo: revisao-devops
contrato: 1
pedido: v052
branch: melhoria/v052-ci-falha-com-motivo
commit: 1cd5be28e49bc5fc8b99bd68aa04cd0e7c952fd2
parecer: reprovado
revisor: forge:devops-engineer
data: 2026-12-24
---
# Review de devops: v052 (CI mostra o motivo da falha, PR 1734)

## Achados
- A1 (bloqueante) scripts/anotar-motivo.py:31 · mutante com `controle vermelho` não é lido: com outros mortos depois, a anotação traz 3 linhas `morreu` e omite o que falhou; com um sobrevivente junto, some também. Reproduzido no head.
- A2 (recomendado) .github/workflows/catraca.yml:81 · `actionlint` e `zizmor` ausentes na estação: os dois workflows foram conferidos por leitura, ensaio e testes, sem o portão dessas ferramentas.

## Detalhes
Reprovado por um defeito na anotação. O resultado dos passos está correto.

### A1
`bin/forge-mutante` imprime `<id> · controle vermelho · <arquivo>` quando o teste já falha sem o mutante (saída 2). O padrão de `scripts/anotar-motivo.py` (linha 31) aceita só `sobreviveu`, `inválido` e `sem veredito`.

Reprodução com registro de brinquedo, um `controle vermelho` seguido de três `morreu`: a anotação sai como `spec: x.json` mais as três linhas `morreu`, sem a do controle. Com o `controle vermelho` junto de um `sobreviveu`, sai só o `sobreviveu`.

Sugestão: incluir `controle vermelho` no padrão da linha 31 e um teste com os dois registros acima. Pelo mesmo caminho, no registro sem linha de mutante reconhecida, um aviso com prefixo `forge-mutante:` toma o lugar do fim do registro; o conserto deve conferir que a linha do motivo continua na anotação.

### Resultado dos passos (perguntas do brief)
- **Código de saída:** igual ao anterior. Os três passos usam `pipefail` e devolvem `PIPESTATUS[0]`. Os testes do PR cobrem rc 0, 1 e 2, com registro gravável e não gravável, nos três passos. Ensaio próprio do rc 3 da conferência, também com os dois registros: espera verde com último check `nenhum` ou `failure`; vermelho com `success`. Falha só do `tee` não reprova passo que passou, e não esconde falha do comando.
- **Verde e vermelho:** nenhum passo fica verde com falha nem vermelho sem falha. O anotador da mutação só roda em `failure()`, com o job já vermelho. O da catraca roda em `!cancelled()` e sai 0 mesmo se o script falhar.
- **Script ausente na base:** o passo da catraca sai 0 sem anotar (`[ -f "$anotador" ] || exit 0`). É o caso deste PR: a base-sha `f0b87856` não tem `scripts/anotar-motivo.py`, logo a anotação da catraca só passa a valer depois da entrada na base. O mesmo vale para promoções cuja base ainda não o tenha. Na mutação o script vem do checkout do próprio PR.
- **Gatilhos, permissões e tempo:** `on`, `concurrency`, `permissions` e `timeout-minutes` sem mudança nos dois workflows. Os passos novos não recebem token nem variável sensível. Na catraca, o anotador vem da base, como a própria catraca.
- **Stdout e stderr:** passam a sair juntos pelo `tee`; o texto exibido no registro é o mesmo, com possível mudança de ordem entre os dois.

### Afrouxamento real: não
Muda arquivo protegido (`.github/workflows/`), por isso a catraca espera o rótulo do dono. Nenhum check, teste, regra, permissão ou condição de bloqueio foi retirado ou abrandado; o código de saída dos comandos segue decidindo o passo.

### Conferências
- CI do head `1cd5be28e49bc5fc8b99bd68aa04cd0e7c952fd2`: concluído, sem vermelho; pendentes só `bateria` (falta parecer) e `catraca` (falta rótulo).
- Local: `tests/test_ci_falha_com_motivo.py`, `test_espera_amarela`, `test_catraca_rotulo_nao_cancela`, `test_catraca_limpeza_nao_cancela` (55 testes, OK) e `test_ci_workflow` (77 testes, OK). Mutantes provados pelo CI (`tests/mutantes/v052-ci-falha-com-motivo*.json`).
- `shellcheck` disponível na estação; `actionlint` e `zizmor` ausentes.

## Custo e rollback
Sem recurso novo, artefato, cache ou runner pago (`R-CUSTO`): um `tee` para `$RUNNER_TEMP` e um passo de poucos segundos. Volta: reverter o PR; não há estado persistido nem migração.
