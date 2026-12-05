---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-promover-1c-lista-unica
commit: bb3383acd8b4aa9c42e5881e88b6d70c3efb24ad
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (E1.406, código do E1.401, cartão FECHAR-1C-LISTA-UNICA, PR A, PR 1213)

## Achados
- A1 (recomendado) scripts/promover-homolog.py:213 · Versão do sha menor que a da homolog: conferir_versao para, mas versao_de(base) != versao segue verdadeiro e a retro e o forge-check pr release-<menor> contra a main rodam, com causas que não ajudam e até 300 s. Rc 1 de todo jeito; cabe no PR B (pular a release se a versão não é maior).

## Parecer
Aprovado no bb3383ac (rodada 1, E1.406). Diff `9329ef08..bb3383ac`, um commit: `scripts/promover-homolog.py` (+17/-4 de código), `tests/test_promover_homolog.py` (+45), a spec nova `tests/mutantes/v049-fechar-1c-lista-unica.json`, `z075-promover-conferir-ref.json` M4/M5 e `v048-erros-p4.json` M3 realinhados, o passo 1c de `docs/fechamento-integrador.md` e o fragmento `changelog.d/v049-promover-1c-lista-unica.md`.

- Escopo: o PR A do desenho `docs/arquitetura/v049-fechar-1c-lista-unica.md`, um comportamento, bem abaixo do teto H1. O modo de promoção e o `main()` (C-3) ficam iguais; o `bin/forge-fechar` não é tocado. A spec, o documento e o fragmento estão fora da lista "só toca" do desenho, declarados pelo E1.405.
- Desenho seguido: cada conferência num passo; a `SystemExit` do passo conta 1 falha e o passo seguinte roda; a release decide por `versao_de(sha)` contra `versao_de(base)`; com N > 0, a linha `conferir-ref: N problema(s); não promovível` no stderr e rc 1; com N = 0, a linha de hoje e rc 0. `versao_de(sha)` é o mesmo valor que `conferir_versao` devolvia no sucesso (`atual = versao_de(ref)`), então o caminho verde não muda.
- Simplificação fora do desenho (toda `SystemExit` conta, sem ramo para código 0): conferida pelo grep. Nos quatro passos e nos auxiliares deles (`git`, `tupla`, `mostrar`), toda saída vem de `parar(msg)` com o `codigo=1` padrão; nenhuma chamada passa `0`. Não há saída 0 possível num passo, e o desvio é mais fechado que o desenho (uma saída 0 futura contaria falha, não sucesso). Aceito.
- Exceção que não é `SystemExit` num passo segue subindo ao `main()` e vira rc 1 (C-3), como o desenho pede; a lista fica incompleta nesse caso, não afrouxa.
- Documento: o passo 1c descreve o comportamento novo (as quatro rodam depois de uma falha, a lista de todas as causas, rc 1 e a linha de contagem) e acrescenta a retro, que o texto antigo omitia.
- Testes: A1 a A4 em `ConferirRefListaUnica` usam o repositório real do `Promover`, afirmam rc 1, as duas linhas no stderr e, no A2/A3, a contagem exata (2 e 1). O ataque na base (os 4 caem em 9329ef08) está no PR.
- Mutantes, conferidos por leitura (nenhum rodado nesta máquina; rodam no CI diário): as âncoras `falhas += 1`, `if falhas:`, `versao = versao_de(sha)`, `(conferir_versao, sha, base)]`, `[(conferir_retro_de_erros, versao), ` e `if versao_de(base) != versao:` aparecem uma vez cada no arquivo; os textos `para` dão Python válido; cada teste listado falha com o mutante (A-M1 e A-M4: rc 0 contra o rc 1 afirmado; A-M2: falta a segunda linha; A-M3: o `parar` do CHANGELOG sobe fora do laço e a linha da retro some). AR-12 aplicado na mesma entrega.
- Prazo: com tudo falhando, o pior caso continua o `forge-check pr` contra a main dentro do `timeout 300` do 1c, igual a hoje; o 124 segue parando. Risco escrito no PR.
- Ordem: o desenho põe o PR A depois do PR 1212, que segue OPEN; o 1213 está em rascunho e sem conflito de texto com ele (nenhum toca o `bin/forge-fechar`). A ordem fica para a fila de integração.
- R-NEUTRO: nada de projeto. Commit em Conventional Commits em português, um só.

- ci: bb3383acd8b4aa9c42e5881e88b6d70c3efb24ad verde
- detalhe: `gh pr checks 1213` no bb3383ac, todos pass ou skipping, só `bateria (espera parecer)` pendente.
- suíte: bb3383acd8b4aa9c42e5881e88b6d70c3efb24ad rc=0 módulos=test_promover_homolog,test_fechar
- detalhe: `python3 -m unittest tests.test_promover_homolog` 64 OK; `tests.test_fechar` 116 OK, na cópia de revisão.
