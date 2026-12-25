---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-teste-removido
commit: 354dfa76ac7c9aa7c70803af7fccef910d47445c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052 (E900.225, PR 1765, teste removido fora do brief na abertura do PR, head 354dfa76)

Gatilhos: controle do fluxo de PR (`bin/forge-abrir-pr`, conferência do diff contra o brief selado).

## Resumo
Com `--brief`, o teste `tests/test_*.py` passa a entrar só pelo escopo declarado, que aceita o que existe no HEAD; o removido só entra se o brief o declara. Aprovado, sem achado.

- afrouxamento real: não. A condição nova só restringe o conjunto dos sempre aceitos (`bin/forge-abrir-pr:175`); nas sondas, nenhuma recusa da develop se perdeu no head.

## Respostas do brief
1. **Sem a `raiz`.** O único chamador no código é o `main` (`bin/forge-abrir-pr:271`), que sempre passa a raiz e o merge-base. O caminho sem ela só é usado por testes que chamam a função direto; nenhum PR é aberto por ele.
2. **Renomear ou dividir.** O diff sai com `--no-renames`, então o nome antigo aparece como removido e exige declaração, também quando só muda a caixa do nome ou a pasta. Na divisão, o mesmo vale se a origem some; se ela fica no HEAD, é teste alterado e segue aceita, junto com os novos.
3. **Recusas anteriores.** Todas mantidas: oráculo, código, spec de outro pedido e arquivo em subpasta seguem como falta. As outras classes sempre aceitas têm o mesmo tratamento da develop.
4. **Afrouxamento.** Não há. O que muda é uma recusa a mais. Se a leitura do HEAD falha, o teste não é aceito por ela (`bin/forge-check`, `realinhado_do_declarado`): falha fechada.

## Provas
- Sondas: 18 tipos de mudança com 3 formas de declaração (54 casos) em repositórios descartáveis, comparando a função da develop com a do head; 0 casos com recusa perdida.
- Testes do diff: `tests.test_forge_abrir_pr`, classes `RealinhadoComoNoEntrega` e `ForaDoBriefDireto`, 10 testes, OK.
- CI do head: suíte (10 partes), catraca e mutação da spec `tests/mutantes/v052-abrir-pr-teste-removido.json` verdes; a suíte não foi rodada aqui.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e das funções de escopo, sondas locais e os checks do PR 1765.
