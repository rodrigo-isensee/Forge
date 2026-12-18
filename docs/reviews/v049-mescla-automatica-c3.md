---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c3
commit: 91fb3d84ee0e7373cc253e63680f98ad0b0f6adb
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2740, PR 1586, 3º corte da mescla automática, RB5), revalidação

Esta é a revalidação no head `91fb3d84`. Li só o delta do `forge-check parecer delta docs/reviews/v049-mescla-automatica-c3.md`, intervalo `c4339081..91fb3d84`. No domínio entram `bin/forge-fechar`, `tests/test_fechar_automatico.py` e as duas specs `tests/mutantes/v049-mescla-automatica-c3*.json`.

afrouxamento real: não. O `--disparo` só ganhou paradas. O recuo ao `<pedido>.md` sem conferência saiu, e com ele a guarda que o declarava nas specs. O caminho manual não mudou.

## Achados
- A1 (bloqueante) bin/forge-fechar:2641 · O git grep desce às subpastas de docs/<pasta>/, e o forge-check pr só lê a raiz, sem README nem _*. Um aprovado mais novo numa subpasta vence o riscos-aceitos vigente e o merge sai (S1). Sugestão: só a raiz, fora README e _*, com teste e guarda.
- A2 (recomendado) bin/forge-fechar:2655 · Os dois `die` da releitura do blob escolhido (linhas 2655 e 2656) não têm guarda declarada em tests/mutantes/ nem teste do ramo de falha. Pela leitura, o ramo é inalcançável. Sugestão: ler o texto uma vez no laço e guardá-lo, o que apaga as duas linhas.

## Sondas
- S1 · x.md riscos-aceitos (2026-12-18) e sub/z.md aprovado da mesma branch e pedido (2026-12-19) nas três pastas, forge-fechar p1 --ref melhoria/x --disparo · espera: rc=1, passo 3c, sem merge · obtido: rc=0, 1 merge

## Parecer
Reprovado pelo A1.

**O que a volta fechou.** Os achados da 1.ª rodada estão resolvidos, com teste e guarda declarada:
- A1 e A3: o parecer só vale com `branch:` igual a `$ref` e `pedido:` igual a `$pedido`.
- A2: entre os candidatos, vale o mais novo por (data, caminho). Conferi a ordenação: `LC_ALL=C sort` sobre `data<TAB>caminho` dá a mesma ordem que o `sorted(key=a[:2])` de `bin/forge-check`.

O resto do delta está correto:
- O arquivo vazio da branch não entra no `git grep`, cai em "não li" e para.
- `campo_fm` lê como o `ler_frontmatter`: o espaço depois dos dois-pontos é opcional, o valor é aparado, a chave repetida vira `#n` e a ausente, `#0`.
- `fm_do_texto` exige `---` exato. Se o forge-check aceitar uma linha que ele recusa, a falha é fechada.
- A linha que o SC2015 apontava agora usa `if ! { ...; }; then continue; fi`.
- As guardas novas da escolha têm mutantes declarados: branch, pedido, ordem, grep e espaço opcional.
- O teste de "aprovado " deixou de esperar parada. Isso está correto, porque o forge-check apara o valor.

**A1.** A escolha diverge do `forge-check pr` no conjunto de candidatos. `documentos()` lê só a raiz de `docs/<pasta>/`, por `ls-tree` da pasta, e pula `README.md` e `_*`. O `git grep ... -- "docs/$pasta/"` é recursivo. Com isso, o arquivo de `docs/qa/bugs/` ou `docs/security/ameacas/` entra na disputa, e a conferência de autoria do `forge-check pr` não o vê.

A S1 prova o gatilho: com o riscos-aceitos vigente na raiz, o merge automático sai. Esse é o desvio que o RB5 fecha (CA8), e é requisito com gatilho provado. Corrigir:
- filtrar `rel` para um só nível abaixo de `docs/$pasta/`, fora `README.md` e `_*`;
- escrever o teste da S1, com parada esperada;
- declarar a guarda nova nas specs.

Ferramentas (citadas, sem refazer): os jobs `mutação (specs do diff)` das duas specs passaram no head, e o shellcheck faz parte da bateria verde. À mão, só a sonda S1, com o harness `test_fechar_automatico.Automatico`, fora do clone, com ambiente limpo (`python3 -I`). A mesma sonda com o aprovado na raiz (`z.md`) mescla, como o forge-check pr, o que confirma que a causa é a subpasta.

- ci: 91fb3d84ee0e7373cc253e63680f98ad0b0f6adb verde
gh pr checks 1586 no head: todos concluídos e verdes, com mutação, instalação, catraca e suíte de 1 a 10; pendente só `bateria (espera parecer)`.
