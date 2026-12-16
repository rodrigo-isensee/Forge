---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-fala-com-caminho
commit: 6d02e10ca3cfe9968176e1b87499ffda546dba40
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049, PR 1566 (decisão que cita a fala pelo caminho)

Etapa E1.2592. Lido o diff `4e6ad767..6d02e10c` (`bin/forge-check`, `tests/test_forge.py`, `tests/mutantes/v049-decisao-fala-com-caminho.json`, `changelog.d/v049-decisao-fala-com-caminho.md`), commit a commit.

## Achados
- A1 (recomendado) bin/forge-check:10193 · a fala citada não é lida nem conferida: um caminho com nome válido e arquivo inexistente (erro de digitação) sai como "fala citada" igual ao real; um `is_file` dentro da raiz, sem ler, marcaria "(ausente)" no aviso informativo, sem reprovar.

## Sondas

## Parecer
**Aprovado.** Faz o que o cartão pede, nem mais: `FALA_CITADA` (`bin/forge-check:9426`) casa só o nome que o `pedido fala --gravar` escreve (`docs/pedidos/<id>/fala-AAAAMMDD-HHMMSS-NN.md`, também com o prefixo `~/.forge-contrib/`, que já é tirado antes), e o ramo novo (`:10193-10194`) vem antes do de registro, por token. A recusa de registro ausente não afrouxa: o ramo `elif` do registro é o mesmo, e uma linha com a fala e um registro inexistente segue reprovando (sonda: `decisões: fala citada ...` informativo e `decisões: registro citado ausente "docs/pedidos/nao-existe.md"`, rc 1). Nome fora do padrão (`fala-1.md`, `nota-...md`) e pasta só de pontos (`../`, `./`) continuam em "registro citado ausente"; `.x/` casa, mas é uma pasta só e a fala nunca é lida, então não há travessia.

- Custo nos hooks: `FALA_CITADA` é texto no módulo e `re.fullmatch` compila na primeira chamada (cache do `re`); o import pelos hooks não paga nada. Bate com o commit `6965b8f8` (o `re.compile` no módulo somava +553 passos no corpus).
- Tamanho: 7 linhas a mais e 3 a menos em `bin/forge-check` (uso, constante, docstring e o ramo), um comportamento só, dentro do H1. O 3.º commit tira do diff a mudança no gravador (`bin/forge_dono.py` volta ao da base), coerente com o escopo.
- Guardas do diff: `tests/mutantes/v049-decisao-fala-com-caminho.json` declara 4 mutantes, a condição nova (`:10193`), o `False` do aviso, e no padrão (`:9426`) o lookahead de pontos e o nome do gravador; cada um tem teste do ramo de falha por comportamento (rc e saída), nenhum lê a fonte. O teste do gravador lê o caminho da saída real do `pedido fala --gravar`, não de constante.
- Rodados à mão: `tests.test_forge.DecisoesCobradas` e `tests.test_forge.AntiDuplicacao`, `Ran 35 tests ... OK`; mutação citada do CI: `mutação (specs do diff)` verde.
- Fragmento `changelog.d/v049-decisao-fala-com-caminho.md` presente; usage do `brief` (`:104`) atualizado com a linha nova.
- CI do head: run 49894647358 (headSha 6d02e10c, success), suíte 10/10, instalação, verificações longas, mutação e catraca (conferência) verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

- ci: 6d02e10ca3cfe9968176e1b87499ffda546dba40 verde
