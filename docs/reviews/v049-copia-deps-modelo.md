---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-deps-modelo
commit: 992cbf0612a1b67656537a8b37bfd922a6d56ca2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2421, PR 1535, revalidação do C6a do COPIA-LEVE-DISCO)

Revalidação (H3, `R-REVIEW`): só o delta lido em `forge-check parecer delta docs/reviews/v049-copia-deps-modelo.md`, intervalo `331c11b0..992cbf06`, domínio código e testes: `bin/forge-copia`, `bin/forge-init`, o fragmento de `changelog.d/`, as specs `tests/mutantes/v049-copia-deps-modelo.json`, `-4.json`, `-6.json` e `-7.json`, `tests/test_forge.py` e `tests/test_forge_copia_deps.py`. Fora do domínio nada foi relido.

## Achados
- A1 (recomendado) bin/forge-copia:334 · Teto H1 excedido (177) sem o motivo do H1: nenhum trecho da volta deixa a suíte vermelha se sai. O hash em blocos (A4) e o importador do lockfile (A1) eram recomendados sem gatilho e cabiam em cartão; o motivo da linha `teto:` do PR deve dizer isso.

## Sondas

## Parecer
**Aprovado.** Os quatro recomendados do review anterior estão resolvidos no head, cada um com teste do comportamento e mutante declarado por operando:
- **A1 (link pela pasta do importador):** `locais` (`bin/forge-copia:347`) abre o bloco só na chave de topo `importers:`, troca a pasta só na linha de importador (dois espaços, com ou sem aspas) e junta só o `link:` a ela; o `file:` e o que fica fora do bloco seguem relativos ao lockfile. Sondas minhas, chamando `locais()` do script em ambiente limpo: lockfile no formato com linhas em branco entre importadores, `link:lib` sob `apps/web` dá `apps/web/lib`; importador entre aspas com `link:../b` sob `packages/a` dá `packages/b`; `link:` absoluto dá `None` (recusa a chave). Linha de comentário na coluna 0 dentro do bloco fecha o bloco e volta ao comportamento antigo; o gerador do lockfile não escreve comentário, e o resultado continua preso à âncora: não é achado.
- **A2 (ignorados do forge-init):** `.forge/deps/` e `.forge/wt/` entram no `ignorados` (`bin/forge-init:232`), que serve aos dois ramos (`.gitignore` e `info/exclude`); o teste novo confere com `git check-ignore` os dois caminhos.
- **A3 (config recusa `.` e `..`):** `modelo_valido` aplica em `config` a mesma recusa de `pasta`; caso novo no teste do `instalar.json` inválido e a spec do operando realinhada.
- **A4 (sha256 em blocos):** `resumo` (`bin/forge-copia:334`) lê em blocos de 1 MiB com `O_NOFOLLOW`; o teste com arquivo maior que um bloco, alterado só no fim com tamanho e mtime preservados, prova que o último bloco entra no hash. Diferente do `conteudo`, ausência sobe `FileNotFoundError`; no manifesto o arquivo acabou de passar pelo `lstat`, e a corrida cai no `OSError` que já leva à instalação própria.

Também no delta, dos outros pareceres: o caso do modo (chmod) no teste de modelo alterado (bloqueante A1 do QA) e o `sem_sobra` (`bin/forge-copia:436`, A2 do QA). O `sem_sobra` só apaga o `.novo` que o `git ls-files` da cópia não conhece, por `rmtree` (que recusa link com `OSError`), e devolve a recusa se algo ficou; `git` com erro não casa `(0, "")` e falha fechado. Duas instalações simultâneas na mesma cópia: a segunda apaga o `.novo` da primeira, a primeira vê o inode trocado e as duas instalam a própria; falha fechada, sem escrita fora da cópia.

**Teto H1 (pedido do brief):** a contagem bate: `bin/forge-copia` 170+1, `bin/forge-init` 1+1, `bin/forge-testes` 2+2, 177 linhas; a `catraca` aceitou a linha `teto:` do PR. A exceção não se justifica pelo critério do H1: o único bloqueante da rodada (A1 do QA) era só teste, e cada trecho de código da volta tem teste próprio e fica verde sem os outros. Trechos que deveriam ter saído para cartão: o `resumo` (A4, ganho de memória que só pesa com os modelos do C7) e o bloco dos importadores em `locais` (A1, sem caminho de ataque segundo a segurança; a falha comum já era fechada). Os ignorados do forge-init e o `sem_sobra` estão no desenho do C6a (ignore em "Onde fica o modelo"; a sobra do `.novo` é apagada), e pertenciam ao corte desde o começo: o C6a já nasceu acima de 150, contado curto. Não bloqueio: os dois trechos somam uns 17 linhas, tirá-los deixa 160, ainda acima do teto, e desfazer código já aprovado pelos três portões custaria outra rodada dos três mais dois itens novos (`R-CUSTO`). Fica o A1 deste parecer para corrigir o motivo da linha `teto:` antes do merge e, no próximo corte do COPIA-LEVE-DISCO, contar o desenho inteiro do corte no teto e mandar recomendado sem gatilho a cartão (`R-REVIEW`).

**Ferramentas (citadas, não refeitas):** `mutação (specs do diff)` verde nas 9 specs do diff, com as 13 guardas novas ou mudadas da volta, um mutante por operando; `catraca (conferência)` verde.

**Rodado à mão (só o afetado, ambiente limpo):** `tests.test_forge_copia_deps` 24 OK; `tests.test_forge.ForgeInit` 15 OK.

**Commits do delta:** 4, Conventional Commits em português, um propósito cada (fix do C6a, fix do forge-init, refactor de mutante por operando, docs de neutralidade).

- ci: 992cbf0612a1b67656537a8b37bfd922a6d56ca2 verde
Run 49654600425 no head (success): suíte 10/10, instalação, mutação e catraca verdes; pendente só `bateria (espera parecer)`.
