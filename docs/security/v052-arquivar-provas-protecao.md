---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-protecao
commit: 88493b2d2630a1270d3d0c6f2fcfc5494d87f01a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, guarda da parte arquivada (E900.1401, PR 2025, volta 1)

**Veredito:** aprovado. O bloqueante da rodada anterior fechou, e o delta não abre outro.

- afrouxamento real: não. Contra a `develop`, a guarda só soma casos: a leitura antiga das linhas continua inteira e a nova entra ao lado, com chave própria. Em 20 mil edições sorteadas, nenhuma recusa da base sumiu.

Gatilhos: controles do Forge (hook `conformidade`, caminho protegido pela catraca).

- ci: 88493b2d2630a1270d3d0c6f2fcfc5494d87f01a verde

## Delta lido
De `ed7a5c10146b5ee7b5d2daa72f5aefa6b4ab5f9b` ao head, pelo `forge-check parecer delta`: `hooks/conformidade.py` e `docs/hooks.md`. O que veio da `develop` na junção ficou fora.

## Detalhe dos achados
- **A1 fechado** (`hooks/conformidade.py:1847`, commit 6e3304448). Uma função só conta a linha acrescentada e a tirada, com a mesma quebra de linha dos leitores.
  - **S1 e S2 refeitas:** nos 10 separadores e no par CRLF, a linha nova recusa por Edit e por Write, no pedido e na parte. O mesmo vale para a linha de referência, para a que só se forma no resultado e para a tirada ou escondida.
  - **Teste:** `test_toda_quebra_dos_leitores_separa_linha`, com os mutantes M1258A e M1278A.
- **Referência até o fim da linha** (`hooks/conformidade.py:65`): parar no CR não solta nada, porque o leitor também quebra ali. Em arquivo CRLF, a escrita idêntica passa e a linha nova recusa (`test_quebra_crlf_anota_e_nao_forja`).

## O que foi conferido
- **Sorteio contra a `develop` 7b8e773c e contra o ed7a5c10:** 97 das 20 mil edições eram recusadas no ed7a5c10 e agora passam. Em nenhuma o leitor ganha linha de prova, e a `develop` também não recusava nenhuma delas.
- **O que ainda passa:** nenhuma edição que passa põe linha de prova nova no arquivo.
- **Custo:** no maior registro de hoje, a conferência vai de 0,2 s para 0,3 s. Com milhares de quebras seguidas o custo cresce mais que na base, mas o vigia de prazo recusa em 3 s: falha fechada, sem ganho para quem tenta.

## CI e testes
No head revisado, a suíte, a instalação, a mutação do diff e a conferência da catraca estão verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Aqui rodaram `tests/test_partes_protegidas.py` (12 testes, verdes) e as sondas próprias, em pasta descartável.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; não rodei varredura de segredo nem de análise estática nesta revisão.
