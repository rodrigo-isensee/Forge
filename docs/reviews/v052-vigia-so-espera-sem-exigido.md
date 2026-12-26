---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-so-espera-sem-exigido
commit: 91ebec1f45831ecd208c103c0d990dc66de21721
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1780 (E900.249, parecer da E900.310)

## Achados
- A1 (recomendado) tests/test_vigiar_ci.py:471 · sem `timeout` curto, a regressão aqui vira laço sem fim: o teste só cai em 60 s por caso, por `TimeoutExpired`, e não diz o que falhou. Usar `self.vigiar(timeout=15)`, como os testes vizinhos.

## Parecer
Aprovado, com um achado recomendado. Num destino sem check exigido, o PR aberto cuja lista só tem os status de espera sai `fim=erro` e código 2 na 20.ª leitura, em vez de verde na 1.ª. É um comportamento só, numa condição do `veredito`.

afrouxamento real: não. Comparado com a develop, só mudam listas feitas apenas de status de espera, e a saída nova é sempre erro, nunca verde. Os exigidos, o piso, o teto de 20 leituras e a saída `fim=espera` são os mesmos; nenhum teste ou mutante saiu.

### As perguntas do brief
**1. Ainda sai verde sem check do CI?** Não no caso do item, a lista vazia ou só com status de espera. Em 598 combinações de até três checks, com e sem exigido, nenhuma lista assim deu verde no head; na develop, 14 davam. As listas com qualquer outro check têm a mesma saída da develop.

**2. O PR são segue verde?** Sim. Nenhuma combinação com um check fora dos status de espera mudou de resultado. Check verde sozinho, ou ao lado do status de espera pendente, dá `fim=verde` na 1.ª leitura.

**3. A prova dos dois mutantes que caíram por erro vale?** Vale. São as duas trocas de `bin/forge-vigiar-ci:231` que seguram um PR com check do CI ao lado do status de espera: a que descarta todo status e a que se contenta com um só sinal. Pela leitura do código, com elas o `veredito` nunca conclui e a conta de leituras vazias zera a cada volta. O vigia não termina, e a chamada do teste estoura o prazo de 60 s. Esse é o comportamento errado que a guarda evita, não um defeito do teste: sem a troca, ele passa na 1.ª leitura. O `forge-mutante` aceita por regra o erro do teste declarado quando o controle está verde. O ajuste do A1 deixa a queda mais rápida, mas não é condição.

**4. O mutante antigo com a âncora mudada prova o mesmo?** Sim. Em `tests/mutantes/v048-vigiar-ci-3.json`, só o texto procurado acompanhou a linha. A troca ainda tira a primeira metade da condição, e o teste da lista vazia sem exigido é o mesmo.

**5. A leitura por NUL e a catraca que virou falta**, citadas no brief, não se aplicam: o diff não toca lista de arquivos nem catraca.

### Provas
- `python3 -m unittest tests.test_vigiar_ci` na cópia de revisão: 60 testes, `OK`.
- Sonda em memória com o `main` das duas versões, sem `gh` nem rede: os números das perguntas 1 e 2.
- A mutação não foi rodada aqui; as duas listas do diff estão verdes no CI do commit revisado.
- O guia `skills/esperar-estado/envio-longo.md` já descreve a saída nova, sem mudança a fazer. O changelog e o corpo do PR batem com o diff.
- Checks do commit revisado: concluídos e verdes, fora o status que espera o parecer. Os pulados são os jobs só do push na develop e a cobertura informativa.

- ci: 91ebec1f45831ecd208c103c0d990dc66de21721 verde
