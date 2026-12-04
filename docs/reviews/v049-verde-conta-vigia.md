---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-verde-conta-vigia
commit: 62e6c7665d5bc401511b7b94af8582c7ba9c5ab9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049, corte V1 do VERDE-CONTA-OBRIGATORIO-AUSENTE (PR #1165, E1.84)

Instância do tech-lead diferente da autora (E1.74). Li o diff `9b5679d6..62e6c766` (5 commits), o desenho `verde-conta-desenho-0312.md` (seções 0 a 3 e critério de parada), o `espera.yml` e o agregador do `ci.yml` (para julgar a mudança fora do desenho) e o ruleset real da `develop` (`gh api .../rules/branches/develop`: `bateria`, `bateria (python 3.14)`, `catraca`).

- ci: 62e6c7665d5bc401511b7b94af8582c7ba9c5ab9 verde

`gh pr checks 1165` no head `62e6c766`: todos os jobs pass, `instalação (python 3.14)` (e2e) incluso, as 10 partes da suíte, `catraca` e `catraca (conferência)`. O rc 8 vem só do status `bateria (espera parecer)` pendente ("Falta o parecer"), que espera este parecer. Os `skipping` são os jobs de push na develop.

## O que foi conferido
1. **Faz o que o desenho pede (V1).** Exigidos do ruleset e da proteção clássica do `baseRefName`, lidos uma vez, e só com o PR em OPEN (o teste de MERGED/CLOSED prova que as regras nem são lidas). O `--exige` soma. O exigido só conta em SUCCESS, e o pulado ou neutro sai `fim=vermelho: bateria (SKIPPED)`. O nome de espera nunca cobre o exigido (`fim=espera`, rc 3). Regras não lidas dão `fim=erro`, rc 2. Lida como lista positiva: o ruleset precisa ser lista JSON de regras na forma, e a proteção um objeto com `contexts` ou o 404 `Branch not protected`. O 403 e o outro 404 só avisam, como manda a D-a. O destino passa pela forma `DESTINO` antes da API.
2. **A mudança fora do desenho** (a variante de espera pendente também dá `fim=espera`) está correta. O desenho já previa a variante pendente (seção 3, ESPERA-AMARELA: "concluída em success (hoje) ou pendente (depois do cartão)"). O `espera.yml` grava o status `bateria (espera parecer)` como pending no head, e é o que está no rollup do próprio #1165. Sem a mudança, o vigia esperaria até o parecer, o que contraria o objetivo do `em_espera`. Essa saída não esconde vermelho: o agregador só ganha o sufixo com todos os needs em success (`ci.yml:735`), e os demais checks pendentes ainda seguram a espera (`test_nome_de_espera_pendente_nao_segura_a_espera`). A saída nunca é verde.
3. **Critério de parada.** O espera-cobre, o pulado-verde e o regras-sem-rede do vigia têm os oráculos que o desenho nomeia. Os A1 a A6 do PR têm teste de comportamento. O `test_regras_lidas_uma_vez_por_execucao` está como asserção da sequência de chamadas em `test_pendente_e_depois_verde_sai_com_0`.
4. **Testes.** O `gh` falso casa o comando inteiro e sai com 99 em qualquer outro (checklist 12). O ambiente é montado do zero, sem `GH_TOKEN`, `CI` ou `GITHUB_ACTIONS`, e o subprocesso usa `python3 -I`. Duas expectativas mudaram para o lado estrito (espera vira `fim=espera`; `--exige` soma), como o desenho anuncia.
5. **Guardas e mutantes.** `forge-mutante --cobertura --base 9b5679d6`: nenhuma linha descoberta. Uma isenção justificada: a linha apagada do `--exige` que trocava a lista. `--conferir --base 9b5679d6`: "o trecho de cada spec do diff está no lugar". As specs `v048-vigiar-ci*.json` foram realinhadas (AR-12). Rodei as 3 specs do item com 1 processo e a carga abaixo de 8: 19 de 19 morreram, rc 0. M17 e M19 morreram por erro do teste declarado.
6. **Tamanho (H1).** `bin/forge-vigiar-ci` +91 −20, docstrings incluídas, abaixo de 150. Um comportamento só.
7. **R-CUSTO:** duas leituras REST grátis por execução, sem run novo. **R-NEUTRO:** nada de projeto. Fragmento em `changelog.d/` presente, e a skill `esperar-estado/envio-longo.md` foi atualizada com a saída nova.
8. **Commits:** Conventional Commits em português, um por mudança coerente. Os itens do Entregar do E1.74 (código, testes, specs, skill, fragmento) estão todos nos commits.

Suíte do item rodada à mão: `python3 -m unittest tests.test_vigiar_ci`, 35 testes OK.

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:86 · O ruleset é lido com per_page=100 e sem --paginate. Uma branch com mais de 100 regras ativas perderia, calada, a required_status_checks da página 2. Hoje não ocorre; vira cartão: paginar ou recusar quando vierem 100 itens.
- A2 (recomendado) bin/forge-vigiar-ci:155 · Exigido em SUCCESS com a variante de espera ainda pendente (o espera.yml atrasado ou falho) segura o vigia sem teto. Já acontecia antes do V1, não é regressão. Vira cartão: com o exigido presente em SUCCESS, a variante pendente não deveria segurar.

## Parecer
**Aprovado** no head `62e6c7665d5bc401511b7b94af8582c7ba9c5ab9`. O corte fecha o verde falso de #1132 e #1135 (A2 e A3 do desenho) e o caminho sem rede (A4) com falha fechada. Os testes são de comportamento e os mutantes das guardas novas morreram todos. O CI do head está verde. Os dois achados são recomendados e viram cartão depois do merge; nenhum bloqueia.
