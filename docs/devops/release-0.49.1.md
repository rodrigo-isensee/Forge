---
tipo: revisao-devops
contrato: 1
pedido: release-0.49.1
branch: melhoria/v049-marca-0491
commit: 2237d0f5dbc63cedcf72d544a8c9a30d70771f45
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-05
---
# Parecer de devops: release-0.49.1 (E2.3)

- ci: 2237d0f5dbc63cedcf72d544a8c9a30d70771f45 verde

Gatilho: mudança em `.github/workflows/ci.yml`, `.githooks/pre-push`, `scripts/preparar-estacao.sh` e hooks de máquina. Escopo: `origin/main..2237d0f5` (PR 1271), num parecer só.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:417 · o job e2e (3.14) e o `diario.yml:82` seguem no pino 2.1.296 e o job de passos no 2.1.337: duas versões do CLI no mesmo CI. Alinhar em cartão depois do merge (já era o A1 do parecer v049-ci-validate-pino).
- A2 (recomendado) scripts/preparar-estacao.sh:1 · `actionlint` e `zizmor` ausentes nesta estação: o `ci.yml` não pôde ser lintado aqui; só `shellcheck` presente. Quem instala é o `scripts/preparar-estacao.sh`.

## Detalhes
Aprovado. O que a leva muda contra a main, por área:
- Pino do plugin validate (PR 1253, E1.539): `ci.yml:586` e `:591-606` sobem a instalação do CLI do job de passos para 2.1.337 (versão exata, `--allow-scripts` só do pacote do CLI, nova tentativa só na instalação). O `--strict` aceita um único aviso, o da pasta `bin/` (desenho do Forge, ADR 0001), e só se o texto for exatamente esse: uma linha de aviso, sem erro, sem "N warnings", rc 1 e a linha final esperada; qualquer outro aviso ou erro reprova (R-VERIFY: nada de `continue-on-error`, nada de check desligado). O aceito sai no log e como `::warning`. A entrada vem de arquivo do runner, não de contexto não confiável. `permissions`, gatilhos, SHAs de ações e `concurrency` não mudaram; nada escreve na main (R-MAIN); sem custo novo (R-CUSTO).
- Semáforo e folga de memória (`bin/forge_apoio_testes.py`, `bin/forge-testes`): a folga do cgroup passa a descontar anon, shmem e kernel sem o slab recuperável, e cai na conta antiga se algum dos quatro campos faltar; campo forjado (negativo, slab acima do kernel) não dá folga. É conservador: nunca sobra folga sem dado. O mapa de testes afetados ganha os módulos novos, e o `--afetados` sem teste agora diz o motivo em vez de passar por verde mudo.
- Pre-push (`.githooks/pre-push`): a saída 3 do plano dirigido (testes verdes, catraca pedindo o rótulo do dono) sai 3 com mensagem de espera, não anota prova nem segue o envio. Fecha o caminho de tratar espera como verde (R-VERIFY), sem relaxar bloqueio.
- Hooks de máquina: `medir-maquina.py` anota sob `flock` não bloqueante (só a chamada que pega a trava grava; relógio no futuro não para a anotação); `recibo.py` troca a abertura de turno por fala final seguida de registro da conversa; `_comum.py` e `conformidade.py` movem a citação do trecho para o módulo comum e a mascaram (valor de atribuição, token do GitHub, controle e formato, crase), com a medida da máquina na linha do prazo vencido. Nenhum afrouxa decisão de bloqueio.
- Isolamento (`scripts/preparar-estacao.sh`): a prova exige mais pontos de montagem dentro do isolamento do que fora, então volume já montado não dá verde falso; `FORGE_MONTAGENS` vinda do ambiente é recusada. Endurece a prova.
- `bin/forge-copia`: o clone nasce com `gc.auto=0` e `maintenance.auto=false` (config local do clone); a limpeza roda à parte.
- Checks exigidos e promoção: o CI do head está todo verde (suíte em 10 partes, e2e, instalação 3.14, teto de pulados, árvore já provada, catraca e conferência). Pendente só `bateria (espera parecer)`, que espera este parecer, como esperado; o merge exige todos. A leva não altera checks exigidos, proteção de branch, rulesets nem `environments` (R-CONFORMIDADE). A promoção develop → homolog → main segue R-FLUXO: PR da homolog para a main mesclado pelo dono; a release só depois (R-MAIN). Sem workflow novo e sem escrita na main.

Ferramentas: `shellcheck` presente; `actionlint` e `zizmor` ausentes (A2). Leitura do diff e do `gh pr checks 1271`; sem suíte local.

## Custo e rollback
Sem minuto novo de CI relevante (a instalação do CLI troca de versão, não de quantidade). Rollback: reverter o PR; o pino volta a 2.1.296 e os hooks ao estado anterior, sem migração.
