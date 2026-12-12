---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-h10-partes-em-comum
commit: eee76c80c52c5421fb3c2e385d308ffa3f503769
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049-h10-partes-em-comum (E1.1592, PR 1401, H10 PR-2), volta 1

Revalidação por delta do parecer aprovado no 6f6badf7 (rodada anterior no git). Delta lido (`forge-check parecer delta`, `6f6badf7..eee76c80`): no domínio só `bin/forge_tamanho.py` (`itens_da_linha` deixa de tirar o `./`; `chave_do_item` nova em `:210-219`; `partes_com_arquivo_em_comum` compara pelas chaves em `:231-234`); fora do domínio, `tests/test_forge_tamanho.py` e as duas specs de mutantes. Sem workflow, dependência, segredo nem rede.

## Gatilhos
Gatilhos: controles do Forge (`bin/forge_tamanho.py` protegido da catraca); a função analisa a linha `arquivos:` do brief e ainda não tem chamador.

## Verificações
- A1 (anterior): corrigido. `chave_do_item` normaliza em NFC e `posixpath.normpath` e recusa como não comparável o absoluto, o componente `..`, `pasta/` e glob (`:214-219`), antes do normpath (o normpath não cria `..`). Sonda local no eee76c80 com P1..P3 = `bin/p<k>.py` e P9 em cada grafia: `bin//p1.py`, `././bin/p1.py`, `bin/./p1.py`, `./bin//./p1.py` e o NFD de `docs/café.md` acusam o comum; `bin/../bin/p1.py`, `bin/sub/../p1.py`, `../x`, `/bin/p1.py`, `//bin/p1.py`, `a/b/..`, `./.`, `x/.` e `./` saem como erro de falha fechada; `.` e `..` sozinhos, como "sem arquivos". Espaço de largura zero e barra invertida dão nomes distintos no disco (não é o mesmo arquivo): sem falha aberta.
- Só texto: nada no delta abre, executa ou resolve caminho; item e chave saem por `sem_controle` (`:232`, `:239`).
- Custo: normpath linear; sonda com 10 mil caracteres de `./` e `a/` em 0,001 s.
- Rodei `tests.test_forge_tamanho` no eee76c80: 67 testes OK.
- ci: eee76c80c52c5421fb3c2e385d308ffa3f503769 verde

## Achados
- A2 (recomendado) bin/forge_tamanho.py:212 · não explorável: sem chamador; pasta sem barra (`bin`), symlink e maiúscula/minúscula só se provam com a árvore; segue para o chamador do PR-3 (sobreposicao --briefs), que deve recusar o item que é pasta ou link.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A1 fechado nesta volta; A2 inalterado (a docstring de `chave_do_item` o registra para o PR-3). Suíte: CI do eee76c80 (run 48871450973, `completed success`; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`); não rerrodada (G3). Ferramentas: leitura estática do delta, unittest local do arquivo de testes e sonda local da função.
