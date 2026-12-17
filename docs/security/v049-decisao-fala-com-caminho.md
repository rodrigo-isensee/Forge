---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-fala-com-caminho
commit: b936b80a475996921ef019e633dcbc5e426dfcdd
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-16
---
# Review de segurança: v049 E1.2606, volta 2 (PR 1566, fala citada pelo caminho)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-check, conferência de decisões do brief)

Revalidação só no delta 5df68dbf..b936b80a (o parecer aprovado em 5df68dbf não foi publicado; este o substitui). `forge-check parecer delta`: no domínio, só `bin/forge-check` (a doc do `brief` e `fala_existe`); fora dele, o registro do bug do QA, o changelog, as specs de mutante e o teste. Rodadas anteriores no git.

Achados anteriores: A1 (bloqueante) e A2 (recomendado) corrigidos na volta 1, sem mudança no delta (FALA_CITADA em bin/forge-check:9426 segue com `[0-9]`). A3 (recomendado) corrigido: bin/forge-check:9467 usa `arquivo_existe(real)`, que trata OSError e ValueError como "não achou" (bin/forge-check:2876); `dentro_da_raiz` só usa `realpath` não estrito, que não propaga o OSError. O teste tests/test_forge.py:5940 cobre a pasta de 300 caracteres e simula o `is_file` do 3.12 com ENAMETOOLONG, então prova a correção também no 3.13+; a troca de volta para `real.is_file()` (spec tests/mutantes/v049-decisao-fala-com-caminho-2.json) faz esse teste falhar, conferido localmente.

Os pontos da etapa seguem: a fala não é lida nem vira fonte; nenhuma leitura nova; o aviso segue informativo, com ou sem `(ausente)`.

## Detalhe dos achados
Testes: `python3 -m unittest tests.test_forge.DecisoesCobradas tests.test_forge.AntiDuplicacao` verde (37). CI do head b936b80a verde (suíte 3.12 partes 1 a 10, 3.14, instalação, mutação das duas specs, bateria e catraca de conferência), fora `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e o teste novo com a biblioteca padrão; nenhuma varredura externa.
