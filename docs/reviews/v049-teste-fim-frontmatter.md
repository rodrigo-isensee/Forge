---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-fim-frontmatter
commit: dc13ec0bfbe2afa819221b2525f9481ee33048d3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049-teste-fim-frontmatter (PR 1660, E1.3373)

## Parecer
Aprovado, sem achados. O diff traz um caso de teste, a spec de um mutante e o fragmento do changelog; o `bin/` não muda.

- **O caso prova o que diz.** O parecer do teste tem o frontmatter com um sha e o corpo com outra linha `commit:`, cujo sha só existe no head de outro PR. Como o segundo commit é filho do primeiro, buscar o do frontmatter não traz o do corpo.
- **Sem a parada, ele cai.** Num clone descartável, tirei a parada no segundo `---` (`bin/forge-fechar:881`) e rodei o módulo: 8 testes, 1 falha, só a do caso novo, em `assertFalse(self.le(t))`, com `refs/pull/5/head refs/pull/6/head` no mesmo fetch. Nenhum teste anterior do módulo pegava essa troca.
- **O mutante declarado morreu no CI.** O job "mutação (specs do diff)" do run 51098425383 registra `morreu · bin/forge-fechar:881`. O trecho `de` da spec aparece uma vez só no arquivo.
- **Nada saiu nem afrouxou.** São 25 linhas somadas e nenhuma removida em 3 arquivos; `tests/config.json` não é tocado.
- **Teste novo no código entregue:** 1 teste, OK.
- **Tamanho e commit:** nenhuma linha de código fora de teste, um comportamento, um commit com mensagem clara.

- ci: dc13ec0bfbe2afa819221b2525f9481ee33048d3 verde
