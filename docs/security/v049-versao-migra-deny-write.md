---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-migra-deny-write
commit: fc9fe278799770690ba50b62411d177604b2e68a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1657, migração 0.50.5 do denyWrite, E1.3335)

A migração aperta: leva as duas entradas da guarda de versão ao projeto que já tem sandbox, e só acrescenta. Os ataques (a) a (f) estão fechados, cada um com teste. Dois recomendados, nenhum bloqueante.

- ci: fc9fe278799770690ba50b62411d177604b2e68a verde

No CI do head, só a `bateria` está pendente, à espera dos pareceres; suíte (10 partes), instalação, catraca e mutação das 4 specs do diff passaram.

Afrouxamento real: não.

## Gatilhos
Gatilhos: segredos e configuração (`.claude/settings.json` do projeto), controles do Forge (sandbox e prova da VD-3)

## Achados
- A1 (recomendado) migrations/0.50.5/migrar:89 · não explorável: settings fora do formato sai 0 com aviso, mas o forge-upgrade só mostra a saída de migração que falha: anuncia "Acrescenta", grava a versão 0.50.5 e a migração não roda mais. Correção: o forge-upgrade imprimir as linhas "aviso:" (cartão)
- A2 (recomendado) migrations/0.50.5/LEIA.md:6 · o LEIA não diz que o sandbox ligado só no settings.local.json fica sem as entradas, nem que sem allowUnsandboxedCommands false a barreira tem saída, nem que repetir pede apagar antes a branch forge/upgrade-0.50.5. Correção: três frases

## Sondas

## Detalhe dos achados
Ataques da etapa 3, por leitura, pelos testes e por sonda minha em pasta temporária:

| Ataque | Estado | Evidência |
|---|---|---|
| (a) atalho simbólico | fechado | `migrar:27`, `:80`, `:82`: a pasta e o arquivo abrem sem seguir link, e a gravação usa a mesma pasta aberta (`:69`, `:74`), então trocar `.claude` no meio não leva a escrita para fora. Testes em `tests/test_migracao_0_50_5.py:114` e `:128` |
| (b) settings com `allowUnsandboxedCommands: true` | fechado no que cabe à migração | acrescenta do mesmo jeito; caso `allow-unsandboxed-true.json` |
| (c) apagar ou reordenar entrada | fechado | `migrar:59-60`; chave repetida é recusada (`:36`); os casos comparam o texto inteiro |
| (d) escrita pela metade | fechado | `migrar:66-77`; testes `:178` e `:189` |
| (e) `enabled` que só parece verdadeiro | fechado | `migrar:56`; casos `enabled-*.json` |
| (f) caminho parecido | fechado | igualdade exata em `migrar:59`; caso `caminho-parecido-nao-conta.json` |

**Avisar quando `allowUnsandboxedCommands` não é `false`? Não na migração.** O aviso sairia com código 0 e o `forge-upgrade` não o mostraria (A1). A tolerância futura (PR-1e1, condição 6 do desenho) já exige `false` e, sem ele, mantém a regra de hoje. O lugar do aviso à pessoa é o LEIA (A2). A chave ausente deve contar como "não é `false`".

**A1, baixa.** Reproduzido com o `forge-upgrade` num projeto descartável com chave repetida no settings: saída 0, `.forge/versao` em 0.50.5, nenhuma entrada no `denyWrite`. Não é explorável: quem escreve no settings para provocar isso já poderia tirar as entradas, e o projeto fica como está hoje. A correção é em `bin/forge-upgrade`, fora dos arquivos deste PR. Esforço P, dono `tech-lead`.

**A2, baixa.** Esforço P, dono `tech-lead`. Reproduzido: com o sandbox só no `settings.local.json`, a migração diz "sem mudança" e nada é acrescentado; depois de uma recusa, repetir na branch criada sai com "a branch já existe".

**Resíduo do `settings.local.json`: aceitável neste PR.** O arquivo fica fora do git e é de cada máquina, então o commit da migração não o levaria aos outros. Nesses projetos o agente segue podendo forjar a prova da VD-3, como hoje; o PR não piora e o PR-1e1 só lê o `settings.json`, logo não dá tolerância. Falta dizê-lo à pessoa (A2).

**Resíduo do modelo sem as duas entradas: não bloqueia este PR, mas é condição da release 0.50.5.** O modelo no head não as traz (`templates/projeto/.claude/settings.json:38-43`). O projeto criado já na 0.50.5 não roda esta migração, e o modelo só é mesclado em projeto novo: se a versão sair antes de o dono aplicar `docs/engineering/v049-trecho-deny-write.patch`, esses projetos ficam sem a proteção mesmo depois do patch, e só outra migração os alcança. O mesmo vale para quem ligar o sandbox pelo `forge-upgrade` nesse intervalo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. `tests.test_migracao_0_50_5` e `tests.test_sandbox_controle` nesta cópia: 29 testes, OK, 2 pulados porque o sandbox não monta dentro do meu. Não medido: a recusa de escrita no settings numa sessão real; o teste simula o erro, e o caminho falha fechado, com saída 1 e o arquivo intacto. O scanner de segredos não está no PATH (lacuna); o diff, lido, não traz segredo, dependência nem workflow.
