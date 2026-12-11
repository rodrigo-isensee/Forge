---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-h10-partes-em-comum
commit: 6f6badf74e5a9f010d3ed86796d102f582515cba
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049-h10-partes-em-comum (E1.1592, PR 1401, H10 PR-2)

Diff `34899e71..6f6badf7`: `partes_com_arquivo_em_comum` e `itens_da_linha` em `bin/forge_tamanho.py:198-230`, a classe `PartesEmComum` em `tests/test_forge_tamanho.py`, a spec de mutantes e o fragmento do changelog. O head do PR (f5dd1660) só acrescenta o parecer de review. Sem workflow, dependência, segredo nem rede.

## Gatilhos
Gatilhos: controles do Forge (`bin/forge_tamanho.py` é protegido da catraca, classe C pelo `forge-check pr`); a função analisa a linha `arquivos:` do brief e ainda não tem chamador.

## Verificações
- Só texto: a função não abre, não executa nem resolve caminho (sem `open`, `os`, `subprocess`); o nome da parte e o item saem por `sem_controle` (`:218`, `:220`, `:227`); teste `test_nome_com_controle_sai_trocado`.
- Falha fechada pedida (E1.1545): glob (`*?[`), `pasta/`, `./` que esvazia o item e parte sem arquivos viram erro (`:207`, `:217-220`); `.`, `..` e `""` sozinhos também (a pontuação do fim os esvazia: `sem arquivos`). Rodei `tests.test_forge_tamanho.PartesEmComum` no 6f6badf7: 8 testes OK.
- Custo: a troca da pontuação do fim (`:206`) é quadrática num item longo só de pontos (10 mil caracteres, cerca de 1 s); o brief tem teto de 10 mil caracteres (`bin/forge-check:9935`) e a função não tem chamador. Sem achado.
- ci: 6f6badf74e5a9f010d3ed86796d102f582515cba verde

## Achados
- A1 (recomendado) bin/forge_tamanho.py:207 · o mesmo arquivo escrito de outro jeito sai "sem em comum" (falha aberta): `bin/../bin/p1.py`, `bin//p1.py`, `././bin/p1.py`, `bin/./p1.py`, absoluto, NFD x NFC. Normalize (NFC e normpath) e recuse absoluto e item com `..` como não comparável.
- A2 (recomendado) bin/forge_tamanho.py:219 · não explorável: sem chamador; pasta sem barra (`bin`), symlink e maiúscula/minúscula só se provam com a árvore; vale para o chamador do PR-3 (sobreposicao --briefs), que tem a árvore: recusar o item que é pasta ou link.

## Detalhe dos achados
**A1.** Evidência: sonda local no 6f6badf7 com as partes `P1..P3 = bin/p<k>.py` e `P9` igual a cada uma das grafias acima (e `docs/café.md` NFC em P1 contra o NFD em P9): erros `[]` em todas. Caminho: quem escreve a linha `arquivos:` do brief (o Jarvis ou o gerador) põe o mesmo arquivo em duas partes com grafias diferentes; a checagem diz que o corte não tem arquivo em comum e duas partes em paralelo mexem no mesmo arquivo (conflito na fila de integração). Não há ganho de privilégio: severidade baixa. Correção mínima em `itens_da_linha`: `unicodedata.normalize("NFC", item)` e `posixpath.normpath`; item absoluto ou com componente `..` depois do normpath vira erro "não comparável: liste o caminho relativo" (falha fechada, como o glob); um teste por grafia (`..`, `//`, `./` repetido, `./` no meio, absoluto, NFD). Esforço P. Dono: tech-lead (autor do PR).

**A2.** Pasta sem barra (`bin` contra `bin/p1.py`), symlink e diferença de caixa num sistema de arquivos que não distingue caixa não se decidem por texto. A função pura não tem como; o chamador do PR-3 tem a árvore e deve recusar o item que não é arquivo regular (pasta, link) como falha fechada. Severidade baixa. Esforço P. Dono: tech-lead, no PR-3.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 6f6badf7 (run 48813946043, `completed success`); não rerrodada (G3). Ferramentas: leitura estática do diff, unittest local da classe nova e sonda local da função (grafias equivalentes e custo da regex). Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.
