---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-patch-ataques-v2
commit: fa9ed6b827c7965cb2c37732218b318a8d86cd7d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049 (lista v2 de ataques V1.1 a V1.3 da versão patch, E1.3246)

Revisão independente de `docs/security/ameacas/v049-versao-patch-v2.md` e do fragmento `changelog.d/v049-versao-patch-ataques-v2.md` (diff `5ab147a0f..424b7498a`, só documentação), revalidada no head `fa9ed6b82` (volta E1.3259). Código citado lido na base `5ab147a0f`; desenho atacado lido na pasta de controle (`docs/kanban/desenho-versao-patch-2012.md`).

## Gatilhos
Gatilhos: controles-do-forge, ci-e-release, dependencia-externa, segredos-e-configuracao (os quatro que a lista declara; o PR em si só muda documentação).

## Achados
- A1 (recomendado) docs/security/ameacas/v049-versao-patch-v2.md:35 · resolvido em fa9ed6b82: V1.2a pede as sondas de gravar, apagar e renomear os dois arquivos e de renomear `.forge/run` (e `.forge`) e recriá-la com JSON forjado, todas negadas, e o `denyWrite` da pasta inteira se a renomeação passar.
- A2 (recomendado) docs/security/ameacas/v049-versao-patch-v2.md:22 · não explorável: só Q3, que já cria a marca à mão (V1.1h), e a versão repetida falha fechada. A regex de V1.1b usa `\d`, que casa dígitos Unicode: `v0.5` seguido do zero arábico vira 0.50 (R4). Escrever `[0-9]` ou pedir modo ASCII.
- A3 (recomendado) docs/security/ameacas/v049-versao-patch-v2.md:60 · resolvido em fa9ed6b82: a condição 6 do D1 lê também o `.claude/settings.local.json`, bloqueia `sandbox.enabled: false` e o fallback sem sandbox e trata o ilegível como desligado (falha fechada); V1.2a ganhou o teste.

## Revalidação (volta E1.3259)
Delta lido: `424b7498a..fa9ed6b82`. O merge `f4247d3a5` só traz a develop (`forge-check parecer delta`: nenhum arquivo do domínio mudou). O commit `fa9ed6b82` muda só as linhas 35 (V1.2a) e 60 (D1, condição 6) da lista. A1 e A3 resolvidos; A2 segue aberto como não explorável. Sem desvio novo. Nota, não achado: a correção da linha 35 cita só o `denyWrite` de `.forge/run/`; se a renomeação de `.forge` passar, a sonda exigida (todas negadas) reprova o teste e obriga a cobrir também a pasta-mãe.

## Sondas

## Detalhe dos achados
Conferência das citações da lista (todas no código da base): `bin/forge-changelog:41-61` (a linha com espaço na frente vira continuação do item, V1.1a), `bin/forge_versoes.py:31` (`versao_de` aceita zero à esquerda), `hooks/doutor.py:30-31` (`FORGE_HOJE`) e `:115-126` (herança do cache), `.github/workflows/release.yml:65-73`, `hooks/conformidade.json:39`, `templates/projeto/.claude/settings.json:38-43`, `hooks/_comum.py:2520`, `:2579`, `:2699` e `:2755-2757`, `bin/forge-check:13532-13550` e `hooks/parecer.py:891` batem. Os nomes de seção do desenho (§1 "Por que não forja", §2 "Fonte humana", §5, §6 com o oráculo `FORGE_HOJE`) batem. As decisões D1 a D5 seguem das sondas e da decisão do dono de 18/12 07:14.

Reproduções minhas (scratch da sessão, dados sintéticos, nada fora dele):
- R1 (S4 da lista): hook `conformidade` da branch, papel de dev, projeto sintético: `echo x > .forge/run/abertura` dá rc 2; as duas formas com caminho montado no interpretador dão rc 0. Confirma S4 e o que o próprio cabeçalho de `hooks/conformidade.py:6` admite (o Bash é lido como texto; o sandbox é a garantia).
- R2 (V1.1b, V1.1c, V1.3c): repositório local sintético. O padrão `refs/tags/sem-guarda/v*` do `ls-remote` lista `refs/tags/x/refs/tags/sem-guarda/v0.50.2` (casa pela cauda, e o `*` atravessa `/`). Com `--refs`, a tag anotada mostra o sha do objeto tag, diferente do commit da marca leve. O leitor de datas aceita `20261220` e `2026-W51-7`. As três premissas da lista se confirmam.
- R3 (A1): o mesmo hook dá rc 0 para renomear `.forge/run` com o caminho montado no interpretador. Não consegui provar se o runtime do sandbox segura a renomeação da pasta-mãe de um arquivo negado: o namespace aninhado foi recusado no ambiente da revisão ("Operation not permitted"). Por isso A1 é recomendado, não bloqueante.
- R4 (A2): no interpretador, a regex `(0|[1-9]\d*)` com fullmatch casa "5" seguido do zero arábico-índico, e a conversão para inteiro dá 50.

A1 · caminho de ataque: Q1 (o agente da sessão), dentro do sandbox, renomeia `.forge/run` e cria outra pasta com `abertura` e `versao-nova` forjados. Se o deny é por arquivo e a pasta-mãe é gravável, a barreira do D1(i) não segura, e a condição 6 passa porque o settings segue certo. Ganho: tolerância `em_curso` sem prova real e, já hoje, a guarda VD-3 em S2. Severidade: alta se confirmado. Correção mínima: incluir em V1.2a (e no teste do PR do D1) as sondas de apagar, renomear o arquivo e renomear a pasta-mãe. Se a renomeação passar, o deny cobre a pasta `.forge/run/` inteira (o doutor grava fora do sandbox) ou o leitor confere o inode da pasta. Esforço P. Dono: security-engineer autor da lista.
A2 · severidade baixa; correção de um trecho na linha 22; esforço P; dono: autor da lista.
A3 · caminho: um PR mesclado (Q2) que versiona `.claude/settings.local.json` com o sandbox desligado; o agente (Q1) não grava os arquivos de settings. Severidade baixa. Correção: uma frase em V1.2a e no D1(ii). Esforço P. Dono: autor da lista.

Nota ao tech-lead (não é de segurança): a lista cita a decisão como `docs/pedidos/v049.md:472`; no pedido de hoje ela está na linha 503 (o pedido cresce). A data e a hora (18/12 07:14) bastam como referência.

## Riscos aceitos e ferramentas
Nenhum risco aceito por este parecer. V1.1h e D5 já vão ao dono pela própria lista. Ferramentas: `gitleaks`, `actionlint` e `zizmor` ausentes do PATH (lacuna; o PR não toca workflow nem segredo). Namespace aninhado indisponível para a sonda R3. Suíte: só no CI do PR 1643.
