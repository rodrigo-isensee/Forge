# Desenho O3: o corte em até ~300 linhas com testes na hora do brief

Etapa E14.243 do pedido v048 (`forge:tech-lead`), cartão `O3-CORTE-300-NO-BRIEF`, ordem do dono de 28/11 21:44, item 3:
"a ferramenta corta o trabalho em até ~300 linhas com testes na hora do brief; em trava de segurança, o security-engineer
lista antes os ataques". Só desenho: sem código e sem PR. Lido contra a `develop` em `a25d07ab` (Base-sha do brief
`03eeb589`, ancestral dele); os números de linha valem para esse commit e se reconferem na abertura de cada PR.

## 1. Problema e por que o existente não basta

| Fato | Evidência |
|---|---|
| PR grande custa voltas | ordem do dono 28/11 21:44: PR acima de 600 linhas, 2,7 reprovações e 6 h; até 300, 0,5 e 1,8 h |
| O F5 mede só código (150) e só depois do trabalho | `bin/forge_tamanho.py:98` (`recusa_de_abertura`) e `bin/forge-check:1536` (`tamanho_na_abertura`): a conta roda na abertura do PR (F5.2, hook) ou no CI (F5.3, catraca); o brief já foi cumprido |
| O brief não diz o tamanho | `bin/forge-check:10376-10379` (`montar_brief`): no tipo `codigo`, o Entregar traz só `- arquivos:`; nada de tamanho; o "antes de começar" do H1 (`skills/engineering-practices/tamanho-por-item.md`) é só texto |
| Os testes não contam em lugar nenhum | `linhas_de_codigo` soma só `e_codigo` (`bin/forge-check:1327`); os 600 do dono são com testes |
| A segurança chega no head, não antes | `R-SEGURANCA`: o parecer é sobre o commit final; os casos de abuso (`skills/cyber-security/SKILL.md`, item 5, `docs/security/ameacas/<demanda>.md`, `## Casos de abuso`) não são cobrados por nenhuma ferramenta antes do código |

Reaproveitado, sem cópia: `corte_sugerido(unidades, teto)` (já recebe o teto), `tem_motivo` (a exceção do H1, mesma forma
`teto: excedido, <n> linhas, <motivo>`), `e_codigo`/`e_teste`, `contagens_do_intervalo`, `gatilhos_do_diff` (aceita lista
de nomes), `ler_registro` (lista branca de pasta, link para fora é ausente), a linha `PREENCHER` do `brief gerar` (que o
`brief selar` já reprova) e o `brief selar` como portão do brief. Nada de subcomando, hook ou campo de frontmatter novo.

## 2. As três decisões

- **Na hora do brief não há diff: o corte vem do desenho e a ferramenta o cobra.** O brief de código traz
  `- tamanho: <n> linhas com testes, <c> de código` (estimativa do desenho). O `brief selar` reprova sem a linha, com
  `n > 300` ou `c > 150`; a mensagem dá o número de partes (`⌈n/300⌉`) e manda cortar o item em briefs de um comportamento.
- **A medida real fecha a estimativa.** A `entrega conferir` (antes dos portões, onde a reprovação ainda é barata) mede o
  intervalo do brief com testes e reprova acima de 300 com o `corte_sugerido(..., teto=300)` por arquivo e função. A
  estimativa que mente é pega antes do review, não no merge.
- **Trava de segurança:** brief de código cujo `- arquivos:` toca um gatilho de segurança (`gatilhos_do_diff` sobre a lista
  declarada) ou um protegido da catraca exige `- ameacas: docs/security/ameacas/<x>.md` com `## <n>. Casos de abuso` e ao
  menos uma linha `| C<n> |`, escrito antes pelo `security-engineer` (o formato que o `g2-parecer-status.md` já usa).

**Linhas com testes:** adições mais remoções dos arquivos com `e_codigo` ou `e_teste` verdadeiro; fora `docs/`, `.md`,
pareceres, `changelog.d/`, `tests/mutantes/`, corpus e fixtures (o que `e_teste` já exclui). Teto `TETO_COM_TESTES = 300`
em `bin/forge_tamanho.py`, junto do `TETO_DE_LINHAS_DE_CODIGO`. **Exceção:** a mesma do H1, `teto: excedido, <n> linhas,
<motivo>` no Entregar do brief (cortar mais deixa a suíte vermelha); vale para os dois tetos, com `<n>` cobrindo o total.

## 3. Os PRs (um comportamento cada, até 150 linhas de código)

### O3.1 `brief selar` cobra o tamanho declarado do brief de código
- **Branch:** `melhoria/v048-o3-tamanho-no-brief`. **Classe:** C (`bin/`). Portões: review, QA, segurança.
- **Comportamento único:** brief `Tipo: codigo` (fora de volta) com código em `- arquivos:` é reprovado no selo sem
  `- tamanho: <n> linhas com testes, <c> de código`, ou com `n > 300` ou `c > 150` sem a exceção; o `brief gerar` passa a
  imprimir essa linha com `PREENCHER`.
- **Arquivos:** `bin/forge_tamanho.py` (`TETO_COM_TESTES`, `LINHA_DE_TAMANHO`, `recusa_do_tamanho_declarado(entregar)`
  pura, ~30), `bin/forge-check` (uma linha em `montar_brief` :10378 e a chamada em `avaliar_brief` :9596, ~15),
  `tests/test_brief_tamanho.py` (novo), `tests/mutantes/v048-o3-tamanho-no-brief.json`,
  `skills/engineering-practices/tamanho-por-item.md` (uma frase em "Antes de começar"),
  `changelog.d/v048-o3-tamanho-no-brief.md`.
- **Tamanho:** ~45 linhas de código; ~120 de teste.
- **Teste vermelho na base:** `brief selar` (subprocesso, ambiente limpo, `python3 -I`, pedido e brief em pasta temporária)
  de brief de código com `- arquivos: bin/x` e sem `- tamanho:` sai `resultado: selado` rc 0 na base; o teste espera rc 1
  e a linha `tamanho:`. Mais: 300/150 passa e 301/150 e 300/151 reprovam (fronteira); exceção com `<n>` menor que o total
  reprova; brief só de `docs/` não cobra; brief de volta não cobra; o `brief gerar` de código traz a linha.
- **Guardas e mutantes (6):** linha ausente reprova → `return None`; `n > TETO_COM_TESTES` → `>=`; `c >
  TETO_DE_LINHAS_DE_CODIGO` → `>=`; `tem_motivo(entregar, n)` → `False`; `tipo == "codigo" and not volta` → `or`;
  "sem código em `arquivos:` não cobra" → condição removida.
- **Travado ou do dono:** `bin/forge-check` é protegido da catraca (`tests/catraca.py:49`): o PR pede o rótulo pela
  `R-LIMITES` em vigor. `tamanho-por-item.md` tem texto protegido em `tests/config.json` (:647, :793): só acréscimo.
- **Em PR aberto ou branch viva:** `bin/forge-check` (na lista do brief; `origin/melhoria/v048-git-neutro` de 29/11 o
  toca); `bin/forge_tamanho.py`, `tests/test_forge_tamanho.py` e `tamanho-por-item.md` nas branches
  `v0481-f5-tamanho-2` e `-3` (F5.2 e F5.3, sem PR). O3.1 não toca `tests/test_forge_tamanho.py` (teste em arquivo novo).

### O3.2 `entrega conferir` mede o real com testes e devolve com o corte
- **Branch:** `melhoria/v048-o3-tamanho-na-entrega`. **Classe:** C. Portões: review, QA, segurança. **Depende do O3.1**
  (`TETO_COM_TESTES` e a exceção no Entregar).
- **Comportamento único:** a `entrega conferir` (`cmd_entrega_conferir`, `bin/forge-check:11112`, ao lado do aviso de
  código sem teste :11179, que já lê o intervalo `inicio..head`) reprova o intervalo com mais de 300 linhas com testes sem
  a exceção no Entregar do brief selado, com o `texto_do_corte(corte_sugerido(unidades, TETO_COM_TESTES))`; git que não lê
  o diff reprova (falha fechada).
- **Arquivos:** `bin/forge_tamanho.py` (`linhas_com_testes(contagens, e_codigo, e_teste)` e `recusa_da_entrega(total,
  corte, entregar)` puras, ~20), `bin/forge-check` (~20: a chamada e as unidades por arquivo, reaproveitando a forma de
  `corte_do_intervalo` com o teto como parâmetro), `tests/test_entrega_tamanho.py` (novo, repositório temporário com remoto
  local, sem rede), `tests/mutantes/v048-o3-tamanho-na-entrega.json`, `changelog.d/v048-o3-tamanho-na-entrega.md`.
- **Tamanho:** ~40 linhas de código; ~110 de teste.
- **Teste vermelho na base:** branch com 200 linhas em `bin/a.py` e 101 em `tests/test_a.py` contra o Base-sha: a base
  confere a entrega sem reprovar; o teste espera a reprovação com `corte sugerido:`. Mais: 300 passa; só `docs/` com 900
  passa; `tests/mutantes/` não conta; exceção válida passa; numstat que falha reprova.
- **Guardas e mutantes (4):** `total <= TETO_COM_TESTES` → `<`; `tem_motivo(entregar, total)` → `True`; numstat `None`
  reprova → `return []`; brief selado ausente vale como sem exceção → como com exceção.
- **Travado ou do dono:** `bin/forge-check` protegido (rótulo, como no O3.1).
- **Em PR aberto ou branch viva:** os mesmos do O3.1.

### O3.3 `brief selar` cobra os ataques antes do código da trava de segurança
- **Branch:** `melhoria/v048-o3-ameacas-no-brief`. **Classe:** C. Portões: review, QA, segurança. Independe do O3.1 e O3.2
  no código; mesmo arquivo, então mesmo agente, depois deles.
- **Comportamento único:** brief `Tipo: codigo` cujo `- arquivos:` toca um gatilho de segurança ou um protegido da catraca
  é reprovado no selo sem `- ameacas: docs/security/ameacas/<x>.md` que exista (repositório ou `~/.forge-contrib`, por
  `ler_registro` com a pasta na lista branca) e tenha `## <n>. Casos de abuso` com ao menos uma linha `| C<n> |`.
- **Arquivos:** `bin/forge-check` (`casos_de_abuso(texto)` puro perto de `criterio_de_parada` :4357 e a cobrança em
  `avaliar_brief`, ~45), `tests/test_brief_ameacas.py` (novo), `tests/mutantes/v048-o3-ameacas-no-brief.json`,
  `skills/cyber-security/SKILL.md` (item 5: os casos de abuso vêm antes do brief de código da trava, o selo cobra),
  `changelog.d/v048-o3-ameacas-no-brief.md`.
- **Tamanho:** ~45 linhas de código; ~120 de teste.
- **Teste vermelho na base:** brief de código com `- arquivos: hooks/parecer.py` e sem `- ameacas:` sai selado na base; o
  teste espera rc 1 com `ameacas:`. Mais: com modelo válido passa; modelo sem a seção, com a seção vazia, link simbólico,
  `../` ou fora de `docs/security/ameacas/` reprova; `arquivos:` só de `docs/` não cobra; `tests/catraca.py` cobra.
- **Guardas e mutantes (6):** "sem trava não cobra" → invertida; linha `ameacas:` ausente reprova → `return []`; lista
  branca do caminho → removida; motivo do `ler_registro` (ausente, grande) → ignorado; "sem caso C<n>" reprova → `False`;
  `startswith(catraca.PROTEGIDOS)` → tirado do `or` (só gatilhos).
- **Travado ou do dono:** `bin/forge-check` protegido (rótulo); `skills/cyber-security/SKILL.md` é `.md` de controle (C).
- **Em PR aberto ou branch viva:** `bin/forge-check` (lista do brief). Fora da lista: `skills/cyber-security/`,
  `tests/test_brief_ameacas.py`.

Nenhum PR toca `tests/catraca.py`, `tests/config.json`, `hooks/`, `docs/regras/`, `skills/briefs-e-conferencia/`,
`CHANGELOG.md` nem `docs/indice-forge.md` (o derivado, se mudar, sai do `scripts/gerar-derivados.py` no próprio PR).

## 4. Segurança (o O3 é ele mesmo trava)

Casos de abuso para o `security-engineer` listar em `docs/security/ameacas/v048-o3-corte.md` **antes** do brief do O3.1
(o próprio O3 aplicado a si): `- tamanho:` forjado baixo (pego pelo O3.2); a exceção com `<n>` menor que o real
(`tem_motivo` com o total); `- ameacas:` apontando para link, `..` ou outra pasta; modelo com a seção vazia ou só cabeçalho;
`arquivos:` com glob que esconde o protegido (`hooks/*` precisa cobrar: a conferência casa o glob contra os prefixos,
ou o glob em pasta de trava cobra sempre); caractere de controle no nome impresso (`sem_controle`).

## 5. Medida e reversão (R-DECISAO)

- **Medida:** 7 dias depois do O3.2, os PRs para a `develop` por linhas com testes (mediana, quantos acima de 300 e de
  600) e reprovações por PR, comparados com os números do dono. Meta: nenhum acima de 600; mediana até 300.
- **Reversão:** uma recusa falsa confirmada pelo `tech-lead` (item que não se corta e não pôde usar a exceção) volta o
  O3.2 para aviso; o O3.1 e o O3.3 ficam. **Vence:** em 30 dias sem queda das reprovações por PR, o dono decide manter ou
  tirar. **O que sai:** nenhuma regra; o "antes de começar" do H1 deixa de ser só texto.

## 6. Ordem dos PRs

1. **Caso de abuso do O3** (`security-engineer`, `docs/security/ameacas/v048-o3-corte.md`), seção 4: já pode.
2. **O3.1**, depois que o PR aberto em `bin/forge-check` entrar e depois de F5.2 e F5.3 (mesmos `bin/forge_tamanho.py` e
   `tamanho-por-item.md`), ou com o mesmo agente do F5, em seguida a eles (decisão do dono 28/11 13:26: dois PRs abertos
   não tocam o mesmo arquivo).
3. **O3.2**, depois do O3.1 (usa o teto e a exceção), mesmo agente.
4. **O3.3**, depois do O3.2, mesmo agente (mesmo `bin/forge-check`). Se o dono quiser os ataques primeiro, O3.3 pode
   vir antes do O3.1: não depende dele no código; continua no mesmo agente pelo arquivo.
