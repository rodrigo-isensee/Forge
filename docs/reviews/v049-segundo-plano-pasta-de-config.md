---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-segundo-plano-pasta-de-config
commit: c000024d205152b5fbf0c0d203c055480445c7db
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (SEGUNDO-PLANO-CONFIG-DIR, PR 1728)

Etapa E1.3911, brief v049-tech-lead-1968, head c000024d, base 8eb3ce53. Revalidação por delta (`ba5ac449a` a `c000024d2`): `hooks/segundo_plano.py`, o teste e a spec de mutação dele. Instância distinta do autor.

afrouxamento real: não. Motivo: o delta só deixa de resolver o valor não absoluto, que já não valia como pasta; as pastas aceitas são as mesmas de antes do delta, e a de sempre continua valendo em todos os casos. Nenhum teste saiu.

## Parecer
Aprovado, sem achados.

- **Achados do review anterior:** não havia nenhum aberto (aprovado sem achados em e664faf4). O delta responde ao A1 da segurança, que ela mesma deu por fechado neste head.
- **O delta está certo?** Sim. `hooks/segundo_plano.py:46` testa `is_absolute()` antes de `realpath`, e o `or` garante que a variável ausente, vazia ou relativa nem chega a ser resolvida. A decisão deixa de depender do diretório atual.
- **Mudança mínima?** Sim: uma condição na linha que já existia, mais a docstring. No item todo, uma função pequena e a troca de `==` por `in` nas duas formas do transcript.
- **Custo:** não subiu. A função que escolhe as pastas, medida em processo antes e depois do delta, foi de 17 para 12 µs sem a variável e ficou em 25 a 26 µs com ela absoluta. Nos 14 valores comparados, com o diretório atual existente, o resultado é igual ao de antes do delta.
- **Teste e mutantes:** o teste novo cobre a variável ausente, vazia e relativa e exige a recusa, não só a ausência de erro. A guarda nova tem mutante próprio, que o CI matou; o mutante do link foi ajustado à condição nova e segue preso ao teste do link.
- **Commit e texto:** um commit em Conventional Commits; a descrição do PR foi atualizada e o fragmento de `changelog.d/` continua correto.

Provas nesta cópia: `tests.test_hook_segundo_plano`, 45 testes OK; `tests.test_ambiente_git.LeituraEstatica`, 11 OK. Suíte e mutação: só no CI.

- ci: c000024d205152b5fbf0c0d203c055480445c7db verde
Lido nos checks do commit: suíte (10 partes), mutação das três specs do diff, instalação e bateria verdes. A catraca tem duas rodadas neste commit: a primeira saiu com erro só por haver outra mais nova, e a mais nova, que decide, está verde.
