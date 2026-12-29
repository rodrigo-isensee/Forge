---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-curinga
commit: d54c9a0024acc50389d04c5514386996c4e8adae
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4351), PR 1904, o curinga que abrevia o nome da ferramenta segue o papel

## Rodada 3 (E1.4351, head d54c9a00)
Escopo: o que mudou desde `01400bf8`: o commit `d54c9a00` (dois testes, uma spec de mutantes, o fragmento do changelog) e os três pareceres da rodada 2. Revisor: instância que não é a autora.

- ci: d54c9a0024acc50389d04c5514386996c4e8adae verde
  - Run 52420707411: suíte 1 a 10 no 3.12, teto de pulados, verificações longas, passos, instalação e os 6 jobs de mutação, todos `pass`. Falta só o parecer e o rótulo.
- Testes, nesta cópia: os dois novos e o de custo limitado, `Ran 3 tests`, `OK`.
- **`hooks/` não mudou:** o diff desde `01400bf8` traz só changelog, pareceres, `tests/mutantes/v049-abrir-pr-papel-6.json` e `tests/test_conformidade_abrir_pr_papel.py`.
- **O teste do preparo único conta, sem relógio:** `call_count == 1` no `fnmatch.translate`, com três nomes ou mais por padrão, nos usos `glob_casa` e `nome_da_c18`. Padrão exclusivo do teste, então o cache parte vazio.
- **Mutantes:** a guarda do preparo único e a do colchete que não fecha apontam, cada uma, só para o seu teste novo, que não mede tempo. O job de mutação de `v049-abrir-pr-papel-6.json` deu `pass` no head. Li o estado do job, não o log; não rodei a mutação aqui.
- O teste de custo limitado continua na suíte, sem mudança.
- A pendência de texto da rodada 2 está resolvida: o corpo do PR já não diz que a exceção à `R-QA` não foi dada.

afrouxamento real: não. O delta não toca o hook, a política nem o teto de custo; as mesmas duas guardas seguem com mutante e nenhum teste saiu.

## Rodadas anteriores
- Rodada 2 (E1.4344, head 01400bf8): aprovado, sem achados. O texto completo está na versão deste arquivo no commit `d54c9a00`.
- Rodada 1 (E1.4285, head 3a7baabc): aprovado, com um achado recomendado, resolvido no corpo do PR. O texto completo está no commit `e3205a53`.

## Parecer
Aprovado no head d54c9a00, sem achados.
