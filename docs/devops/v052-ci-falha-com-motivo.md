---
tipo: revisao-devops
contrato: 1
pedido: v052
branch: melhoria/v052-ci-falha-com-motivo
commit: 64f4efe2337257411d31980cda96e7f256219500
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-24
---
# Review de devops: v052 (CI mostra o motivo da falha, PR 1734), 2.ª rodada

## Detalhes
Aprovado. O defeito da 1.ª rodada (`controle vermelho` fora da anotação) fechou. `actionlint` e `zizmor` saíram do escopo por decisão técnica do pedido (E900.73); os workflows foram conferidos por leitura, ensaio e testes.

- ci: 64f4efe2337257411d31980cda96e7f256219500 verde

### O que mudou desde o 1cd5be28e
- **`controle vermelho`:** entrou no padrão das classes que reprovam (`scripts/anotar-motivo.py`). Ensaio em registro de brinquedo: seguido de `morreu`, e junto de um `sobreviveu`, ele sai na anotação.
- **Fim do registro:** vale quando o passo reprovou e nenhuma linha virou erro. Saem as últimas 8 linhas que não são ruído; aviso do executor não toma mais o lugar do motivo; registro vazio ou ilegível ainda dá um erro. Passo que não reprovou não ganha erro.
- **`outcome` dos passos:** o passo de texto do PR ganhou `id: texto`; `REGRAS` e `TEXTO` entram por `env`, na ordem dos registros. Espera do rótulo termina a conferência em `success` e fica só como aviso; passo pulado ou cancelado não inventa erro.
- **`arquivo_da_violacao`:** vem da catraca ao lado do anotador. Na `catraca.yml` os dois vêm da mesma base. A catraca da base-sha `f0b87856` já tem a função e carrega com `python3 -I` (ensaiado). Se a função faltar ou a carga falhar, a violação protegida sai como erro, nunca como espera.

### Perguntas do brief
- **Gatilho, permissões, código de saída e tempo:** iguais nos dois workflows. `on`, `concurrency`, `permissions` e `timeout-minutes` sem mudança. Os três passos com `tee` devolvem o código do comando (`PIPESTATUS[0]`), também com o registro não gravável. O passo novo da catraca sai 0 mesmo se o anotador falhar; o da mutação só roda em `failure()`.
- **Script ausente na base:** o passo da catraca sai 0 sem anotar. É o caso deste PR: a anotação da catraca só passa a valer depois que o script estiver na base. Na mutação o script vem do checkout do PR.

### Afrouxamento real: não
Muda arquivo protegido (`.github/workflows/`), por isso a catraca espera o rótulo do dono. Nenhum check, teste, regra, permissão ou condição de bloqueio foi retirado ou abrandado.

### Conferências
- CI do head revisado: suíte, mutação, instalação e conferência da catraca concluídas sem vermelho. Fora ficam `bateria` e `bateria (pareceres)`, pelos pareceres anteriores reprovados, e `catraca`, que espera o rótulo.
- Local: `test_ci_falha_com_motivo`, `test_ci_workflow`, `test_espera_amarela`, `test_catraca_rotulo_nao_cancela` e `test_catraca_limpeza_nao_cancela` (145 testes, OK). Mutantes provados pelo CI (`tests/mutantes/v052-ci-falha-com-motivo*.json`).

## Custo e rollback
Sem recurso novo, artefato, cache ou runner pago (`R-CUSTO`). Volta: reverter o PR; não há estado persistido nem migração.
