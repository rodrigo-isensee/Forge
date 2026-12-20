---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-apaga-ao-enviar
commit: b7217afc24a664f6ca744a600c53af38d3a02efd
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3051, PR 1615, corte A1 de COPIA-APAGA-AO-ENVIAR), revalidação da volta 2

Rodada 3, só o delta: `forge-check parecer delta docs/reviews/v049-copia-apaga-ao-enviar.md`, intervalo `3c442e34..b7217afc` (volta 2: o A6 da segurança e o A4 deste review), no domínio `bin/forge-copia`, `tests/test_forge_copia_varrer.py` e as specs `tests/mutantes/v049-copia-apaga-ao-enviar-7.json` e `-8.json`; `revalida: sim`. Os pareceres de QA e de segurança ficam fora do domínio. Revisão numa cópia própria (`forge-copia --papel tech-lead`, sufixo `-3`).

## Achados
- A5 (bloqueante) bin/forge-copia:661 · a chamada nova passa rede=None ao conferida pela sombra, e o status da sujeira (:598) só leva --ignore-submodules=all com `rede`; o gitlink posto entre o ls-files (:1092) e o status desce ao submódulo (S5 da segurança, A6 dela). Ligue a flag à sombra, não à rede

## Sondas

## Parecer
Reprovado, por um defeito provado do delta: a guarda do `--ignore-submodules=all` (`bin/forge-copia:598`) usa `rede` como sinal de "git pela sombra". Até a volta 1 os dois andavam juntos (só o `remover` chamava o `conferida`, sempre com `rede`); a volta 2 abriu o primeiro chamador da sombra sem rede (`:661`), e a guarda ficou presa à variável errada. A sonda é da segurança (S5 do parecer dela, `docs/security/v049-copia-apaga-ao-enviar.md`, A6): cito, sem refazer. A correção é a mesma do A6 dela, e um teste só (a S5 na classe `Entregues`, com o gancho em `ler`) fecha os dois achados. Sugestão de forma: a flag sempre que o `g` é a sombra (o `conferida` é o único que passa a sombra à `sujeira`), sem depender de `rede`; o `apagar` do `limpar` segue sem ela.

O resto do delta está certo. O A4 deste review fecha: o `rmtree` falho grava `falhou: não consegui apagar (...)` (`:1206`), e nenhum código lê o campo (`grep desfecho` em `bin/`). O `avaliar` com `comum` (`:654-662`) lê o HEAD e decide pela sombra, com o gitlink antes do status, e devolve a mesma tupla: o `varrer` só usa a branch e o solto, e o `remover` descarta o `g`. O `pr_mesclado` saiu do `avaliar` sem mudar o `limpar` nem o `--enviadas` (o padrão verdadeiro segue na `sujeira` e no `conferida`). O mutante reapontado e as guardas novas têm teste do ramo de falha: `bin/forge-mutante --cobertura --base 3c442e34` deu rc=0, com `bin/forge-copia:654`, `:657`, `:662` e `:982` cobertas e a isenção do `not branch` com motivo que confere (o `--entregues` troca o texto do motivo).

**Afrouxamento real além do declarado: não.** O delta só aperta (o `--entregues` deixa de rodar git com a config da cópia no `avaliar`); o afrouxamento real segue o da rodada 1, pela ordem do dono de 18/12 14:00, com o título destacado; o rótulo `afrouxa-regra` segue fora do PR (lista vazia) e é do dono (`R-DECISAO`).

**Teto (H1):** `bin/forge-copia` 166+22 = 188 linhas contra `c59d4c9b` (`git diff --numstat`), declarado no PR (`teto: excedido, 188 linhas, ...`). Aceito pelo mesmo motivo da rodada 2: a correção dos bloqueantes da segurança tem de entrar neste item.

Checklist do delta: `R-REVIEW`, `R-NEUTRO`, `R-CUSTO` sem violação; dois commits em Conventional Commits, em português. PA-7: AR-12 (specs 7 e 8 realinhadas; a mutação das 15 specs do diff verde no run do `b7217afc`); AR-1 e AR-2 (a cobertura acima); AR-4 e AR-5 (os testes novos rodam pelo `no_processo` e pelo `soltar` da classe, sem rede). Teste rodado na cópia: `python3 -m unittest tests.test_forge_copia_varrer.Entregues`, 31 testes, OK. A mutação local dos três mutantes novos não rodou (máquina acima do teto de carga); vale a do CI.

CI do `b7217afc` (run 50686335314): mutação, catraca e instalação verdes; partes 3 e 4 da suíte vermelhas fora do diff (`test_forge.ConferirBrief`: a develop andou de `e9e80ee` para `d19cf74` no meio do run; `test_volta_por_delta.PqDeMerge`: gh sem rede). Pedi o rerun só dos jobs falhos por esse motivo de infraestrutura; o envio do parecer da segurança (`699018ce`) abriu run novo no head.
