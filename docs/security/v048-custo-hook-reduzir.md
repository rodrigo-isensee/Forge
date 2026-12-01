---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-custo-hook-reduzir
commit: 4d2e0d41d28370c5c086be4afe3547e8395dfb62
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 E14.812 (1ª rodada do PR 1071, E14.790)

Diff lido: `git diff f5c014d9..4d2e0d41` (`hooks/conformidade.py`, `tests/test_hooks.py`, `tests/apoio_volta_unica.py`, a prova em `tests/provas/v0479-corpus-custo.md`, duas specs de mutante, fragmento do changelog).

## Gatilhos
Gatilhos: arquivo protegido do controle (`hooks/conformidade.py`, validação da política que, inválida, faz o hook bloquear).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que o brief pedia:

- **Nenhuma recusa afrouxou** (`hooks/conformidade.py:4204`, `:4211`, `:4240`, `:4242`, `:4243`, `:4245`). A troca dos geradores por `map` mantém a mesma função, o mesmo `isinstance` e o mesmo curto-circuito de `all`; `repeat(str)` é infinito, então o `map` de dois iteráveis percorre a lista inteira. `repeat` vem de `itertools` (`:33`) e nem ele nem `map`/`isinstance` são redefinidos no arquivo. Sonda diferencial local (biblioteca padrão): o arquivo da develop (`f5c014d9`) e o do head, carregados lado a lado, deram o mesmo resultado (ou a mesma exceção) em 240000 chamadas de `entrada_valida`, `lista_de_textos`, `pacote_valido` e `politica_valida` sobre valores aleatórios aninhados (texto, subclasse de texto, número, nulo, booleano, lista, dicionário, tupla) injetados em cada lista da política real; a política real segue válida.
- **Fixtures de recusa e de liberação iguais** (`tests/test_hooks.py:1801` a `:1821`). Os dez casos malformados de `caminhos` continuam no laço, sem mudança; entram quatro novos (item não texto em papéis, ações, pacotes e flags congeladas), contados em 14 pelo `assertEqual`. Nenhuma fixture de liberação nem a `conformidade.json` mudou no diff. Teste rodado localmente: `test_politica_de_conformidade_malformada_bloqueia`, OK.
- **Mutantes:** a spec nova `tests/mutantes/v048-custo-hook-reduzir.json` (uma troca por guarda mudada, cada uma tirando a conferência por item) morre inteira no `4d2e0d41` (`forge-mutante`: as seis morreram); a spec antiga `tests/mutantes/v0480-ordens-guarda-2.json:59` só acompanhou a grafia nova do `de`, com o mesmo `para`.
- **Medida do corpus no corpo do PR:** presente ("Como medir": 6099771 para 5943555 no interpretador, subprocessos 4607 iguais, 556 casos, vermelho antes do verde), coerente com `tests/apoio_volta_unica.py:253` e com a prova em `tests/provas/v0479-corpus-custo.md`. O teto mais baixo aperta a catraca de custo, não a afrouxa.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. ci: `gh pr checks 1071` no `4d2e0d41`: suíte 3.12 (5 partes), bateria 3.14, passos, verificações longas, pareceres, instalação, catraca (conferência), teto de pulados e árvore já provada verdes; pendentes só `bateria (espera parecer)` (à espera dos pareceres) e `catraca (espera rótulo)` (rótulo do dono, aplicado pelo Jarvis depois das três revisões, por ser arquivo protegido). Ferramentas: leitura do diff, sonda diferencial local, `forge-mutante` na spec nova, o teste tocado, check-runs do head. Faltaram no PATH o varredor de segredos e o SAST da lista da skill (lacuna; o diff não traz segredo nem dependência).
