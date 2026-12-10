---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-varrer-hookspath
commit: 756f4759b277d0ec7c553f3c2b27073eeb3010d2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-10
---
# Review: v049-copia-varrer-hookspath (PR 1390, E1.1430)

- ci: 756f4759b277d0ec7c553f3c2b27073eeb3010d2 verde

## Escopo lido
Diff `261ce0da..756f4759`: `bin/forge-copia` (+8/-3, dentro do teto H1), `tests/test_forge_copia_varrer.py` (2 testes), `tests/mutantes/v049-copia-varrer-hookspath.json` (M1-M5) e `changelog.d/v049-copia-varrer-hookspath.md`.

## Ferramentas citadas
- CI do PR 1390 no head 756f4759: suíte 1-10/10, instalação, bateria (passos, verificações longas, python 3.14, suíte verde), teto de pulados e árvore já provada verdes; só `bateria (espera parecer)` pendente, à espera deste parecer.
- Catraca: o run 48606548471 (pull_request, headSha 756f4759, depois da descrição completada pelo Jarvis) saiu `success`, com `catraca` e `catraca (conferência)` verdes.
- Mutação oficial (`/root/.forge-contrib/mutante-1390.log`, rev 756f4759b277): M1-M5 mortos. Cada linha de guarda mudada tem o seu mutante (527 chave, 529 o `elif` da lista positiva, 533 o valor exato com três trocas: sem guarda, prefixo e "algum valor").
- À mão, só os 2 testes novos: `Ran 2 tests ... OK`.

## Leitura
1. Faz o pedido, nem mais nem menos: só `core.hookspath` entra, e só com uma entrada igual a `.githooks`; as outras chaves seguem na `CONFIG_PERMITIDA` (o `if` virou `elif` sem mudar a condição; M5 o prova).
2. Regras: o afrouxamento de COPIA-VARRER-SECO A7 está no título com `[afrouxa-regra: ...]`; o aceite do rótulo é do dono. O A7 dos ataques 302 (segurança) vale: nada roda no varrer, todo git leva `-c core.hooksPath=/dev/null` (`BLINDADO`), que vence a config local.
3. Legível: `GANCHOS_DO_FORGE` nomeia o valor; a lista `ganchos` junta local e worktree, e duas entradas (mesmo iguais) fazem a cópia ficar, o lado seguro.
4. Entrada: `git config --list` devolve a chave em minúsculas, por isso a comparação exata com `core.hookspath` basta; o valor é comparado inteiro, sem normalizar (`./.githooks`, `.githooks/`, `.GITHOOKS`, espaço ficam), como os ataques pediram.
7. Testes de comportamento dos dois ramos: o aceito (`sairia`) e nove valores recusados, incluindo os dois valores do 1a-M4.
9. Commit único, Conventional Commits em português, fragmento de changelog presente.

## Parecer
Aprovado. Mudança pequena, com a guarda exata, mutantes por linha mortos e o CI do head verde, catraca inclusa depois da descrição completada.
