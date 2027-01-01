---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-recusa-legivel
commit: 023a9240d374809ea7484e4a4290291679831aec
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052 (E900.1593), recusa legível, coluna escapada, correção na pasta pedida e releitura da trava (PR 2071)

Lido: o diff inteiro contra a `develop` (`987e016236f918825bbb89da9148a15437bd3a91`), 4 commits e 6 arquivos; no `bin/forge-fechar`, também `travar_pr`, `fim`, `em_fundo`, os dois recomeços, o passo 6 inteiro e a saída da promoção; no `bin/forge-check`, a linha do aviso da suíte e a opção `--raiz-pedidos`.

## Achados
- A1 (recomendado) tests/test_fechar_recusa_legivel.py:45 · o caso "byte invalido" passa também com o script da base: o motivo está em outra linha, que o grep já mostrava. Ponha o byte na própria linha do motivo e exija essa linha; só o caso "nul" prova o conserto hoje

## Sondas
- S1 · os 14 testes novos com o `bin/forge-fechar` da base · espera: 10 falham, como diz o PR · obtido: 10 falham; passam os 4 que guardam o que não podia mudar
- S2 · recomeço do 2b com a trava trocada por outra sessão antes da junção · espera: código 1, sem junção, trava alheia intacta · obtido: isso; nenhum arquivo temporário de trava sobrou
- S3 · recomeço do 2b com a trava apagada antes da junção · espera: código 1, sem junção e sem trava deixada · obtido: isso
- S4 · trava esvaziada antes da junção, rodada simples · espera: código 1, sem junção · obtido: isso
- S5 · rodada simples com a trava intacta · espera: código 0, uma junção, trava `mesclado` · obtido: isso
- S6 · `grep -v` da base com byte 0xff numa linha e o motivo em outra, em C, C.UTF-8 e en_US.UTF-8 · espera: o motivo some · obtido: o motivo sai nos três; em UTF-8 some só a linha do byte
- S7 · `coluna_impressa` com "Em andamento" e "Em validação", em C.UTF-8 e em C · espera: iguais à entrada · obtido: iguais em C.UTF-8; em C, a acentuada sai em `$'...'` com octais

## Parecer
**Aprovado**, com uma recomendação de teste (A1) que não segura o merge.

afrouxamento real: não. Nenhuma parada saiu nem mudou de código; a da trava é uma parada a mais, com código 1.

- ci: 023a9240d374809ea7484e4a4290291679831aec verde

### Paradas e códigos
- **Recomeço:** as duas buscas só decidem o que é mostrado. O código do `forge-check pr` segue por `rc_p1`, sem mudança. O filtro ficou mais estreito: a recusa que cita o texto da suíte não é mais escondida.
- **Pasta dos pedidos:** a leitura só tira itens da busca e do aviso de parecer sem commit. Quem aceita ou recusa a pasta e os pareceres continua sendo o `forge-check` do passo 1, que recebe a mesma opção.
- **Coluna:** só a impressão muda; o `forge-check movimento` recebe a coluna crua, e há teste disso.

### A releitura da trava e quem é dono dela
| Caso | O que acontece |
|---|---|
| rodada simples, item de lote e `--disparo` | cada um cria a própria trava e confere a linha que gravou |
| recomeço do 2b e repetição da junção | o filho confere a linha da 1.ª rodada, lida quando a herdou |
| promoção e `--limpar` | não passam pela conferência: saem antes do passo 6 |
| trava renovada | não existe: a linha só muda ao virar `mesclado`, depois da junção |
| PR já juntado por outra sessão | não para; segue para a limpeza |

Ao parar, o `fim` apaga só a trava igual à própria. No recomeço, quem a solta é a 1.ª rodada, na saída dela (S2 e S3).

A conferência é o último passo antes do `gh pr merge`. Resta a janela curta entre os dois, e o corpo do PR diz isso com clareza, junto com o fato de o teste não montar três sessões de verdade.

### Os três mutantes antigos
Seguem provando o mesmo. Em M4 e M5 de `v049-fechar-recomeco-sem-aviso.json` e em DQH-M24 de `v052-fechar-diz-o-que-houve-2.json` só o trecho procurado acompanha a linha nova; a guarda, o efeito da troca e os testes são os de antes. As três specs do diff estão verdes no CI deste head.

### Observações sem ajuste pedido
- Num terminal sem UTF-8, a coluna acentuada sai em octais (S7). O comando continua válido para colar.
- O teste do recomeço com a trava alheia não afirma o código de saída; a sonda S2 o mostrou igual a 1.

### Testes e CI
- CI do head: 25 checks verdes, com as 10 partes da suíte, a instalação, a catraca e as 3 specs de mutação. Pendente só o que espera este parecer.
- Aqui rodei o módulo novo (14 testes, OK), o mesmo módulo com o script da base e as sondas, em repositórios descartáveis. Não rodei a suíte inteira nem a mutação.
- Tamanho: 29 linhas novas e 10 removidas em `bin/`, dentro do teto; um commit por ponto.
