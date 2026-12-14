---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-partes-ponto-sem-recusa
commit: 713db2e73da3c4d2c0699c16ecb961a51bd4f653
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049-partes-ponto-sem-recusa (E1.1717, PR 1423)

Diff `13b03f58..713db2e7`, três commits: a recusa do item com ponto no fim em `chave_do_item` (`bin/forge_tamanho.py:220-221`), a classe `PartesPontoSemRecusa` em `tests/test_forge_tamanho.py`, a spec do mutante T1 e o fragmento do changelog. Sem workflow, dependência nem segredo. Fecha o A1 do review do PR 1401 (E1.1684).

## Gatilhos
Gatilhos: controle do Forge que analisa entrada (o corte da entrega grande em partes sem arquivo em comum, H10).

## Ataques
- **Ponto no fim esconde a pasta ou o arquivo em comum (`.`, `bin/.`, `./.`, `bin/./.`, `arquivo/.`): fechado.** `bin/forge_tamanho.py:220` devolve None quando o último componente é `.`, antes do `normpath`; o item cai no erro de falha fechada de `partes_com_arquivo_em_comum` (`:235`). Testes A1 a A5 da classe; o controle `test_arquivo_de_verdade_escrito_de_outro_jeito_segue_aceito_com_a_mesma_chave` mostra que `./x`, `a//x`, `a/./x`, `bin/x.` e `bin/.oculto` seguem com a chave certa (sem falso positivo).
- **Varredura da família (gerador local, 1107 combinações de até 3 pedaços entre `.`, `./`, `/`, `//`, `./.`, `.//.`, `bin`, `bin/` e o arquivo):** nenhuma chave `.`, vazia ou absoluta sai aceita. As únicas chaves de pasta aceitas são `./bin`, `.//bin`, `././bin` e afins, que viram `bin`: é a pasta sem barra, o resíduo já registrado na docstring (`:213-214`) e entregue ao chamador com a árvore (A2 da segurança), não um caminho novo.
- **Pela linha `arquivos:`:** `bin/. x`, `bin/.,`, `` `bin/.` ``, `bin/.;`, `bin/.` com tab ou espaço inseparável chegam como `bin/` (o `itens_da_linha` tira o ponto) e são recusados; `'.'` vira parte sem arquivos e é recusada. O ponto de largura cheia (`bin/．`) passa como nome de arquivo distinto: o NFC não o troca por `.` e o sistema de arquivos também não, então não esconde pasta nenhuma.
- **Mutação:** apliquei o T1 da spec (`if False:` em `:220`) numa cópia descartável: os 5 ataques ficam vermelhos (FAILED failures=5); no head, a classe passa (6 testes OK).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 713db2e7 verde (suíte 1-10, bateria, catraca, instalação, teto de pulados); pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`; os pulados são os jobs de push na develop.
- ci: 713db2e73da3c4d2c0699c16ecb961a51bd4f653 verde

Ferramentas: leitura estática do diff, gerador de sondas local e unittest da classe com e sem o mutante T1. Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.
