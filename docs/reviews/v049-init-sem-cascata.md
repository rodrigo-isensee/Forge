---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-init-sem-cascata
commit: 6b36346060d5c0423d6f065d99dfe2518af3384b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049, PR 1478 (forge-init sem a troca em cascata)

Etapa E1.2110, revalidação da volta 1 sobre 6b363460 (1.ª rodada aprovada em c070656b).

Delta lido: `forge-check parecer delta docs/reviews/v049-init-sem-cascata.md`, intervalo `c070656b..76baaf9c`, deu "nenhum arquivo do domínio mudou" e `revalida: não`. `tests/test_forge.py` (`test_valor_nao_ascii_entra_como_digitado`) e `tests/mutantes/v049-init-sem-cascata.json` (M3) saem dispensados como teste do QA aprovado em 6b36346; `bin/forge-init` não mudou. O parecer da 1.ª rodada segue valendo; mudam só o `commit:` e a linha do CI.

1.ª rodada: lido o diff `f8fdb2ce..c070656b` inteiro (`bin/forge-init`, `tests/test_forge.py`, `tests/mutantes/v049-init-sem-cascata.json`, `tests/mutantes/v0479-k152-prepush-sem-deps.json`, `changelog.d/v049-init-sem-cascata.md`) e o corpo do PR.

## Sondas

## Parecer
**Aprovado.** Faz o que o cartão C1 pede, nem mais: a função `preencher` (`bin/forge-init:75-87`) troca os 7 marcadores numa passada só, por uma regex sobre bytes; o valor sai do dicionário por função (`padrao.sub(lambda ...)`), então `&`, `|`, `\` e `\1` entram literais e o marcador dentro de um valor não é revisto. As chaves terminam todas em `}}` e nenhuma é prefixo de outra, logo a alternância não depende da ordem. O `sed` com `escapar` sai inteiro; nada mais o usava.

- Contexto do laço: o `while ... read -d ''` lê o `find` pelo stdin, e o heredoc da `preencher` troca só o stdin do `python3`, sem consumir a lista. Falha do `python3` derruba o script pelo `set -euo pipefail` (`:10`); o `python3` já é exigido em `:36`, sem dependência nova.
- `os.fsencode` com o `argv` decodificado em `surrogateescape` devolve os bytes digitados; a lacuna sem teste (valor fora de UTF-8) está declarada no PR.
- Custo: um `python3 -I` por arquivo do modelo (39 arquivos), na ordem de 1 s a mais por `forge-init`; aceitável para um comando de instalação.
- Tamanho: 14 linhas de código em `bin/forge-init`, um comportamento só, dentro do H1.
- Guardas do diff: nenhuma linha `if`, `||`, `&&`, `exit` ou `return` de erro nova; o comportamento novo tem dois mutantes em `tests/mutantes/v049-init-sem-cascata.json` (volta à cascata em `bin/forge-init:85` e cópia crua em `:181`), ambos mortos aqui pelo teste novo. A âncora do mutante do `{{INSTALAR}}` em `tests/mutantes/v0479-k152-prepush-sem-deps.json` foi realinhada para a tupla de chaves (`:79`): tirar `INSTALAR` dela deixa o marcador cru, e o mutante segue morto pelo teste do `instalar.json`.
- Teste que cai sem o conserto: `ForgeInit.test_valor_com_outro_marcador_entra_como_digitado` afirma `# A{{DESCRICAO}}B` no `CLAUDE.md`, que a cascata trocava por `AXYZB`, e o `--pronto` com `&`, `|` e `\1` literal.
- Rodados aqui: `tests.test_forge.ForgeInit` e `tests.test_prepush_k152.ForgeInitGravaOComandoDeInstalar`, `Ran 16 tests ... OK`; `forge-mutante` na spec do item (os dois morreram), o mutante realinhado da k152 (morreu) e `--cobertura --base f8fdb2ce` (as 3 linhas do diff cobertas); `shellcheck bin/forge-init` limpo.
- Commits: dois, Conventional Commits em português, um para o conserto com teste e um para a spec dos mutantes; fragmento em `changelog.d/` presente, `CHANGELOG.md` intocado. Regras por ID: `R-REVIEW`, `R-NEUTRO` (sem termo de projeto), `R-CUSTO` (nada pago).
- CI de 6b363460: os runs CI, Catraca e Obsoletas desse sha concluídos com `success` (`gh run list --branch melhoria/v049-init-sem-cascata`).

- ci: 6b36346060d5c0423d6f065d99dfe2518af3384b verde
