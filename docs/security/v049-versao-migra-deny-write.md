---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-migra-deny-write
commit: 497a38908b3f9278c38c54509acdc62c36aef0b2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1657, migração 0.50.5 do denyWrite, revalidação E1.3351)

O A2 fechou: as três frases novas do LEIA estão certas contra o código. Nenhum achado novo. O delta só tem documentação; o resto do parecer anterior (E1.3335, no commit fc9fe278799770690ba50b62411d177604b2e68a) segue valendo.

- ci: 497a38908b3f9278c38c54509acdc62c36aef0b2 verde

No CI do head, só a `bateria` está pendente, à espera dos pareceres; suíte (10 partes), instalação, catraca e mutação das 4 specs do diff passaram.

Afrouxamento real: não.

## Gatilhos
Gatilhos: segredos e configuração (`.claude/settings.json` do projeto), controles do Forge (sandbox e prova da VD-3)

## Achados
- A1 (recomendado) migrations/0.50.5/migrar:89 · não explorável: settings fora do formato sai 0 com aviso, mas o forge-upgrade só mostra a saída de migração que falha: anuncia "Acrescenta", grava a versão 0.50.5 e a migração não roda mais. Correção: o forge-upgrade imprimir as linhas "aviso:" (cartão)

## Sondas

## Detalhe dos achados
Delta lido: `forge-check parecer delta`, só `migrations/0.50.5/LEIA.md`, três linhas acrescentadas. Cada frase foi conferida por leitura e executada em projeto descartável:

| Frase | Estado | Evidência |
|---|---|---|
| Sandbox só no `settings.local.json` (`LEIA.md:7`) | certa | `migrar` só abre o `settings.json` (`:80-82`); na sonda, "sem mudança" e os dois arquivos intactos |
| Sem `allowUnsandboxedCommands` igual a `false`, a barreira tem saída (`LEIA.md:8`) | certa | `migrar` não lê nem altera a chave; na sonda, com ela ausente, as duas entradas entram e a chave segue ausente. O efeito da chave é o do ADR 0009 (`:19`) |
| Voltar à branch e apagar a `forge/upgrade-0.50.5` antes de repetir (`LEIA.md:12`) | certa | `bin/forge-upgrade`, `branch_ja_existe`; na sonda, a parada por link deixa a pessoa na branch do upgrade, e repetir sai com 2, tanto nela quanto na `develop` |

**A2: fechado** no commit 497a38908b3f9278c38c54509acdc62c36aef0b2.

**A1: aberto, baixa, não bloqueia.** O delta não o toca. A correção é em `bin/forge-upgrade`, fora dos arquivos deste PR. Esforço P, dono `tech-lead`.

**Condição da release 0.50.5: segue aberta.** O modelo de projeto no head ainda não traz as duas entradas; o dono precisa aplicar `docs/engineering/v049-trecho-deny-write.patch` antes de a versão sair. Motivo no parecer anterior.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Testes não repetidos: o delta não toca código, e a suíte do head está verde no CI. O scanner de segredos não foi usado; o delta, lido, não traz segredo, dependência nem workflow.
