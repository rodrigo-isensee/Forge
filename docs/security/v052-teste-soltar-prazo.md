---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-teste-soltar-prazo
commit: 60e4ad413071a4aebbdfb955a3b2a5cfc808c10f
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, o teste do sinal no atalho espera o claude falso abrir (E900.236, PR 1768)

**Há afrouxamento real: não.** Comparado com a develop (base 555c989ee), nenhuma asserção sai, nenhum prazo existente sobe, nada é pulado e `scripts/` não muda. O diff acrescenta uma espera com teto e reprovação própria.

Gatilhos: nenhum.

- ci: 60e4ad413071a4aebbdfb955a3b2a5cfc808c10f verde

## Achados

## Sondas

## Respostas do brief
1. **Guardas do teste: todas ficam.** Seguem o `p.wait(10)` e a prova de que o processo do laço já não existe (`tests/test_jarvis_soltar.py:290-292`). O atalho que deixa o laço vivo ainda reprova, nos dois atalhos: em cópias temporárias, sem o `kill` do grupo o teste cai no `p.wait(10)`, e sem o `trap` de saída cai em "o laço seguiu no sono depois do atalho". O check de mutação do CI também passou.
2. **A espera que estoura não deixa processo vivo.** Com um claude falso que nunca registra a abertura, o teste reprova com "o claude não abriu em 10 s", em cerca de 20 s ao todo. Depois da limpeza, nenhum processo do caso seguia vivo e a pasta temporária tinha sumido, nas duas classes. A limpeza já é registrada em `abrir_em_grupo`, antes da espera nova.
3. **O limite conhecido está dito.** O comentário do teste e a descrição do PR dizem em que ordem o sinal é tratado, sem receita de abuso. O teste passa a cobrir só o sinal que chega com o claude aberto, que é o que o nome e as asserções dele prometem.
4. **Afrouxamento real: não**, pelo motivo do topo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, do módulo de teste e das guardas do laço nos dois atalhos; o teste tocado pelo diff nas duas classes (2 testes, `OK`); oito sondas em pasta temporária; o CI do head (run 51817968005). A suíte e a mutação não rodaram aqui: vale o CI.
