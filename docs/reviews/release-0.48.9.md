---
tipo: review
contrato: 1
pedido: release-0.48.9
branch: melhoria/v049-marca-0489
commit: 0c7c4366aa97a564b7722fb131fcacb2c3fdef0b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: release-0.48.9, marca da 0.48.9 (PR 1197) e a leva inteira contra a main (E2.1)

Primeira rodada: lista tudo. Clone próprio em `~/.forge-contrib/wt/v049-marca-0489-tech-lead`, head `0c7c4366`. Pela ordem do dono de 04/12 (21h02), nada de suíte, mutação ou teste grande aqui: só leitura do diff e checagens baratas; a suíte vale pelo CI do PR.

- ci: 0c7c4366aa97a564b7722fb131fcacb2c3fdef0b verde

## Conferências
- CI: `gh pr checks 1197` no head `0c7c4366` (run 47439514407 e Catraca 47439590191): suíte 10/10, instalação (python 3.14, o e2e), verificações longas, passos, pareceres, python 3.14, teto de pulados, árvore já provada, catraca e catraca (conferência) `pass`; os `skipping` são os jobs de push na develop. Só `bateria (espera parecer)` está pendente, o sinal que espera este parecer (rc 8 por ele).
- Alcance: `origin/main` = `3b8ef0bc`. `git diff HEAD...origin/main` vazio: a main não tem árvore fora da develop (só merges de promoção). `origin/main..HEAD` = 170 arquivos, +6380/-346; primeiro pai: 20 merges (#1159, #1175 a #1178, #1180, #1182, #1183, #1185 a #1196) e a marca.
- Portões por item: os 20 itens têm parecer `aprovado` de review, QA e segurança no diff (`docs/reviews`, `docs/qa`, `docs/security`, `v049-*.md`, 60 arquivos), todos `MERGED` na develop com o CI do PR.
- Marca (`0c7c4366`): `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` 0.48.8 -> 0.48.9 (patch, série das releases); as 22 linhas `- ` dos 20 fragmentos apagados (lidas em `HEAD^`) aparecem uma vez cada no `CHANGELOG.md` (`grep -cxF` = 1); a seção `[0.48.9] - 2026-12-04` tem 22 entradas. `bin/forge-changelog conferir-release`: `ok: changelog.d/ sem fragmentos pendentes`; sobra só o `README.md`.
- Controles lidos na leva (`.github`, `hooks`, `agents`, `skills/*/SKILL.md`, `tests/config.json`): `tests/config.json` só acrescenta invariantes (TaskStop no `tools:` do Jarvis, a leitura do ritmo-e-corte antes de encerrar tarefa, a guarda de commit, envio ou junção), nenhum removido; `espera.yml` repete só o `HTTP 404` (3 leituras) e segue vermelho em outro erro; `hooks/_comum.py` alonga o prazo pela carga sem encurtar, teto 7,5 s mais 0,5 + 0,5 abaixo do `timeout` de 10 s.
- `forge-check docs --base main` (depois do commit deste parecer): rc 1, `docs/qa/v049-catraca-afrouxa-rqa.md: achados: linha do bloco ## Achados fora do formato (...): "Nenhum." (R-QA)`; o arquivo veio do #1187 (060900ca) e entra no PR da main com a leva (A3).
- Corpo do PR 1197: o #1181 entra na tabela de itens, mas `58124e9e` (merge dele) já é ancestral de `origin/main`; a leva contra a main tem 20 itens, não 21 (A2).

## Regras afrouxadas
Os 7 PRs da leva com o rótulo `afrouxa-regra` (lidos com `gh pr view`), e o #1195, que afrouxa um limiar sem o rótulo:

| PR | Regra / controle | Motivo | Leitura do review |
|---|---|---|---|
| #1175 | parecer como status (`bin/forge-check`, ADR 0019 D-A) | o status publicado passa pela mesma `pendencias_do_texto` do arquivo | aperta: paridade do status com o arquivo |
| #1182 | prazo do vigia dos hooks (`hooks/_comum.py:2862`), título destacado | sob carga alta os 3 s recusavam chamada legítima | afrouxa de fato: prazo até 7,5 s com load1/núcleo > 1; prazo vencido segue recusando, cabe no corte de 10 s |
| #1178 | `.github/workflows/espera.yml` | o 404 transitório logo depois do PR aberto avermelhava a espera | afrouxa pouco: 3 leituras só no 404; outro erro e 404 persistente seguem em falha fechada |
| #1187 | `tests/catraca.py` (R-CONFORMIDADE) | o rótulo e a marca valiam para qualquer regra | aperta: o rótulo vale só para os IDs declarados no título |
| #1189 | `bin/forge-check` (regras do destino) | regras não lidas contavam como "sem check exigido" | aperta: reprova com "regras de <base> não lidas" |
| #1192 | `bin/forge-check` (contagem de voltas) | o próprio brief saía da contagem pelo caminho relido | aperta: identidade e sha256 dos bytes conferidos |
| #1193 | agente Jarvis, ferramenta `TaskStop` (R-TETO) | vaga do time presa por agente parado (ordem do dono de 04/12) | amplia poder do Jarvis; invariantes prendem a guarda (nunca no meio de commit, envio ou junção) |
| #1195 (sem rótulo) | semáforo pesado, `hooks/pesado.py:175` (O7, R-TETO) | ORDEM DO DONO 04/12 15:01 e 16:03: folga de 3 GB pela medida do container | afrouxa o limiar: de MemAvailable >= piso + 4 (6 GB) para livre do cgroup >= max(piso, 3) (3 GB); coberto pela ordem do dono (A1) |

## Achados
- A1 (recomendado) hooks/pesado.py:175 · o #1195 baixa a folga do semáforo de piso+4 GB (6 GB) para max(piso, 3 GB), por ordem do dono, sem rótulo afrouxa-regra; a tabela do PR 1197 não o lista. Pôr a linha na tabela do PR homolog -> main (E3.1).
- A2 (recomendado) CHANGELOG.md:7 · a seção 0.48.9 cobre 20 itens; o corpo do PR 1197 conta 21 com o #1181, cujo merge 58124e9e já está na origin/main. Tirar o #1181 da tabela de itens no PR da main.

## Parecer
Reprovado só por A3. A marca junta os 20 fragmentos sem perda nem duplicata, sobe os dois manifestos a 0.48.9, e a leva contra a main é exatamente os 20 itens com review, QA e segurança aprovados; o CI do head `0c7c4366` está verde, e2e incluso, e o código da leva está aprovado. Falta o formato de um parecer de QA da leva, que o `forge-check docs --base main` recusa (A3): corrigido num commit só desse arquivo, a revalidação lê o delta. A1 e A2 são do texto do PR da main e entram na E3.1, sem nova rodada.

O A3 da rodada 1 (`docs/qa/v049-catraca-afrouxa-rqa.md:38`, bloco de achados com "Nenhum.", `forge-check docs --base main` rc 1) saiu da lista de achados por estar resolvido; ver a revalidação.

## Revalidação (volta 1, head 170d60dd)
- `forge-check parecer delta docs/reviews/release-0.48.9.md`: intervalo `0c7c4366..170d60dd`, "delta: nenhum arquivo do domínio mudou", "revalida: sim (este parecer barrou)".
- delta lido: `22f07e18` (qa-engineer; a pasta é do QA) apaga só `docs/qa/v049-catraca-afrouxa-rqa.md:35-38` (linha em branco, cabeçalho de achados e "Nenhum."), 1 arquivo, -3 linhas. Os pareceres de QA (`76483747`, aprovado) e de devops (`170d60dd`, aprovado) entram no intervalo só como documentos e não foram relidos.
- `forge-check docs --base main` no head `170d60dd`: `docs: ok`, rc 0. A3 resolvido.
- CI: o código é o mesmo do `0c7c4366` (delta só em `docs/`), cujo CI ficou verde, e2e incluso (rodada 1); o run do `170d60dd` (47452684048) estava em andamento na leitura, com `bateria (pareceres)` vermelho por este parecer ainda reprovado.
- Veredito da revalidação: A3 resolvido, sem mudança de código; A1 e A2 seguem recomendados e vão ao corpo do PR homolog -> main (E3.1). Aprovado.
