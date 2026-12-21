---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: c36abd19e7a3e45fd38957f4a6094301bd0cc920
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049, PR 1646 (FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1c1)

Etapa E1.3250. Base `develop` 477548e93, head c36abd19e (3 commits). Lido: `bin/forge-changelog` inteiro no delta (`:33-36`, `:48-57`, `:207-236`, `:238-301`, `:320-345`, `:409-457`, `:474-483`), `tests/test_changelog_guarda.py`, as specs de `tests/mutantes/` do pedido, `bin/forge-testes:225`. Referência: V1.1a da lista `docs/security/ameacas/v049-versao-patch-v2.md` (branch `melhoria/v049-versao-patch-ataques-v2`, eaceb5f88) e o escopo da E1.3219.

## Gatilhos
Gatilhos: controle da fábrica (escritor único da marca de release sem guarda), analisador de entrada (fragmento e CHANGELOG.md), CI do PR (`conferir`).

## Achados
- A1 (bloqueante) bin/forge-changelog:420 · O conferir só procura Guarda: em [Não publicado] e nos fragmentos novos. Um PR comum que escreve a linha exata logo depois do cabeçalho de uma versão já fechada e ainda não promovida passa com rc 0, mesmo tocando bin/ (S1). A marca deixa de ter escritor único (V1.1a, Q4).
- A2 (bloqueante) bin/forge-changelog:320 · O release --anexar junta a uma entrada com Guarda: não o fragmento de um PR que tocou caminho de guarda, sem refazer a conferência do --sem-guarda. A marca fica e o sem-guarda-cabe da mesma versão dá rc 1 (S2).

## Sondas
- S1 · /tmp/claude-0/s/539871662874/scratchpad/seg-1646/s1.sh (PR muda bin/x, põe a linha exata sob o cabeçalho de 0.2.0 fechada e traz fragmento; conferir --base develop) · espera: rc 1, linha com 'Guarda:' recusada · obtido: rc=0, 'ok: 1 fragmento(s) novo(s)'
- S2 · /tmp/claude-0/s/539871662874/scratchpad/seg-1646/s2.sh (release 0.1.1 --sem-guarda só com docs/, depois commit em bin/x com fragmento e release --anexar 0.1.1) · espera: anexar rc 1 · obtido: anexar rc=0, entrada com a marca e o item de bin; sem-guarda-cabe v0.1.0 HEAD rc=1

## Detalhe dos achados
O que o PR cobre, conferido contra o V1.1a: a forma (a), linha indentada, e a (b), `- Guarda: não`, são recusadas pelo `ler_fragmento` (`bin/forge-changelog:48-57`) e pelo `conferir` sobre o fragmento novo (`:416-417`). As formas (c) a (e) caem na mesma regex, que é case-sensitive e aceita espaço antes dos dois pontos. A linha em `[Não publicado]` é recusada no `release` (`:269`) e no `conferir` (`:418-420`). Sem a flag, a linha não sai (`:285`). O `--sem-guarda` falha fechado sem tag anterior (`:221-227`) e mede o diff com `--no-renames` e `--end-of-options` (`:209`). Testes: `tests/test_changelog_guarda.py`, 17 casos, verdes localmente. Fora daqui, e não é defeito deste PR: o casamento exato na posição fixa é do `release.yml` (PR-1c2), e a tag local forjada é o V1.1h, que depende da regra de tag do dono.

**A1** (alta; esforço P; dono `forge:tech-lead`). Caminho de ataque: o autor de qualquer PR para a `develop` (Q4) age na janela entre a marca da release na `develop` e a promoção. O PR muda um caminho de guarda, traz um fragmento válido e edita o CHANGELOG.md, pondo `Guarda: não` como primeira linha da seção `## [X.Y.Z]` já fechada. O `conferir` retorna antes de olhar o diff do CHANGELOG.md, no atalho de fragmento novo (`:440-442`). Quando o PR-1c2 passar a ler a marca, essa release com guarda sai como "sem guarda". Correção mínima, só no `conferir`: em PR sem mudança de versão, recusar qualquer linha adicionada ao CHANGELOG.md (diff de `base` a `HEAD`) que case com `MARCA_DE_GUARDA`, em qualquer seção. Em PR de release, aceitar só `LINHA_SEM_GUARDA` exata, logo depois do cabeçalho novo `## [<versão do PR>]`. Teste: o caso de S1 dá rc 1, e a marca legítima do PR de release passa.

**A2** (alta; esforço P; dono `forge:tech-lead`). Caminho de ataque: a release X é fechada com `--sem-guarda` sobre um diff só em docs. Depois, um PR (Q4) muda `hooks/` ou `bin/`, e o fragmento dele entra em X por `release --anexar X`, o fluxo de reabrir a versão. A entrada continua marcada "sem guarda" e passa a conter mudança de guarda, o que o `--sem-guarda` existe para impedir. Correção mínima em `anexar` (`:320-345`): se a entrada tiver `LINHA_SEM_GUARDA`, rodar `conferir_sem_guarda` para a versão antes de gravar. Falhou, recusa ("nada foi gravado"). Teste: o caso de S2 dá rc 1, com CHANGELOG.md e fragmentos intactos.

A trava final recomendada na D2 do modelo de ameaças (CI da promoção para a `main` com `sem-guarda-cabe`) pegaria A1 e A2. Ela ainda não existe na `develop` (nenhum leitor de `Guarda` em `.github/` nem em `bin/`), então este PR é hoje a única barreira da marca.

CI do head c36abd19e: os últimos runs de todos os checks estão concluídos e verdes, inclusive instalação, baterias, mutação e catraca. O parecer reprova pelos achados, não pelo CI.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: sondas em repositório descartável no scratchpad, sem rede; gitleaks e zizmor fora do PATH (lacuna); o diff não toca workflow nem traz credencial.
