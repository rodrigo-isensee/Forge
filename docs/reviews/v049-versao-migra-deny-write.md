---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-migra-deny-write
commit: 497a38908b3f9278c38c54509acdc62c36aef0b2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (E1.3334, revalidado na E1.3350, PR 1657, E1.3314)

- ci: 497a38908b3f9278c38c54509acdc62c36aef0b2 verde

Runs 51059266823 (suíte 10/10, instalação, mutação das 4 specs, teto de pulados) e 51059266654 (catraca), os dois com `headSha` igual ao commit acima e conclusão `success`. Pendente só a `bateria`, que espera os pareceres.

## Achados
- A1 (recomendado) migrations/0.50.5/migrar:89 · settings fora do formato sai 0 com aviso, mas o forge-upgrade descarta a saída de quem sai 0 e grava a versão: a pessoa não sabe que ficou sem as entradas e a migração não roda mais. Correção em bin/forge-upgrade: imprimir as linhas "aviso:"
- A2 (recomendado) templates/projeto/.claude/settings.json:38 · o modelo ainda não traz as duas entradas: projeto criado já na 0.50.5 nasce sem elas e a migração não o alcança. Aplicar docs/engineering/v049-trecho-deny-write.patch (passo do dono) antes da release 0.50.5

## Revalidação da volta 1 (E1.3350)
Delta lido: `fc9fe278..497a3890`, no domínio só `migrations/0.50.5/LEIA.md`, três frases novas (commit 497a3890). Nenhum código mudou; o resto deste parecer é o da 1.ª rodada e segue valendo.

| Frase nova | Confere | Contra o código |
|---|---|---|
| `LEIA.md:7`, sandbox só no `settings.local.json` | sim | `migrar:81-82` só abre o `settings.json`. Sonda com o `forge-upgrade`: saída 0, versão 0.50.5 gravada, os dois settings iguais aos de antes |
| `LEIA.md:8`, sem `allowUnsandboxedCommands` igual a `false` | sim | a migração não lê a chave; `bin/forge-upgrade:90` e o modelo (`templates/projeto/.claude/settings.json:29`) a impõem em `false`. Ausente conta como sem, como a segurança pediu |
| `LEIA.md:12`, antes de repetir uma atualização que parou | sim | a branch é `forge/upgrade-<alvo>` (`bin/forge-upgrade:175`) e, se existe, recusa com saída 2 (`:176-177`, `:50-68`). Sonda: parou no link (saída 1), repetir recusou (saída 2), e seguir a frase depois de trocar o link terminou com saída 0 e as duas entradas |

**A2 da segurança: fechado.** Ela pediu três frases, e as três estão no LEIA e são verdadeiras. A linha 3 do LEIA, que o `forge-upgrade` imprime como resumo, não mudou. A1 e A2 deste parecer seguem abertos como recomendados, fora dos arquivos do PR.

## Escopo conferido
Diff inteiro de `fcc789a2..fc9fe278`, contra o desenho `desenho-versao-patch-2112.md`, item 3 "Projetos que já existem" (está na §1 do desenho, como o PR cita; o brief diz §2).
- Só age com `sandbox.enabled` igual ao booleano `true` (`migrar:56`) e só acrescenta ao fim da lista o que falta (`migrar:59-60`), a mesma regra de `unir` do `bin/forge-init`.
- O risco do desenho (escrita negada no próprio settings) vira saída 1 com o passo da pessoa (`migrar:93-96`), está no `LEIA.md:11`, no fragmento e no PR, sem contorno.
- Não cria os dois arquivos de controle; `preparar_controle` (`hooks/doutor.py:405`) os cria no início da sessão, conferido.
- A pasta 0.50.5 é a próxima versão: `plugin.json` da develop e a última tag são 0.50.4. O fragmento diz "requer migração" (ADR 0005, item 5).
- Tamanho (H1): 99 linhas de código, um comportamento. Testes no primeiro commit, antes do código.

## Ataques (a) a (f) da Etapa 3
| Ataque | Resultado | Onde |
|---|---|---|
| (a) atalho simbólico | fechado: pasta e arquivo abertos sem seguir link, e temporário e troca presos à mesma pasta aberta | `migrar:27`, `:69`, `:74`, `:80`, `:82`; `tests/test_migracao_0_50_5.py`, os dois testes `test_a_*` |
| (b) `allowUnsandboxedCommands: true` | acrescenta do mesmo jeito, como o desenho pede; quem exige as três coisas é o PR-1e1 | caso `allow-unsandboxed-true.json` |
| (c) apagar ou reordenar | fechado: o teste compara o texto inteiro, e chave repetida é recusada em vez de perdida | `migrar:36`, `:60`; casos `deny-write-do-projeto-na-ordem` e `repetida-do-projeto-fica` |
| (d) escrita pela metade | fechado: temporário e `os.replace`; na falha, o temporário sai e o arquivo fica como estava | `migrar:66-77`; os dois testes `test_d_*` |
| (e) `enabled` que só parece verdadeiro | fechado: `1`, `"true"`, `"sim"`, nulo e ausente não agem | `migrar:56`; casos `enabled-*` |
| (f) caminho parecido | fechado: igualdade exata | `migrar:59`; caso `caminho-parecido-nao-conta` |

## A linha nova do mapa de `bin/forge-testes`
Correta e necessária. Numa cópia do head sem a linha 299, `tests.test_testes_tocados` fica vermelho (1 falha em 247): `test_todo_arquivo_lido_por_um_modulo_roda_esse_modulo` diz que `migrations/0.50.5/migrar` não leva ao `test_migracao_0_50_5`. Ela vem antes da regra larga de `migrations`, mantém o conjunto `PUBLICADO` e só soma o teste novo; `--listar` do `migrar` e do `LEIA.md` mostra o `test_migracao_0_50_5`, e o de `migrations/0.7.0/migrar` segue sem ele. Não tira teste de caminho nenhum.

## O que rodei
Na revalidação, no head 497a3890: `tests.test_migracao_0_50_5`, 13 testes, OK, e as duas sondas da tabela acima em projetos descartáveis. Na 1.ª rodada, no fc9fe278:
- `tests.test_migracao_0_50_5`: 13 testes, OK. `tests.test_sandbox_controle`: 16 testes, OK, 2 pulados (o sandbox não monta dentro do meu).
- `forge-mutante --cobertura` na base: nenhuma guarda sem mutante; `--conferir`: o trecho de cada spec está no lugar. A morte dos mutantes é a do CI do head.
- `bin/forge-upgrade --ate 0.50.5` num projeto descartável na 0.50.4: saída 0, um commit só com o settings, `.forge/versao` em 0.50.5, entradas do projeto na ordem; a segunda passada da migração diz "sem mudança".
- Não medido: a recusa de escrita no settings por um sandbox real. A minha sonda com montagem só de leitura não abriu dentro do meu sandbox; a prova é o teste que simula a falha do `os.replace` e do `fchmod`.

## Detalhe dos achados
- **A1.** O código da migração cumpre a etapa, que pede aviso e saída 0; o furo está no chamador, que só imprime a saída quando o código é diferente de 0. O ADR 0005, item 3, quer que a pessoa saiba do que não se conseguiu mesclar. Visto por leitura aqui e reproduzido pela segurança (A1 do parecer dela). Fora dos arquivos deste PR: cartão.
- **A2.** Declarado no PR. Não bloqueia este merge, porque a migração vale para os projetos que já existem; é condição da release, não do item.
- Sem achado, só registro: regravar o JSON normaliza número (`1.50` vira `1.5`), sem mudar o valor.

## Sondas

## Parecer
Aprovado no head 497a3890. A migração faz o que o desenho pede, só aperta, falha sem estragar o settings e tem teste de comportamento para os seis ataques; as três frases novas do LEIA são verdadeiras e fecham o A2 da segurança. Dois recomendados, os dois fora dos arquivos deste PR.
