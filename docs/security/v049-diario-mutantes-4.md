---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-4
commit: 69e89a75e77cbc42f48d4a59efa9170d944e8cb2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1720, conferência diária de mutantes, E1.3882)

1ª rodada, head 69e89a75. Li o diff inteiro contra a develop (base 45234fbe): dois arquivos de teste, uma spec de mutante e o fragmento do changelog. Nenhum hook, script, política ou workflow muda; o commit de merge não traz resolução própria. CI do head pelo `gh pr checks 1720`: suíte 1 a 10, mutação da spec do diff, instalação e catraca verdes; só `bateria (espera parecer)` pendente, que espera os pareceres.

- ci: 69e89a75e77cbc42f48d4a59efa9170d944e8cb2 verde

afrouxamento real: não. O controle fica igual, nenhuma asserção, fixture ou mutante sai, e os quatro mutantes da emenda seguem obrigados a cair (o job de mutação reprova o sobrevivente).

## Gatilhos
Gatilhos: teste e spec de mutante de hook de controle (`conformidade`)

## Achados

## Sondas

## Detalhe dos achados
**A recusa da prova da suíte por caminho no notebook segue provada nos dois sentidos: sim.** Em `tests/test_conformidade_verde.py:94`, com erro interno, o notebook que não cita a prova passa (código 0); em `:96`, o que cita a prova é recusado (código 2, com a mensagem do `R-VERIFY` conferida por `recusa`). O `decidir.assert_called_once()` de `:110` garante que o caso chegou ao erro interno, e não a uma recusa anterior. O caso antigo, pelo hook em processo próprio (`:90`), continua.

Conferi com trocas em memória da função `prova_fora_de_projeto` (`hooks/conformidade.py:5418`), sem mudar arquivo: sem troca, o teste passa; sem a leitura do `notebook_path` (a guarda que a spec `fix-037-uniao-seg.json` cobra), cai; com a recusa sempre ligada, cai; com ela sempre desligada, cai.

**O teste no mesmo processo não deixa resíduo.** O `mock.patch.object` desfaz a troca ao sair, a raiz é a pasta temporária do teste e a árvore ficou limpa depois da execução.

**Mutantes da emenda.** Os quatro de `tests/mutantes/v0434-integracao-5.json` citam agora `test_fixtures_do_amend` (`tests/test_hooks.py:3298`), que roda as cinco fixtures do item, três que recusam e duas que liberam, com piso de cinco. A seleção é pela descrição, e o piso faz o teste cair se uma sumir. O teste do módulo inteiro continua na suíte.

Testes do delta executados: os dois do diff, OK em 15 s.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do código guardado, os dois testes e a sonda em memória. Sem varredura de segredo, dependência ou workflow local: o delta não traz nenhum dos três.
